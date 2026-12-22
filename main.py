import logging

logger = logging.getLogger(__name__)

import os

import certifi
from aiogram import Bot, Dispatcher
from binance_common.configuration import ConfigurationRestAPI
from binance_common.constants import DERIVATIVES_TRADING_USDS_FUTURES_REST_API_PROD_URL
from binance_sdk_derivatives_trading_usds_futures.derivatives_trading_usds_futures import (
    DerivativesTradingUsdsFutures,
)
from dotenv import load_dotenv

os.environ["SSL_CERT_FILE"] = certifi.where()

from pybit.unified_trading import HTTP, WebSocket

ws_1m = WebSocket(
    testnet=False,
    channel_type="linear",
)

ws_5m = WebSocket(
    testnet=False,
    channel_type="linear",
)

config = ConfigurationRestAPI(
    api_key="",
    api_secret="",
    base_path=DERIVATIVES_TRADING_USDS_FUTURES_REST_API_PROD_URL,
)


import asyncio

from src.core.binance.order_book.density_detector import DensityDetector
from src.core.binance.order_book.order_book_manager import OrderBookManager
from src.core.binance.order_book.order_book_scanner import OrderBookScanner
from src.infrastructure.db.sql import Repo
from src.infrastructure.exchanges.binance.checking import CheckingBinance
from src.infrastructure.exchanges.binance.get_binance_coins import GetCoins
from src.infrastructure.exchanges.binance.get_ticker24h import Ticker24h
from src.infrastructure.exchanges.bybit.checking_bybit_candles import (
    CheckingCoins_bybit,
)
from src.infrastructure.exchanges.bybit.get_coins_bybit import GetBYBITCoins
from src.infrastructure.scheduler_m.add_job import SchedulerStuff
from src.infrastructure.scheduler_m.scheduler import scheduler
from src.presentation.telegram.handlers import rt_handler, send_alert

load_dotenv()

bot_url = os.getenv("BOT_TOKEN")
if bot_url is None:
    raise ValueError("Переменная окружения BOT_TOKEN не задана!")
bot = Bot(token=bot_url)

dp = Dispatcher()


async def alert_callback(text):
    if text is not None:
        await send_alert(text, dp["repo"])


async def main():
    logging.basicConfig(level=logging.INFO)
    ##
    client_bybit = HTTP(
        testnet=False,
    )
    ##
    client_binacne = DerivativesTradingUsdsFutures(config_rest_api=config)
    ##
    connect = os.getenv("TABLE")
    dp["repo"] = Repo(connect)
    await dp["repo"].connect_db()
    ##
    logger.info("ДОШЁЛ")
    ##
    get_bybit_coins = GetBYBITCoins(client_bybit)
    coins_bybit = await get_bybit_coins.get_coins_bybit()
    ##
    get_binance_coins = GetCoins(client_binacne)
    dp["detector"] = DensityDetector()
    dp["get_binance_coins"] = GetCoins(client_binacne)
    dp["scaner"] = OrderBookScanner(client_binacne)
    dp["ticker24"] = Ticker24h(client_binacne)
    dp["sched"] = SchedulerStuff(scheduler)
    scheduler.start()
    coins_binance = get_binance_coins.get_coins()
    ##
    dp["order_book_manager"] = OrderBookManager(client_binacne)
    ##
    check_1m_bybit = CheckingCoins_bybit(ws_1m, 1)
    check_5m_bybit = CheckingCoins_bybit(ws_5m, 5)
    ##
    check_1m_binance = CheckingBinance(coins_binance, 1)
    check_5m_binance = CheckingBinance(coins_binance, 5)
    ##
    dp.include_router(rt_handler)
    ##
    logger.info("Начинаю просмотр всех монет")
    take_task = asyncio.gather(
        check_5m_binance.get_changes(on_signal=alert_callback),
        check_1m_binance.get_changes(on_signal=alert_callback),
        check_5m_bybit.checking_bybit(coins_bybit, on_signal=alert_callback),
        check_1m_bybit.checking_bybit(coins_bybit, on_signal=alert_callback),
    )

    try:
        await dp.start_polling(bot)

    finally:
        take_task.cancel()

        try:
            await take_task
        except asyncio.CancelledError:
            pass

        scheduler.shutdown(wait=False)

        await dp["repo"].close()
        await bot.session.close()


asyncio.run(main())
