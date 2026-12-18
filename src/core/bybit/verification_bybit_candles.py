PERCENT_FOR_ALERT_1M = 2.0
PERCENT_FOR_ALERT_5M = 4.5

class VerificationCandles:

    def verification(self, message, dur):
        if message["data"][0]["confirm"]:
            close_price = float(message["data"][0]["close"])
            open_price = float(message["data"][0]["open"])
            res = ((close_price - open_price) / open_price) * 100
            if dur == 1:
                if res > PERCENT_FOR_ALERT_1M:
                    return f"🟢BYBIT:\n{message['topic'].replace('kline.1.', '')} выросла на {res:.2f}% за {dur} минуту\n📈Цена: {message['data'][0]['close']}"
                elif res < -PERCENT_FOR_ALERT_1M:
                    return f"🔴BYBIT:\n{message['topic'].replace('kline.1.', '')} упала на {res:.2f}% за {dur} минуту\n📉Цена: {message['data'][0]['close']}"
                else: 
                    return None
            else:
                if res > PERCENT_FOR_ALERT_5M:
                    return f"🚨BYBIT:\n{message['topic'].replace('kline.5.', '')} выросла на {res:.2f}% за {dur} минуту\n📈Цена: {message['data'][0]['close']}"
                elif res < -PERCENT_FOR_ALERT_5M:
                    return f"🚨BYBIT:\n{message['topic'].replace('kline.5.', '')} упала на {res:.2f}% за {dur} минуту\n📉Цена: {message['data'][0]['close']}"
                else: 
                    return None
