CREATE TABLE IF NOT EXISTS stream_payments (
    payment_ref TEXT PRIMARY KEY,
    account_id TEXT NOT NULL,
    channel TEXT NOT NULL,
    amount_zar REAL NOT NULL,
    event_ts TEXT NOT NULL,
    ingested_at TEXT NOT NULL
);

CREATE TABLE IF NOT EXISTS switch_settlements (
    settlement_id TEXT PRIMARY KEY,
    payment_ref TEXT NOT NULL,
    settled_amount_zar REAL NOT NULL,
    settled_ts TEXT NOT NULL
);

CREATE TABLE IF NOT EXISTS reconciliation_breaks (
    break_id INTEGER PRIMARY KEY AUTOINCREMENT,
    payment_ref TEXT NOT NULL,
    break_type TEXT NOT NULL,
    stream_amount_zar REAL,
    settled_amount_zar REAL,
    amount_diff_zar REAL,
    detected_at TEXT NOT NULL
);

CREATE TABLE IF NOT EXISTS pipeline_sla_runs (
    run_id INTEGER PRIMARY KEY AUTOINCREMENT,
    run_ts TEXT NOT NULL,
    total_stream_events INTEGER NOT NULL,
    matched_events INTEGER NOT NULL,
    break_count INTEGER NOT NULL,
    max_settlement_lag_sec REAL NOT NULL,
    sla_breached INTEGER NOT NULL,
    status_summary TEXT NOT NULL
);