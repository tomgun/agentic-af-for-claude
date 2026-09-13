---
id: "F-020"
title: "Prototype-first lifecycle (discovery phase and graduation)"
status: "in-progress"
parent: null
blocked: null
personas: ["solo developer or small team starting a new product (e.g. a game) as a prototype", "the same team later deciding the product is real and must stop breaking silently"]
platforms: ["cli-tool"]
owns:
  code: ["af_lib/init.py", "af_lib/checks.py", "af_lib/status.py", "af_lib/retro.py", "af_lib/cli.py", "commands/build.md", "commands/init.md", "commands/spec.md", "skills/implementing/SKILL.md", "skills/spec-writing/SKILL.md"]
  tests: ["tests/test_discovery.py"]
  docs: ["docs/adoption.md", "docs/workflow.md", "docs/status.md", "docs/retro.md"]
requirements:
  - id: "R1"
    must: "af init --discovery on a repo with no product/ scaffolds product/VISION.md (rough template), product/decisions/LOG.md, product/BACKLOG.md, product/plans/, a CI workflow that runs only the project's tests, and records the discovery phase in product/af.json; it writes no features/ starter, no baseline.json and no git hooks, and re-running it writes nothing (skip: lines plus the self-verify report)"
    test: "python3 -m pytest tests/test_discovery.py::test_init_discovery_scaffold -q"
  - id: "R2"
    must: "In a discovery-phase repo af check --all --strict exits 0 with zero feature files, and exits 1 naming the offending file when any product/features/*.md exists (graduate first)"
    test: "python3 -m pytest tests/test_discovery.py::test_check_discovery_phase -q"
  - id: "R3"
    must: "af status in a discovery-phase repo reports the phase and the exact graduation command, the counts of proto-plan files in product/plans/, dated decision entries in product/decisions/LOG.md and BACKLOG Ideas, the three most recent proto-plans by date with their slug, WIP (uncommitted) proto-plans, every non-empty line under a proto-plan ## Open heading as an open question for the human, and whether the CI test command is still the placeholder; it never reports backlog/in-progress/shipped counts, queue or PRs as if features existed"
    test: "python3 -m pytest tests/test_discovery.py::test_status_discovery -q"
  - id: "R4"
    must: "/af:build \"<free-text task>\" in a discovery-phase repo runs a fresh implementer with the implementing skill's code-quality and security lenses plus a test-first rule, writes or updates a dated proto-plan product/plans/YYYY-MM-DD-proto-<slug>.md BEFORE any code, runs the verify-fix loop against the tests the task itself wrote, and appends exactly one dated decision line to product/decisions/LOG.md; /af:build F-NNN in a discovery-phase repo refuses with a message naming the graduation command"
    manual: true
  - id: "R5"
    must: "af init --graduate in a discovery-phase repo flips product/af.json to the formal phase, writes product/baseline.json = HEAD (grandfathering the prototype), wires the git hooks, and replaces an init-owned discovery ci.yml with the adopter wall plus the carried-over project-test job (a human-edited ci.yml is left untouched and that same content is staged as ci.yml.new); it is refused with exit 1 and nothing written in a repo that is not in the discovery phase, that has feature files, or whose af CLAUDE.md block is neither the discovery block nor absent"
    test: "python3 -m pytest tests/test_discovery.py::test_init_graduate -q"
  - id: "R6"
    must: "/af:spec --harvest in a freshly graduated repo runs a fresh subagent over the code, product/decisions/LOG.md, the proto-plans and BACKLOG Ideas, and proposes one feature file per observed capability through af spec new --json: every requirement states observed behaviour with a real test command or an honest manual: true, every owns glob names a path that exists, and the human confirms or strikes each proposal before any write"
    manual: true
  - id: "R7"
    must: "The graduation PR lands each harvested feature as shipped with an Acceptance review written by the /af:done verifier against the prototype code, reviewed-sha = that feature's head recorded before its own review+flip commit (one commit per feature); a harvested feature with empty owns.tests carries an unwatched note in its own review"
    manual: true
  - id: "R8"
    must: "af retro lists every shipped feature whose owns.tests is empty under an 'unwatched' heading, so co-change silence after graduation is visible rather than assumed"
    test: "python3 -m pytest tests/test_discovery.py::test_retro_unwatched -q"
---
## Why

