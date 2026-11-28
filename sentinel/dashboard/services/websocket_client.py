"""
SENTINEL Dashboard WebSocket Client.
Provides non-blocking, background thread telemetry streaming from FastAPI backend
with automatic reconnect and seamless standalone fallback.
"""

import json
import threading
import time
from typing import Dict, Any, Optional
from loguru import logger

try:
    import websocket
    HAS_WEBSOCKET_LIB = True
except ImportError:
    HAS_WEBSOCKET_LIB = False


class SentinelWebSocketClient:
    """Thread-safe WebSocket telemetry client for Streamlit dashboard."""

    def __init__(self, ws_url: str = "ws://localhost:8000/ws/telemetry"):
        self.ws_url = ws_url
        self._latest_telemetry: Dict[str, Any] = {}
        self._is_connected: bool = False
        self._lock = threading.Lock()
        self._thread: Optional[threading.Thread] = None
        self._stop_event = threading.Event()
        self._ws_app = None

    def start(self):
        """Start background connection thread if not already running."""
        if not HAS_WEBSOCKET_LIB:
            return
        if self._thread and self._thread.is_alive():
            return
        self._stop_event.clear()
        self._thread = threading.Thread(target=self._run_loop, daemon=True, name="SentinelWSClientThread")
        self._thread.start()

    def stop(self):
        """Stop background connection."""
        self._stop_event.set()
        if self._ws_app:
            try:
                self._ws_app.close()
            except Exception:
                pass
        self._is_connected = False

    def is_connected(self) -> bool:
        return self._is_connected

    def get_latest(self) -> Dict[str, Any]:
        with self._lock:
            return dict(self._latest_telemetry)

    def _run_loop(self):
        while not self._stop_event.is_set():
            try:
                def on_message(ws, message):
                    try:
                        data = json.loads(message)
                        with self._lock:
                            self._latest_telemetry = data
                    except Exception:
                        pass

                def on_open(ws):
                    self._is_connected = True

                def on_close(ws, close_status_code, close_msg):
                    self._is_connected = False

                def on_error(ws, error):
                    self._is_connected = False

                self._ws_app = websocket.WebSocketApp(
                    self.ws_url,
                    on_open=on_open,
                    on_message=on_message,
                    on_close=on_close,
                    on_error=on_error,
                )
                self._ws_app.run_forever(ping_interval=15, ping_timeout=5)
            except Exception:
                self._is_connected = False
            
            # Reconnection backoff
            time.sleep(3.0)


# Module singleton
_ws_client: Optional[SentinelWebSocketClient] = None
_client_lock = threading.Lock()


def get_websocket_client(ws_url: str = "ws://localhost:8000/ws/telemetry") -> SentinelWebSocketClient:
    global _ws_client
    with _client_lock:
        if _ws_client is None:
            _ws_client = SentinelWebSocketClient(ws_url)
            _ws_client.start()
        return _ws_client
