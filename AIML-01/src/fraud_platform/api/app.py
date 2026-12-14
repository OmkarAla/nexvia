"""ASGI entry point: build the app from environment configuration."""

from __future__ import annotations

import pandas as pd

from fraud_platform.api.main import create_app
from fraud_platform.config import get_settings
from fraud_platform.db.engine import make_engine, make_session_factory
from fraud_platform.db.repo import init_db
from fraud_platform.features.provider import build_feature_provider
from fraud_platform.models.scorer import Scorer


def build_app():
    settings = get_settings()
    engine = make_engine(settings.database_url)
    init_db(engine)
    session_factory = make_session_factory(engine)

    frame = pd.read_csv(settings.demo_data_path)
    features = build_feature_provider(settings, frame)
    scorer = Scorer.load(settings.model_dir)

    return create_app(settings, scorer, features, session_factory)


app = build_app()
