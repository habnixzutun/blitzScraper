import json

import rel
import websocket

from src.repositories import MeasurementRepository
from src.services.decode_service import decode

db = MeasurementRepository()


def on_message(ws, message):
    decoded = decode(message)
    print(decoded)
    data = json.loads(decoded)
    db.add_row(data)


def on_error(ws, error):
    print(error)


def on_close(ws, close_status_code, close_msg):
    print("### closed ###")


def on_open(ws):
    print("### opened ###")
    ws.send('{"a":111}')


def start_websocket():
    """Startet die WebSocket-Verbindung zu Blitzortung."""
    print("Connecting...")

    # websocket.enableTrace(True)
    ws = websocket.WebSocketApp("wss://ws1.blitzortung.org/",
                                on_open=on_open,
                                on_message=on_message,
                                on_error=on_error,
                                on_close=on_close)
    ws.run_forever(dispatcher=rel,
                   reconnect=5)
    rel.signal(2, rel.abort)
    rel.dispatch()
