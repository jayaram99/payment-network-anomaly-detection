from pathlib import Path

import numpy as np
import pandas as pd


BASE_DIR = Path(__file__).resolve().parents[1]
DATA_DIR = BASE_DIR / "data"
OUTPUT_DIR = BASE_DIR / "output"
N_TRANSACTIONS = 50_000
RANDOM_SEED = 42


def build_base_transactions() -> pd.DataFrame:
    """Create realistic synthetic payment transaction records."""
    rng = np.random.default_rng(RANDOM_SEED)

    participant_ids = [f"P{str(i).zfill(5)}" for i in range(1, 2001)]
    transaction_types = ["purchase", "refund", "transfer", "withdrawal", "bill_payment"]
    payment_channels = ["card", "ach", "wire", "wallet", "real_time_payment"]
    merchant_categories = [
        "groceries",
        "travel",
        "electronics",
        "utilities",
        "restaurants",
        "healthcare",
        "financial_services",
        "fuel",
    ]
    countries = ["US", "CA", "GB", "DE", "IN", "SG", "BR", "MX"]
    statuses = ["completed", "failed", "pending"]
    device_types = ["mobile", "desktop", "pos_terminal", "api", "atm"]

    start = pd.Timestamp("2025-01-01")
    timestamps = start + pd.to_timedelta(
        rng.integers(0, 90 * 24 * 60 * 60, size=N_TRANSACTIONS), unit="s"
    )

    participant_probability = rng.zipf(a=1.8, size=len(participant_ids)).astype(float)
    participant_probability = participant_probability / participant_probability.sum()

    base_amount = rng.lognormal(mean=3.7, sigma=1.0, size=N_TRANSACTIONS).round(2)
    base_amount = np.clip(base_amount, 2.0, 12_000.0)

    df = pd.DataFrame(
        {
            "transaction_id": [f"TXN{str(i).zfill(8)}" for i in range(1, N_TRANSACTIONS + 1)],
            "participant_id": rng.choice(participant_ids, size=N_TRANSACTIONS, p=participant_probability),
            "transaction_timestamp": timestamps,
            "transaction_amount": base_amount,
            "transaction_type": rng.choice(
                transaction_types, size=N_TRANSACTIONS, p=[0.58, 0.08, 0.18, 0.06, 0.10]
            ),
            "payment_channel": rng.choice(
                payment_channels, size=N_TRANSACTIONS, p=[0.48, 0.17, 0.08, 0.20, 0.07]
            ),
            "merchant_category": rng.choice(merchant_categories, size=N_TRANSACTIONS),
            "country": rng.choice(countries, size=N_TRANSACTIONS, p=[0.58, 0.08, 0.07, 0.06, 0.08, 0.05, 0.04, 0.04]),
            "transaction_status": rng.choice(statuses, size=N_TRANSACTIONS, p=[0.92, 0.05, 0.03]),
            "settlement_delay_hours": rng.gamma(shape=2.2, scale=4.0, size=N_TRANSACTIONS).round(2),
            "device_type": rng.choice(device_types, size=N_TRANSACTIONS, p=[0.47, 0.24, 0.16, 0.10, 0.03]),
            "risk_flag": "normal",
        }
    )

    return df.sort_values("transaction_timestamp").reset_index(drop=True)


