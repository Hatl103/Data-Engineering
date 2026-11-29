import pandas as pd
import pytest
from config.rules_config import QualityConfig
from src.quality_engine import evaluate_rows, validate_schema


def test_validate_schema_raises_on_missing_columns():
    df = pd.DataFrame([{"transaction_id": "T1", "amount": "100.00"}])
    with pytest.raises(ValueError, match="Missing columns"):
        validate_schema(df, QualityConfig.required_columns)


def test_evaluate_rows_routes_invalid_records_and_eliminates_nulls_in_clean():
    df = pd.DataFrame(
        [
            {
                "transaction_id": "T1",
                "account_id": "A1",
                "currency": "zar",
                "amount": "250.00",
                "posting_date": "2026-11-20",
            },
            {
                "transaction_id": "T2",
                "account_id": "",
                "currency": "ZAR",
                "amount": "100.00",
                "posting_date": "2026-11-20",
            },
            {
                "transaction_id": "T3",
                "account_id": "A3",
                "currency": "USD",
                "amount": "-50.00",
                "posting_date": "2026-11-20",
            },
            {
                "transaction_id": "T4",
                "account_id": "A4",
                "currency": "INVALID",
                "amount": "75.00",
                "posting_date": "2026-11-20",
            },
        ]
    )

    valid_df, quarantine_df, metrics = evaluate_rows(df, QualityConfig())

    assert len(valid_df) == 1
    assert valid_df.iloc[0]["currency"] == "ZAR"
    assert len(quarantine_df) == 3
    assert metrics["post_cleanse_null_cells"] == 0
    assert metrics["null_reduction_ratio"] == 1.0


def test_evaluate_rows_handles_empty_dataframe():
    empty_df = pd.DataFrame(columns=list(QualityConfig.required_columns))
    valid_df, quarantine_df, metrics = evaluate_rows(empty_df, QualityConfig())

    assert valid_df.empty
    assert quarantine_df.empty
    assert metrics["total_rows"] == 0