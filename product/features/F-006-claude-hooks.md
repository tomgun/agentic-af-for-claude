---
id: F-006
title: Claude Code hooks
status: backlog
parent: null
blocked: null
personas: [maintainer]
owns:
  code: [hooks/hooks.json, hooks/session_start.sh, hooks/pretool_guard.sh]
  tests: [tests/test_hooks.py]
  docs: [docs/hooks.md]
requirements:
  - id: R1
    must: "The SessionStart hook injects af status output into session context via the hook's additionalContext output; the documented fallback (CLAUDE.md line 'run af status before any work') exists in docs/hooks.md"
    test: "python3 -m pytest tests/test_hooks.py::test_session_start_injection -q"
  - id: R2
    must: "The PreToolUse(Bash) hook reads tool_input.command and denies --no-verify, force-push to main, and core.hooksPath/.githooks tampering"
    test: "python3 -m pytest tests/test_hooks.py::test_pretool_denials -q"
  - id: R3
    must: "The exact command `git config core.hooksPath .githooks` is allowlisted by exact match, so installing the hooks is never self-blocked"
    test: "python3 -m pytest tests/test_hooks.py::test_hookspath_allowlist -q"
  - id: R4
    must: "hooks/hooks.json declares exactly 2 hooks (SessionStart, PreToolUse) — the hook budget is a checked invariant"
    test: "python3 -m pytest tests/test_hooks.py::test_exactly_two_hooks -q"
  - id: R5
    must: "A wiring probe for these hooks is included in af status output, so unwired hooks are visible on every dashboard"
    test: "python3 -m pytest tests/test_hooks.py::test_wiring_probe_in_status -q"
---
## Why

Exactly two hooks, by budget: SessionStart replaces state-file churn and closes the fresh-clone
gap; PreToolUse raises the cost of casual bypass (CI catches whatever slips). No Stop hook in v1
(user-confirmed) — the promotion rule can add one later on dogfooding evidence.

## Notes / decisions

- 2026-08-23 seeded from founding plan (Phase 2) / old-repo capability F-023 (Hook-Based
  Enforcement, cut from an 8-layer stack to 2 hooks + CI-as-wall).

## Acceptance review

(pending — written by the verifier at /af:done)
