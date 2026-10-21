"""Diff gate behind `af check --gate BASE...HEAD` (F-003). Checks a committed
git range; every finding blocks. Fail-closed: unexpected git failures raise
(the CLI maps them to exit 1); base absence is derived ONLY from diff status
letter A, never from a failed git show; unparseable feature files (either
side), bad af.json, and bad baseline.json are findings. In the discovery phase
the gate is the trace check alone (F-020 R12; `staged` = the index)."""
from __future__ import annotations

import json
import re
import subprocess
from pathlib import Path

from af_lib import spec
from af_lib.checks import ACTIVE, LOG_PATH, Finding, glob_hits, untraced
from af_lib.init import CI_PATH, DOC_FOOTPRINT, MODES, PHASES, phase_valid, read_phase

DEFAULT_WIP = 2
FEATURES_DIR = "product/features/"
AF_JSON = "product/af.json"
BASELINE = "product/baseline.json"
EXEMPT_DIRS = ("product/", ".claude/")
EXEMPT_FILES = (".gitignore",)
# adopter mode (valid baseline in effect): the af-init-installed framework
# footprint — the checker, the wiring and the docs the agents read — is
# infrastructure, like product/**; the framework repo itself has no baseline
# and keeps full strictness (F-005 amendment 3a)
FRAMEWORK_FOOTPRINT = ("bin/af", "af_lib/", ".githooks/",
                       CI_PATH, "CLAUDE.md") + DOC_FOOTPRINT
DOCISH_DIRS = ("tests/", "docs/")
OWNS_KEYS = ("code", "tests", "docs")
CHECKS_PY = "af_lib/checks.py"
# the value stops at a "#" (a comment edit is no raise); callers strip its
# trailing whitespace — no lazy quantifier, so matching stays linear per line
_MAX_RE = re.compile(r"^(MAX_[A-Z_]+)[ \t]*=([^#\n]*)", re.M)
_WAIVER_RE = re.compile(
    r"^Sync-Waived:\s+(?:((?:F|NFR)-\d{3})\s+(tests|docs|all)|refactor):\s*\S.*$")
_NOTES_T = r"Notes\s*/\s*decisions"
_REVIEW_T = r"Acceptance\s+review"
TRACE_MSG = ("untraced source change in discovery — the same commit or range must add or "
             "change a proto-plan (product/plans/<YYYY-MM-DD>-proto-<slug>.md) or " + LOG_PATH)


def _git(root, *args) -> str:
    proc = subprocess.run(["git", *args], cwd=str(root),
                          capture_output=True, text=True)
    if proc.returncode != 0:
        raise RuntimeError(f"git {' '.join(args)}: {proc.stderr.strip()}")
    return proc.stdout


def _git_test(root, *args) -> bool:
    """A git predicate: exit 0 is True, 1 is False, anything else raises (fail-closed)."""
    proc = subprocess.run(["git", *args], cwd=str(root), capture_output=True, text=True)
    if proc.returncode in (0, 1):
        return proc.returncode == 0
    raise RuntimeError(f"git {' '.join(args)}: {proc.stderr.strip()}")


def _is_ancestor(root, sha, head) -> bool:
    return _git_test(root, "merge-base", "--is-ancestor", sha, head)


def _resolve_range(root, range_spec):
    base_ref, sep, head_ref = range_spec.partition("...")
    if not sep or not base_ref or not head_ref:
        raise ValueError(f"--gate range must be BASE...HEAD, got {range_spec!r}")
    head = _git(root, "rev-parse", "--verify", f"{head_ref}^{{commit}}").strip()
    base = _git(root, "merge-base", base_ref, head).strip()
    return base, head


def _diff(root, *revs):
    """-M100%: only PURE renames are R entries (rename+edit shows as D+A)."""
    added, modified, deleted, renames = set(), set(), set(), {}
    for line in _git(root, "diff", "--name-status", "-M100%", *revs).splitlines():
        parts = line.split("\t")
        code = parts[0]
        if code.startswith(("R", "C")):
            renames[parts[1]] = parts[2]
        elif code == "A":
            added.add(parts[1])
        elif code == "D":
            deleted.add(parts[1])
        else:  # M, T
            modified.add(parts[1])
    return added, modified, deleted, renames


