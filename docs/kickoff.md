---
summary: "/af:kickoff (F-021), the product front door — foundation documents or a from-scratch interview to a sparred product/VISION.md, then the formal exit (af init, epics + first specs via af spec new, an ordered Queue via af backlog queue) or the discovery exit (af init --discovery, open questions + first tasks as Ideas); who writes what, the two-commit shape per exit, the honest enforcement split"
---

# Kickoff — from nothing to a sparred vision and a chosen lifecycle

The loop starts at `/af:spec` — one feature at a time — but `product/VISION.md`
is a required input of the `/af:plan` panel, and a repo that has none writes
it by hand or not at all. `/af:kickoff` is the step before the loop: it forms
the vision from whatever foundation documents exist (pitch, notes, research),
interviews only the gaps, has the draft sparred by the same fresh-context
critic + advocate panel `/af:plan` uses, and then exits the repo into one of
the two lifecycles that already exist — the formal loop or the discovery
phase ([adoption](adoption.md), "Prototype first"). It recommends the exit
with one stated reason; the human chooses. Re-kickoff of a product that
already has a vision is out of scope: the command refuses when
`product/VISION.md` carries anything but init's untouched discovery skeleton.

## Which command comes first

Which command comes first: a new product with no vision runs `/af:kickoff`
first (it runs `af init` at its exit); an existing codebase runs `/af:init`.
Kickoff after `/af:init` is the supported order too: a freshly initialised
repo is accepted and the init already run fixes the exit (preconditions
below).

## Preconditions — state, never workflow position

| Condition | Refusal |
|---|---|
| not inside a git repo | stop |
| `product/VISION.md` exists and is not init's untouched discovery skeleton (byte-equal to `af_lib.init.VISION_SKEL`; checked only in the discovery shape) | "a vision exists — kickoff is for a product with none; evolve it by hand or via /af:spec" |
| af-managed beyond init's own output (the closed fact lists are commands/kickoff.md step 1) | stop naming `./bin/af status` |
| freshly initialised by `/af:init`, in either lifecycle — shapes defined in commands/kickoff.md step 1 | accepted — the init already run fixes the exit; the other is not offered (init refuses it) |
| an argument path does not exist | stop naming it — never guess a file |

## Inputs and the draft

| You type | Interview | Then |
|---|---|---|
| `/af:kickoff` | dynamic: one open-ended "tell me everything you have in mind" (free text, no options) whose answer is treated as the foundation document, then only the gaps — each next question follows what was just said (probe the mechanic, challenge a claim, ask for the example), one question per turn, the skill's vision bar a private checklist never read out as a script; a from-scratch sketch carries one `(assumptions)` note under `## What & why`, not a marker per claim | the idea is reflected back in a few sentences with the two things the session would push on → the human confirms or corrects → the full draft is shown → the human confirms or amends → nothing is written before "yes" |
| `/af:kickoff pitch.md notes/*.md` | each document read in full, then ONLY the gaps in the bar — every question names the gap it closes; each factual claim traces to a document or is marked an assumption | same |

Structured options (checkbox questions) follow a timing-and-provenance rule:
none until the reflect-back is confirmed — before that the session knows too
little and would invent the options, and invented options steer; after it,
wherever a real list exists (`## Not now` exclusions, success shapes, which
open questions become Ideas, which leaves to mint), every option traceable to
the human's words or a foundation document, a session suggestion labelled as
the session's. Confirm/amend and the exit choice are always structured
questions, never prose prompts. The bar asks for
the core mechanic in one paragraph — how the product produces its answer and
where its data comes from — under `## What & why`, marked as an assumption
while unvalidated; the exit rule's "core mechanic is unvalidated" test reads
that paragraph.

The draft has a pinned shape — `# Vision`, `## What & why`, `## Who`,
`## Not now`, `## Success looks like`, `## How to proceed` — a superset of the
`af init --discovery` skeleton, so a later graduation harvest reads it
unchanged. No VISION schema or validator exists: prose stays prose.

## The panel — reused, reframed, one round

The `critic` and `advocate` agents (F-009's files, unchanged) are spawned in
parallel, fresh context, with a prompt that tells them they are reviewing a
PRODUCT VISION, not a plan: inputs are the draft, the foundation documents and
the plugin's own `docs/ANTIPATTERNS.md` (applied to `## How to proceed` only),
named by absolute path. Their own verdict grammars hold — `verdict: shippable |
shippable-once-fixed | reject` and `verdict: yes | qualified yes | no` — and
BOTH lines must come back verbatim or the session stops: never an inferred
verdict, and a reviewer reporting a missing input path is a stop, not a
proceed. Synthesis follows the planning skill's rule by reference (accept
findings, judge fixes, preserve intent — the canonical sentence lives in
`skills/planning/SKILL.md`, never copied); accepted fixes are applied to the
vision and the human sees the disposition and the revised sections in the
SAME message as the exit question — never a question posted on its own after
a table. One round only — a vision is the human's; standing
disagreement is reported, never a round 2. The record is one LOG line
composed only from returned reviewer text:
`- <date> [kickoff] vision sparred — accepted: …; rejected: …; verdicts: critic <v>, advocate <v>`.

Reusing the plan-review panel is a named tactical tradeoff: a dedicated
vision-sparring agent is the strategic shape, deferred until first-use
evidence says the reframed panel misjudges visions (LOG 2026-09-21).

## The exit rule and the two exits

