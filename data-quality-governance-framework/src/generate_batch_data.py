import csv
from pathlib import Path
from config.rules_config import QualityConfig


def create_sample_ledger_batch(output_path: Path = QualityConfig.raw_batch_path) -> None:
    """Create a sample financial ledger CSV with valid, null, negative, and bad-currency rows."""
    output_path.parent.mkdir(parents=True, exist_ok=True)
    rows = [
        ["transaction_id", "account_id", "currency", "amount", "posting_date"],
        ["LED-001", "ACC-1001", "ZAR", "2500.00", "2026-11-20"],
        ["LED-002", "ACC-1002", "USD", "410.50", "2026-11-20"],
        ["LED-003", "", "ZAR", "900.00", "2026-11-20"],          # Missing account_id
        ["LED-004", "ACC-1003", "ZAR", "-125.00", "2026-11-20"],     # Negative amount
        ["LED-005", "ACC-1004", "XXX", "150.00", "2026-11-20"],      # Invalid currency
        ["LED-006", "ACC-1005", "ZAR", "12400.75", "2026-11-20"],
    ]
    with output_path.open("w", newline="", encoding="utf-8") as handle:
        csv.writer(handle).writerows(rows)


if __name__ == "__main__":
    create_sample_ledger_batch()