from enum import StrEnum


class Status(StrEnum):
    DELIVERED = "delivered"
    CANCELLED = "cancelled"
    RETURNED = "returned"
    PENDING = "pending"


print(Status("delivered"), Status.DELIVERED == "delivered")
print([s.value for s in Status])
try:
    Status("refunded")
except ValueError as err:
    print("ValueError:", err)
