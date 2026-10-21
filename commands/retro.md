---
description: Retro & promotion rule — count Sync-Waived/Rule-Skipped trailers, surface promotion/demotion and deletion candidates, list unwatched shipped features (empty owns.tests), audit shipped features for drift, and propose one LOG.md trace line for human approval
---

Route: `--since <ref>` is optional and should default to the previous
phase's tag/commit if one exists (this repo has none yet — the first real
run passes `--since` explicitly, naming the commit where the previous phase
closed, e.g. F-013's shipped-flip commit for a Phase-4-boundary retro). No
argument and no default available → stop and ask which ref to use; never
guess a window.

1. Call `af_lib.retro.count_waivers(root)`, `count_skips(root)`, and
   `promotion_candidates(root)` — internally these resolve `--since` via
   `_resolve_since` (a bad or non-ancestor ref raises; relay the error
   verbatim and STOP, never silently narrow the window). Print, in this
   order: the resolved `--since` SHA and its author date PROMINENTLY FIRST,
   then the full waiver/skip counts table, then a "3+ occurrences" section
   naming each `promotion_candidates` entry (key, count, kind) and asking
   the reader to judge — for each one — whether to promote it into a
   structural `af check` rule, or to demote/delete a gate that is too noisy
   (VISION's own "the reverse holds too" clause). State both options for
   every candidate; never assume promotion is the right call by default.
2. Call `af_lib.retro.deletion_candidates(root, since_ref)` — print the
   list with this sentence verbatim: "this is a heuristic proxy for
   'unused' (dormant + unreferenced), not a proof of non-use — a file could
   be invoked without ever being named in another file's text (e.g. picked
   up by a directory-glob convention)."
2b. Call `af_lib.retro.unwatched(root)` — the sorted IDs of every
   `status: shipped` feature whose `owns.tests` is empty (F-020 R8). Print
   `unwatched (N): F-00X, ...` followed by this sentence verbatim:
   "co-change is silent for these — owns.tests is empty, so a code change
   never demands a test change; fill owns.tests or accept the silence
   knowingly". Zero candidates → print `unwatched: none`. An unparseable
   feature file raises — relay the error verbatim and STOP, as in step 1.
3. **Drift audit (R3, content-truth, not backend-computable)**: for every
   `status: shipped` feature, spawn ONE fresh-context subagent per feature
   (small-batch precedent, the same shape as `/af:build`'s per-unit
   implementer spawn) with exactly two input CATEGORIES — the feature file,
   plus its `owns.code`/`owns.tests`/`owns.docs` files — nothing else (this
   is two categories, one to three actual files depending on the feature,
   never literally "three inputs"). Ask it to report any drift between the
   spec's `must:` text and the files' actual current content — a shipped
   feature's docs/tests/code that silently diverged after shipping (e.g.
   a later feature's edit that forgot to update this one's Notes). Relay
   every finding VERBATIM in the report; `/af:retro` never edits anything
   itself — a human, or a follow-up `af spec evolve` after this session,
   addresses a drift finding.
   Model: `models.retro` in `product/af.json`, absent = the session model — passed on the spawn; a refused model is a stop naming the entry, never a retry without it.
4. Print the run's summary — counts, promotion/demotion candidates,
   deletion candidates, unwatched features, drift findings — THEN propose ONE commit for human
   approval (never an auto-commit — the same "propose to the human"
   discipline every other commit in this repo already uses): a single
   `product/decisions/LOG.md` line,
   `- <date> [retro] /af:retro ran, --since <resolved SHA> (<date>): N
   promotion candidates, M deletion candidates, K drift findings`. This is
   the durable, git-committed trace that a run actually happened and when.
   `/af:retro` decides NOTHING else and files NOTHING else beyond this one
   line — a human decides what to act on (a `[Discovered]` entry, a groom
   intake, a new feature spec, or nothing).

**R4, stated as prose, not a gate**: before marking a phase in
`product/plans/2026-08-founding-plan.md` (or its post-v1.0 successor) as
closed, a human runs `/af:retro --since <the previous phase-closing ref>`.
This is a documented PROCESS CONVENTION, explicitly NOT a structural gate —
no `phase:` field exists on any feature file to key a check off of, so
enforcement here is human discipline plus this sentence existing in this
router and in `docs/retro.md`. Same honest-limit class as `/af:done`'s
"shipped ≠ accepted."

See `docs/retro.md`'s "When to write `Rule-Skipped:`" section for exactly
when a session should write the `Rule-Skipped:` trailer this command's
`count_skips` counts.

Hard lines:
- `/af:retro` never auto-applies a promotion, demotion, or deletion — every
  output is a proposal a human acts on.
- `/af:retro` never edits a feature file, BACKLOG.md, or any owned file —
  the drift audit relays findings, it never fixes them.
- The one commit this command proposes is the single `product/decisions/LOG.md`
  line above; nothing else is proposed or filed.
