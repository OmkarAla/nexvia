# AIML-01 — Fraud demo recording script

**URL:** http://localhost:5173
**API:** http://localhost:8000 (for the `/audit` tab)
**Target length:** 5–6 minutes for the full walkthrough; about 2½ minutes for the short take
**Format:** 1080p, 30 fps, narrated. Do not show terminals, `.env`, or tokens.

The stack is already running with the real IEEE-CIS sample (`ieee-raw-001`), a populated case queue (**100 shown**), an Evidently drift report that hovers just above 50% (around 53–56% depending on the latest refresh), and one open retraining request. The top alert is **`ieee-3350298` at 97.6%**.

The producer replays the 30,000-row sample at 2 transactions per second and loops. The top score is stable (the remaining rows score lower) and the queue is capped at 100 rows, so **`ieee-3350298` stays at the top** while you record.

---

## Pre-flight (before you hit record)

1. **Do not reset or recreate the stack or database before recording.** The current queue state is exactly what this script describes. Docker volumes keep the data if the stack was restarted; start commands are in `AIML-01/docs/recording-runbook.md` if it is down.
2. Open a clean incognito window with only two tabs:
   - `http://localhost:5173`
   - `http://localhost:8000/audit`
   No bookmarks bar, no personal tabs.
3. Refresh the dashboard and confirm:
   - header reads model **`ieee-raw-001`**;
   - banner reads **"Demo system · IEEE-CIS sample · not a production fraud engine"**;
   - queue header shows **`100 shown`**;
   - top row is **`ieee-3350298` · 97.6%**.
4. Zoom 100%, close other apps. In OBS, capture the browser window (Window Capture), not the whole desktop.
5. Test 10 seconds of audio, then start the real take.

---

## Full walkthrough (5–6 minutes)

### 0:00–0:35 — Opening

**On screen:** dashboard header, banner, case queue.

**Say:**

> "This is AIML-01, Fraud Platform: a real-time transaction fraud platform. A producer replays a real IEEE-CIS sample into Kafka, a consumer scores each transaction with a 386-feature XGBoost model, and alerts land in Postgres. Analysts review them here. This is anonymized competition data, not a production fraud engine; the repository also includes a GraphSAGE blend demonstrated on the synthetic dataset."

> "The stack is Kafka, FastAPI, PostgreSQL, React, Feast for feature definitions, MLflow for experiment tracking, Evidently for drift, and Kustomize manifests for Kubernetes."

---

### 0:35–1:15 — Case queue

**Do:** stay on **Case queue**. Point at the list.

**Say:**

> "The producer replays at two transactions per second. Anything scoring above 0.5 opens a case. The queue is sorted by score, highest risk first, and caps at 100 rows; it refreshes every few seconds."

> "The transaction ID is the idempotency key: Kafka delivers at least once, but a replay upserts the same row instead of creating a duplicate alert."

---

### 1:15–1:55 — Live feed

**Do:** click **Live feed**.

**Say:**

> "This is the live feed of the most recent scored transactions; it refreshes every few seconds as the producer replays. These scores come from the 386-feature XGBoost model. The repository also has a GraphSAGE blend, shown in the synthetic demo; this live mode uses the real IEEE features."

> "Scores are probabilities, not calibrated risk yet — that's a documented limitation."

---

### 1:55–3:15 — Case detail and SHAP

**Do:** click **Case queue**, then click the **top alert `ieee-3350298` (97.6%)**.

**Say:**

> "I'll open the top case, `ieee-3350298`, at 97.6%: a real transaction for $38.58 on card-16746, with one prior case on the card. Mode is **XGB only**, using the 386-feature IEEE model `ieee-raw-001`."

> "Below is the explanation. These are TreeSHAP contributions in log-odds space. `C1` adds about 0.88, `V201` about 0.79, and `V258` about 0.78; `addr1` pushes the score down by about 0.45. These are the real IEEE features driving the score."

> "SHAP explains the XGBoost model only. In the synthetic mode the GraphSAGE blend changes the final probability; it is not part of this attribution."

*If the top row is different because a higher score arrived during recording, use the top row and read its displayed score and top SHAP bars instead — the story is the same.*

---

### 3:15–3:55 — Decision

**Do:** type the reason, then click **Reject**.

Reason to type:

> `High-risk real transaction: strong C1/V201/V258 contributions and prior cases on the card`

**Say:**

