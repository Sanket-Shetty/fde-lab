class Order:
    def __init__(self, order_id: int, city: str, amount: float):
        self.order_id = order_id
        self.city = city
        self.amount = amount

    def __repr__(self) -> str:
        return f"Order(order_id={self.order_id}, city={self.city!r}, amount={self.amount})"

    def __eq__(self, other: object) -> bool:
        return isinstance(other, Order) and self.order_id == other.order_id


a = Order(1001, "Mumbai", 215.0)
b = Order(1001, "Mumbai", 215.0)
print(a)
print([a, b])
print(a == b, a is b)
