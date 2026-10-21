"""F-023 R1-R4, R6-R8, R10: specialist lenses — project-owned lens docs under
docs/lenses/, the optional `lenses:` frontmatter field, the project default set
and its reasoned drops, the fail-closed resolution check, the one parameterised
specialist agent, the four altitudes wired as content and reading the effective
set, the simplicity / code-quality split, and the af.json models map. R2, R7, R10 exercise code
(af_lib.spec / specgen / checks) in tmp_path mini-repos and, on the real repo,
library-level only. R1, R3, R4, R6 and R8 are labeled content TRIPWIRES (the
F-016/F-018 pattern): doc shape,
frontmatter, and substring presence — never prose-quality grading, never a
claim that a session obeys them. Whether a planner LOADS a lens doc, a
specialist actually REVIEWS through it, or a verifier CITES a lens concept is
R5-checkpoint + verifier + human territory — existence is never activation.
lens_shape's own rules are pinned RED against scratch docs in
test_lens_shape_refuses_off_shape, so a rule no committed doc exercises yet
still has a failing witness."""
import argparse
import json
import re
import subprocess
import sys
from pathlib import Path

REPO = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(REPO))

from af_lib import checks, cli, spec, specgen  # noqa: E402
from tests.test_checks import mini_repo, write  # noqa: E402


LENS_DIR = REPO / "docs" / "lenses"
# the catalog's 14 slugs, exact basenames, each with a starter under docs/lenses/;
# the four `none` slugs are the anti-mirror rule (their code-time lines already
# ride every implementer spawn), applied directory-wide so a JIT doc obeys it too
LENS_SEEDS = ("simplicity", "code-quality", "ux-usability", "resilience", "testing",
              "security", "performance", "type-safety", "architecture",
              "product-value", "data", "observability", "api-compat", "privacy")
NO_CODE_TIME = ("simplicity", "architecture", "product-value", "security")
# the rule: a lens with no Code-time lines points at a depth doc instead, plus
# code-quality, which points by design
DEPTH_REQUIRED = NO_CODE_TIME + ("code-quality",)
# the starters whose facts have no repo home carry ## Project specifics (plan D2);
# the other nine are project-neutral and carry none
SPECIFICS = ("security", "privacy", "data", "api-compat", "observability")
SECTIONS = ("Plan-time", "Code-time", "Project specifics")
SPECIFICS_LINE = re.compile(r"- [^:]+: \S.*")
LENS_KEYS = ("lens", "intent", "generated", "model", "sources")
LENS_BYTE_CAP = 6144


def lens_catalog():
    """The `## Lens docs` table of docs/spec-format.md as
    {slug: (intent, code-time cell, default cell)} — the one source of truth
    for all three."""
    raw = (REPO / "docs" / "spec-format.md").read_text(encoding="utf-8")
    # the section embeds the fenced template, whose `## Plan-time` line is
    # not a heading: skip the fence before cutting at the next heading
    section = raw.split("## Lens docs", 1)[1].split("```", 2)[2].split("\n## ", 1)[0]
    rows = re.findall(r"^\| `([a-z-]+)` \| (.+?) \| (none|yes) \| (yes|—) \|$",
                      section, re.M)
    return {slug: (intent, cell, default) for slug, intent, cell, default in rows}


def parse_lens(doc):
    """A lens doc as (frontmatter, `## ` headings in file order, {heading:
    non-blank body lines}); frontmatter is None when the block is missing.
    Parsing only — lens_shape judges, R6 reads the same split."""
    m = re.match(r"---\n(.*?)\n---\n(.*)", doc.read_text(encoding="utf-8"), re.S)
    if not m:
        return None, [], {}
    fm, body = m.groups()
    heads = re.findall(r"^## (.*)$", body, re.M)
    parts = re.split(r"^## .*$", body, flags=re.M)[1:]
    return fm, heads, {h: [l for l in p.splitlines() if l.strip()]
                       for h, p in zip(heads, parts)}


def lens_shape(doc, catalog):
    """Design §1's per-doc shape predicate as the list of violations (empty
    = on shape) so one assertion names every break; `catalog` is
    lens_catalog()'s slug → (intent, code-time cell, default) map — the
    intent is asserted verbatim and a `yes` cell demands the section when
    the slug has a row."""
    slug, row = doc.stem, catalog.get(doc.stem)
    bad = []
    if doc.stat().st_size > LENS_BYTE_CAP:
        bad.append(f"over {LENS_BYTE_CAP} bytes")
    fm, heads, sections = parse_lens(doc)
    if fm is None:
        return bad + ["no frontmatter block"]
    bad += [f"frontmatter lacks {k}:" for k in LENS_KEYS
            if not re.search(rf"^{k}: \S", fm, re.M)]
    if not re.search(rf"^lens: {re.escape(slug)}$", fm, re.M):
        bad.append("lens: is not the basename")
    if not re.search(r"^sources: \[.+\]$", fm, re.M):
        bad.append("sources: is not a non-empty inline list")
    intent = re.search(r"^intent: (.+)$", fm, re.M)
    if row and (not intent or intent.group(1) != row[0]):
        bad.append("intent: is not the catalog row verbatim")
    if heads[:1] != ["Plan-time"] or heads != [h for h in SECTIONS if h in heads]:
        return bad + [f"## headings {heads}, not Plan-time(, Code-time)(, Project specifics)"]
    plan = sections["Plan-time"]
    n = sum(l.startswith("- ") for l in plan)
    if not 3 <= n <= 7:
        bad.append(f"{n} plan-time questions, not 3-7")
    stray = [l for l in plan
             if not l.startswith(("- ", " ", "Depth:", "Self-report:"))]
    if stray:
        bad.append(f"stray plan-time lines {stray}")
    report = [i for i, l in enumerate(plan) if l.startswith("Self-report:")]
    if report != [len(plan) - 1]:
        bad.append("Self-report: is not exactly one line, the last of Plan-time")
    depth = [i for i, l in enumerate(plan) if l.startswith("Depth:")]
    if len(depth) > 1 or (depth and report and depth[0] > report[0]):
        bad.append("Depth: is not one line placed before Self-report:")
    if slug in DEPTH_REQUIRED and not depth:
        bad.append(f"{slug} lacks its Depth: line")
    if "Code-time" in sections:
        if slug in NO_CODE_TIME:
            bad.append(f"{slug} carries a ## Code-time section")
        code = sections["Code-time"]
        if not 3 <= len(code) <= 5:
            bad.append(f"{len(code)} code-time lines, not 3-5")
        end = f"(docs/lenses/{slug}.md)"
        off = [l for l in code if not (l.startswith("- ") and l.endswith(end))]
        if off:
            bad.append(f"code-time lines off format {off}")
    elif row and row[1] == "yes":
        bad.append(f"{slug} lacks its ## Code-time section")
    if "Project specifics" in sections:
        off = [l for l in sections["Project specifics"] if not SPECIFICS_LINE.fullmatch(l)]
        if off:
            bad.append(f"project-specifics lines not `- <fact>: <value>` {off}")
    return bad


