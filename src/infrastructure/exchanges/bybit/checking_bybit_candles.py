import asyncio
import logging

logger = logging.getLogger(__name__)

PERCENT_FOR_ALERT_1M = 2.0
PERCENT_FOR_ALERT_5M = 4.5

from src.core.bybit.verification_bybit_candles import VerificationCandles
from src.core.get_chunck import get_chunks


class CheckingCoins_bybit:
    def __init__(self, ws, dur):
        self.ws = ws
        self.dur = dur

    async def checking_bybit(self, coins, on_signal):
        logger.info("Начинаю проверять монеты bybit")
        loop = asyncio.get_running_loop()
        logger.info(f"Всего монет: {len(coins)}")

        check = VerificationCandles()

        def callback(message):
            result = check.verification(
                message,
                self.dur
            )
            asyncio.run_coroutine_threadsafe(
                    on_signal(result),
                    loop
                ) 

        coins_names = []
        for coin in coins:
            coins_names.append(coin["symbol"])

        for coin_name in get_chunks(coins_names):
            self.ws.kline_stream(interval=f"{self.dur}", symbol=coin_name, callback=callback)

        await asyncio.Event().wait()
