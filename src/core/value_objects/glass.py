from dataclasses import dataclass


@dataclass
class Glass:
    symbol: str
    bids: list[list]
    asks: list[list]

    def __post_init__(self):
        if self.symbol is None:
            raise ValueError(
                'Нету имени монеты'
            )