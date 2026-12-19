# AI/ML Portfolio

[![Fraud CI](https://github.com/OmkarAla/nexvia/actions/workflows/fraud-ci.yml/badge.svg?branch=main)](https://github.com/OmkarAla/nexvia/actions/workflows/fraud-ci.yml)
[![Imaging CI](https://github.com/OmkarAla/nexvia/actions/workflows/imaging-ci.yml/badge.svg?branch=main)](https://github.com/OmkarAla/nexvia/actions/workflows/imaging-ci.yml)

Two end-to-end machine learning systems built during a project-based internship: real-time fraud detection and AI-assisted medical imaging. Each project lives in its own folder with its own README, tests, and deliverables.

**Static showcase:** <https://nexvia-showcase.vercel.app/> ([source](showcase/), snapshot — see [Static showcase](#static-showcase)).
**Demo recordings:** [Fraud Platform](https://youtu.be/7WXZmkZGT8g) · [Imaging Platform](https://youtu.be/J_oCaZl245M) (see [Demo recordings](#demo-recordings)).

| Folder | Domain | Project | Status |
|---|---|---|---|
| [`AIML-01/`](AIML-01/) | Fraud detection | Fraud Platform - real-time transaction scoring and case review | **Built** |
| [`AIML-02/`](AIML-02/) | Medical imaging | Imaging Platform - DICOM review with AI findings and audit | **Built** |

> Both are education projects. Fraud defaults to a synthetic demo with a real IEEE-CIS overlay; imaging uses six de-identified held-out NIH ChestX-ray14 studies. Neither is a clinical or production system.

## Repository layout

```
.
├── AIML-01/               # project 2: fraud (complete)
│   ├── src/fraud_platform/  # API, streaming, features, models, drift, audit
│   ├── dashboard/         # React + Vite review UI
│   ├── tests/             # unit + integration
│   ├── artifacts/demo/    # trained XGBoost, GraphSAGE, blend, reference data
│   ├── docker-compose.yml
│   ├── k8s/               # Kustomize manifests
│   └── docs/              # architecture, API, model card, limitations
├── AIML-02/               # project 1: imaging (complete)
├── docs/                  # decisions, deliverables, data setup, runbooks
├── .github/workflows/     # CI for both projects
└── README.md
```

## Quickstart - fraud project

Requires Docker Desktop with Compose.

```bash
cd AIML-01
docker compose up --build
```

- Dashboard: <http://localhost:5173>
- API docs: <http://localhost:8000/docs>

Without Docker:

```bash
cd AIML-01
python -m pip install -e ".[dev,gnn]"
python -m fraud_platform.data.generate_demo --n 5000 --out data/demo/transactions.csv
python -m fraud_platform.models.train --data data/demo/transactions.csv --out artifacts/demo --run-id demo-001
python -m fraud_platform.models.gnn --data data/demo/transactions.csv --out artifacts/demo --run-id demo-gnn-001
python scripts/seed.py --limit 600
uvicorn fraud_platform.api.app:app --port 8000
```

Full details, metrics, architecture diagrams, and limitations are in [`AIML-01/README.md`](AIML-01/README.md).

## Screenshots

| Fraud case review | Imaging study review |
|---|---|
| ![Fraud case](AIML-01/docs/screenshots/fraud-case-detail.png) | ![Imaging viewer](AIML-02/docs/screenshots/imaging-cr-clean.png) |

More: [`AIML-01/docs/screenshots`](AIML-01/docs/screenshots) · [`AIML-02/docs/screenshots`](AIML-02/docs/screenshots)

## Demo recordings

| Project | Recording | Length |
|---|---|---|
| Fraud Platform | [Watch on YouTube](https://youtu.be/7WXZmkZGT8g) | 6:28 |
| Imaging Platform | [Watch on YouTube](https://youtu.be/J_oCaZl245M) | 5:47 |

Narrated walkthroughs of the live stacks: fraud uses the real IEEE-CIS overlay
(`ieee-raw-001`), and imaging reviews held-out NIH ChestX-ray14 studies. Both videos are
unlisted on YouTube. Scripts: [`AIML-01-demo-script.md`](AIML-01-demo-script.md),
[`AIML-02-demo-script.md`](AIML-02-demo-script.md).

## Static showcase

[`showcase/`](showcase/) is a zero-build static portfolio site with real screenshots and
metrics from this repository: **<https://nexvia-showcase.vercel.app/>** (Vercel Hobby,
no card needed).

It is a showcase snapshot, not the running system. The live stacks are reproduced with the
Compose commands in [`docs/deploy.md`](docs/deploy.md). The site is deployed from
`showcase/` on Vercel.

Deploying or redeploying it yourself:

1. Go to <https://vercel.com>, choose **Add New -> Project**, and import this GitHub repo.
2. Set **Root Directory** to `showcase`, **Framework Preset** to `Other`, leave the build
   command empty, and set **Output Directory** to `.`.
3. Deploy. Vercel prints the public URL; pushes to `main` that touch `showcase/` redeploy
   automatically.

The site has no build step or environment variables. To update screenshots, edit files in
`showcase/` and regenerate the images in `showcase/assets/` from the running stacks.

## What is demonstrated

- **Streaming correctness:** at-least-once Kafka delivery, idempotent writes, fail-fast consumer.
- **Real-data training:** DenseNet-121 on NIH ChestX-ray14 (AUROC 0.775), 3D U-Net on MSD Spleen (Dice 0.922), and an XGBoost model on a 30k-row IEEE-CIS sample (PR-AUC 0.455). The fraud demo has a real IEEE-CIS overlay; the imaging demo uses six held-out NIH studies.
- **Point-in-time features:** strictly-before event semantics, tested for leakage.
- **Imbalance-aware ML:** PR-AUC, precision/recall at a fixed FPR, precision@100, calibration caveats.
- **Graph learning:** heterogeneous GraphSAGE with a pre-test-graph evaluation to avoid future edges.
- **Model operations:** Evidently drift reports, one-open-request retraining gate, hash-chained audit log.
- **Serving:** FastAPI with measured p50/p99, graceful XGBoost-only fallback.
- **Delivery:** Docker Compose, Kustomize manifests, GitHub Actions, committed demo artifacts.

## Tests

Fraud:

```bash
cd AIML-01
python -m pytest -m "not integration" -q   # 81 unit tests
python -m pytest -m integration -q          # 3 tests, requires Docker services
cd dashboard && npm test && npm run build   # 12 frontend tests
```

Imaging:

```bash
cd AIML-02
python -m pytest -q                         # 38 backend tests
cd dashboard && npm test && npm run build   # 2 frontend tests
```

CI runs both Python and dashboard suites on every push; the fraud integration suite runs on `workflow_dispatch` and nightly. See [`fraud-ci.yml`](.github/workflows/fraud-ci.yml) and [`imaging-ci.yml`](.github/workflows/imaging-ci.yml).

## Documentation

- Architecture decisions: [`docs/decisions.md`](docs/decisions.md)
- Deployment guide: [`docs/deploy.md`](docs/deploy.md)
- Deliverables and evidence: [`docs/deliverables.md`](docs/deliverables.md)
- Fraud architecture: [`AIML-01/docs/architecture.md`](AIML-01/docs/architecture.md)
- Fraud API: [`AIML-01/docs/api.md`](AIML-01/docs/api.md)
- Model card: [`AIML-01/docs/model-card.md`](AIML-01/docs/model-card.md)
- Limitations: [`AIML-01/docs/limitations.md`](AIML-01/docs/limitations.md)
- Kubernetes: [`AIML-01/docs/kubernetes.md`](AIML-01/docs/kubernetes.md)
- Data and Kaggle setup: [`docs/data-setup.md`](docs/data-setup.md)
- Demo recording scripts: [`AIML-01-demo-script.md`](AIML-01-demo-script.md), [`AIML-02-demo-script.md`](AIML-02-demo-script.md)
- Recording runbooks: [`AIML-01/docs/recording-runbook.md`](AIML-01/docs/recording-runbook.md), [`AIML-02/docs/recording-runbook.md`](AIML-02/docs/recording-runbook.md)

## Repository history

The fraud project's commit history was imported with `git subtree`, so its development
history remains inspectable alongside the imaging project.

## Data and ethics

No Kaggle competition data or patient records are redistributed. The default fraud demo uses deterministic synthetic data from `AIML-01/src/fraud_platform/data/generate_demo.py`; the real-data overlay uses a local IEEE-CIS download. The imaging demo includes six de-identified, held-out NIH ChestX-ray14 samples (CC0-1.0) and carries a prominent non-clinical-use notice.

## Repository conventions

- Python 3.11, Node 24, TypeScript strict.
- Conventional commits.
- No secrets committed; `.env.example` documents every variable.
- CI at the repository root; each project owns its tests.

## Deliverables

See [`docs/deliverables.md`](docs/deliverables.md) for delivered scope, metrics, screenshots, and known gaps.

## Presentations

- [`presentations/AIML-01.pptx`](presentations/AIML-01.pptx) — fraud, 10 slides
- [`presentations/AIML-02.pptx`](presentations/AIML-02.pptx) — imaging, 10 slides
