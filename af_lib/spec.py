"""Feature spec frontmatter: minimal YAML-subset parser + schema validation (F-001).
Zero dependencies. Errors are data, not exceptions — callers decide fail-hard vs
fail-soft (R4). Subset: plain scalars (null/~/true/false; NO int/float coercion),
quoted strings, inline lists, block lists, nested mappings, lists of mappings.
Unsupported (parse error, never a crash): anchors/aliases, | and >, flow mappings."""
from __future__ import annotations

import re
from dataclasses import dataclass, field
from pathlib import Path
from typing import Any

ID_PATTERN = r"^(F|NFR)-\d{3}$"
REQ_ID_PATTERN = r"^R\d+$"
STATUSES = ("backlog", "in-progress", "shipped", "retired")
_ID_RE = re.compile(ID_PATTERN)
_REQ_ID_RE = re.compile(REQ_ID_PATTERN)
_NULLS = {"", "~", "null", "Null", "NULL"}
_TRUES = {"true", "True", "TRUE"}
_FALSES = {"false", "False", "FALSE"}
_ESCAPES = {"n": "\n", "t": "\t", "\\": "\\", '"': '"'}
# the `lenses:` grammar (F-023 R7) — one slug definition, one drop shape; a human
# types `-`, `--` or `—` for the separator, so all three are the same drop
_SLUG = r"[a-z][a-z0-9-]*"
# \Z, not $: `$` also matches before a trailing newline ("security\n" would pass)
LENS_SLUG_RE, LENS_OFF_RE = re.compile(rf"\A{_SLUG}\Z"), re.compile(rf"\A({_SLUG}): off (?:-|--|—) (\S.*)\Z")
AF_JSON_KEYS = ("wip_limit", "mode", "phase", "lenses", "models")
# one role per spawn-site kind; which model NAMES exist is the platform's truth, only
# the token shape is ours (no whitespace, no sentence reaches a spawn parameter)
MODEL_ROLES = ("critic", "advocate", "specialist", "verifier", "implementer", "fix",
               "auto-reviewer", "harvest", "retro", "research")
MODEL_NAME_RE = re.compile(r"[A-Za-z0-9][A-Za-z0-9._:\[\]-]{0,63}")


class _Err(Exception):
    def __init__(self, lineno: int, msg: str):
        super().__init__(f"line {lineno}: {msg}")
        self.lineno = lineno


def _opens_quote(line: str, i: int) -> bool:
    # quotes are special only at a value/item start (line start, after '[' or ',',
    # or after ': ' / '- '); an apostrophe mid-prose is plain text
    j = i - 1
    while j >= 0 and line[j] in " \t":
        j -= 1
    if j < 0:
        return True
    if line[j] in "[,":
        return True
    return line[j] in ":-" and j < i - 1


def _strip_comment(line: str) -> str:
    # '#' starts a comment only outside quoted strings and at start-of-line or after whitespace
    q = None
    i = 0
    while i < len(line):
        c = line[i]
        if q == '"':
            if c == "\\":
                i += 2
                continue
            if c == '"':
                q = None
        elif q == "'":
            if c == "'":
                q = None
        elif c in "'\"" and _opens_quote(line, i):
            q = c
        elif c == "#" and (i == 0 or line[i - 1] in " \t"):
            return line[:i].rstrip()
        i += 1
    return line.rstrip()


def _tokenize(lines: list, first_lineno: int) -> list:
    toks = []  # (lineno, indent, content)
    for off, raw in enumerate(lines):
        line = _strip_comment(raw)
        if not line.strip():
            continue
        ln = first_lineno + off
        pad = line[: len(line) - len(line.lstrip())]
        if "\t" in pad:
            raise _Err(ln, "tab in indentation")
        toks.append((ln, len(pad), line.lstrip()))
    return toks


def _quoted(s: str, i: int, ln: int):
    # parse a quoted string starting at s[i]; returns (value, index past closing quote)
    q = s[i]
    out = []
    i += 1
    while i < len(s):
        c = s[i]
        if q == "'":
            if c == "'":
                if s[i + 1 : i + 2] == "'":
                    out.append("'")
                    i += 2
                    continue
                return "".join(out), i + 1
            out.append(c)
            i += 1
        elif c == "\\":
            if i + 1 >= len(s):
                raise _Err(ln, "dangling backslash in double-quoted string")
            out.append(_ESCAPES.get(s[i + 1], s[i + 1]))
            i += 2
        elif c == '"':
            return "".join(out), i + 1
        else:
            out.append(c)
            i += 1
    raise _Err(ln, "unterminated quoted string")


