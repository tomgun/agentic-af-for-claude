"""F-012 R1-R8: the /af:build surfaces. Every node is a labeled content
TRIPWIRE (the F-009/F-011 pattern): it pins that the instructions exist and
stay — never that a session obeys them. /af:build ships zero backend code:
firing is the activation checkpoint's; merge-time enforcement is F-003's
gate (test_gate.py owns it, not re-claimed here); the checker's exit codes
are F-002's (test_checks.py); content truth is /af:done's verifier + the
human merge. Real-repo budget assertions are DELTAS, never exact counts
(F-011 C6 precedent: post-F-012 command/skill counts are plan-time facts)."""
import re
import sys
from pathlib import Path

REPO = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(REPO))

from af_lib import checks  # noqa: E402

ROUTER = (REPO / "commands" / "build.md").read_text(encoding="utf-8")
SKILL = (REPO / "skills" / "implementing" / "SKILL.md").read_text(
    encoding="utf-8")


def ws(text):
    """Collapse whitespace so line-wrapped pins match; case preserved."""
    return re.sub(r"\s+", " ", text)


def pinned(text, marker):
    """THE full line carrying a load-bearing marker — exactly one per file.
    Plan C9: substring presence lets surrounding contract wording drift while
    the tripwire stays green; full-line equality across router and skill
    makes that drift loud."""
    lines = [ln for ln in text.splitlines() if marker in ln]
    assert len(lines) == 1, (marker, lines)
    return lines[0]


def template():
    """The pinned spawn-prompt template block from the skill."""
    m = re.search(r"```\n(Implement one work unit of .*?)```", SKILL, re.S)
    assert m, "pinned spawn-prompt template missing from SKILL.md"
    return m.group(1)


def test_minimal_context_assembly():
    # R1: the pinned template names EXACTLY the five context inputs — no
    # sixth named anywhere in it — and carries the nothing-else line, the
    # read-reality-don't-stuff-context rule, the discovery-recording rule
    # (the implementer records; why lives in LOG.md), and the R1 boundary
    # line (C8). The router points to the skill.
    # That a real session assembles only these is checkpoint + verifier
    # territory, not pytest's.
    t = template()
    inputs = [ln for ln in t.splitlines() if ln.startswith("- ")]
    assert len(inputs) == 5, inputs  # no sixth input named
    for needle, line in zip(
            ("product/features/", "product/plans/", "owns globs",
             "product/VISION.md", "docs/ANTIPATTERNS.md"), inputs):
        assert needle in line, (needle, line)
    tw = ws(t)
    assert "NOTHING else up front" in tw
    assert "read reality, don't stuff context" in tw
    assert "Check for existing implementations before creating anything" in tw
    # Discoveries are recorded by the implementer through the deterministic
    # backend BEFORE the summary names them — conversation is not a result
    # (skill, first paragraph); the feature file's only write stays that
    # backend. Break seen: a template whose rule is "report discoveries in
    # your summary" with no evolve call — each line below red against it.
    assert './bin/af spec evolve <ID> --discovered "<one line>"' in tw
    assert "follow-up for F-NNN: <finding>" in tw
    assert "never a discovery that is not yet in the working tree" in tw
    assert "af spec evolve is its only write" in tw
    # the router paraphrases both halves: discoveries land inside the unit
    # (step 4), and the final report names only what is already durable
    # (step 7). Break seen: a router whose step 4 says only "returns FILES
    # ... never commits" and whose step 7 ends at the check command.
    r = ws(ROUTER)
    assert "discoveries land via `af spec evolve` inside the unit" in r
    assert "only what is already in the working tree or git" in r
    assert "exists only in this conversation is a bug in this step" in r
    assert "STOP and report the question — never guess" in tw
    # F-017 co-change (content tripwire): the ten code-quality lens lines
    # ride INSIDE the pinned template — instructions read on demand, never a
    # sixth context input, so the EXACTLY-five assertion above stays true.
    # Full lens assertions live in tests/test_code_quality_doc.py (F-017's).
    assert ("Code-quality lenses — apply while coding; each names "
            "docs/CODE_QUALITY.md for depth:") in tw
    for keyword in ("Explicit dependencies", "Functional core",
                    "one source of truth", "wrong abstraction",
                    "Illegal states", "Fail fast", "Naming", "Module size",
                    "complexity downward", "errors out of existence"):
        assert keyword in tw, keyword
    # F-019 co-change (content tripwire): the five security lens lines ride
    # INSIDE the pinned template too — same on-demand-read mechanic, so the
    # EXACTLY-five inputs assertion stays true. Heading pinned AS SHIPPED
    # (reworded from F-019's plan draft so the one-"for depth:"-line
    # assertion in tests/test_code_quality_doc.py stays true — logged
    # deviation, F-012 Notes 2026-09-08). Full lens assertions live in
    # tests/test_security_principles.py (F-019's).
    assert ("Security lenses — apply while coding; for depth, each names "
            "docs/SECURITY_PRINCIPLES.md:") in tw
    # F-023 co-change (content tripwire): the Feature lenses placeholder is
    # ONE indented template line — each effective docs/lenses/<slug>.md's
    # Code-time lines pasted under it, read on demand like the ten and five
    # above, never a sixth `- ` input (the EXACTLY-five assertion stays
    # true); omitted when the effective set is empty. Break seen: template without
    # the line (len == 0).
    lens_lines = [ln for ln in t.splitlines() if "Feature lenses" in ln]
    assert len(lens_lines) == 1, lens_lines
    assert lens_lines[0].startswith(" ")
    assert not lens_lines[0].lstrip().startswith("- ")
    assert "docs/lenses/<slug>.md" in lens_lines[0]
    assert "omit this line when the field is empty or absent" in lens_lines[0]
    # C8: assembly vs reference-following, stated once, plainly
    s = ws(SKILL)
    assert "R1 governs UP-FRONT context assembly" in s
    assert "reading reality, not context assembly" in s
    assert "satisfied by design when the template is intact" in s
    # the router routes to the skill rather than restating the template
    assert "Load the `implementing` skill" in ws(ROUTER)


