from pathlib import Path

from af_lib.spec import (
    Feature,
    ParseError,
    find_duplicate_ids,
    load_features,
    parse_frontmatter,
    validate,
)

ROOT = Path(__file__).resolve().parents[1]

VALID = """\
---
id: {fid}
title: {title}
status: backlog
owns:
  code: []
  tests: []
  docs: []
requirements:
  - id: R1
    must: "does the thing"
    test: "true"
---
## Why
"""


def write_feature(root, name, content):
    d = root / "product" / "features"
    d.mkdir(parents=True, exist_ok=True)
    (d / name).write_text(content, encoding="utf-8")


def load_one(root):
    features, errors = load_features(root)
    assert errors == []
    assert len(features) == 1
    return features[0]


def test_schema_validation(tmp_path):
    # R1: the format validates against the repo's own spec files
    features, errors = load_features(ROOT)
    assert errors == []
    assert len(features) >= 1
    for f in features:
        assert validate(f) == [], f"{f.path}: {validate(f)}"

    # missing required field (title) -> error naming the field
    r1 = tmp_path / "missing-title"
    write_feature(r1, "F-101-x.md", VALID.format(fid="F-101", title="ok")
                  .replace("title: ok\n", ""))
    errs = validate(load_one(r1))
    assert any(e.startswith("title:") for e in errs)

    # bad status enum -> error naming the field
    r2 = tmp_path / "bad-status"
    write_feature(r2, "F-102-x.md", VALID.format(fid="F-102", title="ok")
                  .replace("status: backlog", "status: done"))
    errs = validate(load_one(r2))
    assert any(e.startswith("status:") for e in errs)

    # requirement lacking both test and manual -> error naming the entry
    r3 = tmp_path / "no-test"
    write_feature(r3, "F-103-x.md", VALID.format(fid="F-103", title="ok")
                  .replace('    test: "true"\n', ""))
    errs = validate(load_one(r3))
    assert any(e.startswith("requirements[0]") and "manual" in e for e in errs)

    # manual: true is a valid alternative to test
    r4 = tmp_path / "manual"
    write_feature(r4, "F-104-x.md", VALID.format(fid="F-104", title="ok")
                  .replace('    test: "true"', "    manual: true"))
    assert validate(load_one(r4)) == []

    # missing owns key -> error naming the key
    r5 = tmp_path / "no-owns-docs"
    write_feature(r5, "F-105-x.md", VALID.format(fid="F-105", title="ok")
                  .replace("  docs: []\n", ""))
    errs = validate(load_one(r5))
    assert any(e.startswith("owns.docs:") for e in errs)

    # requirement missing must -> error naming the field
    r6 = tmp_path / "no-must"
    write_feature(r6, "F-106-x.md", VALID.format(fid="F-106", title="ok")
                  .replace('    must: "does the thing"\n', ""))
    errs = validate(load_one(r6))
    assert any(e.startswith("requirements[0].must:") for e in errs)

    # missing requirements key entirely -> error naming the field
    r7 = tmp_path / "no-reqs"
    content = VALID.format(fid="F-107", title="ok")
    content = content[: content.index("requirements:")] + "---\n## Why\n"
    write_feature(r7, "F-107-x.md", content)
    errs = validate(load_one(r7))
    assert any(e.startswith("requirements:") for e in errs)

    # bad id -> error naming the field
    f = Feature(id="F-1", title="x", status="backlog",
                owns={"code": [], "tests": [], "docs": []},
                requirements=[{"id": "R1", "must": "x", "manual": True}])
    assert any(e.startswith("id:") for e in validate(f))

    # lenses: optional list of strings — a bare string names the field (F-023)
    f = Feature(id="F-108", title="x", status="backlog", lenses="testing",
                owns={"code": [], "tests": [], "docs": []},
                requirements=[{"id": "R1", "must": "x", "manual": True}])
    assert any(e.startswith("lenses:") for e in validate(f))


def test_duplicate_id(tmp_path):
    write_feature(tmp_path, "F-100-a.md", VALID.format(fid="F-100", title="first"))
    write_feature(tmp_path, "F-100-b.md", VALID.format(fid="F-100", title="second"))
    features, errors = load_features(tmp_path)
    assert errors == []
    dupes = find_duplicate_ids(features)
    assert len(dupes) == 1
    assert "F-100" in dupes[0]
    assert "F-100-a.md" in dupes[0] and "F-100-b.md" in dupes[0]

    # unique ids -> no errors
    assert find_duplicate_ids([features[0]]) == []


def test_nfr_same_format(tmp_path):
    write_feature(tmp_path, "NFR-001-perf.md",
                  VALID.format(fid="NFR-001", title="Performance budget"))
    f = load_one(tmp_path)
    assert f.id == "NFR-001"
    assert f.status == "backlog"
    assert validate(f) == []


def test_corrupt_frontmatter(tmp_path):
    write_feature(tmp_path, "F-110-good.md", VALID.format(fid="F-110", title="good"))
    write_feature(tmp_path, "F-111-anchor.md",
                  "---\nid: &anchor F-111\ntitle: bad\n---\n")
    write_feature(tmp_path, "F-112-indent.md",
                  "---\nid: F-112\n      title: bad indent\nstatus: backlog\n---\n")
    write_feature(tmp_path, "F-113-unterminated.md",
                  "---\nid: F-113\ntitle: never closed\n")

    features, errors = load_features(tmp_path)
    # valid file survives, nothing raises
    assert [f.id for f in features] == ["F-110"]
    assert validate(features[0]) == []
    # each broken file reported with its path and a line number
    assert len(errors) == 3
    bad = {Path(e.path).name: e.message for e in errors}
    assert set(bad) == {"F-111-anchor.md", "F-112-indent.md", "F-113-unterminated.md"}
    for msg in bad.values():
        assert msg.startswith("line ")
    assert "anchor" in bad["F-111-anchor.md"]
    assert "indentation" in bad["F-112-indent.md"]
    assert "unterminated frontmatter" in bad["F-113-unterminated.md"]

    # parse_frontmatter returns errors as data, never raises
    data, err = parse_frontmatter("no frontmatter at all\n")
    assert data is None and err.startswith("line 1:")
    data, err = parse_frontmatter("---\nx: |\n  block\n---\n")
    assert data is None and "multiline" in err
    data, err = parse_frontmatter("---\nx: {a: b}\n---\n")
    assert data is None and "flow mapping" in err

    # comment stripping: quotes open only at value starts; apostrophes in prose are text
    data, err = parse_frontmatter("---\ntitle: it's fine # note\n---\n")
    assert err is None and data["title"] == "it's fine"
    data, err = parse_frontmatter('---\ntitle: 6" nails # note\n---\n')
    assert err is None and data["title"] == '6" nails'
    data, err = parse_frontmatter('---\nt: "keep # this" # not this\n---\n')
    assert err is None and data["t"] == "keep # this"

    # mis-indented block list under a key -> loud error, never a silent string
    data, err = parse_frontmatter("---\nowns: - af_lib/\n---\n")
    assert data is None and "sequence entry" in err
    data, err = parse_frontmatter("---\nx: -\n---\n")
    assert data is None and "sequence entry" in err

    # inline lists: empty items and nesting are loud errors; trailing comma is fine
    data, err = parse_frontmatter("---\nx: [a,,b]\n---\n")
    assert data is None and "empty item" in err
    data, err = parse_frontmatter("---\nx: [[a, b], c]\n---\n")
    assert data is None and "nested inline" in err
    data, err = parse_frontmatter("---\nx: [a, b,]\n---\n")
    assert err is None and data["x"] == ["a", "b"]
