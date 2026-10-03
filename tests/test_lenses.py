"""F-023 R1-R4, R6: specialist lenses — project-owned lens docs under
docs/lenses/, the optional `lenses:` frontmatter field and its fail-closed
resolution check, the one parameterised specialist agent, the four altitudes
wired as content, and the simplicity / code-quality split. R2 exercises code
(af_lib.spec / specgen / checks) in tmp_path mini-repos and, on the real repo,
library-level only. R1, R3, R4 and R6 are labeled content TRIPWIRES (the
F-016/F-018 pattern): doc shape, frontmatter, and substring presence — never
prose-quality grading, never a claim that a session obeys them. Whether a
planner LOADS a lens doc, a specialist actually REVIEWS through it, or a
verifier CITES a lens concept is R5-checkpoint + verifier + human territory —
existence is never activation. lens_shape's own rules are pinned RED against
scratch docs in test_lens_shape_refuses_off_shape, so a rule no committed doc
exercises yet still has a failing witness."""
import re
import sys
from pathlib import Path

REPO = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(REPO))

from af_lib import checks, spec, specgen  # noqa: E402
from tests.test_checks import mini_repo, write  # noqa: E402


LENS_DIR = REPO / "docs" / "lenses"
# R1's seed list grows with every starter commit until it is the catalog's 14
# slugs, exact basenames; the four `none` slugs are the anti-mirror rule (their
# code-time lines already ride every implementer spawn), applied directory-wide
# so a JIT doc obeys it too
LENS_SEEDS = ("simplicity", "code-quality", "ux-usability", "resilience", "testing",
              "security", "performance", "type-safety")
CATALOG = LENS_SEEDS + ("architecture", "product-value", "data", "observability",
                        "api-compat", "privacy")
NO_CODE_TIME = ("simplicity", "architecture", "product-value", "security")
# the rule: a lens with no Code-time lines points at a depth doc instead, plus
# code-quality, which points by design — the seeded members of that set today
DEPTH_REQUIRED = tuple(s for s in NO_CODE_TIME if s in LENS_SEEDS) + ("code-quality",)
# the catalog's `default` column; F-023 Commit 3 swaps this literal for checks.DEFAULT_LENSES
DEFAULT_LENSES = ("simplicity", "code-quality", "resilience", "security",
                  "performance", "type-safety", "testing")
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
    """R1. Genuinely asserts: the seeds exist; EVERY docs/lenses/*.md is on
    Design §1's shape (a JIT doc fails from the moment it lands); the catalog
    carries all 14 slugs with `none` for exactly the four pinned and `yes`
    in the `default` column for exactly the seven defaults; the "quality is
    simplicity's territory" sentence is gone. Cannot assert: question
    quality or currency (human PR review), or that a planner loads a doc
    (R5). Breaks seen red against lens_shape: a ## Code-time section on
    simplicity; two code-time lines; a code-time line without its pointer;
    Depth: after Self-report:; a second Self-report:; an intent: off the
    catalog row; a stray `### ` heading; a fourth `## ` heading; Depth:
    dropped from code-quality or from security — and, pinned for good against scratch docs
    in test_lens_shape_refuses_off_shape, the rules no committed doc
    exercises yet."""
    catalog = lens_catalog()
    assert set(CATALOG) <= set(catalog), sorted(set(CATALOG) - set(catalog))
    assert {s for s, (_, c, _) in catalog.items() if c == "none"} == set(NO_CODE_TIME)
    assert {s for s, (_, _, d) in catalog.items() if d == "yes"} == set(DEFAULT_LENSES)
    assert "Not a lens" not in surface("docs", "spec-format.md")
    for slug in LENS_SEEDS:
        assert (LENS_DIR / f"{slug}.md").is_file(), slug
    for doc in sorted(LENS_DIR.glob("*.md")):
        assert lens_shape(doc, catalog) == [], doc.name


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


def lens_feature(fid, status, lenses):
    # inline frontmatter: F-002's feature() helper has no lenses parameter
    # and is not this feature's to widen
    return (f"---\nid: {fid}\ntitle: lens feature\nstatus: {status}\n"
            f"lenses: {lenses}\nowns:\n  code: [src/x.py]\n  tests: []\n"
            "  docs: []\nrequirements:\n  - id: R1\n    must: \"x\"\n"
            "    test: \"true\"\n---\n## Why\nbody\n")


