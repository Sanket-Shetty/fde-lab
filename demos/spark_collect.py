"""Don't do this: bring 40 million rows back to the driver."""

from fde_lab.spark import get_spark

spark = get_spark()
rows = spark.read.parquet("data/huge/orders").collect()
print(len(rows))
