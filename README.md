# Payment Network Anomaly Detection

## Project Overview

This project detects unusual payment transaction behavior and participant-level risk patterns using a fully synthetic payment network dataset. It is designed as a polished, recruiter-friendly analytics project that can be cloned, run locally, and reviewed quickly.

The pipeline generates synthetic transactions, injects realistic anomaly patterns, applies multiple anomaly detection methods, scores participant risk, and exports charts for business review.

No real customer, merchant, or bank data is used.

## Business Problem

Payment networks process large volumes of transactions across channels, devices, countries, and participant entities. Risk teams need to quickly identify unusual behavior such as transaction bursts, high-value outliers, abnormal settlement delays, elevated failure rates, and suspicious country/channel combinations.

This project simulates that workflow and produces transaction-level anomaly indicators plus participant-level risk scores that can support fraud operations, compliance monitoring, and payment reliability analysis.

## Dataset Description

The synthetic dataset contains more than 50,000 payment transactions saved at `data/payment_transactions.csv`.

Columns:

- `transaction_id`
- `participant_id`
- `transaction_timestamp`
- `transaction_amount`
- `transaction_type`
- `payment_channel`
- `merchant_category`
- `country`
- `transaction_status`
- `settlement_delay_hours`
- `device_type`
- `risk_flag`

Injected anomaly patterns include:

- Unusually high transaction amounts
- Rapid transaction bursts
- Abnormal settlement delays
- High failure rates
- Unusual country/channel/device combinations
- Participant-level transaction spikes

## Methods Used

Transaction-level anomaly detection:

- Z-score method for statistical outliers
- Isolation Forest for multivariate anomaly detection
- KMeans clustering with distance-based outlier detection

Participant-level risk scoring:

- Anomaly count
- Average transaction amount
- Failed transaction rate
- Average settlement delay
- Transaction frequency

## Folder Structure

```text
payment-network-anomaly-detection/
  README.md
  requirements.txt
  .gitignore
  data/
    payment_transactions.csv
  sql/
    transaction_trend_analysis.sql
    participant_risk_analysis.sql
  src/
    generate_data.py
    anomaly_detection.py
    risk_scoring.py
    visualization.py
  output/
    anomaly_results.csv
    participant_risk_scores.csv
    charts/
```

## Setup Instructions

Create and activate a virtual environment if desired, then install dependencies:

```bash
pip install -r requirements.txt
```

## How to Run

Run the scripts from the project root in this order:

```bash
python src/generate_data.py
python src/anomaly_detection.py
python src/risk_scoring.py
python src/visualization.py
```

Expected outputs:

- `data/payment_transactions.csv`
- `output/anomaly_results.csv`
- `output/participant_risk_scores.csv`
- PNG charts under `output/charts/`

## Charts Generated

- Transaction volume over time
- Anomaly count by participant
- Top high-risk participants
- Transaction amount distribution
- Settlement delay distribution

## SQL Analysis

The `sql/` folder includes reusable SQL scripts for trend and participant-risk analysis:

- `transaction_trend_analysis.sql`
- `participant_risk_analysis.sql`

These scripts are written in PostgreSQL-style SQL and can be adapted for other SQL engines.

## Sample Insights

Example insights this project can surface:

- A small group of participants may drive a disproportionate share of anomalous transactions.
- High-risk participants often combine multiple signals, such as high anomaly counts, elevated failure rates, and frequent transactions.
- Long settlement delays and unusual country/channel/device combinations can indicate operational or fraud-review risk.
- Transaction bursts are easier to detect when participant-level frequency features are included alongside transaction-level features.

## Resume Relevance

This project demonstrates practical analytics skills for payment risk, fraud analytics, and financial data monitoring roles:

- Synthetic data generation for privacy-safe analytics
- Feature engineering for transaction behavior
- Unsupervised anomaly detection using scikit-learn
- Participant-level risk scoring
- SQL-based business analysis
- Data visualization and clear project documentation

## Important Note

This project is for portfolio and learning purposes only. It does not use real customer data and should not be treated as a production fraud detection system.
