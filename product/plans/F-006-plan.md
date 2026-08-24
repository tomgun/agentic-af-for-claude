# Plan: F-006 — Claude Code hooks (Phase 2 closer)

Feature: `product/features/F-006-claude-hooks.md` (R1–R5).
Founding context: founding plan enforcement table (exactly 2 in-session hooks) +
"why no Stop hook" decision. Builds on F-004 (`af status` = the injection payload,
probe already half-implemented) and F-005 (`.githooks` wired).

## Goal

The two — and only two — in-session hooks: SessionStart injects the `af status`
dashboard as context (kills session amnesia, closes the fresh-clone gap), and
PreToolUse(Bash) denies casual bypass (`--no-verify`, force-push to main,
hooksPath/.githooks tampering) with an exact-match allowlist so installing the
hooks is never self-blocked. Plus: this repo actually WIRES them (dogfood), which
completes the dashboard's `hooks:` probe.

## Scope (= F-006 requirements)

R1 SessionStart → `additionalContext` with af status output + documented fallback ·
R2 PreToolUse denials · R3 exact-match allowlist for
`git config core.hooksPath .githooks` · R4 exactly 2 hooks declared (budget
invariant) · R5 wiring probe visible in af status.

NOT in scope: plugin packaging of the hooks (F-007 consumes hooks/hooks.json as
the plugin's hook file); any third hook (budget; a plan adding one must delete one);
Stop hook (user-decided out, promotion rule is the re-entry).

## Design

### Artifacts (all F-006-owned)

- **`hooks/hooks.json`** — the plugin-format declaration of exactly 2 hooks:
  SessionStart → `hooks/session_start.sh`; PreToolUse (matcher `Bash`) →
  `hooks/pretool_guard.sh`. This file is the F-007 packaging artifact AND the
  budget-counted registry (`check_budgets` counts its command entries ≤2; R4's
  test asserts ==2).
- **`hooks/session_start.sh`** (~12 lines): runs `./bin/af status` from the repo
  root (resolved via `git rev-parse --show-toplevel`, falling back to the hook's
  own location), wraps it as SessionStart JSON
  (`{"hookSpecificOutput": {"hookEventName": "SessionStart",
  "additionalContext": "<dashboard>"}}`) via `python3 -c` for correct JSON
  escaping. If `af status` itself fails (it shouldn't — fail-soft), the hook emits
  a one-line context saying so — a broken dashboard must never block a session
  from starting (this hook INJECTS, it never gates).
- **`hooks/pretool_guard.sh`** (~35 lines): a bash WRAPPER whose only job is the
  fail direction — it invokes the embedded `python3 -c` decision logic and maps
  rc 0 → allow, rc 2 → deny, **any other rc (crash, python3 missing/127, parse
  explosion) → exit 2 deny** with "guard failed" on stderr (C2 — PreToolUse
  treats only exit 2 as blocking, so the mapping is the mechanism, and the
  python3-absent case is in the test matrix). Decision logic reads the PreToolUse
  JSON from stdin and DENIES when `tool_input.command` matches (all patterns
  scoped to commands that invoke `git`, C5 — prose/echo/grep mentioning the
  strings passes):
  - `--no-verify` as a word, or a standalone `-n` token on `git commit`
    (short form; `git push -n` is --dry-run and stays allowed) (C6),
  - force-push to main: `git push` with `--force`/`-f`/`--force-with-lease` and a
    ref naming `main` (incl. `HEAD:main`), a `+main`/`+HEAD:main` plus-refspec,
    or a BARE force-push with no refspec (current branch unknowable from text —
    deny with "name the branch explicitly") (C6),
  - hooksPath tampering: `core.hookspath` case-insensitively anywhere (config
    keys are case-insensitive, C6) — unless the whole command
    (whitespace-normalized) is exactly `git config core.hooksPath .githooks`
    (R3's allowlist),
  - `.githooks` tampering: `rm`/`mv`/`chmod` touching a `.githooks` path.
  Valid JSON WITHOUT `tool_input.command` → allow (odd/non-Bash event, not
  corruption); unparseable stdin → deny (C8, both tested). Honest limits named in
  docs/hooks.md (C7): Write/Edit tools can touch `.githooks`/settings unguarded
  (CI is the wall); determined shell obfuscation is out of scope by design; and
  a command that quotes the deny-patterns while invoking git (e.g. piping test
  JSON through the guard) gets denied — write demo payloads to a file first.
- **`.claude/settings.json`** (repo wiring, dogfood): registers both hooks via
  `"$CLAUDE_PROJECT_DIR"/hooks/<script>` commands (C9 — clone-portable; the
  scripts themselves prefer `$CLAUDE_PROJECT_DIR`, falling back to
  `git rev-parse --show-toplevel`). `.claude/**` is reverse-ownership-exempt.
  Mirror-pair discipline (C4/A2): R4's test asserts the settings.json hook
  command set is EXACTLY the hooks.json set (both = the two scripts) — a third
  hook hiding in settings alone fails CI structurally. NOTE for the human: hooks
  arm on the NEXT session start in this repo (Claude Code may ask to approve
  them); please confirm the dashboard appears in that session's context (A6).
- **`docs/hooks.md`**: the two hooks, their contracts, deny list + allowlist
  grammar, the R1 FALLBACK sentence ("if SessionStart injection is unavailable,
  run `af status` before any work" — CLAUDE.md line 8 already says exactly this,
  cross-referenced), the fail-direction table (SessionStart never blocks;
  PreToolUse denies on its own error), why-no-Stop-hook pointer to LOG.

### Tests — the five nodes as named in the spec

`tests/test_hooks.py`, fixture repos + direct script invocation (no Claude Code
needed — scripts are plain stdin/stdout contracts):
- R1: run session_start.sh in a green fixture (vendored af or repo root) → stdout
  parses as JSON, `hookSpecificOutput.hookEventName == "SessionStart"`,
  additionalContext contains `af status @` and the queue line; degraded fixture
  (af absent) → still valid JSON, non-blocking message. Fallback wording pinned
  (C3/A7): CLAUDE.md keeps its EXISTING line ("Run `af status` first") — no edit;
  docs/hooks.md quotes that actual line as the fallback; the test asserts the
  quote in docs/hooks.md and the line's presence in CLAUDE.md.
- R2: pipe crafted PreToolUse JSON for each deny case (`git commit --no-verify`,
  `git commit -n -m x`, `git push --force origin main`, `git push -f origin
  HEAD:main`, `git push origin +main`, bare `git push --force`,
  `git config core.hooksPath /tmp/evil`, `git config CORE.HOOKSPATH /tmp/e`,
  `git config --unset core.hooksPath`, `git -c core.hookspath=/dev/null commit`,
  `rm -rf .githooks`, `mv .githooks x`, `chmod -x .githooks/pre-commit`) → each
  exit 2 with a reason; benign (`git push origin feature`, `git push -n origin
  main` dry-run, `git commit -m "notes about --no-verify"`? NO — that contains
  the word + git → denied by design, the benign set instead uses
  `echo --no-verify` no-git prose, `grep -- --no-verify docs/`, `git push
  --force origin feature` non-main named force) → exit 0. Error paths: malformed
  stdin → exit 2; valid JSON without tool_input.command → exit 0; python3 absent
  from PATH → exit 2 (the wrapper mapping, C2).
- R3: the exact allowlisted command (plus leading/trailing whitespace variant) →
  exit 0; one-char variations (`.githooks2`, extra flag) → exit 2.
- R4: hooks/hooks.json parses; EXACTLY 2 command entries; `checks.check_budgets`
  on the real repo stays green (≤2) — the invariant is the same counter CI runs.
- R5: fully-wired fixture (hooksPath set + hooks.json + settings.json referencing
  it) → `af status` shows `hooks: wired`; each partial variant → `not wired`.
  On the REAL repo post-wiring: `af status` shows `hooks: wired` (dogfood
  assertion lives in the PR evidence, not the unit test — the unit test uses
  fixtures).

### Status/probe adjustment (REQUIRED, not contingent — C1)

F-004's probe string-matches `"hooks/hooks.json"` inside settings.json, but real
settings register the SCRIPT commands and never mention hooks.json — as-is the
probe can never read `wired`. Fix: probe condition = hooksPath `.githooks` +
`hooks/hooks.json` parseable + settings.json referencing BOTH script paths
(`hooks/session_start.sh`, `hooks/pretool_guard.sh`). `af_lib/status.py` is
F-004-owned SHIPPED code: the gate demands co-change (its test + docs/status.md
probe row ride along — planned, not discovered); F-004's requirements/owns are
untouched, so shipped-requirements protection doesn't fire (C11 — named here,
verified at gate time by the PR's own self-run).

### Budget-scope widening (C12/A3 — conscious, not silent)

`hooks/*.sh` is enforcement shell outside the LOC counter's pinned scope. Widened
deliberately: `LOC_DIRS` gains `hooks/`, CLAUDE.md's budget line names it, LOG
entry records the scope change (the budget-change rule), counter test updated.
Enforcement-story exactness (C10): ==2 is enforced by R4's pytest node (runs on
every CI pass while F-006 is active), ≤2 by check_budgets, hooks.json deletion by
check_refs — three layers, named in docs/hooks.md.

## Delivery shape

One PR, `backlog → in-progress` in the implementation commit (the gate demands an
active owner for `hooks/**` — F-003/F-005 lesson), `→ shipped` with the verifier
review. Dogfood evidence in the PR body: `.claude/settings.json` content, the
dashboard's `hooks:` line before/after, a live transcript of the guard denying
`git commit --no-verify` via a piped-stdin invocation.

## What this deletes / defers

- Deletes: the `hooks: not wired` steady state (probe goes green); the F-006
  pending-suffix in status output (derived — disappears when this ships).
- Defers: plugin-mediated hook loading (F-007 packages hooks/hooks.json); any
  SessionStart context beyond the dashboard (YAGNI until a session shows a gap).

## Risks

1. **additionalContext JSON contract drift** (Claude Code hook API) → the script
   emits the documented shape; if injection silently fails, the R1 FALLBACK line
   in CLAUDE.md keeps sessions functional (named fallback, founding plan) and the
   probe still reports wiring. Phase-3 acceptance re-verifies against a real
   session (`/context` check).
2. **Guard false-denies bricking a session** → deny list is narrow + word-boundary
   tested; allowlist exact-match tested; worst case the human runs the command
   outside the session (guard guards the agent, not the human).
3. **Third-hook creep** → R4's ==2 test + the CI budget make it structural.

## Verification

Five R-nodes green locally + in CI; PR gates itself; dogfood: settings.json
committed, probe reads `wired` on the real repo, guard demonstrated live on stdin;
Phase-2 exit check: every Phase-2 feature (F-003..F-006) shipped with proofs.

## Review

Panel: critic + advocate, fresh contexts, round 1 of max 2 (critic resumed once
after an API cutoff). Critic: **revise** (12 findings, C1–C12). Advocate:
**qualified-yes** (7 findings, A1–A7). Synthesis: accept findings, judge fixes.

| # | Finding (condensed) | Disposition |
|---|---|---|
| C1 (major) | Probe string-match can never read `wired` with real settings content | **Accepted.** Probe condition rewritten to the two script paths; status.py co-change planned, not contingent |
| C2 (major) | Guard error path fail-open (127/1 allow — the rule-2 death) | **Accepted.** Wrapper maps every unexpected rc → exit 2; python3-absent test added |
| C3/A7 (major) | Fallback-sentence string-match asserts text CLAUDE.md doesn't contain | **Accepted.** CLAUDE.md unchanged; docs/hooks.md quotes the actual line; test matches reality |
| C4/A2 (major) | hooks.json + settings.json mirror pair; budget blind to settings-only hooks | **Accepted.** R4 test asserts set-equality of the two declarations (structural, runs in CI) |
| C5 (major) | Unscoped word-deny false-positives (incl. the plan's own demo) | **Accepted.** Patterns scoped to git-invoking commands; self-referential-demo caveat documented |
| C6 (major) | Cheap in-spirit grammar gaps (commit -n, +main, bare force, case-insensitive key) | **Accepted.** All four added + tested; obfuscation chase explicitly refused (A1 restraint kept) |
| C7 (minor) | Write/Edit bypass unnamed | **Accepted.** docs/hooks.md honest-limits line |
| C8 (minor) | command-less valid JSON ambiguous between deny/allow rules | **Accepted.** Pinned: allow; tested |
| C9 (minor) | Prefer $CLAUDE_PROJECT_DIR; portable settings paths | **Accepted.** Primary env var, git-toplevel fallback |
| C10 (minor) | ==2 enforcement story overstated | **Accepted.** Three-layer story named exactly (pytest ==2 / budgets ≤2 / refs deletion) |
| C11 (minor) | Shipped-F-004 co-change asserted, not analyzed | **Accepted.** Named: co_change satisfied in-diff; F-004 requirements/owns untouched so R3-protection silent; self-gate verifies |
| C12/A3 (minor) | hooks/*.sh outside the LOC budget | **Accepted.** LOC_DIRS gains hooks/ + CLAUDE.md budget line + LOG entry (conscious scope change) |
| A1 | Deny grammar right-sized; refuse coverage chase | Endorsement — C6's four adds are the ceiling; .githooks-file category named first-deletion candidate in docs |
| A4 | Fail-direction asymmetry is the design | Endorsement — SessionStart fail-soft, guard fail-closed; never harmonize |
| A5/A6 | No F-007 smuggling; human confirms injection next session | Endorsements; PR note added |

Load-bearing (must not be cut): R3 exact allowlist; wrapper rc-mapping + error-path
tests; settings registration + equivalence assertion; fail-direction split;
word-boundary/non-main negative tests; dogfood evidence.
