cities = ["Mumbai", "mumbai", "MUMBAI", "Pune", "pune", "Bangalore", "Bengaluru"]
print(len(cities), len(set(cities)))
print({c.lower() for c in cities})

known = {"mumbai", "pune", "bengaluru", "delhi", "hyderabad"}
seen = {c.lower() for c in cities}
print(seen - known)
print("pune" in known)
