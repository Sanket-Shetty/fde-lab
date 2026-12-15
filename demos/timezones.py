from datetime import UTC, datetime
from zoneinfo import ZoneInfo

utc = datetime.fromisoformat("2026-11-03T20:15:00Z")
print(utc, utc.tzinfo)
ist = utc.astimezone(ZoneInfo("Asia/Kolkata"))
print(ist)
print(utc.date(), "->", ist.date())
print(utc.astimezone(ZoneInfo("America/New_York")))

naive = datetime(2026, 11, 3, 20, 15)
print(naive.tzinfo)
try:
    print(naive < utc)
except TypeError as err:
    print("TypeError:", err)
print(datetime.now(UTC).tzinfo)
