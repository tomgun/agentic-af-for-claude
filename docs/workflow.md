---
summary: "The loop's user-facing doc — /af:spec (F-008): interview + evolve modes, the JSON handoff, honest enforcement splits; /af:plan (F-009): the dialectical review panel, synthesis rule, round cap; the self-hosting ratchet"
---

# The workflow loop

The loop is `/af:spec` → `/af:plan` → `/af:build` → `/af:done` (CLAUDE.md). This
file documents each loop command as it ships — F-010–F-012 extend this same file
feature by feature (shared docs ownership is deliberate; the gate checks
intersection, not exclusivity). Today it covers the two commands that exist:

## `/af:spec` — spec elicitation (F-008)

The PM front door: turn a rough idea into an acceptance-shaped feature file, and
flow implementation-time reality back into it. The LLM owns the conversation;
the deterministic `af spec` backend owns everything git-visible. Neither half
pretends to do the other's job.

| You type | Mode | What happens |
|---|---|---|
| `/af:spec` or `/af:spec "an idea"` | interview | The `spec-writing` skill runs the interview (idea → goal → personas → requirements → owns → open questions), emits a JSON handoff, and calls `af spec new --json -` — the backend mints the ID, renders the file, and self-validates by re-parsing its own output |
| `/af:spec F-NNN` (or `NFR-NNN`) | evolve | Findings are appended as dated `[Discovered]` entries via `af spec evolve F-NNN --discovered "<one line>"`; the rest of the file stays byte-identical. Requirement rewording is an LLM edit to the same file, validated by `af check --fast --changed` |

The feature file is never hand-written: the backend refuses schema-invalid
input, existing IDs, existing paths, and injection into gate-trusted body
sections (multi-line `--discovered` text, `#`-leading lines in `why`). An
unknown ID in evolve mode is refused with the known IDs listed — no second file
is ever created for the same ID. Rough starts are valid: 2–3 requirement
bullets are a spec. Open interview questions land verbatim in `blocked:`, never
in guesses.

## What the backend proves — and what it doesn't

The split is the same one /af:init established, and it is worth being blunt
about:

- **Backend (pytest-asserted)**: schema validity, ID minting, rendering,
  evolve-in-place mechanics, refusal paths. `af spec new` re-parses its own
  render and compares deep equality before writing — a mismatch refuses the
  write.
- **Content quality (not pytest-assertable)**: whether the requirements are the
  *right* requirements is owned by plan review (critic + advocate), the
  verifier at /af:done, and the human who merges. No test claims otherwise.
- **The no-BACKLOG rule (R4)**: /af:spec never edits `product/BACKLOG.md` —
  queue changes ride only in groom commits. The backend structurally cannot
  touch it, and a pytest tripwire asserts that stays true; the LLM half (a
  command session editing BACKLOG.md by hand) is prose-enforced in the command
  router and verifier-checked. If it recurs, the promotion rule applies: it
  becomes a gate check, not another instruction.

## ID minting — semantics and accepted limits

Next ID = **max existing + 1**, per type (F- vs NFR-), scanning
`product/features/**` frontmatter on the current checkout. Never gap-filling: a
retired or renamed ID stays dead, because resurrecting it collides with
history. An unparseable feature file fails the scan closed (exit 1 naming the
file) — minting never proceeds over an unreadable ID space.

When `gh` is available and authenticated, open PRs' changed files are folded
into the max (`gh pr list --state open --limit 200 --json files`, 10s timeout).
Any `gh` failure — absence, auth, timeout, malformed JSON — degrades silently
to local-only. That silence is safe **only as a pair** with the duplicate-ID
gate check, which stays the fail-closed catch for parallel minting.

Accepted limits, stated plainly:

- `gh`'s `files` field truncates at ~100 files per PR — an ID added deep in a
  huge PR can be missed.
- Beyond 200 open PRs, the rest are unscanned.

In both cases the merge-time duplicate-ID gate still catches the collision;
minting is collision-averse, the gate is collision-proof.

