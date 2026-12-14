# AIML-01 - Fraud Platform

Real-time transaction fraud scoring. Project-based internship deliverable (fraud detection vertical).

The default Compose stack runs on a committed synthetic 5,000-row dataset so a clean clone works offline. The real-data overlay (`docker-compose.ieee.yml`) runs the same UI on a 30,000-row sample of **IEEE-CIS** with the 386-feature XGBoost model (run `ieee-raw-001`: PR-AUC 0.455, ROC-AUC 0.855); the IEEE data is not redistributed. The GraphSAGE blend is demonstrated in the synthetic mode.

[![Fraud CI](https://github.com/OmkarAla/nexvia/actions/workflows/fraud-ci.yml/badge.svg?branch=main)](https://github.com/OmkarAla/nexvia/actions/workflows/fraud-ci.yml)

A replayed Kafka stream, an XGBoost scorer with a GraphSAGE blend and TreeSHAP explanations, a Feast feature store, and an analyst case-review dashboard.

> **Education project.** Synthetic demo data by default; the real-data overlay uses an anonymized IEEE-CIS sample. Not a production fraud engine, and not a substitute for one.

---

## What works

| Piece | State |
|---|---|
| Kafka producer/consumer (KRaft, single broker) | done |
| XGBoost scorer + TreeSHAP explanations | done |
| GraphSAGE GNN + logistic blend | done |
| Feast feature store (training and online serving) | done - transaction-keyed, parity-tested, local fallback |
| FastAPI + Postgres + React dashboard | done |
| Evidently drift monitoring + human-gated retraining request | done |
| Hash-chained audit log + approve/reject | done |
| Docker Compose stack | done |
| Kubernetes (Kustomize) on kind | done - deployed 2026-11-21 |

## Screenshots

| Case review | Model health |
|---|---|
| ![Case detail](docs/screenshots/fraud-case-detail.png) | ![Model health](docs/screenshots/fraud-model-health.png) |

![Live feed](docs/screenshots/fraud-live-feed.png)

![Fraud review dashboard](docs/screenshots/fraud-dashboard.png)

## Architecture

```mermaid
flowchart LR
    CSV[demo transactions CSV] --> P[producer<br/>replay at N/s]
    P -->|transactions.raw| K[(Kafka KRaft)]
    K --> C[consumer]
    C --> F[FeatureService<br/>Feast or in-process]
    F --> S[XGBoost + GraphSAGE blend<br/>TreeSHAP]
    S --> DB[(Postgres)]
    S -->|score >= threshold| A[alerts]
    DB --> API[FastAPI]
    API --> UI[React dashboard]
    A --> DB
    DB --> D[drift-monitor<br/>Evidently]
    D --> DB
```

The API and the Kafka consumer call the same `score_transaction()` function. There is one definition of scoring and one idempotency key (`transaction_id`).

## Stack

| Layer | Choice |
|---|---|
| Stream | Kafka 3.7, KRaft mode, single broker |
| Model | XGBoost + GraphSAGE, logistic blend, TreeSHAP contributions, early stopping on PR-AUC |
| Features | Feast 0.68 (offline Parquet, SQLite/Redis online store, local fallback) |
| API | FastAPI + Uvicorn |
| Storage | PostgreSQL 16 (SQLite for local tests) |
| Drift | Evidently `DataDriftPreset` against a committed training reference |
| Tracking | MLflow (local SQLite, optional Compose server) |
| Dashboard | React 18 + Vite + TypeScript (strict) |
| Packaging | Docker Compose, Kubernetes (Kustomize), GitHub Actions |

## Quickstart

Requirements: Docker Desktop with Compose.

```bash
docker compose up --build
```

- Dashboard: <http://localhost:5173>
- API docs: <http://localhost:8000/docs>
- Health: <http://localhost:8000/health>
- MLflow (optional): <http://localhost:5000>

The `seed` service loads 600 demo transactions and creates alerts, so the queue is populated even before the producer starts. The producer then replays the stream at 2 transactions/second.

Real IEEE-CIS mode (requires local data, not committed):

```bash
python scripts/build_ieee_real_demo.py
docker compose -f docker-compose.yml -f docker-compose.ieee.yml up -d --build
```

This seeds 2,000 real IEEE-CIS rows and uses the 386-feature model `ieee-raw-001`.

### Without Docker

```bash
python -m pip install -e ".[dev,gnn]"
python -m fraud_platform.data.generate_demo --n 5000 --out data/demo/transactions.csv
python -m fraud_platform.models.train --data data/demo/transactions.csv --out artifacts/demo --run-id demo-001
python -m fraud_platform.models.gnn --data data/demo/transactions.csv --out artifacts/demo --run-id demo-gnn-001
python scripts/seed.py --limit 600
python scripts/drift_job.py --once
uvicorn fraud_platform.api.app:app --port 8000
```

In a second terminal:

```bash
cd dashboard && npm install && npm run dev
```

Kafka and the consumer require Docker Compose; the API, scorer, and dashboard do not. Set `FEATURE_BACKEND=feast` to serve features through Feast instead of the in-process service.

## Demo script (5 minutes)

1. Open the dashboard. Point out the banner: IEEE-CIS sample in real mode, synthetic in the default mode; not a production engine.
2. **Live feed** - transactions arriving from the producer, with scores.
3. **Case queue** - filter by minimum score. Pick an alert with a high score.
4. **Case detail** - amount, card, prior cases, and the SHAP bars showing which features pushed the score up or down.
5. Enter a reason, click **Reject** (or Approve). The status changes and an audit hash is shown.
6. **Model health** - drift share, per-feature drift scores, and any retraining requests. Approve or reject a request; nothing retrains automatically.
7. `GET /audit` returns the hash-chained log with `valid: true`.
8. `GET /metrics` shows request count and in-process p50/p95/p99.

## Feature store (Feast)

The 13 features are defined once in `feature_repo/features.py` and grouped into four views: `txn_velocity`, `amount_profile`, `entity_change`, `card_graph_stats`.

```bash
python scripts/build_feast_features.py          # offline Parquet, point-in-time rows
python -m pytest tests/test_feast.py tests/test_feast_serving.py -q
make feast                                       # apply definitions + materialize
```

`feature_repo/feature_store.yaml` uses a SQLite online store locally; `feature_store.redis.yaml` switches to Redis for Compose. The API and consumer resolve features through Feast when `FEATURE_BACKEND=feast`, keyed by `transaction_id`, with an in-process fallback for unknown events. Parity tests cover historical retrieval and online lookup against the local feature service.

## Experiment tracking

Training logs to MLflow. By default it uses a local SQLite store (`mlruns.db`, gitignored); the Compose `mlflow` service exposes a UI at <http://localhost:5000>.

```bash
docker compose up -d mlflow
MLFLOW_TRACKING_URI=http://localhost:5000 make train
MLFLOW_TRACKING_URI=http://localhost:5000 make gnn
```

Each run logs params, metrics, the model, the feature reference, and the metrics JSON. The XGBoost and GNN runs use separate experiments.

## Model and results

Trained on the committed synthetic dataset (`data/demo/transactions.csv`, 5,000 rows, time-ordered split 80/20). Source of truth: `artifacts/demo/metrics.json` and `reports/metrics.json`.

| Metric | Value |
|---|---|
| PR-AUC | **0.740** |
| ROC-AUC | 0.877 |
| Precision @ 1% FPR | 0.836 |
| Recall @ 1% FPR | 0.719 |
| Precision @ 100 | 0.48 |
| Test prevalence | 0.064 |
| Test rows / fraud rows | 1,000 / 64 |
| Train / validation / test | 3,500 / 500 / 1,000 |
| Run ID | `demo-002-feast` |
| Best iteration | 17 of 300 (early stopping on validation) |

Graph model, evaluated on unseen test cards with embeddings from a **pre-test graph** (no future edges):

| Metric | Value |
|---|---|
| GNN card PR-AUC | 0.582 |
| GNN card ROC-AUC | 0.694 |
| GNN validation card PR-AUC | 0.631 |
| GNN training cards / val / test | 435 / 93 / 94 |

Transaction-level comparison on the same test rows (999 of 1,000 rows have a GNN score):

| Scores | PR-AUC | ROC-AUC |
|---|---|---|
| XGBoost only | 0.740 | 0.877 |
| GNN only | 0.805 | 0.894 |
| **Blended** | **0.839** | 0.893 |

The blender is fit on the validation window (`coef ~= [0.91, 1.43]`, intercept ~= -3.96). Cards missing from the GNN score table fall back to `mode="xgb_only"`; the dashboard shows which path ran. SHAP still explains only the XGBoost component.

Real-data mode (IEEE-CIS): the live overlay scores the 30,000-row sample of 590,540 (21k / 3k / 6k time-ordered split, 386 features) with run `ieee-raw-001`:

| Metric | Value |
|---|---|
| PR-AUC | 0.455 |
| ROC-AUC | 0.855 |
| Precision @ 1% FPR | 0.641 |
| Recall @ 1% FPR | 0.376 |
| Precision @ 100 | 0.73 |
| Test prevalence | 0.036 |

The default demo model is trained on **synthetic data with injected fraud rings, entity evasion, shared-device false positives, and 1% label noise**. The real-data overlay uses the 386-feature IEEE-CIS model; the IEEE data comes from a user-supplied Kaggle download and is not redistributed.

## Latency

Measured on the development machine (Windows 11, CPU-only, single Uvicorn worker, SQLite), 300 sequential requests to `/score`:

| p50 | p95 | p99 | Mean | Sequential throughput |
|---|---|---|---|---|
| 19.0 ms | 22.8 ms | 25.6 ms | 19.5 ms | ~51 req/s |

This is a demo-scale number, not a capacity claim. It includes feature computation, model inference, SHAP, and the database write.

## Repository layout

```
src/fraud_platform/
  api/          FastAPI app, schemas, metrics
  audit/        hash-chained audit log
  data/         deterministic synthetic data generator + IEEE loader
  db/           SQLAlchemy models, repository, engine helpers
  drift/        Evidently report + retraining-request gate
  features/     point-in-time feature service, Feast provider
  models/       XGBoost, GNN, blender, scorer
  streaming/    Kafka producer/consumer and transports
  tracking.py   MLflow logging
dashboard/      React + Vite UI
feature_repo/   Feast definitions and store configs
k8s/            Kustomize base + kind overlay
scripts/        seed, replay, build features, materialize, drift job
tests/          unit + integration (Kafka/Postgres opt-in)
```

## Tests

```bash
python -m pytest -m "not integration" -q   # 81 unit tests
python -m pytest -m integration -q          # 3 tests, needs Docker + KAFKA_BOOTSTRAP
cd dashboard && npm test && npm run build   # 12 frontend tests
```

The integration test publishes a real message through Kafka, consumes it, scores it, persists the row and its alert, and asserts both.

## Kubernetes

The stack also ships as Kustomize manifests for a single-node cluster (kind or Docker Desktop Kubernetes). Compose remains the primary demo path.

```bash
kubectl apply -k k8s/overlays/kind
kubectl -n fraud wait --for=condition=complete job/seed --timeout=180s
kubectl -n fraud wait --for=condition=complete job/feast-materialize --timeout=180s
kubectl -n fraud port-forward svc/api 8000:8000
kubectl -n fraud port-forward svc/dashboard 8080:80
```

Deployment evidence (pods, jobs, forwarded dashboard) is in `docs/kubernetes-evidence.md`. Full instructions are in `docs/kubernetes.md`.

## Documentation

- `docs/architecture.md` - components, request paths, drift flow
- `docs/api.md` - endpoints and payloads
- `docs/model-card.md` - data, metrics, intended use
- `docs/limitations.md` - bias, leakage risks, non-goals
- `docs/kubernetes.md` - kind manifests, apply order, port-forwards
- `docs/kubernetes-evidence.md` - captured deployment output
- `docs/recording-runbook.md` - step-by-step demo recording
- Dataset setup: [`../docs/data-setup.md`](../docs/data-setup.md)

## Drift and retraining

- The training run writes `artifacts/demo/reference_features.parquet` - the training distribution of all 13 features.
- `drift-monitor` (a Compose service) reads the 500 most recent scored transactions, runs Evidently's `DataDriftPreset`, and stores a report in `drift_reports`.
- When the drifted-column share crosses `DRIFT_SHARE_THRESHOLD` (default 0.5), exactly one **open** retraining request is created. Re-running the job does not spam requests.
- A human approves or rejects the request in the Model health tab or via `POST /retraining-requests/{id}/resolve`. Nothing retrains or promotes automatically.
- Fewer than `DRIFT_MIN_ROWS` (default 50) current rows produces `insufficient_data`, not a false alarm; a missing reference file produces `reference_missing`.

## Data and licensing

No Kaggle or medical data is redistributed. The demo dataset is generated by `src/fraud_platform/data/generate_demo.py` and is clearly synthetic. IEEE-CIS is optional and requires the user to accept the competition rules and download it with their own Kaggle credentials; see `docs/data-setup.md`.

## Ethics

Fraud scores affect people. This project exists to demonstrate engineering, not to make decisions about real accounts. Any deployment would need fairness evaluation, human review, appeal paths, and regulatory review that this demo does not provide.
