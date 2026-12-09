from aiogram.types import (
    InlineKeyboardButton,
    InlineKeyboardMarkup,
    KeyboardButton,
    ReplyKeyboardMarkup,
)


def menu() -> ReplyKeyboardMarkup:

    menu = ReplyKeyboardMarkup(
        keyboard=[
            [KeyboardButton(text="⚙️Настроить DagonAlert")],
            [KeyboardButton(text="📊Топ 10 роста и падения"), KeyboardButton(text='📡Сканировать стаканы')],
        ],
        one_time_keyboard=True,
        resize_keyboard=True,
    )

    return menu

def settings_menu() -> InlineKeyboardMarkup:

    settings = InlineKeyboardMarkup(
        inline_keyboard=[
            [InlineKeyboardButton(text="Настройки бирж", callback_data='forex')],
            [InlineKeyboardButton(text="⏰Таймер", callback_data='timer')]
        ],
        one_time_keyboard=True,
    )

    return settings


def turn_timer() -> InlineKeyboardMarkup:

    turn = InlineKeyboardMarkup(
        inline_keyboard=[
            [InlineKeyboardButton(text="Вкл", callback_data="turnOn")],
            [InlineKeyboardButton(text="Выкл", callback_data="turnOff")],
        ],
        one_time_keyboard=True,
    )

    return turn
