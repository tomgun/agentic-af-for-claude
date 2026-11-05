"""`af statusline` (F-005 R10, R11): the Claude Code status bar, rendered from the statusLine
JSON payload on stdin and the repo's files — the one module that knows that payload's shape.
Contract: docs/adoption.md."""
from __future__ import annotations

import json
import math
import os
import subprocess
from pathlib import Path

from af_lib import init, spec, status

GIT_TIMEOUT = 5
SHOWN_IDS = 3  # past this ' +N', so the blocked count stays inside the width Claude Code truncates at


def _dig(payload, *path):
    """The value at `path`, None as soon as a step is not an object."""
    for key in path:
        payload = payload.get(key) if isinstance(payload, dict) else None
    return payload


def _percent(value):
    """`NN%` for a finite number that is not a bool; NaN and Infinity parse as floats and raise in round."""
    ok = isinstance(value, (int, float)) and not isinstance(value, bool) and math.isfinite(value)
    return f"{round(value)}%" if ok else None


def _model(payload):
    name = _dig(payload, "model", "display_name")
    return (status._line(name) or None) if isinstance(name, str) else None


def _ctx(payload):
    used = _percent(_dig(payload, "context_window", "used_percentage"))
    return f"ctx: {used}" if used else None


def _rate(payload):
    windows = [f"{label}:{used}" for label, key in (("5h", "five_hour"), ("7d", "seven_day"))
               if (used := _percent(_dig(payload, "rate_limits", key, "used_percentage")))]
    return " ".join(windows) + " used" if windows else None


def _guarded(segment, payload):
    """One segment's failure drops that segment only (R10)."""
    try:
        return segment(payload)
    except Exception:
        return None


def segments(payload, repo, af) -> list:
    """The ordered segments with every missing one dropped; pure over its arguments."""
    return [s for s in (_guarded(_model, payload), repo, _guarded(_ctx, payload),
                        _guarded(_rate, payload), af) if s]


def _folder(directory) -> str:
    """A directory's basename as one control-free line; `/` has none, so the bar is never empty."""
    return status._line(Path(directory).name) or "af"


def format_repo(top, branch, dirty, directory) -> str:
    """`<repo>:<branch>` with `*` when dirty; outside git (or refused by it) the bare folder."""
    if top is None:
        return _folder(directory)
    return f"{_folder(top)}:{status._line(branch or '')}{'*' if dirty else ''}"


def _git(directory, *args):
    """The module's one subprocess: stdout, or None on a non-zero exit, a missing git or the
    timeout. --no-optional-locks: the bar fires while the agent commits, and a plain status
    would take .git/index.lock."""
    try:
        proc = subprocess.run(["git", "--no-optional-locks", *args], cwd=directory,
                              capture_output=True, text=True, errors="replace",
                              timeout=GIT_TIMEOUT)
    except (OSError, subprocess.TimeoutExpired):
        return None
    return proc.stdout.strip() if proc.returncode == 0 else None


def repo_segment(directory) -> tuple:
    """(the repo segment, the git top-level or None); symbolic-ref fails exactly on a
    detached HEAD, whose short sha then fills the branch slot."""
    top = _git(directory, "rev-parse", "--show-toplevel")
    branch = (_git(directory, "symbolic-ref", "--short", "-q", "HEAD")
              or _git(directory, "rev-parse", "--short", "HEAD"))
    dirty = bool(_git(directory, "status", "--porcelain"))
    return format_repo(top, branch, dirty, directory), top


def af_segment(root):
    """R11, file reads only — never derive, the checks, gh or pytest; None outside an af repo."""
    root = Path(root)
    if not ((root / "product" / "af.json").is_file() or (root / "product" / "features").is_dir()):
        return None
    if init.read_phase(root) == "discovery":
        plans, open_ = status.discovery_state(root)
        return f"af: DISCOVERY · proto-plans {len(plans)} · open {len(open_)}"
    ids, blocked = status.progress(spec.load_features(root)[0])
    more = f" +{len(ids) - SHOWN_IDS}" if len(ids) > SHOWN_IDS else ""
    work = f"af: {', '.join(ids[:SHOWN_IDS])}{more} in-progress" if ids else "af: idle"
    return work + (f" · blocked {blocked}" if blocked else "")


def _payload(stdin) -> dict:
    """The JSON object on stdin, else {}; a terminal is never read, so a human gets a preview, not a hang."""
    if stdin is None or stdin.isatty():
        return {}
    try:
        data = json.loads(stdin.read().decode("utf-8", errors="replace"))
    except (ValueError, RecursionError):
        return {}
    return data if isinstance(data, dict) else {}


def line(stdin) -> str:
    """The bar for one statusLine run; never raises — a non-zero exit blanks the bar and
    Claude Code hides stderr."""
    directory = ""
    try:
        payload = _payload(stdin)
        given = _dig(payload, "workspace", "current_dir")
        directory = given if isinstance(given, str) and given else os.getcwd()
        try:
            repo, top = repo_segment(directory)
        except Exception:
            repo, top = _folder(directory), None
        try:
            af = af_segment(top or directory)
        except Exception:
            af = None
        return " | ".join(segments(payload, repo, af))
    except Exception:
        return _folder(directory)
