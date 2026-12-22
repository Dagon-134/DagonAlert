from aiogram.types import (
    InlineKeyboardButton,
    InlineKeyboardMarkup,
    KeyboardButton,
    ReplyKeyboardMarkup,
)
from aiogram.utils.keyboard import InlineKeyboardBuilder

from src.infrastructure.db.entities.user import User


def menu() -> ReplyKeyboardMarkup:

    menu = ReplyKeyboardMarkup(
        keyboard=[
            [KeyboardButton(text="⚙️Настроить DagonAlert")],
            [
                KeyboardButton(text="📊Топ 10 роста и падения"),
                KeyboardButton(text="📡Сканировать стаканы"),
            ],
        ],
        one_time_keyboard=True,
        resize_keyboard=True,
    )

    return menu


def settings_menu() -> InlineKeyboardMarkup:

    settings = InlineKeyboardMarkup(
        inline_keyboard=[
            [
                InlineKeyboardButton(
                    text="💱Настройка бирж", callback_data="forex_settings"
                )
            ],
            [InlineKeyboardButton(text="⏰Таймер", callback_data="timer")],
        ],
        one_time_keyboard=True,
        resize_keyboard=True,
    )

    return settings


def settings_forex(user: User, setting1, setting2):

    settings_builder_forex = InlineKeyboardBuilder()
    user_settings = {}
    user_settings[user.tg_id] = {"Binance": setting2, "ByBit": setting1}

    for key, status in user_settings[user.tg_id].items():
        text = f"{key} : Вкл" if status else f"{key} : Выкл"
        button_style = "success" if status else "danger"
        settings_builder_forex.button(
            text=text, callback_data=f"toggle:{key}", style=button_style
        )

    settings_builder_forex.button(text="<-Назад", callback_data="exit")
    settings_builder_forex.adjust(1)
    return settings_builder_forex.as_markup()


def settings_timer(setting1, setting2, setting3, user: User) -> InlineKeyboardMarkup:

    settings_builder_timer = InlineKeyboardBuilder()
    user_settings = {}
    user_settings[user.tg_id] = {"15m": setting1, "1h": setting2, "4h": setting3}

    for key, status in user_settings[user.tg_id].items():
        text = f"{key} : Вкл" if status else f"{key} : Выкл"
        button_style = "success" if status else "danger"
        settings_builder_timer.button(
            text=text, callback_data=f"timer:{key}", style=button_style
        )

    settings_builder_timer.button(text="<-Назад", callback_data="exit")
    settings_builder_timer.adjust(1)
    return settings_builder_timer.as_markup()
