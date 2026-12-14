"""Seed the demo database by scoring a bounded slice of the synthetic data."""

from __future__ import annotations

import argparse

import pandas as pd

from fraud_platform.config import get_settings
from fraud_platform.db.engine import make_engine, make_session_factory
from fraud_platform.db.repo import init_db
from fraud_platform.features.service import FeatureService
from fraud_platform.models.scorer import Scorer
from fraud_platform.scoring import score_transaction


def main() -> None:
    parser = argparse.ArgumentParser(description="Seed demo transactions and alerts")
    parser.add_argument("--limit", type=int, default=600)
    args = parser.parse_args()

    settings = get_settings()
    engine = make_engine(settings.database_url)
    init_db(engine)
    session_factory = make_session_factory(engine)

    frame = pd.read_csv(settings.demo_data_path)
    if settings.feature_backend == "ieee":
        from fraud_platform.features.ieee_service import IeeeFeatureService

        features = IeeeFeatureService(
            settings.ieee_features_path, fallback=FeatureService.from_dataframe(frame)
        )
    else:
        features = FeatureService.from_dataframe(frame)
    scorer = Scorer.load(settings.model_dir)

    seeded = 0
    alerts = 0
    ordered = frame.sort_values("event_time").reset_index(drop=True)
    train_window = ordered.head(int(len(ordered) * 0.7))
    sample = train_window.sample(n=min(args.limit, len(train_window)), random_state=7)
    for row in sample.sort_values("event_time").itertuples(index=False):
        result = score_transaction(
            {
                "transaction_id": row.transaction_id,
                "card_id": row.card_id,
                "event_time": pd.Timestamp(row.event_time).isoformat(),
                "amount": float(row.amount),
                "device_id": row.device_id,
                "email_domain": row.email_domain,
                "addr_id": row.addr_id,
            },
            features,
            scorer,
            session_factory,
            settings.alert_threshold,
        )
        seeded += 1
        if result.score >= settings.alert_threshold:
            alerts += 1

    print(f"seeded {seeded} transactions, {alerts} above threshold {settings.alert_threshold}")


if __name__ == "__main__":
    main()
