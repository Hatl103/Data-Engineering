from pyspark.sql import SparkSession
from pyspark.sql import functions as F
from pyspark.sql.types import DecimalType, TimestampType
from config.pipeline_config import PATHS


def transform_silver(spark: SparkSession) -> None:
    """Cleanse, mask PII (POPIA), deduplicate, and quarantine invalid transactions."""
    # 1. Customers: deduplicate and mask national ID numbers
    customers_df = (
        spark.read.format("delta")
        .load(PATHS.bronze_customers)
        .filter(F.col("customer_id").isNotNull() & (F.trim(F.col("customer_id")) != ""))
        .withColumn("full_name", F.trim(F.col("full_name")))
        .withColumn(
            "masked_id_number",
            F.when(
                F.length(F.col("id_number")) >= 4,
                F.concat(F.lit("*********"), F.substring(F.col("id_number"), -4, 4)),
            ).otherwise(F.lit("MASKED")),
        )
        .withColumn("updated_ts", F.col("updated_at").cast(TimestampType()))
        .dropDuplicates(["customer_id"])
        .select(
            "customer_id",
            "full_name",
            "masked_id_number",
            "segment",
            "province",
            "updated_ts",
        )
    )
    customers_df.write.format("delta").mode("overwrite").option(
        "overwriteSchema", True
    ).save(PATHS.silver_customers)

    # 2. Branches
    branches_df = (
        spark.read.format("delta")
        .load(PATHS.bronze_branches)
        .filter(F.col("branch_id").isNotNull())
        .dropDuplicates(["branch_id"])
        .select("branch_id", "branch_name", "city", "region")
    )
    branches_df.write.format("delta").mode("overwrite").option(
        "overwriteSchema", True
    ).save(PATHS.silver_branches)

    # 3. Transactions: type cast, data quality validation, and quarantine split
    txn_typed = (
        spark.read.format("delta")
        .load(PATHS.bronze_transactions)
        .withColumn("amount_zar", F.col("amount_zar").cast(DecimalType(18, 2)))
        .withColumn("transaction_ts", F.col("transaction_ts").cast(TimestampType()))
        .withColumn("txn_date", F.to_date(F.col("transaction_ts")))
    )

    is_valid_expr = (
        F.col("transaction_id").isNotNull()
        & (F.trim(F.col("transaction_id")) != "")
        & F.col("customer_id").isNotNull()
        & (F.trim(F.col("customer_id")) != "")
        & F.col("branch_id").isNotNull()
        & (F.trim(F.col("branch_id")) != "")
        & F.col("amount_zar").isNotNull()
        & (F.col("amount_zar") > F.lit(0))
        & F.col("transaction_ts").isNotNull()
    )

    valid_txns = (
        txn_typed.filter(is_valid_expr)
        .dropDuplicates(["transaction_id"])
        .select(
            "transaction_id",
            "customer_id",
            "branch_id",
            "channel",
            "amount_zar",
            "status",
            "transaction_ts",
            "txn_date",
        )
    )

    invalid_txns = (
        txn_typed.filter(~is_valid_expr)
        .withColumn(
            "quarantine_reason",
            F.when(
                F.col("customer_id").isNull() | (F.trim(F.col("customer_id")) == ""),
                F.lit("MISSING_CUSTOMER_ID"),
            )
            .when(
                F.col("amount_zar").isNull() | (F.col("amount_zar") <= 0),
                F.lit("NON_POSITIVE_OR_INVALID_AMOUNT"),
            )
            .otherwise(F.lit("SCHEMA_OR_NULL_VIOLATION")),
        )
        .withColumn("_quarantined_at", F.current_timestamp())
    )

    valid_txns.write.format("delta").mode("overwrite").option(
        "overwriteSchema", True
    ).partitionBy("txn_date").save(PATHS.silver_transactions)

    invalid_txns.write.format("delta").mode("overwrite").option(
        "overwriteSchema", True
    ).save(PATHS.quarantine_transactions)