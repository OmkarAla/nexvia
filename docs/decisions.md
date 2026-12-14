# Architecture decisions

Short records of the choices that shaped both systems, the alternatives considered,
and the trade-offs accepted. Code references point at the implementation.

## ADR-001: Kafka for replayable ingestion

**Decision:** Use Kafka (KRaft, single broker) as the ingestion boundary.

**Why:** Transactions must be replayable, fan-out to multiple consumers, and survive a
consumer restart. A database queue or in-process bus would make the demo simpler but
would not exercise delivery semantics.

**Trade-off:** Operational weight (broker, topics, consumer groups) for a demo-scale
workload. The pipeline is at-least-once; correctness comes from idempotent database
writes keyed by `transaction_id`, not from Kafka exactly-once.

**Code:** `AIML-01/src/fraud_platform/streaming/`, `AIML-01/docker-compose.yml`.

## ADR-002: One scoring function for the API and the consumer

**Decision:** Both entry points call `score_transaction()`.

**Why:** Two code paths would drift. One function gives one definition of features,
thresholding, persistence, and alert creation.

**Trade-off:** The API and stream share a module and a database schema; a breaking
change affects both. That coupling is preferable to scoring divergence.

**Code:** `AIML-01/src/fraud_platform/scoring.py`.

## ADR-003: Feast with a local fallback

**Decision:** Define features once in Feast, serve them through the online store when
`FEATURE_BACKEND=feast`, and fall back to the in-process feature service for unknown
events.

**Why:** Point-in-time correctness is the core risk in fraud features. Feast gives a
versioned offline definition and an online store with parity tests.

**Trade-off:** A materialization step and an online/offline skew risk. Unknown
transactions fall back to computed features, which keeps the demo available but means
serving is not purely Feast.

**Code:** `AIML-01/feature_repo/`, `AIML-01/src/fraud_platform/features/feast_service.py`,
`AIML-01/tests/test_feast*.py`.

## ADR-004: XGBoost plus GraphSAGE, blended in log-odds

**Decision:** Blend the tabular XGBoost score with a graph model score using a logistic
regression fitted on the validation window. Fall back to `xgb_only` when a card has no
graph embedding.

**Why:** The models capture different signals: transaction/entity behaviour versus
shared-device and shared-address rings. The blend improved transaction-level PR-AUC
from 0.740 to 0.839 on the demo split.

**Trade-off:** More moving parts and a second model to monitor. SHAP explains only the
XGBoost component, and the blend is fitted on one validation window rather than
out-of-fold folds.

**Code:** `AIML-01/src/fraud_platform/models/gnn.py`,
`AIML-01/src/fraud_platform/models/blend.py`.

## ADR-005: Postgres for state plus a hash-chained audit log

**Decision:** Store transactions, alerts, decisions, drift reports, and retraining
requests in Postgres. Append decisions to a hash chain with a stored head.

**Why:** The review workflow needs transactional writes and an auditable trail. A
transaction and its alert are committed together.

**Trade-off:** The chain is tamper-evident only relative to the stored head; there is no
external anchoring. Deleting a tail row is detectable unless the head row is also
edited.

**Code:** `AIML-01/src/fraud_platform/audit/`, `AIML-01/src/fraud_platform/db/`.

## ADR-006: Drift monitoring with a human gate

**Decision:** Run Evidently against a committed training reference, create at most one
open retraining request per breach, and require a human to approve or reject it.

**Why:** Automatic retraining on a covariate shift is unsafe. A request makes drift
visible without changing production behaviour.

**Trade-off:** Drift is not proof of degradation, and the request does not retrain
anything. That is deliberate; delayed-label evaluation is a documented gap.

**Code:** `AIML-01/src/fraud_platform/drift/`, `AIML-01/scripts/drift_job.py`.

## ADR-007: Kustomize on kind for the deployment demo

**Decision:** Ship Kustomize manifests and validate them on a single-node kind cluster.

**Why:** Compose is the primary demo path; Kubernetes proves the manifests and probes
work in a real scheduler without requiring a cloud account.

**Trade-off:** Single-node only. There is no ingress, TLS, autoscaling, or managed
service configuration.

**Code:** `AIML-01/k8s/`, `AIML-01/docs/kubernetes-evidence.md`.

## ADR-008: Orthanc as the DICOM source of truth

**Decision:** Upload studies (six real held-out NIH chest X-rays in the demo; synthetic generator for tests) to Orthanc and have the worker fetch them over
DICOMweb. Keep results and decisions in Postgres.

**Why:** DICOM should be handled by a DICOM server, not by the application database.
Orthanc also gives a realistic upload/list/fetch workflow.

**Trade-off:** An extra service and a stable-study polling loop. Idempotency is keyed by
`StudyInstanceUID`, so a rerun replaces findings instead of duplicating them.

**Code:** `AIML-02/src/imaging_platform/dicom/`,
`AIML-02/src/imaging_platform/worker/`.

## ADR-009: DenseNet-121 plus Grad-CAM, ranked not diagnosed

**Decision:** Fine-tune DenseNet-121 on the NIH ChestX-ray14 sample, show the 14
findings as a ranked list, and label Grad-CAM as model attention.

**Why:** A ranked list with a heatmap is honest about calibration limits; a single
binary diagnosis would overstate the model.

**Trade-off:** Scores are not calibrated, and the 0.5 threshold is not clinically
meaningful. The UI highlights the top findings instead of declaring disease.

**Code:** `AIML-02/src/imaging_platform/models/classifier.py`.

## ADR-010: MONAI 3D U-Net, with empty-mask suppression

**Decision:** Train a 3D U-Net on MSD Task 09 for spleen segmentation and write a mask
overlay only when the model finds a spleen.

**Why:** The segmentation brief is a separate task from chest X-ray classification; a
3D model is the right shape for volume data.

**Trade-off:** The synthetic CT phantom is out of distribution. Suppressing an empty
mask is deliberate: a fabricated overlay would be worse than showing none.

**Code:** `AIML-02/training/train_unet.py`,
`AIML-02/src/imaging_platform/models/segmenter.py`.
