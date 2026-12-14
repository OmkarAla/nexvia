"""Choose the feature provider from configuration."""

from __future__ import annotations

import logging

import pandas as pd

from fraud_platform.config import Settings
from fraud_platform.features.service import FeatureService

logger = logging.getLogger(__name__)


def build_feature_provider(settings: Settings, frame: pd.DataFrame):
    local = FeatureService.from_dataframe(frame)
    if settings.feature_backend == "ieee":
        try:
            from fraud_platform.features.ieee_service import IeeeFeatureService

            return IeeeFeatureService(settings.ieee_features_path, fallback=local)
        except Exception:  # noqa: BLE001 - fall back to the local provider if data is missing
            logger.warning(
                "IEEE feature table unavailable; using in-process features", exc_info=True
            )
            return local
    if settings.feature_backend != "feast":
        return local

    try:
        from fraud_platform.features.feast_service import FeastFeatureService

        return FeastFeatureService(settings.feast_repo_path, fallback=local)
    except Exception:  # noqa: BLE001 - serving must not depend on Feast being up
        logger.warning("Feast provider unavailable; using in-process features", exc_info=True)
        return local
