import logging

from src.core.value_objects.coin import Coin

from binance.exceptions import BinanceAPIException, BinanceRequestException

class GetCoins:
    def __init__(self, client):
        self.client = client

    def get_coins(self):
        logging.info("достаю монеты")
        try:
            logging.info("Вошёл в get_coins")
            response = self.client.rest_api.exchange_information()

            data = response.data()
            if data.symbols is not None:
                coins = [
                    Coin.from_binance(coin)
                    for coin in data.symbols
                ]
                return coins

        except (BinanceAPIException, BinanceRequestException) as e:
            logging.error(f"exchange_information() error: {e}")