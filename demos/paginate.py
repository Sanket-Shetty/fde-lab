"""Follow next_cursor until the API says there are no more pages."""

import httpx

from fde_lab import config

headers = {"X-API-Key": config.SUPPLIER_API_KEY or ""}
with httpx.Client(base_url=config.SUPPLIER_API_URL, headers=headers, timeout=10.0) as client:
    params: dict[str, str | int] = {"since": "2026-11-01", "limit": 10}
    total = 0
    while True:
        body = client.get("/v1/deliveries", params=params).raise_for_status().json()
        total += len(body["data"])
        print(f"{len(body['data']):>2} deliveries, next_cursor={body['next_cursor']}")
        if body["next_cursor"] is None:
            break
        params["cursor"] = body["next_cursor"]
    print("total:", total)
