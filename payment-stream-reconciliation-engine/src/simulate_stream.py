from datetime import datetime, timedelta, timezone
import sqlite3


def seed_payment_and_settlement_events(conn: sqlite3.Connection) -> None:
    """Insert sample real-time payment stream events and switch settlement rows."""
    base_time = datetime(2026, 11, 28, 10, 0, 0, tzinfo=timezone.utc)
    ingested_ts = datetime.now(timezone.utc).isoformat()

    stream_rows = [
        ("PAY-9001", "ACC-501", "POS", 1250.00, base_time.isoformat(), ingested_ts),
        ("PAY-9002", "ACC-502", "EFT", 4800.00, (base_time + timedelta(seconds=30)).isoformat(), ingested_ts),
        ("PAY-9003", "ACC-503", "APP", 650.00, (base_time + timedelta(seconds=60)).isoformat(), ingested_ts),
        ("PAY-9004", "ACC-504", "POS", 3100.00, (base_time + timedelta(seconds=90)).isoformat(), ingested_ts),
    ]

    settlement_rows = [
        # Matched & within SLA (45s lag)
        ("SET-1", "PAY-9001", 1250.00, (base_time + timedelta(seconds=45)).isoformat()),
        # Amount mismatch (4800.00 vs 4750.00)
        ("SET-2", "PAY-9002", 4750.00, (base_time + timedelta(seconds=90)).isoformat()),
        # High settlement lag / SLA breach (420s > 300s threshold)
        ("SET-3", "PAY-9003", 650.00, (base_time + timedelta(seconds=480)).isoformat()),
        # PAY-9004 intentionally omitted to trigger MISSING_SETTLEMENT
        # Unmatched switch settlement
        ("SET-5", "PAY-9999", 200.00, (base_time + timedelta(seconds=120)).isoformat()),
    ]

    with conn:
        conn.executemany(
            """
            INSERT OR REPLACE INTO stream_payments
                (payment_ref, account_id, channel, amount_zar, event_ts, ingested_at)
            VALUES (?, ?, ?, ?, ?, ?)
            """,
            stream_rows,
        )
        conn.executemany(
            """
            INSERT OR REPLACE INTO switch_settlements
                (settlement_id, payment_ref, settled_amount_zar, settled_ts)
            VALUES (?, ?, ?, ?)
            """,
            settlement_rows,
        )