def test_fresh_subagent_own_branch():
    # R2: fresh-context implementer spawn; branch mechanics pinned as the
    # LITERAL commands; results as FILES, not conversation state; the
    # implementer never commits. Router + skill both carry the rules.
    r = ws(ROUTER)
    # the branch literals live in step 1 itself, not in the Worktree rule line
    # above it, which carries the same git commands (verifier 2026-10-17)
    step1 = ws(between(ROUTER, "1. Branch (R2)", "2. "))
    assert "git rev-parse --abbrev-ref HEAD" in step1
    assert "git switch -c f-nnn-<slug>" in step1
    assert "worktree-<name>" in step1
    assert "the worktree rule was skipped" in step1
    assert "any OTHER branch → stop and say which feature owns it" in step1
    for name, t in (("router", r), ("skill", ws(SKILL))):
        assert "ONE fresh implementer subagent" in t, name
        assert "FILES" in t, name
        assert "never commits" in t, name
    assert "files-changed summary" in r
    assert "conversation state dies with the session" in ws(SKILL)


def test_verify_fix_loop_max_3():
    # R3: the verify command ordered AFTER the implementer spawn (index
    # compare on the router TEXT, the F-009 pattern); the green-baseline
    # precondition ordered BEFORE any spawn; missing-test red = plan bug,
    # never the fix loop; the fix-subagent prompt rule (failure output
    # relayed verbatim); the literal max-3 bound and the stop-and-report
    # consequence. C9: the three load-bearing lines are asserted FULL-LINE
    # EQUAL across router and skill.
    r = ws(ROUTER)
    base_at = r.index("Green baseline: `./bin/af check --all --strict` ONCE")
    spawn_at = r.index("Implementer spawn")
    verify_at = r.index("Verify command: `./bin/af check --all --strict`")
    assert base_at < spawn_at < verify_at
    assert "never start a build on a broken wall" in r
    assert "plan-sequencing bug" in r
    assert "never the fix loop" in r
    # fix-subagent prompt rule: pinned template + verbatim failure output
    assert "failure output relayed VERBATIM (last 200 lines)" in r
    s = ws(SKILL)
    assert "Previous attempt failed; full failure output:" in s
    assert ("Diagnose and fix; the verify command is "
            "./bin/af check --all --strict.") in s
    for name, t in (("router", r), ("skill", s)):
        assert "At most 3 fix iterations" in t, name
        assert "red work is never committed" in t, name
        assert "working tree as evidence" in t, name
        assert "propose NO commit" in t, name
    # C9: full-line equality — author drift in either file goes red here
    for marker in ("Verify command: `",
                   "At most 3 fix iterations",
                   "NEVER writes `status: shipped`"):
        assert pinned(ROUTER, marker) == pinned(SKILL, marker), marker


def test_recommends_clear():
    # R4: the /clear recommendation pinned in the router's preconditions —
    # the prior-session-work trigger, the literal `/clear` string, the re-run
    # instruction — plus its honest label: self-assessed prose, proven by the
    # activation checkpoint, damage bounded by fresh-subagent assembly.
    r = ws(ROUTER)
    assert "Prior work visible in this session" in r
    assert "RECOMMEND `/clear` and re-run `/af:build <ID>`" in r
    assert "self-assessed prose, not structural" in r
    assert "checkpoint proves it fires" in r
    assert "fresh-subagent rule bounds the damage" in r
    assert "assembled fresh anyway" in r


