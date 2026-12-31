"""The API sends money as text. What happens if you forget that?"""

from datetime import date

import pandas as pd

from fde_lab.metrics_client import connect

day = {"start": "2026-11-21", "end": "2026-11-21"}
raw = pd.DataFrame(connect().get("/v1/revenue", day)["days"])
print("raw:    ", raw["revenue_inr"].sum())

days = connect().revenue(date(2026, 11, 21), date(2026, 11, 21))
print("client: ", days["revenue_inr"].sum())