def _inline_list(s: str, ln: int) -> list:
    if not s.endswith("]"):
        raise _Err(ln, "unterminated inline list (missing ])")
    inner = s[1:-1]
    out = []
    i, n = 0, len(inner)
    while True:
        while i < n and inner[i] in " \t":
            i += 1
        if i >= n:
            break
        if inner[i] == "[":
            raise _Err(ln, "nested inline lists unsupported")
        if inner[i] in "'\"":
            val, i = _quoted(inner, i, ln)
            while i < n and inner[i] in " \t":
                i += 1
            if i < n and inner[i] != ",":
                raise _Err(ln, "junk after quoted list item")
        else:
            j = i
            while j < n and inner[j] != ",":
                j += 1
            if not inner[i:j].strip():
                raise _Err(ln, "empty item in inline list")
            val = _scalar(inner[i:j], ln)
            i = j
        out.append(val)
        if i < n and inner[i] == ",":
            i += 1
    return out


def _scalar(s: str, ln: int) -> Any:
    s = s.strip()
    if s in _NULLS:
        return None
    if s in _TRUES:
        return True
    if s in _FALSES:
        return False
    if _is_dash(s):
        raise _Err(ln, "sequence entry not allowed here (mis-indented block list?)")
    c = s[0]
    if c in "&*":
        raise _Err(ln, f"unsupported YAML anchor/alias {s.split()[0]!r}")
    if c in "|>":
        raise _Err(ln, "unsupported multiline scalar (| / >)")
    if c == "{":
        raise _Err(ln, "unsupported flow mapping {...}")
    if c == "[":
        return _inline_list(s, ln)
    if c in "'\"":
        val, j = _quoted(s, 0, ln)
        if s[j:].strip():
            raise _Err(ln, f"junk after quoted string: {s[j:].strip()!r}")
        return val
    return s


def _is_dash(txt: str) -> bool:
    return txt == "-" or txt.startswith("- ")


def _split_key(txt: str, ln: int):
    if txt.endswith(":") and ": " not in txt:
        key, val = txt[:-1], ""
    else:
        idx = txt.find(": ")
        if idx < 0:
            raise _Err(ln, f"expected 'key: value', got {txt!r}")
        key, val = txt[:idx], txt[idx + 2 :].strip()
    key = key.strip()
    if not key or key[0] in "'\"[{&*":
        raise _Err(ln, f"unsupported key {key!r}")
    return key, val


def _parse_map(toks: list, pos: int, indent: int):
    out = {}
    while pos < len(toks):
        ln, ind, txt = toks[pos]
        if ind < indent:
            break
        if ind > indent:
            raise _Err(ln, "unexpected indentation")
        if _is_dash(txt):
            raise _Err(ln, "unexpected list item in mapping")
        key, val = _split_key(txt, ln)
        if key in out:
            raise _Err(ln, f"duplicate key {key!r}")
        pos += 1
        if val:
            out[key] = _scalar(val, ln)
            continue
        nxt = toks[pos] if pos < len(toks) else None
        if nxt is not None and nxt[1] > indent:
            out[key], pos = _parse_block(toks, pos, nxt[1])
        elif nxt is not None and nxt[1] == indent and _is_dash(nxt[2]):
            out[key], pos = _parse_list(toks, pos, indent)
        else:
            out[key] = None
    return out, pos


def _parse_list(toks: list, pos: int, indent: int):
    out = []
    while pos < len(toks):
        ln, ind, txt = toks[pos]
        if ind < indent or not _is_dash(txt):
            break
        if ind > indent:
            raise _Err(ln, "unexpected indentation")
        if txt == "-":
            pos += 1
            if pos < len(toks) and toks[pos][1] > indent:
                val, pos = _parse_block(toks, pos, toks[pos][1])
            else:
                val = None
        else:
            rest = txt[2:]
            item_ind = ind + 2 + (len(rest) - len(rest.lstrip(" ")))
            rest = rest.lstrip(" ")
            if _is_dash(rest):
                raise _Err(ln, "nested block list on one line unsupported")
            if rest[0] not in "'\"[{" and (rest.endswith(":") or ": " in rest):
                toks[pos] = (ln, item_ind, rest)  # re-parse item head as a mapping line
                val, pos = _parse_map(toks, pos, item_ind)
            else:
                val = _scalar(rest, ln)
                pos += 1
        out.append(val)
    return out, pos


