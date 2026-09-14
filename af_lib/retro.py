"""Deterministic backend behind `/af:retro` (F-014, R1/R2/R5) — the F-010
`af_lib/backlog.py` precedent for a generic-command router. Counts commit
trailers from git history (`Sync-Waived:`, the new `Rule-Skipped:`), turns
3+ occurrences into promotion/demotion candidates, and lists shipped-feature
owned files dormant and unreferenced since a validated `--since` ref. Never
auto-applies anything — every function returns data for the router/human to
act on, and R3 (drift audit) is a fresh-context content-judgment step this
module deliberately does not attempt."""
from __future__ import annotations

import re
import subprocess
from pathlib import Path

from af_lib import gate, spec
from af_lib.checks import glob_hits

WAIVER_RE = gate._WAIVER_RE  # reused, never reimplemented
SKIP_RE = re.compile(r"^Rule-Skipped:\s+([\w.\-\/]+):\s*\S.*$")
OWNS_KEYS = ("code", "tests", "docs")
# commands/*.md and skills/*/SKILL.md are referenced elsewhere by their
# /af:<name> invocation form, never their bare filename
_COMMAND_RE = re.compile(r"^commands/([^/]+)\.md$")
_SKILL_RE = re.compile(r"^skills/([^/]+)/SKILL\.md$")


def _git(root, *args) -> str:
    proc = subprocess.run(["git", *args], cwd=str(root),
                          capture_output=True, text=True)
    if proc.returncode != 0:
        raise RuntimeError(f"git {' '.join(args)}: {proc.stderr.strip()}")
    return proc.stdout


def _trailers(root, pattern) -> list:
    """Every line of every reachable commit's message (`--all`, not just the
    checked-out branch — waivers/skips can live on unmerged branches too)
    matching `pattern` at the line start."""
    out = []
    for line in _git(root, "log", "--all", "--format=%B").splitlines():
        line = line.strip()
        if pattern.match(line):
            out.append(line)
    return out


def count_waivers(root) -> dict:
    """{"<feature-or-refactor> <key>": count} from Sync-Waived: trailers."""
    counts = {}
    for line in _trailers(root, WAIVER_RE):
        m = WAIVER_RE.match(line)
        key = "refactor" if m.group(1) is None else f"{m.group(1)} {m.group(2)}"
        counts[key] = counts.get(key, 0) + 1
    return counts


def count_skips(root) -> dict:
    """{"<rule-name>": count} from Rule-Skipped: trailers. Malformed trailers
    are silently not counted — same class as af backlog's "malformed" bucket,
    no new blocking finding for this feature to introduce (Scope)."""
    counts = {}
    for line in _trailers(root, SKIP_RE):
        m = SKIP_RE.match(line)
        key = m.group(1)
        counts[key] = counts.get(key, 0) + 1
    return counts


def _resolve_since(root, since_ref):
    """Resolves since_ref and validates it's an ancestor of HEAD (same
    ancestor-check pattern as af_lib.gate._is_ancestor). Raises RuntimeError
    on a bad or non-ancestor ref — never a silent fallback to some default
    window. Returns (resolved SHA, author date)."""
    try:
        sha = _git(root, "rev-parse", "--verify", f"{since_ref}^{{commit}}").strip()
    except RuntimeError:
        raise RuntimeError(f"--since {since_ref!r} does not resolve to a commit")
    head = _git(root, "rev-parse", "--verify", "HEAD^{commit}").strip()
    if not gate._is_ancestor(root, sha, head):
        raise RuntimeError(f"--since {since_ref!r} ({sha}) is not an ancestor of HEAD")
    date = _git(root, "show", "-s", "--format=%aI", sha).strip()
    return sha, date


def promotion_candidates(root, threshold=3) -> list:
    """Merges count_waivers + count_skips (different namespaces — a waiver
    key always has an F-NNN/refactor prefix, a skip key never does, so no
    collision) — entries at or above threshold as {"key", "count", "kind"}.
    Pure arithmetic; never infers promote-vs-demote direction (that's the
    router's human-facing report, not this function)."""
    out = []
    for key, count in count_waivers(root).items():
        if count >= threshold:
            out.append({"key": key, "count": count, "kind": "waiver"})
    for key, count in count_skips(root).items():
        if count >= threshold:
            out.append({"key": key, "count": count, "kind": "skip"})
    return out


def _reference_name(path: str) -> str:
    """The name a file is expected to be referenced by elsewhere: a bare
    basename, except commands/*.md and skills/*/SKILL.md which are invoked
    (and so referenced in prose) by their /af:<name> form."""
    m = _COMMAND_RE.match(path) or _SKILL_RE.match(path)
    if m:
        return f"/af:{m.group(1)}"
    return Path(path).name


def _untouched_since(root, since_ref, path) -> bool:
    return _git(root, "log", f"{since_ref}..HEAD", "--", path).strip() == ""


def _unreferenced_elsewhere(root, path) -> bool:
    """A basename/`/af:<name>` hit inside `product/features/` is the owning
    feature's own `owns.*` bookkeeping line naming this very file — the
    enumeration mechanism part (a) already consumes, never evidence of
    actual use — so it is excluded here alongside the candidate's own path,
    or every owned file would always appear self-referenced and R5 would
    never surface anything (verified: `git grep --fixed-strings` on a
    basename like `a.py` matches the substring inside the frontmatter's own
    `src/a.py` owns entry)."""
    name = _reference_name(path)
    proc = subprocess.run(
        ["git", "grep", "-l", "--fixed-strings", name],
        cwd=str(root), capture_output=True, text=True)
    if proc.returncode not in (0, 1):
        raise RuntimeError(f"git grep: {proc.stderr.strip()}")
    hits = [p for p in proc.stdout.splitlines()
            if p and p != path and not p.startswith(gate.FEATURES_DIR)]
    return not hits


def deletion_candidates(root, since_ref) -> list:
    """Shipped-feature owns.code/tests/docs glob hits, untouched since
    since_ref AND unreferenced (by basename, or /af:<name> form for
    commands/*.md and skills/*/SKILL.md) anywhere else in tracked content.
    Heuristic proxy for "unused" (dormant + unreferenced), not proof of
    non-use — named, not hidden, in the router's report text."""
    _resolve_since(root, since_ref)  # fail loudly first, never silently narrow
    features, errors = spec.load_features(root)
    if errors:
        raise RuntimeError("unparseable feature file(s): " + "; ".join(
            f"{e.path}: {e.message}" for e in errors))
    tracked = [p for p in _git(root, "ls-tree", "-r", "--name-only", "HEAD")
              .splitlines() if p]
    candidates = set()
    for f in features:
        if f.status != "shipped" or not isinstance(f.owns, dict):
            continue
        globs = [g for key in OWNS_KEYS for g in f.owns.get(key) or []
                 if isinstance(g, str) and g.strip()]
        for rel in tracked:
            if any(glob_hits(g, rel) for g in globs) \
                    and _untouched_since(root, since_ref, rel) \
                    and _unreferenced_elsewhere(root, rel):
                candidates.add(rel)
    return sorted(candidates)


def unwatched(root) -> list:
    """F-020 R8: shipped features whose owns.tests is empty — co-change is silent
    for them (a code change never demands a test change), so the retro names
    them instead of assuming coverage. Sorted IDs; unparseable files raise."""
    features, errors = spec.load_features(root)
    if errors:
        raise RuntimeError("unparseable feature file(s): " + "; ".join(
            f"{e.path}: {e.message}" for e in errors))
    return sorted(f.id for f in features
                  if f.status == "shipped" and isinstance(f.id, str)
                  and not gate._owns(f, "tests"))
