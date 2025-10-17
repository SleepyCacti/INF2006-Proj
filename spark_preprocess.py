from pyspark.sql import SparkSession
from pyspark.sql.functions import col, to_date, sum as ssum

"""
Example Spark preprocessing script.
Usage:
  spark-submit spark_preprocess.py /path/to/input.csv /path/to/output_dir date_column metric_column

It will:
- Parse the date column to date
- Aggregate by date (daily sum of metric)
- Write a Parquet dataset to output_dir
"""

import sys
if len(sys.argv) < 5:
    print("Usage: spark-submit spark_preprocess.py <input_csv> <output_dir> <date_column> <metric_column>")
    sys.exit(1)

input_csv, output_dir, date_column, metric_column = sys.argv[1:5]

spark = SparkSession.builder.appName("inf2006-preprocess").getOrCreate()

df = spark.read.option("header", True).csv(input_csv, inferSchema=True)
df = df.withColumn("parsed_date", to_date(col(date_column)))
agg = df.groupBy("parsed_date").agg(ssum(col(metric_column)).alias(f"sum_{metric_column}"))

agg.write.mode("overwrite").parquet(output_dir)

print(f"Wrote aggregated Parquet to: {output_dir}")
spark.stop()
