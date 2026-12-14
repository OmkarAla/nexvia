# Imaging demo recording runbook

Target: one 5–6 minute narrated screen recording of AIML-02 (or the ~3-minute short take in
[`AIML-02-demo-script.md`](../../AIML-02-demo-script.md)). Do not commit the video; upload it
unlisted and link it from the README.

## 1. What must be running

The recording state is the real NIH ChestX-ray14 stack:

- API on `http://localhost:8001`, model `colab-nih-sample-001`
- Dashboard on `http://localhost:5174`, built with `PUBLIC_IMAGING_API_URL=http://localhost:8001`
  and `PUBLIC_ORTHANC_URL=http://localhost:8042`
- Orthanc on `http://localhost:8042` (DICOMweb + DICOM port 4242)
- Postgres, worker (has processed the demo studies)

Expected state for recording:

- **6** real NIH ChestX-ray14 studies, all **analyzed**
- First study: `NIH ChestX-ray14 - Effusion + Infiltration` with Infiltration 8.7%, Nodule 3.7%
- Audit log empty (no decisions yet)

If the stack is already running, skip to step 2. If it stopped (for example after a reboot),
start it from PowerShell:

```powershell
cd D:\nexvia\AIML-02
$env:PUBLIC_IMAGING_API_URL = "http://localhost:8001"
$env:PUBLIC_ORTHANC_URL = "http://localhost:8042"
docker compose up -d
```

Wait about 30 seconds (the worker reprocesses any unanalyzed Orthanc studies), then verify:

```powershell
docker compose ps
curl.exe -s http://localhost:8001/health
# expect: {"status":"ok","model_version":"colab-nih-sample-001"}

curl.exe -s http://localhost:8001/studies
# expect: 6 studies, all status "analyzed"

curl.exe -s http://localhost:8001/audit
# expect: {"entries":[],"valid":true} on a fresh recording state
```

**Do not run `docker compose down -v` before recording.** The volumes hold Orthanc, Postgres,
model outputs, and audit state. Restarting with `up -d` keeps them.

## 2. Browser setup

Open a clean incognito window with only two tabs:

- `http://localhost:5174`
- `http://localhost:8001/audit`

Confirm the header shows `model colab-nih-sample-001`, the education banner is visible, and
the Studies list shows 6 studies marked ANALYZED. Hide bookmarks, close personal tabs, and set
zoom to 100%.

Note: **Grad-CAM is ON by default** when you open a study. Clicking the Grad-CAM button turns
it off; click again to turn it back on.

## 3. Recording setup

- OBS Studio (recommended): Window Capture of the browser + microphone, 1920×1080, 30 fps, MP4.
- Or Windows Game Bar: `Win+Alt+R` (records the active window).
- Close Slack/Discord, enable Focus Assist, silence notifications.
- Never show terminals, tokens, or personal data during the take.
- Test 10 seconds, confirm audio, then start the real take.

## 4. Shot list (5–6 minutes)

| Time | On screen | Say / do |
|---|---|---|
| 0:00 | Study list | What it is: DICOM in, DenseNet-121 findings, Grad-CAM, human review, audit. Education/research only. |
| 0:35 | Study list | 6 held-out NIH studies; modality, top finding, status; stable-study feed and idempotency. |
| 1:05 | First CR study | Open `NIH ChestX-ray14 - Effusion + Infiltration`; Infiltration 8.7%, Nodule 3.7%; 5,606 images, mean AUROC 0.775; uncalibrated threshold. |
| 2:15 | Viewer | Grad-CAM is on by default; Finding 1/2 selector; model attention, not clinical evidence; click to hide, click to restore. |
| 2:45 | Review panel | Type comment → **Approve**; status reviewed, audit hash appears; 409 on a second decision. |
| 3:30 | `/audit` tab | `valid: true`, entry payload: review, approve, comment, `demo-radiologist`; hash chain + head row. |
| 3:55 | `/audit` tab | 3D U-Net MSD Spleen Dice 0.922 — trained and validated, not in the CR-only live demo. |
| 4:40 | `/audit` tab | MONAI, PyTorch, DVC, Compose, React, audit chain; 38 backend tests. |
| 5:35 | `/audit` tab | Limits: one dataset, noisy labels, sample subset, no external validation, no bias analysis. |

## 5. Clean take

If you make a mistake, stop and restart from the nearest section. Do **not** wipe the database
mid-recording. If the first CR study is already reviewed, pick another CR study (for example
`NIH ChestX-ray14 - Edema` or `NIH ChestX-ray14 - Atelectasis + Infiltration`) and read its
displayed findings. The audit tab will then contain the earlier review entry plus the new one.

## 6. Publish

- Save the raw file locally as `D:\nexvia\recordings\AIML-02-imaging-demo.mp4` (`recordings/` is gitignored).
- Upload to Google Drive or YouTube **unlisted**; do not commit the MP4.
- Send the link to be added to the README, deliverables, and showcase.
- Suggested filename: `AIML-02-imaging-demo.mp4`.
