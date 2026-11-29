DELETE FROM reconciliation_breaks;

-- 1. Missing settlement (present in stream_payments, absent in switch_settlements)
INSERT INTO reconciliation_breaks (
    payment_ref,
    break_type,
    stream_amount_zar,
    settled_amount_zar,
    amount_diff_zar,
    detected_at
)
SELECT
    sp.payment_ref,
    'MISSING_SETTLEMENT',
    sp.amount_zar,
    NULL,
    sp.amount_zar,
    :detected_at
FROM stream_payments sp
LEFT JOIN switch_settlements ss
    ON sp.payment_ref = ss.payment_ref
WHERE ss.payment_ref IS NULL;

-- 2. Amount mismatch (present in both, amounts differ)
INSERT INTO reconciliation_breaks (
    payment_ref,
    break_type,
    stream_amount_zar,
    settled_amount_zar,
    amount_diff_zar,
    detected_at
)
SELECT
    sp.payment_ref,
    'AMOUNT_MISMATCH',
    sp.amount_zar,
    ss.settled_amount_zar,
    ROUND(sp.amount_zar - ss.settled_amount_zar, 2),
    :detected_at
FROM stream_payments sp
INNER JOIN switch_settlements ss
    ON sp.payment_ref = ss.payment_ref
WHERE ROUND(ABS(sp.amount_zar - ss.settled_amount_zar), 2) > 0.00;

-- 3. Unmatched settlement (settled at switch without a stream event)
INSERT INTO reconciliation_breaks (
    payment_ref,
    break_type,
    stream_amount_zar,
    settled_amount_zar,
    amount_diff_zar,
    detected_at
)
SELECT
    ss.payment_ref,
    'UNMATCHED_SETTLEMENT',
    NULL,
    ss.settled_amount_zar,
    ROUND(-ss.settled_amount_zar, 2),
    :detected_at
FROM switch_settlements ss
LEFT JOIN stream_payments sp
    ON ss.payment_ref = sp.payment_ref
WHERE sp.payment_ref IS NULL;