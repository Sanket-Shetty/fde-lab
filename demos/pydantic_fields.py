from typing import Literal

from pydantic import BaseModel, Field, ValidationError


class Order(BaseModel):
    order_id: int = Field(gt=1000)
    store_id: str = Field(pattern=r"^FC-\d{2}$")
    status: Literal["delivered", "cancelled", "returned", "pending"]
    amount: float | None = Field(default=None, ge=0)


print(Order(order_id=1001, store_id="FC-01", status="delivered", amount=215))
bad_rows = [
    {"order_id": 999, "store_id": "FC-01", "status": "delivered"},
    {"order_id": 1001, "store_id": "STORE1", "status": "delivered"},
    {"order_id": 1001, "store_id": "FC-01", "status": "refunded"},
    {"order_id": 1001, "store_id": "FC-01", "status": "pending", "amount": -5},
]
for bad in bad_rows:
    try:
        Order(**bad)
    except ValidationError as err:
        e = err.errors()[0]
        print(e["loc"], "->", e["msg"])
