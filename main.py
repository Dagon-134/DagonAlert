from aiogram import Bot, Dispatcher

from sql import Repo

import logging

from dotenv import load_dotenv
import os

from handlers import rt_handler

from pybit.unified_trading import HTTP

from binance_common.configuration import ConfigurationRestAPI
from binance_common.constants import DERIVATIVES_TRADING_USDS_FUTURES_REST_API_PROD_URL
from binance_sdk_derivatives_trading_usds_futures.derivatives_trading_usds_futures import DerivativesTradingUsdsFutures

from pybit.unified_trading import WebSocket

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


from src.domain.binance.get_binance_coins import GetCoins
from src.domain.binance.checking_binance_changes_1m import CheckingCoins_1m_binance
from src.domain.binance.checking_binance_changes_5m import CheckingCoins_5m_binance
from src.domain.binance.get_top_high_low_binance_coins_24h import TopHighLow
from src.domain.bybit.get_coins import GetBYBITCoins
from src.domain.bybit.checking_bybit_changes_1m import CheckingCoins_1m_bybit
from src.domain.bybit.checking_bybit_changes_5m import CheckingCoins_5m_bybit
from handlers import send_alert

import asyncio

load_dotenv()

bot_url = os.getenv("BOT_TOKEN")
if bot_url is None:
    raise ValueError("Переменная окружения BOT_TOKEN не задана!")
bot = Bot(token=bot_url)

dp = Dispatcher()

async def alert_callback(text):
    await send_alert(text, dp['repo'])

async def main():
    logging.basicConfig(level=logging.INFO)
    ##
    client_bybit = HTTP(
        testnet=False,
    )
    ##
    client_binacne = DerivativesTradingUsdsFutures(
        config_rest_api=config
    )
    ##
    connect = os.getenv('TABLE')
    dp['repo'] = Repo(connect)
    logging.info(f'Подключение к дб:{connect}')
    ##
    logging.info('ДОШЁЛ')
    ##
    get_bybit_coins = GetBYBITCoins(client_bybit)
    coins_bybit = get_bybit_coins.get_coins_bybit()
    ##
    get_binance_coins = GetCoins(client_binacne)
    dp['top'] = TopHighLow(client_binacne)
    coins_binance = await get_binance_coins.get_coins()
    ##
    check_1m_bybit = CheckingCoins_1m_bybit(ws_1m)
    check_5m_bybit = CheckingCoins_5m_bybit(ws_5m)
    ##
    check_1m_binance = CheckingCoins_1m_binance()
    check_5m_binance = CheckingCoins_5m_binance()
    ##
    dp.include_router(rt_handler)
    ##
    logging.info('Начинаю просмотр всех монет')
    take_task = asyncio.gather(
        check_5m_binance.checking_binance_5m(coins_binance, on_signal=alert_callback),
        check_1m_binance.checking_binance_1m(coins_binance, on_signal=alert_callback),
        check_5m_bybit.checking_bybit_5m(coins_bybit, on_signal=alert_callback),
        check_1m_bybit.checking_bybit_1m(coins_bybit, on_signal=alert_callback))

    try:
        await dp.start_polling(bot)

    finally:
        take_task.cancel()

        try:
            await take_task
        except asyncio.CancelledError:
            pass

asyncio.run(main())