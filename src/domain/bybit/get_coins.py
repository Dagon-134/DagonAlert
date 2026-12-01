import logging

class GetBYBITCoins:
    
    def __init__(self, client):
        self.client = client
        
    def get_coins_bybit(self):
        response = self.client.get_instruments_info(category="linear")
        coins = [coin
                for coin in response['result']['list']
                if coin['quoteCoin'] == 'USDT'
                and coin['status'] == 'Trading']
        return(coins) 