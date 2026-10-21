"""BACKLOG.md backend (F-010): THE one parser for the pinned grammar
(`## Queue` entries `N. F-NNN — title`, also NFR-NNN; `## Ideas` and
`## Follow-ups` lines `- [tag][origin] text`, origin absent on legacy
lines), stale/dead classification, and `af backlog` sweep / idea / next /
queue. Parsing is fail-soft (findings are data); writes are fail-closed,
byte-identical outside the touched section, newline style + trailing newline
preserved (F-008 evolve precedent)."""
from __future__ import annotations

import re
import sys
from collections import namedtuple
from dataclasses import dataclass, field
from pathlib import Path

from af_lib import spec

REL = "product/BACKLOG.md"
TAGS = ("bug", "feedback", "idea")
ORIGINS = ("human", "agent")
UNMARKED = None  # a legacy line, older than the origin bracket — a valid state, not an error
ORIGIN_RULE = ("human = the human's words or a proposal they adopted; agent = a session's "
               "finding; a self-declared label, never an authentication")
NO_AREA = "(no area)"
_ENTRY_RE = re.compile(r"^(\d+)\.\s+((?:F|NFR)-\d{3})\s+—\s+(.*\S)\s*$")
# no whitespace between the brackets: `- [idea] [human] x` is legacy text starting `[human]`
_IDEA_RE = re.compile(r"^-\s+\[([a-z]+)\](?:\[([a-z]+)\])?\s+(.*\S)\s*$")
_FOLLOWUP_RE = re.compile(r"follow-up for (?:F|NFR)-\d{3}\b", re.I)  # .match: text-initial only

Entry = namedtuple("Entry", "number id title line")  # line = Doc.lines index
Idea = namedtuple("Idea", "tag text line origin", defaults=(UNMARKED,))  # line = Doc.lines index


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
    has_followups: bool = False
    queue: list = field(default_factory=list)
    ideas: list = field(default_factory=list)
    followups: list = field(default_factory=list)
    malformed: list = field(default_factory=list)  # line idxs in ## Queue
    # line idxs in ## Ideas / ## Follow-ups the grammar rejects: no tag,
    # unknown tag, unknown origin bracket
    untagged: list = field(default_factory=list)
    queue_span: tuple = (0, 0)   # [start, end) content lines of ## Queue
    ideas_span: tuple = (0, 0)
    followups_span: tuple = (0, 0)


def parse(root) -> Doc:
    """Never raises on content; a missing file is a Doc with exists False."""
    path = Path(root) / "product" / "BACKLOG.md"
    if not path.is_file():
        return Doc(path=path)
    body = path.read_bytes().decode("utf-8", errors="replace")
    nl = "\r\n" if "\r\n" in body else "\n"
    return _parse_lines(body.split(nl), nl, path)


def _parse_lines(lines, nl, path) -> Doc:
    """The grammar over an in-memory line list (parse's disk read, sweep's
    written result). Only the FIRST ## Queue / ## Ideas / ## Follow-ups
    heading opens its section (a duplicate heading reads as prose)."""
    doc = Doc(path=path, exists=True, nl=nl, lines=lines)
    heads = [i for i, ln in enumerate(lines) if ln.startswith("## ")]
    for j, i in enumerate(heads):
        span = (i + 1, heads[j + 1] if j + 1 < len(heads) else len(lines))
        name = lines[i].strip()
        if name == "## Queue" and not doc.has_queue:
            doc.has_queue, doc.queue_span = True, span
        elif name == "## Ideas" and not doc.has_ideas:
            doc.has_ideas, doc.ideas_span = True, span
        elif name == "## Follow-ups" and not doc.has_followups:
            doc.has_followups, doc.followups_span = True, span
    for i in range(*doc.queue_span):
        s = lines[i].strip()
        m = _ENTRY_RE.match(s)
        if m:
            doc.queue.append(Entry(int(m[1]), m[2], m[3], i))
        elif s:
            doc.malformed.append(i)
    _ideas_into(doc, doc.ideas_span, doc.ideas)
    _ideas_into(doc, doc.followups_span, doc.followups)
    return doc