Products rarely start as products; they start as a prototype whose design pivots daily. Running the full loop then (spec, critic+advocate panel, verifier) spends tokens formalising things that will be thrown away, and the framework's own vision limits it to long-lived products, so today a prototype gets nothing from af at all: no code-quality or security lenses (they live only in /af:build, which refuses without a feature file), no TDD rule, and no decision trail. The old framework's Discovery profile answered this by relaxing enforcement (advisory gates) and was never dogfooded; its author's last recorded judgment was the opposite: lightness belongs in content (no specs required), never in enforcement (tests still must pass). This feature makes that judgment concrete as a lifecycle phase rather than a settings preset: a repo starts in discovery with three gate-free artifacts (VISION, decision LOG, BACKLOG Ideas) plus dated proto-plans, builds prototype tasks through a spec-less /af:build that still applies every lens and writes tests first, and runs a tests-pass-only CI. A single human decision graduates the repo: brownfield baseline grandfathers the prototype, and a harvest mode of /af:spec turns observed behaviour plus the accumulated LOG and proto-plans into feature files that land shipped with a verifier-written acceptance review, so from that day on spec drift is watched. The logging during discovery is what makes graduation cheap; without it the harvest reverse-engineers intent blind. Budget note: this is F-020, the last feature slot at v1.0.

## Notes / decisions

- 2026-09-13 seeded at /af:spec
- 2026-09-13 blocked question answered at /af:plan: the graduation PR carries every harvested feature, one review+flip commit per feature — a logged exception to one-feature-one-PR (WIP untouched: backlog → shipped never passes in-progress); recorded adopter-side by `af init --graduate` and in this repo's LOG.md at build commit 1.
- 2026-09-13 [Discovered] R7 as specced (reviewed-sha = the graduation base commit) is gate-infeasible: gate._freshness refuses a reviewed-sha at which the feature file is absent, and no harvested file exists at the base; amended to the per-feature head recorded before its flip commit, unwatched as a note in that feature's own review (plan round 1 C2)
- 2026-09-13 [Discovered] R5 as specced (always stage ci.yml.new) left the graduation PR without the gate that licenses its backlog-to-shipped flips, and the bare adopter ci.yml carries no project-test step; amended: an init-owned discovery ci.yml is overwritten with the adopter wall plus the carried project-test job, a human-edited one is staged as .new; three refuse-before-write preconditions (plan rounds 1-2: C1, C13, C14, C15)
- 2026-09-13 [Discovered] R1 'no-op (skip: lines only)' was too strong: a rerun writes nothing but still prints the self-verify report, and the informational test-command run happens only when --test is passed on that invocation (plan round 2 C23)
- 2026-09-13 [Discovered] Retagged platforms: ["cli-tool"] at the human's decision (2026-09-13, after plan approval at 893d139): af is honestly a developer CLI tool, and F-018's R4 checkpoint leg A needs a real /af:plan run against an unseeded platform -- with features at 20/20 no other plan run remains in this repo. Consequence: a JIT research pass writes docs/domain/cli-tool.md and a panel re-plan round (six inputs) re-reads the approved plan against it; the doc and the round land in this branch's plan commit, human-reviewed in F-020's PR. The plan's Commits and protect set are not reopened by the retag itself; only what the panel round finds changes them.
- 2026-09-13 [Discovered] Plan re-reviewed against main dc4abf4 (2026-09-13) after the same-day security-scan fix round changed four files in this feature's owns (checks.py argv test execution, status.py one-line sanitizer, init.py CI template permissions, both hooks). Fresh-context reviewer, twelve findings, five must-edit, all applied in the plan commit that carries this entry: (1) the discovery ci.yml template now declares permissions: contents: read like every other init-written workflow, pinned by R1's test; (3) harvested test: nodes must pass checks._argv (no shell) or become manual: true, and the shell-line protect clause is scoped to the --test CI command; (5) every repo- or gh-derived fragment of the discovery dashboard passes through status._line, with an R3 test case; (7) the Tests section commits to mutation probes and names the break per requirement; (9) LOC base restated 2309 to 2379 and the shrink trigger moved 2700 to 2800 by the human's decision (LOG entry). Recommended edit (8) applied: template comment trimmed to two lines and review IDs kept out of code comments. Note-only: graduation ci.yml inherits the token, discovery af check is inert on the argv rule, no guard-grammar or cron references, feature slot 20 of 20 holds, F-019 now shipped. Ready for /af:build.

## Acceptance review

(pending — written by the verifier at /af:done)
