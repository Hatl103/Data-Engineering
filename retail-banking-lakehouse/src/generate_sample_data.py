import csv
from pathlib import Path
from config.pipeline_config import PATHS


def write_sample_datasets(output_dir: Path = PATHS.raw_dir) -> None:
    """Generate deterministic retail banking CSV feeds including dirty & duplicate rows."""
    output_dir.mkdir(parents=True, exist_ok=True)

    customers_rows = [
        ["customer_id", "full_name", "id_number", "segment", "province", "updated_at"],
        ["CUST001", "Thabo Mokoena", "9001015800081", "Retail", "Gauteng", "2026-11-01T08:00:00Z"],
        ["CUST002", "Naledi Dlamini", "9504120456082", "Private", "Western Cape", "2026-11-01T08:05:00Z"],
        ["CUST003", "Sipho Nkosi", "8807195123083", "SME", "Limpopo", "2026-11-01T08:10:00Z"],
        ["CUST003", "Sipho Nkosi", "8807195123083", "SME", "Limpopo", "2026-11-01T08:10:00Z"],
    ]

    branches_rows = [
        ["branch_id", "branch_name", "city", "region"],
        ["BR01", "Sandton City Branch", "Johannesburg", "Gauteng"],
        ["BR02", "V&A Waterfront Branch", "Cape Town", "Western Cape"],
        ["BR03", "Giyani Main Branch", "Giyani", "Limpopo"],
    ]

    transactions_rows = [
        [
            "transaction_id",
            "customer_id",
            "branch_id",
            "channel",
            "amount_zar",
            "status",
            "transaction_ts",
        ],
        [
            "TXN1001",
            "CUST001",
            "BR01",
            "Card",
            "1450.00",
            "SETTLED",
            "2026-11-15T10:15:00Z",
        ],
        [
            "TXN1002",
            "CUST002",
            "BR02",
            "EFT",
            "8200.50",
            "SETTLED",
            "2026-11-15T11:20:00Z",
        ],
        [
            "TXN1003",
            "CUST003",
            "BR03",
            "Mobile",
            "320.00",
            "SETTLED",
            "2026-11-15T12:05:00Z",
        ],
        # Invalid row: negative amount (should route to quarantine)
        [
            "TXN1004",
            "CUST001",
            "BR01",
            "Card",
            "-95.00",
            "SETTLED",
            "2026-11-15T12:30:00Z",
        ],
        # Invalid row: null customer_id (should route to quarantine)
        [
            "TXN1005",
            "",
            "BR01",
            "ATM",
            "500.00",
            "SETTLED",
            "2026-11-15T13:00:00Z",
        ],
    ]

    with (output_dir / "customers.csv").open("w", newline="", encoding="utf-8") as f:
        csv.writer(f).writerows(customers_rows)

    with (output_dir / "branches.csv").open("w", newline="", encoding="utf-8") as f:
        csv.writer(f).writerows(branches_rows)

    with (output_dir / "transactions.csv").open("w", newline="", encoding="utf-8") as f:
        csv.writer(f).writerows(transactions_rows)


if __name__ == "__main__":
    write_sample_datasets()