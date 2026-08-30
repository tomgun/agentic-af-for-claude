---
id: F-014
title: Retro & promotion rule (/af:retro)
status: shipped
parent: null
blocked: null
personas: [maintainer, product-owner]
owns:
  code: [commands/retro.md, af_lib/retro.py]
  tests: [tests/test_retro.py]
  docs: [docs/retro.md]
requirements:
  - id: R1
    must: "/af:retro counts Sync-Waived trailers and skipped behavioral rules from git history"
    test: "python3 -m pytest tests/test_retro.py::test_counts_waivers_and_skips -q"
  - id: R2
    must: "3+ occurrences of the same waived/skipped rule produce a proposal to promote it into an af check rule — or to demote/delete a gate that is too noisy"
    test: "python3 -m pytest tests/test_retro.py::test_promotion_threshold -q"
  - id: R3
    must: "/af:retro audits shipped features for spec-vs-reality drift (the content-truth boundary the gates cannot reach)"
    test: "python3 -m pytest tests/test_retro.py::test_shipped_drift_audit -q"
  - id: R4
    must: "/af:retro runs at every phase boundary; a phase is not closed without it"
    test: "python3 -m pytest tests/test_retro.py::test_phase_boundary_run -q"
  - id: R5
    must: "The retro lists deletion candidates: anything built but unused since the previous phase"
    test: "python3 -m pytest tests/test_retro.py::test_deletion_candidates -q"
---
## Why

The learning loop, in git instead of machine-local memory: a behavioral rule skipped 3+ times is
misclassified and gets promoted to structure; a gate waived constantly gets fixed or deleted.
The deletion-candidate list guards against the failure that killed v5 — the deletion phase that
never ran.

## Notes / decisions

- 2026-08-23 seeded from founding plan (Phase 5) / old-repo capability: learning loop (memory
  seed / behavioral corrections / insight capture) + the promotion-rule principle from PRINCIPLES.md.
- 2026-08-30 [Discovered] owns.code gains af_lib/retro.py — the deterministic backend for R1/R2/R5, mirroring F-010's af_lib/backlog.py precedent; commands/retro.md alone can't host genuinely deterministic counting/threshold/reference-scan logic

## Acceptance review

- verdict: match
- reviewed-sha: 9d0bb843cab455b4fda2ab80db52770b0910d567
- date: 2026-08-30
- R1: `test_counts_waivers_and_skips` genuinely asserts `count_waivers`/
  `count_skips` against a real scratch git repo, including a commit on a
  branch never checked out again (proving `git log --all` reach beyond the
  checked-out branch) and a malformed `Rule-Skipped:` line staying
  uncounted. Ran green. Behavior matches: `af_lib/retro.py` reuses
  `gate._WAIVER_RE` and defines `SKIP_RE` per the documented grammar.
- R2: `test_promotion_threshold` asserts a real 2-vs-3 boundary (2
  occurrences absent, 3 present, then raising the second key to 3 makes it
  appear too) and that a skip-kind candidate is labeled `"skip"` not
  `"waiver"`. Ran green; `promotion_candidates` is pure arithmetic over the
  two count dicts, no directional inference — matches spec and plan.
- R3: `test_shipped_drift_audit` is an honest router-text tripwire (pytest
  cannot assert an LLM's content-judgment); it greps `commands/retro.md` for
  the per-feature fresh-context spawn, the two-input-category wording
  (feature file + owns files, corrected from an earlier "three inputs"
  slip), and "relay verbatim, never edit." Text is present and accurate; the
  honest limit is stated in both the router and `docs/retro.md`, consistent
  with `/af:done`'s own residual-trust framing. Ran green.
- R4: `test_phase_boundary_run` is likewise a router-text tripwire, checking
  the phase-boundary sentence, its explicit "PROCESS CONVENTION, not a
  gate" framing, and the proposed single `product/decisions/LOG.md` trace
  line. Text present and accurate. Ran green.
- R5: `test_deletion_candidates` genuinely asserts the two independently-
  sufficient exclusions (touched-since-cutoff, referenced-elsewhere) plus
  two negative-path cases (an unresolvable `--since` ref, and one that
  resolves but isn't an ancestor of `HEAD`) both raising rather than
  silently narrowing. Ran green. Verified the LOG.md-documented build-time
  fix is real and load-bearing: temporarily reverted
  `_unreferenced_elsewhere`'s `not p.startswith(gate.FEATURES_DIR)`
  exclusion and reran — `test_deletion_candidates` failed
  (`deletion_candidates` returned `[]` instead of `["src/a.py"]`), exactly
  the always-empty failure mode LOG.md describes (the owning feature's own
  `owns.*` frontmatter line always self-matches the basename grep). Restored
  the file afterward; tree confirmed clean, all 5 tests re-verified green.
  The fix is present and sound in committed code, not just described in
  prose.
- docs: `docs/retro.md` claims match implementation — the "What pytest
  proves here — and what it doesn't" section accurately distinguishes
  genuinely-asserted backend tests (R1/R2/R5) from router-text tripwires
  (R3/R4); the `Rule-Skipped:` producer guidance, kebab-case convention, and
  contrast table with `Sync-Waived:` all match `af_lib/retro.py`'s actual
  grammar and `af_lib/gate.py`'s actual (non-)consumption of the new
  trailer. `product/decisions/LOG.md` carries both the new-convention entry
  and the build-time correction entry, consistent with the committed code.
- existence vs activation: `commands/retro.md` follows the same
  auto-discovery convention as every other `/af:*` command (no central
  registration list exists anywhere in the repo for any command — verified
  by grep — so this is not a gap specific to F-014). No ACTIVATION
  CHECKPOINT was planned or needed: `/af:retro` is a leaf command like
  `/af:groom` (F-010 precedent), not a framework mechanic another
  command/skill depends on being loaded correctly.
- owns.code: frontmatter correctly includes the mid-build-discovered
  `af_lib/retro.py`, added in the same commit (dfe7770) that creates the
  file, per the dead-glob-avoidance rule; the `[Discovered]` Notes entry is
  present.
- notes: none
