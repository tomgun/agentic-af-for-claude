---
platform: server-software
generated: 2026-09-12
model: claude-fable-5
sources: ["latency-percentile SLO guidance, oneuptime/sreschool (WebSearch 2026-09-12)", "connection draining / graceful shutdown patterns, adhdecode (WebSearch 2026-09-12)", "Google SRE book conventions (model knowledge)", "model knowledge — claude-fable-5"]
---
# Server software — domain knowledge

## Correctness

- Handle SIGTERM as a first-class code path: flip readiness to not-ready, stop
  accepting new work, drain in-flight requests within a stated timeout
  (≥ p99 request time plus buffer), then exit 0 — verified under load in the
  deploy pipeline, not assumed.
- Split health checks: liveness means the process is alive; readiness means it
  can serve (dependencies checked) and goes false during startup and drain.
  Conflating them turns every dependency blip into a restart loop.
- Give every outbound call a deadline shorter than your own request deadline;
  retries are bounded, jittered, and applied to idempotent operations only.
- Validate configuration at startup and refuse to start on missing or invalid
  values — a server that boots with a defaulted-away database URL fails later
  and worse.
- Bound all shared resources: connection pools, worker counts, and queues have
  explicit limits; shared mutable state is synchronized or eliminated.

## Performance targets

- Latency SLO at percentiles, never averages: state the contract at p95 (e.g.
  p95 ≤ 300 ms per endpoint class) and track p99 internally for tail trends —
  measure with histogram metrics via OpenTelemetry/Prometheus.
- Availability SLO with an error budget (e.g. 99.9% successful requests over
  30 days); the budget, not opinion, arbitrates feature-vs-reliability calls.
- Saturation headroom: sustain 2× expected peak in a load test (k6, vegeta, or
  Locust) before p95 breaches the SLO — capacity is a measured number, not a
  guess.
- Zero dropped requests across a rolling deploy: drain completes within its
  timeout in 100% of deploys, asserted by the pipeline.
- Resource stability over a 72-hour soak: no monotonic growth in memory, file
  descriptors, or goroutines/threads — profile leaks with pprof or the
  runtime's equivalent before they page someone.

## Security

- Deny by default: authentication and authorization on every endpoint,
  including internal, admin, and metrics surfaces — "it's behind the load
  balancer" is not a control.
- Validate and normalize input once at the boundary and pass typed values
  inward; parameterized queries wherever data meets SQL.
- TLS on every listener; secrets from the environment or a secret manager,
  never in code, images, or logs — use structured logging with redaction so a
  stack trace cannot leak a credential.
- Shed load at ingress: rate limiting and backpressure returning 429 with
  Retry-After beat an unbounded queue collapsing the process.
- Run as non-root in a minimal image; pin dependencies and scan them
  (osv-scanner or trivy) in CI.

## Testing

- Integration tests against real dependencies in containers (testcontainers or
  compose) — mocked databases validate your mocks, not your queries.
- Load tests with SLO assertions in CI or staging: the p95 target is a test
  threshold, not a dashboard aspiration.
- Failure injection: kill a dependency mid-test and assert the circuit breaker
  or degraded mode engages instead of a cascade.
- Shutdown test: send SIGTERM under active load and assert zero dropped or
  double-processed requests.
- Soak test on release candidates to catch the leak that only shows after
  hours.

## Anti-patterns

- **Retry storm.** Symptom: a minor dependency blip becomes a full outage.
  Cause: unbounded retries without jitter or budget, amplified layer by layer.
  Fix: bounded jittered retries, a retry budget, and circuit breakers.
- **Dropped requests on deploy.** Symptom: error spike at every release.
  Cause: no readiness flip or drain on SIGTERM. Fix: the drain sequence above,
  asserted in the deploy pipeline.
- **Average-based dashboards.** Symptom: users complain while graphs look
  fine. Cause: means hide the tail. Fix: percentile histograms per endpoint;
  alert on p95/p99.
- **Unbounded queue.** Symptom: latency climbs for minutes, then OOM. Cause:
  accepting work past capacity. Fix: bounded queues with load shedding at
  ingress.

## Review checklist

- [ ] SIGTERM drain path exists and is tested under load
- [ ] Liveness and readiness are distinct; readiness gates deploys
- [ ] Every outbound call has a deadline; retries bounded + jittered + idempotent
- [ ] Latency SLO stated at p95 with histogram metrics wired
- [ ] AuthN/authZ on every endpoint including internal and metrics
- [ ] Startup fails loudly on invalid config; no defaulted-away required values
