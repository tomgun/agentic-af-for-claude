"""`af init` (F-005): one-command adoption — scaffold, git-hook wiring, CI drop,
CLAUDE.md append, baseline, vendored checker — then self-verified activation
(existence != activation). Every step is idempotent (exists -> skip:); only
--upgrade writes updates, and only to <path>.new (originals are never touched;
a later --upgrade may overwrite a stale .new). Contract: docs/adoption.md."""
from __future__ import annotations

import json
import os
import re
import stat
import subprocess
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

HOOK_T = """\
#!/usr/bin/env bash
# {name} hook installed by af init — the deterministic wall (see docs/adoption.md
# in the framework repo); re-stage with: af init --upgrade
set -euo pipefail
cd "$(git rev-parse --show-toplevel)"
exec ./bin/af check --fast --changed
"""

# adopter CI template: the framework repo's own ci.yml legitimately differs
# (it also runs af's own pytest suite) — documented, never a synced mirror
CI_YML = """\
name: ci
# Least privilege: the wall only checks out and runs checks, and requirement
# tests execute repository code, so the token they can see stays read-only.
permissions:
  contents: read
on:
  push:
    branches: [main]
  pull_request:
    branches: [main]
jobs:
  wall:
    runs-on: ubuntu-latest
    steps:
      - uses: actions/checkout@v4
        with:
          fetch-depth: 0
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
          printf '%s\n' "$OUT"
          case "$OUT" in "status: degraded"*) exit 1 ;; esac
"""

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
    proc = subprocess.run(["git", "config", "core.hooksPath"], cwd=str(root),
                          capture_output=True, text=True)
    if proc.stdout.strip() == ".githooks":
        _say("skip: core.hooksPath (already .githooks)")
        return
    # the EXACT command string F-006's PreToolUse allowlist will match
    proc = subprocess.run(["git", "config", "core.hooksPath", ".githooks"],
                          cwd=str(root), capture_output=True, text=True)
    if proc.returncode != 0:
        raise RuntimeError("git config core.hooksPath .githooks failed: "
                           + (proc.stderr.strip() or "not a git repo?"))
    _say("did: git config core.hooksPath .githooks")


def _claude(root: Path) -> None:
    p = root / "CLAUDE.md"
    if not p.is_file():
        p.write_text(CLAUDE_BLOCK, encoding="utf-8")
        _say("did: CLAUDE.md (created, 5 lines)")
        return
    text = p.read_text(encoding="utf-8")
    if MARKER in text:
        _say("skip: CLAUDE.md (marker present)")
        return
    if text and not text.endswith("\n"):
        text += "\n"
    p.write_text(text + CLAUDE_BLOCK, encoding="utf-8")
    _say("did: CLAUDE.md (+5 lines, marker-guarded)")


def _baseline(root: Path) -> None:
    p = root / "product" / "baseline.json"
    if p.exists():
        _say("skip: baseline (product/baseline.json exists)")
        return
    if not _pre_adoption(root):
        _say("skip: baseline (feature files exist — not a pre-adoption state)")
        return
    proc = subprocess.run(["git", "rev-parse", "--verify", "HEAD^{commit}"],
                          cwd=str(root), capture_output=True, text=True)
    if proc.returncode != 0:
        _say("skip: no HEAD yet (commit first, rerun af init)")
        return
    sha = proc.stdout.strip()
    p.write_text(json.dumps({"commit": sha}) + "\n", encoding="utf-8")
    _say(f"did: product/baseline.json ({sha[:12]} — the adoption commit's parent)")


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


def _upgrade(root: Path) -> None:
    """R5: differing targets are staged as <path>.new + a diff instruction.
    Originals are NEVER touched; .new files are staging artifacts a later
    --upgrade may overwrite (C7: 'never overwrites' means the originals)."""
    managed = [(root / CI_PATH, CI_YML.encode()),
               (root / ".githooks" / "pre-commit", HOOK_T.format(name="pre-commit").encode()),
               (root / ".githooks" / "pre-push", HOOK_T.format(name="pre-push").encode())]
    managed += [(dst, src.read_bytes()) for src, dst in _vendor_pairs(root)]
    staged = 0
    for path, blob in managed:
        if not path.exists() or path.read_bytes() == blob:
            continue
        path.with_name(path.name + ".new").write_bytes(blob)
        rel = path.relative_to(root).as_posix()
        _say(f"did: staged {rel}.new — review with: diff {rel} {rel}.new")
        staged += 1
    if not staged:
        _say("skip: upgrade (all managed files match the current templates/source)")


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
    # F-007 R5 pull-check: the SPECIFIC entry, not mere key presence — a green
    # self-verify over a merely-present enabledPlugins map would be silent
    # non-install. Explicit false is user intent (init never writes false):
    # noted, not failed.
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
    af = root / "bin" / "af"
    if not af.is_file():
        fails.append("bin/af missing")
    elif not os.access(af, os.X_OK):
        fails.append("bin/af not executable")
    if fails:
        for f in fails:
            _say(f"self-verify: FAIL — {f}")
        _say("self-verify: partial install (existence is not activation) — exit 1")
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


def run_init(root, upgrade=False, mode=None) -> int:
    """The 10 idempotent steps (docs/adoption.md); exit = self-verify's verdict."""
    root = Path(root)
    probe = subprocess.run(["git", "rev-parse", "--git-dir"], cwd=str(root),
                           capture_output=True)
    if probe.returncode != 0:  # guard BEFORE any writes: no scaffold-then-crash
        raise RuntimeError("not a git repository — run `git init` first "
                           "(af init wrote nothing)")
    _scaffold(root)
    _githooks(root)
    _write(root / CI_PATH, CI_YML, CI_PATH)
    _claude(root)
    _plugin_ref(root)
    _mode(root, mode)
    _baseline(root)
    _vendor(root)
    if upgrade:
        _upgrade(root)
    return self_verify(root)
