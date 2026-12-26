import asyncio
import logging
import os

from aiogram import Bot, F, Router
from aiogram.enums import ChatAction
from aiogram.filters import Command, CommandStart
from aiogram.types import CallbackQuery, Message
from dotenv import load_dotenv

from src.core.binance.get_answer_for_scan import get_answer
from src.core.binance.get_top_high_low_binance_coins_24h import TopHighLow
from src.core.binance.order_book.density_detector import DensityDetector
from src.core.get_chunck import get_chunks
from src.infrastructure.db.entities.timer import Timer
from src.infrastructure.db.entities.user import User
from src.infrastructure.db.sql import Repo
from src.infrastructure.exchanges.binance.get_binance_coins import GetCoins
from src.infrastructure.exchanges.binance.get_ticker24h import Ticker24h
from src.infrastructure.exchanges.binance.order_book_scanner import OrderBookScanner
from src.infrastructure.scheduler_m.add_job import SchedulerStuff
from src.presentation.telegram.keyboards import (
    menu,
    settings_forex,
    settings_menu,
    settings_timer,
)

rt_handler = Router()

load_dotenv()

logger = logging.getLogger(__name__)

bot_url = os.getenv("BOT_TOKEN")
if bot_url is None:
    raise ValueError("Переменная окружения BOT_TOKEN не задана!")
bot = Bot(token=bot_url)


async def send_to_user(user_id, is_binance, alert, repo: Repo):
    isSettings = await repo.getForexSettings(user_id)

    if isSettings is None:
        return

    if is_binance:
        logger.info("binance")
        if isSettings[0][0]:
            logger.info(f"алерт:{alert} айди: {user_id}")
            await bot.send_message(chat_id=user_id, text=alert)
    else:
        logger.info("bybit")
        if isSettings[0][1]:
            logger.info(f"алерт:{alert} айди: {user_id}")
            await bot.send_message(chat_id=user_id, text=alert)


# Функция для отправки каких либо сообщений всем пользователям
async def send_alert(alert, repo: Repo):
    list_of_tgid = await repo.getTgId()
    is_binance = "BINANCE" in alert[:10]
    logger.info("начинаю отправку")
    await asyncio.gather(
        *(send_to_user(user_id, is_binance, alert, repo) for user_id in list_of_tgid)
    )


async def send_timer(tg_id, text):
    await bot.send_message(chat_id=tg_id, text=text)


# Старт
@rt_handler.message(CommandStart())
async def stast_bot(message: Message, repo: Repo):
    if message.from_user is not None:
        await message.answer_sticker(
            sticker="CAACAgEAAxkBAAIGzmsZjCZyJtKk1a0un91-FOMSjc1IAAJvAQACMfsxRRTVoO3cSQRtPQQ"
        )
        await message.answer(
            text=f"👋Привет, {message.from_user.first_name}!\n\nРад видеть вас в DagonAlert!\n\n🔵DagonAlert - это TgBot для мониторинга рынка, здесь вы сможите абсолютно бесплатно узнавать о листингах монет, о резком изменение цены монеты, о наличие повышенной волотильности какой-либо монеты.",
        )
        tg_id = message.from_user.id
        name = message.from_user.first_name
        user = User(tg_id=tg_id, name=name)
        logger.info("начинаю проверять наличие пользователя")
        isUser = await repo.isUserExist(user)
        if isUser is None:
            logger.info("пользователя не нашёл, начинаю загружать его в бд")
            await repo.addUser(user)
        isTimer = await repo.isTimerExists(user)
        timer_15m = Timer(timer="15m", isTimer=False, token="")
        timer_1h = Timer(timer="1h", isTimer=False, token="")
        timer_4h = Timer(timer="4h", isTimer=False, token="")
        if isTimer is None:
            logger.info(f"не нашёл timer у пользователя {name}:{tg_id}")
            await repo.addTimer(user, [timer_15m, timer_1h, timer_4h])
        isForex = await repo.isForexExists(user)
        if isForex is None:
            logger.info(f"не нашёл forex у пользователя {name}:{tg_id}")
            await repo.addForexSettings(user)


# Меню
@rt_handler.message(Command("menu"))
async def main_menu(message: Message):
    await message.answer(
        text="⚙️Вы находитесь в основном меню бота, здесь можете настройть то, что вам хочется⚙️",
        reply_markup=menu(),
    )


# Инструкция
@rt_handler.message(Command("instructions"))
async def instructions(message: Message):
    await message.answer(text="Интсрукция")


# Настройка DagonAlert
@rt_handler.message(F.text == "⚙️Настроить DagonAlert")
async def settings(message: Message):
    await message.answer(
        text="Вы находитесь в настройках.\nВыберите параметр, который хотите поменять:",
        reply_markup=settings_menu(),
    )


# Настройки -> Биржи
@rt_handler.callback_query(F.data == "forex_settings")
async def forex_settings1(callback: CallbackQuery, repo: Repo):
    name = callback.from_user.first_name
    tg_id = callback.from_user.id
    user = User(tg_id=tg_id, name=name)
    settings = await repo.getForexSettings(user)
    if settings is None: 
        return
    if isinstance(callback.message, Message):
        await callback.message.edit_text(
            text="Нынешняя настройка.\nДля того, чтобы поменять нажмите на биржу.",
            reply_markup=settings_forex(user, settings[0][1], settings[0][0]),
        )

    await callback.answer()


