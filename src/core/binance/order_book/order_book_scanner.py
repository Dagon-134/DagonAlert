import asyncio


class OrderBookScanner:
    def __init__(self, client, detector):
        self.client = client
        self.detector = detector

    def get_order_book(self, symbol):
        response = self.client.rest_api.order_book(
            symbol=symbol,
        )
        data = response.data()

        bids = data.bids
        asks = data.asks

        return {"symbol": symbol, "bids": bids, "asks": asks}

    async def scan_symbols(self, symbols):
        semaphore = asyncio.Semaphore(5)

        async def fetch(symbol):
            async with semaphore:
                return await asyncio.to_thread(self.get_order_book, symbol)

        tasks = [fetch(symbol.symbol) for symbol in symbols]

        result = await asyncio.gather(*tasks)

        return result
