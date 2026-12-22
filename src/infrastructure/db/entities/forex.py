from dataclasses import dataclass


@dataclass
class Forex:
    user_id: int
    binance: bool
    bybit: bool
