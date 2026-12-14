"""Worker entry point: poll Orthanc and process stable studies."""

from __future__ import annotations

import logging
import time
from pathlib import Path

from imaging_platform.config import get_settings
from imaging_platform.db.engine import make_engine, make_session_factory
from imaging_platform.db.repo import init_db
from imaging_platform.dicom.client import OrthancClient
from imaging_platform.models.classifier import DenseNetClassifier
from imaging_platform.worker.main import run_once


def main() -> None:
    logging.basicConfig(level=logging.INFO, format="%(asctime)s %(levelname)s %(message)s")
    settings = get_settings()

    engine = make_engine(settings.database_url)
    init_db(engine)
    session_factory = make_session_factory(engine)

    client = OrthancClient(settings.orthanc_url, settings.orthanc_user, settings.orthanc_password)
    classifier = DenseNetClassifier(settings.model_dir)
    overlay_dir = Path("data/overlays")

    segmenter = None
    try:
        from imaging_platform.models.segmenter import SpleenSegmenter

        segmenter = SpleenSegmenter(settings.model_dir)
    except FileNotFoundError:
        print("segmentation checkpoint not found; CT segmentation disabled", flush=True)

    while True:
        result = run_once(client, session_factory, classifier, overlay_dir, segmenter)
        print(result, flush=True)
        time.sleep(settings.poll_interval_seconds)


if __name__ == "__main__":
    main()
