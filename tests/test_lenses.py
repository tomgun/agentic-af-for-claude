"""F-023 R1-R4: specialist lenses — project-owned lens docs under docs/lenses/,
the optional `lenses:` frontmatter field and its fail-closed resolution check,
the one parameterised specialist agent, and the four altitudes wired as
content. R2 exercises code (af_lib.spec / specgen / checks) in tmp_path
mini-repos and, on the real repo, library-level only. R1, R3 and R4 are
labeled content TRIPWIRES (the F-016/F-018 pattern): doc shape, frontmatter,
and substring presence — never prose-quality grading, never a claim that a
session obeys them. Whether a planner LOADS a lens doc, a specialist actually
REVIEWS through it, or a verifier CITES a lens concept is R5-checkpoint +
verifier + human territory — existence is never activation."""
import sys
from pathlib import Path

REPO = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(REPO))

from af_lib import checks, spec, specgen  # noqa: E402
from tests.test_checks import mini_repo, write  # noqa: E402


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

    # a path is not a basename: exact equality refuses separators and `..`
    write(root, "docs/lenses/x.md", "---\nlens: x\n---\n")
    write(root, "product/features/F-100-l.md",
          lens_feature("F-100", "in-progress", '["../x", "lenses/x"]'))
    fnds, _ = checks.run_checks(root, mode="fast")
    assert sum(f.check == "lenses" for f in fnds) == 2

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
