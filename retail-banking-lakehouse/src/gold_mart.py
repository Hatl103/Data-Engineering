from pyspark.sql import SparkSession
from pyspark.sql import functions as F
from config.pipeline_config import PATHS


def build_gold_mart(spark: SparkSession) -> None:
    """Build Star Schema dimensions and fact table for downstream BI analytics."""
    silver_customers = spark.read.format("delta").load(PATHS.silver_customers)
    silver_branches = spark.read.format("delta").load(PATHS.silver_branches)
    silver_txns = spark.read.format("delta").load(PATHS.silver_transactions)

    # Dimension: Customer
    dim_customer = silver_customers.withColumn(
        "customer_sk", F.xxhash64(F.col("customer_id"))
    ).select(
        "customer_sk",
        "customer_id",
        "full_name",
        "masked_id_number",
        "segment",
        "province",
    )
    dim_customer.write.format("delta").mode("overwrite").option(
        "overwriteSchema", True
    ).save(PATHS.gold_dim_customer)

    # Dimension: Branch
    dim_branch = silver_branches.withColumn(
        "branch_sk", F.xxhash64(F.col("branch_id"))
    ).select("branch_sk", "branch_id", "branch_name", "city", "region")
    dim_branch.write.format("delta").mode("overwrite").option(
        "overwriteSchema", True
    ).save(PATHS.gold_dim_branch)

    # Fact: Transactions joined to dimension surrogate keys
    fact_transactions = (
        silver_txns.alias("t")
        .join(F.broadcast(dim_customer).alias("c"), "customer_id", "inner")
        .join(F.broadcast(dim_branch).alias("b"), "branch_id", "inner")
        .select(
            F.xxhash64(F.col("t.transaction_id")).alias("transaction_sk"),
            "t.transaction_id",
            "c.customer_sk",
            "b.branch_sk",
            "t.channel",
            "t.status",
            "t.amount_zar",
            "t.transaction_ts",
            "t.txn_date",
        )
    )

    fact_transactions.write.format("delta").mode("overwrite").option(
        "overwriteSchema", True
    ).partitionBy("txn_date").save(PATHS.gold_fact_transactions)