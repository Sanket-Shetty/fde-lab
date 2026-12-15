def total(*amounts: float) -> float:
    return sum(amounts)


def make_row(**fields: str) -> dict:
    return fields


print(total(215.0, 413.0, 1039.5))
print(make_row(order_id="1001", city="Mumbai"))
