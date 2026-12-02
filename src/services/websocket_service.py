import json

import rel
import websocket

from src.repositories.blitz_repository import BlitzRepository
from src.services.decode_service import decode

repo = BlitzRepository()


def on_message(ws: websocket.WebSocketApp, message: str) -> None:
    decoded = decode(message)
    data = json.loads(decoded)
    repo.add_measurement(data)


def on_error(ws: websocket.WebSocketApp, error: Exception) -> None:
    print(error)


def on_close(ws: websocket.WebSocketApp, close_status_code: int, close_msg: str) -> None:
    print("### closed ###")


def on_open(ws: websocket.WebSocketApp) -> None:
    print("### opened ###")
    ws.send('{"a":111}')


def start_websocket() -> None:
    """Startet die WebSocket-Verbindung zu Blitzortung."""
    print("Connecting...")

    ws = websocket.WebSocketApp(
        "wss://ws1.blitzortung.org/",
        on_open=on_open,
        on_message=on_message,
        on_error=on_error,
        on_close=on_close,
    )
    ws.run_forever(dispatcher=rel, reconnect=5)
    rel.signal(2, rel.abort)
    rel.dispatch()
