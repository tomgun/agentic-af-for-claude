"""`af init` (F-005): one-command adoption — scaffold, git-hook wiring, CI drop,
CLAUDE.md append, baseline, vendored checker — then self-verified activation
(existence != activation). Every step is idempotent (exists -> skip:); only
--upgrade writes updates, and only to <path>.new (originals are never touched;
a later --upgrade may overwrite a stale .new). One exception, provable: graduation
may replace a file every byte of which init itself wrote. F-020 adds the phase
transitions (--discovery, --graduate) and owns the phase truth; F-024 splits graduation
into an opening (discovery -> graduating) and a finish (graduating -> formal) that
refuses while any feature is unshipped or unwatched. Contract: docs/adoption.md."""
from __future__ import annotations

import json
import os
import re
import stat
import subprocess
from datetime import date
from pathlib import Path

SRC_LIB = Path(__file__).resolve().parent          # the running checker's own source
SRC_BIN = SRC_LIB.parent / "bin" / "af"
STARTER = "F-001-adopt-af.md"
MARKER = "<!-- af -->"
CI_PATH = ".github/workflows/ci.yml"
SETTINGS = ".claude/settings.json"
MARKETPLACE = "agentic-af"                          # F-007: the plugin reference
PLUGIN_KEY = "af@agentic-af"
GH_SOURCE = {"source": {"source": "github", "repo": "tomgun/agentic-af-for-claude"}}
MODES = ("tech-lead", "visionary", "autonomous")    # ADR-002 spectrum; F-013 consumes
PHASES = ("discovery", "graduating")                # absent key IS the formal phase
INVALID = object()                                  # read_phase: unparseable/unknown — routed as formal, never silent
GRADUATE_CMD = "./bin/af init --graduate"
DISCOVERY_TEST_MARKER = "# af-test-command"
DISCOVERY_SETUP_MARKER = "# af-setup-command"
PLACEHOLDER_TEST = ('echo "af: set this project\'s test command — '
                    'af init --discovery --test CMD" && exit 1')
PLACEHOLDER_SETUP = "true  # af: dependency install — af init --discovery --setup CMD"
TEST_TIMEOUT = 300
_SUMMARY_RE = re.compile(r"^af check: \d+ finding\(s\)$")

LOG_HEADER = "# Decision log (append-only; entries committed with the work they belong to)\n"

BACKLOG_SKEL = "# Backlog\n\n## Queue\n\n## Ideas\n"

# F-015: Python-bytecode-only scope (product/decisions/LOG.md) — the ONE class
# of untracked file observed to actually break the clean-tree preconditions
GITIGNORE = "__pycache__/\n*.pyc\n"

# exactly 5 lines, marker INLINE in line 1 (R1: at most 5; C6: append == 5);
# mechanism-agnostic — no /af: command names before the plugin exists (A5)
CLAUDE_BLOCK = """\
## Agentic AF <!-- af --> — spec-driven development, checked by the vendored `af`
Run `./bin/af status` first each session; state is derived from specs + git, never logged.
The loop: spec the feature file, get the plan reviewed, build, then verify — shipped
means code + tests + docs all match the spec (see the framework's docs/adoption.md).
Escalate via `blocked:` in the feature file; waive sync gaps with `Sync-Waived:` trailers.
"""

VISION_SKEL = """\
# Vision (discovery draft — rough is fine; graduation harvests from it)

## What & why
<one paragraph: the product idea and the problem it solves>

## Who
<named roles, never "users">

## Not now
<what this prototype deliberately ignores>
"""

# {checkout} carries the per-phase comment so formal bytes never move; block scalars keep
# `: `/`#`/quotes YAML-safe; the markers are discovery_*_command's one anchor.
TEST_JOB = """\
  tests:
    runs-on: ubuntu-latest
    steps:
{checkout}      # Graduation keeps this job and adds the adopter wall above it.
      # af-setup-command
      - run: |
          {setup}
      # af-test-command
      - run: |
          {test}
"""
_CO = "      - uses: actions/checkout@v4\n"
CHECKOUT = _CO + "      # af: this project's tests — in discovery the ONE wall (no af check, no gate).\n"
# fetch-depth 0: the trace range needs history
CHECKOUT_FULL = _CO + "        with:\n          fetch-depth: 0\n      # af: discovery's wall — tests + the af-trace-check step.\n"

# discovery only, appended raw (GitHub ${{ }} expressions never pass str.format):
# PR → the PR's base; push → the pushed range; branch creation → the default branch
TRACE_MARKER = "# af-trace-check"
TRACE_STEP = "      " + TRACE_MARKER + """
      - run: |
          BASE="${{ github.event.pull_request.base.sha || github.event.before }}"
          case "$BASE" in ""|0000000000000000000000000000000000000000)
            BASE="origin/${{ github.event.repository.default_branch }}";; esac
          ./bin/af check --fast --gate "$BASE...HEAD"
"""

