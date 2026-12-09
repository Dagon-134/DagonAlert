import asyncio
import logging

PERCENT_FOR_ALERT_1M = 2.0
PERCENT_FOR_ALERT_5M = 4.5

class CheckingCoins_bybit:
    def __init__(self, ws, dur):
        self.ws = ws
        self.dur = dur

    def chunks(self, list, size=100):
        for i in range(0, len(list), size):
            yield list[i : i + size]

    async def checking_bybit(self, coins, on_signal):
        logging.info("Начинаю проверять монеты bybit")
        loop = asyncio.get_running_loop()
        logging.info(f"Всего монет: {len(coins)}")

        def verification(message):
            if message["data"][0]["confirm"]:
                close_price = float(message["data"][0]["close"])
                open_price = float(message["data"][0]["open"])
                res = ((close_price - open_price) / open_price) * 100
                if self.dur == '1m':
                    if res > PERCENT_FOR_ALERT_1M:
                        signal = f"🟢BYBIT:\n{message['topic'].replace('kline.1.', '')} выросла на {res:.2f}% за {self.dur} минуту\n📈Цена: {message['data'][0]['close']}"
                        asyncio.run_coroutine_threadsafe(on_signal(signal), loop)
                    elif res < -PERCENT_FOR_ALERT_1M:
                        signal = f"🔴BYBIT:\n{message['topic'].replace('kline.1.', '')} упала на {res:.2f}% за {self.dur} минуту\n📉Цена: {message['data'][0]['close']}"
                        asyncio.run_coroutine_threadsafe(on_signal(signal), loop)
                else:
                    if res > PERCENT_FOR_ALERT_5M:
                        signal = f"🚨BYBIT:\n{message['topic'].replace('kline.5.', '')} выросла на {res:.2f}% за {self.dur} минуту\n📈Цена: {message['data'][0]['close']}"
                        asyncio.run_coroutine_threadsafe(on_signal(signal), loop)
                    elif res < -PERCENT_FOR_ALERT_5M:
                        signal = f"🚨BYBIT:\n{message['topic'].replace('kline.5.', '')} упала на {res:.2f}% за {self.dur} минуту\n📉Цена: {message['data'][0]['close']}"
                        asyncio.run_coroutine_threadsafe(on_signal(signal), loop)

        coins_names = []
        for coin in coins:
            coins_names.append(coin["symbol"])

        for coin_name in self.chunks(coins_names):
            self.ws.kline_stream(interval=f"{self.dur}", symbol=coin_name, callback=verification)

        await asyncio.Event().wait()
