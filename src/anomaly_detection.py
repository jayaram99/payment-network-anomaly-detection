from pathlib import Path
import os
import warnings

os.environ.setdefault("LOKY_MAX_CPU_COUNT", "1")
warnings.filterwarnings("ignore", message="Could not find the number of physical cores.*", category=UserWarning)
warnings.filterwarnings("ignore", category=UserWarning, module="joblib.externals.loky.backend.context")

import numpy as np
import pandas as pd
from sklearn.cluster import KMeans
from sklearn.ensemble import IsolationForest
from sklearn.preprocessing import StandardScaler


BASE_DIR = Path(__file__).resolve().parents[1]
DATA_FILE = BASE_DIR / "data" / "payment_transactions.csv"
OUTPUT_DIR = BASE_DIR / "output"
OUTPUT_FILE = OUTPUT_DIR / "anomaly_results.csv"


def load_transactions() -> pd.DataFrame:
    return pd.read_csv(DATA_FILE, parse_dates=["transaction_timestamp"])


def add_behavior_features(df: pd.DataFrame) -> pd.DataFrame:
    df = df.sort_values(["participant_id", "transaction_timestamp"]).copy()
    df["is_failed"] = (df["transaction_status"] == "failed").astype(int)
    df["hour"] = df["transaction_timestamp"].dt.hour
    df["day_of_week"] = df["transaction_timestamp"].dt.dayofweek

    df["participant_txn_count"] = df.groupby("participant_id")["transaction_id"].transform("count")
    df["participant_avg_amount"] = df.groupby("participant_id")["transaction_amount"].transform("mean")
    df["participant_failed_rate"] = df.groupby("participant_id")["is_failed"].transform("mean")
    df["participant_avg_delay"] = df.groupby("participant_id")["settlement_delay_hours"].transform("mean")

    df["minutes_since_prior_txn"] = (
        df.groupby("participant_id")["transaction_timestamp"].diff().dt.total_seconds().div(60).fillna(9999)
    )
    df["rapid_repeat_flag"] = (df["minutes_since_prior_txn"] <= 10).astype(int)
    df["unusual_combo_flag"] = (
        df["country"].isin(["SG", "BR", "MX"])
        & df["payment_channel"].isin(["wire", "real_time_payment"])
        & df["device_type"].isin(["api", "atm"])
    ).astype(int)

    return df


def detect_with_z_score(df: pd.DataFrame) -> pd.Series:
    cols = ["transaction_amount", "settlement_delay_hours", "participant_txn_count", "participant_failed_rate"]
    z_scores = pd.DataFrame(index=df.index)
    for col in cols:
        std = df[col].std()
        z_scores[col] = 0 if std == 0 else (df[col] - df[col].mean()) / std
    return (z_scores.abs() > 3).any(axis=1).astype(int)


def detect_with_isolation_forest(features: pd.DataFrame) -> pd.Series:
    model = IsolationForest(n_estimators=120, contamination=0.04, random_state=42)
    predictions = model.fit_predict(features)
    return pd.Series((predictions == -1).astype(int), index=features.index)


def detect_with_kmeans(features: pd.DataFrame) -> pd.Series:
    model = KMeans(n_clusters=5, random_state=42, n_init=10)
    clusters = model.fit_predict(features)
    distances = np.linalg.norm(features.to_numpy() - model.cluster_centers_[clusters], axis=1)
    threshold = np.percentile(distances, 96)
    return pd.Series((distances >= threshold).astype(int), index=features.index)


def main() -> None:
    OUTPUT_DIR.mkdir(parents=True, exist_ok=True)

    df = add_behavior_features(load_transactions())
    model_columns = [
        "transaction_amount",
        "settlement_delay_hours",
        "is_failed",
        "hour",
        "day_of_week",
        "participant_txn_count",
        "participant_avg_amount",
        "participant_failed_rate",
        "participant_avg_delay",
        "minutes_since_prior_txn",
        "rapid_repeat_flag",
        "unusual_combo_flag",
    ]

    scaler = StandardScaler()
    scaled_features = pd.DataFrame(
        scaler.fit_transform(df[model_columns]),
        columns=model_columns,
        index=df.index,
    )

    df["zscore_anomaly"] = detect_with_z_score(df)
    df["isolation_forest_anomaly"] = detect_with_isolation_forest(scaled_features)
    df["kmeans_anomaly"] = detect_with_kmeans(scaled_features)
    df["anomaly_score"] = (
        df["zscore_anomaly"] + df["isolation_forest_anomaly"] + df["kmeans_anomaly"]
    )
    df["is_anomaly"] = (df["anomaly_score"] >= 1).astype(int)

    output_columns = [
        "transaction_id",
        "participant_id",
        "transaction_timestamp",
        "transaction_amount",
        "transaction_type",
        "payment_channel",
        "merchant_category",
        "country",
        "transaction_status",
        "settlement_delay_hours",
        "device_type",
        "risk_flag",
        "zscore_anomaly",
        "isolation_forest_anomaly",
        "kmeans_anomaly",
        "anomaly_score",
        "is_anomaly",
    ]
    df[output_columns].to_csv(OUTPUT_FILE, index=False)

    print(f"Detected {df['is_anomaly'].sum():,} anomalous transactions.")
    print(f"Saved anomaly results to {OUTPUT_FILE}")


if __name__ == "__main__":
    main()