# exactly 5 lines, marker INLINE in line 1; line 3 names the loop's steps because every
# session reads this block, while the skill it points at loads only when the model chooses
CLAUDE_DISCOVERY_BLOCK = """\
## Agentic AF <!-- af --> — DISCOVERY phase: prototype under principles; no specs, no owns gates — the trace is the wall
Run `./bin/af status` first each session — it shows the phase, recent proto-plans, open questions.
Every coding turn runs the light loop (see the implementing skill): proto-plan first, lenses inline, test where testable else ## Untested, fresh review, one LOG line. Heavy form for auth/data/security/hard-to-undo work: /af:build "<task>".
Later work → `product/BACKLOG.md` Ideas; decisions → `product/decisions/LOG.md`; no feature files.
Graduate to specs + gates: `./bin/af init --graduate`, then `/af:spec --harvest`, `/af:done --harvest`.
"""
DISCOVERY_BLOCK_PREFIX = CLAUDE_DISCOVERY_BLOCK.split(":")[0]

HOOK_T = """\
#!/usr/bin/env bash
# {name} hook installed by af init — the deterministic wall (see docs/adoption.md
# in the framework repo); re-stage with: af init --upgrade
set -euo pipefail
cd "$(git rev-parse --show-toplevel)"
exec ./bin/af check --fast --changed
"""

DISCOVERY_HOOK_T = """\
#!/usr/bin/env bash
# pre-commit hook installed by af init --discovery — the trace wall: a source change
# commits with its proto-plan or LOG line (docs/adoption.md); graduation replaces it
set -euo pipefail
cd "$(git rev-parse --show-toplevel)"
exec ./bin/af check --fast --gate staged
"""

# adopter CI template: the framework repo's own ci.yml legitimately differs
# (it also runs af's own pytest suite) — documented, never a synced mirror.
# ONE head for every init-written workflow: formal = wall job, discovery =
# project-test job, graduated = both.
CI_HEAD = """\
name: ci
# Least privilege: these jobs only check out, run checks and the project's own
# tests, so the token they can see stays read-only.
permissions:
  contents: read
on:
  push:
    branches: [main]
  pull_request:
    branches: [main]
jobs:
"""

# The wall runs `af check`, which executes the project's own test: nodes, so the
# wall installs the project's test deps too — {setup} filled per repo (the
# af-setup-command line). Split from the gate steps because those carry GitHub
# ${{ }} expressions that must not pass through str.format.
WALL_SETUP = """\
  wall:
    runs-on: ubuntu-latest
    steps:
      - uses: actions/checkout@v4
        with:
          fetch-depth: 0
      - run: |
          {setup}
"""

WALL_GATE = """\
      # PR wall: ./bin/af check --all --strict + the diff gate on the explicit PR head sha
      - if: github.event_name == 'pull_request'
        run: ./bin/af check --all --strict --gate "origin/${{ github.base_ref }}...${{ github.event.pull_request.head.sha }}"
      # push to main: re-gate the FULL pushed range (catches PR-side ci.yml
      # neutering and multi-commit pushes); HEAD^ fallback for first pushes
      - if: github.event_name == 'push'
        run: |
          BASE="${{ github.event.before }}"
          if [ "$BASE" = "0000000000000000000000000000000000000000" ] || ! git cat-file -e "$BASE" 2>/dev/null; then
            BASE="HEAD^"
          fi
          ./bin/af check --all --strict --gate "${BASE}...HEAD"
      # the dashboard is fail-soft locally; CI is the machine consumer of the
      # degraded marker so a permanent regression cannot hide
      - run: |
          OUT="$(./bin/af status)"
          printf '%s\\n' "$OUT"
          case "$OUT" in "status: degraded"*) exit 1 ;; esac
"""


def _adopter_ci(setup: str, test=None) -> str:
    """The adopter wall (with the project's dep-install), plus the project-test
    job when a test command exists. WALL_GATE is concatenated raw so its GitHub
    ${{ }} expressions survive; only WALL_SETUP and TEST_JOB take str.format."""
    ci = CI_HEAD + WALL_SETUP.format(setup=setup) + WALL_GATE
    if test is not None:
        ci += TEST_JOB.format(checkout=CHECKOUT, setup=setup, test=test)
    return ci


def _discovery_ci(setup, test) -> str:
    return CI_HEAD + TEST_JOB.format(checkout=CHECKOUT_FULL, setup=setup, test=test) + TRACE_STEP


CI_YML = _adopter_ci(PLACEHOLDER_SETUP)

# worked example of the spec format AND the structural fix for the anti-vacuous
# zero-features check: the adoption commit passes it honestly (C2)
STARTER_FEATURE = """\
---
id: F-001
title: Adopt Agentic AF
status: backlog
parent: null
blocked: null
owns:
  code: []
  tests: []
  docs: []
requirements:
  - id: R1
    must: "Read the framework's docs/adoption.md, then spec this project's first real feature as its own file in product/features/"
    manual: true
---
## Why

Scaffolded by `af init` as a worked example of the spec format and as the honest
first feature: adopting the workflow itself. Retire it (status: retired plus a
decisions entry) once the first real feature ships.

## Notes / decisions

- seeded by af init at adoption.

## Acceptance review

(pending — R1 is manual, human-verified)
"""


