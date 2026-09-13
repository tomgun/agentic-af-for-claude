"""F-019 R1-R4: docs/SECURITY_PRINCIPLES.md and its three wiring altitudes —
write-time (five lens lines inside the implementing skill's pinned spawn
template), review-time (the verifier's Security bullet), and calendar-time
(the dispatchable scan workflow). Every node is a labeled content
TRIPWIRE (the F-016/F-017 pattern): substring presence only — structural,
never prose-quality grading. Rule fidelity beyond the pins, whether an
implementer or verifier actually APPLIES a lens, and whether GitHub actually
FIRES the scan and the security-review skill resolves headlessly are
verifier + human + R5-checkpoint territory, not pytest's — existence is not
activation."""
import re
from pathlib import Path

REPO = Path(__file__).resolve().parents[1]
DOC = REPO / "docs" / "SECURITY_PRINCIPLES.md"

# The closed list of five — pinned exact heading text (plan, Design).
HEADINGS = (
    "## Trust-boundary validation",
    "## Secrets handling",
    "## Injection and OWASP awareness",
    "## Least privilege",
    "## Dependency risk",
)

# Pinned rule substrings from F-019's Notes — exactly as the plan enumerates
# (F-017 rC6 precedent: the enumerated list IS the spec — no pins added,
# none dropped), each scoped UNDER its own heading.
PINS = {
    "## Trust-boundary validation": (
        "entry point to use", "typed values inward"),
    "## Secrets handling": (
        "code, logs, error messages, or version control",
        "rotated, never quietly re-hidden"),
    "## Injection and OWASP awareness": (
        "parameterized queries", "context-aware escaping",
        "OWASP top ten by name"),
    "## Least privilege": ("minimum that works", "logged decision"),
    "## Dependency risk": ("pin versions", "lockfile diff"),
}


def ws(text):
    """Collapse whitespace so line-wrapped pins match; case preserved."""
    return re.sub(r"\s+", " ", text)


def sections(text):
    """Map each ## heading line to the body text before the next ## heading."""
    parts = re.split(r"^(## .+)$", text, flags=re.M)
    return {parts[i].strip(): parts[i + 1]
            for i in range(1, len(parts) - 1, 2)}


def test_doc_covers_five_concepts():
    # R1: the doc exists, is nonempty, stays inside the 6144-byte cap (five
    # concepts vs F-016's eight at 8192 and F-017's ten at 10240 — same
    # proportion; raising it is a logged deviation, never silent), carries
    # all five pinned headings, pairs each heading with its enumerated Notes
    # pins scoped per section, and states the closed-at-five rule.
    assert DOC.is_file()
    raw = DOC.read_text(encoding="utf-8")
    assert raw.strip()
    assert len(raw.encode("utf-8")) <= 6144, len(raw.encode("utf-8"))
    body = sections(raw)
    for heading in HEADINGS:
        assert heading in body, heading
        section = ws(body[heading])
        for pin in PINS[heading]:
            assert pin in section, (heading, pin)
    assert "CLOSED at five" in ws(raw)


def test_verifier_names_doc():
    # R2: the review-time altitude — agents/verifier.md names the doc in a
    # Security bullet inside its `Per requirement:` region, after the Code
    # quality bullet and before the docs-truthfulness paragraph
    # (index-ordered, the F-017 pattern), carrying the same
    # mismatch-vs-named-note contract. Honest label: pytest asserts the text
    # exists where pinned; that a real verifier applies it is /af:done +
    # human territory.
    v = ws((REPO / "agents" / "verifier.md").read_text(encoding="utf-8"))
    per_at = v.index("Per requirement:")
    quality_at = v.index(
        "check the implementation against docs/CODE_QUALITY.md")
    security_at = v.index(
        "check the implementation against docs/SECURITY_PRINCIPLES.md")
    then_at = v.index("Then: docs truthfulness")
    assert per_at < quality_at < security_at < then_at
    bullet = v[security_at:then_at]
    assert "cite any violated concept by name" in bullet
    assert "A violation that breaks the `must:` is a mismatch" in bullet
    assert "never silently dropped" in bullet


# The five pinned lens keywords for R3, in doc order (plan, Design — fixed
# at plan time so build improvises nothing).
KEYWORDS = ("Trust-boundary", "Secrets", "Injection", "Least privilege",
            "Dependency")

