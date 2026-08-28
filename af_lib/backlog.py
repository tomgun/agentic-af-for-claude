"""BACKLOG.md backend (F-010): THE one parser for the pinned grammar
(`## Queue` entries `N. F-NNN — title`, also NFR-NNN; `## Ideas` intake
`- [tag] text`), stale/dead classification, and the commands behind
`af backlog` (sweep / idea / next). Parsing is fail-soft (findings are data);
writes are fail-closed, byte-identical outside the touched section, newline
style + trailing newline preserved (F-008 evolve precedent)."""
from __future__ import annotations

import re
import sys
from collections import namedtuple
from dataclasses import dataclass, field
from pathlib import Path

from af_lib import spec

REL = "product/BACKLOG.md"
TAGS = ("bug", "feedback", "idea")
NO_AREA = "(no area)"
_ENTRY_RE = re.compile(r"^(\d+)\.\s+((?:F|NFR)-\d{3})\s+—\s+(.*\S)\s*$")
_IDEA_RE = re.compile(r"^-\s+\[([a-z]+)\]\s+(.*\S)\s*$")

Entry = namedtuple("Entry", "number id title line")  # line = Doc.lines index
Idea = namedtuple("Idea", "tag text line")


class _Fail(Exception):
    """User-facing refusal; run() prints it to stderr and exits 1."""


@dataclass
class Doc:
    """Fail-soft parse of product/BACKLOG.md — findings are data: missing
    sections (distinct from empty), malformed Queue lines, untagged Ideas
    lines; lines/nl round-trip the file byte-identically."""
    path: Path
    exists: bool = False
    nl: str = "\n"
    lines: list = field(default_factory=list)
    has_queue: bool = False
    has_ideas: bool = False
    queue: list = field(default_factory=list)
    ideas: list = field(default_factory=list)
    malformed: list = field(default_factory=list)  # line idxs in ## Queue
    untagged: list = field(default_factory=list)   # line idxs in ## Ideas
    queue_span: tuple = (0, 0)   # [start, end) content lines of ## Queue
    ideas_span: tuple = (0, 0)


def parse(root) -> Doc:
    """Never raises on content; only the FIRST ## Queue / ## Ideas heading
    opens its section (a duplicate heading reads as prose)."""
    doc = Doc(path=Path(root) / "product" / "BACKLOG.md")
    doc.exists = doc.path.is_file()
    if not doc.exists:
        return doc
    body = doc.path.read_bytes().decode("utf-8", errors="replace")
    doc.nl = "\r\n" if "\r\n" in body else "\n"
    doc.lines = body.split(doc.nl)
    heads = [i for i, ln in enumerate(doc.lines) if ln.startswith("## ")]
    for j, i in enumerate(heads):
        span = (i + 1, heads[j + 1] if j + 1 < len(heads) else len(doc.lines))
        if doc.lines[i].strip() == "## Queue" and not doc.has_queue:
            doc.has_queue, doc.queue_span = True, span
        elif doc.lines[i].strip() == "## Ideas" and not doc.has_ideas:
            doc.has_ideas, doc.ideas_span = True, span
    for i in range(*doc.queue_span):
        s = doc.lines[i].strip()
        m = _ENTRY_RE.match(s)
        if m:
            doc.queue.append(Entry(int(m[1]), m[2], m[3], i))
        elif s:
            doc.malformed.append(i)
    for i in range(*doc.ideas_span):
        s = doc.lines[i].strip()
        m = _IDEA_RE.match(s)
        if m and m[1] in TAGS:
            doc.ideas.append(Idea(m[1], m[2], i))
        elif s:
            doc.untagged.append(i)
    return doc


def classify(doc: Doc, features) -> list:
    """Per queue entry, parallel to doc.queue (R1): 'live' (feature exists,
    status backlog), 'stale' (exists, left backlog — reported, never an
    error; sweep's food), 'dead' (no such id — an error: typos corrode)."""
    by_id = {f.id: f.status for f in features if isinstance(f.id, str)}
    return ["dead" if e.id not in by_id else
            "live" if by_id[e.id] == "backlog" else "stale"
            for e in doc.queue]


def group_by_area(features) -> dict:
    """{area-or-'(no area)': [features]} — areas sorted, '(no area)' last,
    input order kept inside each bucket (R5)."""
    buckets = {}
    for f in features:
        key = f.area if isinstance(f.area, str) and f.area.strip() else NO_AREA
        buckets.setdefault(key, []).append(f)
    keys = sorted(k for k in buckets if k != NO_AREA)
    keys += [NO_AREA] if NO_AREA in buckets else []
    return {k: buckets[k] for k in keys}


def _require(doc: Doc, section: str):
    if not doc.exists:
        raise _Fail(f"{REL} not found")
    if not (doc.has_queue if section == "## Queue" else doc.has_ideas):
        raise _Fail(f"no '{section}' section in {REL} — never restructured; "
                    "file untouched")


