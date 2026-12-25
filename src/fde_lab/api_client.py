"""Pull deliveries from the supplier API and land every page unchanged.

Auth: OAuth 2.0 client credentials -> Bearer token. Pagination: next_cursor.
Retries: 429, 5xx and network errors, with exponential backoff (or Retry-After).
"""

import argparse
import json
import logging
import random
import time
from collections.abc import Callable, Iterator
from datetime import UTC, datetime
from pathlib import Path

import httpx

from fde_lab import config

log = logging.getLogger(__name__)

RETRY_STATUSES = {429, 500, 502, 503, 504}  # errors that may go away by themselves
Params = dict[str, str | int]


def get_token(client: httpx.Client, client_id: str, client_secret: str) -> str:
    """OAuth 2.0 client credentials: trade our id and secret for a short-lived token."""
    form = {"grant_type": "client_credentials", "client_id": client_id}
    resp = client.post("/oauth/token", data=form | {"client_secret": client_secret})
    resp.raise_for_status()
    return str(resp.json()["access_token"])


def backoff(attempt: int, base: float = 0.5, cap: float = 30.0) -> float:
    """Exponential backoff with jitter: about 0.5, 1, 2, 4 ... seconds."""
    return min(cap, base * 2 ** (attempt - 1)) * random.uniform(0.8, 1.2)


def get_with_retry(
    client: httpx.Client,
    url: str,
    params: Params,
    max_attempts: int = 5,
    sleep: Callable[[float], None] = time.sleep,
) -> httpx.Response:
    """GET with retries for temporary failures. Anything else fails at once."""
    for attempt in range(1, max_attempts + 1):
        try:
            resp = client.get(url, params=params)
        except httpx.TransportError as err:  # timeout, connection refused, ...
            if attempt == max_attempts:
                raise
            reason, wait = type(err).__name__, backoff(attempt)
        else:
            if resp.status_code not in RETRY_STATUSES or attempt == max_attempts:
                return resp.raise_for_status()  # 2xx passes; 401, 404 ... raise
            reason = str(resp.status_code)
            wait = float(resp.headers.get("Retry-After", backoff(attempt)))
        log.warning("attempt %d: %s, retrying in %.1f s", attempt, reason, wait)
        sleep(wait)
    raise AssertionError("unreachable")


def fetch_pages(
    client: httpx.Client, since: str, limit: int = 10, sleep: Callable[[float], None] = time.sleep
) -> Iterator[httpx.Response]:
    """Yield one raw response per page, following next_cursor until it is null."""
    params: Params = {"since": since, "limit": limit}
    while True:
        resp = get_with_retry(client, "/v1/deliveries", params, sleep=sleep)
        yield resp
        cursor = resp.json()["next_cursor"]
        if cursor is None:
            return
        params["cursor"] = cursor


def land(pages: Iterator[httpx.Response], out_dir: Path) -> tuple[int, int]:
    """Write each page's bytes exactly as received, plus a manifest. Returns (pages, records)."""
    out_dir.mkdir(parents=True, exist_ok=True)
    manifest: list[dict[str, str | int]] = []
    total = 0
    for n, resp in enumerate(pages, start=1):
        path = out_dir / f"page_{n:03d}.json"
        path.write_bytes(resp.content)  # unchanged: no parsing, no cleaning
        records = len(resp.json()["data"])
        total += records
        manifest.append({"file": path.name, "url": str(resp.url), "records": records})
        log.info("page %d: %d deliveries -> %s", n, records, path.name)
    (out_dir / "_manifest.json").write_text(json.dumps(manifest, indent=2) + "\n")
    return len(manifest), total


def main() -> None:
    parser = argparse.ArgumentParser(description="Land supplier deliveries from the API.")
    parser.add_argument("--since", default="2026-11-01", help="first delivery date to fetch")
    args = parser.parse_args()
    logging.basicConfig(level=config.LOG_LEVEL, format="%(levelname)s %(message)s")
    logging.getLogger("httpx").setLevel(logging.WARNING)  # skip httpx's line per request
    if not (config.SUPPLIER_CLIENT_ID and config.SUPPLIER_CLIENT_SECRET):
        raise SystemExit("Set SUPPLIER_CLIENT_ID and SUPPLIER_CLIENT_SECRET in .env")

    run_id = datetime.now(UTC).strftime("%Y-%m-%dT%H%M%SZ")
    out_dir = Path(config.LANDING_DIR) / "supplier_api" / f"run={run_id}"
    with httpx.Client(base_url=config.SUPPLIER_API_URL, timeout=10.0) as client:
        token = get_token(client, config.SUPPLIER_CLIENT_ID, config.SUPPLIER_CLIENT_SECRET)
        client.headers["Authorization"] = f"Bearer {token}"
        pages, records = land(fetch_pages(client, args.since), out_dir)
    log.info("landed %d pages, %d deliveries -> %s", pages, records, out_dir)
