class Order:
    """One FreshCart order."""

    def __init__(self, order_id: int, city: str, amount: float | None):
        self.order_id = order_id
        self.city = city
        self.amount = amount

    def with_tax(self, rate: float = 0.05) -> float:
        return round((self.amount or 0) * (1 + rate), 2)


o = Order(1001, "Mumbai", 215.0)
print(o.order_id, o.city)
print(o.with_tax())
print(Order(1002, "Delhi", None).with_tax())
print(type(o).__name__, isinstance(o, Order))
print(o)