def inject_anomalies(df: pd.DataFrame) -> pd.DataFrame:
    """Inject interpretable anomaly patterns into the synthetic dataset."""
    rng = np.random.default_rng(RANDOM_SEED + 1)
    df = df.copy()

    high_amount_idx = rng.choice(df.index, size=450, replace=False)
    df.loc[high_amount_idx, "transaction_amount"] = rng.lognormal(mean=5.9, sigma=0.65, size=450).round(2)
    df.loc[high_amount_idx, "risk_flag"] = "high_amount"

    delay_idx = rng.choice(df.index.difference(high_amount_idx), size=550, replace=False)
    df.loc[delay_idx, "settlement_delay_hours"] = rng.uniform(48, 240, size=550).round(2)
    df.loc[delay_idx, "risk_flag"] = "abnormal_delay"

    failure_participants = rng.choice(df["participant_id"].unique(), size=45, replace=False)
    failure_idx = df[df["participant_id"].isin(failure_participants)].sample(
        n=min(900, df[df["participant_id"].isin(failure_participants)].shape[0]),
        random_state=RANDOM_SEED,
    ).index
    df.loc[failure_idx, "transaction_status"] = "failed"
    df.loc[failure_idx, "risk_flag"] = "high_failure_rate"

    combo_idx = rng.choice(df.index.difference(high_amount_idx), size=500, replace=False)
    df.loc[combo_idx, "country"] = rng.choice(["SG", "BR", "MX"], size=len(combo_idx))
    df.loc[combo_idx, "payment_channel"] = rng.choice(["wire", "real_time_payment"], size=len(combo_idx))
    df.loc[combo_idx, "device_type"] = rng.choice(["api", "atm"], size=len(combo_idx))
    df.loc[combo_idx, "risk_flag"] = "unusual_country_channel"

    burst_participants = rng.choice(df["participant_id"].unique(), size=25, replace=False)
    burst_rows = []
    next_id = len(df) + 1
    for participant_id in burst_participants:
        burst_start = pd.Timestamp("2025-02-15") + pd.to_timedelta(rng.integers(0, 15 * 24 * 60), unit="m")
        for offset_seconds in rng.integers(0, 20 * 60, size=35):
            burst_rows.append(
                {
                    "transaction_id": f"TXN{str(next_id).zfill(8)}",
                    "participant_id": participant_id,
                    "transaction_timestamp": burst_start + pd.to_timedelta(int(offset_seconds), unit="s"),
                    "transaction_amount": round(float(rng.lognormal(mean=3.4, sigma=0.8)), 2),
                    "transaction_type": rng.choice(["purchase", "transfer"]),
                    "payment_channel": rng.choice(["card", "wallet", "real_time_payment"]),
                    "merchant_category": rng.choice(["electronics", "financial_services", "travel"]),
                    "country": rng.choice(["US", "CA", "GB"]),
                    "transaction_status": rng.choice(["completed", "failed"], p=[0.78, 0.22]),
                    "settlement_delay_hours": round(float(rng.gamma(shape=2.0, scale=4.5)), 2),
                    "device_type": rng.choice(["mobile", "api"]),
                    "risk_flag": "rapid_burst",
                }
            )
            next_id += 1

    spike_participants = rng.choice(df["participant_id"].unique(), size=20, replace=False)
    spike_rows = []
    for participant_id in spike_participants:
        spike_day = pd.Timestamp("2025-03-05") + pd.to_timedelta(rng.integers(0, 10), unit="D")
        for offset_minutes in rng.integers(0, 24 * 60, size=28):
            spike_rows.append(
                {
                    "transaction_id": f"TXN{str(next_id).zfill(8)}",
                    "participant_id": participant_id,
                    "transaction_timestamp": spike_day + pd.to_timedelta(int(offset_minutes), unit="m"),
                    "transaction_amount": round(float(rng.lognormal(mean=4.1, sigma=0.9)), 2),
                    "transaction_type": rng.choice(["purchase", "transfer", "bill_payment"]),
                    "payment_channel": rng.choice(["card", "ach", "wallet"]),
                    "merchant_category": rng.choice(["utilities", "healthcare", "financial_services"]),
                    "country": rng.choice(["US", "IN", "DE"]),
                    "transaction_status": rng.choice(["completed", "failed"], p=[0.84, 0.16]),
                    "settlement_delay_hours": round(float(rng.gamma(shape=2.5, scale=5.0)), 2),
                    "device_type": rng.choice(["mobile", "desktop", "api"]),
                    "risk_flag": "participant_spike",
                }
            )
            next_id += 1

    anomaly_rows = pd.DataFrame(burst_rows + spike_rows)
    df = pd.concat([df, anomaly_rows], ignore_index=True)
    return df.sort_values("transaction_timestamp").reset_index(drop=True)


def main() -> None:
    DATA_DIR.mkdir(parents=True, exist_ok=True)
    OUTPUT_DIR.mkdir(parents=True, exist_ok=True)

    transactions = inject_anomalies(build_base_transactions())
    transactions["transaction_timestamp"] = transactions["transaction_timestamp"].dt.strftime("%Y-%m-%d %H:%M:%S")
    transactions.to_csv(DATA_DIR / "payment_transactions.csv", index=False)

    print(f"Generated {len(transactions):,} synthetic transactions.")
    print(f"Saved dataset to {DATA_DIR / 'payment_transactions.csv'}")


if __name__ == "__main__":
    main()
