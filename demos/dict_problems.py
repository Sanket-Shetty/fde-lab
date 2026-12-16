row = {"order_id": "1001", "city": "Mumbai", "amount": "215.00"}

print(row["amount"] * 2)  # text, so it repeats!
print(row.get("ammount"))  # typo in the key: silently None
row["staus"] = "delivered"  # typo creates a NEW key
print(row)
