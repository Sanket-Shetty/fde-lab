"""Simulate a stream: handle each order the moment it 'arrives', not in a nightly batch."""

import csv
import time
from collections import defaultdict
from datetime import datetime
from pathlib import Path

from pydantic import ValidationError

from fde_lab.models import Order

revenue: dict[str, float] = defaultdict(float)
path = Path("data/freshcart_raw/orders/orders_2026-11-04.csv")

with path.open(newline="") as f:
    for row in csv.DictReader(f):  # each row = one "order placed" event
        time.sleep(0.5)  # pretend events trickle in over time
        now = datetime.now().strftime("%H:%M:%S.%f")[:-4]
        try:
            order = Order.model_validate(row)
        except ValidationError:
            print(f"{now}  order {row['order_id']}  REJECTED")
            continue
        if order.is_revenue and order.amount is not None:
            revenue[order.city] += order.amount
        print(f"{now}  order {order.order_id}  {order.status:<9}  revenue so far: {dict(revenue)}")
