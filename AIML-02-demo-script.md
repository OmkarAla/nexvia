# AIML-02 — Imaging demo recording script

**URL:** http://localhost:5174
**API:** http://localhost:8001 (for the `/audit` tab)
**Target length:** 5–6 minutes for the full walkthrough; about 3 minutes for the short take
**Format:** 1080p, 30 fps, narrated. Do not show terminals or tokens.

The stack is already running with **6 real NIH ChestX-ray14 studies**, all analyzed, and an empty audit log. **Grad-CAM is ON by default** when you open a study.

---

## Pre-flight (before you hit record)

1. **Do not re-seed or reset the stack before recording.** All 6 studies are already analyzed and ready.
2. Open two browser tabs:
   - `http://localhost:5174`
   - `http://localhost:8001/audit`
3. Refresh the dashboard and confirm:
   - header shows model **`colab-nih-sample-001`**;
   - the education/research banner is visible;
   - the study list shows **6 studies**, all **ANALYZED**.
4. Hide bookmarks, 100% zoom, close other apps.
5. Test audio, then start the take.

---

## Full walkthrough (5–6 minutes)

### 0:00–0:35 — Opening

**On screen:** header, education banner, study list.

**Say:**

> "This is AIML-02, Imaging Platform. A de-identified NIH ChestX-ray14 study is uploaded to Orthanc; a worker fetches it over DICOMweb, runs a DenseNet-121 classifier for 14 NIH findings, produces Grad-CAM overlays, and stores the result. A radiologist reviews it here and approves or rejects it. Every decision is audited."

> "This is education and research only — held-out public research data, not a medical device. The banner stays visible on every page."

---

### 0:35–1:05 — Study list

**Do:** point at the list.

**Say:**

> "Six held-out NIH ChestX-ray14 test studies, de-identified and stored as DICOM. Each shows modality, top finding, and status. Studies are processed once per StudyInstanceUID; the worker uses Orthanc's stable-study feed so it never analyzes a half-uploaded series."

---

### 1:05–2:15 — Open a CR study and inspect findings

**Do:** click **NIH ChestX-ray14 - Effusion + Infiltration** (the first study).

**Say:**

> "The viewer loads the DICOM pixels from Orthanc — the heatmap is already on by default, and we'll come back to it. The AI panel returns 14 ranked findings. Here Infiltration leads at about 8.7%, followed by Nodule at about 3.7%."

> "The model is DenseNet-121 fine-tuned on the official NIH ChestX-ray14 sample — 5,606 images with a patient-level split, mean AUROC 0.775 on the held-out patients."

> "The 0.5 threshold is not calibrated; that's why the panel ranks all findings and highlights the top two rather than declaring a diagnosis."

---

### 2:15–2:45 — Grad-CAM

**Do:** point at the heatmap (it is already on).

**Say:**

> "This heatmap is Grad-CAM on the final convolutional feature map for the top finding. The Finding selector switches between the heatmaps for the top two findings. It shows where the model looked — model attention, not clinical evidence. The limitations page says exactly that."

**Do:** click **Grad-CAM** once to hide the overlay and show the clean X-ray, then click it again to turn it back on (optional).

---

### 2:45–3:30 — Decision

**Do:** type a comment, then click **Approve**.

Comment to type:

> `low-confidence findings; no acute cardiopulmonary finding — held-out NIH sample review`

**Say:**

> "I'll approve with a comment. The status changes to reviewed, the form is replaced by the review record, and an audit hash appears. A second decision on the same study returns 409 — the transition is a conditional update, not a silent overwrite."

---

### 3:30–3:55 — Audit

**Do:** switch to the `/audit` tab.

**Say:**

> "The audit endpoint returns the chain and `valid: true`. The entry's payload shows the review decision, the comment, and the reviewer `demo-radiologist`. Each row hashes the previous hash plus the canonical payload, and a singleton head row stores the tail. Deleting a row breaks verification unless both tables are rewritten."

---

### 3:55–4:40 — 3D U-Net evidence (not in the CR-only live demo)

**Say:**

> "The 3D U-Net spleen segmenter is trained and validated on the real MSD Task 09 dataset with a Dice of 0.922. The live demo uses only real NIH chest X-rays, so the CT segmentation path is covered by the model card and tests rather than a synthetic phantom."

---

### 4:40–5:35 — Engineering and evidence

**Say:**

> "The mandated pieces are all present: MONAI 3D U-Net, PyTorch, Orthanc with DICOMweb, Grad-CAM, DVC for the generated data pipeline, Docker Compose, React, and an approve/reject flow with a hash-chained audit log."

> "Tests cover DICOM tags and deterministic UIDs, DICOMweb parsing, worker idempotency, the API and audit chain, the classifier and Grad-CAM shape checks, the segmentation smoke test, and a U-Net resume test — 38 backend tests."

---

### 5:35–6:05 — Close and limits

**Say:**

> "Limits are on the limitations page: one dataset, noisy NLP-mined labels, sample subset, no external validation, no demographic bias analysis, and the CT segmentation path is not part of the CR-only live demo. The next steps are per-label threshold calibration and an external validation set."

> "That's the pipeline: DICOM in, findings and explanations out, a human decision, and an auditable record."

---

## Short take (about 3 minutes)

| Time | On screen | Do / say |
|---|---|---|
| 0:00–0:25 | Study list | What it is; 6 held-out NIH studies; education/research only banner. |
| 0:25–1:10 | Open first CR study | DICOM from Orthanc; Infiltration 8.7%, Nodule 3.7%; DenseNet-121 mean AUROC 0.775. |
| 1:10–1:40 | Viewer | Grad-CAM is on by default; model attention not clinical evidence; click to hide, click to restore. |
| 1:40–2:20 | Review panel | Type comment → **Approve**; point at reviewed status + audit hash. |
| 2:20–2:45 | `/audit` tab | `valid: true`; entry shows decision, comment, reviewer. |
| 2:45–3:05 | `/audit` tab | One line on limits (sample subset, not a medical device) and close. |

---

## Click checklist (full walkthrough)

1. Study list (default, 6 studies)
2. CR study **"NIH ChestX-ray14 - Effusion + Infiltration"**
3. Grad-CAM is on by default → click to hide (clean X-ray) → click again to restore (optional)
4. Comment → Approve
5. `/audit` tab
6. End

## If something goes wrong

- **List is empty:** refresh; if still empty, tell me — do not re-seed mid-recording.
- **Viewer shows "No DICOM instances":** refresh once. The offline demo path should serve the rendered slice; if it persists, tell me.
- **Grad-CAM is already on when you open a study:** expected. Clicking **Grad-CAM** turns it off, not on.
- **First CR already approved (restarting a take):** pick another CR study (for example "NIH ChestX-ray14 - Edema") and read its displayed findings. Do not reset the database mid-recording.
- **CT has no "Spleen mask" button:** expected. Do not hunt for it; use the caveat lines above.
- **A page is stale:** `Ctrl+R`.
- **You flub a section:** stop, delete the take, restart from the nearest section. If the CR is already approved, pick another CR study.

---

## 10-minute presentation (same recording)

The deck is `presentations/AIML-02.pptx`; every slide has speaker notes. Open the presenter view and use the notes verbatim.

Suggested 10-minute shape:

- 0:00-3:30 slides 1-6 (problem, architecture, data, models, results)
- 3:30-8:30 live demo (the script above)
- 8:30-10:00 slides 7-10 (engineering, limits, next steps)

One recording can satisfy both the "working demo" and "10-minute presentation" deliverables.
