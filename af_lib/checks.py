"""Deterministic checks behind `af check` (F-002). Pure functions returning
Findings; single severity — every finding blocks (no advisory tier). Consumes
af_lib.spec: run_checks parses once and shares the result across checks."""
from __future__ import annotations

import json
import os
import re
import shlex
import subprocess
from dataclasses import dataclass
from functools import lru_cache
from pathlib import Path

from af_lib import init, spec

ACTIVE = ("in-progress", "shipped")
# F-023 R7: the project default lens set for every code-owning feature; product/af.json
# `lenses` overrides it project-wide, a feature's `<slug>: off — <reason>` drops one
DEFAULT_LENSES = ("simplicity", "code-quality", "resilience", "security",
                  "performance", "type-safety", "testing")
LENS_PLACEHOLDER = init.LENS_PLACEHOLDER  # one literal: the seed writer owns it
LOC_DIRS = ("bin", "af_lib", ".githooks", "hooks")
LOC_EXTS = (".py", ".sh")
MAX_CLAUDE_LINES = 60
MAX_CLAUDE_BYTES = 6144
MAX_LOC = 3960
MAX_HOOKS = 2
MAX_SKILLS = 8
MAX_COMMANDS = 12
MAX_FEATURES = 25
LOG_PATH = "product/decisions/LOG.md"
# R7's grammar is narrow on purpose (line start, backtick, quote, slash before `af `) so
# prose like "the af block" stays prose; a collision it does catch is reworded
CMD_RE = re.compile(r"/af:([a-z0-9-]+)")
SUB_RE = re.compile(r"(?:^|[`\"'/])af ([a-z][a-z-]*)(?: ([a-z][a-z-]*))?")
SPAN_CLOSE = "<!-- /af:framework -->"  # F-005's managed-span closer: the one exemption
SPAN_PRE = SPAN_CLOSE.index("/af:")
DEAD_REFS_EXEMPT = ("product/", "tests/")  # history and red fixtures may quote a dead token
PROTO_GLOB = "product/plans/????-??-??-proto-*.md"
# discovery trace (F-020 R12): docs, tests, configs and lockfiles are source on
# purpose — landed = traced, no carve-outs to argue about
TRACE_EXEMPT = ("product/", ".github/", ".claude/", ".githooks/", "bin/", "af_lib/")
TRACE_EXEMPT_FILES = ("CLAUDE.md", ".gitignore")


@dataclass
class Finding:
    check: str
    path: str
    message: str


def _rel(path, root) -> str:
    try:
        return Path(path).resolve().relative_to(Path(root).resolve()).as_posix()
    except ValueError:
        return str(path)


def _owns_globs(f) -> list:
    out = []
    if isinstance(f.owns, dict):
        for key in ("code", "tests", "docs"):
            val = f.owns.get(key)
            if isinstance(val, list):
                out += [(key, g) for g in val if isinstance(g, str) and g.strip()]
    return out


def check_nonempty(root, features, errors) -> list:
    """A gate must never pass vacuously: zero feature files (or a missing
    product/features dir) is itself a finding. Always runs at full scope."""
    if features or errors:
        return []
    base = Path(root) / "product" / "features"
    return [Finding("schema", str(base), "no features found — wrong root?")]


def check_discovery(features, errors) -> list:
    """Discovery phase: any feature file, parsed or not, is a finding — specs begin at graduation."""
    return [Finding("phase", path, "feature file present in discovery phase — "
                    f"graduate first: {init.GRADUATE_CMD}")
            for path in sorted([f.path for f in features] + [e.path for e in errors])]


def check_schema(features, errors) -> list:
    """Every feature file parses (ParseErrors are findings) and validates;
    each validation error names its field, the finding carries the path."""
    out = [Finding("schema", e.path, e.message) for e in errors]
    for f in features:
        out += [Finding("schema", f.path, msg) for msg in spec.validate(f)]
    return out


def check_duplicate_id(features) -> list:
    return [Finding("duplicate_id", "product/features", msg)
            for msg in spec.find_duplicate_ids(features)]


