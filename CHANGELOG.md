# Changelog

All notable changes to this repository are recorded here. The format follows
[Keep a Changelog](https://keepachangelog.com/en/1.1.0/), and the projects use
semantic versioning.

## [1.0.0] - 2026-12-14

### Added

- **Fraud Platform** (`AIML-01`): Kafka replay pipeline, XGBoost scorer with TreeSHAP,
  GraphSAGE card model with a logistic blend, Feast feature store with online serving,
  Postgres persistence, FastAPI, React review dashboard, Evidently drift reports,
  human-gated retraining requests, hash-chained audit log, and Kustomize manifests.
- **Imaging Platform** (`AIML-02`): Orthanc/DICOMweb ingestion, DenseNet-121 findings with
  Grad-CAM, MONAI 3D U-Net segmentation, FastAPI, React + Cornerstone3D viewer,
  approve/reject workflow with an audit chain, and a DVC data pipeline.
- Demo scripts and presentation decks for both projects.
- Architecture decision records in `docs/decisions.md`.

### Engineering

- CI for both projects: Python, dashboard, and fraud integration jobs.
- 84 fraud backend tests (including 3 integration), 38 imaging backend tests, and
  14 frontend tests.
- TypeScript strict builds for both dashboards.
- Docker Compose stacks and Kubernetes evidence for the fraud stack.
- Repository hygiene: MIT license, dependency updates, and honest model/limitation docs.

### Known limitations

- The fraud demo uses synthetic data; the IEEE-CIS model is trained on a 30k-row sample.
- Feast serving is transaction-keyed; a streaming card-state writer is future work.
- Imaging models are research/education only, not calibrated for clinical use.
