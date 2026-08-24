---
description: Adopt Agentic AF in this repo — scaffold product/, wire the gates, vendor the checker, self-verify activation
---

Run the framework's one-command adoption from the installed plugin and relay its
verdict honestly. The checker is vendored INTO this repo so gates run with no
network and no package manager.

1. Run `"${CLAUDE_PLUGIN_ROOT}"/bin/af init` — append `--mode tech-lead|visionary|autonomous`
   only if the human named an involvement preset (absent = tech-lead).
2. Relay the output and the self-verify verdict VERBATIM. Exit 1 means a partial
   install (existence is not activation) — surface it, never paper over it.
3. If the output says `skip: no HEAD yet`, ask the human to commit the scaffold,
   then rerun step 1 so the adoption baseline lands.
4. Point the human at the loop contract: `"${CLAUDE_PLUGIN_ROOT}"/docs/adoption.md`.
   From the next session on, `./bin/af status` (the vendored copy) is the dashboard.
