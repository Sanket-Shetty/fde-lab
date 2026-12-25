"""httpx: an HTTP client for Python."""

import httpx

from fde_lab import config

headers = {"X-API-Key": config.SUPPLIER_API_KEY or ""}
with httpx.Client(base_url=config.SUPPLIER_API_URL, headers=headers, timeout=10.0) as client:
    resp = client.get("/v1/deliveries/D-501")
    print(resp.status_code, resp.headers["content-type"], resp.headers["x-ratelimit-remaining"])
    delivery = resp.json()  # JSON text -> Python dict
    print(delivery["store_id"], [item["sku"] for item in delivery["items"]])

    resp = client.get("/v1/deliveries/D-999")
    print(resp.status_code, resp.json())
    resp.raise_for_status()  # turns 4xx / 5xx into an exception
