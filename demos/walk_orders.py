"""Read every order through the API, page by page, like a customer's program would."""

import httpx

from fde_lab import config

after, pages, orders = 0, 0, []
with httpx.Client(
    base_url="http://localhost:8000", headers={"X-API-Key": config.METRICS_API_KEY}
) as api:
    while after is not None:
        r = api.get("/v1/orders", params={"after": after, "limit": 200})
        page = r.raise_for_status().json()
        orders += [o["order_id"] for o in page["items"]]
        after, pages = page["next_after"], pages + 1
print(pages, "pages,", len(orders), "orders,", len(set(orders)), "different")
