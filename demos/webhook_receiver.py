"""Receive the supplier's webhook: check the signature, land the raw body, ignore duplicates."""

import hashlib
import hmac
import json
from http.server import BaseHTTPRequestHandler, HTTPServer
from pathlib import Path

from fde_lab import config

SECRET = (config.SUPPLIER_WEBHOOK_SECRET or "").encode()
OUT = Path(config.LANDING_DIR) / "webhooks"


class Webhook(BaseHTTPRequestHandler):
    def do_POST(self) -> None:
        body = self.rfile.read(int(self.headers["Content-Length"]))
        expected = "sha256=" + hmac.new(SECRET, body, hashlib.sha256).hexdigest()
        if not hmac.compare_digest(expected, self.headers.get("X-Supplier-Signature", "")):
            return self.reply(401, "bad signature")
        path = OUT / f"{json.loads(body)['event_id']}.json"
        if path.exists():
            return self.reply(200, "duplicate, ignored")
        OUT.mkdir(parents=True, exist_ok=True)
        path.write_bytes(body)  # land it unchanged; process it later
        return self.reply(200, f"stored {path}")

    def reply(self, status: int, text: str) -> None:
        self.send_response(status)
        self.end_headers()
        self.wfile.write((text + "\n").encode())


print("listening on http://localhost:8766/webhooks/supplier")
HTTPServer(("127.0.0.1", 8766), Webhook).serve_forever()