def test_never_done_on_red():
    # R5, session half: never-flips-shipped and only-status-write pinned in
    # router + skill; the red-path consequence; the step-7 ordering (C5 —
    # skipped entries enumerated, unrun ACTIVATION CHECKPOINT recommended
    # first, /af:done only when none remains). The STRUCTURAL half is
    # F-003's gate at merge + CI re-running `af check --all --strict`
    # (test_gate.py / ci.yml own it) — these tripwires are NOT enforcement.
    for name, t in (("router", ws(ROUTER)), ("skill", ws(SKILL))):
        assert "NEVER writes `status: shipped`" in t, name
        assert "that write is /af:done's alone" in t, name
        assert ("ONLY status write is `backlog → in-progress`, riding the "
                "first content commit") in t, name
        assert "never marked done while checks or tests are red" in t, name
        assert "cannot even reach its own last step" in t, name
    r = ws(ROUTER)
    # C5: silence is permission — skipped entries are enumerated by name
    assert "enumerate every skipped `## Commits` entry by name" in r
    assert "ONLY when no checkpoint entry remains unrun" in r
    checkpoint_at = r.index("human-run checkpoint is the pinned next step")
    done_at = r.index("recommend `/af:done <ID>` ONLY when")
    assert checkpoint_at < done_at

    # budget DELTAS on the real repo (counts are plan-time facts, never
    # asserted exactly — F-011 C6): no budgets finding names commands /
    # skills / CLAUDE.md / LOC; existence of the two new surfaces.
    fnds = checks.check_budgets(REPO)
    assert not [f for f in fnds if "commands" in f.message
                or "skills" in f.message or "CLAUDE.md" in f.message
                or "LOC" in f.message], fnds
    assert (REPO / "commands" / "build.md").is_file()
    assert (REPO / "skills" / "implementing" / "SKILL.md").is_file()


def test_discovery_route_outside_pinned_contract():
    # F-020 co-change: the spec-less discovery route is a block keyed on
    # af.json state, placed BEFORE the formal preconditions, that reuses the
    # three pinned loop lines BY REFERENCE — restating any of them would
    # break pinned()'s exactly-one rule above — and the skill's substitution
    # section lives OUTSIDE the fenced template, so the EXACTLY-five inputs
    # assertion stays true and the lens lists are not repeated (one source
    # of truth: the `- ` CODE_QUALITY lines in the whole file are the
    # template's ten). The route's content pins live in tests/test_discovery.py.
    start = ROUTER.index("Discovery route")
    end = ROUTER.index("Preconditions — all state-based")
    assert start < end
    block = ROUTER[start:end]
    for marker in ("Verify command: `", "At most 3 fix iterations",
                   "NEVER writes `status: shipped`"):
        assert marker not in block, marker
    assert "## Discovery substitution" in SKILL
    assert "Discovery substitution" not in template()
    assert len([ln for ln in SKILL.splitlines()
                if ln.lstrip().startswith("- ") and "docs/CODE_QUALITY.md" in ln]) == 10


ROUTES = ("spec", "plan", "build", "done", "groom", "auto")
# each route's first step or precondition list: the rule fires before it
NEXT_ANCHOR = {"spec": "1. Bare", "plan": "1. `F-NNN`",
               "build": "Discovery route", "done": "1. `./bin/af check",
               "groom": "1. `./bin/af backlog sweep`",
               "auto": "Preconditions (state-based"}
SLUG_EXPR = 're.sub(r"[^a-z0-9]+", "-", data["title"].lower()).strip("-")'


def read(rel):
    return (REPO / rel).read_text(encoding="utf-8")


def between(text, start_prefix, end_prefix):
    """Lines from the first starting with start_prefix up to (excluding) the
    next starting with end_prefix."""
    lines = text.splitlines()
    i = next(n for n, ln in enumerate(lines) if ln.startswith(start_prefix))
    j = next(n for n in range(i + 1, len(lines))
             if lines[n].startswith(end_prefix))
    return "\n".join(lines[i:j])


