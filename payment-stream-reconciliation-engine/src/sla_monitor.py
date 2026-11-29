from datetime import datetime, timezone
import sqlite3


def evaluate_sla_and_log_run(
    conn: sqlite3.Connection, sla_threshold_seconds: int = 300
) -> dict[str, object]:
    """Compute settlement lag, check SLA threshold, and persist operational run log."""
    run_ts = datetime.now(timezone.utc).isoformat()

    total_stream = int(
        conn.execute("SELECT COUNT(*) AS c FROM stream_payments").fetchone()["c"]
    )
    matched_count = int(
        conn.execute(
            """
            SELECT COUNT(*) AS c
            FROM stream_payments sp
            INNER JOIN switch_settlements ss ON sp.payment_ref = ss.payment_ref
            """
        ).fetchone()["c"]
    )
    break_count = int(
        conn.execute("SELECT COUNT(*) AS c FROM reconciliation_breaks").fetchone()["c"]
    )

    pairs = conn.execute(
        """
        SELECT sp.event_ts, ss.settled_ts
        FROM stream_payments sp
        INNER JOIN switch_settlements ss ON sp.payment_ref = ss.payment_ref
        """
    ).fetchall()

    max_lag_sec = 0.0
    for row in pairs:
        event_dt = datetime.fromisoformat(row["event_ts"])
        settled_dt = datetime.fromisoformat(row["settled_ts"])
        lag = max(0.0, (settled_dt - event_dt).total_seconds())
        if lag > max_lag_sec:
            max_lag_sec = lag

    sla_breached = 1 if max_lag_sec > sla_threshold_seconds else 0
    status_summary = (
        "SLA_BREACH_AND_BREAKS"
        if sla_breached and break_count > 0
        else "SLA_BREACH"
        if sla_breached
        else "BREAKS_DETECTED"
        if break_count > 0
        else "HEALTHY"
    )

    with conn:
        conn.execute(
            """
            INSERT INTO pipeline_sla_runs (
                run_ts,
                total_stream_events,
                matched_events,
                break_count,
                max_settlement_lag_sec,
                sla_breached,
                status_summary
            )
            VALUES (?, ?, ?, ?, ?, ?, ?)
            """,
            (
                run_ts,
                total_stream,
                matched_count,
                break_count,
                max_lag_sec,
                sla_breached,
                status_summary,
            ),
        )

    return {
        "total_stream_events": total_stream,
        "matched_events": matched_count,
        "break_count": break_count,
        "max_settlement_lag_sec": max_lag_sec,
        "sla_breached": bool(sla_breached),
        "status_summary": status_summary,
    }