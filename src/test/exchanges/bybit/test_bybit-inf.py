import asyncio

import pytest

from src.infrastructure.exchanges.bybit.checking_bybit_candles import (
    CheckingCoins_bybit,
)
from src.infrastructure.exchanges.bybit.get_coins_bybit import GetBYBITCoins


@pytest.mark.asyncio
async def test_checking_bybit(mocker):

    ### Нпстройка
    ws = mocker.MagicMock()
    dur = "1"
    coins = [{"symbol": "BTCUSDT"}, {"symbol": "ETHUSDT"}]

    event = asyncio.Event()

    async def fake_on_signal(signal):
        event.set()

    mock_verification = mocker.patch(
        "src.infrastructure.exchanges.bybit.checking_bybit_candles.VerificationCandles"
    )
    mock_verifi = mock_verification.return_value
    mock_verifi.verification.return_value = "Тестовый сигнал"
    on_signal = mocker.AsyncMock(side_effect=fake_on_signal)
    ###

    ### Запуск и передача нужных аргументов
    check = CheckingCoins_bybit(ws, dur)
    task = asyncio.create_task(check.checking_bybit(coins, on_signal))
    await asyncio.sleep(0)
    ###

    ### Проверки

    # Проверяем наличие подписки
    assert ws.kline_stream.call_count == 1

    # Проверяем наличие и содержимые аргументов kline_stream
    call_args = ws.kline_stream.call_args
    assert call_args.kwargs["symbol"] == ["BTCUSDT", "ETHUSDT"]
    assert call_args.kwargs["interval"] == "1"

    # Проверяем, что VerificationCandles была запущена один раз(аргументы отсутсвуют)
    mock_verification.assert_called_once_with()

    # Проверяем работу callback
    callback = ws.kline_stream.call_args.kwargs["callback"]
    callback("тест")  # Запускаем callback
    mock_verifi.verification.assert_called_once_with(
        "тест", "1"
    )  # Проверяем, что check.verification() была запущенна с определёнными аргументами

    await asyncio.wait_for(event.wait(), timeout=1)  # Ждёт событие
    on_signal.assert_awaited_once_with(
        "Тестовый сигнал"
    )  # Проверяем, что on_signal, была вызвана один раз
    ###

    # Останавливаем вечную функцию
    task.cancel()
    with pytest.raises(asyncio.CancelledError):
        await task


@pytest.mark.asyncio
async def test_get_coins_bybit(mocker):

    ### Настройка
    client = mocker.MagicMock()
    response = {
        "result": {
            "list": [
                {"symbol": "BTCUSDT", "quoteCoin": "USDT", "status": "Trading"},
                {"symbol": "ETHUSDT", "quoteCoin": "USDT", "status": "Trading"},
            ]
        }
    }
    client.get_instruments_info.return_value = response
    ###

    ### Запуск
    get_coins = GetBYBITCoins(client)
    result = await get_coins.get_coins_bybit()
    ###

    ### Проверка, что функция возварящает правильный список монет
    assert result == [
        {"symbol": "BTCUSDT", "quoteCoin": "USDT", "status": "Trading"},
        {"symbol": "ETHUSDT", "quoteCoin": "USDT", "status": "Trading"},
    ]  
    ###