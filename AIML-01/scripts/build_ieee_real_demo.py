"""Build the local real-data demo inputs for the 386-feature IEEE-CIS model.

Inputs (not committed; fetch with your Kaggle credentials):
  data/ieee/raw_30k.parquet          raw IEEE features (30k rows)
  data/ieee/transactions.parquet     8-column transaction schema (150k rows)

Outputs:
  data/ieee/features_30k.parquet     transaction_id + 386 model features
  data/ieee/transactions_ieee_demo.csv  30k rows whose IDs exist in the feature table
"""

from __future__ import annotations

import argparse
import json
from pathlib import Path

import pandas as pd

from fraud_platform.models.train_ieee import prepare_matrix


def main() -> None:
    parser = argparse.ArgumentParser(description="Build IEEE-CIS real-demo inputs")
    parser.add_argument("--data-dir", default="data/ieee")
    parser.add_argument("--artifact-dir", default="artifacts/ieee")
    args = parser.parse_args()

    data_dir = Path(args.data_dir)
    raw = pd.read_parquet(data_dir / "raw_30k.parquet")
    raw["transaction_id"] = "ieee-" + raw["transaction_id"].astype(str)
    raw["event_time"] = pd.to_datetime(raw["event_time"], utc=True)
    matrix, _labels, _times, names = prepare_matrix(raw)
    expected = json.loads((Path(args.artifact_dir) / "feature_names.json").read_text())
    if names != expected:
        raise SystemExit("feature order does not match artifacts/ieee/feature_names.json")

    out_features = matrix.copy()
    out_features.insert(0, "transaction_id", raw["transaction_id"].astype(str).to_numpy())
    out_features.to_parquet(data_dir / "features_30k.parquet", index=False)

    transactions = pd.read_parquet(data_dir / "transactions.parquet")
    transactions["transaction_id"] = "ieee-" + transactions["transaction_id"].astype(str)
    transactions = transactions[
        transactions["transaction_id"].isin(out_features["transaction_id"])
    ].sort_values("event_time")
    transactions.to_csv(data_dir / "transactions_ieee_demo.csv", index=False)
    print(f"features: {len(out_features)} rows; demo transactions: {len(transactions)}")


if __name__ == "__main__":
    main()
