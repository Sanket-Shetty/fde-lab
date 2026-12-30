"""Skew: one key has far more rows than the others."""

from pyspark.sql import functions as F

from fde_lab.spark import get_spark

spark = get_spark()
orders = spark.read.parquet("data/huge/orders")


def sizes(df) -> None:
    parts = df.repartition(8, "customer_id").groupBy(F.spark_partition_id().alias("p")).count()
    print("  ".join(f"{r['count'] / 1e6:.1f}M" for r in parts.orderBy("p").collect()))


sizes(orders)
sizes(orders.where("customer_id <> 'GUEST'"))