def _say(line: str) -> None:
    print(line)


def _exec_bit(path: Path) -> None:
    path.chmod(path.stat().st_mode | stat.S_IXUSR | stat.S_IXGRP | stat.S_IXOTH)


def _write(path: Path, text: str, label: str) -> bool:
    """Skip-on-exists — init NEVER overwrites (only --upgrade writes, to .new)."""
    if path.exists():
        _say(f"skip: {label} (exists)")
        return False
    path.parent.mkdir(parents=True, exist_ok=True)
    path.write_text(text, encoding="utf-8")
    _say(f"did: {label}")
    return True


def _feature_files(root: Path) -> list:
    base = root / "product" / "features"
    return sorted(base.glob("**/*.md")) if base.is_dir() else []


def _pre_adoption(root: Path) -> bool:
    """State-based (C8/A2, order-independent): a repo whose only feature file is
    the init-scaffolded starter is still in a pre-adoption state — so the
    commit-first-then-rerun path for fresh repos actually writes the baseline."""
    return all(p.name == STARTER for p in _feature_files(root))


def _scaffold(root: Path) -> None:
    (root / "product" / "plans").mkdir(parents=True, exist_ok=True)
    (root / "product" / "features").mkdir(parents=True, exist_ok=True)
    _write(root / "product" / "decisions" / "LOG.md", LOG_HEADER,
           "product/decisions/LOG.md")
    _write(root / "product" / "BACKLOG.md", BACKLOG_SKEL, "product/BACKLOG.md")
    _write(root / ".gitignore", GITIGNORE, ".gitignore")
    if _feature_files(root):
        _say("skip: starter feature (feature files exist)")
    else:
        _write(root / "product" / "features" / STARTER, STARTER_FEATURE,
               f"product/features/{STARTER}")


def _githooks(root: Path) -> None:
    for name in ("pre-commit", "pre-push"):
        p = root / ".githooks" / name
        _write(p, HOOK_T.format(name=name), f".githooks/{name}")
        _exec_bit(p)  # ensure the exec bit even on skip (mode, not content)
    _hooks_path(root)


def local_hooks_path(root) -> str:
    """Local config only: a global hooksPath (husky/lefthook setups) is not this repo's."""
    return subprocess.run(["git", "config", "--local", "core.hooksPath"], cwd=str(root),
                          capture_output=True, text=True).stdout.strip()


def _hooks_path(root: Path) -> None:
    if local_hooks_path(root) == ".githooks":
        _say("skip: core.hooksPath (already .githooks)")
        return
    # the EXACT command string F-006's PreToolUse allowlist will match
    proc = subprocess.run(["git", "config", "core.hooksPath", ".githooks"],
                          cwd=str(root), capture_output=True, text=True)
    if proc.returncode != 0:
        raise RuntimeError("git config core.hooksPath .githooks failed: "
                           + (proc.stderr.strip() or "not a git repo?"))
    _say("did: git config core.hooksPath .githooks")


def _claude(root: Path, block: str = CLAUDE_BLOCK) -> None:
    p = root / "CLAUDE.md"
    if not p.is_file():
        p.write_text(block, encoding="utf-8")
        _say("did: CLAUDE.md (created, 5 lines)")
        return
    text = p.read_text(encoding="utf-8")
    if MARKER in text:
        _say("skip: CLAUDE.md (marker present)")
        return
    if text and not text.endswith("\n"):
        text += "\n"
    p.write_text(text + block, encoding="utf-8")
    _say("did: CLAUDE.md (+5 lines, marker-guarded)")


def _baseline(root: Path, what: str = "the adoption commit's parent") -> None:
    p = root / "product" / "baseline.json"
    if p.exists():
        _say("skip: baseline (product/baseline.json exists)")
        return
    if not _pre_adoption(root):
        _say("skip: baseline (feature files exist — not a pre-adoption state)")
        return
    sha = _head_sha(root)
    if sha is None:
        _say("skip: no HEAD yet (commit first, rerun af init)")
        return
    p.write_text(json.dumps({"commit": sha}) + "\n", encoding="utf-8")
    _say(f"did: product/baseline.json ({sha[:12]} — {what})")


def _read_json_object(p: Path, label: str):
    """None = proceed with empty; False = unusable (reported, never overwritten)."""
    if not p.exists():
        return None
    try:
        data = json.loads(p.read_text(encoding="utf-8"))
    except ValueError:
        _say(f"skip: {label} (unparseable — fix by hand, nothing written)")
        return False
    if not isinstance(data, dict):
        _say(f"skip: {label} (not a JSON object — fix by hand, nothing written)")
        return False
    return data


def phase_valid(value) -> bool:
    """The ONE af.json phase predicate (gate._wip_limit imports it too)."""
    return value in PHASES


