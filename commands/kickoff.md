---
description: Kick off a product that has no vision yet — read foundation documents or interview from scratch, spar the draft with the fresh-context critic + advocate panel, then exit into the formal loop (af init, epics + first specs via af spec new, af backlog queue) or the discovery phase (af init --discovery, open questions + first tasks as Ideas); the human confirms every write and chooses the exit
---

Route by state, never by workflow position. Arguments: zero or more paths to
foundation documents (pitch, notes, research). The session writes exactly two
things directly — `product/VISION.md` and one appended `product/decisions/LOG.md`
line; every other git-visible write goes through `af init`, `af spec new`,
`af backlog idea` and `af backlog queue`.

1. Preconditions, all state-based (ANTIPATTERNS 10) — any failure → stop and
   say which:
   - inside a git repo (`git rev-parse --git-dir` succeeds);
   - the repo's af state is one of three, read from files: **none** — no
     `product/features/*.md`, no `product/baseline.json`, no `.githooks/`, no
     `<!-- af -->` block in CLAUDE.md, no `product/af.json` (the predicate
     `af init --discovery` refuses on, plus af.json); **formal, freshly
     initialised** — `product/features/` holds exactly `F-001-adopt-af.md`,
     `product/plans/` is absent or holds no files (an empty directory is
     fine), `product/af.json` is absent, and `product/VISION.md` is absent;
     **discovery, freshly initialised** — `product/af.json` carries
     `"phase": "discovery"`, `product/features/` is absent or empty,
     `product/plans/` holds no files (an empty directory is fine), and
     `product/VISION.md` exists. Any other state → stop naming
     `./bin/af status` (a managed repo that is past init's own output is not
     kickoff's);
   - `product/VISION.md`: in state **none** or **formal** it must be absent —
     present → stop: "a vision exists — kickoff is for a product with none;
     evolve it by hand or via /af:spec". In state **discovery** it must be
     init's untouched skeleton, checked from the repo root with
     `python3 -c 'import sys; from af_lib.init import VISION_SKEL; sys.exit(open("product/VISION.md", "rb").read() != VISION_SKEL.encode())'`
     — exit 0 = the skeleton; any non-zero exit, an import error included,
     means not the skeleton → the same stop. The command runs the repo's own
     vendored `af_lib`, which in this state is init's output (the same code
     the pre-commit hook init wired already runs), and it is never run in any
     other state;
   - every argument path exists — a missing one → stop naming it (never guess
     a file).
2. Load the `kickoff` skill and run its interview to a confirmed draft (R2):
   with documents, read each in full and ask ONLY about the gaps in the skill's
   vision bar; without, the skill's dynamic rule — open with free text, follow
   the thread, one question per turn, reflect the idea back before drafting.
   Structured options follow the skill's timing-and-provenance rule: none
   until the reflect-back is confirmed, then wherever a real list exists.
   Show the FULL draft and ask the confirm/amend as a structured question
   (never a prose prompt — a typed "ok" to prose is not the confirm step). NO
   write before "yes".
3. Write the draft to `product/VISION.md` (mkdir `product/`) — the only
   existing file kickoff ever overwrites is the discovery skeleton, and the
   check is re-run immediately before the write: in state discovery the same
   one-liner must exit 0 again, in state none or formal the file must still
   be absent; otherwise stop with step 1's message and write nothing — then spawn the
   `critic` and `advocate` subagents IN PARALLEL (one message, both calls), each
   with fresh context and the skill's "Panel reframing" prompt; inputs named by
   ABSOLUTE path: the draft, each foundation document,
   `"${CLAUDE_PLUGIN_ROOT}"/docs/ANTIPATTERNS.md` — nothing else. Fail-closed:
   BOTH verdict lines — critic `verdict: shippable | shippable-once-fixed |
   reject`, advocate `verdict: yes | qualified yes | no` — must appear verbatim
   in the returned text, or stop and report; never infer a verdict, and a
   reviewer reporting a missing input path is a stop, not a proceed. Synthesize
   under the rule in `skills/planning/SKILL.md` step 4 — accept findings, judge
   fixes, preserve intent (referenced by path, never a third copy). Apply the
   accepted fixes to `product/VISION.md`, then SHOW the human the disposition
   and the revised sections — with step 4's exit question in the SAME message,
   never a separate one (the human must not have to ask whether they are being
   asked something). Max ONE round — a vision is the human's; standing
   disagreement is reported to the human, never a round 2.
   Model: `models.critic` / `models.advocate` in `product/af.json`, absent = the session model — passed on the spawn; a refused model is a stop naming the entry, never a retry without it.