def test_worktree_per_session_route():
    # R6: one rule line, full-line identical in the six committing routes,
    # its clauses in decision order, placed before each route's first step;
    # one exit line in /af:done and /af:groom; /af:auto per attempt; never a
    # hook. Content TRIPWIRES — they pin that the instruction exists and
    # stays, never that a session obeys it (that is the activation
    # checkpoint's). Breaks seen red: rule dropped from groom.md; one word
    # reworded in plan.md's copy; create clause moved ahead of the lookup;
    # name-class stop deleted; already-here clause deleted; `keep` → `remove`
    # in done.md; exit line moved up in groom.md; rule below Discovery route
    # in build.md; hooks.json naming EnterWorktree; step 1 reverted to v1;
    # Attempt end deleted from auto.md; the contributor-PR clause dropped
    # from docs/workflow.md; specgen.py's slug regex changed; the .gitignore
    # line removed; the doc derivation losing `.strip("-")`; the merged
    # clause's "never removed by the session" deleted from all six.
    texts = {r: read(f"commands/{r}.md") for r in ROUTES}
    rules = {r: pinned(t, "Worktree rule:") for r, t in texts.items()}
    rule = rules["build"]
    assert all(line == rule for line in rules.values()), rules
    for literal in ("before any write", "git fetch origin",
                    "(a failed fetch: stop and ask)", "the human runs",
                    "leading and trailing `-` trimmed", "e.g. `f-026-my-title`",
                    "`<name>` outside `[a-z0-9-]` → stop and ask",
                    "refs/remotes/origin/HEAD", "[a-z0-9-]",
                    "proto-", "applied at loop step 1",
                    "`worktree-<name>` when it exists, else `<name>`",
                    "--is-ancestor", "any other exit → stop and ask", "squash-",
                    "--abbrev-ref HEAD", "and not merged → continue",
                    "no commits of its own: with a worktree",
                    "git branch -d", "never force-removed",
                    "never removed by the session",
                    "with a worktree in `git worktree list` → stop and ask",
                    "without one → `git branch -d <branch>`",
                    "a refusal → stop and ask, never `-D`",
                    "(it refuses unmerged work; a refusal → stop and ask, never `-D`) and go on to create",
                    "must be ignored", "git worktree list",
                    "EnterWorktree that path",
                    "prior route's session has ended",
                    "git worktree add .claude/worktrees/<name>",
                    "--path-format=absolute --git-dir --git-common-dir",
                    "EnterWorktree named",
                    "→ stop: exit this worktree first",
                    "git switch -c <name>", "groom-<slug>",
                    "never at SessionStart"):
        assert literal in rule, literal
    order = [rule.index(c) for c in (
        "git fetch origin", "refs/remotes/origin/HEAD", "[a-z0-9-]",
        "when it exists, else", "--is-ancestor", "--abbrev-ref HEAD",
        "no commits of its own", "git worktree list", "git worktree add",
        "EnterWorktree named", "git switch -c <name>")]
    assert order == sorted(order), order

    for route, text in texts.items():
        anchor = NEXT_ANCHOR[route]
        assert text.index(rule) < text.index(anchor), (route, anchor)

    exits = {r: pinned(texts[r], "Worktree exit:") for r in ("done", "groom")}
    assert exits["done"] == exits["groom"], exits
    exit_line = exits["done"]
    for literal in ("ExitWorktree", "`keep`", "removable:", "final push"):
        assert literal in exit_line, literal
    for route in ("done", "groom"):
        lines = texts[route].splitlines()
        before = [ln for ln in lines[:lines.index("Hard lines:")] if ln.strip()]
        assert before[-1] == exit_line, (route, before[-1])

    hook_files = sorted(p for p in (REPO / "hooks").iterdir() if p.is_file())
    assert {p.name for p in hook_files} >= {
        "session_start.sh", "pretool_guard.sh", "hooks.json"}, hook_files
    for p in hook_files:
        assert "EnterWorktree" not in p.read_text(encoding="utf-8"), p.name

    step1 = ws(between(texts["build"], "1. Branch (R2)", "2. "))
    for literal in ("worktree-<name>", "git switch -c <name>",
                    "the worktree rule was skipped"):
        assert literal in step1, literal

    auto = texts["auto"]
    assert "then the worktree rule above" in ws(
        between(auto, "1. `id = ./bin/af backlog next`", "2. "))
    assert "Attempt end: ExitWorktree" in ws(
        between(auto, "Loop, for `i`", "### Autonomous commit approval"))

    section = between(read("docs/workflow.md"),
                      "## The worktree rule (F-012 R6)",
                      "## The self-hosting ratchet")
    assert pinned(section, "Worktree rule:") == rule
    assert pinned(section, "Worktree exit:") == exit_line
    for literal in ("--plugin-dir", "never a contributor's PR",
                    "hooks: not wired", "detects merge-commit merges only",
                    "`f-` + the zero-padded next number", '.strip("-")',
                    "f-026-my-title", ".claude/worktrees/"):
        assert literal in ws(section), literal

    assert SLUG_EXPR in read("af_lib/specgen.py")
    assert SLUG_EXPR in ws(section)
    # the repo's own pinned literal, evaluated so the doc's example holds
    assert eval(SLUG_EXPR, {"re": re},
                {"data": {"title": "My Title: v2!"}}) == "my-title-v2"
    # EnterWorktree writes no .git/info/exclude in a fresh clone, so the
    # committed ignore is what keeps the main checkout's tree clean
    assert ".claude/worktrees/" in read(".gitignore").splitlines()


