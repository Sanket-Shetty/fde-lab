"""The store-day mart in PySpark. Same rules as dbt's mart_store_day, any size of data.

fde-spark-mart data/spark/orders.parquet data/spark/stores.parquet data/spark/mart
"""

import argparse
import logging
import time

from pyspark.sql import DataFrame
from pyspark.sql import functions as F

from fde_lab import config
from fde_lab.spark import get_spark

log = logging.getLogger(__name__)
STATUSES = ["delivered", "pending", "cancelled", "returned"]


def store_day(orders: DataFrame, stores: DataFrame) -> DataFrame:
    """One row per day and city: orders per status, and delivered revenue."""
    status = F.col("order_status")
    counts = [F.count_if(status == s).alias(f"{s}_orders") for s in STATUSES]
    revenue = F.sum(F.when(status == "delivered", F.col("amount_inr")))
    return (
        orders.join(F.broadcast(stores), "store_id", "left")  # left: never lose an order
        .withColumn("store_city", F.coalesce("store_city", F.lit("Unknown")))
        .groupBy("order_date", "store_city")
        .agg(
            F.count("*").alias("orders"),
            *counts,
            F.coalesce(revenue, F.lit(0)).cast("decimal(12,2)").alias("revenue_inr"),
        )
    )


def main() -> None:
    logging.basicConfig(level=config.LOG_LEVEL, format="%(levelname)s %(message)s")
    parser = argparse.ArgumentParser(description="Build the store-day mart with Spark.")
    parser.add_argument("orders")
    parser.add_argument("stores")
    parser.add_argument("out")
    args = parser.parse_args()

    spark = get_spark("store_day")
    start = time.perf_counter()
    mart = store_day(spark.read.parquet(args.orders), spark.read.parquet(args.stores))
    mart.coalesce(1).write.mode("overwrite").parquet(args.out)  # a small result: one file
    seconds = time.perf_counter() - start
    log.info("%s: %d rows in %.1f s", args.out, spark.read.parquet(args.out).count(), seconds)