4. Recommend the exit with the skill's exit rule and ONE reason; the human
   chooses through a structured question whose text carries the disposition
   summary: formal / discovery / stop — posted in step 3's disposition message.
   Re-read the files and classify them by step 1's lists again (state is
   derived, never recalled): state `discovery` → the discovery exit is the
   only one offered; state `formal` → the formal exit is the only one
   offered — the recommendation sentence's one reason is then "init already
   ran in this lifecycle", and the structured question carries that exit and
   stop. The other exit is not offered because `af init` itself refuses it
   (`af init --discovery` on an af-managed repo: "already af-managed"; the
   formal `af init` on a discovery-phase repo: "graduate with
   ./bin/af init --graduate"); should init refuse the offered exit anyway,
   relay the refusal verbatim and stop naming `./bin/af status` — never
   switch exits on the fly. (R4, R7)
5. Exit — commands verbatim, output relayed verbatim. Either exit proposes TWO
   commits: A (`kickoff:`) carries the vision + scaffold + LOG line; B
   (`groom:`) carries every BACKLOG.md and feature-file write — BACKLOG.md
   changes ride ONLY `groom:`-prefixed commits (F-010's rule, kept literally
   true). The LOG line is appended AFTER init — both inits scaffold
   `product/decisions/LOG.md`; absent after init → stop, never create it.
   - **Discovery**: `"${CLAUDE_PLUGIN_ROOT}"/bin/af init --discovery`, plus
     `--test CMD` / `--setup CMD` / `--mode M` only when the human named them
     (init's placeholders otherwise, relayed). Expected line:
     `skip: product/VISION.md (exists)` — the sparred vision is kept. Append
     the LOG line; propose commit A `kickoff: vision + discovery scaffold`.
     Then each open question → `./bin/af backlog idea --tag idea --origin human "<question>"`;
     each agreed first task → `./bin/af backlog idea --tag idea --origin human "first task:
     <task>"`; propose commit B `groom: kickoff — open questions, first tasks`;
     print `next: /af:build "<first task>"` as the exact resume command
     (`/af:build` writes the proto-plan itself — never a stub here). In a
     discovery-initialised repo nothing changes here: the draft replaced the
     skeleton in step 3, so init prints the same
     `skip: product/VISION.md (exists)`.
   - **Formal**: `"${CLAUDE_PLUGIN_ROOT}"/bin/af init` FIRST (append `--mode M`
     only if the human named a preset) — it scaffolds LOG/BACKLOG/the starter
     `F-001-adopt-af.md`/hooks/CI/the CLAUDE block and never writes VISION.md.
     On `skip: no HEAD yet` → propose commit A `kickoff: vision + adoption
     scaffold`, then rerun init (the baseline is that commit); when HEAD already
     exists the same commit A carries vision + scaffold + baseline. Then: the
     LOG line; epics via `./bin/af spec new --json -` (the skill's EPIC payload,
     verbatim); leaf features via `./bin/af spec new --json -` (the skill's LEAF
     payload with `parent:` set, 2–3 bullets each — `manual: true` unless a real
     test command exists, never a fabricated node); everything else →
     `./bin/af backlog idea --tag idea --origin human "<text>"`; the order → `./bin/af backlog
     queue <leaf ids in order>` (parents are refused by the writer; the starter
     F-001 stays unqueued — init's adoption feature, the human keeps or retires
     it later); `./bin/af check --fast --changed`; propose commit B `groom:
     kickoff — epics, first specs, initial queue`. Ordering pin: init BEFORE
     `af spec new` — init writes the baseline only while no feature file other
     than its starter exists (VISION.md is irrelevant to that predicate); minting
     first skips the baseline and leaves the adopter under the framework's own
     budgets. In a formal-initialised repo the rerun prints a `skip:` line per
     scaffold step — `skip: starter feature (feature files exist)` and, when
     the baseline was written at init,
     `skip: baseline (product/baseline.json exists)` among them — then its
     self-verify report; relay them. Commit A carries the vision, the LOG line
     and whatever of init's output is still uncommitted; a baseline init
     skipped for want of a HEAD is written by the rerun after commit A exactly
     as the bullet above already says.
6. Nothing is committed without the human's approval — the router proposes,
   the human approves.

Hard lines:
- NEVER hand-write a feature file or BACKLOG.md; the session's only direct
  writes are `product/VISION.md` and one appended LOG.md line.
- Both panel verdict lines verbatim, or stop.
- After any backend write in the formal exit run `./bin/af check --fast
  --changed`; relay findings VERBATIM (discovery has no checks to run).
- If `./bin/af spec` or `./bin/af backlog queue` fails with an
  unknown-subcommand/invalid-choice error, the vendored checker predates this
  feature: STOP and instruct `./bin/af init --upgrade` — never hand-write the
  file instead.
