"""Which lines really do the work?"""

import time

from pyspark.sql import functions as F

from fde_lab.spark import get_spark

spark = get_spark()
start = time.perf_counter()


def tick(what: str) -> None:
    global start
    print(f"{what:<8} {time.perf_counter() - start:6.2f} s")
    start = time.perf_counter()


orders = spark.read.parquet("data/huge/orders")
tick("read")
delivered = orders.where(F.col("order_status") == "delivered")
tick("where")
by_store = delivered.groupBy("store_id").agg(F.sum("amount_inr").alias("revenue"))
tick("groupBy")
rows = by_store.collect()
tick("collect")
print(len(rows), "stores")
