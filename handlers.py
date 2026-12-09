import asyncio
import logging

from aiogram import Bot, F, Router
from aiogram.enums import ChatAction
from aiogram.filters import Command, CommandStart
from aiogram.types import CallbackQuery, Message

from keyboards import menu, turn_timer, settings_menu
from src.infrastructure.db.sql import Repo
from src.infrastructure.binance.get_ticker24h import Ticker24h
from src.infrastructure.binance.get_binance_coins import GetCoins
from src.infrastructure.db.entities.user import User
from src.core.binance.get_top_high_low_binance_coins_24h import TopHighLow
from src.core.binance.order_book.order_book_scanner import OrderBookScanner
from src.core.binance.order_book.density_detector import DensityDetector
from src.core.binance.get_chunck import get_chunks
from src.core.binance.get_answer_for_scan import get_answer

rt_handler = Router()

import os

from dotenv import load_dotenv

load_dotenv()

bot_url = os.getenv("BOT_TOKEN")
if bot_url is None:
    raise ValueError("Переменная окружения BOT_TOKEN не задана!")
bot = Bot(token=bot_url)


# Функция для отправки каких либо сообщений всем пользователям
async def send_alert(alert, repo: Repo):
    list_of_tgid = repo.getTgId()
    for user_id in list_of_tgid:
        logging.info(f"алерт:{alert} айди: {user_id}")
        await bot.send_message(chat_id=user_id, text=alert)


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
        name =message.from_user.first_name
        user = User(
            tg_id=tg_id,
            name=name
        )
        logging.info('начинаю проверять наличие пользователя')
        answer = repo.isUserExist(user)
        if answer == False:
            logging.info('пользователя не нашёл начинаю загружать его в бд')
            repo.addUser(user)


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



#Настройка DagonAlert
@rt_handler.message(F.text == "⚙️Настроить DagonAlert")
async def settings(message: Message):
    await message.answer(text=f'Вы находитесь в настройках.\nВыберите параметр, который хотите поменять:',
                         reply_markup=settings_menu())
    

# Таймер
@rt_handler.message(F.data == "timer")
async def timer(message: Message):
    await message.answer(text="⏰Что выберите?", reply_markup=turn_timer())


@rt_handler.callback_query(F.data == "turnOn")
async def turn_on_timer(callback: CallbackQuery, repo: Repo):
    await callback.answer(
        text="Таймер успешно подключён.\n\nЕсли хотите отключить зайдите обратно в Таймер и там отключите"
    )
    tg_id = callback.from_user.id
    name =callback.from_user.first_name
    user = User(
            tg_id=tg_id,
            name=name
        )
    new_cust = True
    repo.changeTimerImformation(new_cust, user)


@rt_handler.callback_query(F.data == "turnOff")
async def turn_off_timer(callback: CallbackQuery, repo: Repo):
    await callback.answer(
        text="Таймер успешно отключён.\n\nЕсли хотите отключить зайдите обратно в Таймер и там подключить"
    )
    tg_id = callback.from_user.id
    name =callback.from_user.first_name
    user = User(
        tg_id=tg_id,
        name=name
    )
    new_cust = False
    repo.changeTimerImformation(new_cust, user)


@rt_handler.message(Command("get_volatility"))
async def get_volatility(message: Message):

    m = await message.answer(text="Подождите пару секунд...")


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
    message: Message, get_binance_coins: GetCoins, scaner: OrderBookScanner, detector: DensityDetector
):
    msg = await message.answer(text="Подождите пару секунд...")
    await message.bot.send_chat_action(
        chat_id=message.chat.id, action=ChatAction.TYPING
    )
    coins = get_binance_coins.get_coins()
    glasses = await scaner.scan_symbols(coins)

    chunks = get_chunks(glasses)

    results = await asyncio.gather(
        *[
            detector.find_densities(chunk)
            for chunk in list(chunks)
        ]
    )
    await msg.delete()
    answer = get_answer(results)
    await message.answer(answer)

@rt_handler.message(F.sticker)
async def get_sticker(message: Message):
    logging.info(message.sticker.file_id)