---
description: Interview an idea into a schema-valid feature file, or evolve an existing F-NNN in place with dated [Discovered] entries — the deterministic `af spec` backend writes everything git-visible
---

Route by argument. The vendored `./bin/af` does every write (in this repo it IS
the source); NEVER hand-write a feature file's frontmatter.

1. Bare `/af:spec` or a free-text idea → interview mode: load the `spec-writing`
   skill and follow it — its lens step presents the effective set
   (`./bin/af spec lenses`: the project defaults every code-owning feature
   gets; the interview asks only for additions and reasoned drops) — ending
   with `./bin/af spec new --json -` on the handoff.
2. `F-NNN`/`NFR-NNN` argument → evolve mode: per finding run
   `./bin/af spec evolve F-NNN --discovered "<one line>"`; requirement rewording
   is your own edit to the same file (see the skill's evolve etiquette).
3. `--harvest` argument → harvest mode (F-020, the graduation PR): one feature
   file per capability the prototype already has, proposed by a fresh subagent
   and gated by the human before any write. Preconditions, all state-based:
   `product/af.json` carries `"phase": "graduating"` (`./bin/af status`
   renders the GRADUATING header), `product/baseline.json` exists, and every
   feature file other than the starter `F-001-adopt-af.md` is `backlog`
   (graduated, nothing shipped yet — a session that minted three proposals
   and died resumes here; nothing is single-shot). Any other state → stop and
   say which. Sequence:
   - Spawn ONE fresh subagent whose ONLY write is
     `product/plans/harvest-<YYYY-MM-DD>.json` — results as a file, committed
     with the PR as evidence. Its inputs: `git ls-files`, `product/VISION.md`,
     `product/decisions/LOG.md`, every `product/plans/*-proto-*.md` and
     its non-struck `## Untested` lines (discovery's declared test gaps),
     `product/BACKLOG.md` (Ideas), the IDs + titles of the feature files
     already present (nothing is re-proposed), and the code the proto-plans'
     `## Touches` name. Its output: a JSON array of `af spec new` handoffs
     (the skill's JSON shape, no `id`), one per observed capability, under the
     skill's harvest content bar, sorted by evidence — each proposal `tested`
     or `untested` as that bar defines them (read off its `test:` nodes, never
     a handoff key).
   - Present each proposal with its tag; the human confirms, edits, or
     strikes it. Per confirmed entry `<i>`:
     `python3 -c 'import json,sys; print(json.dumps(json.load(open(sys.argv[1]))[int(sys.argv[2])]))' product/plans/harvest-<YYYY-MM-DD>.json <i> | ./bin/af spec new --harvest --json -`
     (status pinned `backlog` by the backend). After the last mint
     `./bin/af check --fast --changed`; relay findings VERBATIM.
   - Propose ONE commit — the minted feature files plus the harvest JSON —
     to the human (`spec(harvest): <N> features from the prototype`); nothing
     is committed without approval.
   - Then propose ONE separate `groom:` commit, /af:kickoff's precedent:
     `./bin/af backlog queue <ID> [<ID> ...]` over the untested IDs in ID
     order (the starter stays unqueued), `./bin/af check --fast --changed`,
     `groom(harvest): queue <N> features for hardening`. Next:
     `/af:done --harvest`.

Hard lines:
- NEVER edit BACKLOG.md — queue changes ride only in groom commits.
- After any write run `./bin/af check --fast --changed`; relay findings VERBATIM.
- Unresolved interview questions land in `blocked:` — never in guesses.
- If `./bin/af spec` fails with an unknown-subcommand/invalid-choice error, the
  vendored checker predates F-008: STOP and instruct `af init --upgrade` — never
  hand-write the file instead.
