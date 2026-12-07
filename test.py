import asyncio
import json

import websockets


async def main():
    uri = "wss://fstream.binance.com/stream?streams=btcusdt@depth@100ms"

    async with websockets.connect(
        uri, open_timeout=30, ping_interval=20, ping_timeout=20
    ) as ws:
        print("Connected!")
        print("Waiting for messages...")

        while True:
            try:
                message = await asyncio.wait_for(ws.recv(), timeout=10)
                data = json.loads(message)

                print("MESSAGE RECEIVED:")
                print(data)

            except TimeoutError:
                print("No messages for 10 seconds")


asyncio.run(main())
