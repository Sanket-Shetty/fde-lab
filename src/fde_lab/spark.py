"""One place to start Spark, with settings for a laptop."""

import logging

from pyspark.sql import SparkSession

from fde_lab import config  # noqa: F401  (loads .env, so Spark finds JAVA_HOME)

logging.getLogger("py4j").setLevel(logging.WARNING)  # the Python-Java bridge is chatty


def get_spark(app: str = "freshcart", cores: str = "*") -> SparkSession:
    spark = (
        SparkSession.builder.master(f"local[{cores}]")  # one machine, all its cores
        .appName(app)
        .config("spark.driver.memory", "3g")
        .config("spark.driver.host", "localhost")
        .config("spark.sql.shuffle.partitions", 8)  # the default, 200, is for clusters
        .config("spark.sql.session.timeZone", "Asia/Kolkata")
        .config("spark.ui.showConsoleProgress", "false")
        .getOrCreate()
    )
    spark.sparkContext.setLogLevel("ERROR")
    return spark
