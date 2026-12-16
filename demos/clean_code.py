from fde_lab.models import Order


def f(d):
    t = 0
    for x in d:
        if x["status"] == "delivered":
            if x["amount"] != None:  # noqa: E711
                if x["amount"] > 0:
                    t = t + x["amount"]
    return t


def delivered_revenue(orders: list[Order]) -> float:
    """Sum the amounts of delivered orders that have an amount."""
    return sum(o.amount for o in orders if o.is_revenue)


rows = [
    {"order_id": "1001", "order_date": "2026-11-01", "customer_id": "C035", "store_id": "FC-01",
     "city": "Mumbai", "status": "delivered", "amount": "215.00"},
    {"order_id": "1002", "order_date": "2026-11-01", "customer_id": "C014", "store_id": "FC-04",
     "city": "New Delhi", "status": "delivered", "amount": ""},
]
orders = [Order.model_validate(r) for r in rows]
print(f([o.model_dump() for o in orders]))
print(delivered_revenue(orders))
