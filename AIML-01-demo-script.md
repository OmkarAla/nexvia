# AIML-01 — Fraud demo recording script

**URL:** http://localhost:5173
**API:** http://localhost:8000 (for the `/audit` tab)
**Target length:** 6–7 minutes
**Format:** 1080p, 30 fps, narrated. Do not show terminals, `.env`, or tokens.

The stack is already running: the real IEEE-CIS sample, a populated case queue (the view caps at 100 shown), a drift report at 56.2%, and one open retraining request.

---

## Pre-flight (before you hit record)

1. Open a clean incognito window with only two tabs:
   - `http://localhost:5173`
   - `http://localhost:8000/audit`
   No bookmarks bar, no personal tabs.
2. Refresh the dashboard. Confirm the queue is populated (the view caps at **100 shown**).
3. Zoom 100%, close other apps. In OBS, capture the browser window (Window Capture), not the whole desktop.
4. Test 10 seconds of audio, then start the real take.

---

## 0:00–0:35 — Opening

**On screen:** dashboard header, banner, case queue.

**Say:**

> "This is AIML-01, Fraud Platform: a real-time transaction fraud platform. A producer replays a real IEEE-CIS sample into Kafka, a consumer scores each transaction with a 386-feature XGBoost model, and alerts land in Postgres. Analysts review them here. This is anonymized competition data, not a production fraud engine; the repository also includes a GraphSAGE blend demonstrated on the synthetic dataset."

> "The stack is Kafka, FastAPI, PostgreSQL, React, Feast for feature definitions, MLflow for experiment tracking, Evidently for drift, and Kustomize manifests for Kubernetes."

---

## 0:35–1:15 — Case queue

**Do:** stay on **Case queue**. Point at the list.

**Say:**

> "The producer replays at two transactions per second. Anything scoring above 0.5 opens a case. The queue is sorted by score and caps at 100 rows."

> "The transaction ID is the idempotency key: Kafka delivers at least once, but a replay upserts the same row instead of creating a duplicate alert."

---

## 1:15–1:55 — Live feed

**Do:** click **Live feed**.

**Say:**

> "This is the live feed of scored transactions. These scores come from the 386-feature XGBoost model. The repository also has a GraphSAGE blend, shown in the synthetic demo; this live mode uses the real IEEE features."

> "Scores are probabilities, not calibrated risk yet — that's a documented limitation."

---

## 1:55–3:15 — Case detail and SHAP

**Do:** click **Case queue**, then a high-score alert (for example `ieee-3118593`, about 93.3%).

**Say:**

> "This is a very high-score real transaction. The amount, card, prior cases, and the model path are shown at the top. Mode is **XGB only**; the real-data model uses 386 features."

> "Below is the explanation. These are TreeSHAP contributions in log-odds space. `C1` adds about 0.98, `V201` about 0.77, and `V258` about 0.68; `addr1` pushes the score down by about 0.62. These are the real IEEE features driving the score."

> "SHAP explains the XGBoost model only. In the synthetic mode the GraphSAGE blend changes the final probability; it is not part of this attribution."

---

## 3:15–3:55 — Decision

**Do:** type the reason, then click **Reject**.

Reason to type:

> `High-risk real transaction: strong C1/V201/V258 contributions and an address change`

**Say:**

> "I'll reject this case. The reason is required. The status moves to rejected and an audit hash appears. Every decision is appended to a hash-chained audit log."

---

## 3:55–5:05 — Model health and retraining request

**Do:** click **Model health**.

**Say:**

> "This page is Evidently drift monitoring. About 56% of the features have shifted relative to the training reference. The training run wrote the reference distribution, and this report compares it with the last 500 scored transactions."

> "A breach above the threshold creates exactly one open retraining request. It does not retrain automatically — a human approves or rejects it. I'll approve it here."

**Do:** click **Approve** on the request.

> "The request is recorded. Promotion is still a separate, reviewed step."

---

## 5:05–5:40 — Audit log

**Do:** switch to the `/audit` tab.

**Say:**

> "The audit endpoint returns the chain and a validity flag. `valid: true` means every row links to the previous hash, and the tail matches the stored head. The payload shows the reject decision, the comment, and the analyst."

---

## 5:40–6:20 — Close

**Say:**

> "Real-data results: PR-AUC 0.455 and ROC-AUC 0.855 for the 386-feature XGBoost model on a 30,000-row IEEE-CIS sample. The synthetic demo also reports XGBoost 0.740, GNN 0.805, and blended 0.839; its latency was p50 19 ms and p99 26 ms on CPU."

> "Limitations are documented: a 30k-row sample of the real IEEE-CIS competition data, a single Kafka broker, Feast serving is transaction-keyed with an in-process fallback for unknown events, and the audit chain is not externally anchored. The point of the project is the seams — idempotency, point-in-time features, drift, and audit — not a production claim."

---

## Click checklist

1. Case queue (default)
2. Live feed
3. Case queue
4. Top alert
5. Reason → Reject
6. Model health → Approve request
7. `/audit` tab
8. End

## If something goes wrong

- **Queue is empty:** refresh; if still empty, tell me — do not re-seed mid-recording.
- **Clicked the wrong alert:** pick another high-score one; the story is the same.
- **A page is stale:** `Ctrl+R`.
- **You flub a section:** stop, delete the take, and restart from the nearest section. The demo is stateless except for the decision — if you already rejected the top case, pick the next alert.
---

## 10-minute presentation (same recording)

The deck is `presentations/AIML-01.pptx`; every slide has speaker notes. Open the presenter view and use the notes verbatim.

Suggested 10-minute shape:

- 0:00-3:30 slides 1-6 (problem, architecture, data, models, results)
- 3:30-8:30 live demo (the script above)
- 8:30-10:00 slides 7-10 (engineering, limits, next steps)

One recording can satisfy both the "working demo" and "10-minute presentation" deliverables.
