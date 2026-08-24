---
summary: "The loop's user-facing doc — /af:spec (F-008): interview + evolve modes, the JSON handoff, the honest enforcement split, ID-minting semantics and accepted limits, the self-hosting ratchet"
---

# The workflow loop

The loop is `/af:spec` → `/af:plan` → `/af:build` → `/af:done` (CLAUDE.md). This
file documents each loop command as it ships — F-009–F-012 extend this same file
feature by feature (shared docs ownership is deliberate; the gate checks
intersection, not exclusivity). Today it covers the one command that exists:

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

## The self-hosting ratchet

From F-008-shipped onward, this repo's own feature files are created and
evolved via /af:spec — hand-editing frontmatter the backend can write is a
skipped-rule candidate under the promotion rule (three skips → structural
check). F-009's spec touch is the first mandatory use.