def test_lenses_field_resolves_fail_closed(tmp_path):
    """R2. Breaks seen red: `check_lenses` line missing from run_checks (the
    doc-less repo stays green); validate's optional-list tuple without
    `lenses` (the string value passes schema); `_render`'s key tuple without
    `lenses` (round-trip drops the field)."""
    root = mini_repo(tmp_path / "r", {
        "src/x.py": "x = 1\n",
        "docs/lenses/x.md": "---\nlens: x\n---\n",
        "product/features/F-100-l.md": lens_feature("F-100", "in-progress", "[x]")})
    fnds, _ = checks.run_checks(root, mode="fast")
    assert not any(f.check == "lenses" for f in fnds), fnds

    # the doc gone: exactly one lenses finding naming id, slug and expected path
    (root / "docs" / "lenses" / "x.md").unlink()
    fnds, _ = checks.run_checks(root, mode="fast")
    lens = [f for f in fnds if f.check == "lenses"]
    assert len(lens) == 1 and lens[0].path.endswith("F-100-l.md")
    assert "F-100" in lens[0].message and "'x'" in lens[0].message
    assert "docs/lenses/x.md" in lens[0].message

    # a non-list value is a schema finding naming the field, at every status
    write(root, "product/features/F-100-l.md", lens_feature("F-100", "backlog", '"x"'))
    fnds, _ = checks.run_checks(root, mode="fast")
    assert any(f.check == "schema" and f.message.startswith("lenses:") for f in fnds)

    # backlog is exempt from resolution: /af:plan's JIT pass seeds the doc
    write(root, "product/features/F-100-l.md", lens_feature("F-100", "backlog", "[x]"))
    fnds, _ = checks.run_checks(root, mode="fast")
    assert not any(f.check in ("lenses", "schema") for f in fnds), fnds

    # a path is not a basename: exact equality refuses separators and `..` —
    # a doc sits where each traversal would land, so only the guard refuses it
    write(root, "docs/lenses/x.md", "---\nlens: x\n---\n")
    write(root, "docs/x.md", "---\nlens: x\n---\n")
    write(root, "docs/lenses/lenses/x.md", "---\nlens: x\n---\n")
    write(root, "product/features/F-100-l.md",
          lens_feature("F-100", "in-progress", '["../x", "lenses/x"]'))
    fnds, _ = checks.run_checks(root, mode="fast")
    assert sum(f.check == "lenses" for f in fnds) == 2
    for f in (f for f in fnds if f.check == "lenses"):  # truthful: the doc exists, the slug is wrong
        assert "is not a basename" in f.message and "has no docs/lenses" not in f.message, f.message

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
    note rides the mutation-probe bullet; the auto-reviewer resolves lens
    docs itself; ARCHITECTURE_PRINCIPLES names the second gated exception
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
                "never silently dropped", "A named lens with no doc"):
        assert pin in bullet, pin
    probe_at = v.index("run at least one mutation probe")
    assert per_at < probe_at < v.index("untested essentials:") < then_at
    assert "never a verdict input" in v
    assert "untested essentials: none" in v  # the pinned example block

    a = ws(agent("auto-reviewer"))
    hunt = a[a.index("Hunt for:"):a.index("Never re-run")]
    assert "`lenses:` entry" in hunt and "`docs/lenses/<slug>.md` yourself" in hunt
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
    the self-report, seats specialists in the same parallel message, names
    >3 lenses a tradeoff, exempts lens docs from staleness and keeps F-022's
    accepting-set literal; the retired `--panel` literal is gone from every
    router, skill and doc surface; the implementing template carries ONE
    indented Feature lenses line while its pinned counts hold (five inputs,
    ten code-quality lines, five security lines, one for-depth heading); the
    `Lens review:` line is full-line identical in router and skill, with the
    fix iteration, full re-spawn, human decision, trailer, override grammar,
    best-effort label and amended flip wording present; the completing skill
    places the specialist diff panel before the verifier and the done router
    names it; /af:auto's stop and the lens review share ONE bullet; the
    spec-writing skill asks the lens question, recommends `testing` and
    carries `lenses` in its JSON handoff; the three workflow rows name the
    step. Cannot assert: any of it fires (R5). Breaks seen red: the
    completing skill and done router without the panel (unit-6 baseline);
    `--panel` re-inserted into docs/workflow.md; the auto bullet's
    `STOP THE RUN` moved to the next paragraph; the Feature lenses line
    re-indented to column 0 as a `- ` input; `"lenses"` dropped from the
    spec-writing JSON block."""
    from tests.test_build_command import ROUTER, SKILL, pinned, template

    p = ws(surface("skills", "planning", "SKILL.md"))
    for pin in ("`docs/lenses/<slug>.md`", "### Lens self-report",
                "one `specialist`", "SAME parallel message",
                "More than three matched lenses", "`r<N>-<slug>-k`",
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
    for pin in ("one fix iteration", "re-spawn ALL matched specialists",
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
    assert "**Lenses**" in s and "recommend `testing`" in s and "`owns.tests` is non-empty" in s
    handoff = re.search(r"```json\n(.*?)```", raw, re.S).group(1)
    assert '"lenses"' in handoff

    rows = {ln.split(" | ")[0]: ln for ln in surface("docs", "workflow.md").splitlines()
            if ln.startswith("| `/af:")}
    assert "lenses" in rows['| `/af:spec` or `/af:spec "an idea"`']
    assert "Lens-Review:" in rows["| `/af:build F-NNN`"]
    assert "`specialist`" in rows["| `/af:done F-NNN`"]
