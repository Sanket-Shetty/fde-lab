from fde_lab.spark import get_spark

spark = get_spark()
print("Spark", spark.version, "with", spark.sparkContext.defaultParallelism, "cores")
