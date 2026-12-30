"""The same rule as a built-in expression, and as a Python function."""

import time

from pyspark.sql import functions as F

from fde_lab.spark import get_spark

spark = get_spark()
amount = spark.read.parquet("data/huge/orders").select(F.col("amount_inr").cast("double").alias("amount"))


@F.udf("double")
def without_gst(x: float) -> float:
    return x / 1.05


for name, column in [("built-in", F.col("amount") / 1.05), ("python udf", without_gst("amount"))]:
    start = time.perf_counter()
    total = amount.select(F.sum(column)).first()[0]
    print(f"{name:<11} {time.perf_counter() - start:5.1f} s   {total:,.2f}")
