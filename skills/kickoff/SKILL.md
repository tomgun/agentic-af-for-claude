---
name: kickoff
description: Take a product from foundation documents or a from-scratch interview to a sparred product/VISION.md, then exit into the formal loop or the discovery phase through the existing deterministic backends — the elicitation, panel-reframing and exit knowledge behind /af:kickoff
---

# Kickoff — the vision contract

You own the conversation, the recommendation, the VISION prose and one LOG
line; `af init`, `af spec new`, `af backlog idea` and `af backlog queue` own
every other git-visible write; the `critic` and `advocate` agents (F-009's
files, unchanged) own the sparring; the human owns every commit and the exit
choice. Never hand-write a feature file or BACKLOG.md.

## Vision bar — what "good" means (the critic hunts its absence)

- The problem is stated independently of any solution.
- The core mechanic in one paragraph — how the product produces its answer
  and where its data comes from — marked as an assumption while unvalidated;
  it lives under `## What & why`, so the six headings below stay unchanged.
- Named roles, never "users".
- An explicit `## Not now`.
- Every factual claim traces to a foundation document or is marked as an
  assumption — WITH documents, per claim; WITHOUT documents, one
  `(assumptions)` note under `## What & why` covers the whole draft (a
  from-scratch sketch is not a wall of markers).
- `## Success looks like` is observable from outside the team.
- `## How to proceed` names the exit and its reason in one paragraph.

## VISION.md shape

`# Vision`, then `## What & why`, `## Who`, `## Not now`,
`## Success looks like`, `## How to proceed` — a superset of the
`af init --discovery` skeleton's headings, so a later graduation harvest
(`/af:spec --harvest`) reads it unchanged. Written to `product/VISION.md`
only after the human confirms the full draft.

## Interview — dynamic, one question per turn

- With documents: read each in full first, then ask ONLY about gaps in the
  bar — each question names the gap it closes.
- Without documents: open with ONE open-ended question, free text, no
  options — "Tell me everything you have in mind: what it does, for whom, how
  it works, where its answer comes from." Treat the answer as the foundation
  document; from here the gap rule above applies.
- Follow the thread, never the bar's order: choose each next question from
  what the human just said — probe the mechanic they mentioned, challenge a
  claim, ask for the concrete example. The bar is your PRIVATE checklist,
  consulted to notice what is still missing, never read out as a script.
- One question per turn — never two batched. Depth follows the human's
  certainty; do not interrogate a sketch, but a four-word seed is an
  invitation to ask, never to invent the answers yourself.
- Before drafting, reflect the idea back in a few sentences and name the two
  things you would push on; the human confirms or corrects. That reflect-back
  IS the pre-draft sparring — no draft before it.
- Structured options (AskUserQuestion-style checkboxes) follow timing and
  provenance. Free text only until the reflect-back is confirmed: options
  offered before you understand the idea are invented, and invented options
  steer. After the confirmed reflect-back, ask a structured question wherever
  a real list exists — `## Not now` exclusions, success shapes, which open
  questions become Ideas, which leaves to mint — with every option traceable
  to the human's words or a foundation document; your own suggestion may be
  an option only when labelled as yours. Confirm/amend and the exit choice
  are ALWAYS structured questions, never a prose prompt.
- End by showing the FULL draft and asking the structured confirm/amend
  question — a typed "ok" to a prose prompt is not the confirm step. No write
  before "yes".

## Panel reframing — the spawn prompt, verbatim

Spawn `critic` and `advocate` in parallel, fresh context, each with this text
(all paths absolute):
Model: `models.critic` / `models.advocate` in `product/af.json`, absent = the session model — passed on the spawn; a refused model is a stop naming the entry, never a retry without it.

> You are reviewing a PRODUCT VISION draft, not a plan; there is no feature
> file. Inputs, and nothing else: <draft path>, <foundation doc paths>,
> <plugin ANTIPATTERNS path>. Judge the draft against the vision bar below and
> against its source documents (distortion, invention, omission); ANTIPATTERNS
> applies to `## How to proceed` only. End with your verdict line.

followed by the Vision bar section above. The critic's severities and the
advocate's PROTECT SET keep their meaning; the advocate protects the human's
stated intent against the critic rewriting the product. The verdict grammar is
the agents' own — critic `verdict: shippable | shippable-once-fixed | reject`,
advocate `verdict: yes | qualified yes | no` — and BOTH lines must be present
verbatim in the returned text, or the router stops (never an inferred verdict).

