"""October to December, one folder per month, written two ways."""

from pathlib import Path

from pyspark.sql import DataFrame
from pyspark.sql import functions as F

from fde_lab.spark import get_spark

spark = get_spark()
orders = spark.read.parquet("data/huge/orders").where("order_date >= '2026-10-01'")
orders = orders.withColumn("month", F.date_format("order_date", "yyyy-MM"))


def write(df: DataFrame, folder: str) -> None:
    df.write.mode("overwrite").partitionBy("month").parquet(folder)
    print(folder, len(list(Path(folder).rglob("*.parquet"))), "files")


write(orders, "data/huge/q4_many")
write(orders.repartition("month"), "data/huge/q4_few")

november = spark.read.parquet("data/huge/q4_few").where("month = '2026-11'")
print(november.count(), "orders in November")
november.select("order_id").explain()
