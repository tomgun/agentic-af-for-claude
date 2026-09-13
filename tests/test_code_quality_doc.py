"""F-017 R1-R3: docs/CODE_QUALITY.md and its two wiring altitudes. Every node
is a labeled content TRIPWIRE (the F-016 pattern): substring presence only —
structural, never prose-quality grading. Rule fidelity beyond the pins, and
whether an implementer or verifier actually APPLIES a lens, are verifier +
human + R4-checkpoint territory, not pytest's.

The wiring is Sketch B (plan, Design it twice): ten lens lines INSIDE the
implementing skill's pinned spawn template, the doc read ON DEMAND — never a
sixth context input; test_build_command.py's EXACTLY-five-inputs assertion
stays true and untouched. All three nodes land in one commit with the
surfaces they assert (`af check --all` runs every non-manual requirement test
of an in-progress feature — the F-016 re-plan lesson)."""
import re
from pathlib import Path

REPO = Path(__file__).resolve().parents[1]
DOC = REPO / "docs" / "CODE_QUALITY.md"

# The closed list of ten — pinned exact heading text (plan, Design).
HEADINGS = (
    "## Explicit dependencies",
    "## Functional core, imperative shell",
    "## One source of truth",
    "## Duplication over wrong abstraction",
    "## Illegal states unrepresentable",
    "## Fail fast and loud",
    "## Naming as compression",
    "## Module size vs. context window",
    "## Pull complexity downward",
    "## Define errors out of existence",
)

# Pinned rule substrings from F-017's Notes — exactly as the plan enumerates
# (rC6/rA5: the list IS the spec — no pins added, none dropped), each scoped
# UNDER its own heading. The Fail-fast and Define-errors entries carry the
# reconciliation pins in BOTH sections, so the doc can never present the two
# as independent rules (R1's explicit demand).
PINS = {
    "## Explicit dependencies": ("no globals", "clock as an argument"),
    "## Functional core, imperative shell": (
        "roughly fifteen lines",
        "could this test pass with a broken implementation",
        "break the implementation on purpose"),
    "## One source of truth": ("only code that ever existed",
                              "at the layer that owns it"),
    "## Duplication over wrong abstraction": ("third real occurrence",
                                              "two flags"),
    "## Illegal states unrepresentable": ("tagged unions",),
    "## Fail fast and loud": (
        "plausible wrong answer", "refuses to start",
        "after define-errors-out-of-existence has had its pass"),
    "## Naming as compression": ("without 'and'", "getUser", "why, not what"),
    "## Module size vs. context window": ("load and reason about in full",),
    "## Pull complexity downward": ("genuinely different abstraction",),
    "## Define errors out of existence": (
        "make the error case impossible",
        "design the error out of existence first"),
}


def ws(text):
    """Collapse whitespace so line-wrapped pins match; case preserved."""
    return re.sub(r"\s+", " ", text)


def sections(text):
    """Map each ## heading line to the body text before the next ## heading."""
    parts = re.split(r"^(## .+)$", text, flags=re.M)
    return {parts[i].strip(): parts[i + 1]
            for i in range(1, len(parts) - 1, 2)}


def test_doc_covers_ten_concepts():
    # R1: the doc exists, is nonempty, stays inside the 10240-byte cap (ten
    # concepts vs F-016's eight at 8192; raising it is a logged deviation,
    # never silent — plan rC8/rA4), carries all ten pinned headings, and
    # pairs each heading with its enumerated Notes pins, scoped per section.
    assert DOC.is_file()
    raw = DOC.read_text(encoding="utf-8")
    assert raw.strip()
    assert len(raw.encode("utf-8")) <= 10240, len(raw.encode("utf-8"))
    body = sections(raw)
    for heading in HEADINGS:
        assert heading in body, heading
        section = ws(body[heading])
        for pin in PINS[heading]:
            assert pin in section, (heading, pin)