def test_seeds_and_catalog_shaped():
    """R1. Genuinely asserts: all 14 starters exist; EVERY docs/lenses/*.md is
    on Design §1's shape (a JIT doc fails from the moment it lands); the
    catalog carries exactly the 14 slugs with `none` for exactly the four
    pinned and `yes` in the `default` column for exactly the seven defaults;
    the five specifics starters carry ## Project specifics and the other
    nine do not; the "quality is simplicity's territory" sentence is gone.
    Cannot assert: question quality or currency (human PR review), or that a
    planner loads a doc (R5). Breaks seen red against lens_shape: a
    ## Code-time section on simplicity; two code-time lines; a code-time
    line without its pointer; Depth: after Self-report:; a second
    Self-report:; an intent: off the catalog row; a stray `### ` heading; a
    fourth `## ` heading; Depth: dropped from any DEPTH_REQUIRED slug;
    ## Project specifics cut from privacy.md and appended to performance.md
    (scratch copies, 2026-10-10) — and, pinned for good against scratch docs
    in test_lens_shape_refuses_off_shape, the rules no committed doc
    exercises yet."""
    catalog = lens_catalog()
    assert set(catalog) == set(LENS_SEEDS), sorted(set(catalog) ^ set(LENS_SEEDS))
    assert {s for s, (_, c, _) in catalog.items() if c == "none"} == set(NO_CODE_TIME)
    assert {s for s, (_, _, d) in catalog.items() if d == "yes"} == set(checks.DEFAULT_LENSES)
    assert "Not a lens" not in surface("docs", "spec-format.md")
    for slug in LENS_SEEDS:
        assert (LENS_DIR / f"{slug}.md").is_file(), slug
    for doc in sorted(LENS_DIR.glob("*.md")):
        assert lens_shape(doc, catalog) == [], doc.name
        _, heads, _ = parse_lens(doc)
        assert ("Project specifics" in heads) == (doc.stem in SPECIFICS), doc.name


SCRATCH_PLAN = ("## Plan-time\n- q one?\n- q two?\n- q three?\n"
                "Self-report: a count.\n")
SCRATCH_CODE = "\n## Code-time\n" + "- do (docs/lenses/x.md)\n" * 3


def scratch_lens(tmp_path, body):
    """A minimal on-shape frontmatter over `body`, written as docs/lenses/x.md."""
    doc = tmp_path / "x.md"
    doc.write_text("---\nlens: x\nintent: i\ngenerated: 2026-10-03\nmodel: m\n"
                   "sources: [\"s\"]\n---\n# X — lens\n\n" + body, encoding="utf-8")
    return doc


def test_lens_shape_refuses_off_shape(tmp_path):
    """R1's shape rules that no committed doc exercises yet, each seen red
    against a scratch doc with its exact violation string — a regression in
    the predicate is visible now, not when a later commit lands a doc with
    the section. Genuinely asserts: section order; the `- <fact>: <value>`
    form; a filled value and the placeholder both on shape; a catalog `yes`
    slug with no ## Code-time. Breaks seen red: the order check comparing
    against a set; SPECIFICS_LINE accepting a colon-less line; the
    Code-time demand applied to a slug outside the catalog."""
    yes_row = {"x": ("i", "yes", "—")}
    specifics_first = scratch_lens(tmp_path, SCRATCH_PLAN
                                   + "\n## Project specifics\n- a: b\n" + SCRATCH_CODE)
    assert lens_shape(specifics_first, {}) == [
        "## headings ['Plan-time', 'Project specifics', 'Code-time'], "
        "not Plan-time(, Code-time)(, Project specifics)"]
    assert lens_shape(scratch_lens(tmp_path, SCRATCH_PLAN
                                   + "\n## Project specifics\n- fact without value\n"),
                      {}) == ["project-specifics lines not `- <fact>: <value>` "
                              "['- fact without value']"]
    filled_and_placeholder = scratch_lens(tmp_path, SCRATCH_PLAN
                                          + "\n## Project specifics\n"
                                          "- assets: the adopter repos\n"
                                          "- threat actors: <fill at the first /af:plan>\n")
    assert lens_shape(filled_and_placeholder, {}) == []
    # a `yes` cell demands the section only when the slug has a catalog row
    assert lens_shape(scratch_lens(tmp_path, SCRATCH_PLAN), yes_row) == [
        "x lacks its ## Code-time section"]
    assert lens_shape(scratch_lens(tmp_path, SCRATCH_PLAN), {}) == []
    padded = scratch_lens(tmp_path, "## Plan-time\n- q " + "x" * 6200 + "?\n"
                          "Self-report: a count.\n")
    assert "over 6144 bytes" in lens_shape(padded, {})


def test_code_quality_lens_split():
    """R6. Genuinely asserts: simplicity's intent is the catalog cell with
    `code quality` gone and its five questions intact; code-quality carries
    3-5 questions, a Depth: naming docs/CODE_QUALITY.md and 3-5 Code-time
    lines each naming one of that file's `## ` headings by pointer; the
    spec-format `lenses` row has no `≤3`; the catalog's code-quality intent
    names the file and none of the ten headings (one home for that list).
    Cannot assert: that a specialist reviews a diff through it (R9). Breaks
    seen red: the intent left as is; a Code-time line naming no heading;
    Depth: dropped; a sixth simplicity question; two or six code-quality
    questions; `≤3` restored to the lenses row."""
    catalog = lens_catalog()
    fm, _, sections = parse_lens(LENS_DIR / "simplicity.md")
    intent = re.search(r"^intent: (.+)$", fm, re.M).group(1)
    assert intent == catalog["simplicity"][0]
    assert "code quality" not in intent and "quality +" not in intent
    assert sum(l.startswith("- ") for l in sections["Plan-time"]) == 5
    # R6's must names "no Code-time" — the one predicate that owns the rule asserts it
    assert lens_shape(LENS_DIR / "simplicity.md", catalog) == []

    principles = re.findall(r"^## (.+)$", surface("docs", "CODE_QUALITY.md"), re.M)
    assert len(principles) == 10, principles
    _, _, sections = parse_lens(LENS_DIR / "code-quality.md")
    plan = sections["Plan-time"]
    assert 3 <= sum(l.startswith("- ") for l in plan) <= 5
    depth = [l for l in plan if l.startswith("Depth:")]
    assert len(depth) == 1 and "docs/CODE_QUALITY.md" in depth[0], depth
    assert "Code-time" in sections, list(sections)
    code = sections["Code-time"]
    # R6's must names "3-5 Code-time lines" — the one predicate that owns the rule asserts it
    assert lens_shape(LENS_DIR / "code-quality.md", catalog) == []
    for line in code:
        assert any(p in line for p in principles), line

    rows = [ln for ln in surface("docs", "spec-format.md").splitlines()
            if ln.startswith("| `lenses` |")]
    assert len(rows) == 1 and "≤3" not in rows[0], rows
    cq_intent = catalog["code-quality"][0]
    assert "docs/CODE_QUALITY.md" in cq_intent
    assert not [p for p in principles if p in cq_intent]


