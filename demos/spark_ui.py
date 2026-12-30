"""Run one job, then keep Spark alive so you can look at http://localhost:4040."""

from pyspark.sql import functions as F

from fde_lab.spark import get_spark

spark = get_spark()
orders = spark.read.parquet("data/huge/orders")
orders.groupBy("store_id", "order_date").agg(F.sum("amount_inr")).count()
input("Open http://localhost:4040, then press Enter to stop. ")
