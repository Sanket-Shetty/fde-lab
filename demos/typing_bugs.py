from fde_lab.ingest import read_orders
from fde_lab.models import Order


def city_total(orders: list[Order], city: str) -> float:
    return sum(o.amount for o in orders if o.city == city)


def first_order_id(orders: list[Order]) -> int:
    for o in orders:
        return o.order_id


rows = read_orders("data/freshcart_raw/orders")
print(city_total(rows, "Pune"))