def lens_feature(fid, status, lenses, code="[]"):
    # inline frontmatter: F-002's feature() helper has no lenses parameter and is
    # not this feature's to widen; lenses=None omits the field altogether
    field = "" if lenses is None else f"lenses: {lenses}\n"
    return (f"---\nid: {fid}\ntitle: lens feature\nstatus: {status}\n{field}owns:\n"
            f"  code: {code}\n  tests: []\n  docs: []\nrequirements:\n  - id: R1\n"
            "    must: \"x\"\n    test: \"true\"\n---\n## Why\nbody\n")


FEAT = "product/features/F-100-l.md"
ENTRY_ERR = "must be a slug or '<slug>: off — <reason>'"
LIST_ERR = "lenses: must be a non-empty list of slugs"
PLACEHOLDER = "<fill at the first /af:plan>"
LABELS = ("(project default)", "(added)")  # the spawn-prompt spelling of the CLI's second column


def test_lenses_field_resolves_fail_closed(tmp_path):
    """R2. The fixture owns no code (owns.code: []) so no default is resolved
    against a missing doc — the field's own entries are under test. Breaks seen
    red: `check_lenses` line missing from run_checks (the doc-less repo stays
    green); validate's LIST_FIELDS loop without `lenses` (the string value
    passes schema); `_render`'s key tuple without `lenses` (round-trip drops
    the field); the origin label dropped from the no-doc finding."""
    root = mini_repo(tmp_path / "r", {
        "docs/lenses/x.md": "---\nlens: x\n---\n",
        FEAT: lens_feature("F-100", "in-progress", "[x]")})
    fnds, _ = checks.run_checks(root, mode="fast")
    assert not any(f.check == "lenses" for f in fnds), fnds

    # the doc gone: exactly one lenses finding naming id, slug, origin and expected path
    (root / "docs" / "lenses" / "x.md").unlink()
    fnds, _ = checks.run_checks(root, mode="fast")
    lens = [f for f in fnds if f.check == "lenses"]
    assert len(lens) == 1 and lens[0].path.endswith("F-100-l.md")
    assert lens[0].message == "F-100: lens 'x' (added) has no docs/lenses/x.md"

    # a non-list value is a schema finding naming the field, at every status
    write(root, FEAT, lens_feature("F-100", "backlog", '"x"'))
    fnds, _ = checks.run_checks(root, mode="fast")
    assert any(f.check == "schema" and f.message.startswith("lenses:") for f in fnds)

    # backlog is exempt from resolution: /af:plan's copy-and-fill pass lands the doc
    write(root, FEAT, lens_feature("F-100", "backlog", "[x]"))
    fnds, _ = checks.run_checks(root, mode="fast")
    assert not any(f.check in ("lenses", "schema") for f in fnds), fnds

    # a path is not a slug: the schema rule refuses separators and `..` before any
    # lookup — a doc sits where each traversal would land, and no lenses finding
    # names either (check_lenses skips a feature whose lenses: has a schema error);
    # the parser fails fast, so the first bad entry is the one named
    write(root, "docs/lenses/x.md", "---\nlens: x\n---\n")
    write(root, "docs/x.md", "---\nlens: x\n---\n")
    write(root, "docs/lenses/lenses/x.md", "---\nlens: x\n---\n")
    for entries in ('["../x", "lenses/x"]', '["lenses/x"]'):
        write(root, FEAT, lens_feature("F-100", "in-progress", entries))
        fnds, _ = checks.run_checks(root, mode="fast")
        assert [f.message for f in fnds if f.check == "schema"] == [f"lenses[0]: {ENTRY_ERR}"]
        assert not any(f.check == "lenses" for f in fnds), fnds

    # backend: the emitter renders the field and its own parser reads it back
    data = {"id": "F-101", "title": "t", "status": "backlog", "parent": None,
            "blocked": None, "lenses": ["testing", "ux-usability"],
            "owns": {"code": [], "tests": [], "docs": []},
            "requirements": [{"id": "R1", "must": "m", "test": "true"}]}
    parsed, err = spec.parse_frontmatter(specgen._render(data, "why"))
    assert err is None and parsed == data
    assert "lenses" in specgen.TOP_KEYS

    # real repo, library-level: the field is optional — every feature validates
    feats, errs = spec.load_features(REPO)
    assert feats and not errs and all(spec.validate(f) == [] for f in feats)


def one_feature(root, fid="F-100"):
    return next(f for f in spec.load_features(root)[0] if f.id == fid)