> "I'll reject this case. The reason is required. The status moves to rejected, the decision controls are replaced by the decision details, and an audit hash appears. Every decision is appended to a hash-chained audit log."

---

### 3:55–5:05 — Model health and retraining request

**Do:** click **Model health**.

**Say:**

> "This page is Evidently drift monitoring. Just over half the features have shifted relative to the training reference — the percentage refreshes about once a minute and currently reads around 53 to 56 percent. The training run wrote the reference distribution, and this report compares it with the last 500 scored transactions."

> "A breach above the 0.50 threshold creates exactly one open retraining request at a time. It does not retrain automatically — a human approves or rejects it. I'll approve it here."

**Do:** click **Approve** on the open request.

> "The request is recorded. Promotion is still a separate, reviewed step."

*If a fresh open request appears on a later refresh, that is expected: drift is still above threshold and the monitor re-raises it, one open request at a time.*

---

### 5:05–5:40 — Audit log

**Do:** switch to the `/audit` tab.

**Say:**

> "The audit endpoint returns the chain and a validity flag. `valid: true` means every row links to the previous hash, and the tail matches the stored head. The entry's payload shows the rejected decision, the reason, and the analyst `demo-analyst`."

---

### 5:40–6:20 — Close

**Say:**

> "Real-data results: PR-AUC 0.455 and ROC-AUC 0.855 for the 386-feature XGBoost model on a 30,000-row IEEE-CIS sample. The synthetic demo also reports XGBoost 0.740, GNN 0.805, and blended 0.839; its latency was p50 19 ms and p99 about 26 ms on CPU."

> "Limitations are documented: a 30k-row sample of the real IEEE-CIS competition data, a single Kafka broker, Feast serving is transaction-keyed with an in-process fallback for unknown events, and the audit chain is not externally anchored. The point of the project is the seams — idempotency, point-in-time features, drift, and audit — not a production claim."

---

## Short take (about 2½ minutes)

Use this if you are tight on time. Same order, fewer words.

| Time | On screen | Do / say |
|---|---|---|
| 0:00–0:25 | Case queue | What it is; real IEEE-CIS sample, not production; banner + `100 shown`. |
| 0:25–1:15 | Top alert `ieee-3350298` | Open it; 97.6%, $38.58, card-16746; XGB only, 386 features; `C1` +0.88, `V201` +0.79, `V258` +0.78, `addr1` −0.45. |
| 1:15–1:55 | Decision | Type the reason → **Reject**; point at the audit hash. |
| 1:55–2:25 | **Model health** | Drift is over half the features; one open request; click **Approve**. |
| 2:25–2:45 | `/audit` tab | `valid: true`, entry shows the reject decision, reason, and analyst. |
| 2:45–3:05 | `/audit` tab | Real metrics: PR-AUC 0.455, ROC-AUC 0.855; synthetic blend 0.839; one-line limit. |

---

## Click checklist (full walkthrough)

1. Case queue (default)
2. Live feed
3. Case queue
4. Top alert **`ieee-3350298`** (97.6%)
5. Reason → Reject
6. Model health → Approve request
7. `/audit` tab
8. End

## If something goes wrong

- **Queue is empty:** refresh; if still empty, tell me — do not re-seed mid-recording.
- **Clicked the wrong alert:** pick another high-score open one; the story is the same.
- **Top case already rejected (restarting a take):** pick the next high-score open alert and read its displayed score and SHAP bars. Do not reset the database mid-recording.
- **Retraining request already approved:** wait up to a minute for the drift monitor to raise a new open request, or narrate the existing resolved request without clicking. Do not reset the database.
- **Drift percentage differs:** it refreshes every minute; say "just over half" or read the number on screen.
- **A page is stale:** `Ctrl+R`.
- **You flub a section:** stop, delete the take, and restart from the nearest section. Decisions and request approvals are stored, so use the guidance above if you have to redo them.

---

## 10-minute presentation (same recording)

The deck is `presentations/AIML-01.pptx`; every slide has speaker notes. Open the presenter view and use the notes verbatim.

Suggested 10-minute shape:

- 0:00-3:30 slides 1-6 (problem, architecture, data, models, results)
- 3:30-8:30 live demo (the script above)
- 8:30-10:00 slides 7-10 (engineering, limits, next steps)

One recording can satisfy both the "working demo" and "10-minute presentation" deliverables.
