-- Transaction trend analysis for synthetic payment network data.
-- Compatible with PostgreSQL-style SQL. Adjust date functions as needed for other engines.

-- Daily transaction volume, value, failures, and anomaly rate.
SELECT
    DATE(transaction_timestamp) AS transaction_date,
    COUNT(*) AS transaction_count,
    ROUND(SUM(transaction_amount), 2) AS total_transaction_amount,
    ROUND(AVG(transaction_amount), 2) AS average_transaction_amount,
    SUM(CASE WHEN transaction_status = 'failed' THEN 1 ELSE 0 END) AS failed_transactions,
    ROUND(
        100.0 * SUM(CASE WHEN transaction_status = 'failed' THEN 1 ELSE 0 END) / COUNT(*),
        2
    ) AS failed_transaction_rate_pct,
    SUM(CASE WHEN risk_flag <> 'normal' THEN 1 ELSE 0 END) AS injected_risk_events
FROM payment_transactions
GROUP BY DATE(transaction_timestamp)
ORDER BY transaction_date;

-- Channel and country combinations with elevated failure rates.
SELECT
    country,
    payment_channel,
    COUNT(*) AS transaction_count,
    ROUND(AVG(transaction_amount), 2) AS average_transaction_amount,
    ROUND(AVG(settlement_delay_hours), 2) AS average_settlement_delay_hours,
    ROUND(
        100.0 * SUM(CASE WHEN transaction_status = 'failed' THEN 1 ELSE 0 END) / COUNT(*),
        2
    ) AS failed_transaction_rate_pct
FROM payment_transactions
GROUP BY country, payment_channel
HAVING COUNT(*) >= 50
ORDER BY failed_transaction_rate_pct DESC, transaction_count DESC;

-- Hourly transaction patterns for burst detection review.
SELECT
    EXTRACT(HOUR FROM transaction_timestamp) AS transaction_hour,
    COUNT(*) AS transaction_count,
    ROUND(AVG(transaction_amount), 2) AS average_transaction_amount,
    ROUND(AVG(settlement_delay_hours), 2) AS average_settlement_delay_hours
FROM payment_transactions
GROUP BY EXTRACT(HOUR FROM transaction_timestamp)
ORDER BY transaction_hour;
