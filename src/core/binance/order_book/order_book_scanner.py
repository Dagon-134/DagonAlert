import asyncio
import logging

logger = logging.getLogger(__name__)

from src.core.value_objects.glass import Glass


class OrderBookScanner:
    def __init__(self, client):
        self.client = client

    def get_order_book(self, symbol):
        response = self.client.rest_api.order_book(
            symbol=symbol,
        )
        data = response.data()

        bids = data.bids
        asks = data.asks

        glass = Glass(
            symbol=symbol,
            bids=bids,
            asks=asks
        )

        return glass

    async def scan_symbols(self, symbols):
        semaphore = asyncio.Semaphore(5)
        logger.info('Начал scan_symbols')

        async def fetch(symbol):
            async with semaphore:
                return await asyncio.to_thread(self.get_order_book, symbol)

        tasks = [fetch(symbol.symbol) for symbol in symbols]

        result = await asyncio.gather(*tasks)

        return result