def _ideas_into(doc: Doc, span, out: list):
    for i in range(*span):
        s = doc.lines[i].strip()
        m = _IDEA_RE.match(s)
        if m and m[1] in TAGS and m[2] in (UNMARKED, *ORIGINS):
            out.append(Idea(m[1], m[3], i, m[2]))
        elif s:
            doc.untagged.append(i)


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


def _blockers(doc: Doc):
    """Nothing unparseable is ever rewritten around (C2/A4) — exit 1, untouched."""
    if doc.malformed:
        rows = "; ".join(f"line {i + 1}: {doc.lines[i].strip()!r}"
                         for i in doc.malformed)
        raise _Fail(f"malformed ## Queue {rows} — fix by hand; file untouched")


def _write(doc: Doc, lines: list):
    """THE one BACKLOG.md writer: the full line list joined by doc.nl."""
    doc.path.write_bytes(doc.nl.join(lines).encode("utf-8"))


def _content_end(lines, lo, hi) -> int:
    while hi > lo and not lines[hi - 1].strip():
        hi -= 1  # a section's content end lies before its trailing blanks
    return hi


def _sweep_plan(doc: Doc, kinds) -> tuple:
    """Pure: (the complete new line list, or None when nothing changes; the
    report lines). Every edit is an index set over the ORIGINAL doc.lines,
    applied in one pass, so the Queue drop never shifts the move's indexes."""
    lines = doc.lines
    stale = [e for e, k in zip(doc.queue, kinds) if k == "stale"]
    drop = {e.line for e in stale}
    num = {e.line: n for n, e in enumerate(
        [e for e in doc.queue if e.line not in drop], 1)} if stale else {}

    def renumber(ln, n):  # in place: only the leading number changes
        head, dot, rest = ln.partition(".")
        return head[:len(head) - len(head.lstrip())] + f"{n}{dot}{rest}"
    out = [f"swept {len(stale)} stale: {', '.join(e.id for e in stale)}" if stale
           else "nothing stale — ## Queue untouched"]
    move = [i.line for i in doc.ideas if _FOLLOWUP_RE.match(i.text)]
    drop |= set(move)
    before = {}  # original index -> lines inserted before it
    if move:
        moved = [lines[i] for i in move]  # verbatim: tag, origin, whitespace kept
        if doc.has_followups:
            before[_content_end(lines, *doc.followups_span)] = moved
        else:  # created directly after ## Ideas; at EOF, before the final-newline sentinel
            hi = doc.ideas_span[1]
            at = hi - 1 if hi == len(lines) and lines[-1] == "" else hi
            prev = next((j for j in range(at - 1, -1, -1) if j not in drop), None)
            gap = [""] if prev is not None and lines[prev].strip() else []
            before[at] = gap + ["## Follow-ups", "", *moved] + ([""] if hi < len(lines) else [])
        out.append(f"moved {len(move)} follow-up(s) to ## Follow-ups")
    if not drop:
        return None, out
    new = []
    for i in range(len(lines) + 1):
        new += before.get(i, [])
        if i < len(lines) and i not in drop:
            new.append(renumber(lines[i], num[i]) if i in num else lines[i])
    return new, out


def _counts(doc: Doc) -> str:
    """`ideas N · human h · agent a · unmarked u · follow-ups f`; h+a+u = N,
    untagged lines outside N (sweep reports them on their own line)."""
    by = [i.origin for i in doc.ideas]
    return " · ".join([f"ideas {len(by)}", *(f"{o} {by.count(o)}" for o in ORIGINS),
                       f"unmarked {by.count(UNMARKED)}", f"follow-ups {len(doc.followups)}"])


def sweep(root, features) -> int:
    """Drop stale ## Queue entries (survivors renumbered) and move follow-up
    Ideas lines to ## Follow-ups, byte-identical elsewhere; nothing to do →
    no-op exit 0; dead or malformed Queue → exit 1, untouched, silent. Prints
    the report lines, an `untagged` line when any, then the counts line LAST,
    read off the written lines through the same grammar."""
    doc = parse(root)
    _require(doc, "## Queue")
    kinds = classify(doc, features)
    dead = [e.id for e, k in zip(doc.queue, kinds) if k == "dead"]
    if dead:  # a typo'd id is never swept around
        raise _Fail(f"dead Queue entries: {', '.join(dead)} — no such "
                    "feature; fix the id or remove the line by hand; "
                    "file untouched")
    _blockers(doc)
    new, out = _sweep_plan(doc, kinds)
    if new is not None:
        _write(doc, new)
    after = _parse_lines(doc.lines if new is None else new, doc.nl, doc.path)
    if after.untagged:
        nums = sorted(after.untagged)
        out.append(f"untagged {len(nums)}: line{'s' if len(nums) > 1 else ''} "
                   + ", ".join(str(i + 1) for i in nums))
    out.append(_counts(after))
    print("\n".join(out))
    return 0


