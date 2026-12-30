"""What if we only matched on the phone number? (Don't do this.)"""

import re

import psycopg

from fde_lab import config

with psycopg.connect(config.DATABASE_URL) as src, psycopg.connect(config.WAREHOUSE_URL) as wh:
    customers = src.execute("SELECT name, phone FROM app.customers ORDER BY customer_id").fetchall()
    accounts = wh.execute("SELECT account_name, phone FROM raw.finance_customers ORDER BY 1")
    for account, phone in accounts:
        digits = re.sub(r"\D", "", phone or "")[-10:]
        same = [name for name, p in customers if p == digits]
        if digits in ("9999999999", "9000001017"):
            print(f"{account:<18} {digits}  ->  {' or '.join(same)}")
