"""40 million orders join 500 stores, two ways."""

import time

from pyspark.sql import DataFrame
from pyspark.sql import functions as F

from fde_lab.spark import get_spark

spark = get_spark()
spark.conf.set("spark.sql.autoBroadcastJoinThreshold", -1)  # so Spark doesn't choose for us
orders = spark.read.parquet("data/huge/orders")
stores = spark.read.parquet("data/huge/stores.parquet")


def seconds(right: DataFrame) -> float:
    joined = orders.join(right, "store_id")
    start = time.perf_counter()
    joined.groupBy("store_city").agg(F.sum("amount_inr")).collect()
    return time.perf_counter() - start


for name, right in [("shuffle both", stores), ("broadcast", F.broadcast(stores))]:
    seconds(right)  # warm up
    print(f"{name:<13} {seconds(right):5.1f} s")
    orders.join(right, "store_id").select("order_id", "store_city").explain()
