def order_value(qty: int, unit_price: float, discount: float = 0.0) -> float:
    """Return the value of one order line after a discount (0.1 = 10%)."""
    return round(qty * unit_price * (1 - discount), 2)


print(order_value(40, 32.5))
print(order_value(40, 32.5, 0.1))
print(order_value(qty=40, unit_price=32.5, discount=0.1))
print(order_value(unit_price=32.5, qty=40))
help(order_value)