def read_phase(root):
    """"discovery" | "graduating" | None (absent file/key = formal) | INVALID (unparseable,
    non-object, unknown value) — routed as the strict formal phase by callers, never silently."""
    p = Path(root) / "product" / "af.json"
    if not p.exists():
        return None
    try:
        data = json.loads(p.read_text(encoding="utf-8"))
    except (ValueError, OSError):
        return INVALID
    if not isinstance(data, dict):
        return INVALID
    if "phase" not in data:
        return None
    return data["phase"] if phase_valid(data["phase"]) else INVALID


def _command_index(lines: list, marker: str):
    """First non-blank line after the `run: |` following the marker; None if absent."""
    for i, ln in enumerate(lines):
        if ln.strip() != marker:
            continue
        if i + 1 < len(lines) and lines[i + 1].strip() == "- run: |":
            for j in range(i + 2, len(lines)):
                if lines[j].strip():
                    return j
        return None
    return None


def _marker_command(root: Path, marker: str):
    p = root / CI_PATH
    if not p.is_file():
        return None
    lines = p.read_text(encoding="utf-8").splitlines()
    idx = _command_index(lines, marker)
    return lines[idx].strip() if idx is not None else None


def discovery_test_command(root):
    """The test command CI runs — resolved here only; status renders it. None = no anchor."""
    return _marker_command(Path(root), DISCOVERY_TEST_MARKER)


def discovery_setup_command(root):
    return _marker_command(Path(root), DISCOVERY_SETUP_MARKER)


def _set_marker_command(root: Path, marker: str, placeholder: str, cmd: str,
                        label: str) -> None:
    """Rerun with a flag: only the placeholder line is replaced — the flag loses to a set file."""
    p = root / CI_PATH
    lines = p.read_text(encoding="utf-8").splitlines()
    idx = _command_index(lines, marker)
    if idx is None:
        _say(f"skip: ci.yml {label} command marker missing — edit {CI_PATH} by hand")
    elif lines[idx].strip() != placeholder:
        _say(f"skip: ci.yml {label} command already set ({lines[idx].strip()}) — "
             f"--{label} not applied; edit {CI_PATH} by hand")
    else:
        lines[idx] = lines[idx].replace(placeholder, cmd)
        p.write_text("\n".join(lines) + "\n", encoding="utf-8")
        _say(f"did: ci.yml {label} command set")


def expected_ci(root: Path) -> str:
    """The adopter wall, plus the project-test job whenever a test anchor exists."""
    test = discovery_test_command(root)
    if test is None:
        return CI_YML
    setup = discovery_setup_command(root) or PLACEHOLDER_SETUP
    return _adopter_ci(setup, test)


def _plugin_ref(root: Path) -> None:
    """F-007 R5: entry-level merge — ensure the two plugin entries, preserve
    every sibling entry, respect an explicit user disable, and never touch a
    file that doesn't parse (a green init over clobbered settings is worse
    than a loud skip)."""
    p = root / SETTINGS
    data = _read_json_object(p, SETTINGS)
    if data is False:
        return
    data = data or {}
    markets = data.setdefault("extraKnownMarketplaces", {})
    plugins = data.setdefault("enabledPlugins", {})
    if not isinstance(markets, dict) or not isinstance(plugins, dict):
        _say(f"skip: {SETTINGS} (plugin keys are not objects — fix by hand)")
        return
    changed = False
    if MARKETPLACE not in markets:
        markets[MARKETPLACE] = dict(GH_SOURCE)
        changed = True
    if PLUGIN_KEY not in plugins:
        plugins[PLUGIN_KEY] = True
        changed = True
    elif plugins[PLUGIN_KEY] is not True:
        _say(f"skip: enabledPlugins[{PLUGIN_KEY}] (explicitly disabled — not re-enabling)")
    if not changed:
        _say(f"skip: plugin reference ({SETTINGS} entries present)")
        return
    p.parent.mkdir(parents=True, exist_ok=True)
    p.write_text(json.dumps(data, indent=2) + "\n", encoding="utf-8")
    _say(f"did: plugin reference in {SETTINGS}")


def _mode(root: Path, mode) -> None:
    """F-007 R5: record the involvement preset in product/af.json (the one af
    config file; the gate validates the key, F-013 consumes it). No flag → no
    write: absent mode IS the tech-lead default, and init creates no files it
    wasn't asked for."""
    if not mode:
        return
    p = root / "product" / "af.json"
    data = _read_json_object(p, "product/af.json")
    if data is False:
        return
    data = data or {}
    if data.get("mode") == mode:
        _say(f"skip: mode (already {mode})")
        return
    data["mode"] = mode
    p.parent.mkdir(parents=True, exist_ok=True)
    p.write_text(json.dumps(data) + "\n", encoding="utf-8")
    _say(f"did: product/af.json mode = {mode} (commit rides with a decisions line — gate rule)")


def _vendor_pairs(root: Path) -> list:
    pairs = [(SRC_BIN, root / "bin" / "af")]
    pairs += [(p, root / "af_lib" / p.name) for p in sorted(SRC_LIB.glob("*.py"))]
    return pairs


