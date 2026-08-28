"""The pipeline from the blog post, made runnable locally.

`raw_sales` is a streaming table that ingests JSON files from a directory.
`weekly_sales` is a materialized view that aggregates it by week and store.

In Spark 4.2 the `spark` session is injected into pipeline files, so there is
no SparkSession boilerplate here.
"""
from pyspark import pipelines as dp
from pyspark.sql.functions import col, date_trunc, sum
from pyspark.sql.types import StructType, StructField, StringType, DoubleType

sales_schema = StructType(
    [
        StructField("date", StringType()),
        StructField("store_id", StringType()),
        StructField("amount", DoubleType()),
    ]
)


@dp.table()
def raw_sales():
    # A streaming table: reads new JSON files as they land in the directory.
    return (
        spark.readStream.schema(sales_schema)
        .format("json")
        .load("/pipeline/data/raw_sales")
    )


@dp.materialized_view()
def weekly_sales():
    # A materialized view: recomputed from the streaming table's contents.
    return (
        spark.read.table("raw_sales")
        .withColumn("week_start", date_trunc("week", col("date").cast("date")))
        .groupBy("week_start", "store_id")
        .agg(sum("amount").alias("total_sales"))
    )
