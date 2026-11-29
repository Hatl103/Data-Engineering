import json
from pathlib import Path
from typing import Any
import pandas as pd


def persist_results(
    valid_df: pd.DataFrame,
    quarantine_df: pd.DataFrame,
    metrics: dict[str, Any],
    clean_path: Path,
    quarantine_path: Path,
    metrics_path: Path,
) -> None:
    """Write validated records, quarantined audit records, and run metrics."""
    clean_path.parent.mkdir(parents=True, exist_ok=True)
    quarantine_path.parent.mkdir(parents=True, exist_ok=True)
    metrics_path.parent.mkdir(parents=True, exist_ok=True)

    valid_df.to_csv(clean_path, index=False)
    quarantine_df.to_csv(quarantine_path, index=False)
    metrics_path.write_text(json.dumps(metrics, indent=2), encoding="utf-8")