def add_idea(root, tag, origin, text) -> int:
    """Append '- [tag][origin] text' at the end of ## Ideas — byte-identical
    elsewhere, never restructures. Unknown tag, missing or unknown origin
    (vocabulary listed), empty or multi-line text, missing section → exit 1,
    file untouched."""
    if tag not in TAGS:
        raise _Fail(f"unknown tag {tag!r} — vocabulary: {', '.join(TAGS)}")
    if origin is None:
        raise _Fail(f"origin: required — {' | '.join(ORIGINS)} ({ORIGIN_RULE})")
    if origin not in ORIGINS:
        raise _Fail(f"unknown origin {origin!r} — vocabulary: {', '.join(ORIGINS)}")
    text = (text or "").strip()
    if not text:
        raise _Fail("idea text: required non-empty")
    if "\n" in text or "\r" in text:
        raise _Fail("idea text: one line only, no newlines")
    doc = parse(root)
    _require(doc, "## Ideas")
    doc.lines.insert(_content_end(doc.lines, *doc.ideas_span), f"- [{tag}][{origin}] {text}")
    _write(doc, doc.lines)
    print(f"recorded [{tag}][{origin}] in {REL}")
    return 0


def queue(root, features, ids) -> int:
    """Rewrite ## Queue to exactly `N. <id> — <title>` in the given order; edge
    blank lines and every byte outside the section kept. Unknown, non-backlog,
    parent (an entry is buildable work for `next`) or duplicate ids → exit 1,
    untouched; dead entries are replaced, malformed ones block; no-op on rerun."""
    doc = parse(root)
    _require(doc, "## Queue")
    _blockers(doc)
    by_id = {f.id: f for f in features if isinstance(f.id, str)}
    parents = {f.parent for f in features}
    for i in ids:
        if i not in by_id:
            raise _Fail(f"unknown feature id: {i} — no such feature; file untouched")
        if by_id[i].status != "backlog":
            raise _Fail(f"not backlog: {i} ({by_id[i].status}) — only backlog "
                        "features are queued; file untouched")
        if i in parents:
            raise _Fail(f"not a leaf: {i} has children — queue the children; "
                        "file untouched")
    dupes = sorted({i for i in ids if ids.count(i) > 1})
    if dupes:
        raise _Fail(f"duplicate id(s): {', '.join(dupes)}; file untouched")
    entries = [f"{n}. {i} — {by_id[i].title}" for n, i in enumerate(ids, 1)]
    bad = next((ln for ln in entries if not _ENTRY_RE.match(ln)), None)
    if bad:  # the writer never emits a line parse() would call malformed
        raise _Fail(f"unrenderable entry {bad!r} — fix the title; file untouched")
    lo, hi = doc.queue_span
    cur = doc.lines[lo:hi]
    body = [i for i, ln in enumerate(cur) if ln.strip()]  # content line idxs
    span = cur[:body[0]] + entries + cur[body[-1] + 1:] if body else entries + cur
    if span == cur:
        print("## Queue unchanged")
        return 0
    _write(doc, doc.lines[:lo] + span + doc.lines[hi:])
    print(f"queued {len(ids)}: {', '.join(ids)}")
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
    return add_idea(Path.cwd(), args.tag, args.origin, text)


def cmd_next(args) -> int:
    return next_entry(Path.cwd(), _features(Path.cwd()), area=args.area)


def cmd_queue(args) -> int:
    return queue(Path.cwd(), _features(Path.cwd()), args.ids)


def run(args) -> int:
    try:
        return {"sweep": cmd_sweep, "idea": cmd_idea, "next": cmd_next,
                "queue": cmd_queue}[args.backlog_command](args)
    except _Fail as e:
        print(f"af backlog: {e}", file=sys.stderr)
        return 1