def _exists_at(root, rev, path) -> bool:
    return bool(_git(root, "ls-tree", rev, "--", path).strip())


def _features_at(root, rev):
    """{path: (Feature, text)} for the rev's tree + [(path, error)] parse errors."""
    feats, errors = {}, []
    listing = _git(root, "ls-tree", "-r", "--name-only", rev,
                   "--", "product/features")
    for path in listing.splitlines():
        if not path.endswith(".md"):
            continue
        text = _git(root, "show", f"{rev}:{path}")
        data, err = spec.parse_frontmatter(text)
        if err is not None:
            errors.append((path, err))
            continue
        feats[path] = (spec.Feature(path=path, raw=data,
                                    **{k: data.get(k) for k in spec.FIELDS}), text)
    return feats, errors


def _by_id(feats, label, findings):
    out = {}
    for f, text in feats.values():
        if not isinstance(f.id, str):
            findings.append(Finding("feature_files", f.path,
                                    f"missing/invalid id at {label}"))
        else:
            out[f.id] = (f, text)
    return out


def _owns(f, key) -> list:
    if isinstance(f.owns, dict) and isinstance(f.owns.get(key), list):
        return [g for g in f.owns[key] if isinstance(g, str) and g.strip()]
    return []


def _owns_of(data, key) -> list:
    owns = data.get("owns")
    if isinstance(owns, dict) and isinstance(owns.get(key), list):
        return [g for g in owns[key] if isinstance(g, str) and g.strip()]
    return []


def _hit(paths, globs) -> bool:
    return any(glob_hits(g, p) for p in paths for g in globs)


def _section(text, title_re) -> str:
    pat = re.compile(r"^##\s+" + title_re + r"\s*$", re.I)
    out, on = [], False
    for ln in text.splitlines():
        if ln.startswith("## "):
            on = bool(pat.match(ln))
            continue
        if on:
            out.append(ln)
    return "\n".join(out)


def _squash(s: str) -> str:
    return re.sub(r"\s+", "", s)


def _notes_grew(base_text, head_text) -> bool:
    """Non-whitespace addition to the parsed Notes/decisions section content."""
    b = _squash(_section(base_text, _NOTES_T)) if base_text is not None else ""
    return len(_squash(_section(head_text, _NOTES_T))) > len(b)


def _log_grew(root, base, head) -> bool:
    """Non-whitespace growth of LOG.md — whitespace-only touches don't count."""
    def at(rev):
        return _git(root, "show", f"{rev}:{LOG_PATH}") \
            if _exists_at(root, rev, LOG_PATH) else ""
    return len(_squash(at(head))) > len(_squash(at(base)))


def budget_changes(base_text, head_text) -> list:
    """(name, old, new) per MAX_* constant whose value differs; None = absent side."""
    def values(text):
        return {name: value.strip() for name, value in _MAX_RE.findall(text)}
    base, head = values(base_text), values(head_text)
    return [(n, base.get(n), head.get(n)) for n in sorted(base.keys() | head.keys())
            if base.get(n) != head.get(n)]


def _budget_raise(base_text, head_text, wall_touched, log_grew, adopter) -> list:
    """Budgets and the wall are repo-level decisions: LOG growth only, never Notes.
    An adopter's vendored MAX_* values enforce nothing, but the wall is every repo's."""
    if log_grew:
        return []
    tail = f"without a {LOG_PATH} addition in the same range"
    findings = [] if adopter else [
        Finding("budget_raise", CHECKS_PY,
                f"{name} changed ({'absent' if old is None else old} -> "
                f"{'absent' if new is None else new}) {tail}")
        for name, old, new in budget_changes(base_text, head_text)]
    if wall_touched:
        findings.append(Finding("budget_raise", CI_PATH, f"the CI wall changed {tail}"))
    return findings