def _glob_exists(root: Path, pattern: str) -> bool:
    if pattern.endswith("/"):  # trailing slash = the directory subtree
        d = root / pattern.rstrip("/")
        return d.is_dir() and any(p.is_file() for p in d.rglob("*"))
    try:
        return any(p.is_file() for p in root.glob(pattern))  # a bare dir is not a match
    except (ValueError, NotImplementedError):
        return False


def check_refs(root, features) -> list:
    """Status-scoped: each in-progress/shipped owns glob must match >=1 existing
    file, and owns.code+tests+docs all empty is a finding. backlog/retired are
    fully exempt — planning precedes code, dead refs stay green there."""
    root = Path(root)
    out = []
    for f in features:
        if f.status not in ACTIVE:
            continue
        globs = _owns_globs(f)
        if not globs:
            out.append(Finding("refs", f.path,
                               f"{f.id}: owns.code+tests+docs all empty on a {f.status} feature"))
            continue
        for key, g in globs:
            if not _glob_exists(root, g):
                out.append(Finding("refs", f.path,
                                   f"{f.id}: owns.{key} glob {g!r} matches no existing file"))
    return out


def _af_json(root) -> dict:
    """product/af.json as an object; {} when absent, unparseable or not one (phase's findings)."""
    try:
        data = json.loads((Path(root) / "product" / "af.json").read_text(encoding="utf-8"))
    except (ValueError, OSError):
        return {}
    return data if isinstance(data, dict) else {}


def project_defaults(root):
    """(slugs, findings): DEFAULT_LENSES unless product/af.json carries `lenses` (`null`
    = absent, as wip_limit — the gate reads it the same way); an invalid value keeps the
    defaults AND is a finding (spec.validate_lens_list — the same guard feature entries
    face, and `[]` is not an off switch)."""
    lenses = _af_json(root).get("lenses")
    if lenses is None:
        return list(DEFAULT_LENSES), []
    why = spec.validate_lens_list(lenses)
    if why is not None:
        return list(DEFAULT_LENSES), [Finding("lenses", "product/af.json", why)]
    return list(lenses), []


def effective_lenses(root, f):
    """The ONE effective-set function (every altitude reads it via `af spec lenses`), for
    validated features only → (sorted slugs, {slug: "project default" | "added"}, drops
    [(slug, reason)]). Union first, then the drops — a reasoned drop beats a default;
    an explicit add holds whether or not the feature owns code."""
    adds, drops = spec.parse_lens_entries(f.lenses)
    code = f.owns.get("code")
    origin = {s: "project default" for s in (project_defaults(root)[0] if code else ())}
    origin.update((s, "added") for s in adds)
    slugs = sorted(set(origin) - {s for s, _ in drops})
    return slugs, {s: origin[s] for s in slugs}, drops


def check_lenses(root, features) -> list:
    """Status-scoped like refs: every slug of an in-progress/shipped feature's EFFECTIVE
    set resolves to docs/lenses/<slug>.md, readable as UTF-8, with no unfilled
    ## Project specifics; backlog is exempt (/af:plan's copy-and-fill pass lands the
    doc). A feature whose lenses: has a schema error is check_schema's and is skipped
    here — no path is joined from an unvalidated entry; project_defaults' finding is
    emitted once per run."""
    root = Path(root)
    out = project_defaults(root)[1]
    for f in features:
        if f.status not in ACTIVE or spec.validate(f):  # check_schema owns the invalid file
            continue
        slugs, origin, _ = effective_lenses(root, f)
        for slug in slugs:
            rel = f"docs/lenses/{slug}.md"
            doc = root / rel
            if not doc.is_file():
                msg = f" ({origin[slug]}) has no {rel}"
            else:
                try:
                    msg = "" if LENS_PLACEHOLDER not in doc.read_text(encoding="utf-8") \
                        else f" has unfilled ## Project specifics in {rel}"
                except (UnicodeDecodeError, OSError):
                    msg = f": {rel} is not readable as UTF-8"
            if msg:
                out.append(Finding("lenses", f.path, f"{f.id}: lens {slug!r}{msg}"))
    return out


def check_models(root) -> list:
    why = spec.validate_model_map(_af_json(root).get("models"))
    return [] if why is None else [Finding("models", "product/af.json", why)]


