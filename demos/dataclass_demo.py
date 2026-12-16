from dataclasses import asdict, dataclass, field
from datetime import date


@dataclass
class Order:
    order_id: int
    order_date: date
    city: str
    amount: float | None = None
    tags: list[str] = field(default_factory=list)


a = Order(1001, date(2026, 11, 1), "Mumbai", 215.0)
b = Order(1001, date(2026, 11, 1), "Mumbai", 215.0)
print(a)
print(a == b)
a.tags.append("first-order")
print(asdict(a))
print(Order(1002, "not a date", 42))  # no validation!


@dataclass(frozen=True)
class Store:
    store_id: str
    city: str


s = Store("FC-01", "Mumbai")
try:
    s.city = "Pune"
except AttributeError as err:
    print(type(err).__name__, err)
