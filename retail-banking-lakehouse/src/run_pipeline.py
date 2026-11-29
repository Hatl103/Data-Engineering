from src.bronze_ingestion import ingest_bronze
from src.generate_sample_data import write_sample_datasets
from src.gold_mart import build_gold_mart
from src.silver_transform import transform_silver
from src.spark_session import get_spark_session


def main() -> None:
    write_sample_datasets()
    spark = get_spark_session("RetailBankingMedallionPipeline")
    try:
        ingest_bronze(spark, batch_id="batch_2026_11_28")
        transform_silver(spark)
        build_gold_mart(spark)

        gold_fact_count = (
            spark.read.format("delta").load("lakehouse/gold/fact_transactions").count()
        )
        quarantine_count = (
            spark.read.format("delta")
            .load("lakehouse/quarantine/transactions_invalid")
            .count()
        )
        print(
            f"Pipeline completed: {gold_fact_count} valid fact rows, "
            f"{quarantine_count} quarantined rows."
        )
    finally:
        spark.stop()


if __name__ == "__main__":
    main()