_SHELL_OPS = {";", "&&", "||", "|", ">", ">>", "<", "<<", "&", "(", ")"}


def _argv(cmd: str):
    """test: is one command, never a shell script — the argument-array rule
    applied to the checker itself. Returns (argv, None) or (None, reason)."""
    lex = shlex.shlex(cmd, posix=True, punctuation_chars=True)
    lex.whitespace_split = True
    try:
        toks = list(lex)
    except ValueError as e:
        return None, f"unparseable: {e}"
    if not toks:
        return None, "empty command"
    bad = [t for t in toks if t in _SHELL_OPS or t.startswith("`")]
    if bad:
        return None, "shell operators not allowed: " + " ".join(bad)
    return toks, None


def check_tests(root, features, timeout=300) -> list:
    """--all only: execute requirement test commands of shipped and in-progress
    features (never backlog/retired); manual: true requirements are skipped.
    Each command runs as an argv from repo root with no shell; a command that
    needs one is a finding and never runs. Nonzero exit, timeout, or an
    unrunnable command = finding naming the requirement id + command."""
    out = []
    for f in features:
        if f.status not in ACTIVE or not isinstance(f.requirements, list):
            continue
        for r in f.requirements:
            if not isinstance(r, dict) or r.get("manual") is True:
                continue
            cmd = r.get("test")
            if not isinstance(cmd, str) or not cmd.strip():
                continue
            rid = r.get("id")
            argv, why = _argv(cmd)
            if argv is None:
                out.append(Finding("tests", f.path, f"{f.id} {rid}: {why}: {cmd}"))
                continue
            try:
                proc = subprocess.run(argv, cwd=str(root), capture_output=True,
                                      timeout=timeout)
            except subprocess.TimeoutExpired:
                out.append(Finding("tests", f.path,
                                   f"{f.id} {rid}: timeout after {timeout}s: {cmd}"))
                continue
            except OSError as e:
                out.append(Finding("tests", f.path,
                                   f"{f.id} {rid}: cannot run ({e.strerror}): {cmd}"))
                continue
            if proc.returncode != 0:
                out.append(Finding("tests", f.path,
                                   f"{f.id} {rid}: exit {proc.returncode}: {cmd}"))
    return out


def count_loc(text: str) -> int:
    """Countable line: non-empty after strip() and not starting with '#'.
    Docstrings and trailing-comment lines count as code (gaming-resistant)."""
    return sum(1 for ln in text.splitlines()
               if ln.strip() and not ln.strip().startswith("#"))


def loc_files(root) -> list:
    """Files under bin/, af_lib/, .githooks/, hooks/ with a .py/.sh extension,
    or a '#!' first line regardless of extension. tests/ excluded by construction."""
    root = Path(root)
    out = []
    for d in LOC_DIRS:
        base = root / d
        if not base.is_dir():
            continue
        for p in sorted(base.rglob("*")):
            if not p.is_file():
                continue
            if p.suffix in LOC_EXTS:
                out.append(p)
            else:
                try:
                    with p.open("r", encoding="utf-8", errors="replace") as fh:
                        if fh.readline().startswith("#!"):
                            out.append(p)
                except OSError:
                    continue
    return out


def total_loc(root) -> int:
    return sum(count_loc(p.read_text(encoding="utf-8", errors="replace"))
               for p in loc_files(root))


def _hook_entries(node) -> int:
    if isinstance(node, dict):
        own = 1 if node.get("type") == "command" else 0
        return own + sum(_hook_entries(v) for v in node.values())
    if isinstance(node, list):
        return sum(_hook_entries(v) for v in node)
    return 0


def adopter_mode(root) -> bool:
    """A schema-VALID product/baseline.json — a garbage file never disables a check
    (fail-closed), and the gate blocks introducing a baseline into an af-managed
    repo in the first place (diff-critic D1)."""
    bl = Path(root) / "product" / "baseline.json"
    if not bl.is_file():
        return False
    try:
        data = json.loads(bl.read_text(encoding="utf-8"))
    except (ValueError, OSError):
        return False
    return isinstance(data, dict) and set(data) == {"commit"} \
        and isinstance(data.get("commit"), str)