def test_verifier_names_doc():
    # R2: the review-time altitude — agents/verifier.md names the doc inside
    # its `Per requirement:` region (index-ordered against the section
    # markers), with the pinned citation phrase and the mismatch-vs-named-note
    # distinction (plan A7: "never silently dropped" stays). Honest label:
    # pytest asserts the text exists where pinned; that a real verifier
    # applies it is R4 + human territory.
    v = ws((REPO / "agents" / "verifier.md").read_text(encoding="utf-8"))
    per_at = v.index("Per requirement:")
    bullet_at = v.index(
        "check the implementation against docs/CODE_QUALITY.md")
    then_at = v.index("Then: docs truthfulness")
    assert per_at < bullet_at < then_at
    assert "cite any violated concept by name" in v
    assert "A violation that breaks the `must:` is a mismatch" in v
    # 2026-09-13: theater-hunting is evidence-bearing — a mutation probe per
    # test node, named in the note, inside the Per requirement region.
    probe_at = v.index("run at least one mutation probe")
    assert per_at < probe_at < then_at
    assert "A probe that stays green is theater" in v
    assert "never silently dropped" in v


# The ten pinned lens keywords for R3, in doc order (plan, Design — fixed at
# plan time so build improvises nothing).
KEYWORDS = ("Explicit dependencies", "Functional core", "one source of truth",
            "wrong abstraction", "Illegal states", "Fail fast", "Naming",
            "Module size", "complexity downward", "errors out of existence")

# The five Notes-paired self-report habits, keyed by lens index (doc order:
# explicit-deps, functional-core, duplication, illegal-states, module-size).
HABITS = {
    0: "implicit dependency added",
    1: "conditional logic added to the shell",
    3: "fewer than three real call sites",
    4: "why the model could not prevent the state",
    7: "fragments of a file",
}

# Short forms pinned on a lens line beyond its keyword (2026-09-13: the
# code-comment rule rides the one-source-of-truth lens so every implementer
# spawn carries it; depth in the doc).
SHORT_FORMS = {1: "seen failing against", 2: "never change history"}

LENS_HEADING = ("Code-quality lenses — apply while coding; "
                "each names docs/CODE_QUALITY.md for depth:")


def test_implementing_skill_carries_instructions():
    # R3: the write-time altitude — the lens block rides INSIDE the pinned
    # spawn-prompt template (extracted with the same regex
    # test_build_command.py uses: the activation path is what actually gets
    # sent, not elsewhere in the file). Exactly ten lens lines, counted by
    # the pinned rule (plan rC5): lines with a `- ` prefix AND containing
    # docs/CODE_QUALITY.md — the heading line has no `- ` prefix, so it never
    # inflates the count. Honest label: pytest cannot assert an implementer
    # APPLIES a lens — that is R4's real-loop checkpoint.
    skill = (REPO / "skills" / "implementing" /
             "SKILL.md").read_text(encoding="utf-8")
    m = re.search(r"```\n(Implement one work unit of .*?)```", skill, re.S)
    assert m, "pinned spawn-prompt template missing from SKILL.md"
    t = m.group(1)
    assert LENS_HEADING in ws(t)
    heading_lines = [ln for ln in t.splitlines() if "for depth:" in ln]
    assert len(heading_lines) == 1
    assert not heading_lines[0].lstrip().startswith("- ")
    lens = [ln for ln in t.splitlines()
            if ln.lstrip().startswith("- ") and "docs/CODE_QUALITY.md" in ln]
    assert len(lens) == 10, lens
    for i, (keyword, line) in enumerate(zip(KEYWORDS, lens)):
        assert keyword in line, (keyword, line)
        assert "docs/CODE_QUALITY.md" in line, keyword
        if i in HABITS:
            assert HABITS[i] in line, (keyword, HABITS[i])
        if i in SHORT_FORMS:
            assert SHORT_FORMS[i] in line, (keyword, SHORT_FORMS[i])
