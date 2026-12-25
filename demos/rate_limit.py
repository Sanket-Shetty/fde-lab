"""Hit the API 12 times in a row and watch the rate limit kick in."""

import httpx

from fde_lab import config

headers = {"X-API-Key": config.SUPPLIER_API_KEY or ""}
with httpx.Client(base_url=config.SUPPLIER_API_URL, headers=headers, timeout=10.0) as client:
    for n in range(1, 13):
        resp = client.get("/v1/deliveries/D-501")
        left = resp.headers.get("x-ratelimit-remaining")
        wait = resp.headers.get("retry-after", "-")
        print(f"request {n:>2}: {resp.status_code}  remaining={left}  retry-after={wait}")