Honest label: the first real kickoff is the activation proof that plan-review
agents judge visions usefully. Evidence that the reframed panel misjudges
visions → a dedicated vision-sparring agent, deferred until then (LOG
2026-09-21; the feature's Notes).

## Synthesis + the LOG line

Apply the rule from `skills/planning/SKILL.md` step 4 — accept findings, judge
fixes, preserve intent (a paraphrase; the canonical sentence lives there).
Apply the accepted fixes to the draft, show the human the disposition and the
revised sections, then append ONE line to `product/decisions/LOG.md` (after
init has scaffolded it), composed ONLY from returned reviewer text:

`- <YYYY-MM-DD> [kickoff] vision sparred — accepted: <ids + 3-word gist each>; rejected: <ids + reason>; verdicts: critic <v>, advocate <v>`

## Exit rule — recommend, never decide

Recommend DISCOVERY when at least two of these hold:

- the human cannot name the first three features' acceptance criteria;
- the core mechanic — the bar's one-paragraph item under `## What & why` —
  is unvalidated (game feel, model quality, data source, market);
- the human says "prototype", "explore", "not sure yet";
- the foundation documents are a pitch, not a spec.

Otherwise recommend FORMAL. State the reason in one sentence; the human
chooses — the rule recommends, never decides.

A freshly initialised repo (router step 1's state `formal` or `discovery`)
has no choice to recommend: the init already run names the exit, and the
other exit is refused by `af init` itself. State that as the one reason and
offer that exit and stop.

## `af spec new` payloads — verbatim, never improvised at run time

Both are piped through the real backend by `tests/test_kickoff.py`: keep the
keys, replace the prose values. `af spec new --json -` mints the next id
(init's starter is `F-001`, so the first epic is `F-002`), pins
`status: backlog`, assigns `R1..Rn` positionally (no per-requirement `id`);
`owns` holds exactly code/tests/docs — empty lists are legal while backlog.

EPIC — a parent feature; its children carry its id in `parent:`:

```json
{
  "title": "Outcome the epic delivers",
  "personas": ["role that feels the outcome"],
  "why": "Why this outcome matters to the named roles, traced to a foundation document or marked (assumption). Child features carry this id in parent:; the epic is done when they are.",
  "requirements": [
    {"must": "the epic is complete when every child feature is shipped", "manual": true}
  ],
  "owns": {"code": [], "tests": [], "docs": []}
}
```

LEAF — a child the human can already state acceptance for (2–3 bullets;
`manual: true` unless a real `test` command exists — never a fabricated node):

```json
{
  "title": "First leaf feature",
  "parent": "F-002",
  "personas": ["role that feels the outcome"],
  "why": "The smallest slice of the epic the human can already state acceptance for. Rough is valid; /af:spec F-NNN deepens it later.",
  "requirements": [
    {"must": "observable behaviour one, phrased so a stranger could verify it", "manual": true},
    {"must": "observable behaviour two", "manual": true}
  ],
  "owns": {"code": [], "tests": [], "docs": []}
}
```

## Formal exit content bar

The formal exit runs `af init` FIRST (baseline before any mint), then:

- Epics: 2–5 parent features, outcome-named, the EPIC payload each.
- Leaves: the 2–3 features the human can already state acceptance for, ≤3
  bullets each, the LEAF payload each; `/af:spec F-NNN` deepens later.
- Queue order: the human's order after your proposal, leaves only —
  `af backlog queue` refuses a parent (`not a leaf`) and the starter `F-001`
  stays unqueued.
- Everything else: Ideas via `af backlog idea --tag idea --origin human`. Never a spec for
  what the human cannot yet describe — that is what Ideas are for.

## Discovery exit content bar

The discovery exit runs `af init --discovery`, which keeps the sparred
vision (`skip: product/VISION.md (exists)`), then:

- Open questions verbatim as Ideas: `af backlog idea --tag idea --origin human "<question>"`.
- Each agreed first task as `first task: <task>` via `af backlog idea --tag idea --origin human`; the
  first one is printed back as `next: /af:build "<task>"`.
- `--test` / `--setup` only when the human names them; init's placeholders
  otherwise, relayed verbatim.
