# Deliverables and evidence

Two end-to-end machine learning systems built during a project-based internship:

| Folder | Domain | Project |
|---|---|---|
| [`AIML-01/`](../AIML-01/) | Fraud detection | Fraud Platform - real-time transaction scoring and case review |
| [`AIML-02/`](../AIML-02/) | Medical imaging | Imaging Platform - DICOM review with AI findings and audit |

## Start here

- Static showcase (snapshot): <https://nexvia-showcase.vercel.app/>
- Demo recordings: [Fraud Platform (6:28)](https://youtu.be/7WXZmkZGT8g), [Imaging Platform (5:47)](https://youtu.be/J_oCaZl245M)
- Fraud: [`AIML-01/README.md`](../AIML-01/README.md) - `cd AIML-01 && docker compose up --build`
- Imaging: [`AIML-02/README.md`](../AIML-02/README.md) - `cd AIML-02 && docker compose up --build`
- Architecture decisions: [`docs/decisions.md`](decisions.md)
- Deployment guide: [`docs/deploy.md`](deploy.md)
- Dataset setup: [`docs/data-setup.md`](data-setup.md)
- Demo scripts: [`AIML-01-demo-script.md`](../AIML-01-demo-script.md), [`AIML-02-demo-script.md`](../AIML-02-demo-script.md)

## Delivered scope

### Fraud

| Capability | Where | Evidence |
|---|---|---|
| Kafka streaming | `AIML-01/src/fraud_platform/streaming`, Compose `kafka` | producer/consumer tests, integration test |
| XGBoost | `models/train.py`, `models/train_ieee.py` | demo PR-AUC 0.740; IEEE-CIS sample PR-AUC 0.455 |
| PyTorch Geometric GNN | `models/graph.py`, `models/gnn.py` | GraphSAGE, card PR-AUC 0.582 |
| Feast | `AIML-01/feature_repo`, `features/feast_service.py` | historical retrieval + online lookup, parity tests |
| MLflow | `src/fraud_platform/tracking.py`, Compose `mlflow` | params, metrics, artifacts logged per run |
| FastAPI | `src/fraud_platform/api` | `/score`, `/alerts`, `/drift`, `/audit` |
| Kubernetes | `AIML-01/k8s` | deployed on kind; `docs/kubernetes-evidence.md` |
| Evidently AI | `src/fraud_platform/drift` | drift reports and one-open-request gate |
| Analyst dashboard | `AIML-01/dashboard` | live feed, case queue, SHAP, model health |
| Drift-triggered retraining | drift job + `/retraining-requests` | human-gated request, no auto-promote |
| Imbalance + PR-AUC | trainer + model card | PR-AUC, precision/recall @1% FPR, precision@100 |

### Imaging

| Capability | Where | Evidence |
|---|---|---|
| MONAI | `AIML-02/training/train_unet.py` | 3D U-Net, sliding-window Dice |
| PyTorch | `models/classifier.py` | DenseNet-121, 14 findings |
| Orthanc | Compose `orthanc`, `dicom/client.py` | DICOMweb + uploader, offline fallback |
| Grad-CAM | `models/classifier.py` | top-2 overlays, sanity test |
| DVC | `AIML-02/dvc.yaml`, `params.yaml` | reproducible data stage + lock |
| Docker | `AIML-02/docker-compose.yml` | Orthanc, Postgres, API, worker, dashboard |
| React | `AIML-02/dashboard` | Cornerstone3D path + rendered fallback |
| 3D U-Net segmentation | `training/train_unet.py`, `models/segmenter.py` | Dice 0.922 on MSD validation |
| Audit + approve/reject | `api/main.py`, `audit/chain.py` | hash chain, second decision 409 |
| Education notice | every UI page + docs | persistent banner and model card |

## Engineering evidence

| Item | State |
|---|---|
| Working demo | Both apps run offline; fraud also deployed on kind |
| Documentation | README, architecture, API, model card, limitations, decisions |
| CI | `Fraud CI` and `Imaging CI` green on `main` |
| Tests | 84 backend (fraud, incl. 3 integration), 38 backend (imaging), 12 + 2 frontend |
| Screenshots | Both projects |
| Presentation decks | `presentations/AIML-01.pptx`, `presentations/AIML-02.pptx` |
| Screen recordings | [Fraud Platform (6:28)](https://youtu.be/7WXZmkZGT8g), [Imaging Platform (5:47)](https://youtu.be/J_oCaZl245M) - unlisted YouTube |
| Public repo + history | This repository |

## Datasets and models

| Model | Training data | Result |
|---|---|---|
| DenseNet-121 (14 findings) | NIH ChestX-ray14 official sample, 5,606 images | Mean AUROC 0.775 |
| 3D U-Net (spleen) | MSD Task 09 Spleen | Dice 0.922 |
| XGBoost fraud (real-data) | IEEE-CIS, 30,000-row sample, 386 features | PR-AUC 0.455, ROC-AUC 0.855 |
| XGBoost fraud (demo) | Committed synthetic demo data | PR-AUC 0.740 |

Fraud defaults to a synthetic demo; its real-data overlay uses the local IEEE-CIS sample. Imaging uses
six de-identified, held-out NIH ChestX-ray14 studies (CC0-1.0). No Kaggle competition data is committed.

## Metrics

Fraud (`demo-002-feast`, test window):

| Scores | PR-AUC | ROC-AUC |
|---|---|---|
| XGBoost | 0.740 | 0.877 |
| GNN | 0.805 | 0.894 |
| Blended | 0.839 | 0.893 |

Imaging (`colab-nih-sample-001`, NIH sample test split): mean AUROC **0.775** over 593
rows, patient-level split.

## Known gaps

- The real IEEE-CIS model uses a 30,000-row sample of 590,540 for runtime reasons; the
  EDA covers the full set.
- Feast serving is transaction-keyed, exact for replay; a streaming writer for card
  state is the production next step.
- The 3D U-Net is MSD-only (Dice 0.922); a CT segmentation path is covered by tests and the model card but is not part of the CR-only live demo.
- Cornerstone3D falls back to a server-rendered slice in this environment.
