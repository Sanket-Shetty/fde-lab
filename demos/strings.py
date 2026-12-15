raw = "  New Delhi "
print(repr(raw.strip()))
print(raw.strip().lower().replace(" ", "_"))
print("1,250.00".replace(",", ""))
print("C012,Customer 12,,Pune".split(","))
amount = 21410.5
print(f"Revenue: Rs {amount:,.2f}")
print(f"{'FC-01':<8}|{42:>5}|")
print(f"bad value: {raw!r}")