Discovery is recommended when at least two hold: the human cannot name the
first three features' acceptance criteria; the core mechanic — the bar's
one-paragraph item under `## What & why` — is unvalidated (game feel, model
quality, data source, market); the human says "prototype", "explore",
"not sure yet"; the documents are a pitch, not a spec. Otherwise formal. The
rule recommends with one sentence of reason; the human decides through a
structured question that carries the panel disposition (formal / discovery /
stop).

| Exit | Commands, in order | Ends with |
|---|---|---|
| **discovery** | `"${CLAUDE_PLUGIN_ROOT}"/bin/af init --discovery` (+ `--test CMD` / `--setup CMD` / `--mode M` only when the human named them) — prints `skip: product/VISION.md (exists)`, keeping the sparred vision (in a discovery-initialised repo too: the draft replaced the skeleton) → LOG line → commit A → `./bin/af backlog idea --tag idea --origin human "<open question>"` per question and `./bin/af backlog idea --tag idea --origin human "first task: <task>"` per agreed first task → commit B | `next: /af:build "<first task>"` — `/af:build` writes the proto-plan itself; a committed stub would count as a landed task (the feature's 2026-09-14 [Discovered] entry) |
| **formal** | `"${CLAUDE_PLUGIN_ROOT}"/bin/af init` FIRST (`skip: no HEAD yet` → commit A, rerun; the baseline is that commit; in a formal-initialised repo the rerun prints a `skip:` line per scaffold step, then its self-verify report) → LOG line → epics via `./bin/af spec new --json -` (the skill's EPIC payload) → the 2–3 clearest leaf features via the LEAF payload with `parent:` set, 2–3 bullets each → the rest via `./bin/af backlog idea --tag idea --origin human` → `./bin/af backlog queue <leaf ids in order>` → `./bin/af check --fast --changed` → commit B | an ordered `## Queue` of leaves; `/af:spec F-NNN` deepens each rough spec later |

Init before `af spec new` is load-bearing, not stylistic: `af init` writes
`product/baseline.json` only while no feature file other than its own starter
exists — VISION.md is irrelevant to that predicate, which
`test_init_after_vision_keeps_baseline` pins against drift. Minting first
would skip the baseline and leave the adopter under the framework's own
budgets.

## What gets written, by whom

| Writer | Writes |
|---|---|
| the session | `product/VISION.md` (after "yes", revised after the panel) and exactly one appended `product/decisions/LOG.md` line — appended AFTER init, which scaffolds LOG.md in both exits; absent afterwards → stop, never create it |
| `af init` / `af init --discovery` | LOG.md, BACKLOG.md (`## Queue`, `## Ideas`), `product/plans/`, CI, the CLAUDE.md block, the plugin reference, vendoring; formal adds the starter `F-001-adopt-af.md`, the hooks and the baseline — see [adoption](adoption.md) |
| `af spec new --json -` | every feature file — epics (one `manual: true` requirement, "the epic is complete when every child feature is shipped") and leaves; never hand-written |
| `af backlog idea` / `af backlog queue` | every BACKLOG.md line — the Ideas intake and the ordered Queue ([backlog](backlog.md)) |
| the human | every commit, and the exit |

The starter `F-001-adopt-af.md` is init's adoption feature: kickoff neither
queues, edits nor deletes it — the human keeps or retires it later.

## Two commits per exit — and why the second is `groom:`

F-010's rule is that BACKLOG.md changes ride only `groom:`-prefixed commits,
never a feature PR. Kickoff keeps that literally true instead of carving an
exception: commit A (`kickoff: vision + discovery scaffold` or `kickoff:
vision + adoption scaffold`) carries the vision, the scaffold and the LOG
line; commit B (`groom: kickoff — open questions, first tasks` or `groom:
kickoff — epics, first specs, initial queue`) carries every BACKLOG.md and
feature-file write. Both are proposed; nothing is committed without the
human's approval. `/af:groom` remains the flow for every later change.

## The honest enforcement split

Same shape as the other commands ([workflow](workflow.md)):

- **Backend (pytest-asserted)**: `af backlog queue` byte-for-byte — exact
  order, titles from the feature files, every refusal with the file untouched,
  the rerun no-op, CRLF preserved; the skill's two `af spec new` payloads piped
  verbatim through the real backend; every `af` invocation the router issues
  parsed through the real argparse tree; init after a committed VISION.md
  still writes the baseline.
- **Tripwires (pytest-asserted TEXT)**: the router and skill exist, name the
  agents and both exits, order write-before-spawn and init-before-mint, carry
  the VISION headings and the `[kickoff]` LOG grammar, the dynamic interview
  rule (free-text opener, one question per turn, reflect-back before the
  draft, the core-mechanic bar item), the options timing rule (none until
  the reflect-back is confirmed; confirm/amend never a prose prompt) and the
  exit question riding the disposition message; budgets as deltas (commands
  ≤12, skills ≤8). `test_fresh_init_precondition` pins the freshly-initialised
  shapes and the exit each fixes, runs the router's skeleton one-liner against
  init's real output and hostile edits, and asserts every init fact the route
  relies on; `test_entry_point_docs` pins the entry-point sentence in
  README.md, docs/adoption.md and this file.
- **Firing (activation checkpoint, human-run)**: two scratch repos — a
  from-scratch discovery exit, and a two-document formal exit from zero
  commits — with named failure signatures: VISION written before "yes", a
  hand-edited BACKLOG.md or feature file, a LOG line without subagent
  evidence, a reviewer reporting a missing input, init after `spec new`, a
  BACKLOG.md change outside a `groom:` commit.
- **Content truth (verifier + human merge)**: whether the vision is right,
  whether the panel judged it usefully, whether the exit was the right call.
  Nothing here claims otherwise.
