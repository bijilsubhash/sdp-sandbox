"""Read back and print the tables the pipeline produced, by name.

Uses the same warehouse + Hive/Derby metastore the pipeline wrote to, so the
managed tables resolve by name from this separate Spark session.
"""
from pyspark.sql import SparkSession

spark = (
    SparkSession.builder.appName("show-results")
    .config("spark.sql.warehouse.dir", "file:///pipeline/spark-warehouse")
    .config("spark.sql.catalogImplementation", "hive")
    .getOrCreate()
)
spark.sparkContext.setLogLevel("ERROR")

print("\n--- tables in the catalog ---")
spark.sql("SHOW TABLES").show(truncate=False)

print("--- raw_sales (streaming table) ---")
spark.table("raw_sales").orderBy("date", "store_id").show(truncate=False)

print("--- weekly_sales (materialized view) ---")
spark.table("weekly_sales").orderBy("week_start", "store_id").show(truncate=False)

spark.stop()
