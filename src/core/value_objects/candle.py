from dataclasses import dataclass


@dataclass
class Candle:

    symbol: str
    interval: str
    open: float
    close: float
    change: float
    confirm: bool

    def __post_init__(self):
        if self.confirm is False:
            raise ValueError(
                ''
            ) 

    