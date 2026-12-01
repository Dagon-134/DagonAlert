import logging

import asyncio

from pybit.unified_trading import WebSocket

PERCENT_FOR_ALERT = 0.5


def chunks(list, size=100):
    for i in range(0, len(list), size):
        yield list[i:i + size]

def on_signal(answer):
    if answer['data'][0]['confirm']:
        print(answer)

async def checking_bybit_1m(coins):

    def on_signal(answer):
        if answer['data'][0]['confirm']:
            print(answer)

    print('Начинаю проверять монеты bybit')
    ws = WebSocket(
        testnet=False,
        channel_type="linear",
    )

    coins_names = []
    for coin in coins:
        coins_names.append(coin['symbol'])
    print(f'Всего монет: {len(coins_names)}')

    for coin_name in chunks(coins_names):
        for coin in coin_name:
            ws.kline_stream(interval="1", symbol=coin, callback=on_signal)
    while True:
        await asyncio.sleep(1)

coins = [{'symbol': '0GUSDT', 'contractType': 'LinearPerpetual', 'status': 'Trading', 'baseCoin': '0G', 'quoteCoin': 'USDT', 'launchTime': '1758175736000', 'deliveryTime': '0', 'deliveryFeeRate': '', 'priceScale': '4', 'leverageFilter': {'minLeverage': '1', 'maxLeverage': '50.00', 'leverageStep': '0.01'}, 'priceFilter': {'minPrice': '0.0001', 'maxPrice': '1999.9998', 'tickSize': '0.0001'}, 'lotSizeFilter': {'maxOrderQty': '350000.0', 'minOrderQty': '0.1', 'qtyStep': '0.1', 'postOnlyMaxOrderQty': '350000.0', 'maxMktOrderQty': '70000.0', 'minNotionalValue': '5'}, 'unifiedMarginTrade': True, 'fundingInterval': 240, 'settleCoin': 'USDT', 'copyTrading': 'both', 'upperFundingRate': '0.005', 'lowerFundingRate': '-0.005', 'isPreListing': False, 'preListingInfo': None, 'riskParameters': {'priceLimitRatioX': '0.15', 'priceLimitRatioY': '0.3'}, 'displayName': '0GUSDT', 'symbolType': '', 'forbidUplWithdrawal': False, 'symbolId': 2449, 'fullName': '0G', 'marketRegion': '', 'underlyingTicker': '', 'tags': []}, {'symbol': '1000000BABYDOGEUSDT', 'contractType': 'LinearPerpetual', 'status': 'Trading', 'baseCoin': '1000000BABYDOGE', 'quoteCoin': 'USDT', 'launchTime': '1718105652000', 'deliveryTime': '0', 'deliveryFeeRate': '', 'priceScale': '7', 'leverageFilter': {'minLeverage': '1', 'maxLeverage': '25.00', 'leverageStep': '0.01'}, 'priceFilter': {'minPrice': '0.0000001', 'maxPrice': '1.9999998', 'tickSize': '0.0000001'}, 'lotSizeFilter': {'maxOrderQty': '220000000', 'minOrderQty': '100', 'qtyStep': '100', 'postOnlyMaxOrderQty': '220000000', 'maxMktOrderQty': '45000000', 'minNotionalValue': '5'}, 'unifiedMarginTrade': True, 'fundingInterval': 240, 'settleCoin': 'USDT', 'copyTrading': 'both', 'upperFundingRate': '0.02', 'lowerFundingRate': '-0.02', 'isPreListing': False, 'preListingInfo': None, 'riskParameters': {'priceLimitRatioX': '0.15', 'priceLimitRatioY': '0.3'}, 'displayName': '1000000BABYDOGEUSDT', 'symbolType': '', 'forbidUplWithdrawal': False, 'symbolId': 527, 'fullName': '', 'marketRegion': '', 'underlyingTicker': '', 'tags': []}]
asyncio.run(checking_bybit_1m(coins))