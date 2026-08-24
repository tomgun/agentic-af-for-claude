# Plan: F-007 — Plugin packaging (Phase 3 opener)

Feature: `product/features/F-007-plugin-packaging.md` (R1–R6, evolved 2026-08-24 at
/af:spec against a platform-mechanics report — see the feature's Notes).
Founding context: Phase 3 of the founding plan. F-007 ships the CONTAINER — the
installable plugin structure, adoption wiring, and dogfooding — while F-008..F-014
populate it with their own commands/agents/skills. The full "8 commands, 3 agents"
complement is the Phase-3 exit proof, not this feature's.

## Goal

The repo becomes an installable Claude Code plugin named `af` with zero external
infrastructure: a self-referencing marketplace manifest makes
`/plugin marketplace add tomgun/agentic-af-for-claude` + `/plugin install af@agentic-af`
the whole install. Adopting repos get the plugin reference written by `af init`
(the F-005 deferral lands), involvement-mode presets are recorded for F-013 to
consume, and THIS repo dogfoods its own plugin — including moving the 2 Claude
hooks to a single registration point so nothing fires twice.

## Scope (= F-007 requirements)

R1 self-referencing manifests, structurally valid + cross-consistent ·
R2 bundle discovered from the tree, counted within CI budgets (at ship: /af:init
+ 2 hooks) · R3 near-zero /context overhead (manual) · R4 teammate onboarding =
registered intent + one confirmation, honestly stated (manual) · R5 af init writes
the plugin reference + records --mode preset · R6 dogfood with single-place hook
registration and a truthful wiring probe.

NOT in scope: the loop commands/agents/skills (F-008..F-014 own those files);
external/public marketplace (deferred; re-entry named in BACKLOG Ideas via PyPI
line's sibling — recorded in docs/plugin.md); mode CONSUMPTION (F-013 reads the
preset; nothing here branches on it); any third hook.

## Design

### Platform facts this plan stands on (claude-code-guide report, 2026-08-24)

1. No direct `claude plugin install <repo>` exists — a repo installs only as a
   marketplace (self-referencing `marketplace.json` with `"source": "./"`).
2. Checked-in `.claude/settings.json` supports `extraKnownMarketplaces` (marketplace
   auto-registers on trust) and `enabledPlugins` (`"af@agentic-af": true`) — but the
   platform does NOT silently auto-install; it surfaces a one-step install.
3. Plugin hooks: `hooks/hooks.json` at plugin root is auto-consumed; schema equals
   settings.json's `"hooks"` object; scripts address their own files via
   `${CLAUDE_PLUGIN_ROOT}`. Plugin hooks fire ALONGSIDE settings.json hooks — same
   hook declared in both places = twice.
4. Local-path marketplace (`"source": "./"`) loads the working copy;
   `/reload-plugins` picks up edits. Commands are namespaced `/af:<name>`.

### Artifacts

- **`.claude-plugin/plugin.json`** (F-007): `{name: "af", version: "0.1.0",
  description, author, hooks: "./hooks/hooks.json"}` — hooks path EXPLICIT, never
  relying on default-location magic (a moved file must break loudly, not silently
  deregister).
- **`.claude-plugin/marketplace.json`** (F-007): self-referencing —
  `{name: "agentic-af", owner, plugins: [{name: "af", source: "./", description}]}`.
- **`commands/init.md`** (F-007): /af:init, a thin router (~15 lines): run
  `"${CLAUDE_PLUGIN_ROOT}"/bin/af init` in the adopting repo, relay the self-verify
  verdict verbatim, then the two next steps (commit the scaffold; rerun init for the
  baseline when pre-adoption). The ONLY command shipped here — its backend (F-005)
  exists; every other command's backend is owned by a later feature (dead-reference
  rule).
- **`hooks/hooks.json`** (F-006-owned, co-change): script paths switch
  `"$CLAUDE_PROJECT_DIR"/hooks/…` → `"${CLAUDE_PLUGIN_ROOT}"/hooks/…` — this file is
  consumed by the PLUGIN loader from the plugin root. The scripts themselves stay
  project-dir-oriented (they already resolve the ADOPTING repo via
  $CLAUDE_PROJECT_DIR / git toplevel and run its vendored `./bin/af`), so the same
  pair serves this repo and every adopter; pre-init adopting repos get the
  documented one-line fail-soft context, not a crash.
