class GetStreamsBinance:
    def get_streams(self, coins):
        streams = []
        for coin in coins:
            streams.append(str.lower(coin.symbol) + "@depth@100ms")

        return streams
