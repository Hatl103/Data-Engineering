from config.recon_config import ReconConfig
from src.db import get_connection, initialize_database
from src.reconciler import run_reconciliation
from src.simulate_stream import seed_payment_and_settlement_events
from src.sla_monitor import evaluate_sla_and_log_run


def test_reconciliation_detects_breaks_and_sla_breach(tmp_path):
    cfg = ReconConfig(db_path=tmp_path / "test_recon.db")
    initialize_database(cfg.db_path, cfg.schema_sql_path)

    with get_connection(cfg.db_path) as conn:
        seed_payment_and_settlement_events(conn)
        break_count = run_reconciliation(conn, cfg.reconcile_sql_path)
        summary = evaluate_sla_and_log_run(conn, cfg.sla_threshold_seconds)

        break_types = {
            r["break_type"]
            for r in conn.execute("SELECT break_type FROM reconciliation_breaks").fetchall()
        }

    assert break_count == 3
    assert break_types == {
        "MISSING_SETTLEMENT",
        "AMOUNT_MISMATCH",
        "UNMATCHED_SETTLEMENT",
    }
    assert summary["sla_breached"] is True
    assert summary["max_settlement_lag_sec"] == 480.0