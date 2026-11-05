# Decision log (append-only; entries committed with the work they belong to)

- 2026-08-23 [decision] Founded v6 as a new repo (`agentic-af-for-claude`), extract-and-rebuild
  from the old framework's specs and lessons — never porting code. Old repo
  (`agentic-framework`) archived as read-only design history. Rationale + full multi-agent
  review record: product/plans/2026-08-founding-plan.md.
- 2026-08-23 [decision] Claude Code–first; no Cursor/Copilot/Codex parity (old repo's own
  verdict: "a fiction maintained at significant cost").
- 2026-08-23 [decision] Shipped = code + tests + docs match the spec; enforcement split into a
  mechanical gate (linkage, co-change, verdict consumption) and a content-review layer
  (verifier subagent + human merge). Shipped ≠ accepted — humans accept by merging.
- 2026-08-23 [decision] No Stop hook in v1 (user-confirmed): sessions are not work units;
  walls sit at commit/push/merge; SessionStart dashboard is the recovery net. Promotion rule
  is the re-entry path.
- 2026-08-23 [decision] Budgets: CLAUDE.md ≤60 lines/≤6KB, hooks = 2, skills ≤8, commands ≤12,
  custom LOC ≤3000, features ≤20 at v1.0. CI-enforced from Phase 1; raising one requires a
  ci.yml edit + an entry here.
- 2026-08-23 [decision] wip_limit default 2, evaluated against main; backlog → shipped in a
  single PR allowed; a PR may only flip status of features it touches.
- 2026-08-23 [decision] Waivers = commit trailers only (`Sync-Waived: F-NNN <part>: <reason>`),
  one channel; PR-body parsing is the named re-entry path if squash-merge eats trailers.
- 2026-08-23 [decision] Distribution v1 = plugin from the GitHub repo + `af` vendored into
  adopting repos; no PyPI until a second external adopter exists.
- 2026-08-23 [decision] Monorepo support via optional `area:` label + path-scoped owns +
  `common` NFR files — composition, not machinery.
- 2026-08-23 [decision] Custom-LOC budget measured by af's built-in counter (non-blank,
  non-#-comment lines over bin/ af_lib/ .githooks/, tests excluded), not cloc: a gate must
  not depend on an optional external tool. Semantics pinned in docs/checks.md; CLAUDE.md
  budget line edited accordingly. (F-002 plan review, finding C1.)
- 2026-08-23 [decision] `af check --all` (= every CI run) executes requirement tests of
  in-progress AND shipped features: main is always green; red TDD states live on branches,
  where only --fast applies. spec-format.md's "at merge-to-main" phrasing gets a clarifying
  edit in F-001's shipping PR. (F-002 plan review, finding C4.)
- 2026-08-23 [decision] Phase-1 bootstrap PRs are agent-authored and human-merged; the
  acceptance-review reviewed-sha refers to the implementation head, with the review commit
  allowed on top (exact gate rule = F-003 design input; F-002 plan review, finding C13).
- 2026-08-23 [proof] Phase-1 reality check ran: lying-spec PR #3 (duplicate ID, ghost
  owned file, dead pytest node on in-progress F-001) turned the CI wall red with 3
  findings and was closed unmerged; PR #2 ran the same wall green. Existence ≠ activation:
  verified. Merge-blocking half (branch protection) is blocked on a plan/visibility
  decision — recorded in F-002 blocked:.
- 2026-08-23 [decision] Unprotected main accepted while the repo is private (Tomas,
  resolving F-002 blocked:). The wall stays on every PR/push; a red check is
  merge-forbidden by convention; re-entry for hard protection: repo public or plan
  upgrade. F-002 R6 amended to match; F-002 shipped.
- 2026-08-23 [decision] Git history is human-authored — no AI attribution (trailers or
  footers) in commits/PRs (Tomas). Full history rewritten same day to scrub existing
  trailers (trees identical; acceptance-review sha re-pinned 9d890e2 → f2a60d4).
  Rule added to CLAUDE.md hard rules.
- 2026-08-23 [decision] Correction (user): the old multitool repo is PAUSED, not archived — it
  remains the home for Cursor/Copilot/Codex parity if multitool demand returns. Its
  CONTINUATION.md records the pause-time state and resume order. Learnings from this repo are
  backported there consciously, never assumed to sync.
- 2026-08-23 [proof] Phase-2 done-gate reality check, three live firings: (1) the gate
  PR's own first CI run went red — three reverse_ownership findings demanding F-003's
  flip before its code could land (self-catch, runs/32645631142); (2) lying proof PR #8
  went red with two co_change findings naming F-001 (code touched, no tests/docs,
  runs/32645646433); (3) a Sync-Waived: F-001 all: trailer turned the same PR green
  (runs/32646028856) — closed unmerged. Existence ≠ activation: verified for F-003.
- 2026-08-24 [decision] LOC budget scope widened to include hooks/ (enforcement shell must be
  budget-counted); CLAUDE.md budget line edited. (F-006 plan review C12/A3.)
- 2026-08-24 [decision] F-007 plan correction: the dogfood marketplace entry's plan-specified
  shape `{"source": "./"}` is invalid — Claude Code's settings schema requires a source
  OBJECT and silently ignores the entry ("Invalid marketplace entry was ignored" at session
  start), which would void the R6 checkpoint. Corrected to
  `{"source": {"source": "directory", "path": "./"}}` per the plugin-marketplaces docs;
  docs/plugin.md dogfood wording updated. Adopter path (init.py GH_SOURCE) was already the
  valid github object form — unchanged.
- 2026-08-24 [decision] CLAUDE.md gains a transcript-fallback line (on unrecognized references
  to earlier conversations, search local session transcripts before asking the developer to
  repeat themselves). Deliberately NOT machine-local memory — it's committed instruction; the
  transcripts it reads are a recovery channel, with feature files/`blocked:`/LOG remaining the
  canonical handoff. NOT added to the adopter template (5-line footprint is core-loop only);
  /af:retro (F-014) decides promotion if it proves its worth in dogfood.
