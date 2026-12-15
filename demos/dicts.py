from collections import Counter, defaultdict

order = {"order_id": 1001, "city": "Mumbai", "amount": 215.0}
print(order["city"])
print(order.get("coupon"))
print(order.get("coupon", "none"))
order["status"] = "delivered"
for key, value in order.items():
    print(key, "->", value)

orders = [("FC-01", 215.0), ("FC-03", 413.0), ("FC-01", 1060.0)]
revenue = defaultdict(float)
for store, amount in orders:
    revenue[store] += amount
print(dict(revenue))
print(Counter(["pune", "mumbai", "pune"]).most_common(1))
