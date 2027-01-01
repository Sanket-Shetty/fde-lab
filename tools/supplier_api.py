"""GreenLeaf Farms' supplier API (a local fake, for chapter 12). Standard library only.

Run:   python supplier_api.py            # http://localhost:8765
       python supplier_api.py --flaky    # every 3rd data request fails with 503
Push:  python supplier_api.py send-webhook http://localhost:8766/webhooks/supplier
"""

import base64
import hashlib
import hmac
import json
import os
import random
import secrets
import sys
import time
import urllib.request
from collections import deque
from datetime import UTC, datetime, timedelta
from http.server import BaseHTTPRequestHandler, ThreadingHTTPServer
from urllib.parse import parse_qs, urlparse

HOST = os.getenv("SUPPLIER_HOST", "127.0.0.1")  # in a container: 0.0.0.0
PORT = 8765
API_KEY = os.getenv("SUPPLIER_API_KEY", "fc-demo-key-123")
CLIENT_ID = os.getenv("SUPPLIER_CLIENT_ID", "freshcart")
CLIENT_SECRET = os.getenv("SUPPLIER_CLIENT_SECRET", "s3cret-demo")
WEBHOOK_SECRET = os.getenv("SUPPLIER_WEBHOOK_SECRET", "whsec_demo_123")
RATE_LIMIT, WINDOW = 10, 10.0  # 10 requests per 10 seconds
FLAKY = "--flaky" in sys.argv


def make_deliveries() -> list[dict]:
    """23 deliveries for 1-4 Nov 2026, always the same."""
    fixed = [
        ("D-501", "FC-01", "2026-11-03T05:30:00Z", [("TOM-1KG", 40, 32.5), ("ONI-1KG", 25, 28.0)]),
        ("D-502", "FC-03", "2026-11-03T11:10:00Z", [("MLK-1L", 120, 54.0)]),
        ("D-503", "FC-02", "2026-11-03T20:15:00Z", [("BRD-400G", 60, 40.0), ("EGG-12", 30, 84.0)]),
    ]
    prices = {"TOM-1KG": 32.5, "ONI-1KG": 28.0, "MLK-1L": 54.0, "BRD-400G": 40.0, "EGG-12": 84.0}
    rng = random.Random(12)
    start = datetime(2026, 11, 1, tzinfo=UTC)
    for n in range(504, 524):
        at = start + timedelta(minutes=rng.randrange(4 * 24 * 60))
        skus = rng.sample(sorted(prices), rng.randint(1, 3))
        items = [(s, rng.randrange(10, 130, 5), prices[s]) for s in skus]
        fixed.append((f"D-{n}", f"FC-0{rng.randint(1, 5)}", at.strftime("%Y-%m-%dT%H:%M:00Z"), items))
    rows = [
        {"delivery_id": d, "store_id": s, "delivered_at": at,
         "items": [{"sku": k, "qty": q, "unit_price": p} for k, q, p in items]}
        for d, s, at, items in fixed
    ]
    return sorted(rows, key=lambda r: r["delivered_at"])


DELIVERIES = make_deliveries()
TOKENS: dict[str, float] = {}  # access token -> expiry time
HITS: deque[float] = deque()  # request times, for the rate limit
COUNTER = {"data_requests": 0}


