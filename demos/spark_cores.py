"""The same job with 1, 2, 4 and 8 cores."""

import sys
import time

from pyspark.sql import functions as F

from fde_lab.spark import get_spark

cores = sys.argv[1]
spark = get_spark(cores=cores)
orders = spark.read.parquet("data/huge/orders")
job = orders.groupBy("store_id", "order_date").agg(F.sum("amount_inr").alias("revenue"))
job.count()  # warm up: the first run is always slower
start = time.perf_counter()
job.count()
print(f"{cores} cores: {time.perf_counter() - start:.1f} s")
