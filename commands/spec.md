---
description: Interview an idea into a schema-valid feature file, or evolve an existing F-NNN in place with dated [Discovered] entries — the deterministic `af spec` backend writes everything git-visible
---

Route by argument. The vendored `./bin/af` does every write (in this repo it IS
the source); NEVER hand-write a feature file's frontmatter.

1. Bare `/af:spec` or a free-text idea → interview mode: load the `spec-writing`
   skill and follow it, ending with `./bin/af spec new --json -` on the handoff.
2. `F-NNN`/`NFR-NNN` argument → evolve mode: per finding run
   `./bin/af spec evolve F-NNN --discovered "<one line>"`; requirement rewording
   is your own edit to the same file (see the skill's evolve etiquette).

Hard lines:
- NEVER edit BACKLOG.md — queue changes ride only in groom commits.
- After any write run `./bin/af check --fast --changed`; relay findings VERBATIM.
- Unresolved interview questions land in `blocked:` — never in guesses.
- If `./bin/af spec` fails with an unknown-subcommand/invalid-choice error, the
  vendored checker predates F-008: STOP and instruct `af init --upgrade` — never
  hand-write the file instead.
