---
platform: mobile-app
generated: 2026-09-12
model: claude-fable-5
sources: ["developer.android.com Android vitals launch-time thresholds (WebSearch 2026-09-12)", "uxcam.com mobile performance metrics guide (WebSearch 2026-09-12)", "Apple HIG / MetricKit (model knowledge)", "model knowledge — claude-fable-5"]
---
# Mobile app — domain knowledge

## Correctness

- Survive process death: every screen restores its state after the OS kills the
  process in the background (`SavedStateHandle`/`onSaveInstanceState` on
  Android, state restoration APIs on iOS). Test with Android's "Don't keep
  activities" and by killing the app from the switcher mid-flow.
- Define offline behavior per screen before building it: cached reads shown,
  writes queued for sync, and a visible offline indicator — never a blank
  screen or a raw error dialog as the offline experience.
- Handle interruptions as first-class flows: incoming call, backgrounding
  mid-transaction, and a push notification arriving inside a checkout must all
  leave consistent state.
- Request permissions in context and make every denial path work: the flow
  completes degraded or explains itself — it never dead-ends.
- Deep links and notifications opened from a cold start must land on the right
  screen with a sane back stack.

## Performance targets

- Cold start ≤ 2 s at p95 on a mid-tier device; Android vitals flags ≥ 5 s as
  excessive. Measure with Jetpack Macrobenchmark (Android) and the XCTest
  app-launch metric (iOS); track field data in Android vitals / MetricKit.
- Rendering: slow frames (> 16.67 ms at 60 Hz) < 10% and frozen frames
  (> 700 ms) < 0.05% of frames. Measure with JankStats/Android vitals and
  Instruments' Animation Hitches / MetricKit.
- ANR rate < 0.47% of daily sessions (the Play threshold); crash-free sessions
  ≥ 99.5%. Wire Crashlytics or Sentry to a dashboard someone actually reads.
- Memory: zero leaks across 10 navigation cycles of the main flows — verify
  with LeakCanary (Android) and Instruments Leaks (iOS).
- Background work goes through WorkManager / BGTaskScheduler with OS-friendly
  constraints; audit battery cost with Battery Historian / MetricKit before
  shipping any periodic job.

## Security

- Store tokens and secrets in Keystore/Keychain — never in SharedPreferences,
  UserDefaults, or files, and never hardcoded in the binary.
- Enforce TLS everywhere: Android `networkSecurityConfig` with cleartext off,
  iOS ATS on; pin certificates only with a rotation plan.
- Verify purchases and entitlements server-side against store receipts; client
  state is a cache of the entitlement, never the authority.
- Mark sensitive screens against capture (`FLAG_SECURE` on Android) and clear
  sensitive fields from the clipboard and app-switcher snapshot.
- Request the minimum permission set; every added permission is a named,
  reviewable decision.

## Testing

- Run instrumented UI tests (Espresso / XCUITest) on a device matrix that
  includes the lowest supported OS version and a low-end hardware tier — the
  emulator on a dev laptop is the best case, not the target.
- Make process-death restoration a test, not a hope: kill and restore each
  primary screen in CI.
- Test under degraded network: airplane mode, flaky 3G via emulator throttling
  or Network Link Conditioner; assert queued writes sync exactly once.
- Keep startup and jank benchmarks (Macrobenchmark) in CI with thresholds so
  regressions fail before release.
- Exercise every permission-denied and notification-disabled path explicitly.

## Anti-patterns

- **Blank screen after backgrounding.** Symptom: user returns to an empty or
  reset screen. Cause: state held only in a memory singleton that died with the
  process. Fix: persist per-screen state and test the restore path with a
  process kill.
- **Main-thread I/O.** Symptom: ANRs and jank spikes in vitals. Cause: disk or
  network on the UI thread. Fix: StrictMode in debug builds plus
  coroutines/GCD dispatch off the main thread.
- **Offline as an afterthought.** Symptom: error dialogs on every screen
  without connectivity. Cause: request-per-screen with no local source of
  truth. Fix: repository backed by Room/Core Data; network refreshes the
  cache, UI reads the cache.
- **Silent sync duplication.** Symptom: duplicate posts/orders after
  reconnect. Cause: queued writes retried without idempotency keys. Fix:
  client-generated idempotency key per mutation, honored server-side.

## Review checklist

- [ ] Process-death restore tested on every new or changed screen
- [ ] Cold start ≤ 2 s p95 and jank within budget on the benchmark device
- [ ] Offline behavior defined and tested per screen; writes idempotent
- [ ] Secrets in Keystore/Keychain; no cleartext traffic
- [ ] Every permission has a working denial path
- [ ] ANR/crash-free thresholds visible on a monitored dashboard