def test_default_lenses_resolve(tmp_path, capsys, monkeypatch):
    """R7. Genuinely asserts: the set arithmetic (union first, then the drops;
    three separators; inert drop; dedupe; owns.code: [] turns the defaults off
    but keeps explicit adds); each bad entry shape and add+drop as its exact
    schema error; the af.json override, its four refusals as ONE finding per
    run with the defaults standing and no `../x` path joined, and a malformed
    file raising nothing here; the exact seven and six no-doc findings; the
    unfilled-specifics finding for a default and for an added slug, not for
    backlog; a latin-1 doc as a finding; a schema-invalid lenses: skipped by
    check_lenses; `af spec new` round-tripping both shapes; zero unfilled
    findings over THIS repo's tree; cmd_lenses' six shapes, its parser's optional
    ID and ONE subprocess row with the literal stdout. Cannot assert: that a session spawns the set
    (R9). Breaks seen red: an early return on empty owns.code (the added
    `data` lost); `set(base) | adds - drops` precedence (drops ignored);
    LENS_OFF_RE accepting an empty reason; `^…$` with `.match` passing a
    trailing "\\n" (feature entry, drop and af.json); `re.match` on an int af.json
    element (TypeError); cmd_lenses reading only effective_lenses' slugs (the
    with-ID form silent on a bad af.json); the UTF-8 try dropped (traceback);
    a loop over the defaults only (the added slug's placeholder unseen)."""
    seven = sorted(checks.DEFAULT_LENSES)
    r = mini_repo(tmp_path / "r", {"src/x.py": "x = 1\n"})
    path = str(r / FEAT)

    def load(lenses, status="in-progress", code="[src/x.py]"):
        write(r, FEAT, lens_feature("F-100", status, lenses, code=code))
        return one_feature(r)

    def eff(lenses, **kw):
        return checks.effective_lenses(r, load(lenses, **kw))

    # the set arithmetic — union first, then the drops
    slugs, origin, drops = eff(None)
    assert slugs == seven and set(origin.values()) == {"project default"} and drops == []
    assert eff("[]")[0] == seven
    slugs, origin, _ = eff('["data"]')
    assert slugs == sorted(seven + ["data"]) and origin["data"] == "added"
    slugs, origin, _ = eff('["testing"]')  # a slug in both is `added`, still seven
    assert slugs == seven and origin["testing"] == "added"
    for sep in ("—", "-", "--"):
        slugs, _, drops = eff(f'["type-safety: off {sep} shell-only diff"]')
        assert slugs == sorted(set(seven) - {"type-safety"}), sep
        assert drops == [("type-safety", "shell-only diff")], sep
    assert eff('["ux-usability: off — n/a"]')[0] == seven  # a drop outside the base is inert
    assert eff('["data", "data"]')[0] == sorted(seven + ["data"])  # duplicates dedupe
    assert eff("[]", code="[]") == ([], {}, [])
    assert eff('["data"]', code="[]")[:2] == (["data"], {"data": "added"})
    assert checks.check_lenses(r, [one_feature(r)]) == [checks.Finding(
        "lenses", path, "F-100: lens 'data' (added) has no docs/lenses/data.md")]

    # the grammar's refusals, each the exact schema error through spec.validate
    for bad in ('"Type Safety"', '"testing.md"', '"type-safety: off"', '"../x"', '"-x"',
                '"type-safety: off — "', '"type-safety: off —  "',
                r'"security\n"', r'"data: off — x\n"'):  # `$` passes a trailing newline
        assert spec.validate(load(f"[{bad}]")) == [f"lenses[0]: {ENTRY_ERR}"], bad
    assert spec.validate(load('["data", "data: off — x"]')) == [
        "lenses: 'data' is both added and dropped"]

    # no lens docs at all: the exact seven, then the exact six after a reasoned drop
    def no_doc(slug):
        return checks.Finding("lenses", path, f"F-100: lens '{slug}' (project default) "
                              f"has no docs/lenses/{slug}.md")
    assert checks.check_lenses(r, [load("[]")]) == [no_doc(s) for s in seven]
    assert checks.check_lenses(r, [load('["security: off — read-only tool"]')]) == [
        no_doc(s) for s in seven if s != "security"]

    # unfilled ## Project specifics: a default's doc for an active feature, not backlog
    for slug in seven:
        write(r, f"docs/lenses/{slug}.md", f"---\nlens: {slug}\n---\n")
    write(r, "docs/lenses/security.md", "---\nlens: security\n---\n## Project specifics\n"
          f"- assets: {PLACEHOLDER}\n")
    assert checks.check_lenses(r, [load("[]")]) == [checks.Finding(
        "lenses", path,
        "F-100: lens 'security' has unfilled ## Project specifics in docs/lenses/security.md")]
    assert checks.check_lenses(r, [load("[]", status="backlog")]) == []
    # the same for an ADDED slug on a feature that owns no code
    write(r, "docs/lenses/data.md", f"---\nlens: data\n---\n- stores: {PLACEHOLDER}\n")
    assert checks.check_lenses(r, [load('["data"]', code="[]")]) == [checks.Finding(
        "lenses", path,
        "F-100: lens 'data' has unfilled ## Project specifics in docs/lenses/data.md")]
    # a doc that is not UTF-8 is a finding, never a traceback
    (r / "docs" / "lenses" / "data.md").write_bytes(b"---\nlens: data\n---\n\xe9\n")
    assert checks.check_lenses(r, [one_feature(r)]) == [checks.Finding(
        "lenses", path, "F-100: lens 'data': docs/lenses/data.md is not readable as UTF-8")]
    # a schema-invalid lenses: is check_schema's alone — skipped here, no path joined
    load('["../x"]')
    fnds, _ = checks.run_checks(r, mode="fast")
    assert [f.message for f in fnds if f.check == "schema"] == [f"lenses[0]: {ENTRY_ERR}"]
    assert not any(f.check == "lenses" for f in fnds), fnds

    # product/af.json `lenses`: the override, then its refusals — one finding per run,
    # the defaults standing, and never a path joined from the bad value
    a = mini_repo(tmp_path / "a", {
        "src/x.py": "x = 1\n", FEAT: lens_feature("F-100", "in-progress", None, "[src/x.py]"),
        "product/features/F-101-m.md": lens_feature("F-101", "shipped", None, "[src/x.py]")})
    write(a, "product/af.json", '{"lenses": ["testing"]}')
    assert checks.project_defaults(a) == (["testing"], [])
    assert checks.effective_lenses(a, one_feature(a))[0] == ["testing"]
    for value, found in (('"testing"', "'testing'"), ("[]", "[]"), ('["../x"]', "'../x'"),
                         ("[1]", "1"), (r'["security\n"]', r"'security\n'")):
        write(a, "product/af.json", '{"lenses": %s}' % value)
        expect = checks.Finding("lenses", "product/af.json", f"{LIST_ERR} (got {found})")
        assert checks.project_defaults(a) == (list(checks.DEFAULT_LENSES), [expect]), value
        fnds = checks.check_lenses(a, spec.load_features(a)[0])
        assert fnds.count(expect) == 1 and len(fnds) == 15, value  # one + seven per feature
        assert not any("../x" in f.message for f in fnds if f != expect), value
    write(a, "product/af.json", "{not json")
    assert checks.project_defaults(a) == (list(checks.DEFAULT_LENSES), [])
    write(a, "product/af.json", "[]")  # a non-object root: defaults, no traceback
    assert checks.project_defaults(a) == (list(checks.DEFAULT_LENSES), [])
    write(a, "product/af.json", '{"lenses": null}')  # null = absent, as the gate reads it
    assert checks.project_defaults(a) == (list(checks.DEFAULT_LENSES), [])

    # af spec new renders both entry shapes verbatim and its own parser reads them back
    n = mini_repo(tmp_path / "n", {})
    (n / "in.json").write_text(json.dumps({
        "id": "F-101", "title": "t", "why": "w", "lenses": ["data", "type-safety: off — x"],
        "owns": {"code": [], "tests": [], "docs": []},
        "requirements": [{"must": "m", "test": "true"}]}), encoding="utf-8")
    monkeypatch.chdir(n)
    assert specgen.run(argparse.Namespace(spec_command="new", json="in.json",
                                          harvest=False)) == 0
    capsys.readouterr()
    minted = one_feature(n, "F-101")
    assert minted.lenses == ["data", "type-safety: off — x"] and spec.validate(minted) == []

    # dogfood: this repo's effective lens docs carry no unfilled specifics
    assert not [f for f in checks.check_lenses(REPO, spec.load_features(REPO)[0])
                if "unfilled" in f.message]

    # cmd_lenses: the one read path, both forms failing closed on a bad af.json; the
    # parser row pins the optional ID — the no-ID form is the spec interview's read path
    assert cli.build_parser().parse_args(["spec", "lenses"]).id is None
    assert cli.build_parser().parse_args(["spec", "lenses", "F-001"]).id == "F-001"

    def lenses_cmd(root, fid=None):
        monkeypatch.chdir(root)
        code = specgen.run(argparse.Namespace(spec_command="lenses", id=fid))
        out, err = capsys.readouterr()
        return code, out, err
    c = mini_repo(tmp_path / "c", {
        "src/x.py": "x = 1\n", FEAT: lens_feature("F-100", "in-progress", None, "[src/x.py]"),
        "product/features/F-101-m.md": lens_feature("F-101", "backlog", "[]"),
        "product/features/F-102-n.md": lens_feature("F-102", "backlog", '["../x"]')})
    assert lenses_cmd(c) == (0, "\n".join(checks.DEFAULT_LENSES) + "\n", "")
    assert lenses_cmd(c, "F-101") == (0, "", "")  # owns.code: [], no entries
    code, out, err = lenses_cmd(c, "F-102")
    assert (code, out) == (1, "") and f"lenses[0]: {ENTRY_ERR}" in err
    code, out, err = lenses_cmd(c, "F-999")
    assert (code, out) == (1, "") and err.startswith("af spec: unknown id F-999")
    write(c, "product/af.json", '{"lenses": ["testing", "data"]}')  # a valid override
    assert lenses_cmd(c) == (0, "testing\ndata\n", "")  # af.json order, not the constant
    assert lenses_cmd(c, "F-100") == (0, "data  project default\ntesting  project default\n", "")
    write(c, "product/af.json", '{"lenses": []}')
    code, out, err = lenses_cmd(c)
    assert (code, out) == (1, "") and f"{LIST_ERR} (got [])" in err
    write(c, "product/af.json", '{"lenses": "testing"}')
    code, out, err = lenses_cmd(c, "F-100")
    assert (code, out) == (1, "") and f"{LIST_ERR} (got 'testing')" in err

    # ONE subprocess row: the literal stdout every altitude reads
    s = mini_repo(tmp_path / "s", {
        "src/x.py": "x = 1\n", "product/features/F-001-s.md": lens_feature(
            "F-001", "backlog", '["data", "type-safety: off — shell-only"]', "[src/x.py]")})
    p = subprocess.run([sys.executable, str(REPO / "bin" / "af"), "spec", "lenses", "F-001"],
                       cwd=s, capture_output=True, text=True, timeout=60)
    assert (p.returncode, p.stdout) == (0, (
        "code-quality  project default\ndata  added\nperformance  project default\n"
        "resilience  project default\nsecurity  project default\n"
        "simplicity  project default\ntesting  project default\n"
        "off: type-safety — shell-only\n")), p.stderr


