import logging

logger = logging.getLogger(__name__)

from src.core.binance.signal_service import SignalService
from src.infrastructure.exchanges.binance.binance_client import BinanceClient


class CheckingBinance:

    def __init__(self, coins, dur):
        self.coins = coins
        self.dur = dur  

    async def get_changes(self, on_signal):

        client = BinanceClient(
            ws='wss://fstream.binance.com/market/stream',
            dur=self.dur
        )
        logger.info(self.dur)

        service = SignalService()

        async for candle in client.checking_binance(self.coins):

            signal = service.check_candle(candle)

            if signal:
                await on_signal(signal)