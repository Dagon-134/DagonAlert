from dataclasses import dataclass


@dataclass
class User:
    tg_id: int
    name: str

    def __post_init__(self):
        if self.tg_id is None:
            raise ValueError("Telegram ID не может быть пустым")

        if not self.name:
            raise ValueError("Имя пользователя не может быть пустым")
