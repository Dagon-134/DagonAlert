import pytest

from src.infrastructure.exchanges.binance.binance_client import BinanceClient


@pytest.fixture
def mock_binance_client(mocker):

    mock_connect = mocker.patch(
        "src.infrastructure.exchanges.binance.binance_client.websockets.connect"
    )

    mock_ws = mocker.MagicMock()
    mock_ws.send = mocker.AsyncMock()

    ws_context = mocker.MagicMock()
    ws_context.__aenter__ = mocker.AsyncMock(return_value=mock_ws)
    ws_context.__aexit__ = mocker.AsyncMock(return_value=None)

    mock_connect.return_value = ws_context

    coins = [mocker.MagicMock(symbol="BTCUSDT"), mocker.MagicMock(symbol="ETHUSDT")]

    binance = BinanceClient(ws="fake_connection", dur=5)

    return binance, mock_connect, mock_ws, coins
