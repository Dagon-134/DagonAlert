import json
import logging

import websockets

PERCENT_FOR_ALERT_1M = 2.5
PERCENT_FOR_ALERT_5M = 5.0


class CheckingCoins_binance:

    def __init__(self, ws, dur):
        self.ws = ws
        self.dur = dur

    def chunks(self, list, size=100):
        for i in range(0, len(list), size):
            yield list[i : i + size]

    async def checking_binance(self, coins, on_signal):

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
            logging.info("отправил")
            async for message in ws:
                message = json.loads(message)
                if "data" not in message or "k" not in message["data"]:
                    continue
                if message["data"]["k"]["x"] is True:
                    close_price = float(message["data"]["k"]["c"])
                    open_price = float(message["data"]["k"]["o"])
                    res = ((close_price - open_price) / open_price) * 100

                    if self.dur == '1':
                        if res >= PERCENT_FOR_ALERT_1M:
                            signal = f"🟢BINANCE: {message['data']['s']} выросла на {res:.2f}% за 1 минуту\n📈Цена: {message['data']['k']['c']}"
                            await on_signal(signal)

                        elif res <= -PERCENT_FOR_ALERT_1M:
                            signal = f"🔴BINANCE: {message['data']['s']} упала на {res:.2f}% за 1 минуту\n📉Цена: {message['data']['k']['c']}"
                            await on_signal(signal)

                    else:
                        if res >= PERCENT_FOR_ALERT_5M:
                            signal = f"🚨BINANCE:\n{message['data']['s']} выросла на {res:.2f}% за 5 минут\n📈Цена: {message['data']['k']['c']}\n"
                            await on_signal(signal)

                        elif res <= -PERCENT_FOR_ALERT_5M:
                            signal = f"🚨BINANCE:\n{message['data']['s']} упала на {res:.2f}% за 5 минут\n📉Цена: {message['data']['k']['c']}\n"
                            await on_signal(signal)