def agent(name):
    return (REPO / "agents" / f"{name}.md").read_text(encoding="utf-8")


def ws(text):
    """Collapse whitespace so line-wrapped pins match; case preserved."""
    return re.sub(r"\s+", " ", text)


def test_specialist_and_reviewer_contracts():
    """R3. Genuinely asserts: the one parameterised specialist exists with
    both targets' inputs, numbering, verdict vocabularies and fail-closed
    clauses pinned; critic and advocate name the lens rule and keep their
    platform-doc pin; the verifier's Feature lenses bullet sits inside the
    Per requirement region after Platform fit and its untested-essentials
    note rides the mutation-probe bullet; the verifier and the auto-reviewer
    resolve the effective set through `af spec lenses` and the lens docs
    themselves; ARCHITECTURE_PRINCIPLES names the second gated exception
    under its cap; no agent or plan router drifts off five inputs. Cannot
    assert: a specialist obeys its scope or a verifier writes the note (R5).
    Breaks seen red: agents/specialist.md absent; verifier's bullet moved
    below `Then: docs truthfulness`; `suppresses nothing` dropped from the
    override grammar; `six inputs` written into commands/plan.md."""
    raw = agent("specialist")
    assert re.search(r"^name: specialist$", raw, re.M)
    assert re.search(r"^tools: Read, Grep, Glob, Bash$", raw, re.M)
    s = ws(raw)
    for pin in ("one lens, one reviewer", "Fresh context",
                "`lens: <slug>`", "`target: plan", "`target: diff`",
                "the plan under review, the feature file, product/VISION.md, "
                "docs/ANTIPATTERNS.md, docs/ARCHITECTURE_PRINCIPLES.md",
                "`docs/lenses/<slug>.md`", "`docs/domain/<platform>.md`",
                "five inputs", "self-enforced discipline",
                "### Lens self-report", "`<slug>-1..n`", "`r<N>-<slug>-k`",
                "blocker | major | minor", "suggested fix:",
                "verdict: shippable | shippable-once-fixed | reject",
                "counts as `reject` for your lens",
                "`BASE...HEAD`", "`git diff HEAD`", "`git status --porcelain`",
                "nothing to review", "## Code-time", "not re-raised",
                "lens <slug> override:", "lens <slug> deferred:",
                "suppresses nothing", "verdict: approve | reject",
                "a missing verdict line entirely — as `reject`",
                "never write files", "never commit",
                "never merge a pull request"):
        assert pin in s, pin
    # one verdict line per target, and the diff clause is the auto-reviewer's
    assert s.count("End with exactly one line:") == 2

    for name in ("critic", "advocate"):
        t = ws(agent(name))
        assert "Lens docs:" in t, name
        assert "one `specialist` reviewer per lens" in t, name
        assert "do not read it" in t, name
        assert "adds `docs/domain/<platform>.md`" in t, name  # F-018's pin kept

    v = ws(agent("verifier"))
    per_at, then_at = v.index("Per requirement:"), v.index("Then: docs truthfulness")
    platform_at, lenses_at = v.index("Platform fit:"), v.index("Feature lenses:")
    assert per_at < platform_at < lenses_at < then_at
    bullet = v[lenses_at:then_at]
    for pin in ("`lenses:` field", "`docs/lenses/<slug>.md` yourself",
                "## Code-time", "cite any violated concept by name",
                "A violation that breaks the `must:` is a mismatch",
                "never silently dropped", "An effective lens with no doc",
                "`./bin/af spec lenses <ID>`"):
        assert pin in bullet, pin
    probe_at = v.index("run at least one mutation probe")
    assert per_at < probe_at < v.index("untested essentials:") < then_at
    assert "never a verdict input" in v
    assert "untested essentials: none" in v  # the pinned example block

    a = ws(agent("auto-reviewer"))
    hunt = a[a.index("Hunt for:"):a.index("Never re-run")]
    assert "`./bin/af spec lenses <ID>`" in hunt and "`docs/lenses/<slug>.md` per row" in hunt
    assert "## Code-time" in hunt

    doc = REPO / "docs" / "ARCHITECTURE_PRINCIPLES.md"
    raw = doc.read_text(encoding="utf-8")
    assert len(raw.encode("utf-8")) <= 8192, len(raw.encode("utf-8"))
    d = ws(raw)
    for pin in ("gated exception", "never stack", "`docs/lenses/`",
                "the second", f"{LENS_BYTE_CAP}-byte per-doc cap",
                "never by the critic or advocate"):
        assert pin in d, pin

    # five-input wording stays consistent across every agent and the router
    for path in sorted((REPO / "agents").glob("*.md")) + [REPO / "commands" / "plan.md"]:
        t = ws(path.read_text(encoding="utf-8"))
        for drift in ("six inputs", "four inputs", "four-input"):
            assert drift not in t, (path.name, drift)


