from dataclasses import dataclass


@dataclass
class Timer:
    timer: str
    isTimer: bool
    token: str


    def __post_init__(self):
        if self.timer is None:
            raise ValueError(
                'Таймер не может чуществовать без полльзовательского ID'
            )