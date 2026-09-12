---
platform: batch-job
generated: 2026-09-12
model: claude-fable-5
sources: ["Google Cloud Dataflow large-batch-pipeline best practices (WebSearch 2026-09-12)", "data-pipeline idempotency/DLQ pattern write-ups (WebSearch 2026-09-12)", "model knowledge — claude-fable-5"]
---
# Batch job — domain knowledge

## Correctness

- Idempotent by construction: running the same job twice over the same input
  produces identical output — write through MERGE/upsert on a natural key or
  overwrite the whole partition; a blind INSERT sink is a duplication bug
  waiting for its first retry.
- Take the processing date as a parameter, never call now() inside the job:
  the "as-of" date as input is what makes backfills and reruns possible and
  reproducible.
- Validate the input contract at the boundary: schema-check on ingest and
  quarantine bad records to a dead-letter store with a reason — never silently
  drop or coerce a malformed row.
- Checkpoint progress per partition or batch and resume from the last
  checkpoint on failure; a multi-hour job that restarts from zero is an outage
  amplifier.
- State the duplicate/late-input policy explicitly (dedupe window, exactly-once
  sink, or documented at-least-once) — "shouldn't happen" is not a policy.

## Performance targets

- Completion deadline as an SLO: the job finishes inside its window (e.g. by
  06:00 UTC) on ≥ 99% of days — measure from the scheduler's run history
  (Airflow/Dagster metrics) and alert when runtime crosses 80% of the window.
- Throughput floor with headroom: sustained records/hour covers the daily
  volume at 2× headroom, so a volume spike degrades margin, not the deadline.
- Bounded retries: 3–5 attempts with exponential backoff and jitter, then
  dead-letter plus alert; steady-state retry rate < 1% of records — a rising
  retry rate is the earliest failure signal.
- Peak memory ≤ 80% of the container/VM limit across a month of runs — an
  OOMKill in the scheduler history is a sizing bug, not bad luck.
- Backfilling one day must not rescan all history: verify partition pruning in
  the query plan (EXPLAIN) before calling the pipeline partitioned.

## Security

- One least-privilege service account per job: read on the source, write on
  the sink, nothing else — a pipeline credential that can drop tables is an
  incident waiting.
- Secrets come from a secret manager at runtime, never from DAG code, job
  config files, or logs; redact connection strings in error output.
- Mask or tokenize PII at the earliest boundary it crosses; the dead-letter
  store inherits the same protection as the source data — quarantine is not an
  exemption.
- Keep an append-only audit of what ran: job version, input range, identity,
  and row counts in/out.

## Testing

- Golden-file tests in CI: a fixed input fixture produces byte-stable expected
  output; diffs are the review surface.
- Idempotency as a test, not a claim: run the job twice against the same
  input, assert the output diff is empty.
- Resume test: kill the job mid-run, restart, and assert the result equals a
  single clean run.
- Bad-record fixtures: malformed rows land in the dead-letter store with
  reasons while the job still succeeds; assert counts reconcile
  (in = out + dead-lettered).
- Backfill test: run with a historical as-of date and assert the output
  matches that date's expectation, proving no hidden now().

## Anti-patterns

- **Duplicates after retry.** Symptom: row counts inflate on flaky days.
  Cause: non-idempotent INSERT sink under at-least-once retries. Fix:
  MERGE/upsert on a natural key or partition overwrite.
- **Silent partial success.** Symptom: job green, data missing downstream.
  Cause: per-record errors swallowed in a try/except. Fix: fail loud or
  dead-letter with counts; reconcile input vs output counts every run.
- **Scattered now().** Symptom: backfills produce subtly wrong data. Cause:
  implicit clock reads inside transforms. Fix: the as-of date is a job
  parameter passed explicitly to every transform.
- **Monolithic un-resumable run.** Symptom: one transient error costs the
  whole window. Cause: no partitioning or checkpointing. Fix: partition the
  work, checkpoint per partition, resume from the last good one.

## Review checklist

- [ ] Running twice produces identical output (test exists, not just intent)
- [ ] Processing date is a parameter; zero now() calls in transforms
- [ ] Bad records dead-lettered with reasons; in/out counts reconciled
- [ ] Deadline SLO and runtime alert (80% of window) wired to the scheduler
- [ ] Job credential scoped to exactly its source and sink
- [ ] Backfill of a historical date verified cheap (partition pruning) and correct
