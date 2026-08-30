---
id: F-013
title: Autonomy (/af:auto + CI mode)
status: in-progress
parent: null
blocked: "activation checkpoint pending — all four scratch scenarios must pass"
personas: [maintainer]
owns:
  code: [commands/auto.md, .github/workflows/auto.yml, agents/auto-reviewer.md]
  tests: [tests/test_auto.py]
  docs: [docs/autonomy.md]
requirements:
  - id: R1
    must: "/af:auto N loops over the Queue running spec-check → plan → panel → build → verify → PR per feature, each implementation in a fresh subagent on its own branch"
    test: "python3 -m pytest tests/test_auto.py::test_local_queue_loop -q"
  - id: R2
    must: "Features with blocked: set are skipped and surfaced; the human merges every PR — autonomy never merges to main"
    test: "python3 -m pytest tests/test_auto.py::test_skips_blocked_human_merges -q"
  - id: R3
    must: "CI mode runs via claude-code-action with an explicit runner permission allowlist — never a blanket permission skip"
    test: "python3 -m pytest tests/test_auto.py::test_ci_permission_allowlist -q"
  - id: R4
    must: "CI mode enforces max-turns and token budgets, and a failed run is reported as a PR comment, not a silent red job"
    test: "python3 -m pytest tests/test_auto.py::test_budgets_and_failure_comment -q"
---
## Why

Phase 4 — autonomy on top of the same gates, not around them: the bot ships one real backlog
feature end-to-end, passing the identical walls, merged by a human. This feature gets its own
mini-plan before build (parallel-PR semantics, runner permissions, and budgets are designed
there, not here).

## Notes / decisions

- 2026-08-23 seeded from founding plan (Phase 4) / old-repo capability F-029 + cap 9
  (Autonomous Workflows / Autonomous Formal Profile; profile → command, human still merges).
- 2026-08-29 [Discovered] R4's 'token budgets' is satisfied by --max-turns + --max-budget-usd (a real USD-cost cap) + timeout-minutes wall-clock; no separate token-count flag exists in the claude CLI, and this plan doesn't fabricate one (ANTIPATTERNS #14)
- 2026-08-29 [Discovered] owns.code gains agents/auto-reviewer.md — VISION's autonomous-commit-review rule needs a dedicated fresh-context reviewer, kept separate from agents/critic.md (plan-review only, contract stays intact)
- 2026-08-29 [Discovered] CI mode auth switched from a raw anthropic_api_key to claude_code_oauth_token (secrets.CLAUDE_CODE_OAUTH_TOKEN, minted via 'claude setup-token' against the maintainer's Claude subscription) — no separate API billing needed; verified real against claude-code-action's own action.yml, not fabricated. See LOG 2026-08-29.
- 2026-08-30 [Discovered] Checkpoint scenario (iii) real-fire caught a CI-mode bug: claude-code-action needs an explicit github_token input (mapped to OVERRIDE_GITHUB_TOKEN in its own source) or it falls back to an OIDC-based GitHub-App token exchange requiring id-token: write, which this workflow's least-privilege permissions block never granted. Fixed by passing github_token: ${{ secrets.GITHUB_TOKEN }} — no new permission needed. See LOG 2026-08-30.
- 2026-08-30 [Discovered] Checkpoint scenario (iv), real-fire, third finding: after the github_token fix, /af:plan's parallel critic+advocate spawn defaulted to background execution (Claude Code v2.1.198+ default) and the session gave up trying to wait for them (wrong wait tool reached for), producing a silent no-op success (0 commits, 0 PR, num_turns:23) rather than a real build. Candidate fix: force run_in_background:false via a CI-mode-only prompt preface in .github/workflows/auto.yml, layered on top of the unmodified planning skill, not yet verified live. See LOG 2026-08-30.
- 2026-08-30 [Discovered] Checkpoint scenario (iv) fully closed, real-fire: (1) foreground-subagent fix confirmed working live; (2) claude-code-action needs explicit plugin_marketplaces/plugins inputs to load the plugin at all in headless mode (settings.json alone doesn't do it) — auto.yml gains plugin_marketplaces: './' + plugins: 'af@agentic-af'; (3) a dead-glob-rule analog for requirement tests found via a test fixture, not this feature's own scope, recorded for reuse; (4) CI mode needs the repo's 'Allow GitHub Actions to create and approve pull requests' Actions setting enabled — a documented prerequisite, not a code fix. See LOG 2026-08-30.
- 2026-08-30 [Discovered] Default --max-turns raised 40 -> 80 — empirically, a tiny 2-work-unit checkpoint fixture needed 71 turns for the full plan/build/done cycle, meaning 40 would misclassify genuinely successful real runs as failed. No universally-correct number exists (feature complexity varies per project); docs/autonomy.md states this as a tunable starting point, not a precise calibration. See LOG 2026-08-30.

## Acceptance review

(pending — written by the verifier at /af:done)
