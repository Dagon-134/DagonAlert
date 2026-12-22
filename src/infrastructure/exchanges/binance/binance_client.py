import json
import logging

logger = logging.getLogger(__name__)

import websockets

from src.core.value_objects.candle import Candle


class BinanceClient:
    def __init__(self, ws, dur):
        self.ws = ws
        self.dur = dur

    def chunks(self, list, size=100):
        for i in range(0, len(list), size):
            yield list[i : i + size]

    async def checking_binance(self, coins):

        async with websockets.connect(self.ws) as ws:
            subscribe_message = {"method": "SUBSCRIBE", "params": [], "id": 1}
            coins_names = []
            for coin in coins:
                coins_names.append(str.lower(coin.symbol) + f"@kline_{self.dur}m")

            coins_names = list(self.chunks(coins_names))
            for number, chunk in enumerate(coins_names, start=1):
                subscribe_message["id"] = number
                subscribe_message["params"] = chunk
                message = json.dumps(subscribe_message)
                await ws.send(message)

            logger.info("отправил")
            async for message in ws:
                message = json.loads(message)
                if "data" not in message or "k" not in message["data"]:
                    continue
                if message["data"]["k"]["x"] is True:
                    close_price = float(message["data"]["k"]["c"])
                    open_price = float(message["data"]["k"]["o"])
                    res = ((close_price - open_price) / open_price) * 100

                    candle = Candle(
                        symbol=message["data"]["s"],
                        interval=message["data"]["k"]["i"],
                        open=message["data"]["k"]["o"],
                        close=message["data"]["k"]["c"],
                        change=res,
                        confirm=message["data"]["k"]["x"],
                    )
                    yield candle
