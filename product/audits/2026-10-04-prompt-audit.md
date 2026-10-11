# Prompt audit — 2026-10-04

Run with Claude Code's `/claude-api prompt-audit` (the bundled skill's `shared/prompt-audit.md`
procedure), on Claude Opus 5.5. Report only: no prompt file was edited by the run. The proposed
edits are `2026-10-04-prompt-audit.diff` beside this file.

## Assumptions

- **Scope**: the whole prompt surface — `CLAUDE.md`, `commands/*.md` (9), `skills/*/SKILL.md` (5),
  `agents/*.md` (5), `hooks/session_start.sh`, the two `claude-code-action` prompts in
  `.github/workflows/`, and the adopter CLAUDE blocks `af_lib/init.py` writes.
- **Target models**: Claude Opus 5.5 (the session's model) and Claude Fable 5.1 (the repo's main
  development model). The repo makes no Claude API calls, so the request-config group of the
  audit (thinking, sampling, prefill, beta headers) does not apply. No non-Anthropic provider
  markers.
- **Base**: the diff was produced against branch `f-023-lens-evolution` with F-023 unit 4b
  uncommitted (commit range up to `9c6e3fb` plus the 4b working tree). Apply it there, after 4b
  is committed, not on `main`.

## Summary

The surface is largely clean of dated prompting patterns: no pressure-language padding, no
"think step by step", scratchpad or prefill scaffolds, no update suppressors, no anti-formatting
rules, no numeric word caps. The one high-confidence finding is not model cruft but contract
drift: four prompts still select review lenses the pre-F-023 way and now disagree with shipped
code.

| Confidence | Count | Action |
|---|---|---|
| High | 1 (6 sites) | rewrite |
| Medium | 2 (8 sites) | remove / rewrite |
| Low | 2 | flag only |

## Findings

### 1. Lens selection reads the `lenses:` field instead of the effective set — High

- **Locations**: `agents/verifier.md:55-62`, `agents/auto-reviewer.md:24,44`,
  `commands/done.md:15,73`, `commands/build.md:160,193`.
- **Evidence**: "resolve each entry in the feature's `lenses:` field", "`lenses:` non-empty →
  … per matched lens", "lens review when `lenses:` is set", "none when the feature names no
  lenses".
- **Pattern**: Group 3 / Group 2 — a description must match actual behaviour; volatile claims
  verified against current code.
- **Why**: since F-023 Commit 3 (`3c7f0c8`) the code resolves an effective set (seven project
  defaults for a code-owning feature, plus additions, minus reasoned drops). On F-024 the field
  names 2 lenses while the effective set is 7, so `/af:plan` and `/af:build` review through 7
  and the `/af:done` panel, the verifier and the auto-reviewer through 2. These files were not in
  F-023 plan D5's list; this is unfinished F-023 work.
- **Action**: rewrite to read the set from `./bin/af spec lenses <ID>`; move the two test pins
  (`tests/test_lenses.py`).

### 2. This repo's own IDs inside skills that ship to adopters — Medium

- **Locations**: `skills/implementing/SKILL.md:67,75,191`, `commands/build.md:153,211`,
  `skills/planning/SKILL.md:281`, `skills/completing/SKILL.md:55,61`.
- **Evidence**: "(F-021 build)", "(C8)", "(LOG 2026-09-12)", "(F-007 precedent)",
  "(F-013 territory)", "the F-009 ## Review precedent".
- **Pattern**: Group 2 — history narratives (incident IDs, past tense).
- **Why**: a rule's authority is the behaviour it prescribes; in an adopter repo "F-013" names
  that repo's own F-013, so the reference is wrong, not merely stale.
- **Action**: remove the reference, keep the rule; move the one test pin on "F-013"
  (`tests/test_done_command.py`).

### 3. `/af:build` precondition 4 is an unenforced stop — Medium

- **Location**: `commands/build.md:132-136`.
- **Evidence**: "RECOMMEND `/clear` and re-run `/af:build <ID>`, then stop."
- **Pattern**: Group 1d — unenforced instruction, visibly violated in the app's own transcripts.
- **Why**: `/af:auto` runs plan and build in one session by design, and interactive sessions
  in this repo override it; the fresh-subagent rule is what actually bounds the damage. Already
  an F-012 follow-up in `product/BACKLOG.md` Ideas.
- **Action**: rewrite to "say so and recommend `/clear` for context hygiene, then proceed";
  move the pin in `tests/test_build_command.py`.

### 4. Feature-ID tags on section headings — Low, flag only

`(F-016)`, `(F-018)`, `(F-020)`, `(F-023)`, `(F-024)`, `(F-002)`, `(F-003 gate)` in the skills.
They give this repo's maintainers traceability; the case for removal is weaker than finding 2.

### 5. "Never fabricate APIs, data, or behavior" in CLAUDE.md — Low, flag only

Close to a "do not hallucinate" line; removal is low confidence and it costs one line.

## Reviewed and kept

- The capitalised `STOP THE RUN` / `NEVER` lines in `commands/auto.md`, `commands/build.md` and
  the skills: control flow on fragile operations (commits, merges, approvals), where exact
  scripts are correct.
- "Output, and nothing else" in the reviewer agents: the verdict line is parsed.
- The `run_in_background: false` preface in both workflow prompts: answers a failure observed
  in CI (F-013 checkpoint).
- The verifier's example review block: pins a format the gate parses.

## Verification of the diff

Applied to a scratch copy of the `f-023-lens-evolution` working tree: full pytest suite
209 passed, `./bin/af check --fast` ok. 18 hunks across 10 files, including 4 test pins.

## Re-running

Re-run the audit at every model release or default-model change (the procedure's own advice:
prompts are per-model artifacts). Compare against this report's findings.
