from datetime import date


class Order:
    VALID_STATUSES = {"delivered", "cancelled", "returned", "pending"}  # class attribute

    def __init__(self, order_id: int, order_date: date, status: str, amount: float | None):
        self.order_id = order_id
        self.order_date = order_date
        self.status = status
        self.amount = amount

    @property
    def is_revenue(self) -> bool:
        return self.status == "delivered" and self.amount is not None

    @classmethod
    def from_row(cls, row: dict) -> "Order":
        amount = float(row["amount"]) if row["amount"] else None
        return cls(int(row["order_id"]), date.fromisoformat(row["order_date"]),
                   row["status"].strip().lower(), amount)

    @staticmethod
    def is_valid_status(status: str) -> bool:
        return status in Order.VALID_STATUSES


row = {"order_id": "1003", "order_date": "2026-11-01", "status": " CANCELLED", "amount": "1039.50"}
o = Order.from_row(row)
print(o.order_id, o.order_date, o.status, o.amount)
print(o.is_revenue)
print(Order.is_valid_status("refunded"))
