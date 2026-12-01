"""Partner Call Console: a white-label partner's test website for the API.

Like a real partner, the API key stays on this server: the page calls this
server's /api/..., which adds the key and forwards to the API. Signed
events arrive at /webhook, are checked against the signing secret, and the
page shows them from /events.

Settings come from .env next to this file (copy .env.example to .env):
    LUCY_API_BASE        the API address, from the partner portal's API access page (Base address)
    LUCY_API_KEY         your API key (lucy_sk_…), from the partner portal's API access page
    LUCY_WEBHOOK_SECRET  the events signing secret (whsec_…), from the same page
    LUCY_COMPANY_ID      the company selected when the page opens (optional)
    LUCY_AGENT_ID        the agent selected when the page opens (optional)
    PORT                 where this site listens (default 8790)

Run:  python server.py      then open http://127.0.0.1:<PORT>
"""

import hashlib
import hmac
import json
import os
import sys
import time
import urllib.error
import urllib.request
from collections import deque
from http.server import BaseHTTPRequestHandler, ThreadingHTTPServer
from pathlib import Path

HERE = Path(__file__).resolve().parent


def load_env(path: Path) -> None:
    """KEY=value lines from .env into the environment (values already set win)."""
    if not path.exists():
        return
    for line in path.read_text(encoding="utf-8").splitlines():
        line = line.strip()
        if not line or line.startswith("#") or "=" not in line:
            continue
        key, value = line.split("=", 1)
        os.environ.setdefault(key.strip(), value.strip().strip('"').strip("'"))


load_env(HERE / ".env")

API_BASE = os.getenv("LUCY_API_BASE", "").rstrip("/")
API_KEY = os.getenv("LUCY_API_KEY", "")
WEBHOOK_SECRET = os.getenv("LUCY_WEBHOOK_SECRET", "")
COMPANY_ID = os.getenv("LUCY_COMPANY_ID", "")
AGENT_ID = os.getenv("LUCY_AGENT_ID", "")
PORT = int(os.getenv("PORT", "8790"))

if not API_BASE or not API_KEY:
    sys.exit("Set LUCY_API_BASE and LUCY_API_KEY in .env (copy .env.example to .env).")

EVENTS: deque = deque(maxlen=300)


def signature_ok(header: str, body: bytes) -> bool:
    if not WEBHOOK_SECRET:
        return False
    try:
        parts = dict(p.split("=", 1) for p in header.split(","))
        stamp = int(parts["t"])
    except (KeyError, ValueError):
        return False
    if abs(time.time() - stamp) > 300:
        return False
    expected = hmac.new(WEBHOOK_SECRET.encode(), f"{stamp}.".encode() + body, hashlib.sha256).hexdigest()
    return hmac.compare_digest(expected, parts.get("v1", ""))


class Handler(BaseHTTPRequestHandler):
    def log_message(self, fmt, *args):  # quiet
        pass

    def _send(self, status: int, body: bytes, kind: str = "application/json"):
        self.send_response(status)
        self.send_header("Content-Type", kind)
        self.send_header("Content-Length", str(len(body)))
        self.send_header("Cache-Control", "no-store")
        self.end_headers()
        self.wfile.write(body)

    def _body(self) -> bytes:
        length = int(self.headers.get("Content-Length") or 0)
        return self.rfile.read(length) if length else b""

    def _proxy(self, method: str):
        url = API_BASE + self.path[len("/api"):]
        data = self._body() if method in ("POST", "PATCH") else None
        request = urllib.request.Request(url, data=data, method=method, headers={
            "Authorization": f"Bearer {API_KEY}", "Content-Type": "application/json"})
        try:
            with urllib.request.urlopen(request, timeout=30) as response:
                self._send(response.status, response.read())
        except urllib.error.HTTPError as err:
            self._send(err.code, err.read())
        except Exception as exc:
            self._send(502, json.dumps({"error": {"code": "unreachable", "message": str(exc)}}).encode())

    def do_GET(self):
        if self.path in ("/", "/index.html"):
            return self._send(200, (HERE / "index.html").read_bytes(), "text/html; charset=utf-8")
        if self.path == "/events":
            return self._send(200, json.dumps(list(EVENTS)).encode())
        if self.path == "/info":
            return self._send(200, json.dumps({"api_base": API_BASE, "company_id": COMPANY_ID,
                                               "agent_id": AGENT_ID}).encode())
        if self.path.startswith("/api/"):
            return self._proxy("GET")
        self._send(404, b'{"error":"not found"}')

    def do_POST(self):
        if self.path == "/webhook":
            body = self._body()
            ok = signature_ok(self.headers.get("X-Lucy-Signature", ""), body)
            try:
                event = json.loads(body or b"{}")
            except ValueError:
                event = {}
            EVENTS.appendleft({"received_at": time.strftime("%H:%M:%S"), "signature_ok": ok,
                               "type": event.get("type"), "data": event.get("data")})
            return self._send(200 if ok else 401, b'{"ok":true}' if ok else b'{"ok":false}')
        if self.path.startswith("/api/"):
            return self._proxy("POST")
        self._send(404, b'{"error":"not found"}')

    def do_PATCH(self):
        self._proxy("PATCH") if self.path.startswith("/api/") else self._send(404, b"{}")

    def do_DELETE(self):
        self._proxy("DELETE") if self.path.startswith("/api/") else self._send(404, b"{}")


if __name__ == "__main__":
    print(f"Partner Call Console on http://127.0.0.1:{PORT}")
    ThreadingHTTPServer(("127.0.0.1", PORT), Handler).serve_forever()
