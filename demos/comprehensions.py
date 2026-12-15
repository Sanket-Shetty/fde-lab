amounts = ["215.00", "", "1039.50", "NULL", "413.00"]

# loop version
clean = []
for a in amounts:
    if a not in ("", "NULL"):
        clean.append(float(a))
print(clean)

# comprehension version
print([float(a) for a in amounts if a not in ("", "NULL")])
print({s: len(s) for s in ["FC-01", "FC-02"]})
