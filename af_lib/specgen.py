"""`af spec` backend (F-008): deterministic ID minting, feature-file rendering,
[Discovered] appends. The LLM owns the interview; everything git-visible runs
here. The emitter exists only to satisfy af_lib.spec's parser, never
YAML-general: every string is double-quoted, and every write is guarded by a
deep-equality re-parse (mismatch = refuse, exit 1). Zero dependencies."""
from __future__ import annotations

import datetime
import json
import re
import subprocess
import sys
from pathlib import Path

from af_lib import checks, init, spec

GH_CMD = ["gh", "pr", "list", "--state", "open", "--limit", "200",
          "--json", "files"]
MAX_NUM = 999
TOP_KEYS = (set(spec.FIELDS) - {"status"}) | {"why"}  # status is always backlog at mint
REQ_KEYS = {"must", "test", "manual"}
NOTES_HEADING = "## Notes / decisions"
_ID_RE = re.compile(spec.ID_PATTERN)
_PR_ID_RE = re.compile(r"^(F|NFR)-(\d{3})\b")


class _Fail(Exception):
    """User-facing refusal; run() prints it to stderr and exits 1."""


def _today() -> str:
    return datetime.date.today().isoformat()  # ISO YYYY-MM-DD, local clock


def _q(s: str) -> str:
    # always double-quote: the parser strips ` #` comments and coerces
    # true/null on bare values — bare prose is silent corruption (C1)
    s = s.replace("\\", "\\\\").replace('"', '\\"')
    return '"' + s.replace("\n", "\\n").replace("\t", "\\t") + '"'


def _v(val) -> str:
    if val is None:
        return "null"
    if val is True:
        return "true"
    if isinstance(val, list):
        return "[" + ", ".join(_q(x) for x in val) + "]"
    return _q(val)


def _render(data: dict, why: str) -> str:
    lines = ["---"]
    for key in spec.SCALAR_FIELDS + spec.LIST_FIELDS:
        if key in data:
            lines.append(f"{key}: {_v(data[key])}")
    lines.append("owns:")
    for key in ("code", "tests", "docs"):
        lines.append(f"  {key}: {_v(data['owns'][key])}")
    lines.append("requirements:")
    for r in data["requirements"]:
        lines.append(f"  - id: {_v(r['id'])}")
        lines.append(f"    must: {_v(r['must'])}")
        lines.append("    manual: true" if r.get("manual") is True
                     else f"    test: {_v(r['test'])}")
    lines += ["---", "## Why", "", why, "", NOTES_HEADING, "",
              f"- {_today()} seeded at /af:spec", "", "## Acceptance review",
              "", "(pending — written by the verifier at /af:done)"]
    return "\n".join(lines) + "\n"


def _scan(root: Path) -> list:
    # fail-closed (C7): minting/refusal never proceeds over an unreadable
    # ID space — a skipped file could hide the very ID we would collide with
    features, errors = spec.load_features(root)
    if errors:
        raise _Fail("unparseable feature file(s): " + "; ".join(
            f"{e.path}: {e.message}" for e in errors))
    return features


def _local_max(features: list, prefix: str) -> int:
    nums = [int(f.id.split("-")[1]) for f in features
            if isinstance(f.id, str) and _ID_RE.match(f.id)
            and f.id.startswith(prefix + "-")]
    return max(nums, default=0)


def _gh_max(root: Path, prefix: str) -> int:
    # ANY gh failure — absence, auth, timeout, malformed JSON — degrades
    # silently to local-only; safe ONLY as a pair with the duplicate-ID
    # gate, which stays the fail-closed catch for parallel collisions (A5)
    try:
        proc = subprocess.run(GH_CMD, cwd=str(root), capture_output=True,
                              text=True, timeout=10)
        if proc.returncode != 0:
            return 0
        best = 0
        for pr in json.loads(proc.stdout):
            for f in pr.get("files") or []:
                path = str(f.get("path", ""))
                if not path.startswith("product/features/"):
                    continue
                m = _PR_ID_RE.match(path.rsplit("/", 1)[-1])
                if m and m.group(1) == prefix:
                    best = max(best, int(m.group(2)))
        return best
    except Exception:
        return 0


