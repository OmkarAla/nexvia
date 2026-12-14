"""ASGI entry point for the imaging API."""

from __future__ import annotations

from imaging_platform.api.main import create_app
from imaging_platform.config import get_settings
from imaging_platform.db.engine import make_engine, make_session_factory
from imaging_platform.db.repo import init_db
from imaging_platform.models.classifier import DenseNetClassifier


def build_app():
    settings = get_settings()
    engine = make_engine(settings.database_url)
    init_db(engine)
    session_factory = make_session_factory(engine)

    try:
        model_version = DenseNetClassifier(settings.model_dir).model_version
    except FileNotFoundError:
        model_version = "no-checkpoint"

    return create_app(
        session_factory,
        overlay_dir="data/overlays",
        model_version=model_version,
        demo_dir=settings.demo_data_dir,
    )


app = build_app()
