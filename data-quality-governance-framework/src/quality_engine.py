from datetime import datetime, timezone
from typing import Any
import pandas as pd
from config.rules_config import QualityConfig


def validate_schema(df: pd.DataFrame, required_columns: tuple[str, ...]) -> None:
    """Ensure all required columns are present before executing row-level checks."""
    missing = [col for col in required_columns if col not in df.columns]
    if missing:
        raise ValueError(f"Schema validation failed. Missing columns: {missing}")


def evaluate_rows(
    df: pd.DataFrame, config: QualityConfig = QualityConfig()
) -> tuple[pd.DataFrame, pd.DataFrame, dict[str, Any]]:
    """Split DataFrame into valid and quarantined records with structured reason codes."""
    validate_schema(df, config.required_columns)

    working = df.copy()
    total_rows = len(working)
    if total_rows == 0:
        empty_metrics = {
            "total_rows": 0,
            "valid_rows": 0,
            "quarantined_rows": 0,
            "null_reduction_ratio": 1.0,
            "data_reliability_rate": 1.0,
            "evaluated_at": datetime.now(timezone.utc).isoformat(),
        }
        return working.copy(), working.assign(failure_reason=pd.Series(dtype="str")), empty_metrics

    # Normalize empty strings in critical columns to NaN so null checks catch blanks
    for col in config.non_null_columns:
        if col in working.columns and working[col].dtype == object:
            working[col] = working[col].astype(str).str.strip()
            working.loc[working[col].isin({"", "nan", "None", "NULL"}), col] = pd.NA

    raw_null_count = int(working[list(config.non_null_columns)].isna().sum().sum())
    numeric_amount = pd.to_numeric(working["amount"], errors="coerce")
    normalized_currency = working["currency"].astype(str).str.strip().str.upper()

    reasons: list[list[str]] = []
    for idx in range(total_rows):
        row_reasons: list[str] = []
        for col in config.non_null_columns:
            if pd.isna(working.iloc[idx][col]):
                row_reasons.append(f"NULL_OR_BLANK_{col.upper()}")

        amt_val = numeric_amount.iloc[idx]
        if pd.isna(amt_val) or amt_val <= 0:
            row_reasons.append("INVALID_OR_NON_POSITIVE_AMOUNT")

        curr_val = normalized_currency.iloc[idx]
        if curr_val not in config.allowed_currencies:
            row_reasons.append("UNSUPPORTED_CURRENCY_CODE")

        reasons.append(row_reasons)

    has_error = pd.Series([len(r) > 0 for r in reasons], index=working.index)
    valid_df = working.loc[~has_error].copy()
    valid_df["amount"] = pd.to_numeric(valid_df["amount"], errors="coerce")
    valid_df["currency"] = valid_df["currency"].astype(str).str.strip().str.upper()

    quarantine_df = working.loc[has_error].copy()
    quarantine_df["failure_reason"] = [
        "|".join(r) for r in reasons if len(r) > 0
    ]
    quarantine_df["quarantined_at"] = datetime.now(timezone.utc).isoformat()

    post_null_count = int(valid_df[list(config.non_null_columns)].isna().sum().sum())
    null_reduction_ratio = (
        1.0
        if raw_null_count == 0
        else round((raw_null_count - post_null_count) / raw_null_count, 4)
    )
    reliability_rate = round(len(valid_df) / total_rows, 4)

    metrics = {
        "total_rows": total_rows,
        "valid_rows": int(len(valid_df)),
        "quarantined_rows": int(len(quarantine_df)),
        "raw_null_cells": raw_null_count,
        "post_cleanse_null_cells": post_null_count,
        "null_reduction_ratio": null_reduction_ratio,
        "data_reliability_rate": reliability_rate,
        "evaluated_at": datetime.now(timezone.utc).isoformat(),
    }
    return valid_df, quarantine_df, metrics