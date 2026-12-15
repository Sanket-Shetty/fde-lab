from datetime import date, datetime, timedelta

d = date.fromisoformat("2026-11-03")
print(d, d.year, d.strftime("%A %d %b %Y"))
print(d + timedelta(days=30))
print(date(2026, 12, 25) - d)

ts = datetime.strptime("03/11/2026 14:05", "%d/%m/%Y %H:%M")
print(ts, ts.isoformat())
print(ts.strftime("%Y-%m"))