def _vendor(root: Path) -> None:
    if (root / "af_lib").resolve() == SRC_LIB:
        _say("skip: vendoring (target is the checker's own source tree)")
        return
    copied, same = 0, 0
    for src, dst in _vendor_pairs(root):
        blob = src.read_bytes()
        if dst.exists():
            if dst.read_bytes() == blob:
                same += 1  # byte-identical: silent per-file skip
            else:
                rel = dst.relative_to(root).as_posix()
                _say(f"skip: {rel} (differs from source — af init --upgrade stages {rel}.new)")
            continue
        dst.parent.mkdir(parents=True, exist_ok=True)
        dst.write_bytes(blob)
        copied += 1
    af = root / "bin" / "af"
    if af.is_file():
        _exec_bit(af)
    verb = "did" if copied else "skip"
    _say(f"{verb}: vendored checker ({copied} copied, {same} identical)")


def _stage(root: Path, path: Path, blob: bytes) -> None:
    """<path>.new + diff instruction — the one staging convention; the original is untouched."""
    path.with_name(path.name + ".new").write_bytes(blob)
    rel = path.relative_to(root).as_posix()
    _say(f"did: staged {rel}.new — review with: diff {rel} {rel}.new")


def _upgrade(root: Path) -> None:
    """R5: differing targets are staged as <path>.new + a diff instruction.
    Originals are NEVER touched; .new files are staging artifacts a later
    --upgrade may overwrite (C7: 'never overwrites' means the originals)."""
    managed = [(root / CI_PATH, expected_ci(root).encode()),
               (root / ".githooks" / "pre-commit", HOOK_T.format(name="pre-commit").encode()),
               (root / ".githooks" / "pre-push", HOOK_T.format(name="pre-push").encode())]
    managed += [(dst, src.read_bytes()) for src, dst in _vendor_pairs(root)]
    staged = 0
    for path, blob in managed:
        if not path.exists() or path.read_bytes() == blob:
            continue
        _stage(root, path, blob)
        staged += 1
    if not staged:
        _say("skip: upgrade (all managed files match the current templates/source)")


def _probe_plugin(root: Path, fails: list) -> None:
    """F-007 R5: the SPECIFIC entry, not key presence — a present-but-empty map would be
    silent non-install. Explicit false is user intent (init never writes false): noted."""
    try:
        sdata = json.loads((root / SETTINGS).read_text(encoding="utf-8"))
        val = sdata.get("enabledPlugins", {}).get(PLUGIN_KEY) \
            if isinstance(sdata, dict) else None
        if val is False:
            _say(f"note: enabledPlugins[{PLUGIN_KEY}] explicitly disabled (user intent)")
        elif val is not True:
            fails.append(f'enabledPlugins["{PLUGIN_KEY}"] entry missing in {SETTINGS}')
    except (OSError, ValueError, AttributeError):
        fails.append(f"{SETTINGS} missing or unparseable")


def _probe_bin_af(root: Path) -> list:
    af = root / "bin" / "af"
    if not af.is_file():
        return ["bin/af missing"]
    if not os.access(af, os.X_OK):
        return ["bin/af not executable"]
    return []


def _report_fails(fails: list) -> bool:
    for f in fails:
        _say(f"self-verify: FAIL — {f}")
    if fails:
        _say("self-verify: partial install (existence is not activation) — exit 1")
    return bool(fails)


def self_verify(root) -> int:
    """R4: existence is not activation. Loud exit 1 on any partial install,
    then EXECUTE the pre-commit hook: pass = exit 0, or exit 1 whose output
    ends with the recognized `af check: N finding(s)` summary (repo state is
    the adopter's next step); anything else — internal errors, tracebacks,
    a crashed vendored module — is a wiring failure (C4)."""
    root = Path(root)
    fails = []
    proc = subprocess.run(["git", "config", "core.hooksPath"], cwd=str(root),
                          capture_output=True, text=True)
    if proc.stdout.strip() != ".githooks":
        fails.append(f"core.hooksPath is {proc.stdout.strip()!r}, not '.githooks'")
    for name in ("pre-commit", "pre-push"):
        p = root / ".githooks" / name
        if not p.is_file():
            fails.append(f".githooks/{name} missing")
        elif not os.access(p, os.X_OK):
            fails.append(f".githooks/{name} not executable")
    if not (root / CI_PATH).is_file():
        fails.append(f"{CI_PATH} missing")
    _probe_plugin(root, fails)
    fails += _probe_bin_af(root)
    claude = root / "CLAUDE.md"
    if claude.is_file() and DISCOVERY_BLOCK_PREFIX in claude.read_text(encoding="utf-8"):
        fails.append("CLAUDE.md still carries the discovery block; replace it with "
                     "the formal 5 lines, then rerun ./bin/af init")
    if _report_fails(fails):
        return 1
    hook = subprocess.run([str(root / ".githooks" / "pre-commit")], cwd=str(root),
                          capture_output=True, text=True, timeout=300)
    if hook.stdout:
        print(hook.stdout, end="" if hook.stdout.endswith("\n") else "\n")
    lines = [ln for ln in hook.stdout.splitlines() if ln.strip()]
    last = lines[-1] if lines else ""
    if hook.returncode == 0:
        _say("did: self-verify (pre-commit hook fired clean)")
        return 0
    if hook.returncode == 1 and _SUMMARY_RE.match(last):
        _say(f"did: self-verify (hook fired; '{last}' is repo state to fix next, not wiring)")
        return 0
    err = (hook.stderr.strip() or last or "no output").splitlines()[-1]
    _say(f"self-verify: FAIL — pre-commit hook wiring failure (exit {hook.returncode}): {err}")
    return 1