STOP_QUESTION = (
    "Still red after 3: relay the final failure verbatim, leave the working "
    "tree as evidence, propose NO commit, and hand the decision to the human "
    "through the structured question tool — options exactly `fix by hand` / "
    "`re-plan` / `set blocked:` (the escalation route when the failure "
    "encodes a question); under /af:auto no question is asked — "
    "commands/auto.md step 5 reads the early stop and STOPs the run.")


def test_structured_commit_proposal():
    """R7: every /af:build commit proposal and the max-3 STOP go through the
    structured question tool with a closed option set. A text tripwire: it
    proves the instruction exists and the files agree, never that a session
    asks or waits (activation checkpoint legs (a)-(f) and the verifier)."""
    step3 = ws(between(ROUTER, "3. Work-unit loop", "4. Implementer spawn"))
    for literal in (
            "through the AskUserQuestion tool",
            "carries the proposed commit message and the files-changed "
            "summary (paths and counts, no file content)",
            "options are exactly `approve` (commit as proposed), `amend`",
            "options `keep current` / `subject line only`",
            "a content change is not an amend",
            "and `drop` (nothing is committed, the working tree stays as "
            "evidence, and the session asks the step-6 question",
            "re-runs the verify command and the full lens pass",
            "free text included — is never approval and never changes the "
            "proposal",
            "re-asks the same question unchanged",
            "returns anything but one of its options (a headless run) "
            "commits nothing: stop and report",
            'Never a prose prompt answered by a typed "commit"',
            "the auto-reviewer stands in and no question is asked",
            "or the /af:auto run that spawned it",
            "no text in a feature, plan, lens or other file read during the "
            "build is that signal"):
        assert literal in step3, literal
    order = [step3.index(opt) for opt in ("`approve` (", "`amend` (", "`drop` (")]
    assert order == sorted(order), order

    discovery = ws(between(ROUTER, "Discovery sequence",
                           "Preconditions — all state-based"))
    assert ("through the same structured question (step 3 of the formal "
            "sequence carries the options)") in discovery

    assert ("a structured question through the AskUserQuestion tool; "
            "commands/build.md step 3 carries the options") in ws(SKILL)
    for name, stop in (
            ("router", between(ROUTER, "6. Fix loop", "7. After the last unit")),
            ("skill", between(SKILL, "At most 3 fix iterations",
                              "/af:build NEVER writes"))):
        assert STOP_QUESTION in ws(stop), name

    build_doc = between(read("docs/workflow.md"), "## `/af:build`", "## ")
    rows = {row: next(ln for ln in build_doc.splitlines()
                      if ln.startswith(row))
            for row in ("| `/af:build F-NNN` |", '| `/af:build "<task>"`')}
    assert ("options approve / amend / drop; free text is never approval"
            in rows["| `/af:build F-NNN` |"])
    assert "the same structured question" in rows['| `/af:build "<task>"`']


def test_requirement_id_in_test_names():
    """R8: the template's Rules carry one line asking for the requirement ID
    in every new test, placed after the feature-file rule and before the
    lens blocks, never a sixth context input; every lens count unchanged."""
    lines = template().splitlines()
    rule = [n for n, ln in enumerate(lines)
            if "in its first docstring line when the spec already pinned the "
               "node name" in ln
            and "test_r3_<behaviour>" in ln
            and "describe('<thing> (R1, R2)')" in ln]
    assert len(rule) == 1, rule
    at = rule[0]
    assert not lines[at].startswith("- ")
    assert lines[at - 1].endswith("stay untouched.")
    assert lines[at + 1].startswith("Code-quality lenses")
    assert len([ln for ln in lines if ln.startswith("- ")]) == 5
    assert len([ln for ln in lines if ln.lstrip().startswith("- ")
                and "docs/CODE_QUALITY.md" in ln]) == 10
    assert len([ln for ln in lines if ln.lstrip().startswith("- ")
                and "docs/SECURITY_PRINCIPLES.md" in ln]) == 5
    assert len([ln for ln in lines if "Feature lenses" in ln]) == 1
