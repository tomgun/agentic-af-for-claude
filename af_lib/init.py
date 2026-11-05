"""`af init` (F-005): one-command adoption — scaffold, git-hook wiring, CI drop,
CLAUDE.md append, baseline, vendored checker, the docs the agents read (managed bodies,
project-owned seeds) — then self-verified activation (existence != activation). Every
step is idempotent (exists -> skip:); only --upgrade writes updates, and only to
<path>.new (originals are never touched; a later --upgrade may overwrite a stale .new).
One exception, provable: graduation may replace a file every byte of which init itself
wrote. F-020 adds the phase transitions (--discovery, --graduate) and owns the phase
truth; F-024 splits graduation into an opening (discovery -> graduating) and a finish
(graduating -> formal) that refuses while any feature is unshipped or unwatched.
Contract: docs/adoption.md."""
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
# the plugin's docs/ beside bin/af — the one source seam: every doc path resolves against
# its parent, so a test moves the whole source by patching this name alone
SRC_DOCS = SRC_LIB.parent / "docs"
MANAGED_DOCS = ("docs/CODE_QUALITY.md", "docs/SECURITY_PRINCIPLES.md",
                "docs/ARCHITECTURE_PRINCIPLES.md", "docs/spec-format.md")
ANTIPATTERNS_DOC = "docs/ANTIPATTERNS.md"
LENS_DIR = "docs/lenses/"
DOC_FOOTPRINT = (ANTIPATTERNS_DOC, LENS_DIR) + MANAGED_DOCS   # gate.FRAMEWORK_FOOTPRINT reads it
LENS_PLACEHOLDER = "<fill at the first /af:plan>"  # the gate (checks) reads the writer's literal
PLUGIN_HINT = "run af init from the plugin's bin/af"
# markers own their line: a mid-line marker is never a span, so it survives into the body
# check instead of taking the prose beside it into the next heading
FRAMEWORK_SPAN = re.compile(r"^<!-- af:framework -->\n.*?^<!-- /af:framework -->\n\n?", re.S | re.M)
STARTER = "F-001-adopt-af.md"
MARKER = "<!-- af -->"
CI_PATH = ".github/workflows/ci.yml"
SETTINGS = ".claude/settings.json"
MARKETPLACE = "agentic-af"                          # F-007: the plugin reference
PLUGIN_KEY = "af@agentic-af"
GH_SOURCE = {"source": {"source": "github", "repo": "tomgun/agentic-af-for-claude"}}
# project-relative: the committed key runs the repo's own vendored checker in any sandbox
STATUSLINE_ENTRY = {"type": "command", "command": "./bin/af statusline"}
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

# exactly 5 lines, marker INLINE in line 1 (R1: at most 5; C6: append == 5); line 3 routes
# by intent (R8) and names only commands the plugin ships; no doc path outside the footprint
CLAUDE_BLOCK = """\
## Agentic AF <!-- af --> — spec-driven development, checked by the vendored `af`
Run `./bin/af status` first each session; state is derived from specs + git, never logged.
Route by intent: an in-progress feature → continue its build with /af:build F-NNN; a queued feature → /af:build F-NNN; a new capability → /af:spec first; a fix inside a shipped feature's owns → /af:spec F-NNN (evolve) then /af:build — never a bare edit.
Shipped = code + tests + docs match the spec, verified by /af:done; plan review, lenses and the gate run by default.
Escalate via `blocked:` in the feature file; waive sync gaps with `Sync-Waived:` trailers.
"""