def _head_sha(root: Path):
    proc = subprocess.run(["git", "rev-parse", "--verify", "HEAD^{commit}"],
                          cwd=str(root), capture_output=True, text=True)
    return proc.stdout.strip() if proc.returncode == 0 else None


def _claude_block_state(root: Path) -> str:
    """absent | discovery (verbatim block) | other (formal or edited)."""
    p = root / "CLAUDE.md"
    text = p.read_text(encoding="utf-8") if p.is_file() else ""
    if MARKER not in text:
        return "absent"
    return "discovery" if CLAUDE_DISCOVERY_BLOCK in text else "other"


def _phase_key(root: Path, phase: str, mode=None) -> None:
    """The one place that SETS the phase key (the finish's drop is _run_finish):
    entry-level merge of phase (+ mode) into product/af.json; the gate validates both."""
    p = root / "product" / "af.json"
    data = _read_json_object(p, "product/af.json")
    if data is False:
        return
    data = data or {}
    want = dict(data, phase=phase, **({"mode": mode} if mode else {}))
    if want == data:
        _say(f"skip: product/af.json (phase already {phase})")
        return
    p.parent.mkdir(parents=True, exist_ok=True)
    p.write_text(json.dumps(want) + "\n", encoding="utf-8")
    _say(f"did: product/af.json phase = {phase}")


def _append_log(root: Path, line: str) -> None:
    log = root / "product" / "decisions" / "LOG.md"
    text = log.read_text(encoding="utf-8") if log.is_file() else LOG_HEADER
    log.write_text(text + ("" if text.endswith("\n") else "\n") + line, encoding="utf-8")


def _run_test_once(root: Path, cmd: str) -> None:
    """Informational, never the verdict: a shell line run BY a shell with GitHub's `run:`
    semantics; stdin closed so a prompting suite cannot hang the session."""
    _say(f"note: running test command once (timeout {TEST_TIMEOUT} s)")
    try:
        proc = subprocess.run(["bash", "-e", "-o", "pipefail", "-c", cmd], cwd=str(root),
                              stdin=subprocess.DEVNULL, stdout=subprocess.PIPE,
                              stderr=subprocess.STDOUT, text=True, timeout=TEST_TIMEOUT)
    except subprocess.TimeoutExpired:
        _say(f"note: test command timed out after {TEST_TIMEOUT} s")
        return
    for ln in proc.stdout.splitlines()[-10:]:
        _say(f"    {ln}")
    _say(f"note: test command exited {proc.returncode}")


def self_verify_discovery(root: Path, ran_test: bool) -> int:
    """Probe the scaffold, then EXECUTE the vendored checker — a 'no features found' red
    here means it did not read the phase (existence is not activation)."""
    fails = []
    if read_phase(root) != "discovery":
        fails.append("product/af.json does not record the discovery phase")
    if not (root / CI_PATH).is_file():
        fails.append(f"{CI_PATH} missing")
    hook = root / ".githooks" / "pre-commit"
    if not os.access(hook, os.X_OK):
        fails.append(".githooks/pre-commit missing or not executable")
    _probe_plugin(root, fails)
    fails += _probe_bin_af(root)
    if _claude_block_state(root) == "absent":
        fails.append("CLAUDE.md lacks the af block")
    if _report_fails(fails):
        return 1
    chk = subprocess.run([str(root / "bin" / "af"), "check", "--fast"], cwd=str(root),
                         capture_output=True, text=True, timeout=TEST_TIMEOUT)
    if chk.returncode != 0:
        tail = (chk.stdout.strip() or chk.stderr.strip() or "no output").splitlines()[-1]
        _say(f"self-verify: FAIL — vendored `af check --fast` exited {chk.returncode}: {tail}")
        return 1
    run = subprocess.run([str(hook)], cwd=str(root), stdin=subprocess.DEVNULL,
                         capture_output=True, text=True, timeout=TEST_TIMEOUT)
    # a refusal of a pre-staged untraced change is the wall firing, not a wiring fault
    refused = run.returncode == 1 and "\ntrace: " in "\n" + run.stdout
    if run.returncode != 0 and not refused:
        tail = (run.stderr.strip() or run.stdout.strip() or "no output").splitlines()[-1]
        _say(f"self-verify: FAIL — .githooks/pre-commit exited {run.returncode}: {tail}")
        return 1
    print(run.stdout if refused else "", end="")
    _say("did: self-verify (vendored checker reads the discovery phase; pre-commit trace hook "
         "fires" + (" — it refused the staged untraced change, as designed)" if refused else ")"))
    if TRACE_MARKER not in (root / CI_PATH).read_text(encoding="utf-8"):
        _say("note: ci.yml lacks the af-trace-check step — see docs/adoption.md "
             "(repos initialised before the trace wall)")
    cmd = discovery_test_command(root)
    if cmd == PLACEHOLDER_TEST:
        _say("note: CI test command is the placeholder — CI is red until set")
    elif cmd is not None and ran_test:
        _run_test_once(root, cmd)
    return 0


