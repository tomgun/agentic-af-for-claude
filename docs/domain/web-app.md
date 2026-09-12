---
platform: web-app
generated: 2026-09-12
model: claude-fable-5
sources: ["web.dev Core Web Vitals thresholds (WebSearch 2026-09-12)", "OWASP Top Ten / cheat sheets (model knowledge)", "model knowledge — claude-fable-5"]
---
# Web app — domain knowledge

## Correctness

- Every user-visible view must survive a hard refresh, the back button, and a
  shared URL: state that defines what the user sees lives in the URL, not only
  in memory. Test each route with a hard refresh before calling it done.
- Validate every input server-side even when the client validates too — the
  client validator is UX, not a trust boundary.
- Handle concurrent edits explicitly: optimistic locking (`ETag`/`If-Match` or a
  version column) with a visible conflict path. Silent last-write-wins is a
  data-loss bug, not a default.
- Store timestamps in UTC, render in the user's locale via the `Intl` API. Test
  at least once with the browser/system timezone set away from UTC.
- Contain render failures: an exception in one widget must not blank the page —
  use error boundaries (or the framework's equivalent) around independent
  regions.

## Performance targets

- LCP ≤ 2.5 s at p75 of real-user visits. Measure in the field with the
  `web-vitals` JS library (or CrUX for public pages); in the lab with
  Lighthouse.
- INP ≤ 200 ms at p75. Same instruments; reproduce lab regressions with the
  Chrome DevTools Performance panel.
- CLS ≤ 0.1 at p75. Reserve dimensions for every image, embed, and ad slot;
  verify with Lighthouse and the DevTools layout-shift regions overlay.
- Critical-path JavaScript ≤ 200 KB gzipped. Enforce in CI with a bundle budget
  (`size-limit` or the bundler's `performance` budget); inspect regressions with
  `source-map-explorer`.
- Own-API round trip p95 ≤ 500 ms as observed from the browser (`fetch` timing
  via RUM or the Network panel), not just server-side latency.

## Security

- Escape output by context; never assign untrusted data to `innerHTML` or
  equivalent sinks. Rely on the framework's auto-escaping and treat every
  bypass (`dangerouslySetInnerHTML`, `v-html`) as a review flag.
- Protect every state-changing endpoint against CSRF: `SameSite=Lax` (or
  stricter) cookies plus a CSRF token for anything cookie-authenticated.
- Ship the headers: Content-Security-Policy, HSTS; session cookies `HttpOnly`
  and `Secure`.
- Authorize on the server per endpoint and per object — hiding a button or
  route in the UI is not authorization.
- Use parameterized queries everywhere untrusted data meets SQL; audit against
  the OWASP Top Ten (a ZAP baseline scan is a cheap floor).

## Testing

- Keep the pyramid honest: unit tests for logic, integration tests for the API
  contract, and a small set of end-to-end smoke flows (Playwright or Cypress)
  covering the money paths only.
- Test each view's loading, empty, and error states — not just the happy path.
  If the state isn't representable in a test, the state model is the bug.
- Assert performance budgets in CI with Lighthouse CI so regressions fail a
  build, not a quarter.
- Run an automated accessibility pass (axe-core) on every top-level view;
  keyboard-navigate the critical flows manually once per release.
- Validate API responses against their schema (OpenAPI/zod) in integration
  tests so contract drift fails loudly.

## Anti-patterns

- **Eternal spinner.** Symptom: UI hangs on a failed request. Cause: rejection
  unhandled, loading flag never cleared. Fix: model request state as a closed
  union (idle/loading/success/error) and render every arm.
- **Jumping layout.** Symptom: content shifts as images and embeds arrive.
  Cause: media without reserved dimensions. Fix: explicit `width`/`height` or
  `aspect-ratio` placeholders; watch CLS in CI.
- **Bundle creep.** Symptom: LCP degrades release over release. Cause:
  dependencies added to the critical bundle unaudited. Fix: CI bundle budget
  that blocks, plus lazy-load below-the-fold code.
- **Client-trusted authorization.** Symptom: crafted requests reach admin
  functionality. Cause: authorization checked only in the router/UI. Fix:
  server-side checks per endpoint and object; add a test that calls the
  endpoint as the wrong user.

## Review checklist

- [ ] Every route survives hard refresh, back button, and a shared URL
- [ ] CWV budgets met at p75: LCP ≤ 2.5 s, INP ≤ 200 ms, CLS ≤ 0.1
- [ ] All state-changing endpoints have server-side authZ and CSRF protection
- [ ] Loading, empty, and error states rendered and tested for each new view
- [ ] Bundle within budget; each new dependency named and justified
- [ ] Untrusted data never reaches `innerHTML`-class sinks or raw SQL