- **`.claude/settings.json`** (dogfood, R6): DELETE the `"hooks"` block; ADD
  `extraKnownMarketplaces: {"agentic-af": {"source": "./"}}` and
  `enabledPlugins: {"af@agentic-af": true}`. Single registration point = the plugin.
  HUMAN CHECKPOINT (R6 manual): next session start in this repo must show the
  dashboard injection and the guard must still deny `git commit --no-verify` — if
  the local-path plugin does not actually load hooks, the NAMED FALLBACK is:
  restore the settings.json hooks block, drop the `enabledPlugins` self-reference,
  revert status.py's probe leg 3 AND test_plugin.py's R6 assertions AND the
  docs/hooks.md + docs/status.md registration wording in the SAME commit (a fallback
  that leaves CI red gets improvised under pressure — C6), LOG entry, R6 reworded to
  settings-registration with plugin hooks.json reserved for adopters (accepting
  double-registration risk only for maintainers who also install the plugin —
  documented).
- **`af_lib/init.py`** (F-005-owned, co-change): new idempotent step
  `_plugin_ref(root)` — read-merge-write `.claude/settings.json` at ENTRY level,
  not top-level key level (C3): ensure `extraKnownMarketplaces["agentic-af"]`
  (github source: `{"source": "github", "repo": "tomgun/agentic-af-for-claude"}`)
  and `enabledPlugins["af@agentic-af"] = true` individually, preserving sibling
  entries of both maps; the specific entry present → `skip:` per entry;
  `"af@agentic-af": false` is an explicit user disable — respected with a loud
  `skip: … (explicitly disabled — not re-enabling)`; file unparseable OR parses to
  a non-object → loud `skip: … (fix by hand)`, NEVER overwrite; file absent →
  create.
  `--mode <tech-lead|visionary|autonomous>` (argparse choices): merge
  `{"mode": …}` into `product/af.json` same read-merge-write discipline; flag
  omitted → nothing written (absent mode = tech-lead, documented — no new files by
  default). self_verify gains one probe: settings.json parses and carries the
  SPECIFIC `enabledPlugins["af@agentic-af"]` entry set true (C3 — a green
  self-verify over a merely-present map key would be silent non-install;
  existence-level still, activation stays R4's manual truth).
- **`af_lib/gate.py`** (F-003-owned, co-change): af.json allowed keys widen to
  `{"wip_limit", "mode"}` (both optional; `mode` must be one of the three presets,
  else finding). Nothing consumes mode yet — validation only, so a typo is caught
  the day it's written, not the day F-013 reads it.
- **`af_lib/status.py`** (F-004-owned, co-change): the hooks probe's third leg
  changes — settings.json must ENABLE the plugin (`enabledPlugins["af@agentic-af"]`
  true) instead of registering the script commands; leg 1 (hooksPath) stays; leg 2
  (hooks.json parses) becomes CONDITIONAL on the file existing (C4 — adopting
  repos never vendor hooks/; their hooks ship inside the installed plugin, so for
  them the file's absence is the correct state, while in this repo an existing-but-
  corrupt hooks.json still flips the probe). Probe remains existence-level and
  reports-only; docs/status.md states BOTH honest limits: it proves registration
  intent, not that the plugin loader ran (R6's manual check), and after the move
  "wired" is a knowingly weaker claim than the old settings block (enabledPlugins
  needs one install confirmation; bare trust no longer arms the hooks — C5,
  accepted and recorded in the feature Notes rather than resolved silently).
- **`tests/test_plugin.py`** (F-007): R1 — both manifests parse; plugin name ==
  enabledPlugins/marketplace references; every path plugin.json names exists;
  marketplace source is `./`. R2 — NO hand-rolled census mirroring the counter
  (C10): call `check_budgets(REPO) == []` and assert only the deltas it doesn't
  cover — /af:init present, manifest cross-consistency, agents CENSUS-reported
  with no cap asserted (C7: no agents budget exists in CI; inventing one in a test
  would be theater — cap question re-enters with F-009/F-011). R5 — tmp-repo af
  init: entry-level merge semantics per C3 (specific entries written, siblings
  preserved, explicit-false respected, unparseable/non-object untouched, rerun
  idempotent); --mode writes af.json, invalid mode rejected by argparse. R5's
  behavioral cases live HERE ONLY (A2): test_init.py gains solely the new
  self_verify probe assertion, test_gate.py alone asserts the widened
  {"wip_limit","mode"} schema. R6 — settings.json has NO hooks block; hooks.json
  declares exactly the 2 scripts via ${CLAUDE_PLUGIN_ROOT}; enabledPlugins
  self-reference present.
- **`docs/plugin.md`** (F-007): install (two commands), what the bundle contains
  now vs what F-008..F-014 add, teammate-onboarding truth (R4 wording), dogfood +
  /reload-plugins, mode presets table (ADR-002 spectrum) and that F-013 consumes
  them, /context expectation and the audit command (`/plugin details af`).
- **Doc/co-change ripples**: docs/hooks.md (registration moved to plugin),
  docs/adoption.md (init step list + settings reference), docs/status.md (probe
  legs + honest limits), **docs/gates.md** (C1 — F-003's owns.docs; its "exactly
  {wip_limit}" schema sentence goes stale with the widening, so the gate's own
  co_change check would rightly block this PR without it), docs/checks.md if
  budget text names counts, CLAUDE.md one-line tweak ("Until the plugin exists
  (Phase 3)" → "Until the loop commands ship (F-008+)") — NFR-001 docs-side, no
  gate trigger. Existing tests are REWRITTEN to the new shape, not added-beside
  (C8): test_hooks.py's mirror-pair assertion (test_exactly_two_hooks) flips to
  the R6 single-registration direction, and test_status.py's SETTINGS_BOTH-style
  fixtures become enabledPlugins-shaped; test_init.py / test_gate.py gain only
  their A2-assigned single cases.

## Delivery shape

One PR, 4 commits, each within the 5–10-file batch rule (A4):
1. plan + evolved spec (this file, feature file);
2. feat: the plugin surface — manifests, commands/init.md, hooks.json path switch,
   settings.json dogfood rewrite, test_plugin.py + test_hooks.py rewrite,
   docs/plugin.md + docs/hooks.md; status flips to in-progress here (first
   owned-code commit, per gate);
3. feat: the co-change ring — init.py (_plugin_ref, --mode, self_verify probe),
   gate.py widening, status.py probe legs, test_init.py/test_gate.py/
   test_status.py single cases, docs/adoption.md + docs/gates.md + docs/status.md
   + CLAUDE.md line;
4. chore: acceptance review + shipped flip.

ORDERING GATE (C2 — the founding inert-hooks failure is not repeated): between
commit 3 and commit 4 sits the R6 ACTIVATION CHECKPOINT — a fresh Claude session
in this repo on the branch must (a) show the dashboard injected by the
PLUGIN-registered SessionStart and (b) still deny `git commit --no-verify`; plus
C9's probe — run `/af:init` once in a scratch repo and confirm
`${CLAUDE_PLUGIN_ROOT}/bin/af` resolves from a command file (attested for hooks,
only assumed for commands). The verifier pass and any `verdict: match` come AFTER
these pass; if they fail, the named fallback executes on the branch, never as
post-merge cleanup. This checkpoint needs the human (only they can start the
fresh session) — the session pauses and asks rather than proceeding.

~150 new custom LOC (manifests/markdown excluded from the counter) — headroom
under the 3000 cap.

## What this deletes / defers

- DELETES the `.claude/settings.json` hooks block (registration moves to the
  plugin — single source; the F-006 mirror-pair test is REPLACED by R6's
  single-registration test, asserted from the other direction).
- DEFERS (tracked): full command/agent/skill complement → F-008..F-014; mode
  consumption → F-013; public marketplace + plugin versioning discipline →
  BACKLOG Ideas (PyPI line's re-entry sibling).
- Leaves ZERO dead references: no command file ships whose backend doesn't exist.

## Risks

1. **Local-path plugin load is the linchpin** (existence ≠ activation): R6 manual
   checkpoint next session + named fallback above; CI walls hold either way.
2. **Platform schema drift** (settings keys are Claude-owned): tests pin only OUR
   keys' presence/shape, never the platform's full schema.
3. **GitHub-source installs copy the whole repo as the plugin** (product/, tests/
   ride along): accepted for v1, noted in docs/plugin.md; slimming source is a
   marketplace-entry concern for the deferred public marketplace.
4. **commands/ layout marked legacy in platform docs** (skills preferred): v1 keeps
   the founding-plan layout (still supported); watch item in the feature file,
   revisit at /af:retro.

## Verification

- `python3 -m pytest tests/ -q` green; `./bin/af check --all --strict` green.
- R1/R2/R5/R6 via tests above; R3 (/context) and R4 (clone+trust) manual at
  /af:done, outcomes recorded in the Acceptance review.
- The R6 activation checkpoint + C9 command-variable probe run BEFORE the
  verifier pass (see Delivery shape ordering gate) — dashboard injected via the
  plugin-registered hook, guard still denies, `/af:init` resolves its vendored
  path from a real command invocation. Greenfield/brownfield adoption proofs
  remain the Phase-3 exit (founding plan), not gated on this PR.

## Review

Round 1, 2026-08-24 — critic (C1–C10, verdict: shippable once C1/C2 fixed) ∥
advocate (A1–A8, verdict: qualified yes; load-bearing set protected). Synthesis
rule applied: findings accepted, fixes judged, intent preserved. No round 2 —
findings converged, none contested.

| # | Finding (severity) | Disposition |
|---|---|---|
| C1 | F-003 co-change missing docs/gates.md — PR would fail its own gate (blocking) | ACCEPTED, fix as proposed: docs/gates.md added to the co-change ring (its schema sentence changes anyway; a waiver would be a lie) |
| C2 | Sole activation proof scheduled after the ship decision — founding inert-hooks failure (blocking) | ACCEPTED, fix as proposed: R6 activation checkpoint + C9 probe pinned BETWEEN commit 3 and the acceptance commit; human starts the fresh session; fallback executes on-branch |
| C3 | settings merge underspecified at entry level → silent non-install with green self-verify (should-fix) | ACCEPTED, fix as proposed: entry-level merge, explicit-false respected, non-object handled, self_verify probes the specific entry |
| C4 | Probe leg 2 makes adopters read "not wired" forever (should-fix) | ACCEPTED, fix as proposed: leg 2 conditional on hooks.json existing (absence is the correct adopter state); stated in docs/status.md |
| C5 | "wired" weakens from fires-on-trust to intent-recorded (should-fix) | ACCEPTED as a finding; fix JUDGED: wording kept, weaker claim accepted EXPLICITLY — recorded in feature Notes + docs/status.md honest limits; actual firing proven by the C2 checkpoint. Renaming the line would churn F-004's surface for no enforcement gain |
| C6 | Fallback revert set incomplete — would leave CI red (should-fix) | ACCEPTED, fix as proposed: full revert set enumerated (probe leg, R6 tests, doc wording) in the same commit |
| C7 | R2 asserts an agents budget that doesn't exist (should-fix) | ACCEPTED, fix JUDGED: census-reported only, NO cap invented and NO F-002 co-change added (cap re-enters when agent files land, F-009/F-011); R2 spec text reworded |
| C8 | "Gain co-change cases" understates required rewrites (note) | ACCEPTED: mirror-pair test and status fixtures rewritten to the new shape, not added-beside |
| C9 | ${CLAUDE_PLUGIN_ROOT} attested for hooks, assumed for commands (note) | ACCEPTED, fix as proposed: scratch-repo /af:init run added to the pre-acceptance checkpoint |
| C10 | Hand-rolled census would mirror check_budgets (note) | ACCEPTED, fix as proposed: R2 test calls check_budgets and asserts only deltas |
| A1 | gate.py mode-validation is load-bearing (note) | CONFIRMED, kept (C7's disposition narrows nothing here — af.json widening is forced by R5) |
| A2 | R5 tested in 2.5 places (should-fix) | ACCEPTED, fix as proposed: behavioral cases in test_plugin.py only; test_init.py = probe assertion only; test_gate.py = schema only |
| A3 | self_verify probe is the pull-check pairing, keep (note) | CONFIRMED, kept (sharpened to entry-level by C3) |
| A4 | Commit 2 would hit 18–19 files (should-fix) | ACCEPTED, fix as proposed: split into commits 2+3, each within batch limits |
| A5 | Doc ripples + CLAUDE.md tweak all load-bearing (note) | CONFIRMED, kept |
| A6 | R2 rescope faithful; Phase-3 exit tracked in real artifacts (note) | CONFIRMED |
| A7 | R4 rewording is a strengthening (note) | CONFIRMED |
| A8 | Named fallback is proper escalation (note) | CONFIRMED (completed per C6) |

Every accepted fix names what it replaces or defers; net additions beyond the
original draft: one doc file in an existing co-change ring (C1) and an ordering
constraint (C2) — no new mechanisms, no budget movement.
