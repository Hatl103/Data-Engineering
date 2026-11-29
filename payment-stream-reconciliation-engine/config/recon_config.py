from dataclasses import dataclass
from pathlib import Path

BASE_DIR = Path(__file__).resolve().parent.parent


@dataclass(frozen=True)
class ReconConfig:
    db_path: Path = BASE_DIR / "data" / "reconciliation.db"
    schema_sql_path: Path = BASE_DIR / "sql" / "schema.sql"
    reconcile_sql_path: Path = BASE_DIR / "sql" / "reconcile_payments.sql"
    sla_threshold_seconds: int = 300  # 5-minute settlement SLA target