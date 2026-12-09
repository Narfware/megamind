import json
import threading
from datetime import UTC, datetime
from http.server import BaseHTTPRequestHandler, ThreadingHTTPServer
from urllib.parse import parse_qsl, urlsplit

CANDLE_DURATION_MS = 3_599_999


def kline(open_time: datetime) -> list[object]:
    """Una vela con la forma de Binance: precios como texto y openTime en ms."""
    open_ms = int(open_time.replace(tzinfo=UTC).timestamp() * 1000)
    return [
        open_ms,
        "99.5",
        "102.0",
        "97.0",
        "100.0",
        "1000.0",
        open_ms + CANDLE_DURATION_MS,
        "0",
        0,
        "0",
        "0",
        "0",
    ]


class FakeBinance:
    """Servidor HTTP local que imita `GET /api/v3/klines` de Binance. Sin red real."""

    def __init__(self) -> None:
        self.klines: list[list[object]] = []
        self.symbols = {"BTCUSDT"}
        self.requests: list[dict[str, str]] = []
        # Si se fija, todas las peticiones responden con este (estado, cuerpo)
        self.failure: tuple[int, bytes] | None = None
        self._server = ThreadingHTTPServer(("127.0.0.1", 0), self._handler())
        self._thread = threading.Thread(target=self._server.serve_forever, daemon=True)

    @property
    def base_url(self) -> str:
        host, port = self._server.server_address[:2]
        return f"http://{host}:{port}"

    def start(self) -> None:
        self._thread.start()

    def stop(self) -> None:
        self._server.shutdown()
        self._server.server_close()

    def answer(self, query: dict[str, str]) -> tuple[int, bytes]:
        if self.failure is not None:
            return self.failure
        if query["symbol"] not in self.symbols:
            return 400, json.dumps({"code": -1121, "msg": "Invalid symbol."}).encode()
        start, end = int(query["startTime"]), int(query["endTime"])
        page = [kline for kline in self.klines if start <= kline[0] <= end]
        return 200, json.dumps(page[: int(query["limit"])]).encode()

    def _handler(self) -> type[BaseHTTPRequestHandler]:
        fake = self

        class Handler(BaseHTTPRequestHandler):
            def do_GET(self) -> None:
                query = dict(parse_qsl(urlsplit(self.path).query))
                fake.requests.append(query)
                status, payload = fake.answer(query)
                self.send_response(status)
                self.send_header("Content-Type", "application/json")
                self.send_header("Content-Length", str(len(payload)))
                self.end_headers()
                self.wfile.write(payload)

            def log_message(self, format: str, *args: object) -> None:
                pass

        return Handler