def _review(text):
    sec = _section(text, _REVIEW_T)
    verdict = re.search(r"verdict:\s*(\S+)", sec)
    sha = re.search(r"reviewed-sha:\s*([0-9a-fA-F]{4,40})\b", sec)
    return (verdict.group(1) if verdict else None, sha.group(1) if sha else None)


def _waivers(root, base, head, known_ids):
    """(set of (fid, scope), repo-wide refactor flag, findings). Malformed or
    unknown-id waivers are findings — loud, never silently inert."""
    scoped, refactor, findings = set(), False, []
    for line in _git(root, "log", "--format=%B", f"{base}..{head}").splitlines():
        line = line.strip()
        if not line.startswith("Sync-Waived:"):
            continue
        m = _WAIVER_RE.match(line)
        if not m:
            findings.append(Finding("co_change", "git log",
                                    f"malformed Sync-Waived trailer: {line!r}"))
        elif m.group(1) is None:
            refactor = True
        elif m.group(1) not in known_ids:
            findings.append(Finding("co_change", "git log",
                                    f"Sync-Waived names unknown feature {m.group(1)}"))
        else:
            scoped.add((m.group(1), m.group(2)))
    return scoped, refactor, findings


def _baseline_files(root, base, head, findings):
    """Set of paths grandfathered by product/baseline.json at head, or None.
    The baseline commit must be an ancestor of the gated BASE — a baseline
    minted inside the gated range would grandfather its own backdoors."""
    if not _exists_at(root, head, BASELINE):
        return None
    raw = _git(root, "show", f"{head}:{BASELINE}")
    try:
        data = json.loads(raw)
    except ValueError as e:
        findings.append(Finding("reverse_ownership", BASELINE, f"unparseable: {e}"))
        return None
    if not isinstance(data, dict) or set(data) != {"commit"} \
            or not isinstance(data.get("commit"), str):
        findings.append(Finding("reverse_ownership", BASELINE,
                                'schema is exactly {"commit": "<sha>"}'))
        return None
    try:
        bsha = _git(root, "rev-parse", "--verify",
                    f"{data['commit']}^{{commit}}").strip()
    except RuntimeError:
        findings.append(Finding("reverse_ownership", BASELINE,
                                f"baseline commit {data['commit']} does not resolve"))
        return None
    if not _is_ancestor(root, bsha, base):
        findings.append(Finding("reverse_ownership", BASELINE,
                                "baseline commit must be an ancestor of the gated "
                                "base — a baseline set inside the range would "
                                "grandfather its own additions"))
        return None
    return set(_git(root, "ls-tree", "-r", "--name-only", bsha).splitlines())


def _wip_limit(root, head, touched, decisions, findings) -> int:
    limit = DEFAULT_WIP
    if _exists_at(root, head, AF_JSON):
        try:
            data = json.loads(_git(root, "show", f"{head}:{AF_JSON}"))
        except ValueError as e:
            findings.append(Finding("wip_limit", AF_JSON, f"unparseable: {e}"))
            data = None
        if data is not None:
            # F-007 widened af.json to the two optional keys; a typo'd mode is
            # caught the day it's written, not the day F-013 first reads it
            wl = data.get("wip_limit") if isinstance(data, dict) else None
            mode = data.get("mode") if isinstance(data, dict) else None
            phase = data.get("phase") if isinstance(data, dict) else None
            lenses = data.get("lenses") if isinstance(data, dict) else None
            why = spec.validate_model_map(data.get("models")) if isinstance(data, dict) else None
            ok = (isinstance(data, dict) and data and not why
                  and set(data) <= set(spec.AF_JSON_KEYS))
            if wl is not None and (isinstance(wl, bool)
                                   or not isinstance(wl, int) or wl < 1):
                ok = False
            if mode is not None and mode not in MODES:
                ok = False
            if lenses is not None and spec.validate_lens_list(lenses) is not None:
                ok = False
            if phase is not None and not phase_valid(phase):
                ok = False
            if not ok:
                shape = {"wip_limit": "int >= 1", "mode": "|".join(MODES),
                         "phase": "|".join(PHASES), "lenses": "non-empty list of slugs",
                         "models": "role → model name"}
                keys = " and/or ".join(f'"{k}" ({shape[k]})' for k in spec.AF_JSON_KEYS)
                findings.append(Finding("wip_limit", AF_JSON, f"schema: optional {keys}"
                                        + (f" — {why}" if why else "")))
            elif isinstance(wl, int) and not isinstance(wl, bool):
                limit = wl
    if AF_JSON in touched and not decisions:
        findings.append(Finding("wip_limit", AF_JSON,
                                "af.json changed without a decisions-line addition "
                                "(LOG.md or a feature's Notes) in the same diff"))
    return limit