def _next_id(root: Path, features: list, prefix: str) -> str:
    n = max(_local_max(features, prefix), _gh_max(root, prefix)) + 1
    if n > MAX_NUM:
        raise _Fail("ID space exhausted — widen ID_PATTERN deliberately "
                    "(F-001 change)")
    return f"{prefix}-{n:03d}"


def cmd_next_id(args) -> int:
    root = Path.cwd()
    print(_next_id(root, _scan(root), "NFR" if args.nfr else "F"))
    return 0


def _load_doc(arg: str) -> dict:
    raw = sys.stdin.read() if arg == "-" else \
        Path(arg).read_text(encoding="utf-8")
    try:
        doc = json.loads(raw)
    except ValueError as e:
        raise _Fail(f"invalid JSON: {e}")
    if not isinstance(doc, dict):
        raise _Fail("JSON root must be an object")
    unknown = sorted(set(doc) - TOP_KEYS)
    if unknown:
        raise _Fail(f"unknown key(s): {', '.join(unknown)}")
    for key in ("title", "why", "requirements", "owns"):
        if key not in doc:
            raise _Fail(f"missing required key: {key}")
    return doc


def _check_why(why) -> str:
    if not isinstance(why, str) or not why.strip():
        raise _Fail("why: required non-empty string")
    if any(ln.lstrip().startswith("#") for ln in why.splitlines()):
        # gate-trusted body sections are fail-closed against injection (C2)
        raise _Fail("why: lines starting with '#' are refused "
                    "(body-section injection)")
    return why.strip()


def _build_reqs(reqs) -> list:
    if not isinstance(reqs, list) or not reqs:
        raise _Fail("requirements: required non-empty list")
    out = []
    for i, r in enumerate(reqs):
        if not isinstance(r, dict):
            raise _Fail(f"requirements[{i}]: must be an object")
        bad = sorted(set(r) - REQ_KEYS)
        if bad:
            hint = (" (requirement ids are assigned positionally, "
                    "never from JSON)" if "id" in bad else "")
            raise _Fail(f"requirements[{i}]: unknown key(s): "
                        f"{', '.join(bad)}{hint}")
        item = {"id": f"R{i + 1}", "must": r.get("must")}  # positional (A9)
        if r.get("manual") is True:
            item["manual"] = True
        else:
            item["test"] = r.get("test")
        out.append(item)
    return out


def cmd_new(args) -> int:
    root = Path.cwd()
    # F-024 R2: the phase gates the mint before stdin is read — a graduating repo pays
    # its hardening queue before new product specs, and only --harvest bypasses that;
    # an INVALID af.json refuses rather than falling through to the formal mint
    phase = init.read_phase(root)
    if phase is init.INVALID:
        raise _Fail("product/af.json is unparseable or carries an unknown phase — fix it "
                    "before af spec new (./bin/af check names the error)")
    if phase == "graduating" and not args.harvest:
        raise _Fail("graduating phase — new specs wait until the hardening queue is paid "
                    "(./bin/af status shows what is open); harvest proposals pass "
                    f"--harvest; finish: {init.GRADUATE_CMD}")
    if args.harvest and phase != "graduating":
        raise _Fail("--harvest is the graduating phase's flag — this repo is not "
                    "graduating (./bin/af status shows the phase)")
    doc = _load_doc(args.json)
    why = _check_why(doc["why"])
    features = _scan(root)
    fid = doc.get("id")
    if fid is None:
        fid = _next_id(root, features, "F")
    elif not isinstance(fid, str) or not _ID_RE.match(fid):
        raise _Fail(f"id: must match {spec.ID_PATTERN}, got {fid!r}")
    if any(f.id == fid for f in features):
        raise _Fail(f"id {fid} already exists — refusing")
    owns = doc["owns"]
    if not isinstance(owns, dict) or set(owns) != {"code", "tests", "docs"}:
        raise _Fail("owns: must be an object with exactly code/tests/docs")
    area = doc.get("area")
    if area is not None:
        if not isinstance(area, str) or not area.strip():
            raise _Fail("area: must be a non-empty string")
        if Path(area).is_absolute() or ".." in Path(area).parts:
            raise _Fail("area: must be a relative subfolder name")
    data = {"id": fid, "title": doc["title"], "status": "backlog",
            "parent": doc.get("parent"), "blocked": doc.get("blocked")}
    if area is not None:
        data["area"] = area
    for key in spec.LIST_FIELDS:
        if key in doc:
            data[key] = doc[key]
    data["owns"] = owns
    data["requirements"] = _build_reqs(doc["requirements"])
    feat = spec.Feature(path="<rendered>", raw=data,
                        **{k: data.get(k) for k in spec.FIELDS})
    errs = spec.validate(feat)
    if errs:
        raise _Fail("schema-invalid input: " + "; ".join(errs))
    text = _render(data, why)
    # deep-equality self-validation (C1): parse the render back; any
    # mismatch means the emitter would corrupt the data — refuse to write
    parsed, err = spec.parse_frontmatter(text)
    if err is not None or parsed != data:
        raise _Fail(f"emitter round-trip failed ({err or 'data mismatch'}) "
                    "— refusing to write")
    slug = re.sub(r"[^a-z0-9]+", "-", data["title"].lower()).strip("-")
    base = root / "product" / "features"
    if area is not None:
        base = base / area
    target = base / (f"{fid}-{slug}.md" if slug else f"{fid}.md")
    if target.exists():
        raise _Fail(f"refusing to overwrite existing {target}")
    base.mkdir(parents=True, exist_ok=True)
    target.write_text(text, encoding="utf-8")
    print(target.relative_to(root).as_posix())
    return 0


