"""SQL into a pandas DataFrame, and back out again."""

import pandas as pd
from sqlalchemy import create_engine, text

from fde_lab import config

engine = create_engine(config.SQLALCHEMY_URL)

df = pd.read_sql(
    text("SELECT order_id, order_date, store_id, status, amount FROM app.orders WHERE order_date = :d"),
    engine,
    params={"d": "2026-11-03"},
)
print(df.head(3))
print(df.dtypes)

daily = df.groupby("store_id", as_index=False)["amount"].sum()
daily.to_sql("store_day_pandas", engine, schema="public", if_exists="replace", index=False)
print("wrote", len(daily), "rows to public.store_day_pandas")
