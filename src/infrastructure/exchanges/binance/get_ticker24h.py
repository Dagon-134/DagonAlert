class Ticker24h:

    def __init__(self, client):
        self.client = client

    def get_ticker(self):
        response = self.client.rest_api.ticker24hr_price_change_statistics()
        data = response.data()

        tickers = data.actual_instance

        return tickers