- 2026-08-29 [decision] Platform behavior invalidates part of F-007 R1: Claude Code's plugin
  loader auto-loads `hooks/hooks.json` from its default location AND now errors on a
  `manifest.hooks` entry pointing at that same file ("Duplicate hooks file detected … the
  standard hooks/hooks.json is loaded automatically, so manifest.hooks should only reference
  additional hook files") — observed live via `/plugin` in this repo's own dogfood session.
  F-007's original rationale ("hooks path EXPLICIT, never relying on default-location magic")
  is no longer achievable through this field: the platform reserves `manifest.hooks` for files
  ADDITIONAL to the default, not a redeclaration of it. Corrected: `.claude-plugin/plugin.json`
  drops the `hooks` key; `tests/test_plugin.py::test_installable_from_repo` asserts `"hooks" not
  in plugin` (mirrors the existing settings.json absence invariant) instead of file-existence;
  docs/plugin.md reworded. The fail-loudly-if-moved property is lost as a platform constraint,
  not a design regression on our part — full suite + `af check --all --strict` verified green
  after the change.
- 2026-08-29 [decision] F-013 plan correction: Commits step 2 ("flips `status: backlog →
  in-progress` riding this commit") conflicts with `check_refs`, which requires every
  `owns.code`/`owns.tests`/`owns.docs` glob to match an existing file the instant a feature
  leaves `backlog` — `.github/workflows/auto.yml` (commit 3) and `docs/autonomy.md` (commit 4)
  don't exist yet at commit 2, so the flip goes red on landing (self-caught mid-`/af:build`:
  reverting only the status write restored `af check --all --strict` to green). Corrected: the
  status flip moves to commit 4, the last commit that creates every remaining owns file, so the
  flip and the dead-glob rule land true together (same pattern as the 2026-08-24 F-007 plan
  correction — a build-time factual correction, not a design tradeoff, so no new panel round).
- 2026-08-29 [decision] F-013 CI-mode auth: the plan's Design section pinned
  `anthropic_api_key: ${{ secrets.ANTHROPIC_API_KEY }}` — a raw, separately-billed API key. The
  maintainer wants CI mode running off the existing Claude subscription instead, no separate API
  billing. Verified real, not fabricated: `claude-code-action`'s `action.yml` documents
  `claude_code_oauth_token` as "Claude Code OAuth token (alternative to anthropic_api_key)"; the
  `claude` CLI ships `claude setup-token` — "Set up a long-lived authentication token (requires
  Claude subscription)" — as the way to mint one. Corrected: `.github/workflows/auto.yml` uses
  `claude_code_oauth_token: ${{ secrets.CLAUDE_CODE_OAUTH_TOKEN }}`; `docs/autonomy.md` documents
  the mechanism and the one-time `claude setup-token` setup step; the checkpoint's scenario
  (iii)/(iv) prerequisite becomes the `CLAUDE_CODE_OAUTH_TOKEN` secret, not `ANTHROPIC_API_KEY`.
  Swaps one verified-real auth input for another within CI mode's existing design — touches no
  protected finding (A1-A11/C1-C7 all still hold: permissions allowlist, tool allowlist,
  turn/cost/wall-clock budgets, never-merges, sequential-only, CI-in-scope-now are all unchanged),
  so no new panel round.
- 2026-08-30 [decision] F-013 checkpoint scenario (iii), real-fire: `claude-code-action` failed
  ("Could not fetch an OIDC token... add id-token: write to your workflow permissions") because
  with no `github_token` input supplied, `setupGitHubToken()` (verified in the action's own
  source, `src/github/token.ts`) falls back to exchanging a GitHub OIDC token for a scoped
  GitHub-App token via Anthropic's backend — a path this workflow's `permissions:` block (deliberately
  least-privilege: `contents: write` + `pull-requests: write` only) never granted. The same source
  shows an earlier, cheaper branch: `setupGitHubToken()` uses `OVERRIDE_GITHUB_TOKEN` (mapped 1:1
  from the action's own `github_token` input) directly, with NO OIDC exchange at all, when that
  input is supplied. Corrected: `.github/workflows/auto.yml`'s claude-code-action step gains
  `github_token: ${{ secrets.GITHUB_TOKEN }}` (same token already used by this file's own failure-
  backstop step) — the job's default, already-scoped-by-`permissions:` token, reused rather than a
  new broader `id-token: write` grant. This is exactly the "asserted, not proven" gap scenario
  (iii) exists to catch (round-1 C2/C3): the plan's own verification session confirmed
  `claude_args`'/`prompt:`'s interface but never fired the action for real, so this token-exchange
  behavior went unverified until the checkpoint. A build-time correction to CI mode's own owned
  files (`.github/workflows/auto.yml` + `tests/test_auto.py` + `docs/autonomy.md`), not a scope or
  protected-finding change — no new panel round.
- 2026-08-30 [decision] F-013 checkpoint scenario (iv), real-fire, third finding: after the
  github_token fix (previous entry), a live CI run correctly loaded the plugin and reached
  `/af:plan`, which spawned `critic`+`advocate` in parallel exactly as the (protected, unmodified)
  `planning` skill's own text says to. Both subagents defaulted to BACKGROUND execution (Claude
  Code v2.1.198+ default per `code.claude.com/docs/en/agent-sdk/subagents`: an `Agent`/`Task` call
  runs in the background unless `run_in_background: false` is explicit). The session then reached
  for an inapplicable wait tool ("that tool isn't applicable here, it's for `/loop` mode" — almost
  certainly the wrong tool for polling a background subagent, `TaskOutput` being the documented
  correct one) and gave up: `num_turns: 23`, reported `success`, zero commits, zero PR — a silent
  no-op failure mode distinct from the two already-fixed findings. Documentation does not say this
  is impossible in a one-shot headless invocation — only that `run_in_background: false` (or
  correctly polling via `TaskOutput`) is required to get a subagent's result synchronously; nothing
  read so far rules out fixing this without touching the protected `planning`/`implementing`/
  `completing` skills. Candidate fix (not yet verified live as of this entry): preface the CI-mode
  `prompt:` input in `.github/workflows/auto.yml` with an explicit instruction forcing foreground
  (`run_in_background: false`) subagent execution for the whole run — an /af:auto-owned addition
  layered on top of the unmodified skills, the same shape as the existing auto-reviewer-substitution
  and git-state-poll additions, never an edit to `skills/planning/SKILL.md` itself. This is the
  same "asserted, not proven" gap pattern as the prior two findings (round-1 C2/C3) — caught by the
  checkpoint's real-fire requirement, not by any prior verification pass.
- 2026-08-30 [decision] F-013 checkpoint scenario (iv), real-fire, full closure — four more findings,
  the prior entry's candidate fix CONFIRMED live plus three new ones, closing (i)-(iv) all four for
  real:
  1. The foreground-subagent-execution prompt preface (previous entry) is CONFIRMED working:
     `subagent_stats` on live runs shows `critic`/`advocate`/`auto-reviewer` all requested and
     completed in the foreground (`background: 0` every time after the fix landed) — no longer a
     candidate, a verified fix.
  2. Separately, `claude-code-action` does NOT read a checked-out repo's `.claude/settings.json`
     for plugin/marketplace registration in headless "agent mode" at all — confirmed via
     `num_turns: 0`/`total_cost_usd: 0` no-op runs before this was found. It has its own,
     independent `plugin_marketplaces`/`plugins` inputs (`claude plugin marketplace add <path>` +
     `claude plugin install <name>`, run by the action itself before invoking Claude); without
     them `/af:auto` is simply unrecognized. `.github/workflows/auto.yml` needs
     `plugin_marketplaces: "./"` + `plugins: "af@agentic-af"` — this repo self-hosts, so the
     checked-out repo IS the plugin source, no external marketplace URL needed for this repo's own
     CI use (an external adopter's own copy would instead reference wherever their own
     `.claude/settings.json` already resolves the plugin from).
  3. A genuine plan-sequencing pitfall, discovered against a checkpoint TEST FIXTURE (not F-013's
     own scope, but worth recording as reusable knowledge): `af check --all --strict` runs EVERY
     non-manual requirement's test the moment a feature's status leaves `backlog`, regardless of
     which work-unit commit is "current." A multi-commit plan that flips status at an early commit,
     before every requirement's test file/node exists, hits a missing-test-node red — correctly
     classified by the build router as a plan-sequencing bug (stop-and-replan), never the fix loop.
     This is a "dead-glob rule" analog for requirement TESTS, not just `owns` globs: the status flip
     must ride the LAST commit that makes every non-manual requirement's test already exist as a
     real, collectible node (not necessarily passing yet). Every real multi-commit feature shipped
     in this repo so far has avoided this by accident (tests land with or before their own
     commit's code, not split across separate commits per-requirement) — no existing shipped
     feature violates it, so no retroactive fix needed, but worth naming for whoever plans the next
     multi-commit split of isolated per-requirement tests.
  4. A real, non-code prerequisite for CI mode to function AT ALL: `gh pr create` fails with
     "GitHub Actions is not permitted to create or approve pull requests" unless the repo's own
     Actions settings explicitly allow it (Settings → Actions → General → Workflow permissions →
     "Allow GitHub Actions to create and approve pull requests") — a repository-level gate
     independent of the workflow's own job `permissions:` block (which already correctly has
     `pull-requests: write`). The session handled this exactly right when it fired live: recognized
     it as an infra/permissions issue outside its own authority, refused to route around it,
     left the branch+commit pushed as evidence, and reported clearly what a human needs to enable —
     no code fix possible or attempted; this is a documented prerequisite, not a bug.
  Also observed, not a bug: a run that self-reports full success (`/af:done` shipped, PR undrafted)
  but exceeds the configured `--max-turns` before the wrapping action notices still gets classified
  as a failed step, so the `if: failure()` backstop fires and posts its generic comment ALONGSIDE
  the already-posted genuine "shipped" comment on the same PR — a benign double-signal, not
  incorrect (the backstop's job — comment on an open PR when the job fails — is satisfied either
  way), named here so it isn't mistaken for a new defect if seen again.
- 2026-08-30 [decision] F-013 `--max-turns` default raised 40 -> 80 (maintainer: no confident way
  to know the "correct" number for an arbitrary real production project using this plugin — feature
  complexity varies too much to guess precisely). Empirical data point: the checkpoint's own F-003
  fixture (a deliberately tiny 2-work-unit feature, about as simple as a real feature gets) needed
  71 turns for the full `/af:plan` -> `/af:build` (both units) -> `/af:done` cycle — already over
  the shipped default of 40, meaning a genuinely successful real run of comparable or greater
  complexity would be misclassified as failed (the "reported success after N turns, exceeding the
  configured maximum" case, previous entry) more often than not. Corrected to 80 — roughly double
  the one real multi-commit data point observed, not a precisely-tuned number (none exists in
  general; ANTIPATTERNS #14 — don't fabricate false precision). `docs/autonomy.md` states this
  honestly as a starting point calibrated against a small checkpoint fixture, not a real project's
  typical feature complexity, and tells adopters to watch their own CI run turn-counts and raise it
  further if genuinely successful runs keep getting misclassified as failed. `--max-budget-usd 5`
  left unchanged — observed real cost for the same fixture's full cycle was under $2, comfortably
  under the $5 cap, no evidence it needs raising.
- 2026-08-30 [decision] F-013 activation checkpoint PASSED — all four mandatory scratch scenarios
  fired for real against a disposable GitHub repo (`tomgun/af-checkpoint-i-scratch`), with every
  fix confirmed live and ported into this repo's own `.github/workflows/auto.yml` (never left as a
  disposable-repo-only patch): (ii) blocked-skip — a scratch feature with `blocked:` set, zero
  commits/gh calls, STOP THE RUN, verified in a fresh local session. (i) real disposable-repo happy
  path — a genuine `/af:plan` → `/af:build` (auto-reviewer-approved) → `/af:done` cycle, ending
  with an open, ready-for-review, unmerged PR (F-002). (iii) CI smoke test — a genuine empty-queue
  `workflow_dispatch` run against the fully-fixed workflow: plugin loads for real (`Successfully
  installed plugin: af@agentic-af`), 7 turns, $0.10, clean `success` exit — the ORIGINAL "pass"
  reported earlier in this build was a false positive (`num_turns: 0`, before the plugin-loading
  fix existed) and is superseded by this one. (iv) CI failure-backstop — a genuine `/af:build`
  (both work units, deferred status flip per the dead-test-node-analog fix) → `/af:done` shipped
  cycle (F-003, PR #2, open/undrafted/unmerged), with the `if: failure()` backstop also firing and
  commenting on the same PR when the run exceeded its turn budget after already succeeding — proving
  the backstop finds and comments on a real open PR on a real failure. `blocked:` cleared this
  commit (F-012's `c367947`/`4dcbee6` unblock pattern).
- 2026-08-30 [decision] F-015 `.gitignore` scaffold scoped to Python bytecode only
  (`__pycache__/`, `*.pyc`) — the one class of untracked file observed to actually break
  clean-tree preconditions; widening to `.DS_Store`/editor files/`node_modules/` deferred to a
  future feedback entry. No `--upgrade` special-casing needed: `_scaffold()` already runs
  unconditionally on every `af init` invocation, so a plain re-run reaches already-adopted repos.
- 2026-08-30 [decision] F-014 introduces a new commit-trailer convention, `Rule-Skipped:
  <rule-name>: <reason>` (grammar: `af_lib/retro.py`'s `SKIP_RE`), for a session to record the
  moment it consciously did not follow a documented behavioral rule (anything in
  `docs/ANTIPATTERNS.md` or CLAUDE.md's Hard rules) — the same moment a session already writes
  an "Honest label: ..." sentence into a commit message, plan file, or this very log. Unlike
  `Sync-Waived:`, which `af_lib/gate.py` validates and CONSUMES (it excuses a co-change finding),
  `Rule-Skipped:` has no gate-side consumer at all — it is purely self-reported and informational,
  read only by `/af:retro`'s `count_skips`. A malformed trailer is silently not counted (same
  silent-skip-of-unparseable-input class as `af backlog`'s "malformed" bucket), never a new
  blocking finding. Deliberately no enforcement: promoting a skipped rule to a structural check is
  itself product work with its own spec/plan/build/done cycle, decided by a human reading
  `/af:retro`'s report — never something a new gate infers automatically from trailer counts
  alone.
- 2026-08-30 [decision] F-014 build-time correction: `deletion_candidates`'s "unreferenced
  elsewhere" check (a `git grep --fixed-strings` on a candidate file's basename/`/af:<name>` form)
  is self-defeating as the plan literally specified it — every shipped feature's own
  `owns.code`/`tests`/`docs` frontmatter line names its owned files by that same basename, so the
  grep always finds a hit inside the OWNING FEATURE FILE ITSELF, and `deletion_candidates` would
  return empty for every repo, permanently (verified empirically against a toy repo before fixing).
  Corrected: `_unreferenced_elsewhere` excludes hits under `product/features/` from the reference
  check, alongside the candidate's own path — a feature's `owns.*` bookkeeping line is the
  enumeration mechanism part (a) of the check already consumes, never evidence of actual use. A
  build-time factual correction (F-007/F-013 plan-correction precedent), not a design tradeoff —
  R5's own honest-limit framing (a heuristic proxy for "unused," never a proof) is unaffected.
- 2026-08-30 [retro] /af:retro ran, --since f71647a (2026-08-30): 1 promotion candidates, 4
  deletion candidates, 8 drift findings.
- 2026-08-31 [audit] Phase 5 budget audit (founding plan): all six CI-enforced budgets pass.
  CLAUDE.md 42/60 lines, 2830/6144 bytes · custom LOC 2306/3000 · skills 4/8 · commands 8/12 ·
  features 15/20 (F-NNN only, NFR/ADR exempt) · hooks 2/2 — **hooks at ceiling**, next hook
  addition requires a ci.yml edit + LOG entry per CLAUDE.md's raise-a-budget rule. No action
  needed otherwise. Closes one of Phase 5's two remaining founding-plan items (the other is
  tagging v1.0 at ≤20 features).
- 2026-08-31 [decision] Tagged v1.0.0 (16 features shipped, 15/20 F-NNN against the founding
  plan's ≤20 cap; `.claude-plugin/plugin.json` bumped 0.1.0 → 1.0.0 to match). Closes Phase 5
  and the founding plan's build-phase roadmap (`product/plans/2026-08-founding-plan.md`).
  No feature/process change — a milestone marker only; the `/af:` loop and budgets continue
  unchanged past v1.0.
- 2026-08-31 [decision] Reviewed Anthropic's published "AI-Native SDLC Playbook" (6 stages:
  Plan/Design/Build/Test/Deploy/Maintain) against this framework's own mechanisms. Confirmed
  stronger-than-playbook in four areas: `/af:plan`'s critic+advocate panel (bounded rounds,
  intent-preservation synthesis) vs. the playbook's single product-owner review gate; the
  fresh-context, skeptical-by-default verifier (test-theater and drift hunting) vs. its
  self-report feedback loop; the deterministic co-change + reverse-ownership gate vs. its
  narrower formatter/linter-style hooks; and the CI-enforced anti-accretion budgets (with a
  named cost to raising one) vs. no analogous mechanism in the playbook at all. Confirmed our
  Deploy/Maintain-stage gaps (no MCP deploy tooling, no environment-tiered autonomy, no
  production control-band monitoring, no incident-channel integration) are already-documented
  scope choices (`docs/CAPABILITIES.md`, `docs/autonomy.md`) — this framework stops at an open
  PR by design, not by oversight. Two items judged worth a future backlog look, not acted on
  here: a scheduled security-review scan (reusing the existing `security-review` skill and
  `auto.yml`'s daily-cron pattern, one new workflow file, zero budget impact) and folding a
  couple of the playbook's named metrics (e.g. verifier first-pass match rate, critic/advocate
  round-count distribution) into `/af:retro`'s existing git-trailer parsing. Neither queued to
  `product/BACKLOG.md` here — only `/af:groom` commits to that file.
- 2026-08-31 [correction] The 2026-08-30 F-013 `--max-turns` entry above misstated its own
  comparison: 80 is roughly double the *previously shipped default of 40*, not the 71-turn
  checkpoint data point it named (80 vs. 71 is ~13% more, not double). Found by a fresh-context
  post-hoc re-review of F-013 (itself accidentally run on Sonnet 5 — the review subagent
  inherited the session's then-active default; the intended Fable rerun is recorded in F-013's
  Notes) spawned after discovering that F-013/F-014/F-015 were built entirely
  during a window where the CLI's saved default model had silently reset from Fable 5 to Sonnet
  5 (no `/model` action, coincident with a v2.1.250 -> v2.1.251 auto-update). `docs/autonomy.md`
  corrected in the same diff; this entry is append-only and left as-is per that rule.
- 2026-09-01 [decision] The /af:plan panel's fixed-input protocol widened from four inputs to
  five: `docs/ARCHITECTURE_PRINCIPLES.md` joins the plan, the feature file, `product/VISION.md`,
  and `docs/ANTIPATTERNS.md` as a required critic/advocate input (F-016). Repo-wide
  review-mechanism change, so it is logged here per CLAUDE.md's decision-logging rule; no ADR
  exists for the original four-input choice, so a LOG line is the right weight. The new doc is
  always-on cross-cutting design guidance — the same fixed-input role ANTIPATTERNS.md already
  plays, not the platform-specific knowledge VISION's "no generic advice frontloaded into
  context" value warns against (that is F-018's gated territory). The input budget is now FIVE:
  a sixth input must displace one, never stack. F-009's R2 must-text reworded to five inputs in
  the same diff (coordinated cross-feature edit, with a dated Notes entry on F-009).
- 2026-09-06 [decision] R4 amendment (F-003): `status_flip` exempts a flip to shipped whose
  full R5 freshness evidence passes (verdict: match, ancestor reviewed-sha, parsed-identical
  requirements/owns, zero owned-file drift); any freshness finding restores the
  owned-file-touch demand fail-closed. Trigger: PR #26 — F-016's content PR #25 was merged
  before /af:done ran, so the flip-only close-out PR (verifier match @ db0bf22, zero drift)
  was blocked by status_flip's owned-file-touch demand even though R5's evidence already tied
  the flip to reviewed, landed content; the gate forbade the legitimate merge-first-done-after
  flow. Built via the manual route: /af:build's router refuses shipped features, so this rode
  the session with the same discipline — fresh implementer, green wall, human-approved commit.
  Constitution interpretation the exemption rests on: CLAUDE.md's "status changes ride inside
  the feature's own PR" reads a single-feature close-out PR carrying that feature's
  verifier-written acceptance review as THE FEATURE'S OWN PR; the forbidden shape is the
  state-flush commit — status edits without the feature's own acceptance evidence, or batched
  across features. docs/gates.md's status_flip row cites this line, so the gate's docs and the
  constitution agree in writing. Two named residuals added to gates.md's honest limits: on
  flip-only shipped flips the pre-existing review-forgery residual is the only barrier, carried
  by human merge review alone; and flip-only PRs make R5's outside-owns blind spot reachable
  via minimal-context diffs.
- 2026-09-07 [decision] Code-quality principles wired at both altitudes by F-017: write-time
  (ten lens lines inside the implementing skill's pinned spawn template, each naming
  docs/CODE_QUALITY.md) and review-time (a per-requirement verifier bullet). The
  template-lenses-not-sixth-input decision is recorded in the doc's preamble and F-017's plan
  (Sketch B): the doc is read on demand under the template's existing license, so F-012's R1
  five-input contract stays true and per-spawn token cost is ~12 lines, not ~10KB.
- 2026-09-08 [decision] Security wired at three altitudes by F-019: write-time (five lens
  lines inside the implementing skill's pinned spawn template, each naming
  docs/SECURITY_PRINCIPLES.md), review-time (a per-requirement verifier bullet), and
  calendar-time (.github/workflows/security-scan.yml, a scheduled full scan of the fixed
  executable/CI surface). Weekly over daily: a daily full scan multiplies token spend ~7x
  for a small weekly merge count; the weekly full scan stays bounded forever by the
  <=3000-LOC budget, and re-reviewing unchanged code IS drift detection. Step summary over
  a GitHub issue: report-only under `contents: read` — no `issues: write` growth, no
  re-opened tracking-issue design; the report lives with the run, the human judgment lands
  in git as R5's Notes entry. The weekly human read is best-effort by budget; the
  structural signal is the publish step's nonzero exit when scan-report.md is missing or
  empty.
- 2026-09-12 [decision] F-018 re-plan (green-wall sequencing): the `backlog → in-progress`
  flip rides the LAST content commit, not the first — a named deviation from the build
  router's flip-at-first wording, panel-reviewed (re-plan round, critic
  shippable-once-fixed / advocate yes). Rationale: `check_tests` (af_lib/checks.py:105-130)
  executes every non-manual requirement `test:` command at in-progress, and F-018's
  node-scoped R2/R3 commands assert on surfaces spanning two content batches; the atomic
  cure (F-016 precedent, cba9bd0) needs 12 files here — over the 5–10 ceiling, with the
  all-six seeding floor a human decision that may not shrink. The constitution's actual
  rule is honored: the flip rides a content commit inside the feature's own PR, never a
  state-flush commit; it rides the commit whose diff greens every test command the flip
  activates. Push discipline: branch first pushed / PR opened only with the flip commit at
  head (reverse_ownership judges by HEAD-side status, gate.py:386-403). SECOND occurrence
  of this bug class (F-016 was the first: plan-time-pinned node-scoped tests ×
  multi-commit build × flip-at-first wording). Promotion trigger: a third occurrence makes
  amending the router's flip-at-first wording tracked work — a dated Notes entry on the
  owning feature (F-011/F-012) — never another per-plan deviation.
- 2026-09-13 [F-017] Code-comment policy adopted as framework default: comments explain why, not
  what; no change-history narration in code (git blame, commit messages, this LOG and ADRs own
  history), one-line exception for load-bearing history; a fact stated once at its owning layer;
  1-2 lines the norm. Trigger: the human observed Opus 5 sessions narrating code evolution in
  comments. Home: docs/CODE_QUALITY.md rules under One source of truth and Naming as compression
  plus the one-source-of-truth lens line short form (F-012 coordinated edit) -- not an eleventh
  concept; pinned by tests/test_code_quality_doc.py.
- 2026-09-13 [F-017/F-011/F-012] Mutation probes become the rule, not the habit: the verifier
  must break each tested behavior in a scratch copy and see the test node go red, naming probe
  and result per requirement (a green probe = theater = mismatch); the implementer names the
  broken implementation each new test was seen failing against. Trigger: two /af:done runs
  today improvised exactly this and found a zero-pin section (F-017 One source of truth) the
  wall could not see. Content-only (no tool, no dependency, no mutation score); pinned by
  tests/test_code_quality_doc.py; the human notes most developers never learn this technique.
- 2026-09-13 [decision] F-019 scan is dispatch-only: the 2026-09-08 entry's "scheduled full scan
  ... weekly over daily" is superseded. This repo places no Claude credential in GitHub, so a
  cron could only ever produce a red run and a failure email every Monday; an always-red signal
  is no signal. The workflow keeps workflow_dispatch, and the recorded way to fire it here is a
  local headless `claude -p` with the workflow's own prompt, caps and allowlist (F-019 R5
  checkpoint, 2026-09-13). R4's must amended to match; an adopter with a credential may add a
  cron by their own decision.
- 2026-09-13 [decision] F-002 fix from the first security scan (F-019 R5, 2026-09-13): `test:`
  runs as an argument vector (punctuation-aware shlex, no shell, operators refused as a
  finding) and `ci.yml` declares `permissions: contents: read`. Re-assessment, recorded so the
  intake severity is not taken at face value: the scan's High called `shell=True` remote code
  execution via a PR-supplied `test:`; but CI already runs `pytest tests/` on PR content, so a
  PR executes its own code on the runner regardless — the argv change is compliance with
  SECURITY_PRINCIPLES' argument-array rule and removes a footgun, not an RCE fix. The real
  blast-radius control is the read-only token (the scan's Medium), now in place; the adopter
  template gets the same in its own F-005 fix. Gate-before-tests reordering rejected: it would
  hide test findings on a gate-red diff and change nothing about what runs. Built via the
  manual route (shipped feature), fix(F-003) PR #27 precedent.
- 2026-09-13 [decision] F-006 guard grammar re-scoped after the first security scan (F-019 R5):
  the command is split into simple commands (operators and newlines; quotes preserved) and
  each judged alone after sudo/env-style prefixes; git categories fire on a basename match
  (`/usr/bin/git` counts) inside that simple command only; hooks-directory tampering widens
  to cp/install/truncate/sed/tee/ln at command position plus `>`/`>>` redirects. Trigger, both
  halves observed the same day: the scan's Low (absolute-path git skipped every category;
  truncation passed) and two live false positives on ordinary session commands (a heredoc
  mentioning the verbs and the directory; `grep -n` on the same line as `git commit`). The
  SessionStart hook now delimits the dashboard as repository-derived data, not instructions
  (the scan's second Low, sink side; the status.py one-line sanitization is F-004's fix).
  Accepted noise floor named in docs/hooks.md: a line beginning with a tampering verb that
  also names `.githooks` is denied even inside heredoc text.
- 2026-09-13 [decision] F-020 plan re-reviewed against main dc4abf4 after the security-scan fix
  round (F-002/F-004/F-005/F-006, same day): five amendments landed in the plan — the discovery
  ci.yml carries `permissions: contents: read` like every other init-written workflow; harvested
  `test:` nodes must pass `checks._argv` (no shell) or become `manual: true`, with the
  shell-line protect clause scoped to the `--test` CI command; the discovery dashboard routes
  every repo- or gh-derived fragment through `status._line`; the Tests section commits to
  mutation probes and names each break; comment policy restated for template comments. LOC
  trigger moved 2700 → 2800 (human decision): the base rose 2309 → 2379 with the fix round, so
  the plan's own +330–395 lands at ≈2709–2774; ≥200 headroom is the post-v1.0 reserve, and the
  shrink order stays as written for anything above 2800.

- 2026-09-13 [decision] F-020 build commit 1 — the discovery phase. (1) Phase signal = one
  committed key, `"phase": "discovery"` in `product/af.json`, next to `mode`/`wip_limit`; an
  absent key IS the formal phase (`"formal"` is never a value), and an unparseable file or
  unknown value is routed as formal — the strict phase — but never silently: `af check` emits a
  `phase` finding, `af status` suffixes its header. Rejected: absence of `product/features/` as
  the signal (any stray file flips the phase invisibly) and a `product/DISCOVERY.md` sentinel
  (ANTIPATTERNS 6). (2) Budgets are keyed off the phase, not a baseline: in discovery
  `check_budgets` is silent, accepted because discovery + feature files is red regardless, so
  the key cannot buy budget relief for real work; the framework repo never carries the key.
  (3) This repo's recorded exception to one-feature-one-PR: a graduation PR carries every
  harvested feature, one review+flip commit per feature, `backlog → shipped` directly (WIP is
  untouched — nothing passes through in-progress), licensed by the gate's genuine-adoption
  check running in that PR's CI. The line `af init --graduate` appends to an adopter's LOG.md is
  the adopter's record; this entry is ours. (4) The one exception to "init never overwrites":
  graduation may replace a file every byte of which init itself wrote (the discovery ci.yml
  with its marker commands unchanged), because init-owned bytes replacing init-owned bytes is
  not rewriting a human edit; anything else is staged as `.new`. Build note: the plan's LOC
  estimate held only after deduplicating the workflow head (`CI_HEAD` shared by the formal,
  discovery and graduated ci.yml) — 2798 against the 2800 trigger, shrink list untouched.
- 2026-09-14 [decision] F-020 build: fixed a pre-existing bug the activation checkpoint surfaced — the adopter CI template printed the status line with `printf '%s\n'` inside a NON-raw triple-quoted `CI_HEAD`, so Python emitted a real newline that ended the `run: |` block scalar early and made every generated ci.yml invalid YAML (GitHub refused the workflow; the gate never ran). Introduced by F-005 (148e259), inherited by F-020's CI_HEAD dedup; the framework's own hand-maintained ci.yml was unaffected, and no test parsed a generated workflow. Fix: escape the newline (`%s\\n`) so the emitted shell keeps a literal `\n`; regression guard added in test_discovery.py (bug signature + yaml.safe_load of every generated ci.yml, importorskip since the framework is zero-dep). Fixed under F-020 because it owns init.py and the checkpoint cannot complete without a parseable generated workflow.
- 2026-09-14 [decision] F-020 build: second template bug from the activation checkpoint — the generated adopter WALL job ran `af check --all --strict` (which executes every feature's test: node) without installing the project's test dependencies; only the separate tests job carried the setup command, so all 14 harvested nodes exited 1 in CI while the tests job was green. This is the plan's named signature "install line missing — a template bug, not the wall". Decision (human, 2026-09-14): install deps in the wall — the wall runs the project's setup command before af check, mirroring the framework's own hand-maintained wall; rejected: a check mode that skips test execution in the gate job (changes checker semantics). Template split into WALL_SETUP (str.format, {setup}) + WALL_GATE (raw, carries GitHub ${{ }}); CI_YML = _adopter_ci(PLACEHOLDER_SETUP). Known limit, pre-existing: a formal (non-discovery) adopter has no flag to set the wall's setup command; the framework hand-maintains its own ci.yml.
- 2026-09-14 [decision] F-020 build: custom LOC lands at 2814, 14 over the plan's 2800 shrink trigger; the human accepted it by decision rather than applying shrink item 1 (the --test/--setup re-run path — proven by checkpoint leg (a2) and described by R1's CLI help). Cause of the overage: two pre-existing F-005 adopter-CI template bugs fixed here (+13) and the ## Open render fix (+3). The 2800 trigger stays as the target; the post-v1.0 reserve is 186 against the 3000 hard budget, which is untouched.
- 2026-09-14 [decision] Feature budget raised 20 -> 25 for the v1.1 line (MAX_FEATURES in
  af_lib/checks.py; CLAUDE.md and docs/checks.md budget lines edited). v1.0 was tagged 2026-08-31
  at 15 features and the post-v1.0 knowledge wave (F-016..F-020) used the remaining five; F-021
  kickoff is the first v1.1 feature and needs a slot. Raised through the governed path rather than
  retiring a working feature to make room — retiring to dodge a budget is what the budget exists to
  prevent. The three-features-per-line reserve (22..25) is for the [learned]-rule retro pass and the
  parked F-004/F-006 evolutions if they outgrow spec-evolve; the human decided the number.
- 2026-09-21 [decision] F-021 build, two deferrals tracked rather than remembered (plan C13): (1) `/af:groom` keeps its judgment-shaped direct `## Queue` edits — adopting `af backlog queue` for reorders is available to it and deferred until a groom session needs it (groom.md step 3, F-010's text, unedited); (2) kickoff spars the vision with the reused critic + advocate panel through a spawn-prompt reframing, the agents' files untouched — a dedicated vision-sparring agent is the strategic shape, deferred behind first-use evidence that the reframed panel misjudges visions (the F-021 activation checkpoint is that first use).
- 2026-09-22 [decision] F-012 fix: the implementer, not the session, writes discoveries — `./bin/af spec evolve <ID> --discovered` at the moment of discovery, cross-feature findings as `follow-up for F-NNN: <finding>` — reversing plan-review C10 ("spec evolution stays the session's"), because an F-021 cross-feature finding (docs/plugin.md, F-007's) survived only as conversation prose and was dropped when the session routed the handoff; the discovery route keeps its `[proto]` LOG line as the record since it has no feature file.
- 2026-09-23 [decision] Reviewed `affaan-m/ECC` ("Everything Claude Code", 265k stars, ~2,811
  commits since 2026-01-18, 57% by one maintainer) against VISION and ANTIPATTERNS, the same
  shape as the 2026-08-31 playbook review. Verdict: the old framework's failure mode at 10x
  scale — 872k lines (453k markdown, ~900 translated copies of 292 skills), 24 in-session hooks
  of which 5 can block, and a "continuous learning" system that stores LLM-generated behavior
  rules machine-locally and re-injects them at SessionStart with no human approval
  (ANTIPATTERNS 4, 6, 11). Its own `loop-design-check`, `skill-scout` and `config-gc` skills
  describe the discipline the repo does not apply to itself. Measured, not asserted: every
  skill/command/agent description is loaded each session (docs: always loaded, 1,536-char cap
  per skill, 15k-token warning for agents); ECC's descriptions sum to ~107k chars (~27k tokens)
  vs. this plugin's ~4.4k — the first outside evidence for the skills ≤8 / commands ≤12 budgets.
  ECC confirms, from the other side, the 2-hook budget, git-as-memory, the deterministic-check +
  fresh-judgment split (its `rules-distill` states it verbatim), no default MCP (it retired six
  connectors after a June 2026 audit), readable hooks (its 24 are minified `node -e` one-liners)
  and human-flips-the-last-switch. Adopted as `[idea]` intake via groom, all out-of-session or
  zero-hook: a dead-reference check for `/af:` and `af` subcommand names in instruction files
  (promotion of ANTIPATTERNS 14; `docs/plugin.md`'s stale counts are the live instance) folded
  with a budget-raise co-change gate (a MAX_* or ci.yml change without a LOG entry in the same
  gate range is a finding); a boundary clause making `[Discovered]` entries added in a reviewed
  range an explicit scope item for verifier and auto-reviewer; a cap on SessionStart injection
  riding the parked F-006 evolution. Rejected by rule: GateGuard's deny→force→allow (verified
  in source: the retry is allowed because the file is now marked checked, facts are never
  checked — position-based, ANTIPATTERNS 10, in-session, "+2.25 points" evidence is n=2
  self-scored), instincts/hookify (self-modifying, unreviewed, machine-local), cost tracking
  and context monitors (out of scope per VISION), hook profiles, Plan Canvas, per-language agent
  sprawl. Platform facts re-checked against current docs since ECC predates the spring-2026
  source leak: its hook-event list is accurate (all 35 events documented today); CLAUDE.md is
  delivered as a user message, so its "Prompt Defense Baseline" buys nothing; `statusLine`
  input carries `context_window.used_percentage` natively, so the parked DX (7) statusline
  needs no hook where ECC's needs a PostToolUse bridge; docs now say a `hooks` key in
  plugin.json and `hooks/hooks.json` merge, so the 2026-08-29 constraint may have relaxed —
  re-verify only if a reason appears, no action now. Full comparison is session work product,
  not a committed doc; this entry is the durable trace.
- 2026-09-23 [decision] F-022 plan-review consensus loop: the /af:plan panel's two hand-written
  steps become a bounded loop with zero backend LOC, the whole contract living in
  skills/planning/SKILL.md (routers repeat only what a user types or reads). Convergence is an
  ordered evaluation of six steps after each round: (1) substitute reject for a missing or
  off-vocabulary verdict; (2) a round that RAISED a blocker (new or `upholds`) or a contested
  finding is never the converging round — one fresh audit round follows, its reviewers re-spawned
  with all prior `## Review` rounds and a pinned audit sentence, ruling on carried blockers as
  ordinary `upholds <ID> (blocker)` / `withdraws <ID>` findings, the planner never judging its own
  contest; (3) CONVERGED = every verdict in its accepting set AND no blocker disposed rejected or
  deferred AND no blocker open (silence never closes one) — the "proceed with caveats" ban;
  (4) a full, ruling panel whose round accepted zero new findings and changed no prior disposition
  is a no-progress stop → escalate; (5) else loop while r < cap; (6) else `outcome: escalated`
  with `blocked:` naming the standing finding IDs — no planner override. Cap: default 3 rounds,
  `--rounds N` with a hard ceiling of 5; `--rounds 1` is the forced happy path (clean first round
  or blocked). Fail-closed panel is retry-then-escalate: one missing verdict counts as reject and
  the round loops; two misses in a run exit through the ordinary escalation — never
  escalate-on-first-miss, a transient timeout must not block a clean plan. Re-entry after
  escalation is a NEW RUN: a human clears `blocked:` first (answer as a dated Notes line), the
  prior run is demoted under a run heading with its outcome line made plain text, the cap counts
  rounds within a run, the file still ends with exactly one `outcome:` line. That closing line —
  `outcome: converged (round N)` or `outcome: escalated (round N)` — is text tier: read by
  /af:build precondition 3 (the literal `outcome: converged`, so an escalated plan is refused even
  after `blocked:` is cleared) and by the verifier's new whole-feature `## Review` bullet
  (agents/verifier.md). Its promotion to an `af check` parse (Sketch B, refused now against the
  LOC budget per VISION's promotion rule) has one trigger: abuse observed as a verifier `## Review`
  note — a plan built without the line, or a hand-written `converged` over a standing reject/no.
  Four closed vocabularies sit under one trigger — a checkpoint-observed failure, never a review:
  the three audit clauses (prior dispositions honest; rule on every carried blocker; a new finding
  against a section no accepted disposition names says why the prior round missed it), the six
  evaluation steps above, the four blocker dispositions (accepted, carried, upheld, withdrawn), the
  five round-result labels (`converged`, `not converged: blocker | contest | verdict`,
  `no-progress stop`). Predecessor evidence, era-bound (v0.5x–v0.7, weighed not obeyed): all-of
  rule — critic zero high-confidence concerns, no expert high-severity finding, at least two
  iterations; parse failure = not converged; max 3 iterations then ESCALATED; "proceed with
  caveats" banned; typical plans took 1–3 rounds, 4–5 in ping-pong cases. Adopted: the all-of
  shape, fail-closed parsing, the caveats ban, 3 as the default. Refused: the two-iteration minimum
  (happy-path economics — a clean round 1 converges). F-009 R4 generalised in place (F-016
  precedent, test node renamed `test_review_section_contract`); coordinated edits to
  commands/build.md (F-012), commands/auto.md (F-013) and agents/verifier.md (F-011) are recorded
  in those features' Notes. Plan and its own two-round review: product/plans/F-022-plan.md.
- 2026-09-26 [decision] F-023 specialist lenses: reviewer perspectives are project-owned docs
  under `docs/lenses/<slug>.md` — the SECOND gated exception to the plan panel's five-input
  budget after `docs/domain/` platform docs (F-018 generalised): loaded only on a `lenses:`
  match, ≤ 6144 bytes per doc, read by that lens's specialist alone, never by critic or
  advocate. ONE fresh-context `specialist` agent parameterised by `lens: <slug>` and
  `target: plan | diff` — not a per-lens agent catalog (the predecessor built one in 2026-03,
  never enabled it, deleted it a day later) and not lens lines inlined into the fixed pair's
  prompts (nobody's only job would be the lens; diffs would have no lens reviewer at all).
  `--panel <personas>` retired, never having fired: the feature file's `lenses:` field is what
  it was reaching for; no flag selects reviewers (F-009 R5 rewritten in place). Commit-stage
  lens review at all four points — the per-unit diff pass in /af:build, the /af:done diff
  panel before the verifier, the auto-reviewer's lens bullet, the verifier's per-requirement
  `Feature lenses:` bullet — is the human's 2026-09-23 decision; the Plan reviewer's dissent
  (defer the /af:done panel and the per-unit pass until retro evidence) was weighed by the
  plan panel and declined (A1): the deferral's own precondition can only be produced by the
  mechanisms it would defer (`Lens-Review:` trailers, the verifier's lens notes), and the
  per-unit pass is the only commit-time reviewer whose sole job is one lens — the gap the
  feature names. Distinct jobs stated now so a later deletion is arguable from evidence (A3):
  the specialist GATES in an ephemeral transcript recorded only as the trailer; the verifier
  RECORDS the lens note in `## Acceptance review`, the durable artifact; the auto-reviewer is
  the whole-change safety gate when no human is present. The two overlap pairs (done panel /
  verifier bullet; /af:auto's inherited unit pass / auto-reviewer bullet) are the first
  candidates a retro reads `Lens-Review:` trailers against. `lenses:` absent or empty is
  today's flow at every altitude — zero specialist spawns — with exactly one always-on
  exception (C7/A2): the verifier's `untested essentials:` note rides every review as
  evidence for a later coverage decision and never as a verdict input; it names no consumer
  that does not read it (/af:retro exists and reads no such note today). Lens docs are
  resolved and JIT-generated under the platform-doc rules but EXEMPT from the 90-day
  staleness clause (C8): a project's simplicity or testing questions do not move on a
  vendor's schedule, a hand-tuned lens doc is never re-minted by a plan run, regeneration is
  a human's explicit request. The `Lens-Review:` commit trailer is best-effort session
  behaviour, labeled rather than gated (C10): no check reads it; promotion trigger — three
  observed omissions on lens-bearing commits make a one-line pre-push/CI grep tracked work
  (LOC named then), never a per-plan patch. The 13-row catalog in docs/spec-format.md is a
  menu, not a load-out: this repo seeds only the four lenses its own features use
  (simplicity, ux-usability, resilience, testing); an unseeded catalog slug or a
  project-specific one is minted JIT at /af:plan, human-reviewed in that plan's PR; the ≤3
  bound is a plan-time tradeoff line and a spec-time recommendation, not a check (promote on
  observed abuse). Pedantry valve: a standing specialist `reject` the human overrules is a
  dated Notes line on the feature — `lens <slug> override: "<Code-time line or finding
  text>" — <reason>`, or `lens <slug> deferred: "<finding text>" — <where it lands>` — that
  the specialist matches by the quoted text, so a bare override line suppresses nothing (C1)
  and the decision lives in git, never in a transcript. Cost, honestly (A7): once /af:spec
  recommends `testing` for every feature with owned tests, N ≥ 1 specialists is the expected
  case; the human declining at the interview is the lever; R5 leg (c) records the first
  observed spawn count. Groom intake, never this PR: `af init` seeding `docs/lenses/` (and
  `docs/domain/`) into adopting repos — a named lens with no local doc is a real dead
  reference and `af check` is right to be red; /af:retro reading `Lens-Review:` trailers and
  `outcome:` lines; the `untested essentials:` notes as the evidence a coverage decision
  reads. Plan and its one-round review: product/plans/F-023-plan.md; activation proof is the
  four-leg checkpoint (R5), recorded as dated Notes entries on F-023 when observed.
- 2026-09-26 [decision] Flip-at-first wording amended — the THIRD occurrence of the green-wall
  sequencing class (F-016 first, F-018 second per LOG 2026-09-12; F-023 third: R1–R4's
  node-scoped `test:` commands span six batches and the atomic cure is ~30 files), which
  fires the 2026-09-12 promotion trigger. commands/build.md and skills/implementing/SKILL.md
  (c61bf5f) now read: the ONLY status write is `backlog → in-progress`, riding the first
  content commit whose diff leaves every requirement `test:` command it activates green —
  when node-scoped test commands span batches, that is the last content commit. Not
  instruction-as-gate (A6): the gate already exists — `check_tests` binds at
  `ACTIVE = ("in-progress", "shipped")` and goes red on an early flip — so the amendment
  makes the instruction match the exit code, not the reverse; tracked as a dated Notes line
  on F-012, the owning feature the trigger names, never another per-plan deviation.
  `test_never_done_on_red`'s substring ("riding the first content commit") holds; push
  discipline unchanged — branch pushed and PR opened only with the flip commit or later at
  head, `reverse_ownership` judging by HEAD-side status.
- 2026-09-26 [decision] Reviewed the Kipinä CV-bank harness (`kipinasoftware/artificial-
  septelligence-2026-intent-kttv`, built 2026-09-25 from one prompt on the Anthropic AI-native
  SDLC playbook: intent.md → spec.md with MoSCoW tags and stable FR/SEC/UX/NFR IDs → plan.md
  accepted before code → PR under a three-pass REVIEW.md) against VISION and ANTIPATTERNS, the
  same shape as the 2026-09-23 ECC review. Verdict: strong artifacts, prose-tier enforcement.
  What made it fast: requirement IDs travelling into plan rows, test names, commits and PR
  bodies; a plan shaped for parallel humans (one blocking foundation step, lettered tracks with
  named file ownership, one migration per PR, an optional Should tail per track, departures
  recorded in the plan's own §8); a mandatory read-only reviewer subagent before every commit;
  hermetic e2e (fresh DB and random password per run, production build on loopback, seeded demo
  users, axe checks, a PDF leak test) behind one `npm run verify`; eight hooks with their own
  self-test, graded block/ask by artifact owner, a fix mode that locks test files until a human
  lifts it, no agent push ever. Corrected on inspection: the PR screenshots are NOT automated —
  no committed script produces them, they are ad-hoc PNGs committed under docs/screenshots and
  linked as raw blobs on the feature branch (alive only because branches are never deleted);
  the UX skill's "screenshot attached" definition of done is checked by nothing. No CI, no
  CODEOWNERS, branch protection unavailable on the plan; all 19 PRs merged with zero reviews
  while REVIEW.md claims both exist (ANTIPATTERNS 5 drift). Adopted as `[idea]` intake via
  groom, docs-tier or evolutions of shipped features, no new slot (features are 25/25 after
  F-024): (1) the ux-usability lens and docs/domain/web-app.md carry the screenshot-per-changed-
  screen rule and the hermetic e2e pattern, so a UI feature is TOLD to ship screenshots where
  applicable; (2) /af:done puts a `Verified by: <command> → <result>` line and the verdict in
  the PR body; (3) the implementer names the requirement ID in test names; (4) the planning
  skill gains track-shaped plans for multi-human parallelism; (5) /af:auto gains a parallel mode
  — the feature is the unit of parallelism (one branch, one PR, one owns set; disjoint owns is
  the safety test, derivable before spawning), up to `wip_limit` features at once in
  worktree-isolated agents, overlapping features wait for the earlier merge, the human still
  merges; interactive /af:build stays serial because commit approval makes the human the
  bottleneck twice. Rejected by rule: the fix-mode hook (hooks budget = 2, both taken; the
  verify-fix loop already forbids weakening tests in prose — promote on observed abuse);
  within-feature parallel implementers (shared files and branch → merge handling → engine
  code). Full analysis is session work product; this entry is the durable trace.
- 2026-09-26 [decision] ADR-001 "Process by default" accepted (product/decisions/ADR-001-process-
  by-default.md), the first ADR in this repo. Trigger: the human's expectation, stated after the
  septelligence review, that an installed plugin makes Claude work better than plain Claude —
  context discipline, the quality lenses, a review, light documentation — without anyone
  remembering to call a skill; today every one of those sits behind a loop command, and in
  discovery the plugin is honestly "on and off". Decided: (1) the principle enters VISION Values
  and the adopter CLAUDE.md block; (2) discovery runs the light loop on every coding turn by
  default — short proto-plan, lenses inline, test where testable else an `## Untested` ledger
  line (replaces the test-first refusal), fresh-context diff review before the commit, one
  `[proto]` LOG line — with `/af:build "<task>"` as the heavy form the session recommends for
  risky tasks; (3) discovery guarantees the TRACE, not the route: a ~30 LOC fail-closed check
  (source change in a range ⇒ proto-plan or LOG change in the same range) in the discovery CI
  job, a discovery pre-commit git hook (revising F-020 R1's no-hooks choice — a solo developer on
  main has no other wall on this GitHub plan) and a Stop hook; (4) hook budget 2 → 3, and
  ANTIPATTERNS rule 4 now states the rule the number stood for (state-based, readable,
  fail-closed, names its observed failure, enters by promotion rule or ADR); the Stop hook reads
  git state, so the 2026-08-23 "sessions are not work units" objection does not apply — this
  supersedes that entry by human decision, pre-empting the promotion rule and recorded as such;
  (5) af init vendors CODE_QUALITY, SECURITY_PRINCIPLES and the seeded lenses into adopters and
  an always-on lens skill (skills 5 → 6) becomes the lens lines' one home, the implementer
  template pointing at it; (6) formal repos route by intent from the CLAUDE.md block. Rejected:
  a PreToolUse hook blocking edits until a plan exists (position-based), heavy ceremony per
  edit, guaranteeing review by hook (a spawn cannot be forced), keeping "hooks = 2" as a value.
  The budget change itself (checks.py MAX_HOOKS, CLAUDE.md, ci.yml, test_exactly_two_hooks)
  lands in the Stop hook's PR, this ADR being its LOG entry. Work: five `[idea]` lines tagged
  ADR-001, all evolutions (features 25/25).
- 2026-09-26 [decision] Groom: F-024 queued (the only backlog feature; it was unqueued and
  invisible on the dashboard — the live case the Ideas "second clause" line describes); the
  ADR-001 F-020 evolution moved to the top of Ideas as the next promotion. Route decided
  (human, 2026-09-26): the F-020 evolution RE-OPENS the shipped feature — `/af:spec F-020`
  adds the light-loop requirements with a dated Notes entry (shipped_requirements rule), the
  plan commit flips `shipped → in-progress` (status_flip needs an owned file in the diff, which
  the plan's first content commit supplies), then /af:plan, /af:build and /af:done run in full
  and the verifier re-flips it shipped with a fresh review. First re-open of a shipped feature
  in this repo. Rejected: hand-driven `fix(F-020)` commits (the route every earlier evolution
  took — too light for a route rewrite plus a pre-commit hook, a CI check and a checkpoint leg,
  and it skips the plan panel and the verifier); retiring a feature to mint F-025 (no honest
  retirement candidate today). Consequence for the queue: `af backlog queue` holds backlog
  leaf features only, so a re-opened feature is "queued" by its in-progress status, not by a
  Queue line — the dashboard's blocked/in-progress block is where it shows.
- 2026-09-26 [decision] Groom: the three F-023 lens Ideas (simplicity / code-quality split,
  default-on lenses with JIT opt-out, starter docs for every catalog lens) move directly under
  the ADR-001 F-020 evolution as the next promotions, in that order — the split first because
  the other two build on its lens list. Route decided (human, 2026-09-26): ONE re-open of
  shipped F-023 covering all three — `/af:spec F-023` with a dated Notes entry, the plan
  commit flips `shipped → in-progress`, full /af:plan, /af:build, /af:done — started after the
  F-020 evolution ships and when Fable is available (~2026-10-01); not re-opened now. Adopter
  vendoring of the starter docs stays with the ADR-001 F-005 Ideas line. Rejected: queue lines
  (af backlog queue holds backlog leaf features only; F-023 is shipped) and a new feature
  (features budget 25/25).
- 2026-09-26 [decision] Custom LOC budget raised 3000 → 3300 — F-004's evolution batch 1
  (R6, R7, R9, R12) landed at 2991 (+118 against the plan's +86: the scanner and locator
  error paths the panel demanded), and batch 2 (R8, R10, R11) plus the queued F-006
  mini-dashboard evolution (+25) would cross 3000. Raised through the governed path:
  `MAX_LOC` in af_lib/checks.py, the CLAUDE.md budget line, the docs/checks.md budget row
  and this line; sized to cover the two queued dashboard evolutions plus one more of the
  same shape; the next raise needs a deletion list first. The post-v1.1 reserve is
  whatever remains under 3300 after F-006 lands.
- 2026-09-26 [decision] F-020 build switches model mid-feature: Commit 1 (fb596c5, the trace
  check) was built and lens-reviewed on Fable 5.1; Commits 2–4b, the R15 activation checkpoint
  and /af:done run on Opus 5.5 by the human's decision (Fable token budget). The walls (tests,
  af check, gate, CI) are model-agnostic, so the switch changes no guarantee; what is model-bound
  is behaviour evidence, so every checkpoint Notes entry and the acceptance review name the model
  that produced them. A deliberate, logged switch — the opposite of the 2026-08-29 silent reset.
- 2026-10-01 [decision] Groom after the F-020 merge (PR #60): the ADR-001 F-020 evolution Ideas
  line is removed as delivered. The ADR-001 F-004 evolution line is removed whole: its
  '## Untested' dashboard count shipped as F-020 R10, and its 'untraced: N commits' half is
  dropped (human, 2026-10-01) — the F-020 trace wall refuses untraced commits at pre-commit and
  in CI, so the count could only ever show unpushed --no-verify commits. Rejected: re-intaking
  that half as its own Ideas line.
- 2026-10-02 [decision] F-004 evolution (R6–R12: worktree-aware dashboard, `--where` locator,
  empty-queue hint, header `last` fragment, Open-for-you count, PR attribution, removable
  worktrees) ran the full loop — spec evolve, converged plan panel, two lens-reviewed build
  batches, /af:done with the specialist diff panel and the verifier — on a feature that stays
  `shipped`, with no status flip. Rejected: the fix(F-003) PR #27 manual route, too light for
  seven new requirements. The /af:build and /af:done routers refuse a shipped feature, so both
  ran by the human's decision as their manual equivalents (follow-up for F-012 recorded in its
  Notes), diverging from the F-020 re-open precedent of the same week. The verifier took six
  runs to match: run one caught three real R7/R11 defects, the next four found test-strength
  gaps in the August R1–R5 nodes plus two dashboard injection paths (feature ids, finding
  paths), all fixed and pinned. Tradeoffs kept: the base branch is `main` or `master` with no
  config key (honest limit in docs/status.md), and the local-branch scan is bounded by a 3 s
  budget, the gh timeout reused, with a visible cut note rather than a silent truncation. Built
  across Fable 5.1 and Opus 5.5 (the Fable spend limit hit mid batch 2), the review on Opus.
- 2026-10-03 [decision] Fable 5.1 re-verified everything merged 2026-09-25 → 2026-10-02 (PRs
  #53–#67, head d51bcd8) with four fresh-context auditors, one per body: F-020 light loop
  (match), F-023 specialist lenses (match), F-004 dashboard evolution (match), ADR-001 + the
  groom chain (consistent in enforced behaviour, stale in prose). Full suite 134 passed,
  `af check --all --strict` ok, LOG append-only, no AI attribution, every shipped flip one
  commit on its own PR. Fixes land by owning feature — fix(F-004), fix(F-020), fix(F-023), this
  governance PR and one groom PR — never one omnibus. Decided here: (1) a build PR followed by
  a checkpoint-and-flip PR (F-022 #52+#53, F-023 #54+#61) is an accepted shape of
  one-feature-one-PR — the flip stays a single commit over the reviewed sha; CLAUDE.md says
  so. (2) The 2026-09-26 groom entry's re-open route is corrected by F-020's Notes of the same
  day: the spec commit flips shipped → backlog and /af:build flips in-progress with the first
  green content commit — an in-progress feature with unbuilt test nodes is a red wall.
  (3) ADR-001 is amended in its Status block, decision text untouched: decision 5's `ci.yml`
  is a dead reference (MAX_HOOKS, CLAUDE.md, test_exactly_two_hooks are the three places); the
  F-004 work item's untraced count was dropped 2026-10-01; decision 8's token-cost sentence is
  a per-PR consequence, not a standing rule. (4) F-024 owns tests/test_discovery.py too — its
  R1/R6 reverse F-020 R5/R7, so its plan rewrites those with a dated Notes entry. Stale prose
  removed: CLAUDE.md's "until F-008–F-012 ship", VISION's unqualified hook budget 3 (2 until
  the Stop hook lands), BACKLOG's "F-001 is in-progress" (groom PR). Open, not fixed: af init
  vendoring the lens seeds (the ADR-001 F-005 Ideas line — the planning skill's pointer now
  names the plugin's copy, so nothing is dead, but an adopter's named lens stays red until
  /af:plan mints the doc); checkpoint evidence is thin — the F-020, F-022 and F-023 scratch
  repos are deleted and transcripts are the only record, so F-020 R15 leg (a) is weak-form
  only (re-run at the F-006 Stop-hook checkpoint). Recommended, not ruled: a checkpoint commits
  a SHA-bearing Notes line per leg (the F-020 R15 shape) so a later verifier can re-derive it.
- 2026-10-03 [decision] F-024 shipped (plan converged round 2, verifier match @ 3c0627f): graduation is
  two commands under one committed phase — `af init --graduate` OPENS `graduating` (today's graduation
  otherwise unchanged) and, run again, is the FINISH, dropping the phase only when every feature is
  shipped or retired and none unwatched; `init.finish_debt` is the one predicate the dashboard's
  `hardened` line and the finish share, so `open 0` and a refusal never coexist; the open-ID list is
  never capped (features budget bounds it; eliding debt is lying by omission — plan C10 withdrawn by
  three reviewers); `af spec new` is refused while graduating unless `--harvest` and refused on INVALID
  af.json (fail-closed); the harvest sorts by evidence and queues the untested capabilities through a
  groom commit, `/af:done --harvest` skips them by name, and the hardening runs the ordinary loop. The
  activation checkpoint ran all four legs in a scratch repo with fresh sessions and a stand-in human
  (no human approved those commits — flagged in F-024's Notes); it found and fixed forward two harvest
  content-bar gaps (tag as a handoff key; lenses minted without a doc → now `[]`). The build PR carries
  eight `co_change` findings on co-owners whose tests/docs had no honest assertion to gain
  (F-004, F-005, F-007 ×2, F-015, F-021, F-023 ×2) — waived by the human as in PR #60.
- 2026-10-04 [audit] Ran `/claude-api prompt-audit` (Claude Code's bundled prompt-audit procedure,
  on Claude Opus 5.5) over the plugin's prompt surface; report and proposed diff in
  product/audits/2026-10-04-prompt-audit.{md,diff}, nothing applied. Dated prompting patterns:
  essentially none. Real finding: four prompts (verifier, auto-reviewer, done and build routers)
  still pick lenses from the `lenses:` field instead of F-023's effective set — fold into the
  open F-023 branch. Medium: this repo's own F-/LOG IDs inside shipped skills; /af:build's
  unenforced /clear stop. Re-run the audit at each model release or default-model change.
- 2026-10-10 [decision] Milestone "adopter-ready" (plugin 1.0.0 → 1.0.1 at its close — a patch
  number: still in development, the human's call): the aim is that a new project started from a
  GitHub-source install of the plugin runs the whole loop — /af:init, /af:spec, /af:plan,
  /af:build, /af:done — with every input the agents read present in the adopter repo and
  upgradeable through `af init --upgrade`, so a later framework update costs a `.new` merge, not
  rework. Verified 2026-10-10: `af init` vendors none of docs/ANTIPATTERNS.md,
  docs/ARCHITECTURE_PRINCIPLES.md, docs/CODE_QUALITY.md, docs/SECURITY_PRINCIPLES.md or
  docs/lenses/, while the critic, advocate, verifier, specialist and the implementer template
  name them by repo-relative path with no plugin-root fallback, and the planning skill's starter
  copy is labelled "verified for directory-source installs only". Work, in this order, each an
  existing Ideas line routed through the loop (the queue order itself is set by the next
  /af:groom, never here): (1) F-023 merges — checkpoint, /af:done, its LOG entry; (2) ADR-001 ·
  F-005 evolution — the four docs and the fourteen lens starters become managed files
  (byte-copied, skip-on-identical, `.new` on --upgrade), the adopter CLAUDE.md block routes by
  intent, self-verify probes the vendored docs, and its activation checkpoint runs from a
  GitHub-source install in a fresh repo; (3) the worktree-per-session route text; (4) the F-006
  dashboard next: line clauses plus DX extra (1), the checker-behind-plugin flag; (5) the F-002
  dead-reference check. Closes when a fresh repo passes (2)'s checkpoint and this LOG gains the
  "1.0.1 tagged" line; the version bump rides the closing PR. Standing rule from then on: a
  shipped feature that changes plugin-visible behaviour bumps `.claude-plugin/plugin.json` in
  its own PR — text-tier until the F-002 check learns it. Deferred past the milestone: /af:auto
  parallel mode, PyPI packaging, the app-store workflow, track-shaped plans, the playbook
  comparison, screenshot evidence.
- 2026-10-10 [decision] F-023 R9(c), the merged-pass question, decided by the human from the
  measurement (feature Notes, checkpoint legs d/a/b and Commits 5–6): keep one specialist per
  lens; control cost per project, never in the plugin. Measured: a pass spawns one reviewer per
  effective lens (7 to 9 at the defaults) and any reject re-spawns all of them; the checkpoint
  alone ran ~120 spawns / ~5.3M subagent tokens, almost all on the session model because
  subagents inherit it. On the same diff a Fable specialist cost 36–160k tokens and a Sonnet one
  22–24k with equivalent verdicts. Rules (human, 2026-10-10, in conversation):
  (1) model choice is per project and changes over time, so the plugin names no model; the next
  work item is an optional per-role model map in product/af.json, absent = every subagent
  inherits the session model; (2) reviewers advise and the session model has the last word: the
  session synthesizes findings and decides dispositions, and the verifier, the one writer of the
  verdict, runs on the session's model by default; (3) until the map exists, sessions pass the
  model by hand: Sonnet for every subagent in scratch or checkpoint runs, never the session's
  most expensive model there; Opus for the security lens, the critic and complex or real-world
  reviews; cheaper models for the narrow lenses. This repo's product/af.json now sets its lens
  set to simplicity, code-quality, testing, security (resilience, performance, type-safety
  dropped for framework work here only). The human accepted the stand-in checkpoint run as
  R5/R9's outcome. Follow-ups for /af:groom: the af.json model map; the done panels' approve-level
  notes (effective_lenses reads af.json per call; the af.json key set restated in gate.py;
  test_default_lenses_resolve bundles ~40 behaviours; the stale Run 2 placeholder in the F-023
  plan's Review; the frozen v1 plan copy near the no-mirror rule).
- 2026-10-11 [decision] Groom after F-023 (PR #78): the adopter-ready milestone (LOG 2026-10-10)
  is ordered at the top of ## Ideas — (2) ADR-001 · F-005 vendoring, (3) the worktree-per-session
  rule with the 'feature not on this branch' route text beside it, (4) the F-006 mini-dashboard,
  next: line clauses, DX extras and truncation marker, (5) the F-002 dead-reference check — as
  Ideas order, not Queue lines: `af backlog queue` holds backlog leaf features only and all four
  are evolutions of shipped features (same reason as the 2026-09-26 groom); each enters the loop
  via `/af:spec F-NNN`. Follow-ups placed right after: the af.json per-role model map, F-023's
  approve-level notes, prompt-audit finding 2 (finding 3 is the existing F-012/F-013 precondition-4
  line, not duplicated), and a groom-commits-in-feature-PRs idea that would reverse a hard rule
  and needs its own decision. Struck as delivered by F-023: the code-quality split, default-on
  lenses and the fourteen lens starters (their adopter vendoring stays in the F-005 line); struck
  as absorbed by milestone (2): the interim plugin-path route text; the prompt-audit re-run line
  re-entered with its stale "high finding belongs to F-023's open branch" clause corrected.
- 2026-10-11 [decision] Custom LOC budget raised 3300 → 3400 for the F-005 adopter-docs
  evolution — measured 3296 at d788a0b (`checks.total_loc`; the feature file's "3115/3300"
  predates the F-023 and F-004 merges), estimated ~+91 (init.py +~90 for the doc classes,
  seeds, probes and the CLAUDE.md.new window; gate.py +1; round 2's `_own_docs` +1;
  checks.py 0) → ~3388. Raised through the governed path: `MAX_LOC` in af_lib/checks.py, the
  CLAUDE.md budget line, the docs/checks.md budget row and this line; the F-002 test that
  pins the cap now derives it from `MAX_LOC`, so a raise never again edits a literal. Sized
  to this feature's need only: milestone items (4) F-006 and (5) F-002 bring their own raise
  or deletion in their own plans. The deletion list the 2026-09-26 line demanded, from the
  drill over F-005's own files: (a) init.py's pre-trace-wall `note: ci.yml lacks the
  af-trace-check step` branch (3 LOC) and (c) `_probe_bin_af`'s list shape (~2 LOC) are
  deleted in the build commit; (b) `_run_test_once` and its `ran_test` plumbing (~20 LOC)
  is an F-020 evolution, tracked as an Ideas line by the next groom PR. Fallback: a build
  total above 3400 reds the wall on `budgets` and the human chooses between a second
  governed line and a deletion — never a silent second raise.
- 2026-10-11 [decision] F-005 evolution, three doc classes (plan converged 2026-10-11,
  product/plans/F-005-plan.md): framework development and adopter usage are distinct, so
  the docs the agents read travel with `af init` in three classes. MANAGED — generic body,
  framework-maintained, skip-on-identical, `.new` on --upgrade: docs/CODE_QUALITY.md,
  docs/SECURITY_PRINCIPLES.md, docs/ARCHITECTURE_PRINCIPLES.md, docs/spec-format.md; the
  body is the source doc minus its `<!-- af:framework -->` … `<!-- /af:framework -->`
  spans (marked in this commit: the closed-list, byte-cap and context-budget preambles, and
  spec-format's pytest sentence), derived at copy time from the plugin's docs/ beside
  bin/af, never a committed second copy. SEEDED once, then project-owned and never staged
  by --upgrade: an adopter docs/ANTIPATTERNS.md carrying the review-loop rules 8–10 under
  their framework numbers, and every lens starter under docs/lenses/ with its ## Project
  specifics reset to the placeholder. NOT SHIPPED: the framework's own ANTIPATTERNS as
  written (rules 1–7 and 11–14 govern building enforcement), the spans, docs/domain/
  (platform docs stay JIT in the adopter). Frontmatter cannot carry a span, so the three
  principle docs' purpose: fields are written adopter-true; spec-format's two stale
  phrases (the "lands with F-003" clause; "this repo seeds its starters …
  tests/test_lenses.py names which exist") are truth fixes, not spans.
- 2026-10-11 [decision] F-023's interim plugin-path route sunset executed (F-005 build, the
  milestone's item (2)): the planning skill's starter-copy clause — COPIED from
  `"${CLAUDE_PLUGIN_ROOT}"/docs/lenses/<slug>.md`, labelled 'verified for directory-source
  installs only' — its 'until F-005 vendors the starters' cost sentence and both skills'
  plugin-root catalog pointers are deleted, not kept alongside: `af init` seeds every starter
  and installs docs/spec-format.md, so the planning and spec-writing skills read the catalog
  and the starters at their repo paths and a missing starter is a deleted seed, restored by
  rerunning the plugin's `af init`, never a hand copy. The R9 structural pin
  (tests/test_init.py::test_no_plugin_root_doc_reads) holds the plugin-root doc read to
  commands/init.md and commands/kickoff.md, every docs/ path under skills/, agents/, commands/
  and hooks/ to the installed footprint, docs/domain/ or the plan's ruled exemption list, and
  every ANTIPATTERNS number to 8–10 plus the two rationale pointers (implementing's 4, plan.md's
  6) the groom PR tracks; the planning skill's 7 became prose. Per-skill halves ride F-009/F-022's
  and F-008's tests (co-change genuine, not waived); docs/workflow.md is the docs half.
- 2026-10-11 [decision] Correction to the 2026-10-11 LOC-raise line above: deletion (a) — init.py's
  pre-trace-wall `note: ci.yml lacks the af-trace-check step` branch — was KEPT, not deleted:
  tests/test_discovery.py asserts the note and docs/adoption.md documents it, both F-020's
  (F-005 Notes, 2026-10-11). Its deletion joins the `_run_test_once` F-020 evolution the
  groom PR tracks; (c) was deleted as stated. LOC stands at 3398/3400 with (a) in. Found by
  the F-005 /af:done simplicity lens and verifier (mismatch review 85b59b6).
- 2026-10-12 [decision] Model switch point Fable 5.1 → Opus 5.5 at f7498b2 (branch
  f-005-checkpoint), by the human's decision (Fable usage credits exhausted). Fable-produced up
  to here: F-005's plan, build Commits 0–2, checkpoint legs (a)–(f), the /af:done specialist
  panel and verifier mismatch review (85b59b6) and the R4 fix (f7498b2) with its four lens
  approvals. The /af:done re-run's specialist panel died on the credit limit with no verdicts —
  no review exists over f7498b2. Everything after f7498b2 runs on Opus 5.5 and names the model in
  its checkpoint Notes and acceptance reviews (the 2026-09-26 rule). Fable returns on or after
  2026-10-16 and re-verifies every Opus-produced commit and merge since f7498b2 with
  fresh-context auditors, one per feature body; fixes land one PR per owning feature (the
  2026-10-03 precedent).
- 2026-10-17 [decision] Groom after F-005 (PRs #80 and #81, shipped at bbd4890, verifier match @
  93a0ed1 on Fable after the Opus window f7498b2..a889436): milestone item (2) struck from ## Ideas
  as delivered, so the worktree-per-session rule (item 3) now heads the list. Intake of the three
  Ideas lines the F-005 plan deferred to this groom (§Commits step 4: the `_run_test_once` and
  trace-note deletions as one F-020 evolution, formal `af init` scaffolding `VISION_SKEL` as
  another, the ANTIPATTERNS 4/6 rationale pointers as an F-012/F-009 fix) plus the follow-ups
  from F-005's Notes and the match review (fail-closed and naming gaps in init.py, test
  hardenings, the vendored lens manifest, the SECURITY_PRINCIPLES purpose line, F-002's
  docs/checks.md row, F-023's SyntaxWarning, F-013's headless background-wait ceiling), placed
  right after the milestone block in that order. The af.json per-role model map moved to the head
  of the follow-ups: the human reiterated on 2026-10-17 ("don't use fable for mundane tasks")
  after a Fable session let five subagents inherit the session model — LOG 2026-10-10 rule 3 binds
  the main session's spawns too, and the map is the structural fix. Next: milestone item (3), the
  worktree-per-session route text; the plugin.json 1.0.1 bump waits for the milestone's close.
- 2026-10-17 [decision] Groom after the F-012 worktree-rule checkpoint (leg (c) of its plan, run with the branch loaded via --plugin-dir): the five follow-up lines the F-012 build recorded — three deferrals of the worktree rule (cross-machine resume, squash-merged leftovers, the contributor-branch author check), F-013's CI-mode/auto best-effort label, and the F-015/F-005 .gitignore template line — taken into Ideas beside the F-005 follow-ups; nothing reordered otherwise.
- 2026-10-18 [decision] F-006 mini-dashboard evolution (R6–R12), LOC budget raised 3400 → 3600
  provisionally through the governed path (af_lib/checks.py `MAX_LOC`, the CLAUDE.md budgets
  line, the docs/checks.md budget row, this line). Measured 3398 at 0030eda; the plan's §10
  estimate is ≈ +146, itemised per requirement: R6 +47, R7 +41, R8 +1, R9 +20, R10 +14, R11 +12,
  the derive/render split +14, deletion (c) −3. Of these ≈ +17 is panel-review-caused: the
  payload's second guard +3, the id + charset guard +5, the push facts/decision split +4,
  `_route_cmd` and `_manifest` as single owners +5. Why the LOG 2026-09-26 sizing of +25 became
  +146: R7's precedence spec (2026-09-26, extended 2026-10-18) postdates that sizing entirely.
  The number is provisional: the /af:done commit TIGHTENS it to the measured build total rounded
  up to the next multiple of 10 (a second LOG line then), so no estimation margin survives the
  PR. Deletion list beside it: (c) the `(F-006 pending)` suffix is executed in Commit 3b; the
  F-004 R6 `--verbose` per-record block (`/af:spec F-004`) and guard category (e) (an F-006 fix
  follow-up) are tracked for the human. Fallback as LOG 2026-10-11: a build total above 3600
  reds the wall on `budgets`, the human chooses between a second governed line and a deletion,
  never a silent second raise.
- 2026-10-18 [decision] Custom LOC budget raised 3600 → 3620 provisional — the second governed
  line the 2026-10-18 raise above reserved for the human: the F-006 build measured 3608 at
  Commit 5 (Commit 4 landed +87 against the plan's +55 — the panel-demanded id and charset
  guards, the ref-plan reads moved inside the budgeted scan, the push facts/decision split;
  Commit 5 +85 against +70 — hook.py's two guards and the manifest and pairs readers). The
  simplicity lens searched the unit for a genuine deletion and found none; hook.py carries
  one-line docstrings and no duplication. Chosen by the human (2026-10-18) over the one
  deletion of matching size, F-004 R6's `--verbose` per-record block, which is a shipped
  behaviour and needs `/af:spec F-004` first. Same governed path (`MAX_LOC`, the CLAUDE.md
  budgets line, the docs/checks.md row, this line); the /af:done commit still TIGHTENS the cap
  to the measured build total rounded up to the next multiple of 10, so neither provisional
  number survives the PR.
- 2026-10-19 [decision] Custom LOC budget tightened 3620 → 3610 at F-006's /af:done — the
  tightening both 2026-10-18 provisional lines promised: the build total measured 3608 at
  fc54ef3 (`af_lib.checks.total_loc`, the counter the wall runs), rounded up to the next
  multiple of 10, so no estimation margin survives the PR; room left is 2 lines. Same governed
  path (`MAX_LOC`, the CLAUDE.md budgets line, the docs/checks.md row, this line). The route
  itself is the F-012 2026-09-26 follow-up shape, run by hand: F-006 stays `shipped`, the
  verifier re-reviews R1–R12 at the head that includes this commit and rewrites the acceptance
  review, no flip — the gate's reviewed-sha freshness then holds for the evolved spec.
- 2026-10-19 [decision] F-006 mini-dashboard evolution (R6–R12) re-verified `shipped` at 50066a8
  (verifier: match, R1–R12, every test node red under a mutation probe) — the plan's Commit 8
  line. Shape as built: one `af status --hook <plugin-root>` run per session start, two pure
  renders over the same derived state (`status.derive` → `status.render` for additionalContext,
  `status.brief` for the three-line systemMessage); `af_lib/hook.py` is the one module that
  knows Claude Code's hook JSON and the vendor boundary (plugin version from its own
  `.claude-plugin/plugin.json`, the byte compare of `bin/af` + `af_lib/*.py`); a vendored
  checker that predates `--hook` (rc 2) is answered by the plugin's own checker, not a hint or a
  legacy path; the context cap is 8000 chars with a visible marker inside the delimiters;
  deletion (c), the `(F-006 pending)` suffix, executed. Logged tactical tradeoff (plan A2): the
  vendored-file pair rule has two homes, `init._vendor_pairs` and `hook._pairs` — parameterising
  `init.py` would have pulled four owners' tests and docs (F-005, F-015, F-020, F-024) into the
  PR; the drift is pinned by one tripwire in tests/test_hooks.py; the code-quality and
  simplicity lenses at /af:done named it again, deferred to the next evolution that touches
  init.py. Tracked deletion candidates (ANTIPATTERNS 12), with routes: F-004 R6's `--verbose`
  per-record block (+8) → `/af:spec F-004`; the guard's category (e) → an F-006 fix follow-up,
  first-deletion candidate if noisy. Hand-offs to the next `/af:groom` as Ideas lines: the
  wiring-probe recurrence (the probe line names the value it saw beside the fix command — F-006
  Notes 2026-10-18); R7 row 6 for a `shipped` evolution with a plan at the ref (plan r2C7, a
  spec evolution of R7); the fresh adopter's unqueued backlog feature, where the dashboard reads
  `unqueued F-001 → /af:groom` but the brief's next: line reads `queue empty` (checkpoint leg
  (b)); the test-splitting and pinned-literal notes of the testing lens. Route deviation,
  named: the plan bundled tighten, review and this line in one commit; the completing skill's
  freshness guard admits exactly one path (the feature file) in the review commit, so the
  sequence landed as three commits — tighten 50066a8 (reviewed head), review 9888bf3, this
  line — reviewed-sha freshness unaffected since LOG.md is owned by no feature. The local gate preview
  (`af check --gate origin/main...HEAD`) also found the plan's §11 co-change map short one owner
  of `af_lib/cli.py`: F-021 — the range adds the `status --hook` option and touches no kickoff
  path, so this commit carries the `Sync-Waived: F-021 all` trailer the gate asks for.
- 2026-10-19 [decision] Groom after F-006 (PR #85, the mini-dashboard evolution re-verified
  `shipped` at 50066a8): milestone items (3) and (4) struck from ## Ideas as delivered — the
  worktree-per-session rule (F-012 R6, PR #83) with the 'feature not on this branch' route
  text (its lookup half is F-004 R7 `af status --where` plus F-006 R7 row 6, and the rule
  itself enters the branch's worktree, so no separate route text remains), the F-006
  mini-dashboard and its next: line clauses, the DX extras (1)–(4) (F-006 R9/R10, F-004
  R9/R10), and the context cap with the description-tax line (R11/R12). Milestone item (5),
  the F-002 dead-reference check, now heads the list; the af.json per-role model map keeps
  its place below it (LOG 2026-10-17). Intake of nine lines placed right after them: the four
  hand-offs of the F-006 /af:done line (the wiring-probe recurrence, R7 row 6 for shipped
  evolutions, the unqueued backlog feature missing from the brief, the testing lens's
  splitting and pinned-literal notes — the last two recovered from the done session's panel
  output, since lens notes at /af:done leave no git trace beyond the LOG summary); the two
  build-time cross-feature findings in F-006's Notes (F-001's Unicode-digit ids, F-020's
  quotePath WIP miss); the tracked deletion candidates beside the two-homes pair rule; and two
  F-012 Notes follow-ups the 2026-10-17 grooms predate (F-011's wall against CI's full suite,
  the interview-mode naming corner). Nothing reordered otherwise. Next: `/af:spec F-002`
  (milestone item 5), then the 1.0.1 bump PR at the milestone's close.
- 2026-10-19 [decision] F-002 evolution (R7–R9): custom LOC budget raised 3610 → 3720
  (`MAX_LOC` in af_lib/checks.py, CLAUDE.md's Budgets line, docs/checks.md's row), provisional.
  Measured 3608 at 96e08cb; the plan's prototype with R7 + R8 untrimmed measured 3692, so the
  raise takes 28 lines of margin where F-006's provisional took none and needed a second line.
  Tightening promise: at `/af:done` the limit drops to the measured build total rounded up to
  the next multiple of 10, with its own LOG line (the F-006 route, 2026-10-18 → 2026-10-19).
  Tracked deletion candidates are queued work, not hoped-for: the 2026-10-19 BACKLOG Ideas
  line "Tracked deletion candidates (ANTIPATTERNS 12)…" carries both with routes — F-004 R6's
  `--verbose` per-record block (+8) → `/af:spec F-004`; `hooks/pretool_guard.sh` category (e)
  → an F-006 fix follow-up. This PR deletes none of them. Hand-offs for the next groom, not
  edited here (their owners are not co-changed in this PR): docs/CAPABILITIES.md's two stale
  counts ("Exactly 2 hooks", "8 commands, ≤8 skills, 3 agents"; lines ~92 and ~106) and
  docs/spec-format.md's stale lenses clause ("`/af:plan` generates a missing doc JIT"). The
  human approves the number at the PR.
- 2026-10-20 [decision] Custom LOC budget tightened 3720 → 3710 at F-002's /af:done — the
  tightening the 2026-10-19 provisional line promised: the build total measured 3707 at
  e5d05ec (`af_lib.checks.total_loc`, the counter the wall runs), rounded up to the next
  multiple of 10; room left is 3 lines, 13 of the raise's 28-line margin unused. Same governed
  path (`MAX_LOC`, the CLAUDE.md Budgets line — now pinned to the constant by R9's
  `test_claude_budgets_line_pinned` — the docs/checks.md row, this line); this commit is the
  first `MAX_*` change R8's budget_raise leg gates live, satisfied by this line's growth. Route
  as F-006 (2026-10-19): F-002 stays `shipped`, the verifier re-reviews R1–R9 at the head that
  includes this commit and rewrites the acceptance review, no flip. The LOG line rides the
  tighten commit itself this time (F-006's landed as a third commit); the review commit carries
  the feature file alone, as the completing skill's freshness guard admits.
- 2026-10-20 [decision] 1.0.1 tagged — the adopter-ready milestone (2026-10-10) closes.
  `.claude-plugin/plugin.json` 1.0.0 → 1.0.1, the patch number the human chose; the tag
  `v1.0.1` sits on this commit once merged (the v1.0.0 precedent, 2026-08-31). Both closing
  conditions met: F-005's evolution checkpoint leg (a) passed from a GitHub-source install in a
  fresh repo (F-005 Notes 2026-10-11, PRs #80/#81), and the five items landed in order — F-023
  (PR #78), ADR-001 · F-005 (PRs #80, #81), the worktree-per-session route = F-012 R6 (PR #83),
  the F-006 mini-dashboard (PR #85), the F-002 dead-reference check with the budget-raise gate
  and derived counts (PR #87, cdc75c7). No behaviour changes ride this commit — a milestone
  marker; from here the standing rule of 2026-10-10 applies: a shipped feature that changes
  plugin-visible behaviour bumps plugin.json in its own PR. Still deferred past the milestone,
  unchanged: /af:auto parallel mode, PyPI packaging, the app-store workflow, track-shaped plans,
  the playbook comparison, screenshot evidence. Next: /af:groom (post-F-002 hand-offs).
- 2026-10-20 [decision] Groom after F-002 (PR #87, the R7–R9 evolution re-verified `shipped` at
  60d4dd4, merged cdc75c7) and the 1.0.1 bump (PR #88): milestone item (5) struck from ## Ideas
  as delivered, with it the docs/checks.md lenses-row feedback line PR #87 fixed. Intake of six
  lines from the /af:done hand-offs, placed by the human (2026-10-20) in the slot the post-F-006
  groom used — after the deletion-candidates line, before F-011's full-suite line: the two
  stale-docs hand-offs the 2026-10-19 LOG line named (docs/CAPABILITIES.md's counts → NFR-001,
  docs/spec-format.md's JIT clause → F-001); the F-004 status test for the verbs pass-through;
  the F-002 fix follow-up (shared control-character class, surrogate names, the budget_raise
  value echo, SPAN_CLOSE as a fourth marker home); the F-002 tests feedback (R5's substring
  pin, two packed test functions). The sixth sits under the wiring-probe line it answers: the
  rewriter is named — Claude Code's EnterWorktree sets the hooks-path config key to the main
  checkout's absolute .githooks, reproduced twice this session (the plugin-1-0-1 and
  groom-post-f-002 worktrees), hooks running throughout; F-006 R5's probe is what reads it as
  'not wired'. The model map (F-023 follow-up) heads the list. Nothing queued: the queue holds
  backlog-status features only and none exist; the next feature enters through /af:spec from
  the Ideas head, the human's pick.
- 2026-10-20 [decision] F-010 evolution (R6–R7, the Ideas split and origin on intake): custom
  LOC budget raised 3710 → 3780 (`MAX_LOC` in af_lib/checks.py, CLAUDE.md's Budgets line,
  docs/checks.md's row), provisional. Measured 3707 at 3e94cae; the plan's estimate for the
  origin flag, the `## Follow-ups` writer and the counts line is ≈+55 (≈3762), with 18 lines
  of margin for the build's measured shape (F-010 v1 overshot its estimate by 22%).
  Tightening promise: at `/af:done` the limit drops to the measured build total rounded up
  to the next multiple of 10, with its own LOG line (the F-002 route, 2026-10-19 → 2026-10-20).
  Tracking anchor for the deletion list (ANTIPATTERNS 12): the BACKLOG Ideas line "Tracked
  deletion candidates (ANTIPATTERNS 12)…" — F-004 R6's `--verbose` per-record block (+8) →
  `/af:spec F-004`; `hooks/pretool_guard.sh` category (e) → an F-006 fix follow-up — survives
  this PR and moves to `## Follow-ups` by judgment at the migration groom; this PR deletes
  none of them, and the build's simplicity pass pays LOC back inside af_lib/backlog.py where
  it can (measured in the build commit). The human approves the number at the PR.
- 2026-10-20 [decision] Custom LOC budget stays 3780 at F-010's /af:done — the tightening the
  2026-10-20 provisional line promised resolves to no change: the build total measured 3774 at
  41e4d4a (`af_lib.checks.total_loc`, the counter the wall runs; +67 against the plan's ≈+55,
  the implementer having already shortened its docstrings), and 3774 rounded up to the next
  multiple of 10 is the provisional 3780 itself; room left is 6 lines. `MAX_LOC`, CLAUDE.md's
  Budgets line and docs/checks.md's row are therefore untouched here and R8's budget_raise leg
  has nothing to fire on; this line is the record the promise asked for. Route as F-002
  (2026-10-20): F-010 stays `shipped`, the verifier re-reviews R1–R7 at the head that includes
  this line and rewrites the acceptance review, no flip, the migration groom recorded PENDING.
- 2026-10-21 [decision] Groom after F-010 (PR #90, the R6–R7 evolution re-verified `shipped` at
  7d4095e) — the migration the plan's Commits § 4 scheduled, stacked on #90's branch because it
  needs the new sweep. Sweep: 44 lines moved to the new `## Follow-ups` by grammar, the first
  real counts line `ideas 34 · human 0 · agent 0 · unmarked 34 · follow-ups 44`. Hand edits
  under the router's new step-4 clause, each for the human to confirm or amend at the PR:
  (1) origin brackets on the 24 lines that stay in Ideas — `[human]` on the six the 2026-10-20
  census named (the per-role model map, the structured-question commit approvals, the
  statusLine bar, /af:auto parallel mode, PyPI packaging, the first adopter's kickoff report),
  `[agent]` on the other eighteen; the five old-repo carry-overs (T-0029, T-0040, T-0062,
  T-0092, old F-040) and the nine review adoptions (the ECC boundary clause, the Stop hook, the
  always-on lens skill, the four septelligence lines, the playbook comparison, the prompt-audit
  rerun) are marked `[agent]` and are the human's to upgrade — the burden of claiming human
  origin stays with the human (plan security-2); (2) eleven lines moved to `## Follow-ups` by
  judgment, quality debt agents filed without the grammar's prefix: the tracked deletion
  candidates, the F-002 fix follow-up, F-005's fail-closed gaps and vendored lens manifest, the
  prompt-audit finding 2, the four F-013/F-014/F-015 re-review bugs, the 2026-09-13 security
  scan LOW, the F-020 discovery-route follow-up; (3) one grammar collision reworded: the human's
  model-map line began `follow-up for F-023:` and moved by grammar — its prefix is now
  `F-023 evolution —` so it lives in Ideas (never an allow-list; the same rule R7's dead_refs
  applies to prose). Follow-ups lines keep their legacy shape (all agent-filed; the counts line
  counts Ideas only). After the edits the rerun is a no-op: `ideas 24 · human 6 · agent 18 ·
  unmarked 0 · follow-ups 54`. Activation (F-010 Notes 2026-10-21): steps 1 and 4 of the new
  router text fired live; step 2's `--origin` intake awaits the next groom that takes a line
  in. Nothing queued; the Ideas head is the model map, the human's line.
- 2026-10-21 [decision] F-023 evolution (R10–R12, the per-role model map): custom LOC budget
  raised 3780 → 3810 (`MAX_LOC` in af_lib/checks.py, CLAUDE.md's Budgets line, docs/checks.md's
  row), provisional. Measured 3774 at 5cdc1ab; the plan's estimate for the validator, the
  `--fast` finding and the gate's key is ≈+25 (≈3799), with 11 lines of margin. Tightening
  promise: at `/af:done` the limit drops to the measured build total rounded up to the next
  multiple of 10, with its own LOG line (the F-002/F-010 route). Tracking anchor for the
  deletion list (ANTIPATTERNS 12): the BACKLOG line "Tracked deletion candidates (ANTIPATTERNS
  12)…", now under `## Follow-ups` since the 2026-10-21 migration groom — F-004 R6's `--verbose`
  per-record block (+8) → `/af:spec F-004`; `hooks/pretool_guard.sh` category (e) → an F-006 fix
  follow-up; this PR deletes none of them. The human approves the number at the PR.
- 2026-10-21 [decision] This repo's per-role model map seeded in product/af.json (F-023 R11's
  seed, the mechanism of R10): critic, advocate, implementer, fix, auto-reviewer and retro run on
  `opus`; the specialists on `sonnet` with `specialist.security` on `opus`; research and
  harvest (scratch-class work) on `sonnet`; the verifier absent — the session model, rule 2 of
  2026-10-10 ("the session has the last word"). The values are the human's rules of 2026-10-10
  (rule 3: Sonnet for scratch and the narrow lenses, Opus for security, the critic and complex
  reviews) and 2026-10-17 ("don't use fable for mundane tasks") made a committed project
  setting; rule 3's "until the map exists, sessions pass the model by hand" clause is retired
  by this line — a spawn site reads `models` and passes it, absent = the session model, a
  refused model is a stop, never a retry without it. The human amends the values at the PR;
  a later change is an af.json edit with its own decisions line (the gate's rule).
- 2026-10-21 [decision] Custom LOC budget stays 3810 at F-023's /af:done — the tightening the
  2026-10-21 provisional line promised resolves to no change: the build total measured 3807 at
  1ae4f66 (`af_lib.checks.total_loc`, the counter the wall runs), next multiple of 10 = 3810,
  the provisional itself; room left is 3 lines. `MAX_LOC`, CLAUDE.md's Budgets line and
  docs/checks.md's row untouched; this line is the record. Route: the evolve shape (the
  F-002/F-006/F-010 precedent) — F-023 stays `shipped`, the verifier re-reviews R1–R12 at the
  head that includes this commit and rewrites the acceptance review, no flip.
- 2026-10-22 [decision] F-005 evolution (R10–R13, the status bar): custom LOC budget
  raised 3810 → 3960 (`MAX_LOC` in af_lib/checks.py, CLAUDE.md's Budgets line, docs/checks.md's
  row), provisional. Measured 3807 at 24692c9; the plan's estimate for af_lib/bar.py (≈75), the
  subcommand and the init flag in cli.py (+14), the pure settings merge in init.py (+24) and
  the three shared helpers in status.py (+12) is ≈+125 (≈3932), the margin sized by the F-006
  Commit 5 undercount (40 % on the new module). Tightening promise: at `/af:done` the limit
  drops to the measured build total rounded up to the next multiple of 10, with its own LOG
  line (the F-002/F-010/F-023 route); a build commit above the cap stops and asks for a
  second governed line, never trims docstrings or drops a segment. Tracking anchor for the
  deletion list (ANTIPATTERNS 12): the BACKLOG line "Tracked deletion candidates (ANTIPATTERNS
  12)…" under `## Follow-ups` — F-004 R6's `--verbose` per-record block (+8) → `/af:spec
  F-004`; `hooks/pretool_guard.sh` category (e) → an F-006 fix follow-up; this PR deletes
  none of them, and replaces `brief`'s inline in-progress count, `_position`'s inline blocked
  test and `_discovery_derive`'s inline Open ledger with the shared helpers. The human
  approves the number at the PR.
- 2026-11-05 [decision] Custom LOC budget stays 3960 at F-005's /af:done — the tightening the
  2026-10-22 provisional line promised resolves to no change: the build total measured 3959 at
  dcba3ac (`af_lib.checks.total_loc`, the counter the wall runs), next multiple of 10 = 3960,
  the provisional itself; room left is 1 line. `MAX_LOC`, CLAUDE.md's Budgets line and
  docs/checks.md's row untouched; this line is the record. Route: the evolve shape (the
  F-002/F-006/F-010/F-023 precedent) — F-005 stays `shipped`, the verifier re-reviews R1–R13 at
  the head that includes this commit and rewrites the acceptance review, no flip. The two
  cross-feature literal pins the build met (F-002's subcommand registry, F-024's init-output
  prefixes) were edited by the session inside the unit, one token each, recorded on F-005's Notes.
- 2026-11-05 [decision] Milestone "hands-off loop" — the second milestone; adopter-ready closed
  2026-10-20. The aim: the human's part of the loop shrinks to merging PRs and answering
  `blocked:` questions — two or three features in flight at once, every commit decision reaching
  the human through the structured question tool, and the evidence a merge needs carried in the
  PR body. Work, in this order, each an existing Ideas line placed at the head of ## Ideas by this
  groom (evolutions of shipped features enter via `/af:spec F-NNN`, the 2026-10-11 pattern):
  (1) the F-021 kickoff-after-init bug; (2) DX (5) structured commit proposals, with the F-012
  requirement-ID-in-test-names line and the F-011 Verified-by PR-body line beside it — the same
  route text; (3) the F-011/F-012 verify-fix boundary clause, landed before anything runs
  unattended; (4) F-013 /af:auto parallel mode; (5) PyPI packaging — its re-entry condition (a
  second external adopter) waived by the human 2026-11-05 ("let's do all"). The three
  agent-originated lines in (2) and (3) were adopted by the human in conversation 2026-11-05 from
  the session's proposal and re-marked `[human]` (the origin rule: a proposal the human adopted).
  Struck as delivered: DX (7) and its sandbox constraint (F-005 R10–R13, PR #94, the R13
  checkpoint passed on the host and inside sbx 2026-11-05) and the init-scaffolding feedback line
  (init writes the VISION skeleton and vendors ANTIPATTERNS since ADR-001 · F-005, PRs #80/#81).
  Closes when the five land and this LOG gains a "milestone 2 closed" line; the version at close
  is the human's call then — the 2026-10-10 standing rule bumps plugin.json per plugin-visible
  feature regardless. Autonomy: the human authorized this session on 2026-11-05 to carry the items
  through the loop without a per-commit prompt for as long as its model budget lasts ("work
  autonomously for as long as there are fable credits") — a standing approval recorded here, not
  left in conversation; `manual: true` requirements still wait for the human, and each item's PR
  is stacked on the previous one's head because every one appends to this file.