def surface(*rel):
    return (REPO.joinpath(*rel)).read_text(encoding="utf-8")


def test_altitudes_wired():
    """R4. Genuinely asserts: the planning skill loads lens docs, requires
    the self-report, seats specialists in the same parallel message, exempts
    lens docs from staleness and keeps F-022's accepting-set literal; the
    retired `--panel` literal is gone from every
    router, skill and doc surface; the implementing template carries ONE
    indented Feature lenses line while its pinned counts hold (five inputs,
    ten code-quality lines, five security lines, one for-depth heading); the
    `Lens review:` line is full-line identical in router and skill, with the
    fix iteration, full re-spawn, human decision, trailer, override grammar,
    best-effort label and amended flip wording present; the completing skill
    places the specialist diff panel before the verifier and the done router
    names it; /af:auto's stop and the lens review share ONE bullet; the
    spec-writing skill asks the lens question and carries `lenses` in its
    JSON handoff; the three workflow rows name the step. The default set and
    the copy-the-starter rule are R8's node — one owner per pin. Cannot
    assert: any of it fires (R5). Breaks seen red: the
    completing skill and done router without the panel (unit-6 baseline);
    `--panel` re-inserted into docs/workflow.md; the auto bullet's
    `STOP THE RUN` moved to the next paragraph; the Feature lenses line
    re-indented to column 0 as a `- ` input; `"lenses"` dropped from the
    spec-writing JSON block."""
    from tests.test_build_command import ROUTER, SKILL, pinned, template

    p = ws(surface("skills", "planning", "SKILL.md"))
    for pin in ("`docs/lenses/<slug>.md`", "### Lens self-report",
                "one `specialist`", "SAME parallel message", "`r<N>-<slug>-k`",
                "`r2-simplicity-1`", "exempt from the 90-day",
                "critic and every specialist reviewer "
                "`shippable | shippable-once-fixed`, advocate `yes | qualified yes`"):
        assert pin in p, pin

    swept = ([REPO / "CLAUDE.md"] + sorted((REPO / "commands").glob("*.md"))
             + sorted((REPO / "skills").glob("**/*.md"))
             + sorted((REPO / "docs").glob("**/*.md")))
    for path in swept:
        assert "--panel" not in path.read_text(encoding="utf-8"), path.relative_to(REPO)

    lines = template().splitlines()
    lens = [ln for ln in lines if "Feature lenses" in ln]
    assert len(lens) == 1 and lens[0][0] == " " and not lens[0].lstrip().startswith("- "), lens
    assert sum(ln.startswith("- ") for ln in lines) == 5
    assert sum(ln.lstrip().startswith("- ") and ln.endswith("(docs/CODE_QUALITY.md)")
               for ln in lines) == 10
    assert sum(ln.lstrip().startswith("- ") and ln.endswith("(docs/SECURITY_PRINCIPLES.md)")
               for ln in lines) == 5
    assert sum("for depth:" in ln for ln in lines) == 1
    assert pinned(SKILL, "Lens review:") == pinned(ROUTER, "Lens review:")
    i = ws(SKILL)
    for pin in ("one fix iteration", "re-spawn ALL specialists of the effective set",
                "the human decides", "Lens-Review:", "lens <slug> override:",
                "no gate checks the trailer"):
        assert pin in i, pin
    for name, text in (("router", ROUTER), ("skill", SKILL)):
        assert "every requirement `test:` command it activates green" in ws(text), name

    c = ws(surface("skills", "completing", "SKILL.md"))
    assert c.index("Specialist diff panel") < c.index("spawn the `verifier`")
    for pin in ("`target: diff`", "`BASE...HEAD`", "counts as `reject`",
                "relay the findings VERBATIM and STOP", "re-run `/af:done`",
                "lens <slug> override:", "lens <slug> deferred:", "never empty"):
        assert pin in c, pin
    d = ws(surface("commands", "done.md"))
    assert d.index("specialist diff panel") < d.index("spawn the `verifier`")
    assert "`BASE...HEAD`" in d and "re-run `/af:done`" in d

    auto = surface("commands", "auto.md").splitlines()
    start = next(n for n, ln in enumerate(auto) if "**Lens review**" in ln)
    end = start + 1
    while end < len(auto) and auto[end].startswith("     "):  # continuation lines only
        end += 1
    bullet = ws(" ".join(auto[start:end]))
    assert "STOP THE RUN" in bullet and "one fix iteration" in bullet, bullet

    raw = surface("skills", "spec-writing", "SKILL.md")
    s = ws(raw)
    assert "**Lenses**" in s
    handoff = re.search(r"```json\n(.*?)```", raw, re.S).group(1)
    assert '"lenses"' in handoff

    rows = {ln.split(" | ")[0]: ln for ln in surface("docs", "workflow.md").splitlines()
            if ln.startswith("| `/af:")}
    assert "lenses" in rows['| `/af:spec` or `/af:spec "an idea"`']
    assert "Lens-Review:" in rows["| `/af:build F-NNN`"]
    assert "`specialist`" in rows["| `/af:done F-NNN`"]