## Minimum checker version

Adopters run /af:spec against their **vendored** `bin/af`. A copy vendored
before F-008 has no `spec` subcommand: /af:spec stops on the
unknown-subcommand error and instructs `af init --upgrade` — it never
hand-writes the file as a workaround. (Honest label: this stop is
prose-enforced in the command router and verifier-checked, not a structural
gate.)

## `/af:plan` — plan review panel (F-009)

The empirically-kept mechanism: fresh-context critic + advocate over a
git-tracked plan, synthesized under a rule that guards against review-fix
accretion — the pattern that killed the predecessor framework.

| You type | What happens |
|---|---|
| `/af:plan F-NNN` | The `planning` skill drafts the plan and SAVES it to `product/plans/F-NNN-plan.md` before any review (plans are git artifacts, never conversation state), then spawns the `critic` and `advocate` subagents in parallel — fresh context, exactly four inputs each: the plan, the feature file, VISION.md, ANTIPATTERNS.md |
| `/af:plan F-NNN --panel <personas>` | Each named persona joins as an additional reviewer (same four inputs plus a one-line lens, P-numbered findings, same disposition table) alongside critic + advocate, never replacing them |

Synthesis follows the pinned rule — accept findings, judge fixes, preserve
intent; every accepted fix states what it replaces or defers — and lands as a
`## Review` section: per-reviewer verdicts inline plus a findings-disposition
table covering every finding. Round 2 runs only on a blocker or contested
finding, with reviewers re-spawned fresh and asked to verify the round-1
dispositions. **Max 2 rounds**; a standing reject/no verdict after round 2
sets `blocked:` — no planner override, never a round 3.

### What pytest proves here — and what it doesn't

/af:plan ships zero backend code. pytest pins the instructions as content
tripwires (save-before-review ordering in the router text, the four-input
contract in the agent definitions, the synthesis rule verbatim, the Review
contract and round cap). It never claims a session obeys them: firing is
proven by the activation checkpoint, and whether a real synthesis actually
followed the rule is owned by the verifier at /af:done and the human merge.
`## Review` remains self-attested — accepted residual trust (verifier
cross-check + human merge review), with the promotion rule escalating to a
CI-run panel only on observed abuse.

Honest label for `--panel`: the checkpoint proves the default panel fires,
not the persona extension — that path is best-effort until its first real
use, which is its activation proof and gets recorded as a [Discovered] entry
when it happens.

## `/af:groom` — backlog grooming (F-010)

The ONLY flow whose commits may change BACKLOG.md (`groom:` prefix, never a
feature PR). Format and semantics truth lives in docs/backlog.md.

| Step | Owner |
|---|---|
| Stale-entry sweep | `af backlog sweep` (deterministic; dead/malformed block exit 1) |
| Idea intake | `af backlog idea --tag <bug\|feedback\|idea>` (backend-only additions) |
| Ordering, epic breakdown, promoted/resolved-Ideas removal | groom-session judgment, direct edits, human-approved |
| Promotion of an idea to a feature | routed to /af:spec |

The honest split, same shape as /af:spec and /af:plan: pytest pins the
backend mechanics and the router tripwire strings; the activation checkpoint
proves a fresh session's /af:groom actually fires end-to-end against a
scratch repo; whether real groom commits follow the discipline is owned by
the verifier and human merge review, with the promotion rule escalating to a
structural gate if the record shows BACKLOG.md edits riding feature PRs.
`--area` in a live groom session is best-effort until first real use (the
backend area path is pytest-proven); first real use is its activation proof.

## The self-hosting ratchet

From F-008-shipped onward, this repo's own feature files are created and
evolved via /af:spec — hand-editing frontmatter the backend can write is a
skipped-rule candidate under the promotion rule (three skips → structural
check). F-009's spec touch was the first mandatory use. From F-009-shipped
onward the ratchet extends: framework plans are made via /af:plan — F-010's
plan is the first mandatory in-repo use.
