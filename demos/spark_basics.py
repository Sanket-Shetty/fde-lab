"""The same question twice: DataFrame code, then SQL."""

from pyspark.sql import functions as F

from fde_lab.spark import get_spark

spark = get_spark()
orders = spark.read.parquet("data/spark/orders.parquet")
orders.printSchema()

(
    orders.where(F.col("order_status") == "delivered")
    .groupBy("store_id")
    .agg(F.count("*").alias("orders"), F.sum("amount_inr").alias("revenue"))
    .orderBy(F.desc("revenue"))
    .show()
)

orders.createOrReplaceTempView("orders")
spark.sql("""
    SELECT store_id, count(*) AS orders, sum(amount_inr) AS revenue
    FROM orders WHERE order_status = 'delivered'
    GROUP BY store_id ORDER BY revenue DESC
""").show(2)
