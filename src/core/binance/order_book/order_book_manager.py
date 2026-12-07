class OrderBookManager:
    def __init__(self, client):
        self.client = client
        self.bids = {}
        self.asks = {}

    def load_snapshot(self, symbols):
        for symbol in symbols:
            response = self.client.rest_api.order_book(
                symbol=symbol,
            )
            data = response.data()
            snapshot_bids = data.bids
            snapshot_asks = data.asks

            self.bids = {price: quantity for price, quantity in snapshot_bids}
            self.asks = {price: quantity for price, quantity in snapshot_asks}

    def update_level(self, price, quantity, side):
        if side == "bids":
            if quantity == 0:
                self.bids.pop(price, None)
            else:
                self.bids[price] = quantity
        elif side == "asks":
            if quantity == 0:
                self.asks.pop(price, None)
            else:
                self.asks[price] = quantity
