# AIML-02 - Imaging Platform

[![Imaging CI](https://github.com/OmkarAla/nexvia/actions/workflows/imaging-ci.yml/badge.svg?branch=main)](https://github.com/OmkarAla/nexvia/actions/workflows/imaging-ci.yml)

AI-assisted medical imaging review. Project-based internship deliverable (medical imaging vertical).

The classifier is trained on the **NIH ChestX-ray14** official sample (5,606 images, mean AUROC 0.775) and the 3D U-Net on **MSD Task 09 Spleen** (Dice 0.922). The committed demo studies are six de-identified held-out **NIH ChestX-ray14** samples (CC0-1.0); a synthetic generator remains for tests.

> **Education and research only. Not a medical device. Do not use for clinical decisions.**

## What works

DICOM → Orthanc → worker → DenseNet-121 + Grad-CAM → Postgres → FastAPI → Cornerstone3D viewer → approve/reject with a hash-chained audit log.

| Piece | State |
|---|---|
| Real NIH ChestX-ray14 demo studies (6 CR, CC0-1.0) | done - held-out test patients, de-identified |
| Orthanc + DICOMweb client + uploader | done |
| DenseNet-121 training (NIH sample, Colab T4) | done - mean AUROC 0.775 |
| Classifier + Grad-CAM serving | done |
| Worker (stable-study polling, idempotent) | done |
| API, decisions, audit chain | done |
| React + Cornerstone3D viewer | done |
| 3D U-Net training (MSD spleen) | done — best validation Dice 0.922, 100 epochs, checkpoint committed |
| DVC pipeline | done — `dvc.yaml`, `dvc.lock`, local remote |
| CT segmentation inference | done — worker writes a mask overlay when it finds a spleen (tested; not in the CR-only live demo) |

## Screenshots

| CR study with Grad-CAM | CR study (no overlay) |
|---|---|
| ![CR overlay](docs/screenshots/imaging-cr-overlay.png) | ![CR clean](docs/screenshots/imaging-cr-clean.png) |

## Run

```bash
docker compose up --build
```

- Viewer: <http://localhost:5174>
- API docs: <http://localhost:8001/docs>
- Orthanc: <http://localhost:8042>

The `seed` service uploads the committed NIH ChestX-ray14 studies; the worker analyzes them; the viewer lists them within a few seconds.

Without Docker, for backend tests only:

```bash
python -m pip install -e ".[dev]"
python -m pytest -q
```

## Data versioning (DVC)

```bash
dvc repro          # regenerates data/generated from params.yaml
dvc push           # sends it to the local remote (../dvc-storage)
```

The committed demo fixtures under `data/demo/` stay in git so the offline demo works without a DVC remote. `dvc.yaml` has a `demo_dicom` stage for regenerated data and a `fetch_nih` stage for the NIH sample; `data/Task09_Spleen.tar.dvc` is a frozen `import-url --no-download` pointer for the 1.6 GB MSD archive, so the dataset version is recorded without committing it. `.dvc/config` points at a local remote.

## Training

`training/train_classifier.py` + `notebooks/train_classifier_colab.ipynb`. It trains DenseNet-121 on the official NIH ChestX-ray14 sample (5,606 images) with a patient-level split. The committed checkpoint is run `colab-nih-sample-001`:

| Metric | Value |
|---|---|
| Mean AUROC (593 test rows) | 0.775 |
| Best validation mean AUROC | 0.750 |
| Epochs / device | 5 / T4 |
| Train time | 562 s |

Per-label AUROC and the calibration caveat are in [`docs/model-card.md`](docs/model-card.md).

## Tests

```bash
python -m pytest -q        # 38 backend tests
cd dashboard && npm test   # frontend helpers
```

Covered: DICOM tag correctness, deterministic UIDs, DICOMweb client parsing, worker idempotency, API decisions/409, audit verification, classifier + Grad-CAM shape/signal.

## Docs

- [`docs/architecture.md`](docs/architecture.md)
- [`docs/api.md`](docs/api.md)
- [`docs/model-card.md`](docs/model-card.md)
- [`docs/limitations.md`](docs/limitations.md)
- Dataset setup: [`../docs/data-setup.md`](../docs/data-setup.md)

## Safety

The six CR demo studies are de-identified held-out **NIH ChestX-ray14** samples (CC0-1.0). The synthetic study generator remains for tests and tags its output `SYNTHETIC` / `EDUCATION ONLY`. Grad-CAM is labeled as model attention, not clinical evidence. Scores at the default 0.5 threshold are not calibrated; the UI ranks all findings and highlights the top two.

## Presentation

`../presentations/AIML-02.pptx`
