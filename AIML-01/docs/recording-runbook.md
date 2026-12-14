# Fraud demo recording runbook

Target: one 5–6 minute narrated screen recording of AIML-01 (or the ~2½-minute short take in
[`AIML-01-demo-script.md`](../../AIML-01-demo-script.md)). Do not commit the video; upload it
unlisted and link it from the README.

## 1. What must be running

The recording state is the real IEEE-CIS overlay stack:

- API on `http://localhost:8000`, model `ieee-raw-001`
- Dashboard on `http://localhost:5173`, built with `PUBLIC_FRAUD_API_URL=http://localhost:8000`
- Kafka, Postgres, consumer, producer (replays at 2 tx/s), drift monitor, MLflow, seed

Expected state for recording:

- Case queue shows **100** open alerts (capped view), sorted by score
- Top alert is **`ieee-3350298` at 97.6%**
- One open retraining request
- Latest drift report is just above 50% (about 53–56% depending on the minute)

If the stack is already running, skip to step 2. If it stopped (for example after a reboot),
start it from PowerShell:

```powershell
cd D:\nexvia\AIML-01
$env:PUBLIC_FRAUD_API_URL = "http://localhost:8000"
docker compose -f docker-compose.yml -f docker-compose.ieee.yml up -d
```

Wait about 30 seconds, then verify:

```powershell
docker compose -f docker-compose.yml -f docker-compose.ieee.yml ps
curl.exe -s http://localhost:8000/health
# expect: {"status":"ok","model_version":"ieee-raw-001"}

curl.exe -s "http://localhost:8000/alerts?status=open&min_score=0.5&limit=3"
# expect: ieee-3350298 at 0.9763 first, then ieee-3379669 around 0.9737

curl.exe -s http://localhost:8000/retraining-requests
# expect: one request with status "open"
```

**Do not run `docker compose down -v` before recording.** The Docker volumes hold the current
queue, drift reports, and retraining request. `down -v` wipes them, and it takes the producer
hours to rebuild the queue to the same top alert. Restarting with `up -d` keeps the volumes.

If the single retraining request was already approved during a rehearsal, wait up to one
minute: the drift monitor runs every 60 seconds and raises a fresh open request while drift
is still above threshold.

## 2. Browser setup

Open a clean incognito window with only two tabs:

- `http://localhost:5173`
- `http://localhost:8000/audit`

Confirm the header reads `model ieee-raw-001`, the banner says "Demo system · IEEE-CIS sample
· not a production fraud engine", and the queue header shows `100 shown`. Hide bookmarks
(`Ctrl+Shift+B`), close personal tabs, and set zoom to 100%.

## 3. Recording setup

- OBS Studio (recommended): Window Capture of the browser + microphone, 1920×1080, 30 fps, MP4.
- Or Windows Game Bar: `Win+Alt+R` (records the active window).
- Close Slack/Discord, enable Focus Assist, silence notifications.
- Never show `.env`, tokens, or terminal history during the take.
- Test 10 seconds, confirm audio, then start the real take.

## 4. Shot list (5–6 minutes)

| Time | On screen | Say / do |
|---|---|---|
| 0:00 | Case queue | What it is: real-time fraud scoring + analyst review. Real IEEE-CIS sample, not production. |
| 0:35 | Case queue | 100 shown, sorted by score, threshold 0.5, 2 tx/s replay, transaction ID idempotency. |
| 1:15 | **Live feed** | Scored transactions arriving every few seconds; 386-feature XGBoost; synthetic mode has the blend. |
| 1:55 | **Case queue** | Open the top alert `ieee-3350298` (97.6%, $38.58, card-16746, `xgb only`). |
| 2:25 | SHAP bars | C1 +0.88, V201 +0.79, V258 +0.78, addr1 −0.45; SHAP is XGBoost-only. |
| 3:15 | Decision | Type reason → **Reject**; audit hash appears. |
| 3:55 | **Model health** | Drift just over half (53–56%), per-feature table, one open retraining request → **Approve**. |
| 5:05 | `/audit` tab | `valid: true`, entry with decision, reason, analyst `demo-analyst`. |
| 5:40 | `/audit` tab | Real PR-AUC 0.455 / ROC-AUC 0.855; synthetic blend 0.839; limits. |

## 5. Clean take

If you make a mistake, stop and restart from the nearest section. Do **not** wipe the database
mid-recording. If you already rejected the top case, use the next high-score open alert and
read its displayed score and SHAP bars. If you already approved the request, wait for the
next drift tick to open a new one, or narrate the resolved request without clicking.

## 6. Publish

- Save the raw file locally as `D:\nexvia\recordings\AIML-01-fraud-demo.mp4` (`recordings/` is gitignored).
- Upload to Google Drive or YouTube **unlisted**; do not commit the MP4.
- Send the link to be added to the README, deliverables, and showcase.
- Suggested filename: `AIML-01-fraud-demo.mp4`.