def _parse_block(toks: list, pos: int, indent: int):
    if _is_dash(toks[pos][2]):
        return _parse_list(toks, pos, indent)
    return _parse_map(toks, pos, indent)


def parse_frontmatter(text: str):
    """Returns (data, error); exactly one is None. Errors read 'line N: message'."""
    lines = text.splitlines()
    if not lines or lines[0].strip() != "---":
        return None, "line 1: missing frontmatter (file must start with ---)"
    end = None
    for i in range(1, len(lines)):
        if lines[i].strip() == "---":
            end = i
            break
    if end is None:
        return None, f"line {len(lines)}: unterminated frontmatter (no closing ---)"
    try:
        toks = _tokenize(lines[1:end], 2)
        if not toks:
            return {}, None
        if _is_dash(toks[0][2]):
            raise _Err(toks[0][0], "frontmatter must be a mapping")
        data, pos = _parse_map(toks, 0, toks[0][1])
        if pos != len(toks):
            raise _Err(toks[pos][0], "unexpected indentation")
        return data, None
    except _Err as e:
        return None, str(e)


@dataclass
class ParseError:
    path: str
    message: str


@dataclass
class Feature:
    id: Any = None
    title: Any = None
    status: Any = None
    parent: Any = None
    blocked: Any = None
    area: Any = None
    personas: Any = None
    platforms: Any = None
    lenses: Any = None
    owns: Any = None
    requirements: Any = None
    path: str = ""
    raw: dict = field(default_factory=dict)


SCALAR_FIELDS = ("id", "title", "status", "parent", "blocked", "area")
LIST_FIELDS = ("personas", "platforms", "lenses")  # the optional list-of-strings fields
FIELDS = SCALAR_FIELDS + LIST_FIELDS + ("owns", "requirements")


def load_features(root):
    """Scan <root>/product/features/**/*.md; bad files become ParseErrors, never raises."""
    base = Path(root) / "product" / "features"
    features, errors = [], []
    for p in sorted(base.glob("**/*.md")):
        try:
            data, err = parse_frontmatter(p.read_text(encoding="utf-8"))
        except Exception as e:  # fail-closed backstop: unreadable file is an error, not a crash
            errors.append(ParseError(str(p), f"unreadable: {e}"))
            continue
        if err is not None:
            errors.append(ParseError(str(p), err))
            continue
        features.append(Feature(path=str(p), raw=data,
                                **{k: data.get(k) for k in FIELDS}))
    return features, errors


def _is_str_list(v: Any) -> bool:
    return isinstance(v, list) and all(isinstance(x, str) for x in v)


def _nonempty_str(v: Any) -> bool:
    return isinstance(v, str) and bool(v.strip())


def validate(f: Feature) -> list:
    """Schema errors for one feature; empty list = valid. Each error names its field."""
    errs = []
    if not isinstance(f.id, str) or not _ID_RE.match(f.id):
        errs.append(f"id: required, must match {ID_PATTERN}, got {f.id!r}")
    if not _nonempty_str(f.title):
        errs.append(f"title: required non-empty string, got {f.title!r}")
    if f.status not in STATUSES:
        errs.append(f"status: must be one of {'|'.join(STATUSES)}, got {f.status!r}")
    if not isinstance(f.owns, dict):
        errs.append(f"owns: required mapping with code/tests/docs keys, got {f.owns!r}")
    else:
        for k in ("code", "tests", "docs"):
            if k not in f.owns:
                errs.append(f"owns.{k}: required key (list of globs, may be empty)")
            elif not _is_str_list(f.owns[k]):
                errs.append(f"owns.{k}: must be a list of strings, got {f.owns[k]!r}")
    if not isinstance(f.requirements, list) or not f.requirements:
        errs.append(f"requirements: required non-empty list, got {f.requirements!r}")
    else:
        seen = set()
        for i, r in enumerate(f.requirements):
            name = f"requirements[{i}]"
            if not isinstance(r, dict):
                errs.append(f"{name}: must be a mapping, got {r!r}")
                continue
            rid = r.get("id")
            if not isinstance(rid, str) or not _REQ_ID_RE.match(rid):
                errs.append(f"{name}.id: required, must match {REQ_ID_PATTERN}, got {rid!r}")
            elif rid in seen:
                errs.append(f"{name}.id: duplicate requirement id {rid!r} within feature")
            else:
                seen.add(rid)
            if not _nonempty_str(r.get("must")):
                errs.append(f"{name}.must: required non-empty string, got {r.get('must')!r}")
            if not _nonempty_str(r.get("test")) and r.get("manual") is not True:
                errs.append(f"{name}: needs test (non-empty string) or manual: true")
    if f.parent is not None and (not isinstance(f.parent, str) or not _ID_RE.match(f.parent)):
        errs.append(f"parent: must be null or match {ID_PATTERN}, got {f.parent!r}")
    if f.blocked is not None and not isinstance(f.blocked, str):
        errs.append(f"blocked: must be null or a string, got {f.blocked!r}")
    if f.area is not None and not isinstance(f.area, str):
        errs.append(f"area: must be a string, got {f.area!r}")
    for opt in LIST_FIELDS:
        v = getattr(f, opt)
        if v is not None and not _is_str_list(v):
            errs.append(f"{opt}: must be a list of strings, got {v!r}")
    if _is_str_list(f.lenses):
        try:
            parse_lens_entries(f.lenses)
        except ValueError as e:
            errs.append(str(e))
    return errs


