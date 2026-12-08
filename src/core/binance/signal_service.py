PERCENT_FOR_ALERT_1M = 0.5
PERCENT_FOR_ALERT_5M = 5.0

from src.core.value_objects.candle import Candle

class SignalService:


    PERCENT_FOR_ALERT_1M = 2.5
    PERCENT_FOR_ALERT_5M = 5.0

    def check_candle(self, candle: Candle) -> str | None:

        if candle.interval == "1m":
            percent = self.PERCENT_FOR_ALERT_1M
        elif candle.interval == "5m":
            percent = self.PERCENT_FOR_ALERT_5M
        else:
            return None

        if candle.interval == '1m':
            if candle.change >= percent:
                signal = f"🟢BINANCE: {candle.symbol} выросла на {candle.change:.2f}% за 1 минуту\n📈Цена: {candle.close}"
                return signal

            elif candle.change <= -percent:
                signal = f"🔴BINANCE: {candle.symbol} упала на {candle.change:.2f}% за 1 минуту\n📉Цена: {candle.close}"
                return signal

        else:
            if candle.change >= percent:
                signal = f"🚨BINANCE:\n{candle.symbol} выросла на {candle.change:.2f}% за 5 минут\n📈Цена: {candle.close}\n"
                return signal

            elif candle.change <= -percent:
                signal = f"🚨BINANCE:\n{candle.symbol} упала на {candle.change:.2f}% за 5 минут\n📉Цена: {candle.close}\n"
                return signal


