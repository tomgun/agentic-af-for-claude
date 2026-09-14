---
platform: cli-tool
generated: 2026-09-13
model: claude-fable-5-1
sources: ["Command Line Interface Guidelines, clig.dev (WebFetch 2026-09-13)", "POSIX.1-2017 XBD ch. 12 Utility Syntax Guidelines, pubs.opengroup.org (WebFetch 2026-09-13)", "GNU Coding Standards CLI conventions and sysexits(3) (model knowledge; gnu.org fetch rate-limited)", "model knowledge — claude-fable-5-1"]
---
# CLI tool — domain knowledge

## Correctness

- Exit codes are the API: 0 on success, a documented non-zero code per
  failure class — ONE table, whichever the tool already speaks (sysexits
  64/78, or plain 1 plus the parser's 2), never two mixed — stable across
  releases — a tool that prints FAIL and exits 0 is broken for
  every git hook and CI step that calls it.
- Data on stdout, everything else on stderr: progress, warnings, and logs
  never enter the stream a pipe consumes; `tool | jq` must parse.
- Parse per the POSIX Utility Syntax Guidelines: `--` ends options, `-`
  means stdin/stdout, options before operands, no optional option-arguments;
  use argparse/click, clap, or cobra, never hand-sliced argv, and reject
  unknown flags with a usage error (exit 2 argparse, 64 sysexits).
- Detect TTY per stream with isatty(): colour, spinners, and prompts only
  when that stream is a terminal; honour NO_COLOR (set and non-empty),
  TERM=dumb, and --no-color; a non-TTY stdin never prompts — exit non-zero
  with a hint to pass --yes instead of hanging CI.
- Handle SIGINT and SIGPIPE deliberately: on Ctrl-C say so at once, run a
  bounded cleanup, exit 130; restore SIGPIPE default or catch
  BrokenPipeError so `tool | head` ends quietly, not with a traceback.
- Fixed precedence: flags > environment > project config > user config
  ($XDG_CONFIG_HOME/<tool>, default ~/.config) > defaults — and a tool whose
  config is committed, agent-instructing project state has NO env or user
  tier at all (a value settable outside git is a second truth); refuse to
  run on an unreadable or invalid config file — never fall back silently.

## Performance targets

- Cold start ≤ 100 ms for `--version`, `--help`, and completion (hooks and
  prompts call these constantly) — measure with `hyperfine --warmup 3
  --runs 20 'tool --version'`; in Python locate the cost with `python -X
  importtime` and defer heavy imports into the subcommand that needs them.
- First output within 100 ms for any command that runs longer than 1 s
  (clig.dev): name the work on stderr before starting; a progress bar (tqdm,
  indicatif) only when stderr is a TTY.
- A stated throughput target for the main command on the CI runner class
  (e.g. a whole-repo check over 10k files in < 2 s), asserted by a timed
  test that fails at 2× the budget — not a number in a README.
- Bounded footprint: single static binary, or `pipx install` with a
  dependency ceiling audited in CI (`pipdeptree`, `cargo tree`) — every
  runtime dependency taxes every invocation.
- When the consumer is an agent context (output injected at session start
  or into a prompt), the budget is lines and tokens per render, not
  milliseconds: fixed-width groups, empty groups vanish, never a full dump —
  measure with `wc -l` and a tokenizer on the worst realistic state.

## Security

- Never take secrets via flags or environment: both leak into `ps`, shell
  history, and CI logs — read from `--token-file`, stdin, or the OS keychain,
  and redact known secret shapes in error output.
- Arguments and config values are untrusted when they meet a shell: pass
  argv lists to subprocess/exec, never `shell=True` or string-built commands.
  The one carve-out: a command line the human authored FOR a shell (a CI
  `run:` step, a configured test command) is run by a shell as-is —
  argv-splitting it breaks it; only interpolated arguments are the concern.
- Files the tool writes OUTSIDE the project (user config, cache, lock) live
  under XDG dirs with 0600 files / 0700 dirs — a tool whose only state is
  git-tracked project files writes none of these; temp files via mkstemp,
  never guessable names in /tmp.
- Subcommands that destroy something NOT recoverable from a git diff
  confirm on a TTY and demand `--yes`/`--force` off-TTY, with `--dry-run`
  printing exactly the plan the real run executes; for writes to a git
  working tree the diff is the dry-run and the commit is the confirmation —
  refuse-before-write beats a prompt every agent bypasses reflexively.
- Releases signed, installs pinned (`pipx install tool==X`, `cargo install
  --locked`); no telemetry without opt-in. Generic input and dependency
  hygiene: docs/SECURITY_PRINCIPLES.md.

## Testing

- Test the binary as a black box: invoke it through subprocess (pytest +
  subprocess.run, bats-core, Rust assert_cmd), asserting exit code, stdout
  bytes, and stderr separately — the parser alone misses entry-point wiring.
- Golden snapshots of `--help` and `--json` output: both are contracts; a
  diff is a review event, not noise.
- Non-TTY matrix: every user-facing command with stdout to a file, stdin
  closed, NO_COLOR=1, under a harness timeout; assert no ANSI escapes and no
  prompt hang.
- One test per documented exit code, including unknown flag and unreadable
  config; SIGINT mid-run yields 130 and no partial files; `tool | head -1`
  exits 0 with empty stderr.
- shellcheck over wrapper and completion scripts; install smoke test (`pipx
  install .` then `tool --version`) on a clean runner.

## Anti-patterns

- **Green exit on failure.** Symptom: the hook passes while output says
  FAIL. Cause: errors printed, exit code left at 0. Fix: an exit-code table
  with one test per code.
- **Chatty stdout.** Symptom: `tool | jq` dies on a spinner line. Cause:
  logging on stdout. Fix: stdout for data only, stderr for the rest,
  `--json` for anything a script consumes.
- **Hang in CI.** Symptom: job times out with no output. Cause: a prompt on
  a non-TTY stdin. Fix: isatty gate; off-TTY require `--yes`, exit non-zero.
- **Slow every invocation.** Symptom: 800 ms for `--version`. Cause: the
  whole tool and its network client import at startup. Fix: lazy imports per
  subcommand; a hyperfine number recorded per release, asserted in CI only
  where runner noise is controlled.
- **Flag renamed in a patch release.** Symptom: users' scripts break
  silently. Cause: no deprecation window. Fix: keep the old flag as an alias
  that warns on stderr for ≥ 1 minor release; remove only on a major bump.

## Review checklist

- [ ] Exit codes documented and tested; nothing prints an error and exits 0
- [ ] stdout is data only; stderr carries logs; `--json` exists for scripted use
- [ ] isatty per stream; NO_COLOR, TERM=dumb, --no-color honoured; no prompt off-TTY
- [ ] SIGINT exits 130 after bounded cleanup; SIGPIPE ends quietly
- [ ] Precedence flags > env > project > user (XDG) > defaults; bad config refuses to run
- [ ] `hyperfine` cold-start for --version recorded and within budget
- [ ] No secrets via flags or env; flag removals carry a deprecation window
