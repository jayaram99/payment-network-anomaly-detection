from pathlib import Path
import os


BASE_DIR = Path(__file__).resolve().parents[1]
ANOMALY_FILE = BASE_DIR / "output" / "anomaly_results.csv"
RISK_FILE = BASE_DIR / "output" / "participant_risk_scores.csv"
CHART_DIR = BASE_DIR / "output" / "charts"
MPL_CACHE_DIR = BASE_DIR / "output" / ".matplotlib"
LOCAL_CACHE_DIR = BASE_DIR / "output" / ".cache"

MPL_CACHE_DIR.mkdir(parents=True, exist_ok=True)
LOCAL_CACHE_DIR.mkdir(parents=True, exist_ok=True)
os.environ.setdefault("MPLCONFIGDIR", str(MPL_CACHE_DIR))
os.environ.setdefault("XDG_CACHE_HOME", str(LOCAL_CACHE_DIR))

import matplotlib.pyplot as plt
import pandas as pd
import seaborn as sns


def save_chart(path: Path) -> None:
    plt.tight_layout()
    plt.savefig(path, dpi=150)
    plt.close()


def main() -> None:
    CHART_DIR.mkdir(parents=True, exist_ok=True)
    sns.set_theme(style="whitegrid")

    transactions = pd.read_csv(ANOMALY_FILE, parse_dates=["transaction_timestamp"])
    risk_scores = pd.read_csv(RISK_FILE)

    daily_volume = transactions.set_index("transaction_timestamp").resample("D")["transaction_id"].count()
    plt.figure(figsize=(11, 5))
    daily_volume.plot(color="#2563eb", linewidth=2)
    plt.title("Transaction Volume Over Time")
    plt.xlabel("Date")
    plt.ylabel("Transaction Count")
    save_chart(CHART_DIR / "transaction_volume_over_time.png")

    top_anomaly_participants = (
        transactions[transactions["is_anomaly"] == 1]
        .groupby("participant_id")["transaction_id"]
        .count()
        .sort_values(ascending=False)
        .head(15)
    )
    plt.figure(figsize=(11, 6))
    sns.barplot(x=top_anomaly_participants.values, y=top_anomaly_participants.index, color="#dc2626")
    plt.title("Anomaly Count by Participant")
    plt.xlabel("Anomaly Count")
    plt.ylabel("Participant ID")
    save_chart(CHART_DIR / "anomaly_count_by_participant.png")

    top_risk = risk_scores.head(15)
    plt.figure(figsize=(11, 6))
    sns.barplot(data=top_risk, x="risk_score", y="participant_id", hue="risk_level", dodge=False)
    plt.title("Top High-Risk Participants")
    plt.xlabel("Risk Score")
    plt.ylabel("Participant ID")
    plt.legend(title="Risk Level")
    save_chart(CHART_DIR / "top_high_risk_participants.png")

    plt.figure(figsize=(10, 5))
    sns.histplot(transactions["transaction_amount"], bins=80, color="#16a34a", log_scale=(False, True))
    plt.title("Transaction Amount Distribution")
    plt.xlabel("Transaction Amount")
    plt.ylabel("Count")
    save_chart(CHART_DIR / "transaction_amount_distribution.png")

    plt.figure(figsize=(10, 5))
    sns.histplot(transactions["settlement_delay_hours"], bins=70, color="#9333ea", log_scale=(False, True))
    plt.title("Settlement Delay Distribution")
    plt.xlabel("Settlement Delay Hours")
    plt.ylabel("Count")
    save_chart(CHART_DIR / "settlement_delay_distribution.png")

    print(f"Saved charts to {CHART_DIR}")


if __name__ == "__main__":
    main()
