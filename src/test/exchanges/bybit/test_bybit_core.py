import pytest

from src.core.bybit.verification_bybit_candles import VerificationCandles


@pytest.fixture
def verification():
    return VerificationCandles()


@pytest.mark.parametrize(
    "dur, open_price, close_price, expected",
    [
        # Рост за 1 минуту
        (1, 100, 103, "🟢BYBIT:\nBTCUSDT выросла на 3.00% за 1 минуту\n📈Цена: 103"),

        # Падение за 1 минуту
        (1, 100, 97, "🔴BYBIT:\nBTCUSDT упала на -3.00% за 1 минуту\n📉Цена: 97"),

        # Рост за 5 минут
        (5, 100, 106, "🚨BYBIT:\nBTCUSDT выросла на 6.00% за 5 минуту\n📈Цена: 106"),

        # Падение за 5 минут
        (5, 100, 94, "🚨BYBIT:\nBTCUSDT упала на -6.00% за 5 минуту\n📉Цена: 94"),

        # Нет сигнала за 1 минуту
        (1, 100, 101, None),

        # Нет сигнала за 5 минут
        (5, 100, 103, None),
    ],
)

@pytest.mark.asyncio
async def test_verification(
    verification,
    dur,
    open_price,
    close_price,
    expected,
):
    message = {
        "topic": "kline.1.BTCUSDT" if dur == 1 else "kline.5.BTCUSDT",
        "data": [
            {
                "confirm": True,
                "open": str(open_price),
                "close": str(close_price),
            }
        ],
    }

    result = verification.verification(message, dur)

    assert result == expected