def parse_lens_entries(entries):
    """The ONE parser of `lenses:` (None = no entries) → (adds: set of slugs, drops:
    [(slug, reason)]), duplicates deduped. A non-list, an entry of neither shape or a
    slug both added and dropped raises ValueError carrying the schema error text —
    validate turns it into the finding; later callers run on validated features only."""
    if entries is None:
        return set(), []
    if not _is_str_list(entries):
        raise ValueError(f"lenses: must be a list of strings, got {entries!r}")
    adds, drops = set(), {}
    for i, entry in enumerate(entries):
        m = LENS_OFF_RE.fullmatch(entry)
        if LENS_SLUG_RE.fullmatch(entry):
            adds.add(entry)
        elif m:
            drops.setdefault(m.group(1), m.group(2))
        else:
            raise ValueError(f"lenses[{i}]: must be a slug or '<slug>: off — <reason>'")
    for slug in sorted(adds & set(drops)):
        raise ValueError(f"lenses: {slug!r} is both added and dropped")
    return adds, list(drops.items())


def validate_lens_list(value):
    """The ONE validator of a project-wide lens list (product/af.json `lenses`; read by
    checks.project_defaults and gate._wip_limit): None for a non-empty list of slugs,
    else the one message — `[]` is a finding, never a silent project-wide off switch."""
    ok = isinstance(value, list) and value
    bad = [v for v in value if not (isinstance(v, str) and LENS_SLUG_RE.fullmatch(v))] \
        if ok else [value]
    if ok and not bad:
        return None
    return f"lenses: must be a non-empty list of slugs (got {bad[0]!r})"


def _short(text):
    # the offender is echoed into a finding; a long value must not become a text channel
    return text if len(text) <= 40 else text[:40] + "…"


def _model_offender(value):
    if not isinstance(value, dict):
        return _short(repr(value))
    for key, name in value.items():
        role, _, slug = key.partition(".")
        if key not in MODEL_ROLES and not (role == "specialist" and LENS_SLUG_RE.fullmatch(slug)):
            return _short(repr(key))
        if not (isinstance(name, str) and MODEL_NAME_RE.fullmatch(name)):
            return f"{key}: {_short(repr(name))}"
    return None


def validate_model_map(value):
    """The ONE validator of product/af.json `models` (checks.check_models, gate._wip_limit):
    None when absent (`null` included) or valid, else the message naming the first offender."""
    bad = None if value is None else _model_offender(value)
    return None if bad is None else (
        f"models: must be an object of <role> or specialist.<slug> → model name (roles: "
        f"{', '.join(MODEL_ROLES)}; names match {MODEL_NAME_RE.pattern}) (got {bad})")


def find_duplicate_ids(features: list) -> list:
    """Blocking errors for feature ids used by more than one file."""
    by_id = {}
    for f in features:
        if isinstance(f.id, str):
            by_id.setdefault(f.id, []).append(f.path)
    return [
        f"duplicate id {fid}: used by {', '.join(paths)}"
        for fid, paths in sorted(by_id.items())
        if len(paths) > 1
    ]
