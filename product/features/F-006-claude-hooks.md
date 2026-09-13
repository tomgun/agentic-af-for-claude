---
id: F-006
title: Claude Code hooks
status: shipped
parent: null
blocked: null
personas: [maintainer]
owns:
  code: [hooks/hooks.json, hooks/session_start.sh, hooks/pretool_guard.sh]
  tests: [tests/test_hooks.py]
  docs: [docs/hooks.md]
requirements:
  - id: R1
    must: "The SessionStart hook injects af status output into session context via the hook's additionalContext output; the documented fallback (CLAUDE.md line 'Run `af status` first') exists in docs/hooks.md"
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
- 2026-08-24 [decision] Plan review C1–C12/A1–A7 (record in product/plans/F-006-plan.md):
  probe rewritten to script-path matching, guard fail-closed via wrapper rc-mapping,
  deny grammar git-scoped + C6 additions, hooks.json↔settings.json set-equality asserted,
  LOC scope widened to hooks/. Fallback = CLAUDE.md's existing status-first line, quoted
  in docs/hooks.md.
- 2026-08-24 [decision] Diff-critic round (F1–F5): fixed two in-scope guard bugs on an
  unprotected main — `--force-with-lease=<ref>`/`--force=` forms now count as force (F1),
  and fully-qualified `refs/heads/main` refspecs are caught (F2); `-n` false-deny inside
  quoted commit messages fixed via shlex tokenization (F3). Documented limits: sh -c /
  obfuscation out of scope (F4), whole-command-exact hooksPath allowlist (F5). Regression
  tests added.
- 2026-08-30 [Discovered] /af:retro's first real run (2026-08-30) found R1's must: text quoted a stale CLAUDE.md line ('run af status before any work') that no longer exists anywhere in CLAUDE.md, docs/hooks.md, or the test — all three actually pin 'Run `af status` first'. Corrected the must: text to match; code/tests/docs were already right.
- 2026-09-13 [Discovered] Fix from the first security scan (F-019 R5 checkpoint, 2026-09-13) plus two false positives observed live the same day: the guard now splits the command into simple commands (operators and newlines, quotes preserved), drops sudo/env-style prefixes, and judges each alone -- git categories a-d fire on a basename match (an absolute-path git no longer skips them) within that simple command only, so a neighbouring command's -n or --no-verify never leaks in; hooks-directory tampering (e) widens from three verbs to rm mv chmod cp install truncate sed tee ln at command position plus > and >> redirects, and verbs in prose or quotes pass. The SessionStart hook wraps the dashboard in a data-not-instructions delimiter (sink side of the context-injection Low; the one-line sanitization of feature-derived text is F-004's fix). R1 and R2 test nodes pin the new cases; docs/hooks.md grammar and Honest limits updated, with the accepted noise floor named (a heredoc line beginning with a tampering verb that also names the hooks directory is denied). LOG.md carries the decision.

## Acceptance review

- verdict: match
- reviewed-sha: 1bf04e8
- date: 2026-08-24
- R1: PASS — SessionStart emits hookSpecificOutput/additionalContext with the
  dashboard; degraded (no bin/af) path independently confirmed valid JSON + exit 0;
  fallback line "Run `af status` first" present in both CLAUDE.md and docs/hooks.md.
- R2: PASS — guard denies --no-verify, commit -n, force-push-to-main (incl. F1
  `--force-with-lease=main` and F2 `refs/heads/main`), core.hooksPath and
  rm/mv/chmod .githooks tampering; benign/error paths correct; python3-absent maps
  to fail-closed deny.
- R3: PASS — exact `git config core.hooksPath .githooks` allows (whitespace-
  normalized), near-miss `.githooks2` and chained/comment variants deny.
- R4: PASS — hooks.json declares exactly 2 command entries and equals the
  .claude/settings.json set (both = session_start.sh + pretool_guard.sh);
  check_budgets green.
- R5: PASS — the _hooks_line probe (hooksPath + parseable hooks.json + both
  scripts registered) covered by fixtures; real repo `af status` reads
  `hooks: wired`.
- docs: PASS — 7 grammar/limit claims spot-checked live (rm .githooks deny, push
  -n dry-run allow, case-insensitive -c core.hookspath deny, whole-command-exact
  allowlist with comment/chain denied, non-main named force allow, git-scoped
  prose allow) — all true.
- notes: dogfood live-wired — real repo reads `hooks: wired`, settings.json ↔
  hooks.json mirror-pair exact. F1/F2/F3 independently reproduced by the verifier.
  LOC_DIRS includes hooks/, CLAUDE.md budget line + LOG entry match.