# Logged plan deviation (build preflight, 2026-09-07): the plan's pinned
# heading ended "for depth:", but F-017's shipped test
# (test_code_quality_doc.py) asserts EXACTLY ONE template line contains
# "for depth:" — shipped surfaces are never reworded to satisfy new text,
# so the new heading rewords instead, same meaning.
LENS_HEADING = ("Security lenses — apply while coding; for depth, "
                "each names docs/SECURITY_PRINCIPLES.md:")


def test_implementing_skill_carries_security_lines():
    # R3: the write-time altitude — the security lens block rides INSIDE the
    # pinned spawn-prompt template (extracted with the same regex
    # test_build_command.py uses: the activation path is what actually gets
    # SENT, not elsewhere in the file), after the code-quality block.
    # Exactly five lens lines by the pinned counting rule (plan, Design):
    # `- `-prefixed lines containing docs/SECURITY_PRINCIPLES.md — the
    # heading has no `- ` prefix and the code-quality lines carry a
    # different path, so neither inflates the count; the code-quality
    # block's own count stays untouched at ten. Honest label: pytest cannot
    # assert an implementer APPLIES a lens — F-017's still-open R4
    # checkpoint watches a real build loop for exactly that evidence.
    skill = (REPO / "skills" / "implementing" /
             "SKILL.md").read_text(encoding="utf-8")
    m = re.search(r"```\n(Implement one work unit of .*?)```", skill, re.S)
    assert m, "pinned spawn-prompt template missing from SKILL.md"
    t = m.group(1)
    assert LENS_HEADING in ws(t)
    heading_lines = [ln for ln in t.splitlines()
                     if "docs/SECURITY_PRINCIPLES.md:" in ln]
    assert len(heading_lines) == 1
    assert not heading_lines[0].lstrip().startswith("- ")
    lens = [ln for ln in t.splitlines() if ln.lstrip().startswith("- ")
            and "docs/SECURITY_PRINCIPLES.md" in ln]
    assert len(lens) == 5, lens
    for keyword, line in zip(KEYWORDS, lens):
        assert keyword in line, (keyword, line)
        assert "docs/SECURITY_PRINCIPLES.md" in line, keyword
    quality = [ln for ln in t.splitlines() if ln.lstrip().startswith("- ")
               and "docs/CODE_QUALITY.md" in ln]
    assert len(quality) == 10, quality


def test_scan_workflow_dispatchable():
    # R4: the calendar-time altitude — text assertions only on the workflow
    # YAML (no YAML parser dependency, the test_auto.py precedent), searched
    # with comment lines stripped so a needle surviving only inside a comment
    # cannot keep this green. Needles pin the dispatch trigger, the skill
    # invocation, the doc, the report path, its step-summary publish and the
    # red-when-absent exit, least-privilege permissions, the cost guardrails
    # that keep a FULL scan sustainable (rC6), and one representative
    # scanned-surface entry so the fixed list cannot quietly shrink (rC10).
    # Honest label, named tripwire: pytest asserts the workflow TEXT; that a
    # dispatch completes and the skill resolves headlessly is R5's job —
    # existence is not activation.
    raw = (REPO / ".github" / "workflows" /
           "security-scan.yml").read_text(encoding="utf-8")
    y = "\n".join(l for l in raw.splitlines() if not l.lstrip().startswith("#"))
    for needle in ("workflow_dispatch:", "/security-review",
                   "docs/SECURITY_PRINCIPLES.md", "scan-report.md",
                   "$GITHUB_STEP_SUMMARY", "exit 1", "contents: read",
                   ".claude-plugin/"):
        assert needle in y, needle
    # The must says "no cron": a schedule trigger here can only ever go red in
    # a repo that places no Claude credential in GitHub (F-019 Notes).
    for absent in ("schedule:", "cron:"):
        assert absent not in y, absent
    assert re.search(r"timeout-minutes:\s*\d+", y)
    assert re.search(r"--max-budget-usd\s+\d+", y)
    # The vendor pin is duplicated across two workflows by necessity
    # (GitHub workflows cannot share a boundary module) — this equality
    # check is the tripwire that makes the duplication drift-visible.
    auto = (REPO / ".github" / "workflows" /
            "auto.yml").read_text(encoding="utf-8")
    scan_pin = re.search(r"anthropics/claude-code-action@([0-9a-f]{40})", y)
    auto_pin = re.search(r"anthropics/claude-code-action@([0-9a-f]{40})",
                         auto)
    assert scan_pin, "claude-code-action SHA pin missing from security-scan.yml"
    assert auto_pin, "claude-code-action SHA pin missing from auto.yml"
    assert scan_pin.group(1) == auto_pin.group(1), (
        scan_pin.group(1), auto_pin.group(1))