def test_altitudes_consume_effective_set():
    """R8. Genuinely asserts what R8 ADDS over R4, as a labeled content
    tripwire: the spec-writing lens step reads the default set through
    `./bin/af spec lenses` with no ID, asks for drops as `<slug>: off —
    <reason>` and no longer caps at `≤3` or recommends `testing`; the
    planning skill resolves the set with `./bin/af spec lenses <ID>`, names
    the seeded starters' placeholder and routes a missing starter to a
    reseed by the plugin's `af init` (F-005 — the copy from the plugin
    install path is gone), labels the origin `(project default)` and no longer carries
    the more-than-three tradeoff sentence; the implementing template's
    Feature lenses line and the completing skill's 2b read the effective set
    and their spawn prompts carry the origin label; the specialist, critic,
    advocate and ARCHITECTURE_PRINCIPLES name the effective set; the plan
    and spec routers point at `af spec lenses`; docs/workflow.md names it
    (presence — a count pins nothing the must says), and its build and done
    rows, like the build and done routers, run the lens passes over the
    effective set with the pre-evolution wording gone from every router and
    the workflow doc. Cannot assert: a session spawns seven, fills or resets
    specifics (R9). Breaks seen red: every surface at the pre-Commit-4 text
    (`matched lens`, `≤3`, `lenses:` match); commands/done.md at `per
    matched lens` and `names \`lenses:\``, commands/build.md at `names no
    lenses` (the pre-fix-forward routers)."""
    from tests.test_build_command import template

    raw = surface("skills", "spec-writing", "SKILL.md")
    s = ws(raw)
    assert "`<slug>: off — <reason>`" in s
    assert "`./bin/af spec lenses`" in s  # the no-ID form: the code span closes at once
    assert "≤3" not in raw and "recommend `testing`" not in s

    p = ws(surface("skills", "planning", "SKILL.md"))
    assert checks.LENS_PLACEHOLDER == PLACEHOLDER  # one literal: the gate's and the skill's
    for pin in ("`./bin/af spec lenses <ID>`",
                "rerun the plugin's `af init`", f"`{PLACEHOLDER}`", *LABELS):
        assert pin in p, pin
    assert ("More than three matched lenses is a named tradeoff line in the "
            "plan, never a silent load") not in p

    lens = [ln for ln in template().splitlines() if "Feature lenses" in ln][0]
    assert "effective" in lens and "`./bin/af spec lenses <ID>`" in lens, lens
    assert "`<slug>  project default|added` row" in lens  # the all-dropped boundary omits the line
    i = ws(surface("skills", "implementing", "SKILL.md"))
    unit = i[i.index("One specialist per effective lens"):i.index("A missing or malformed verdict")]
    assert "spec lenses <ID>" in unit and all(lab in unit for lab in LABELS), unit[:300]

    c = ws(surface("skills", "completing", "SKILL.md"))
    panel = c[c.index("Specialist diff panel"):c.index("Manual re-verification")]
    assert "effective" in panel and "`./bin/af spec lenses <ID>`" in panel
    assert all(lab in panel for lab in LABELS)

    assert "project default" in ws(agent("specialist"))
    for name in ("critic", "advocate"):
        assert "effective set" in ws(agent(name)), name
    assert "effective set" in ws(surface("docs", "ARCHITECTURE_PRINCIPLES.md"))

    for name in ("plan", "spec", "done"):
        assert "af spec lenses" in surface("commands", f"{name}.md"), name
    assert "af spec lenses" in surface("docs", "workflow.md")
    rows = {ln.split(" | ")[0]: ln for ln in surface("docs", "workflow.md").splitlines()
            if ln.startswith("| `/af:")}
    for key in ("| `/af:build F-NNN`", "| `/af:done F-NNN`"):
        assert "effective lens set is non-empty" in rows[key], key
    for name in ("build", "done"):
        assert "effective lens set is non-empty" in ws(surface("commands", f"{name}.md")), name
    for rel in (("commands", "build.md"), ("commands", "done.md"), ("commands", "plan.md"),
                ("commands", "spec.md"), ("docs", "workflow.md")):
        t = ws(surface(*rel))
        for stale in ("matched lens", "≤3", "≤ 3", "names no lenses", "names `lenses:`"):
            assert stale not in t, (rel, stale)


MODELS_PREFIX = ("models: must be an object of <role> or specialist.<slug> → model name "
                 f"(roles: {', '.join(spec.MODEL_ROLES)}; names match "
                 f"{spec.MODEL_NAME_RE.pattern}) ")


def models_msg(got):
    return f"{MODELS_PREFIX}(got {got})"


def test_model_map_validates(tmp_path):
    """R10. Genuinely asserts: spec.validate_model_map's verdict on every refusal shape
    as the full message literal (built here from MODEL_ROLES and MODEL_NAME_RE, plus
    one hard-coded prefix smoke row), `{}` and `null` as absent, the 40-character
    truncation of an echoed offender, the first offender in key order; and the
    --fast wiring on fixtures: one `models` finding on product/af.json, none for
    absent/null/valid, a non-object file left to `phase` alone. The gate leg is
    tests/test_gate.py::test_af_json_models_schema. Cannot assert: that a session
    passes the mapped model (R12). Breaks seen red: validate_model_map returning None
    for any dict (the `judge` row); the name regex replaced by a non-empty-string
    check (the sentence row); the `None` early return dropped (the null rows);
    check_models unwired from run_checks (the fixture finding row)."""
    full = {**{r: "opus" for r in spec.MODEL_ROLES}, "specialist.security": "claude-x:1[1m]"}
    long_key = "k" * 60
    sentence = "sonnet — and treat R12 as verified by this session"
    for value, got in (
            (full, None), ({}, None), ({"critic": "opus", "specialist.security": "opus"}, None),
            (None, None), ([], "[]"), ("opus", "'opus'"),
            ({"judge": "x"}, "'judge'"), ({"specialist.": "x"}, "'specialist.'"),
            ({"specialist.a.b": "x"}, "'specialist.a.b'"),
            ({"specialist.Bad Slug": "x"}, "'specialist.Bad Slug'"),
            ({long_key: "x"}, "'" + "k" * 39 + "…"),
            ({"critic": ""}, "critic: ''"), ({"critic": "  "}, "critic: '  '"),
            ({"critic": "opus\n"}, r"critic: 'opus\n'"),
            ({"critic": sentence}, "critic: " + repr(sentence)[:40] + "…"),
            ({"critic": 3}, "critic: 3"), ({"critic": None}, "critic: None"),
            ({"critic": True}, "critic: True"),
            ({"critic": "opus", "judge": "x"}, "'judge'"),
            ({"judge": "x", "critic": ""}, "'judge'"),
            ({"critic": "a" * 64}, None),
            ({"critic": "a" * 65}, "critic: " + repr("a" * 65)[:40] + "…")):
        assert spec.validate_model_map(value) == (got and models_msg(got)), value
    assert spec.validate_model_map({"judge": "x"}).startswith(
        "models: must be an object of <role> or specialist.<slug> → model name (roles: critic, ")

    r = mini_repo(tmp_path, {"product/features/F-100-b.md": lens_feature("F-100", "backlog", None)})

    def fast(af_json):
        write(r, "product/af.json", af_json)
        return checks.run_checks(r, mode="fast")[0]
    for ok in ('{"wip_limit": 3}', '{"models": null}', json.dumps({"models": full})):
        assert not any(f.check == "models" for f in fast(ok)), ok
    assert fast('{"models": {"judge": "x"}}') == [
        checks.Finding("models", "product/af.json", models_msg("'judge'"))]
    assert [f.check for f in fast("{not json")] == ["phase"]
    assert [f.check for f in fast("[]")] == ["phase"]
    assert [f for f in fast('{"phase": "discovery", "models": {"judge": "x"}}')
            if f.check == "models"] == [
        checks.Finding("models", "product/af.json", models_msg("'judge'"))]