def _freshness(root, head, fid, hfeat, htext) -> list:
    """R5 shipped flip: verdict + two-part freshness (spec amendment 1)."""
    path = hfeat.path
    verdict, sha = _review(htext)
    if verdict != "match" or not sha:
        return [Finding("shipped_flip", path,
                        f"{fid}: flip to shipped requires an Acceptance review "
                        f"with verdict: match and a reviewed-sha")]
    try:
        rsha = _git(root, "rev-parse", "--verify", f"{sha}^{{commit}}").strip()
    except RuntimeError:
        return [Finding("shipped_flip", path,
                        f"{fid}: reviewed-sha {sha} does not resolve")]
    if not _is_ancestor(root, rsha, head):
        return [Finding("shipped_flip", path,
                        f"{fid}: reviewed-sha {sha} is not an ancestor of the gated head")]
    if not _exists_at(root, rsha, path):
        return [Finding("shipped_flip", path,
                        f"{fid}: feature file absent at reviewed-sha {sha}")]
    data, err = spec.parse_frontmatter(_git(root, "show", f"{rsha}:{path}"))
    if err is not None:
        return [Finding("shipped_flip", path,
                        f"{fid}: unparseable at reviewed-sha {sha}: {err}")]
    if data.get("requirements") != hfeat.requirements or data.get("owns") != hfeat.owns:
        return [Finding("shipped_flip", path,
                        f"{fid}: requirements/owns differ between reviewed-sha "
                        f"{sha} and head — the review is stale")]
    globs = [g for key in OWNS_KEYS for g in _owns_of(data, key)]
    drift = sorted(p for p in _git(root, "diff", "--name-only",
                                   rsha, head).splitlines()
                   if p and p != path and any(glob_hits(g, p) for g in globs))
    if drift:
        return [Finding("shipped_flip", path,
                        f"{fid}: owned files changed after review "
                        f"({', '.join(drift[:5])}) — re-review")]
    return []


def _trace(root, spec) -> list:
    """`staged` diffs the index against HEAD; an unborn HEAD is detected positively
    (the first commit is always legal) and any other git failure raises."""
    if spec != "staged":
        changed = _diff(root, *_resolve_range(root, spec))
    elif _git_test(root, "rev-parse", "-q", "--verify", "HEAD"):
        changed = _diff(root, "--cached", "HEAD")
    else:
        changed = (), (), (), {}
    path = untraced(*changed)
    return [Finding("trace", path, TRACE_MSG)] if path else []


