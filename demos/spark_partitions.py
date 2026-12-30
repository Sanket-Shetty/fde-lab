"""Partitions: how the data is cut into pieces."""

from pyspark.sql import functions as F

from fde_lab.spark import get_spark

spark = get_spark()
orders = spark.read.parquet("data/huge/orders")
print("files:", len(orders.inputFiles()), " partitions:", orders.rdd.getNumPartitions())
orders.groupBy(F.spark_partition_id().alias("partition")).count().orderBy("partition").show()
