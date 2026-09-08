---
id: "F-019"
title: "Security principles and scheduled scan"
status: "in-progress"
parent: null
blocked: "R5 ACTIVATION CHECKPOINT (human-run, per plan Commits entry 3): after the PR merges, manually dispatch the workflow (gh workflow run security-scan.yml) -- R5 accepts scheduled OR dispatched, so next Monday's cron is not a blocker. Verify firsthand: the run completes green, the step summary carries the findings report (or an explicit 'No findings' naming what was scanned), a human reads and judges it, AND the run log is inspected for WHICH path drove the review (security-review skill resolved vs prompt-fallback; an ambiguous log is TREATED as fallback-driven). Named failure signatures: num_turns: 0 false success (headless resolution), a 'nothing to review' answer (diff-shaped skill rejecting the audit framing), budget/turn-cap exit before the report write (now a RED run via the publish step), tool-permission denials in the run log. Fallback-driven review = the workflow fires but R4's 'invokes the security-review skill' is NOT proven -- logged deviation + decision: fix the invocation or amend R4's must by spec evolution, never a silently-untrue must. Outcome lands as chore(F-019): record R5 scan checkpoint -- F-019's file only: dated Notes entry (run URL, what the report found, the human's judgment, the which-path record) + this blocked: cleared. /af:done F-019 only after that entry exists."
owns:
  code: [".github/workflows/security-scan.yml"]
  tests: ["tests/test_security_principles.py"]
  docs: ["docs/SECURITY_PRINCIPLES.md"]
requirements:
  - id: "R1"
    must: "docs/SECURITY_PRINCIPLES.md exists, is nonempty, and covers all five concepts -- trust-boundary validation, secrets handling, injection and OWASP-top-ten awareness, least privilege, and dependency risk -- each heading paired with the concrete rules recorded in this file's Notes, verified by pinned rule substrings per section"
    test: "python3 -m pytest tests/test_security_principles.py::test_doc_covers_five_concepts -q"
  - id: "R2"
    must: "agents/verifier.md names docs/SECURITY_PRINCIPLES.md as part of its per-requirement review inputs"
    test: "python3 -m pytest tests/test_security_principles.py::test_verifier_names_doc -q"
  - id: "R3"
    must: "skills/implementing/SKILL.md carries security standing-instruction lines naming docs/SECURITY_PRINCIPLES.md for depth"
    test: "python3 -m pytest tests/test_security_principles.py::test_implementing_skill_carries_security_lines -q"
  - id: "R4"
    must: ".github/workflows/security-scan.yml exists, runs on a cron schedule, and invokes the security-review skill"
    test: "python3 -m pytest tests/test_security_principles.py::test_scan_workflow_scheduled -q"
  - id: "R5"
    must: "a real scheduled or manually dispatched security-scan run completes and produces a findings report a human reviews, recorded as a dated Notes entry on this feature"
    manual: true
---
## Why

The user's c) secure expectation is the one a-f item with no home in F-016/F-017/F-018: those cover shape, quality, and platform fit, but nothing reviews code for trust-boundary validation, secrets handling, injection surface, least privilege, or dependency risk. This feature gives security the same dual wiring as its siblings -- a universal code-time doc (docs/SECURITY_PRINCIPLES.md, the role the old repo's security knowledge file played, content written fresh) named in the implementer's standing instructions (write-time) and the verifier's inputs (review-time) -- and additionally promotes the scheduled security-review scan from a deferred groom note (product/decisions/LOG.md, 2026-08-31 playbook review: one new workflow file reusing the existing security-review skill and auto.yml's daily-cron pattern) into a real requirement of this feature. Platform-specific security concerns (keychain rules for mobile, injection surface for web, and the like) stay in F-018's domain docs, cross-referencing this doc rather than restating it -- one source of truth per fact. Budget note: minting this feature puts the count at 19/20 F-NNN, one slot left before the v1.0 ceiling. Sequencing: shares agents/verifier.md and skills/implementing/SKILL.md surfaces with F-017 (F-011/F-012 territory) -- build after F-017 so each cross-feature Notes round stays singular.

## Notes / decisions

- 2026-08-31 seeded at /af:spec
- 2026-08-31 [Discovered] Per-concept rules for docs/SECURITY_PRINCIPLES.md (fresh content; the old repo's universal security knowledge file played this role -- role backported, content regenerated): trust-boundary validation -- trace every external input from entry point to use; validate and normalize at the boundary, once, and pass typed values inward. secrets handling -- secrets never in code, logs, error messages, or version control; platform secure storage or injected configuration only; a leaked secret is rotated, never quietly re-hidden. injection/OWASP awareness -- parameterized queries and context-aware escaping everywhere untrusted data meets an interpreter (SQL, shell, HTML, paths); review against the OWASP top ten by name. least privilege -- tokens, scopes, file permissions, and service accounts get the minimum that works, and broadening one is a logged decision. dependency risk -- pin versions, review what a new dependency pulls in, prefer maintained libraries, and treat the lockfile diff as part of the review.
- 2026-08-31 [Discovered] The scheduled scan promotes the 2026-08-31 LOG note (playbook review) into R4: one new workflow file riding auto.yml's existing daily-cron pattern, invoking the security-review skill; findings land as a report a human reviews (R5, manual) -- the scan finds, humans judge, nothing auto-merges.
- 2026-09-08 [Discovered] Cadence reading pinned (plan rC5): the entry above's "daily-cron pattern" means the MECHANISM borrowed from auto.yml (schedule + workflow_dispatch + pinned claude-code-action + OAuth secret), not the cadence. The scan runs weekly (cron "0 5 * * 1") because a daily full scan multiplies token spend ~7x for a repo whose weekly merge count is small (VISION foundation 3), while the weekly full scan of the fixed surface list stays bounded forever by the <=3000-LOC budget. R4's must ("runs on a cron schedule") is satisfied by any cron.

## Acceptance review

(pending — written by the verifier at /af:done)
