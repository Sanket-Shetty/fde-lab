"""Three questions about the same filtered table, without and with a cache."""

import time

from pyspark.sql import functions as F

from fde_lab.spark import get_spark

spark = get_spark()
orders = spark.read.parquet("data/huge/orders")
returned = orders.where("order_status = 'returned'")


def three_questions(df) -> float:
    start = time.perf_counter()
    df.count()
    df.agg(F.sum("amount_inr")).collect()
    df.groupBy("store_id").count().collect()
    return time.perf_counter() - start


three_questions(returned)  # warm up
print(f"no cache     {three_questions(returned):5.1f} s")
returned.cache()
print(f"first time   {three_questions(returned):5.1f} s   (fills the cache)")
print(f"from memory  {three_questions(returned):5.1f} s")
returned.unpersist()
