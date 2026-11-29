from datetime import datetime, timezone
from pathlib import Path
import sqlite3


def run_reconciliation(conn: sqlite3.Connection, reconcile_sql_path: Path) -> int:
    """Execute SQL reconciliation rules and return total break count."""
    detected_at = datetime.now(timezone.utc).isoformat()
    sql_script = reconcile_sql_path.read_text(encoding="utf-8")
    statements = [stmt.strip() for stmt in sql_script.split(";") if stmt.strip()]

    with conn:
        for stmt in statements:
            if ":detected_at" in stmt:
                conn.execute(stmt, {"detected_at": detected_at})
            else:
                conn.execute(stmt)

        break_row = conn.execute(
            "SELECT COUNT(*) AS cnt FROM reconciliation_breaks"
        ).fetchone()
    return int(break_row["cnt"]) if break_row else 0