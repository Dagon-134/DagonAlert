import json

import pytest

from src.core.value_objects.glass import Glass
from src.infrastructure.exchanges.binance.checking import CheckingBinance
from src.infrastructure.exchanges.binance.get_binance_coins import GetCoins
from src.infrastructure.exchanges.binance.get_ticker24h import Ticker24h
from src.infrastructure.exchanges.binance.order_book_scanner import OrderBookScanner


@pytest.mark.asyncio
async def test_binance_client(mock_binance_client, mocker):
    binance, mock_connect, mock_ws, coins = mock_binance_client

    mock_ws.__aiter__.return_value = [
        json.dumps(
            {
                "data": {
                    "s": "BTCUSDT",
                    "k": {"i": "5m", "o": "100", "c": "110", "x": True},
                }
            }
        )
    ]

    candles = []

    async for candle in binance.checking_binance(coins):
        candles.append(candle)

    assert len(candles) == 1
    assert candles[0].symbol == "BTCUSDT"
    assert candles[0].change == 10.0

    mock_connect.assert_called_once_with("fake_connection")
    mock_ws.send.assert_awaited_once()


@pytest.mark.asyncio
async def test_get_changes(mocker):

    coins = [mocker.MagicMock(symbol="BTCUSDT")]

    mock_client_class = mocker.patch(
        "src.infrastructure.exchanges.binance.checking.BinanceClient"
    )

    mock_client = mocker.MagicMock()
    mock_client_class.return_value = mock_client

    # Проверка №1: изменение ценны проходжит порог для алерта
    candle = mocker.MagicMock()
    candle.symbol = "BTCUSDT"
    candle.interval = "1m"
    candle.change = 3.0
    candle.close = "100"

    async def fake_checking_binance(coin):
        if candle.change > 2.5:
            yield candle

    on_signal = mocker.AsyncMock()

    mock_client.checking_binance = fake_checking_binance

    checking = CheckingBinance(coins, 1)

    await checking.get_changes(on_signal)

    on_signal.assert_awaited_once_with(
        f"🟢BINANCE: {candle.symbol} выросла на {candle.change:.2f}% за 1 минуту\n📈Цена: {candle.close}"
    )

    # Проверка №2: изменение не проходит порог для алерта
    candle2 = mocker.MagicMock()
    candle2.symbol = "BTCUSDT"
    candle2.interval = "1m"
    candle2.change = 1.0
    candle2.close = "100"

    async def fake_checking_binance2(coin):
        if candle2.change > 2.5:
            yield candle

    on_signal2 = mocker.AsyncMock()

    mock_client.checking_binance = fake_checking_binance2

    checking2 = CheckingBinance(coins, 1)

    await checking2.get_changes(on_signal)
    on_signal2.assert_not_awaited()


@pytest.mark.asyncio
async def test_get_coing(mocker):

    client = mocker.MagicMock()

    # Проверка №1: получили список монет, отсортировали
    response = mocker.MagicMock()
    data = mocker.MagicMock()
    client.rest_api.exchange_information.return_value = response
    response.data.return_value = data
    data.symbols = [
        mocker.MagicMock(
            symbol="BTCUSDT", quote_asset="USDT", contract_type="PERPETUAL"
        ),
        mocker.MagicMock(
            symbol="ETHUSDT", quote_asset="USDT", contract_type="PERPETUAL"
        ),
    ]

    get_coins = GetCoins(client)

    result = get_coins.get_coins()
    if result is None:
        return
    assert len(result) == 2
    assert result[0].symbol == "BTCUSDT"
    assert result[0].quote_asset == "USDT"
    assert result[1].symbol == "ETHUSDT"
    assert result[1].contract_type == "PERPETUAL"

    # Првоерка №2: список монет оказался пустым -> получаем None
    response2 = mocker.MagicMock()
    data2 = mocker.MagicMock()
    client.rest_api.exchange_information.return_value = response2
    response2.data.return_value = data2
    data2.symbols = []

    get_coins2 = GetCoins(client)

    result2 = get_coins2.get_coins()
    assert result2 is None


@pytest.mark.asyncio
async def test_get_ticker(mocker):

    client = mocker.MagicMock()
    response = mocker.MagicMock()
    data = mocker.MagicMock()
    tickers = [
        mocker.MagicMock(
            symbol="BTCUSDT", quote_asset="USDT", contract_type="PERPETUAL", change=3.0
        ),
        mocker.MagicMock(
            symbol="ETHUSDT", quote_asset="USDT", contract_type="PERPETUAL", change=4.5
        ),
    ]

    client.rest_api.ticker24hr_price_change_statistics.return_value = response
    response.data.return_value = data
    data.actual_instance = tickers

    ticker = Ticker24h(client)

    result = ticker.get_ticker()

    assert len(result) == 2
    assert result[0].symbol == "BTCUSDT"
    assert result[0].quote_asset == "USDT"
    assert result[0].change == 3.0
    assert result[1].symbol == "ETHUSDT"
    assert result[1].contract_type == "PERPETUAL"
    assert result[1].change == 4.5


@pytest.mark.asyncio
async def test_get_order_book(mocker):

    client = mocker.MagicMock()

    bids = [
        [100.0, 2.5],
        [99.0, 3.0],
    ]

    asks = [
        [101.0, 1.5],
        [102.0, 4.0],
    ]

    mock_response = mocker.MagicMock()
    mock_response.data.return_value.bids = bids
    mock_response.data.return_value.asks = asks

    client.rest_api.order_book.return_value = mock_response

    scanner = OrderBookScanner(client)
    result = scanner.get_order_book("BTCUSDT")

    assert isinstance(result, Glass)
    assert result.symbol == "BTCUSDT"
    assert result.bids == bids
    assert result.asks == asks


@pytest.mark.asyncio
async def test_scan_symbols(mocker):

    # Настраиваем
    client = mocker.MagicMock()

    symbols = [
        mocker.Mock(symbol="BTCUSDT"),
        mocker.Mock(symbol="ETHUSDT"),
        mocker.Mock(symbol="SOLUSDT"),
    ]

    # Запускаем функцию
    scanner = OrderBookScanner(client)

    mock_get_order_book = mocker.patch.object(
        scanner,
        "get_order_book",
        side_effect=symbols,
    )

    result = await scanner.scan_symbols(symbols)

    # Проверяем результат
    assert result == symbols
    assert mock_get_order_book.call_count == 3
    mock_get_order_book.assert_has_calls([
        mocker.call("BTCUSDT"),
        mocker.call("ETHUSDT"),
        mocker.call("SOLUSDT"),
    ])

    