class Handler(BaseHTTPRequestHandler):
    server_version = "GreenLeafAPI/1.0"
    protocol_version = "HTTP/1.1"

    def send_json(self, status: int, body: dict, headers: dict | None = None) -> None:
        data = (json.dumps(body) + "\n").encode()
        self.send_response(status)
        self.send_header("Content-Type", "application/json")
        self.send_header("Content-Length", str(len(data)))
        for k, v in (headers or {}).items():
            self.send_header(k, v)
        self.end_headers()
        self.wfile.write(data)

    def log_message(self, fmt: str, *args: object) -> None:
        sys.stderr.write(f"[supplier] {self.command} {self.path} -> {args[1]}\n")

    def authorised(self) -> bool:
        if self.headers.get("X-API-Key") == API_KEY:
            return True
        auth = self.headers.get("Authorization", "")
        token = auth.removeprefix("Bearer ")
        return auth.startswith("Bearer ") and TOKENS.get(token, 0) > time.time()

    def rate_limited(self) -> dict | None:
        now = time.time()
        while HITS and HITS[0] <= now - WINDOW:
            HITS.popleft()
        if len(HITS) >= RATE_LIMIT:
            wait = max(1, int(HITS[0] + WINDOW - now + 0.999))
            return {"Retry-After": str(wait), "X-RateLimit-Limit": str(RATE_LIMIT),
                    "X-RateLimit-Remaining": "0"}
        HITS.append(now)
        return None

    def do_GET(self) -> None:
        url = urlparse(self.path)
        q = {k: v[0] for k, v in parse_qs(url.query).items()}
        if url.path == "/health":
            return self.send_json(200, {"status": "ok"})
        if not url.path.startswith("/v1/"):
            return self.send_json(404, {"error": "not_found"})
        if not self.authorised():
            return self.send_json(401, {"error": "unauthorized", "hint": "send X-API-Key or a Bearer token"},
                                  {"WWW-Authenticate": "Bearer"})
        limited = self.rate_limited()
        if limited:
            return self.send_json(429, {"error": "rate_limited"}, limited)
        left = {"X-RateLimit-Limit": str(RATE_LIMIT), "X-RateLimit-Remaining": str(RATE_LIMIT - len(HITS))}
        COUNTER["data_requests"] += 1
        if FLAKY and COUNTER["data_requests"] % 3 == 0:
            return self.send_json(503, {"error": "service_unavailable"})
        if url.path == "/v1/deliveries":
            since = q.get("since", "2026-11-01")
            limit = min(int(q.get("limit", 10)), 50)
            offset = json.loads(base64.urlsafe_b64decode(q["cursor"]))["offset"] if "cursor" in q else 0
            rows = [d for d in DELIVERIES if d["delivered_at"] >= since]
            page = rows[offset:offset + limit]
            more = offset + limit < len(rows)
            nxt = base64.urlsafe_b64encode(json.dumps({"offset": offset + limit}).encode()).decode()
            return self.send_json(200, {"data": page, "next_cursor": nxt if more else None}, left)
        if url.path.startswith("/v1/deliveries/"):
            did = url.path.rsplit("/", 1)[-1]
            match = [d for d in DELIVERIES if d["delivery_id"] == did]
            if match:
                return self.send_json(200, match[0], left)
            return self.send_json(404, {"error": "not_found", "delivery_id": did}, left)
        return self.send_json(404, {"error": "not_found"})

    def do_POST(self) -> None:
        if self.path != "/oauth/token":
            return self.send_json(405, {"error": "method_not_allowed"}, {"Allow": "GET"})
        body = self.rfile.read(int(self.headers.get("Content-Length", 0))).decode()
        form = {k: v[0] for k, v in parse_qs(body).items()}
        if form.get("grant_type") != "client_credentials":
            return self.send_json(400, {"error": "unsupported_grant_type"})
        if (form.get("client_id"), form.get("client_secret")) != (CLIENT_ID, CLIENT_SECRET):
            return self.send_json(401, {"error": "invalid_client"})
        token = secrets.token_urlsafe(24)
        TOKENS[token] = time.time() + 3600
        return self.send_json(200, {"access_token": token, "token_type": "Bearer", "expires_in": 3600})

    def do_DELETE(self) -> None:
        self.send_json(405, {"error": "method_not_allowed"}, {"Allow": "GET"})


def send_webhook(url: str) -> None:
    """Push one signed 'delivery.created' event, like the supplier would."""
    event = {"event_id": "evt_0001", "type": "delivery.created",
             "created_at": "2026-11-04T07:30:00Z", "data": DELIVERIES[-1]}
    body = json.dumps(event).encode()
    sig = hmac.new(WEBHOOK_SECRET.encode(), body, hashlib.sha256).hexdigest()
    req = urllib.request.Request(url, data=body, method="POST", headers={
        "Content-Type": "application/json", "X-Supplier-Signature": f"sha256={sig}"})
    with urllib.request.urlopen(req) as resp:
        print(resp.status, resp.read().decode())


if __name__ == "__main__":
    if len(sys.argv) > 2 and sys.argv[1] == "send-webhook":
        send_webhook(sys.argv[2])
    else:
        print(f"GreenLeaf supplier API on http://localhost:{PORT}" + ("  (flaky mode)" if FLAKY else ""))
        ThreadingHTTPServer((HOST, PORT), Handler).serve_forever()