def check_budgets(root) -> list:
    """Adopter mode returns no findings: the budgets are this framework's own
    anti-accretion immune system, not limits imposed on adopters (F-005
    amendment 3b)."""
    root = Path(root)
    if adopter_mode(root):
        return []
    out = []
    claude = root / "CLAUDE.md"
    if not claude.is_file():
        out.append(Finding("budgets", str(claude), "CLAUDE.md missing"))
    else:
        raw = claude.read_bytes()
        n_lines = len(raw.decode("utf-8", errors="replace").splitlines())
        if n_lines > MAX_CLAUDE_LINES:
            out.append(Finding("budgets", str(claude),
                               f"{n_lines} lines > {MAX_CLAUDE_LINES}"))
        if len(raw) > MAX_CLAUDE_BYTES:
            out.append(Finding("budgets", str(claude),
                               f"{len(raw)} bytes > {MAX_CLAUDE_BYTES}"))
    loc = total_loc(root)
    if loc > MAX_LOC:
        out.append(Finding("budgets", "/".join(LOC_DIRS),
                           f"custom LOC {loc} > {MAX_LOC}"))
    hooks_json = root / "hooks" / "hooks.json"
    if hooks_json.is_file():  # absent file counts as 0 hooks
        try:
            n_hooks = _hook_entries(json.loads(hooks_json.read_text(encoding="utf-8")))
        except (json.JSONDecodeError, OSError) as e:
            out.append(Finding("budgets", str(hooks_json), f"unparseable hooks.json: {e}"))
        else:
            if n_hooks > MAX_HOOKS:
                out.append(Finding("budgets", str(hooks_json),
                                   f"{n_hooks} hook command entries > {MAX_HOOKS}"))
    for label, pattern, cap in (("skills", "skills/*/SKILL.md", MAX_SKILLS),
                                ("commands", "commands/*.md", MAX_COMMANDS)):
        n = len(list(root.glob(pattern)))
        if n > cap:
            out.append(Finding("budgets", pattern, f"{n} {label} > {cap}"))
    fdir = root / "product" / "features"
    n_feat = len(list(fdir.rglob("F-*.md"))) if fdir.is_dir() else 0
    if n_feat > MAX_FEATURES:
        out.append(Finding("budgets", str(fdir), f"{n_feat} features > {MAX_FEATURES}"))
    return out


def scan_file(path, data: bytes, commands, verbs) -> list:
    """R7's classifier over one file's bytes: each /af:<name> is in `commands`; each
    af <word> is a key of `verbs` and, when that subcommand has subparsers, a captured
    second word is one of them. Bytes that are not UTF-8 are one finding, nothing else."""
    try:
        text = data.decode("utf-8")
    except UnicodeDecodeError as e:
        return [Finding("dead_refs", path, f"not UTF-8 ({e.reason} at byte {e.start})")]
    out = []
    for n, line in enumerate(text.split("\n"), 1):
        for m in CMD_RE.finditer(line):
            if m[1] not in commands and not line.startswith(SPAN_CLOSE, m.start() - SPAN_PRE):
                out.append(Finding("dead_refs", path,
                                   f"line {n}: /af:{m[1]} names no commands/{m[1]}.md"))
        for m in SUB_RE.finditer(line):
            sub, word = m[1], m[2]
            if sub not in verbs:
                out.append(Finding("dead_refs", path,
                                   f"line {n}: `af {sub}` is not a registered subcommand"))
            elif verbs[sub] and word is not None and word not in verbs[sub]:
                out.append(Finding("dead_refs", path, f"line {n}: `af {sub} {word}` is "
                                   f"not a registered `af {sub}` subcommand"))
    return out


def tracked(root) -> list:
    """The index, never a walk: ignored trees (worktrees, caches) are never scanned.
    A git failure raises — the CLI maps it to exit 1, never an empty scan."""
    proc = subprocess.run(["git", "ls-files", "-z"], cwd=str(root), capture_output=True)
    if proc.returncode != 0:
        raise RuntimeError(f"git ls-files: {proc.stderr.decode(errors='replace').strip()}")
    return [os.fsdecode(p) for p in proc.stdout.split(b"\0") if p]


