---
id: "F-020"
title: "Prototype-first lifecycle (discovery phase and graduation)"
status: "backlog"
parent: null
blocked: "Graduation PR lands N harvested features as shipped in one range: is that an accepted, logged exception to 'one feature = one PR' and to the WIP limit inside the graduation range, or must graduation be one PR per harvested feature? Decide at /af:plan with the human."
personas: ["solo developer or small team starting a new product (e.g. a game) as a prototype", "the same team later deciding the product is real and must stop breaking silently"]
owns:
  code: ["af_lib/init.py", "af_lib/checks.py", "af_lib/status.py", "af_lib/retro.py", "af_lib/cli.py", "commands/build.md", "commands/init.md", "commands/spec.md", "skills/implementing/SKILL.md", "skills/spec-writing/SKILL.md"]
  tests: ["tests/test_discovery.py"]
  docs: ["docs/adoption.md", "docs/workflow.md", "docs/status.md", "docs/retro.md"]
requirements:
  - id: "R1"
    must: "af init --discovery on a repo with no product/ scaffolds product/VISION.md (rough template), product/decisions/LOG.md, product/BACKLOG.md, product/plans/, a CI workflow that runs only the project's tests, and records the discovery phase in product/af.json; it writes no features/ starter, no baseline.json and no git hooks, and re-running it is a no-op (skip: lines only)"
    test: "python3 -m pytest tests/test_discovery.py::test_init_discovery_scaffold -q"
  - id: "R2"
    must: "In a discovery-phase repo af check --all --strict exits 0 with zero feature files, and exits 1 naming the offending file when any product/features/*.md exists (graduate first)"
    test: "python3 -m pytest tests/test_discovery.py::test_check_discovery_phase -q"
  - id: "R3"
    must: "af status in a discovery-phase repo reports the phase, the count of proto-plan files in product/plans/, the count of dated decision entries in product/decisions/LOG.md, and the exact graduation command; it never reports backlog/in-progress/shipped counts as if features existed"
    test: "python3 -m pytest tests/test_discovery.py::test_status_discovery -q"
  - id: "R4"
    must: "/af:build \"<free-text task>\" in a discovery-phase repo runs a fresh implementer with the implementing skill's code-quality and security lenses plus a test-first rule, writes or updates a dated proto-plan product/plans/YYYY-MM-DD-proto-<slug>.md BEFORE any code, runs the verify-fix loop against the tests the task itself wrote, and appends exactly one dated decision line to product/decisions/LOG.md; /af:build F-NNN in a discovery-phase repo refuses with a message naming the graduation command"
    manual: true
  - id: "R5"
    must: "af init --graduate in a discovery-phase repo flips product/af.json to the formal phase, writes product/baseline.json = HEAD (grandfathering the prototype), wires the git hooks, and stages the full adopter CI as .github/workflows/ci.yml.new when a discovery ci.yml already exists; it is refused with exit 1 in a repo that is not in the discovery phase"
    test: "python3 -m pytest tests/test_discovery.py::test_init_graduate -q"
  - id: "R6"
    must: "/af:spec --harvest in a freshly graduated repo runs a fresh subagent over the code, product/decisions/LOG.md, the proto-plans and BACKLOG Ideas, and proposes one feature file per observed capability through af spec new --json: every requirement states observed behaviour with a real test command or an honest manual: true, every owns glob names a path that exists, and the human confirms or strikes each proposal before any write"
    manual: true
  - id: "R7"
    must: "The graduation PR lands each harvested feature as shipped with an Acceptance review written by the /af:done verifier against the prototype code and reviewed-sha = the graduation base commit; a harvested feature with empty owns.tests is listed by ID as unwatched in that review"
    manual: true
  - id: "R8"
    must: "af retro lists every shipped feature whose owns.tests is empty under an 'unwatched' heading, so co-change silence after graduation is visible rather than assumed"
    test: "python3 -m pytest tests/test_discovery.py::test_retro_unwatched -q"
---
## Why

Products rarely start as products; they start as a prototype whose design pivots daily. Running the full loop then (spec, critic+advocate panel, verifier) spends tokens formalising things that will be thrown away, and the framework's own vision limits it to long-lived products, so today a prototype gets nothing from af at all: no code-quality or security lenses (they live only in /af:build, which refuses without a feature file), no TDD rule, and no decision trail. The old framework's Discovery profile answered this by relaxing enforcement (advisory gates) and was never dogfooded; its author's last recorded judgment was the opposite: lightness belongs in content (no specs required), never in enforcement (tests still must pass). This feature makes that judgment concrete as a lifecycle phase rather than a settings preset: a repo starts in discovery with three gate-free artifacts (VISION, decision LOG, BACKLOG Ideas) plus dated proto-plans, builds prototype tasks through a spec-less /af:build that still applies every lens and writes tests first, and runs a tests-pass-only CI. A single human decision graduates the repo: brownfield baseline grandfathers the prototype, and a harvest mode of /af:spec turns observed behaviour plus the accumulated LOG and proto-plans into feature files that land shipped with a verifier-written acceptance review, so from that day on spec drift is watched. The logging during discovery is what makes graduation cheap; without it the harvest reverse-engineers intent blind. Budget note: this is F-020, the last feature slot at v1.0.

## Notes / decisions

- 2026-09-13 seeded at /af:spec

## Acceptance review

(pending — written by the verifier at /af:done)
