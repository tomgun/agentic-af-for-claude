---
description: Adopt Agentic AF in this repo — scaffold product/, wire the gates, vendor the checker, self-verify activation; --discovery starts a prototype phase (no specs; tests CI plus a trace wall in a pre-commit hook and CI), --graduate leaves it
---

Run the framework's one-command adoption from the installed plugin and relay its
verdict honestly. The checker is vendored INTO this repo so gates run with no
network and no package manager. Contract: `"${CLAUDE_PLUGIN_ROOT}"/docs/adoption.md`.

Route by the human's words — the phase is read from `product/af.json`, never
guessed; no init path prompts or takes `--yes`/`--force`/`--dry-run`:

- Formal adoption (default): `"${CLAUDE_PLUGIN_ROOT}"/bin/af init` — append
  `--mode tech-lead|visionary|autonomous` only if the human named an
  involvement preset (absent = tech-lead). Refused (`error:`, exit 1) in a
  discovery repo: graduate instead.
- "prototype" / "no specs yet" / "discovery": `"${CLAUDE_PLUGIN_ROOT}"/bin/af init
  --discovery`, plus `--test CMD` (the CI test command — one shell line; e.g.
  `python3 -m pytest -q || [ $? -eq 5 ]`, since pytest exits 5 on an empty
  suite) and `--setup CMD` (the dependency-install line, e.g. `pip install
  pytest`) when the human names them; `--mode` combines. Without them the two
  CI slots hold placeholders and CI stays red until a rerun sets `--test`.
  Refused (`error:`, nothing written) in an already af-managed repo, over a
  `.githooks/pre-commit` that is not af's, or when a repo-local
  `core.hooksPath` points elsewhere — relay the message; the fix is the human's.
- "graduate": `./bin/af init --graduate` — the vendored copy, run as the FIRST
  commit of a fresh branch off `main`. Refused (`error:`, nothing written)
  outside the discovery or graduating phase and, in discovery, with feature
  files present, with an edited af block in CLAUDE.md, or before the first
  commit; in a graduating repo it is the finish
  (`"${CLAUDE_PLUGIN_ROOT}"/docs/adoption.md`, "Finishing").
- `--test`/`--setup` without `--discovery`, or two of `--discovery`,
  `--graduate`, `--upgrade` together, is a usage error (exit 2).

1. Run the chosen command.
2. Relay the output and the self-verify verdict VERBATIM. Exit 1 means a partial
   install (existence is not activation) — surface it, never paper over it.
   `note: test command exited N` is informational: init's exit code is the
   scaffold's verdict, never the test suite's.
3. `skip: no HEAD yet` (formal) or `error: no commits yet` (graduate) → ask the
   human to commit, then rerun step 1. `todo: apply ci.yml.new before
   /af:done --harvest` → relay it; the graduation PR needs the applied file.
4. Point the human at the loop contract: `"${CLAUDE_PLUGIN_ROOT}"/docs/adoption.md`.
   From the next session on, `./bin/af status` (the vendored copy) is the dashboard.