def check_dead_refs(root, verbs) -> list:
    """R7: unscoped like budgets, and standing down with them in adopter mode — the
    plugin's commands/ is not beside a vendored checker, and an adopter's prose is not
    the framework's to reword. A symlink is never followed; a name carrying a control
    character is a finding and the file is not read (the name is PR-controlled output)."""
    root = Path(root)
    if adopter_mode(root):
        return []
    commands = {p.stem for p in root.glob("commands/*.md")}
    out = []
    for rel in tracked(root):
        path = root / rel
        if rel.startswith(DEAD_REFS_EXEMPT) or path.is_symlink() or not path.is_file():
            continue
        if any(ord(c) < 0x20 or ord(c) == 0x7f for c in rel):
            out.append(Finding("dead_refs", repr(rel), "path contains control characters"))
            continue
        out += scan_file(rel, path.read_bytes(), commands, verbs)
    return out


@lru_cache(maxsize=None)
def _glob_re(pattern: str):
    out, i = [], 0
    while i < len(pattern):
        if pattern.startswith("**", i):
            out.append(".*")
            i += 2
        elif pattern[i] == "*":
            out.append("[^/]*")
            i += 1
        elif pattern[i] == "?":
            out.append("[^/]")
            i += 1
        else:
            out.append(re.escape(pattern[i]))
            i += 1
    return re.compile("^" + "".join(out) + "$")


def glob_hits(pattern: str, path: str) -> bool:
    """The one owns-glob ↔ diff-path matcher (shared with af_lib.gate):
    `*`/`?` never cross `/`, `**` does, trailing `/` = the directory subtree."""
    if pattern.endswith("/"):
        return path.startswith(pattern)
    return path == pattern or bool(_glob_re(pattern).match(path))


def untraced(added, modified, deleted, renamed):
    """First source path (sorted) a diff changes without adding/modifying a proto-plan or
    the LOG, else None. Rename keys are deletions, values changes; a deleted plan is no trace."""
    changed = set(added) | set(modified) | set(deleted) | set(renamed) | set(renamed.values())
    source = sorted(p for p in changed
                    if not p.startswith(TRACE_EXEMPT) and p not in TRACE_EXEMPT_FILES)
    traced = any(p == LOG_PATH or glob_hits(PROTO_GLOB, p) for p in set(added) | set(modified))
    return source[0] if source and not traced else None


def _touched(root, f, changed) -> bool:
    if _rel(f.path, root) in changed:
        return True
    return any(glob_hits(g, c) for _, g in _owns_globs(f) for c in changed)


def run_checks(root, mode="fast", changed=None, timeout=300, verbs=None):
    """One parse per run. Returns (findings, total feature count).
    changed: set of repo-relative paths scoping per-feature work (schema of
    feature files, refs, test execution), or None = unscoped. Repo-global
    checks (nonempty, duplicate_id, models, dead_refs, budgets) always run at full scope.
    verbs: cli.subcommands()'s registry, passed down (checks never imports cli);
    None = nothing registered, so every af <word> reference is a finding."""
    root = Path(root)
    features, errors = spec.load_features(root)
    scoped_f, scoped_e = features, errors
    if changed is not None:
        scoped_f = [f for f in features if _touched(root, f, changed)]
        scoped_e = [e for e in errors if _rel(e.path, root) in changed]
    phase = init.read_phase(root)
    findings = [] if phase is not init.INVALID else [
        Finding("phase", "product/af.json", "unparseable or unknown phase — fix the file")]
    discovery = phase == "discovery"
    findings += check_discovery(features, errors) if discovery \
        else check_nonempty(root, features, errors)
    findings += check_schema(scoped_f, scoped_e)
    findings += check_duplicate_id(features)
    findings += check_refs(root, scoped_f)
    findings += check_lenses(root, scoped_f)
    findings += check_models(root)
    if mode == "all":
        findings += check_tests(root, scoped_f, timeout=timeout)
    if not discovery:  # budgets are the framework's own; discovery + features is red anyway
        findings += check_dead_refs(root, verbs or {})
        findings += check_budgets(root)
    return findings, len(features)
