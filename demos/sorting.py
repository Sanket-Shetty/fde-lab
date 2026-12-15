revenue = {"Pune": 18250.0, "Mumbai": 21410.5, "Delhi": 9820.0}
print(sorted(revenue))
print(sorted(revenue.items(), key=lambda kv: kv[1], reverse=True))
print(max(revenue, key=revenue.get))
