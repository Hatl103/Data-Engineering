from config.recon_config import ReconConfig
from src.db import get_connection, initialize_database
from src.reconciler import run_reconciliation
from src.simulate_stream import seed_payment_and_settlement_events
from src.sla_monitor import evaluate_sla_and_log_run


def main(config: ReconConfig = ReconConfig()) -> None:
    initialize_database(config.db_path, config.schema_sql_path)
    with get_connection(config.db_path) as conn:
        seed_payment_and_settlement_events(conn)
        breaks = run_reconciliation(conn, config.reconcile_sql_path)
        summary = evaluate_sla_and_log_run(conn, config.sla_threshold_seconds)

        print(
            f"Reconciliation finished: status={summary['status_summary']}, "
            f"breaks={breaks}, max_lag={summary['max_settlement_lag_sec']}s."
        )


if __name__ == "__main__":
    main()