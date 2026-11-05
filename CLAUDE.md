# CLAUDE.md — Agentic AF for Claude (constitution)

This repo IS the framework AND its first dogfood project: a product-management-for-agents
Claude Code plugin + one small deterministic checker (`af`). Read `product/VISION.md` when
planning. `docs/ANTIPATTERNS.md` is law for plan reviews.

## Session start
Run `af status` first (bin/af status). <!-- af --> State is DERIVED — no STATUS.md, no session log. Never create one.
If the developer refers to an earlier conversation you have no context for, search the Claude Code
session transcripts (JSONL under `~/.claude*/projects/<this-repo>/`, newest first) before asking.

## The loop
`/af:spec` → `/af:plan` (critic + advocate consensus loop) → `/af:build` → `/af:done`
(verifier subagent → `## Acceptance review` with verdict + head SHA). Evolving a shipped
feature runs the same loop (`/af:spec F-NNN` evolve first; LOG 2026-09-26, 2026-10-02).

## Hard rules
- Shipped = code + tests + docs all match the spec. The gate enforces linkage and co-change;
  the verifier and the human merge own content truth. Humans accept by merging (shipped ≠ accepted).
- One feature = one file in `product/features/` (YAML frontmatter is the machine half).
  One feature = one PR — or a build PR plus one checkpoint-and-flip PR on top (LOG
  2026-10-03). Status changes ride inside the feature's own PR — never separate state-flush commits.
- Small batches, essential context: fresh subagent per work unit; load the feature file, its
  plan, its `owns` files, VISION, ANTIPATTERNS — nothing else. 5–10 files per commit.
- No advisory gates. No fail-open. No sentinel or mirror files. No machine-local memory —
  all agent-instructing knowledge is committed to git.
- Decisions → `product/decisions/LOG.md` (append-only, committed with the work it belongs to).
  Architecturally significant ones → `product/decisions/ADR-NNN.md`.
- Escalate uncertainty by setting `blocked:` in the feature file — never by guessing.
- Never fabricate APIs, data, or behavior. Check for existing implementations before creating.
- Git history is human-authored: no AI attribution in commits or PRs (no Co-Authored-By
  trailers, no "generated with" footers).

## Budgets (CI-enforced; a `MAX_*` change in af_lib/checks.py or a ci.yml edit without a LOG entry in the same range fails the gate)
CLAUDE.md ≤60 lines & ≤6KB · Claude Code hooks = 2 · skills ≤8 · commands ≤12 ·
custom LOC ≤3960 (af's built-in counter over bin/ af_lib/ .githooks/ hooks/, excl. tests) · features ≤25.

## Old repo
`/Users/tomas/code/agentic-framework` (multitool predecessor) is PAUSED, not archived — its
CONTINUATION.md is the resume contract if multitool demand returns. From here treat it as a
read-only design-history reference: via subagent, by absolute path. Never a dependency;
never copy code from it. Multitool-relevant learnings are backported consciously, never assumed.
