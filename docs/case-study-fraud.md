# Case study: real-time fraud scoring at demo scale

This is the story behind `AIML-01` (Fraud Platform): what it does, the decisions that
mattered, the numbers, and the parts that are deliberately unfinished.

## Context

The goal was a complete fraud-scoring system, not a model notebook: ingest a transaction
stream, compute point-in-time features, score with a tabular model and a graph model,
persist the result and any alert, let an analyst review the case, and keep an auditable
record. The system had to run from a clean clone with committed demo data and no
external services.

The result is a synthetic-data demo. It is not a production fraud engine, and it does
not contain real customer data.

## Architecture

```
CSV replay -> Kafka -> consumer -> feature provider -> XGBoost + GraphSAGE blend
                                                -> Postgres -> FastAPI -> React
                                                -> alerts -> analyst decision
                                                -> audit hash chain
Postgres -> Evidently drift job -> retraining request -> human decision
```

The API and the Kafka consumer call the same `score_transaction()` function. That was
deliberate: two scoring paths would drift, and the review workflow must see exactly what
the stream scored.

## Decisions that mattered

- **Kafka, not a database queue.** Replayability and consumer restarts are part of the
  demo. Correctness comes from idempotent writes keyed by `transaction_id`, not from
  exactly-once delivery.
- **Feast with a fallback.** Features are defined once and served through Feast when
  enabled. Unknown events fall back to the in-process provider so the demo stays
  available. The trade-off is documented: serving is not purely Feast.
- **Graph model as a second signal.** Shared devices, addresses, and email domains are
  fraud-ring signals that a tabular model sees only weakly. The GraphSAGE score is
  blended in log-odds space and falls back to XGBoost-only for cards without an
  embedding.
- **A human gate on drift.** Evidently can detect that feature distributions moved; it
  cannot prove the model got worse. A breach creates one open retraining request, and a
  human decides. Nothing retrains or promotes automatically.

The full records are in [`docs/decisions.md`](decisions.md).

## Results

Demo data, time-ordered 80/20 split, 1,000 test rows and 64 fraud rows:

| Scores | PR-AUC | ROC-AUC |
|---|---|---|
| XGBoost | 0.740 | 0.877 |
| GNN | 0.805 | 0.894 |
| Blended | **0.839** | 0.893 |

The graph model is evaluated on a pre-test graph to avoid future edges. The blend is fit
on the validation window, not out-of-fold. An optional IEEE-CIS run on a 30,000-row
sample of 590,540 reaches PR-AUC 0.455, which is a reality check rather than a headline.

Latency on the development machine (CPU, SQLite, 300 sequential requests) was p50
19.0 ms and p99 25.6 ms. That is a demo-scale number, not a capacity claim.

## What was hard

- **Point-in-time correctness.** A feature at time `t` must not see `t` or later. The
  feature service and Feast parity tests exist because this is the easiest place to leak
  the future into training.
- **Idempotency.** At-least-once delivery means the same transaction can arrive twice.
  The transaction row is an upsert, and the alert insert is conditional, so a replay
  does not duplicate the case.
- **The blend fallback.** A card with no graph embedding must still score. The dashboard
  shows whether a score came from the blend or the XGBoost-only path.
- **Making drift actionable without automating it.** A drift report is evidence, not a
  decision. The one-open-request gate keeps the queue from filling with duplicates.

## Verification

- 84 backend tests (81 unit, 3 integration) and 12 frontend tests.
- The integration test publishes a real Kafka message, consumes it, scores it, writes
  the transaction and alert, and verifies both.
- CI runs the unit and dashboard suites on every push; the integration suite runs on
  dispatch and nightly.
- Kubernetes manifests are validated and were deployed on a single-node kind cluster;
  evidence is in `docs/kubernetes-evidence.md`.

## Limitations and next steps

The demo data is synthetic, labels are available at event time, and the split is one
chronological holdout. Scores are not calibrated. Feast serving is transaction-keyed,
so a streaming writer for card state is the next production step. The audit chain is
tamper-evident relative to a stored head, but not externally anchored.

The honest summary: this is a working system with documented seams, not a claim that
fraud is solved.