# Биржи
@rt_handler.callback_query(F.data.startswith("toggle:"))
async def forex_settings2(callback: CallbackQuery, repo: Repo):
    if callback.data is None: 
        return
    
    name = callback.from_user.first_name
    tg_id = callback.from_user.id
    user = User(tg_id=tg_id, name=name)
    logger.info("начинаю чекать изменения")
    settings = await repo.getForexSettings(user)

    if settings is None: 
        return
    
    forex = callback.data.split(":")[1]
    new_cust: bool
    if forex == "Binance":
        new_cust = not settings[0][0]
        await repo.changeForexSettings(user, new_cust, forex)
    else:
        new_cust = not settings[0][1]
        await repo.changeForexSettings(user, new_cust, forex)

    settings = await repo.getForexSettings(user)

    if settings is None: 
        return
    
    if isinstance(callback.message, Message):
        await callback.message.edit_reply_markup(
            reply_markup=settings_forex(user, settings[0][1], settings[0][0])
        )

# Выход из натсройки бирж
@rt_handler.callback_query(F.data == "exit")
async def exit_forex_settings(callback: CallbackQuery):
    main_menu_text = (
        "Вы находитесь в настройках.\nВыберите параметр, который хотите поменять:"
    )
    main_menu_markup = settings_menu()
    if isinstance(callback.message, Message):
        await callback.message.edit_text(
            text=main_menu_text,
            reply_markup=main_menu_markup,
        )
    await callback.answer()


# Настройки -> Таймер
@rt_handler.callback_query(F.data == "timer")
async def timer(callback: CallbackQuery, repo: Repo):
    tg_id = callback.from_user.id
    name = callback.from_user.first_name
    user = User(tg_id=tg_id, name=name)
    isTimer = await repo.isTimerExists(user)
    timer = await repo.getTimerSettings(user)
    if isTimer is None:
        logger.info(f"timer н пользователя {name} : {tg_id} не существует")

    if timer is None:
        return

    if isinstance(callback.message, Message):
        await callback.message.edit_text(
            text="⏰Что выберите?",
            reply_markup=settings_timer(
                timer[0]["isTimer"], timer[1]["isTimer"], timer[2]["isTimer"], user
            ),
        )


@rt_handler.callback_query(F.data.startswith("timer:"))
async def turn_on_timer(callback: CallbackQuery, repo: Repo, sched: SchedulerStuff):
    if callback.data is None:
        return
    
    await callback.answer(
        text="Таймер успешно подключён.\n\nЕсли хотите отключить зайдите обратно в Таймер и там отключите"
    )
    tg_id = callback.from_user.id
    name = callback.from_user.first_name
    user = User(tg_id=tg_id, name=name)
    timer = callback.data.split(":")[1]
    timer_settings = await repo.getTimerSettings(user)

    if timer_settings is None:
        return
    
    for t in timer_settings:
        if t["timer"] == timer:
            if t["isTimer"] is True:
                sched.remove_job(t["token"])
                new_cust = {"timer": timer, "token": "", "isTimer": not t["isTimer"]}
                await repo.changeTimerSettings(new_cust, user)
            else:
                job_id = sched.add_job(t["timer"], user, send_timer=send_timer)

                new_cust = {
                    "timer": timer,
                    "token": job_id,
                    "isTimer": not t["isTimer"],
                }
                await repo.changeTimerSettings(new_cust, user)

    timer_settings = await repo.getTimerSettings(user)

    if timer_settings is None:
        return

    if isinstance(callback.message, Message):
        await callback.message.edit_reply_markup(
            reply_markup=settings_timer(
                timer_settings[0]["isTimer"],
                timer_settings[1]["isTimer"],
                timer_settings[2]["isTimer"],
                user,
            )
        )


@rt_handler.message(Command("get_volatility"))
async def get_volatility(message: Message):
    await message.answer(text="Подождите пару секунд...")


###
@rt_handler.message(F.text == "📊Топ 10 роста и падения")
async def get_top_high_low(message: Message, ticker24: Ticker24h):
    ticker = ticker24.get_ticker()
    top = TopHighLow()
    answer = top.get_top(ticker)
    await message.answer(f"{answer}")


###
@rt_handler.message(F.text == "📡Сканировать стаканы")
async def scan_order_books(
    message: Message,
    get_binance_coins: GetCoins,
    scaner: OrderBookScanner,
    detector: DensityDetector,
):
    if message.bot is None: 
        return
    msg = await message.answer(text="Подождите пару секунд...")
    await message.bot.send_chat_action(
        chat_id=message.chat.id, action=ChatAction.TYPING
    )
    coins = get_binance_coins.get_coins()
    glasses = await scaner.scan_symbols(coins)

    chunks = get_chunks(glasses)

    results = await asyncio.gather(
        *[detector.find_densities(chunk) for chunk in list(chunks)]
    )
    await msg.delete()
    answer = get_answer(results)
    await message.answer(answer)


@rt_handler.message(F.sticker)
async def get_sticker(message: Message):
    if message.sticker is None:
        return
    logger.info(message.sticker.file_id)
