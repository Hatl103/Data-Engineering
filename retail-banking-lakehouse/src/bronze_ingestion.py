from pyspark.sql import DataFrame, SparkSession
from pyspark.sql import functions as F
from config.pipeline_config import PATHS


def _append_bronze_metadata(df: DataFrame, source_name: str) -> DataFrame:
    return (
        df.withColumn("_source_system", F.lit(source_name))
        .withColumn("_ingested_at", F.current_timestamp())
    )


def ingest_bronze(spark: SparkSession, batch_id: str = "batch_001") -> None:
    """Ingest raw CSV feeds into Bronze Delta tables with audit metadata."""
    customers_raw = (
        spark.read.option("header", True)
        .csv(f"{PATHS.raw_dir}/customers.csv")
        .withColumn("_batch_id", F.lit(batch_id))
    )
    _append_bronze_metadata(customers_raw, "core_banking_customers").write.format(
        "delta"
    ).mode("overwrite").save(PATHS.bronze_customers)

    branches_raw = (
        spark.read.option("header", True)
        .csv(f"{PATHS.raw_dir}/branches.csv")
        .withColumn("_batch_id", F.lit(batch_id))
    )
    _append_bronze_metadata(branches_raw, "branch_directory").write.format(
        "delta"
    ).mode("overwrite").save(PATHS.bronze_branches)

    transactions_raw = (
        spark.read.option("header", True)
        .csv(f"{PATHS.raw_dir}/transactions.csv")
        .withColumn("_batch_id", F.lit(batch_id))
    )
    _append_bronze_metadata(transactions_raw, "card_payments_switch").write.format(
        "delta"
    ).mode("overwrite").save(PATHS.bronze_transactions)