def _find(root: Path, fid: str) -> spec.Feature:
    features, errors = spec.load_features(root)
    target = next((f for f in features if f.id == fid), None)
    if target is None:
        known = ", ".join(sorted(f.id for f in features
                                 if isinstance(f.id, str)))
        extra = ("; unparseable: " + ", ".join(e.path for e in errors)
                 if errors else "")
        raise _Fail(f"unknown id {fid} — known: {known or '(none)'}{extra}")
    return target


def cmd_lenses(args) -> int:
    # the one read path of the effective set (F-023 R7): with no ID the project
    # defaults, with an ID the feature's set labelled by origin plus its drops; a bad
    # af.json `lenses` fails closed in both forms — never a set the project did not
    # configure — and a schema-invalid feature exits before any path could be joined
    root = Path.cwd()
    slugs, findings = checks.project_defaults(root)
    if findings:
        raise _Fail(f"{findings[0].path}: {findings[0].message}")
    if args.id is None:
        print("\n".join(slugs))
        return 0
    target = _find(root, args.id)
    errs = spec.validate(target)
    if errs:
        raise _Fail(f"{target.path}: " + "; ".join(errs))
    slugs, origin, drops = checks.effective_lenses(root, target)
    print("".join(f"{s}  {origin[s]}\n" for s in slugs)
          + "".join(f"off: {s} — {r}\n" for s, r in drops), end="")
    return 0


def cmd_evolve(args) -> int:
    root = Path.cwd()
    text = args.discovered
    if "\n" in text or "\r" in text or not text.strip():
        # a forged multi-line block could fake a gate-trusted section (C2)
        raise _Fail("--discovered: must be one non-empty line, no newlines")
    target = _find(root, args.id)
    path = Path(target.path)
    body = path.read_bytes().decode("utf-8")
    nl = "\r\n" if "\r\n" in body else "\n"  # newline-preserving (C3)
    lines = body.split(nl)
    entry = f"- {_today()} [Discovered] {text.strip()}"
    if entry in lines:
        print(f"already recorded in {path}")  # idempotent under retry (C10)
        return 0
    heads = [i for i, ln in enumerate(lines)
             if ln.strip() == NOTES_HEADING]
    if not heads:
        raise _Fail(f"{path}: no '{NOTES_HEADING}' section — evolve never "
                    "restructures a file")
    h = heads[0]  # first matching heading wins (C3)
    ins = next((i for i in range(h + 1, len(lines))
                if lines[i].startswith("##")), len(lines))
    while ins > h + 1 and not lines[ins - 1].strip():
        ins -= 1  # land at the section's content end, before trailing blanks
    lines.insert(ins, entry)
    path.write_bytes(nl.join(lines).encode("utf-8"))
    print(f"recorded in {path}")
    return 0


def run(args) -> int:
    try:
        return {"next-id": cmd_next_id, "new": cmd_new,
                "evolve": cmd_evolve, "lenses": cmd_lenses}[args.spec_command](args)
    except _Fail as e:
        print(f"af spec: {e}", file=sys.stderr)
        return 1
