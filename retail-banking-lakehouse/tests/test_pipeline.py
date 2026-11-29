import pytest
from src.bronze_ingestion import ingest_bronze
from src.generate_sample_data import write_sample_datasets
from src.gold_mart import build_gold_mart
from src.silver_transform import transform_silver
from src.spark_session import get_spark_session


@pytest.fixture(scope="session")
def spark():
    session = get_spark_session("TestRetailBankingLakehouse")
    yield session
    session.stop()


def test_medallion_pipeline_end_to_end(spark, tmp_path, monkeypatch):
    raw_dir = tmp_path / "raw"
    lake_dir = tmp_path / "lakehouse"
    write_sample_datasets(raw_dir)

    monkeypatch.setattr("config.pipeline_config.PATHS.raw_dir", raw_dir)
    monkeypatch.setattr(
        "config.pipeline_config.PATHS.bronze_customers", str(lake_dir / "bronze/customers")
    )
    monkeypatch.setattr(
        "config.pipeline_config.PATHS.bronze_branches", str(lake_dir / "bronze/branches")
    )
    monkeypatch.setattr(
        "config.pipeline_config.PATHS.bronze_transactions",
        str(lake_dir / "bronze/transactions"),
    )
    monkeypatch.setattr(
        "config.pipeline_config.PATHS.silver_customers", str(lake_dir / "silver/customers")
    )
    monkeypatch.setattr(
        "config.pipeline_config.PATHS.silver_branches", str(lake_dir / "silver/branches")
    )
    monkeypatch.setattr(
        "config.pipeline_config.PATHS.silver_transactions",
        str(lake_dir / "silver/transactions"),
    )
    monkeypatch.setattr(
        "config.pipeline_config.PATHS.quarantine_transactions",
        str(lake_dir / "quarantine/transactions_invalid"),
    )
    monkeypatch.setattr(
        "config.pipeline_config.PATHS.gold_dim_customer",
        str(lake_dir / "gold/dim_customer"),
    )
    monkeypatch.setattr(
        "config.pipeline_config.PATHS.gold_dim_branch", str(lake_dir / "gold/dim_branch")
    )
    monkeypatch.setattr(
        "config.pipeline_config.PATHS.gold_fact_transactions",
        str(lake_dir / "gold/fact_transactions"),
    )

    ingest_bronze(spark, batch_id="test_batch")
    transform_silver(spark)
    build_gold_mart(spark)

    fact_df = spark.read.format("delta").load(str(lake_dir / "gold/fact_transactions"))
    quarantine_df = spark.read.format("delta").load(
        str(lake_dir / "quarantine/transactions_invalid")
    )
    customers_silver_df = spark.read.format("delta").load(
        str(lake_dir / "silver/customers")
    )

    assert fact_df.count() == 3
    assert quarantine_df.count() == 2
    assert customers_silver_df.count() == 3
    assert (
        customers_silver_df.filter("masked_id_number LIKE '********%'").count() == 3
    )