# the seeded ANTIPATTERNS head: adopter rules take a P-number space, framework numbers stay
# citable by the plugin's reviewers
ANTIPATTERNS_HEAD = """\
---
title: Antipatterns — review-loop rules
purpose: >
  Hard rules for plan review, seeded by af init from the framework's failure record and owned
  by this project from then on. Rules 8–10 keep the framework's numbers so the plugin's
  reviewers can cite them; the framework's other rules govern building the framework itself
  and do not ship. Add this project's own rules below as P1, P2, … — a separate number space
  that never collides with a framework rule.
status: normative
audience: [plan-review critics, plan-review advocates, humans]
---

# Antipatterns: review-loop rules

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


def merge_settings(data: dict, statusline: bool):
    """F-007 R5 + F-005 R12, pure: (the new settings or None when unchanged, the report
    lines). The plugin entries and the statusLine are decided independently; an existing
    entry of any value is never overwritten and an explicit disable never re-enabled."""
    from af_lib.status import _line  # local: the import pin keeps init's module set to itself
    new, lines = json.loads(json.dumps(data)), []
    markets, plugins = new.get("extraKnownMarketplaces", {}), new.get("enabledPlugins", {})
    changed = False
    if not isinstance(markets, dict) or not isinstance(plugins, dict):
        lines.append(f"skip: {SETTINGS} (plugin keys are not objects — fix by hand)")
    else:
        new["extraKnownMarketplaces"], new["enabledPlugins"] = markets, plugins
        changed = MARKETPLACE not in markets or PLUGIN_KEY not in plugins
        markets.setdefault(MARKETPLACE, dict(GH_SOURCE))
        if plugins.setdefault(PLUGIN_KEY, True) is not True:
            lines.append(f"skip: enabledPlugins[{PLUGIN_KEY}] (explicitly disabled — not re-enabling)")
        lines.append(f"did: plugin reference in {SETTINGS}" if changed
                     else f"skip: plugin reference ({SETTINGS} entries present)")
    if "statusLine" not in data and statusline:
        new["statusLine"], changed = dict(STATUSLINE_ENTRY), True
        lines += [f"did: statusLine ({SETTINGS})", "note: restart the Claude Code session — "
                  "the bar stays blank until the folder is trusted (docs/adoption.md)"]
    elif "statusLine" not in data:
        lines.append(f"hint: af init --statusline wires the bar into {SETTINGS}")
    elif statusline and data["statusLine"] == STATUSLINE_ENTRY:
        lines.append("skip: statusLine (exists)")
    elif statusline:
        v = data["statusLine"]
        v = v["command"] if isinstance(v, dict) and isinstance(v.get("command"), str) else json.dumps(v)
        lines.append(f"skip: statusLine (exists, not af's: {_line(v)[:60]} — edit {SETTINGS} by hand)")
    return (new if changed else None), lines


def _plugin_ref(root: Path, statusline: bool = False) -> None:
    """The project's settings file (the plugin entries, the statusLine): read →
    merge_settings → one write when it changed; a file that doesn't parse is reported and
    never touched (a green init over clobbered settings is worse than a loud skip)."""
    p = root / SETTINGS
    data = _read_json_object(p, SETTINGS)
    if data is False:
        return
    new, lines = merge_settings(data or {}, statusline)
    if new is not None:
        p.parent.mkdir(parents=True, exist_ok=True)
        p.write_text(json.dumps(new, indent=2) + "\n", encoding="utf-8")
    for line in lines:
        _say(line)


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
    return [(root / "bin" / "af", SRC_BIN.read_bytes())] + [
        (root / "af_lib" / p.name, p.read_bytes()) for p in sorted(SRC_LIB.glob("*.py"))]


def managed_body(text: str) -> bytes:
    """The generic body: every af:framework span (and its trailing blank line) dropped."""
    # fail closed on unbalanced, nested or mid-line markers: a copy that silently lost or
    # kept a span would ship into every adopter
    kinds = re.findall(r"(?m)^<!-- (/?)af:framework -->$", text)
    body = FRAMEWORK_SPAN.sub("", text)
    if kinds != ["", "/"] * (len(kinds) // 2) or "af:framework" in body:
        raise RuntimeError("af:framework markers unbalanced, nested or not on their own "
                           "lines — managed docs not copied; fix the source doc")
    return body.encode()


def adopter_antipatterns(text: str) -> bytes:
    """The review-loop rules under their framework numbers, behind the adopter head."""
    kept = [s for s in re.split(r"(?m)^(?=## \d+\. )", text)
            if s.startswith(("## 8. ", "## 9. ", "## 10. "))]
    return (ANTIPATTERNS_HEAD + "".join(kept).rstrip("\n") + "\n").encode()


def reset_specifics(text: str) -> str:
    """Every `- <fact>: <value>` under `## Project specifics` takes the placeholder."""
    # the section is found by name and runs to the next `## ` or EOF; continuation lines,
    # nested bullets and colon-less bullets are value text and go; no section → unchanged
    parts = re.split(r"(?m)^(## Project specifics\n)", text, maxsplit=1)
    if len(parts) == 1:
        return text
    head, sep, rest = parts
    body, nxt, tail = rest.partition("\n## ")
    facts = re.findall(r"(?m)^- (.+?): ", body)
    return head + sep + "".join(f"- {f}: {LENS_PLACEHOLDER}\n" for f in facts) + nxt + tail


def _managed_pairs(root: Path) -> list:
    return [(root / rel, managed_body((SRC_DOCS.parent / rel).read_text(encoding="utf-8")))
            for rel in MANAGED_DOCS]


def _lens_starters() -> list:
    return sorted((SRC_DOCS.parent / LENS_DIR).glob("*.md"))


def _seeded_pairs(root: Path) -> list:
    anti = (SRC_DOCS.parent / ANTIPATTERNS_DOC).read_text(encoding="utf-8")
    return [(root / ANTIPATTERNS_DOC, adopter_antipatterns(anti))] + [
        (root / LENS_DIR / p.name, reset_specifics(p.read_text(encoding="utf-8")).encode())
        for p in _lens_starters()]


def _install(root: Path, pairs: list, label: str) -> None:
    """One copy/skip/differ protocol: absent → written, identical → counted, differing → hint."""
    copied, same = 0, 0
    for dst, blob in pairs:
        if dst.exists():
            if dst.read_bytes() == blob:
                same += 1
            else:
                rel = dst.relative_to(root).as_posix()
                _say(f"skip: {rel} (differs from source — af init --upgrade stages {rel}.new)")
            continue
        dst.parent.mkdir(parents=True, exist_ok=True)
        dst.write_bytes(blob)
        copied += 1
    _say(f"{'did' if copied else 'skip'}: {label} ({copied} copied, {same} identical)")


def _vendor(root: Path) -> None:
    if (root / "af_lib").resolve() == SRC_LIB:
        _say("skip: vendoring (target is the checker's own source tree)")
        return
    _install(root, _vendor_pairs(root), "vendored checker")
    _exec_bit(root / "bin" / "af")  # on skip too: the mode, not the content


def _own_docs(root: Path) -> bool:
    """Self-hosting — the framework's dogfood and a vendored copy's rerun both land here."""
    return (root / "docs").resolve() == SRC_DOCS.resolve()


def _docs(root: Path) -> None:
    """Managed bodies through _install; seeds written once, never byte-compared."""
    if not SRC_DOCS.is_dir():
        raise RuntimeError(f"{SRC_DOCS} missing — {PLUGIN_HINT} (its docs/ is the source)")
    if _own_docs(root):
        _say("skip: docs (target is the checker's own source tree)")
        return
    _install(root, _managed_pairs(root), "managed docs")
    pairs = _seeded_pairs(root)
    absent = [(dst, blob) for dst, blob in pairs if not dst.exists()]
    for dst, blob in absent:
        dst.parent.mkdir(parents=True, exist_ok=True)
        dst.write_bytes(blob)
    _say(f"{'did' if absent else 'skip'}: seeded docs ({len(absent)} written, "
         f"{len(pairs) - len(absent)} present)")


def _stage(root: Path, path: Path, blob: bytes) -> None:
    """<path>.new + diff instruction — the one staging convention; the original is untouched."""
    path.with_name(path.name + ".new").write_bytes(blob)
    rel = path.relative_to(root).as_posix()
    _say(f"did: staged {rel}.new — review with: diff {rel} {rel}.new")


def _replace_block(text: str):
    """CLAUDE.md with its af block replaced; None when no block heading or already current."""
    # the block: the first `## ` line carrying MARKER (a marker quoted in prose is prose); the
    # window: that line to the next `#`-led line or EOF, trailing blank lines excluded
    lines = text.splitlines(keepends=True)
    i = next((k for k, ln in enumerate(lines) if ln.startswith("## ") and MARKER in ln), None)
    if i is None:
        return None
    j = next((k for k in range(i + 1, len(lines)) if lines[k].startswith("#")), len(lines))
    while j > i + 1 and not lines[j - 1].strip():
        j -= 1
    if "".join(lines[i:j]) == CLAUDE_BLOCK:
        return None
    return "".join(lines[:i]) + CLAUDE_BLOCK + "".join(lines[j:])


def _upgrade_claude(root: Path) -> bool:
    """R8: --upgrade never writes CLAUDE.md — a differing block is staged as CLAUDE.md.new."""
    # absent block: this same run appends it; discovery block: the phase's, never replaced
    if _claude_block_state(root) != "other":
        return False
    p = root / "CLAUDE.md"
    text = p.read_text(encoding="utf-8")
    new = _replace_block(text)
    if new is not None:
        _stage(root, p, new.encode())
    elif CLAUDE_BLOCK not in text:  # None with no current block: the marker is in prose only
        _say("skip: CLAUDE.md (af marker is not on the block's heading line — nothing staged)")
    return new is not None


def _upgrade(root: Path) -> None:
    """R5: differing targets are staged as <path>.new + a diff instruction.
    Originals are NEVER touched; .new files are staging artifacts a later
    --upgrade may overwrite (C7: 'never overwrites' means the originals)."""
    managed = [(root / CI_PATH, expected_ci(root).encode()),
               (root / ".githooks" / "pre-commit", HOOK_T.format(name="pre-commit").encode()),
               (root / ".githooks" / "pre-push", HOOK_T.format(name="pre-push").encode())]
    managed += _vendor_pairs(root) + ([] if _own_docs(root) else _managed_pairs(root))
    staged = 0
    for path, blob in managed:
        if not path.exists() or path.read_bytes() == blob:
            continue
        _stage(root, path, blob)
        staged += 1
    staged += _upgrade_claude(root)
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


def _probe_bin_af(root: Path, fails: list) -> None:
    af = root / "bin" / "af"
    if not af.is_file():
        fails.append("missing: bin/af")
    elif not os.access(af, os.X_OK):
        fails.append("not executable: bin/af")


def _probe_docs(root: Path) -> list:
    # the hint rides every line: a vendored copy's rerun cannot restore a missing doc
    names = [ANTIPATTERNS_DOC, *MANAGED_DOCS] + [LENS_DIR + p.name for p in _lens_starters()]
    return [f"{rel} missing — {PLUGIN_HINT}" for rel in names if not (root / rel).is_file()]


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
    _probe_bin_af(root, fails)
    fails += _probe_docs(root)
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
    _probe_bin_af(root, fails)
    fails += _probe_docs(root)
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


def _run_discovery(root: Path, mode, test_cmd, setup_cmd, statusline: bool) -> int:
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
    _plugin_ref(root, statusline)
    _phase_key(root, "discovery", mode)
    _vendor(root)
    _docs(root)
    _write(hook, DISCOVERY_HOOK_T, ".githooks/pre-commit")
    _exec_bit(hook)
    _hooks_path(root)
    return self_verify_discovery(root, ran_test=bool(test_cmd))


def _run_graduate(root: Path, today: str, statusline: bool) -> int:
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
    return _run_formal(root, upgrade=False, mode=None, statusline=statusline,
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


def _run_finish(root: Path, today: str, statusline: bool) -> int:
    """F-024 R3: the idempotent formal steps first (an interrupted graduation completes on
    rerun, and a red self-verify returns with the phase intact), then the phase drops only
    when nothing is owed — otherwise the finish itself writes nothing and names the debt."""
    rc = _run_formal(root, upgrade=False, mode=None, statusline=statusline)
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


def _run_formal(root: Path, upgrade: bool, mode, statusline: bool, baseline_what=None) -> int:
    _scaffold(root)
    _githooks(root)
    _write(root / CI_PATH, CI_YML, CI_PATH)
    _claude(root)
    _plugin_ref(root, statusline)
    _mode(root, mode)
    _baseline(root, *([baseline_what] if baseline_what else []))
    _vendor(root)
    _docs(root)
    if upgrade:
        _upgrade(root)
    return self_verify(root)


def run_init(root, upgrade=False, mode=None, discovery=False, graduate=False,
             test_cmd=None, setup_cmd=None, statusline=False) -> int:
    """The idempotent steps (docs/adoption.md); exit = self-verify's verdict.
    Deliberate refusals raise RuntimeError with nothing written."""
    root = Path(root)
    probe = subprocess.run(["git", "rev-parse", "--git-dir"], cwd=str(root),
                           capture_output=True)
    if probe.returncode != 0:  # guard BEFORE any writes: no scaffold-then-crash
        raise RuntimeError("not a git repository — run `git init` first "
                           "(af init wrote nothing)")
    if discovery:
        return _run_discovery(root, mode, test_cmd, setup_cmd, statusline)
    if graduate:  # one phase read dispatches: discovery opens, graduating finishes
        phase = read_phase(root)
        if phase is INVALID:
            raise RuntimeError("product/af.json is unparseable or carries an unknown phase "
                               "— fix the file; af init wrote nothing")
        if phase == "graduating":
            return _run_finish(root, date.today().isoformat(), statusline)
        if phase != "discovery":
            raise RuntimeError("not in the discovery or graduating phase — nothing to "
                               "graduate or finish; af init wrote nothing")
        return _run_graduate(root, date.today().isoformat(), statusline)
    if read_phase(root) == "discovery":  # a formal init here would strand the repo
        raise RuntimeError(f"repo is in the discovery phase — graduate with {GRADUATE_CMD} "
                           "(af init wrote nothing)")
    return _run_formal(root, upgrade, mode, statusline)