def _blockers(doc: Doc, kinds: list):
    """Sweep-blocking findings (C2/A4): nothing dead or unparseable is ever
    rewritten around — exit 1 names every offender, file untouched."""
    dead = [e.id for e, k in zip(doc.queue, kinds) if k == "dead"]
    if dead:
        raise _Fail(f"dead Queue entries: {', '.join(dead)} — no such "
                    "feature; fix the id or remove the line by hand; "
                    "file untouched")
    if doc.malformed:
        rows = "; ".join(f"line {i + 1}: {doc.lines[i].strip()!r}"
                         for i in doc.malformed)
        raise _Fail(f"malformed ## Queue {rows} — fix by hand; file untouched")


def sweep(root, features) -> int:
    """Rewrite ONLY ## Queue: drop stale entries, renumber survivors 1..n,
    keep in-section blank lines verbatim; byte-identical elsewhere. Nothing
    stale → no-op exit 0; any dead or malformed line → exit 1, untouched."""
    doc = parse(root)
    _require(doc, "## Queue")
    kinds = classify(doc, features)
    _blockers(doc, kinds)
    drop = {e.line for e, k in zip(doc.queue, kinds) if k == "stale"}
    if not drop:
        print("nothing stale — ## Queue untouched")
        return 0
    keep = {e.line for e in doc.queue} - drop
    lo, hi = doc.queue_span
    out, n = [], 0
    for i, ln in enumerate(doc.lines):
        if lo <= i < hi and i in drop:
            continue
        if lo <= i < hi and i in keep:
            n += 1  # renumber in place: only the leading number changes
            head, dot, rest = ln.partition(".")
            ln = head[:len(head) - len(head.lstrip())] + f"{n}{dot}{rest}"
        out.append(ln)
    doc.path.write_bytes(doc.nl.join(out).encode("utf-8"))
    ids = [e.id for e in doc.queue if e.line in drop]
    print(f"swept {len(ids)} stale: {', '.join(ids)}")
    return 0


def add_idea(root, tag, text) -> int:
    """Append '- [tag] text' at the end of ## Ideas — byte-identical
    elsewhere, never restructures. Unknown tag (vocabulary listed), empty or
    multi-line text, missing section → exit 1, file untouched."""
    if tag not in TAGS:
        raise _Fail(f"unknown tag {tag!r} — vocabulary: {', '.join(TAGS)}")
    text = (text or "").strip()
    if not text:
        raise _Fail("idea text: required non-empty")
    if "\n" in text or "\r" in text:
        raise _Fail("idea text: one line only, no newlines")
    doc = parse(root)
    _require(doc, "## Ideas")
    lo, ins = doc.ideas_span
    while ins > lo and not doc.lines[ins - 1].strip():
        ins -= 1  # land at the section's content end, before trailing blanks
    doc.lines.insert(ins, f"- [{tag}] {text}")
    doc.path.write_bytes(doc.nl.join(doc.lines).encode("utf-8"))
    print(f"recorded [{tag}] in {REL}")
    return 0


def next_entry(root, features, area=None) -> int:
    """Print the top LIVE Queue entry's feature id, skipping stale. Any dead
    entry at or above the answer → exit 1 naming it (a typo'd id is never
    skipped past); empty / live-free / area-free queue → exit 1 naming which
    case. (The /af:build consumption of this is F-012's, not claimed here.)"""
    doc = parse(root)
    _require(doc, "## Queue")
    by_id = {f.id: f for f in features if isinstance(f.id, str)}
    dead, live = [], 0
    for e, k in zip(doc.queue, classify(doc, features)):
        if k == "dead":
            dead.append(e.id)
        elif k == "live":
            live += 1
            if dead and (area is None or by_id[e.id].area == area):
                break  # dead at/above the answer — refuse below
            if area is None or by_id[e.id].area == area:
                print(e.id)
                return 0
    if dead:
        raise _Fail(f"dead Queue entries: {', '.join(dead)} at or above the "
                    "next live entry — no such feature; fix the id or remove "
                    "the line by hand first")
    if not doc.queue:
        raise _Fail("## Queue is empty — groom the backlog to queue work")
    if live == 0:
        raise _Fail("no live Queue entry — every entry is stale; "
                    "run `af backlog sweep`")
    raise _Fail(f"no live Queue entry with area: {area} — "
                "drop --area or groom one in")


def _features(root):
    # fail-closed (F-008 C7 precedent): classifying over an unreadable
    # feature set could call a live entry dead — refuse, naming the file
    features, errors = spec.load_features(root)
    if errors:
        raise _Fail("unparseable feature file(s): " + "; ".join(
            f"{e.path}: {e.message}" for e in errors))
    return features


def cmd_sweep(args) -> int:
    return sweep(Path.cwd(), _features(Path.cwd()))


def cmd_idea(args) -> int:
    text = sys.stdin.read() if args.text == "-" else args.text
    return add_idea(Path.cwd(), args.tag, text)


def cmd_next(args) -> int:
    return next_entry(Path.cwd(), _features(Path.cwd()), area=args.area)


def run(args) -> int:
    try:
        return {"sweep": cmd_sweep, "idea": cmd_idea,
                "next": cmd_next}[args.backlog_command](args)
    except _Fail as e:
        print(f"af backlog: {e}", file=sys.stderr)
        return 1
