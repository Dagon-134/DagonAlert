import logging

import asyncio

PERCENT_FOR_ALERT = 3.0

class CheckingCoins_5m_bybit:

    def __init__(self, ws):
        self.ws = ws

    def chunks(self, list, size=100):
        for i in range(0, len(list), size):
            yield list[i:i + size]

    async def checking_bybit_5m(self, coins, on_signal):
        logging.info('Начинаю проверять монеты bybit')
        loop = asyncio.get_running_loop()

        def verification(message):
            if message['data'][0]['confirm']:
                close_price = float(message['data'][0]['close'])
                open_price = float(message['data'][0]['open'])
                res = ((close_price - open_price) / open_price) * 100
                if res > PERCENT_FOR_ALERT:
                    signal = f"🟢BYBIT:\n{message['topic'].replace('kline.5.', '')} выросла на {res:.2f}% за 5 минут\n📈Цена: {message['data'][0]['close']}"
                    logging.info(signal)
                    asyncio.run_coroutine_threadsafe(on_signal(signal), loop)
                elif res < -PERCENT_FOR_ALERT:
                    signal = f"🔴BYBIT:\n{message['topic'].replace('kline.5.', '')} упала на {res:.2f}% за 5 минут\n📉Цена: {message['data'][0]['close']}"
                    logging.info(signal)
                    asyncio.run_coroutine_threadsafe(on_signal(signal), loop)

        coins_names = []
        for coin in coins:
            coins_names.append(coin['symbol'])

        logging.info(f'Всего монет 5m: {len(coins_names)}')

        for coin_name in self.chunks(coins_names):
            self.ws.kline_stream(interval="5", symbol=coin_name, callback=verification)

        while True:
            await asyncio.sleep(1)