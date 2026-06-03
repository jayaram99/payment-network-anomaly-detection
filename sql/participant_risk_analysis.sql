-- Participant-level risk analysis for synthetic payment network data.
-- Use this with payment_transactions, or adapt references to anomaly_results if loaded.

-- Participant risk signals based on transaction behavior.
SELECT
    participant_id,
    COUNT(*) AS transaction_count,
    SUM(CASE WHEN risk_flag <> 'normal' THEN 1 ELSE 0 END) AS injected_risk_event_count,
    ROUND(AVG(transaction_amount), 2) AS average_transaction_amount,
    ROUND(MAX(transaction_amount), 2) AS maximum_transaction_amount,
    ROUND(AVG(settlement_delay_hours), 2) AS average_settlement_delay_hours,
    ROUND(
        100.0 * SUM(CASE WHEN transaction_status = 'failed' THEN 1 ELSE 0 END) / COUNT(*),
        2
    ) AS failed_transaction_rate_pct,
    COUNT(DISTINCT country) AS countries_used,
    COUNT(DISTINCT payment_channel) AS channels_used
FROM payment_transactions
GROUP BY participant_id
ORDER BY injected_risk_event_count DESC, failed_transaction_rate_pct DESC, transaction_count DESC
LIMIT 25;

-- Participants with unusually concentrated same-day activity.
SELECT
    participant_id,
    DATE(transaction_timestamp) AS transaction_date,
    COUNT(*) AS daily_transaction_count,
    ROUND(SUM(transaction_amount), 2) AS daily_transaction_amount,
    SUM(CASE WHEN transaction_status = 'failed' THEN 1 ELSE 0 END) AS failed_transactions
FROM payment_transactions
GROUP BY participant_id, DATE(transaction_timestamp)
HAVING COUNT(*) >= 20
ORDER BY daily_transaction_count DESC, daily_transaction_amount DESC;

-- Participants using unusual country/channel combinations.
SELECT
    participant_id,
    country,
    payment_channel,
    device_type,
    COUNT(*) AS transaction_count,
    ROUND(AVG(transaction_amount), 2) AS average_transaction_amount
FROM payment_transactions
WHERE country IN ('SG', 'BR', 'MX')
  AND payment_channel IN ('wire', 'real_time_payment')
  AND device_type IN ('api', 'atm')
GROUP BY participant_id, country, payment_channel, device_type
ORDER BY transaction_count DESC;