def _run_discovery(root: Path, mode, test_cmd, setup_cmd) -> int:
    """R1/R13: gate-free artifacts, tests + trace CI, one trace hook; every refusal first."""
    if _feature_files(root) or (root / "product" / "baseline.json").exists() \
            or (root / ".githooks" / "pre-push").exists() or _claude_block_state(root) == "other":
        raise RuntimeError("already af-managed — discovery is for a pre-adoption "
                           "repo (af init wrote nothing)")
    hook = root / ".githooks" / "pre-commit"
    if hook.exists() and hook.read_text(encoding="utf-8") != DISCOVERY_HOOK_T:
        raise RuntimeError('.githooks/pre-commit exists and is not af\'s — add "./bin/af check '
                           '--fast --gate staged" to it or move it aside (docs/adoption.md); '
                           "af init wrote nothing")
    hooks_path = local_hooks_path(root)
    if hooks_path not in ("", ".githooks"):
        raise RuntimeError(f"core.hooksPath is {hooks_path} — af init --discovery would "
                           "repoint your hooks; unset it or wire the trace check into your "
                           "own pre-commit (docs/adoption.md); af init wrote nothing")
    _write(root / "product" / "VISION.md", VISION_SKEL, "product/VISION.md")
    _write(root / "product" / "decisions" / "LOG.md", LOG_HEADER,
           "product/decisions/LOG.md")
    _write(root / "product" / "BACKLOG.md", BACKLOG_SKEL, "product/BACKLOG.md")
    (root / "product" / "plans").mkdir(parents=True, exist_ok=True)
    _write(root / ".gitignore", GITIGNORE, ".gitignore")
    ci = _discovery_ci(setup_cmd or PLACEHOLDER_SETUP, test_cmd or PLACEHOLDER_TEST)
    if not _write(root / CI_PATH, ci, CI_PATH):
        if test_cmd:
            _set_marker_command(root, DISCOVERY_TEST_MARKER, PLACEHOLDER_TEST, test_cmd, "test")
        if setup_cmd:
            _set_marker_command(root, DISCOVERY_SETUP_MARKER, PLACEHOLDER_SETUP, setup_cmd,
                                "setup")
    _claude(root, CLAUDE_DISCOVERY_BLOCK)
    _plugin_ref(root)
    _phase_key(root, "discovery", mode)
    _vendor(root)
    _write(hook, DISCOVERY_HOOK_T, ".githooks/pre-commit")
    _exec_bit(hook)
    _hooks_path(root)
    return self_verify_discovery(root, ran_test=bool(test_cmd))


def _run_graduate(root: Path, today: str) -> int:
    """The opening (F-020 R5 as evolved by F-024 R1): discovery → graduating, one way;
    every precondition refuses BEFORE the first write. The phase key stays so the
    finish can be read off feature status alone."""
    if _feature_files(root):
        raise RuntimeError("feature files exist in a discovery repo — remove or relocate "
                           "them, then rerun")
    if _claude_block_state(root) == "other":
        raise RuntimeError("the af block in CLAUDE.md was edited — restore the 5-line "
                           "discovery block or delete the af block, then rerun")
    sha = _head_sha(root)
    if sha is None:
        raise RuntimeError("no commits yet — commit the prototype, then rerun "
                           + GRADUATE_CMD)
    _say("note: if interrupted after this point, rerun ./bin/af init "
         "(completes the opening's formal steps)")
    _phase_key(root, "graduating")
    _append_log(root, f"- {today} [graduate] discovery → graduating; baseline {sha[:12]}; "
                "harvest next (/af:spec --harvest, then /af:done --harvest); the graduation PR "
                "carries every harvested feature — logged exception to one-feature-one-PR "
                f"(F-020); finish: {GRADUATE_CMD} once every feature is shipped or retired "
                "and watched (F-024)\n")
    _say("did: product/decisions/LOG.md (+1 [graduate] line)")
    claude = root / "CLAUDE.md"
    if _claude_block_state(root) == "discovery":
        claude.write_text(claude.read_text(encoding="utf-8")
                          .replace(CLAUDE_DISCOVERY_BLOCK, CLAUDE_BLOCK), encoding="utf-8")
        _say("did: CLAUDE.md (discovery block → formal block)")
    _handoff(root, root / CI_PATH,
             _discovery_ci(discovery_setup_command(root), discovery_test_command(root)),
             expected_ci(root), "ci.yml (discovery → adopter wall + project tests)",
             "apply ci.yml.new before /af:done --harvest")
    _handoff(root, root / ".githooks" / "pre-commit", DISCOVERY_HOOK_T,
             HOOK_T.format(name="pre-commit"),
             ".githooks/pre-commit (discovery trace hook → formal wall)",
             "apply .githooks/pre-commit.new — the formal pre-commit runs af check --fast --changed")
    return _run_formal(root, upgrade=False, mode=None,
                       baseline_what="the prototype's last commit, grandfathered")


