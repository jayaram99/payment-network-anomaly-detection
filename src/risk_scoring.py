from pathlib import Path

import numpy as np
import pandas as pd


BASE_DIR = Path(__file__).resolve().parents[1]
ANOMALY_FILE = BASE_DIR / "output" / "anomaly_results.csv"
OUTPUT_DIR = BASE_DIR / "output"
OUTPUT_FILE = OUTPUT_DIR / "participant_risk_scores.csv"


def min_max(series: pd.Series) -> pd.Series:
    if series.max() == series.min():
        return pd.Series(np.zeros(len(series)), index=series.index)
    return (series - series.min()) / (series.max() - series.min())


def assign_risk_level(score: float) -> str:
    if score >= 75:
        return "high"
    if score >= 45:
        return "medium"
    return "low"


def main() -> None:
    OUTPUT_DIR.mkdir(parents=True, exist_ok=True)
    df = pd.read_csv(ANOMALY_FILE, parse_dates=["transaction_timestamp"])
    df["is_failed"] = (df["transaction_status"] == "failed").astype(int)

    participant = (
        df.groupby("participant_id")
        .agg(
            transaction_count=("transaction_id", "count"),
            anomaly_count=("is_anomaly", "sum"),
            average_transaction_amount=("transaction_amount", "mean"),
            failed_transaction_rate=("is_failed", "mean"),
            average_settlement_delay_hours=("settlement_delay_hours", "mean"),
            first_transaction=("transaction_timestamp", "min"),
            last_transaction=("transaction_timestamp", "max"),
        )
        .reset_index()
    )

    active_days = (
        (participant["last_transaction"] - participant["first_transaction"]).dt.total_seconds() / 86_400
    ).clip(lower=1)
    participant["transaction_frequency_per_day"] = participant["transaction_count"] / active_days

    participant["risk_score"] = (
        0.34 * min_max(participant["anomaly_count"])
        + 0.18 * min_max(participant["average_transaction_amount"])
        + 0.20 * min_max(participant["failed_transaction_rate"])
        + 0.14 * min_max(participant["average_settlement_delay_hours"])
        + 0.14 * min_max(participant["transaction_frequency_per_day"])
    ) * 100

    participant["risk_score"] = participant["risk_score"].round(2)
    participant["risk_level"] = participant["risk_score"].apply(assign_risk_level)
    participant["average_transaction_amount"] = participant["average_transaction_amount"].round(2)
    participant["failed_transaction_rate"] = participant["failed_transaction_rate"].round(4)
    participant["average_settlement_delay_hours"] = participant["average_settlement_delay_hours"].round(2)
    participant["transaction_frequency_per_day"] = participant["transaction_frequency_per_day"].round(2)

    participant = participant.sort_values("risk_score", ascending=False)
    participant.to_csv(OUTPUT_FILE, index=False)

    print(f"Scored {len(participant):,} participants.")
    print(f"Saved participant risk scores to {OUTPUT_FILE}")


if __name__ == "__main__":
    main()
