"""Read the plan: what will Spark do?"""

from pyspark.sql import functions as F

from fde_lab.spark import get_spark

spark = get_spark()
orders = spark.read.parquet("data/huge/orders")
delivered = orders.where(F.col("order_status") == "delivered")
delivered.groupBy("store_id").agg(F.sum("amount_inr").alias("revenue")).explain()
