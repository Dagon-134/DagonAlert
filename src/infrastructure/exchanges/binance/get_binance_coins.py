import logging

from binance.exceptions import BinanceAPIException, BinanceRequestException

from src.core.value_objects.coin import Coin

logger = logging.getLogger(__name__)


class GetCoins:
    def __init__(self, client):
        self.client = client

    def get_coins(self) -> list[Coin] | None:
        logger.info("достаю монеты")
        try:
            logger.info("Вошёл в get_coins")
            response = self.client.rest_api.exchange_information()

            data = response.data()
            if data.symbols:
                coins = [Coin.from_binance(coin) for coin in data.symbols]
                return coins
            return None

        except (BinanceAPIException, BinanceRequestException) as e:
            logger.error(f"exchange_information() error: {e}")
            return 
