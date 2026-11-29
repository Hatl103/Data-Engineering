from dataclasses import dataclass, field
from pathlib import Path

BASE_DIR = Path(__file__).resolve().parent.parent


@dataclass(frozen=True)
class QualityConfig:
    raw_batch_path: Path = BASE_DIR / "data" / "sample_batches" / "ledger_batch.csv"
    clean_output_path: Path = BASE_DIR / "artifacts" / "clean_ledger.csv"
    quarantine_output_path: Path = BASE_DIR / "artifacts" / "quarantine_audit.csv"
    metrics_output_path: Path = BASE_DIR / "artifacts" / "quality_metrics.json"

    required_columns: tuple[str, ...] = (
        "transaction_id",
        "account_id",
        "currency",
        "amount",
        "posting_date",
    )
    non_null_columns: tuple[str, ...] = (
        "transaction_id",
        "account_id",
        "currency",
        "amount",
    )
    allowed_currencies: frozenset[str] = field(
        default_factory=lambda: frozenset({"ZAR", "USD", "EUR", "GBP"})
    )
    max_null_rate_threshold: float = 0.01  # Allows at most 1% null anomalies pre-cleanse
    min_reliability_target: float = 0.999  # 99.9% target reliability post-validation