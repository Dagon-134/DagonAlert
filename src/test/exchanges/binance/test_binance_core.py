import pytest

from src.core.binance.get_answer_for_scan import get_answer
from src.core.binance.get_top_high_low_binance_coins_24h import TopHighLow
from src.core.binance.signal_service import SignalService


@pytest.mark.asyncio
async def test_get_answer(mocker):

    # Подготовка аргумента функции
    arg = [
        [
            mocker.MagicMock(symbol="BTCUSDT", densities=[mocker.MagicMock(price="500", density=5000.0)]),
            mocker.MagicMock(symbol="ETHUSDT", densities=[mocker.MagicMock(price="100", density=1000.0)])
        ]
    ]

    # Запуск функции
    result = get_answer(arg)

    # Проверка, что дошёл корректный результат
    assert result == "⚡️Список плотностей:\n\nBTCUSDT цена: 500 плотность: 5,000$\nETHUSDT цена: 100 плотность: 1,000$"


@pytest.mark.asyncio
async def test_top_high_low(mocker):

    # Подготовка аргумента функции
    tickers = [
        mocker.MagicMock(symbol="BTCUSDT", price_change_percent="2.5"),
        mocker.MagicMock(symbol="ETHUSDT", price_change_percent="-3.4")
    ]

    # Запуск функции
    top = TopHighLow()
    result = top.get_top(tickers)

    # Проверка, что дошёл корректный результат
    assert result == "ТОП 10 роста и падения:\nBTCUSDT || 2.5%\nETHUSDT || -3.4%\n\nBTCUSDT || 2.5%\nETHUSDT || -3.4%"


@pytest.mark.asyncio
async def test_signal_service(mocker):

    # Подготовка аргументов функций
    candle_1m = mocker.MagicMock(symbol="BTCUSDT", interval="1m", change=3.0, close=100.0)
    candle_5m = mocker.MagicMock(symbol="ETHUSDT", interval="5m", change=-6.75, close=35.0)

    # Запуск функций
    service = SignalService()
    result_1m = service.check_candle(candle_1m)
    result_5m = service.check_candle(candle_5m)

    # Проверка, что дошли корректные результаты
    assert result_1m == "🟢BINANCE: BTCUSDT выросла на 3.00% за 1 минуту\n📈Цена: 100.0"
    assert result_5m == "🚨BINANCE:\nETHUSDT упала на -6.75% за 5 минут\n📉Цена: 35.0"