"""Feature provider for the real IEEE-CIS model.

The raw IEEE-CIS sample is not redistributed, so the 386-feature matrix is
built locally and keyed by transaction_id. Unknown transactions fall back to
the in-process 13-feature provider.
"""

from __future__ import annotations

import logging
from pathlib import Path

import pandas as pd

from fraud_platform.features.service import FeatureService

logger = logging.getLogger(__name__)


class IeeeFeatureService:
    def __init__(self, features_path: str | Path, fallback: FeatureService | None = None) -> None:
        frame = pd.read_parquet(features_path)
        if "transaction_id" not in frame.columns:
            raise ValueError("IEEE feature table must contain transaction_id")
        frame["transaction_id"] = frame["transaction_id"].astype(str)
        self._frame = frame.set_index("transaction_id")
        self._names = [column for column in self._frame.columns]
        self._fallback = fallback

    def feature_names(self) -> list[str]:
        return list(self._names)

    def get_features(
        self,
        card_id: str,
        event_time: pd.Timestamp,
        amount: float,
        device_id: str,
        email_domain: str,
        addr_id: str,
        transaction_id: str | None = None,
    ) -> dict[str, float]:
        if transaction_id is not None and str(transaction_id) in self._frame.index:
            row = self._frame.loc[str(transaction_id)]
            if isinstance(row, pd.DataFrame):
                row = row.iloc[0]
            return row.reindex(self._names).fillna(0.0).astype(float).to_dict()

        if self._fallback is not None:
            logger.info("unknown IEEE transaction %s; using local fallback", transaction_id)
            return self._fallback.get_features(
                card_id, event_time, amount, device_id, email_domain, addr_id, transaction_id
            )
        return {name: 0.0 for name in self._names}
