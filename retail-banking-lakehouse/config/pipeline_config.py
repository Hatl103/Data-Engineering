from dataclasses import dataclass
from pathlib import Path

BASE_DIR = Path(__file__).resolve().parent.parent


@dataclass(frozen=True)
class LakehousePaths:
    raw_dir: Path = BASE_DIR / "data" / "sample_raw"
    bronze_customers: str = str(BASE_DIR / "lakehouse" / "bronze" / "customers")
    bronze_branches: str = str(BASE_DIR / "lakehouse" / "bronze" / "branches")
    bronze_transactions: str = str(BASE_DIR / "lakehouse" / "bronze" / "transactions")

    silver_customers: str = str(BASE_DIR / "lakehouse" / "silver" / "customers")
    silver_branches: str = str(BASE_DIR / "lakehouse" / "silver" / "branches")
    silver_transactions: str = str(BASE_DIR / "lakehouse" / "silver" / "transactions")

    quarantine_transactions: str = str(
        BASE_DIR / "lakehouse" / "quarantine" / "transactions_invalid"
    )

    gold_dim_customer: str = str(BASE_DIR / "lakehouse" / "gold" / "dim_customer")
    gold_dim_branch: str = str(BASE_DIR / "lakehouse" / "gold" / "dim_branch")
    gold_fact_transactions: str = str(
        BASE_DIR / "lakehouse" / "gold" / "fact_transactions"
    )


PATHS = LakehousePaths()