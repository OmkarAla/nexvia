"""Kafka consumer entry point."""

from __future__ import annotations

import logging

import pandas as pd

from fraud_platform.config import get_settings
from fraud_platform.db.engine import make_engine, make_session_factory
from fraud_platform.db.repo import init_db
from fraud_platform.features.provider import build_feature_provider
from fraud_platform.models.scorer import Scorer
from fraud_platform.streaming.bus import KafkaConsumer
from fraud_platform.streaming.consumer import run


def main() -> None:
    logging.basicConfig(level=logging.INFO, format="%(asctime)s %(levelname)s %(message)s")
    settings = get_settings()

    engine = make_engine(settings.database_url)
    init_db(engine)
    session_factory = make_session_factory(engine)

    features = build_feature_provider(settings, pd.read_csv(settings.demo_data_path))
    scorer = Scorer.load(settings.model_dir)

    consumer = KafkaConsumer(
        settings.kafka_bootstrap, group_id="fraud-scorer", topics=[settings.raw_topic]
    )
    run(consumer, features, scorer, session_factory, settings)


if __name__ == "__main__":
    main()
