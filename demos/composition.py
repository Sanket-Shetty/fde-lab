class Store:
    def __init__(self, store_id: str, city: str):
        self.store_id = store_id
        self.city = city
        self.orders: list[dict] = []  # a Store HAS orders

    def add(self, order: dict) -> None:
        self.orders.append(order)

    def revenue(self) -> float:
        return sum(o["amount"] for o in self.orders if o["status"] == "delivered")


pune = Store("FC-02", "Pune")
pune.add({"order_id": 1009, "status": "delivered", "amount": 1024.0})
pune.add({"order_id": 1026, "status": "cancelled", "amount": 651.0})
print(pune.city, len(pune.orders), pune.revenue())