def run_gate(root, range_spec, strict=False) -> list:
    root = Path(root)
    if read_phase(root) == "discovery":  # INVALID routes formal; --fast's phase check is loud
        return _trace(root, range_spec)
    base, head = _resolve_range(root, range_spec)
    added, modified, deleted, renames = _diff(root, base, head)
    touched = added | modified | deleted
    findings = []

    base_feats, base_errs = _features_at(root, base)
    head_feats, head_errs = _features_at(root, head)
    for path, err in base_errs:
        findings.append(Finding("feature_files", path,
                                f"unparseable at base {base[:12]} — cannot gate "
                                f"against unparseable base, fix forward: {err}"))
    for path, err in head_errs:
        findings.append(Finding("feature_files", path,
                                f"unparseable at head {head[:12]}: {err}"))
    base_by_id = _by_id(base_feats, f"base {base[:12]}", findings)
    head_by_id = _by_id(head_feats, f"head {head[:12]}", findings)

    # 0. feature_files: deleting a feature file erases its history — retire instead;
    #    and a path may not change its id in place (laundering strips protections)
    for p in sorted(deleted):
        if p.startswith(FEATURES_DIR) and p.endswith(".md"):
            findings.append(Finding("feature_files", p,
                                    "feature file deleted — retire instead "
                                    "(files are history)"))
    for p in sorted(set(base_feats) & set(head_feats)):
        bid, hid = base_feats[p][0].id, head_feats[p][0].id
        if isinstance(bid, str) and isinstance(hid, str) and bid != hid:
            findings.append(Finding("feature_files", p,
                                    f"id changed in place ({bid} -> {hid}) — ids "
                                    f"are permanent; retire and add a new file"))

    scoped, refactor, wfinds = _waivers(root, base, head,
                                        set(base_by_id) | set(head_by_id))
    findings += wfinds
    retiring = {fid for fid, (hf, _) in head_by_id.items()
                if hf.status == "retired"
                and (fid not in base_by_id or base_by_id[fid][0].status != "retired")}
    # decisions evidence = non-whitespace growth of LOG.md or any feature's Notes
    log_grew = _log_grew(root, base, head)
    decisions = log_grew or any(
        _notes_grew(base_by_id[fid][1] if fid in base_by_id else None, text)
        for fid, (_, text) in head_by_id.items())

    def union_owns(fid, key):
        globs = []
        for m in (base_by_id, head_by_id):
            if fid in m:
                globs += [g for g in _owns(m[fid][0], key) if g not in globs]
        return globs

    # 1. co_change: base∪head owns of features active on either side (C3)
    for fid in sorted(set(base_by_id) | set(head_by_id)):
        sides = [m[fid][0] for m in (base_by_id, head_by_id) if fid in m]
        path = sides[-1].path
        if not any(f.status in ACTIVE for f in sides) or fid in retiring:
            continue
        if not _hit(touched, union_owns(fid, "code")):
            continue
        for key in ("tests", "docs"):
            globs = union_owns(fid, key)
            if not globs or refactor or (fid, "all") in scoped \
                    or (fid, key) in scoped or _hit(touched, globs):
                continue
            findings.append(Finding("co_change", path,
                                    f"{fid}: owns.code touched without owns.{key} — "
                                    f"co-change or waive "
                                    f"(Sync-Waived: {fid} {key}: <reason>)"))

    # 2. reverse_ownership: post-baseline, active (in-progress/shipped) owners only;
    #    a retiring feature's base-side owns still count (retiring PR is exempt).
    #    Adopter mode is NOT self-grantable: the exemptions apply only when the
    #    baseline already existed at the gated base, or the range is a genuine
    #    adoption (zero feature files at base). A baseline introduced into an
    #    af-managed repo is itself a finding — one PR must never be able to
    #    downgrade a strict repo (diff-critic D1).
    baseline = _baseline_files(root, base, head, findings)
    if BASELINE in touched and not decisions:
        findings.append(Finding("reverse_ownership", BASELINE,
                                "baseline.json changed without a decisions-line "
                                "addition in the same diff"))
    base_managed = any(p.endswith(".md") for p in _git(
        root, "ls-tree", "-r", "--name-only", base,
        "--", "product/features").splitlines())
    if BASELINE in added and base_managed:
        findings.append(Finding("reverse_ownership", BASELINE,
                                "baseline.json cannot be introduced into an "
                                "af-managed repo (adopter mode is not "
                                "self-grantable; adoption = af init on a pre-af "
                                "repo)"))
    adopter = baseline is not None and (
        _exists_at(root, base, BASELINE)
        or (BASELINE in added and not base_managed))
    active_globs = [g for f, _ in head_feats.values() if f.status in ACTIVE
                    for key in OWNS_KEYS for g in _owns(f, key)]
    active_globs += [g for fid in retiring if fid in base_by_id
                     for key in OWNS_KEYS for g in _owns(base_by_id[fid][0], key)]
    for p in sorted(added | modified):
        if p.startswith(EXEMPT_DIRS) or p in EXEMPT_FILES:
            continue
        if any(glob_hits(g, p) for g in active_globs):
            continue
        if adopter and (p in baseline
                        or any(glob_hits(g, p) for g in FRAMEWORK_FOOTPRINT)):
            continue
        docish = p.startswith(DOCISH_DIRS) or p.endswith(".md")
        if docish and not strict:
            continue
        findings.append(Finding("reverse_ownership", p,
                                f"unowned {'tests/docs (--strict)' if docish else 'code'}: "
                                f"no in-progress/shipped feature owns this path"))

    # 2b. budget_raise (F-002 R8): base is the merge-base, so main's own later
    #     budget moves never leak into a branch's range
    texts = [_git(root, "show", f"{rev}:{CHECKS_PY}")
             if _exists_at(root, rev, CHECKS_PY) else "" for rev in (base, head)]
    wall_touched = CI_PATH in touched | set(renames) | set(renames.values())
    findings += _budget_raise(*texts, wall_touched, log_grew, adopter)

    # 3. shipped_requirements: parsed base-vs-head comparison, not hunks (C16);
    #    owns changes of a shipped feature need the same ceremony (D6 — widened
    #    owns would launder arbitrary code into cheap ownership)
    for fid, (bf, btext) in sorted(base_by_id.items()):
        hf = head_by_id.get(fid)
        if bf.status != "shipped" or hf is None:
            continue
        if (bf.requirements != hf[0].requirements or bf.owns != hf[0].owns) \
                and not _notes_grew(btext, hf[1]):
            findings.append(Finding("shipped_requirements", hf[0].path,
                                    f"{fid}: requirements/owns of a shipped feature "
                                    f"changed without a Notes/decisions addition"))

    # 4. status_flip: must touch an owned file — the feature's own file subtracted
    #    (C12) and the exempt zone ineligible (D5: product/** paths listed in owns
    #    are not flip tickets); flips to retired are handled by check 6.
    #    R4 amendment (2026-09-06): a flip to shipped whose full R5 freshness
    #    evidence passes needs no owned-file touch — R5 already ties that flip to
    #    reviewed, landed content (merge-first-done-after flow); ANY freshness
    #    finding restores the demand fail-closed (check 6 re-runs _freshness
    #    unconditionally and surfaces the findings — duplicate loudness on the
    #    failure path is accepted)
    flip_eligible = {p for p in touched
                     if not (p.startswith(EXEMPT_DIRS) or p in EXEMPT_FILES)}
    for fid in sorted(set(base_by_id) & set(head_by_id)):
        bf, (hf, htext) = base_by_id[fid][0], head_by_id[fid]
        if bf.status == hf.status or hf.status == "retired":
            continue
        globs = [g for key in OWNS_KEYS for g in union_owns(fid, key)]
        if not _hit(flip_eligible - {bf.path, hf.path}, globs):
            if hf.status == "shipped" \
                    and not _freshness(root, head, fid, hf, htext):
                continue
            findings.append(Finding("status_flip", hf.path,
                                    f"{fid}: status {bf.status} -> {hf.status} without "
                                    f"touching an owned file (drive-by flip)"))

    # 5. wip_limit: evaluated on the head tree of every gated range (amendment 3)
    limit = _wip_limit(root, head, touched, decisions, findings)
    wip = sorted(fid for fid, (f, _) in head_by_id.items()
                 if f.status == "in-progress")
    if len(wip) > limit:
        findings.append(Finding("wip_limit", FEATURES_DIR,
                                f"{len(wip)} in-progress features > wip_limit "
                                f"{limit}: {', '.join(wip)}"))

    # 6. shipped_flip (incl. new-at-shipped, A4) + retire semantics
    for fid, (hf, htext) in sorted(head_by_id.items()):
        b = base_by_id.get(fid)
        if fid in retiring:
            if not (_notes_grew(b[1] if b else None, htext) or log_grew):
                findings.append(Finding("shipped_flip", hf.path,
                                        f"{fid}: retiring requires a decisions entry "
                                        f"in the same diff"))
        elif hf.status == "shipped" and (b is None or b[0].status != "shipped"):
            findings += _freshness(root, head, fid, hf, htext)
    return findings