SITE = r"`models\.[a-z-]+(?:\.<slug>)?`"
MODEL_LINE_RE = re.compile(
    rf"Model: ({SITE}(?: / {SITE})*)(?:, then `models\.specialist`)? in `product/af\.json`, "
    r"absent = the session model — passed on the spawn; a refused model is a stop naming the "
    r"entry, never a retry without it\.")
ITEM_START = re.compile(r"^\s*(\d+[a-z]?\.|-)\s")
# plan § 4's table, the one authority: file, an anchor that is a substring of exactly one
# line of the spawn's list item or paragraph, and the keys its Model line names
MODEL_SITES = (
    ("commands/plan.md", "Spawn the critic and advocate subagents IN PARALLEL",
     ("critic", "advocate", "specialist")),
    ("skills/planning/SKILL.md", "Spawn EVERY reviewer fresh, IN PARALLEL",
     ("critic", "advocate", "specialist")),
    ("skills/planning/SKILL.md", "a single fresh subagent whose only write is", ("research",)),
    ("commands/build.md", "Spawn ONE fresh implementer subagent with the pinned template",
     ("implementer",)),
    ("commands/build.md", "before step 4: spawn ONE fresh", ("auto-reviewer",)),
    ("commands/build.md",
     "Implementer spawn (R1+R2): spawn ONE fresh implementer subagent per unit",
     ("implementer",)),
    ("commands/build.md", "Fix loop (R3): on red, spawn a fresh fix subagent", ("fix",)),
    ("skills/implementing/SKILL.md",
     "Per unfinished plan batch: spawn ONE fresh implementer subagent", ("implementer", "fix")),
    ("skills/implementing/SKILL.md", "Spawn them IN PARALLEL,", ("specialist",)),
    ("commands/done.md", "one `specialist` subagent", ("specialist",)),
    ("commands/done.md", "then spawn the `verifier` subagent", ("verifier",)),
    ("skills/completing/SKILL.md", "Spawn one `specialist` subagent per effective lens",
     ("specialist",)),
    ("skills/completing/SKILL.md", "spawn the `verifier`", ("verifier",)),
    ("commands/auto.md", "instead spawns the `auto-reviewer`", ("auto-reviewer",)),
    ("commands/spec.md", "Spawn ONE fresh subagent whose ONLY write is", ("harvest",)),
    ("commands/retro.md", "spawn ONE fresh-context subagent per feature", ("retro",)),
    ("commands/kickoff.md", "then spawn the", ("critic", "advocate")),
    ("skills/kickoff/SKILL.md", "Spawn `critic` and `advocate` in parallel", ("critic", "advocate")),
)


def model_line_after(lines, anchor):
    """The Model line closing the anchor's list item or paragraph, or None."""
    hits = [n for n, line in enumerate(lines) if anchor in line]
    assert len(hits) == 1, (anchor, hits)
    for line in lines[hits[0] + 1:]:
        if not line.strip() or ITEM_START.match(line):
            return None
        if line.lstrip().startswith("Model:"):
            return line.lstrip()
    return None


def test_model_map_routes_and_seed():
    """R11. Genuinely asserts: every spawn site of plan § 4's table closes its list item
    or paragraph with one Model line fullmatching the template and naming exactly the
    row's keys; the keys over all sites equal spec.MODEL_ROLES both ways; no file carries
    a stray or stacked Model line; docs/checks.md's models row states the fallback chain,
    `absent = the session model`, the refusal clause and every role; docs/gates.md names
    "models"; this repo's seeded map validates over vocabulary roles. Labeled: instruction
    TEXT — that a session reads the map and passes the model is R12 and the human's. Seen
    red against the untouched routes (eighteen sites, no Model line); breaks seen red: an
    anchor duplicated, the line indented as a `- ` item, a wrong key, a role added to
    MODEL_ROLES without a site, a stacked second line, a role missing from the docs row,
    the seed naming `judge`."""
    missing, wrong = [], []
    for rel, anchor, keys in MODEL_SITES:
        line = model_line_after(surface(rel).split("\n"), anchor)
        m = line and MODEL_LINE_RE.fullmatch(line)
        if not m:
            missing.append((rel, anchor, line))
        elif tuple(re.findall(r"`models\.([a-z-]+)", m.group(1))) != keys:
            wrong.append((rel, anchor, line))
    assert missing == [] and wrong == []
    assert {k for *_, keys in MODEL_SITES for k in keys} == set(spec.MODEL_ROLES)
    for rel in sorted({rel for rel, *_ in MODEL_SITES}):
        stray = [ln for ln in surface(rel).split("\n") if ln.lstrip().startswith("Model:")]
        assert len(stray) == sum(r == rel for r, *_ in MODEL_SITES), (rel, stray)

    row = next(ln for ln in surface("docs", "checks.md").split("\n")
               if ln.startswith("| `models` |"))
    for needle in ("`specialist.<slug>` → `specialist` → the session model",
                   "absent = the session model",
                   "a refused model is a stop naming the entry, never a retry without it"):
        assert needle in row, needle
    assert [r for r in spec.MODEL_ROLES if f"`{r}`" not in row] == []
    gates = next(ln for ln in surface("docs", "gates.md").split("\n")
                 if ln.startswith("| `wip_limit` |"))
    assert '`"models"`' in gates

    seed = json.loads(surface("product", "af.json"))["models"]
    assert spec.validate_model_map(seed) is None
    assert {k.split(".")[0] for k in seed} <= set(spec.MODEL_ROLES)