def finish_debt(root):
    """The ONE finish predicate, read by the finish and the dashboard: (features not
    shipped or retired as "F-NNN (status)" in path order, unwatched shipped IDs sorted,
    parse errors). Never raises — with parse errors nothing is judged; the caller decides."""
    # local imports: retro → gate → init would cycle at module import (tactical, logged in
    # the F-024 plan), and the C36 import pin keeps init's module-level set to itself
    from af_lib import retro, spec
    features, errors = spec.load_features(root)
    if errors:
        return [], [], errors
    open_ = [f"{f.id} ({f.status})" for f in features
             if f.status not in ("shipped", "retired")]
    return open_, sorted(retro.unwatched(root)), []


def _run_finish(root: Path, today: str) -> int:
    """F-024 R3: the idempotent formal steps first (an interrupted graduation completes on
    rerun, and a red self-verify returns with the phase intact), then the phase drops only
    when nothing is owed — otherwise the finish itself writes nothing and names the debt."""
    rc = _run_formal(root, upgrade=False, mode=None)
    if rc:
        return rc
    open_, unwatched, errors = finish_debt(root)
    if errors:
        raise RuntimeError("graduation unfinished — unparseable: "
                           + "; ".join(f"{e.path}: {e.message}" for e in errors))
    debt = ([f"not shipped or retired: {', '.join(open_)}"] if open_ else []) \
        + ([f"unwatched (owns.tests empty): {', '.join(unwatched)}"] if unwatched else [])
    if debt:
        raise RuntimeError("graduation unfinished — " + "; ".join(debt) + " — harden through "
                           f"the queue (/af:build or /af:auto), then rerun {GRADUATE_CMD}")
    p = root / "product" / "af.json"
    data = json.loads(p.read_text(encoding="utf-8"))
    del data["phase"]
    p.write_text(json.dumps(data) + "\n", encoding="utf-8") if data else p.unlink()
    _say("did: product/af.json (phase dropped" + (")" if data else " — file removed, no keys left)"))
    _append_log(root, f"- {today} [graduated] graduating → formal; every feature shipped "
                "or retired, none unwatched (F-024)\n")
    _say("did: product/decisions/LOG.md (+1 [graduated] line)")
    return 0


def _handoff(root: Path, path: Path, own: str, new: str, did: str, todo: str) -> None:
    """Graduation's one overwrite: only when every byte is init's own; else staged as .new."""
    if not path.is_file():
        return
    if path.read_text(encoding="utf-8") == own:
        path.write_text(new, encoding="utf-8")
        _say(f"did: {did}")
    else:
        _stage(root, path, new.encode())
        _say(f"todo: {todo}")


def _run_formal(root: Path, upgrade: bool, mode, baseline_what=None) -> int:
    _scaffold(root)
    _githooks(root)
    _write(root / CI_PATH, CI_YML, CI_PATH)
    _claude(root)
    _plugin_ref(root)
    _mode(root, mode)
    _baseline(root, *([baseline_what] if baseline_what else []))
    _vendor(root)
    if upgrade:
        _upgrade(root)
    return self_verify(root)


def run_init(root, upgrade=False, mode=None, discovery=False, graduate=False,
             test_cmd=None, setup_cmd=None) -> int:
    """The idempotent steps (docs/adoption.md); exit = self-verify's verdict.
    Deliberate refusals raise RuntimeError with nothing written."""
    root = Path(root)
    probe = subprocess.run(["git", "rev-parse", "--git-dir"], cwd=str(root),
                           capture_output=True)
    if probe.returncode != 0:  # guard BEFORE any writes: no scaffold-then-crash
        raise RuntimeError("not a git repository — run `git init` first "
                           "(af init wrote nothing)")
    if discovery:
        return _run_discovery(root, mode, test_cmd, setup_cmd)
    if graduate:  # one phase read dispatches: discovery opens, graduating finishes
        phase = read_phase(root)
        if phase is INVALID:
            raise RuntimeError("product/af.json is unparseable or carries an unknown phase "
                               "— fix the file; af init wrote nothing")
        if phase == "graduating":
            return _run_finish(root, date.today().isoformat())
        if phase != "discovery":
            raise RuntimeError("not in the discovery or graduating phase — nothing to "
                               "graduate or finish; af init wrote nothing")
        return _run_graduate(root, date.today().isoformat())
    if read_phase(root) == "discovery":  # a formal init here would strand the repo
        raise RuntimeError(f"repo is in the discovery phase — graduate with {GRADUATE_CMD} "
                           "(af init wrote nothing)")
    return _run_formal(root, upgrade, mode)
