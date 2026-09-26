"""F-013 R1-R4: the /af:auto local-mode and CI-mode surfaces. Every node is
a labeled content TRIPWIRE (the F-009/F-012 pattern): it pins that the
instructions exist and stay — never that a session or a CI run obeys them.
/af:auto ships no new backend module; firing is the ACTIVATION CHECKPOINT's
job (scenarios (i)-(iv)), content truth is the auto-reviewer's + the human
merge review. R1/R2 cover `commands/auto.md` + `agents/auto-reviewer.md`;
R3/R4 cover `.github/workflows/auto.yml` and extend the never-merges grep
to that third file now that it exists."""
import re
import sys
from pathlib import Path

REPO = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(REPO))

from af_lib import checks  # noqa: E402

ROUTER = (REPO / "commands" / "auto.md").read_text(encoding="utf-8")
REVIEWER = (REPO / "agents" / "auto-reviewer.md").read_text(encoding="utf-8")
AUTO_YML = (REPO / ".github" / "workflows" / "auto.yml").read_text(encoding="utf-8")


def ws(text):
    """Collapse whitespace so line-wrapped pins match; case preserved."""
    return re.sub(r"\s+", " ", text)


def test_local_queue_loop():
    # R1: `af backlog next` drives the loop; step order preserved (index
    # compare, the F-009/F-012 pattern): blocked-check before spec-check
    # before /af:plan before /af:build before /af:done; the PR-open point
    # pinned at "first content commit"; STOP present at every step;
    # /af:plan, /af:build, /af:done invoked UNMODIFIED (no re-description of
    # their internal mechanics — e.g. the implementer-spawn phrasing that
    # belongs to /af:build's own router, never restated here).
    r = ws(ROUTER)
    assert "af backlog next" in r

    blocked_at = r.index("`blocked` is not null")
    spec_at = r.index("Spec-check: `requirements` is a non-empty list")
    plan_at = r.index("`/af:plan <id>`")
    build_at = r.index("`/af:build <id>`")
    done_at = r.index("`/af:done <id>`")
    assert blocked_at < spec_at < plan_at < build_at < done_at

    assert "first content commit" in r

    # STOP present at every one of the six loop steps
    assert "STOP, relay the backend's message verbatim, done" in r  # step 1
    assert r.count("STOP THE RUN") >= 5  # steps 2-6

    # /af:plan, /af:build, /af:done invoked unmodified — no restatement of
    # the implementing skill's own internal implementer-spawn mechanic
    assert "spawn a fresh implementer" not in r
    assert "Load the `implementing` skill" not in r  # that's /af:build's own
    assert "the `implementing` skill, unmodified" in r
    assert "the `completing` skill, unmodified" in r
    assert "the `planning` skill, unmodified" in r

    # C1: agents/auto-reviewer.md exists with the pinned frontmatter and the
    # verdict grammar (same round-trip-style existence check
    # test_done_command.py uses for agents/verifier.md)
    assert re.search(r"^name: auto-reviewer$", REVIEWER, re.M)
    assert re.search(r"^tools: Read, Grep, Glob, Bash$", REVIEWER, re.M)
    rv = ws(REVIEWER)
    assert "verdict: approve | reject" in rv
    assert "Fresh context" in rv

    # the substitution is named explicitly at both the step-5 and step-6
    # commit points, and the plan-file-commit exemption is stated so a
    # reader can't mistake it for a gap
    assert "**Autonomous commit approval** (see subsection below" in r
    assert ("The shipped-flip commit ALSO goes through autonomous commit "
            "approval (the `auto-reviewer` subagent, same as step 5)") in r
    assert ("needs NO additional `auto-reviewer` pass at either the step-5 "
            "or the step-6 commit point") in r

    # round-2 C3: the fail-closed default line, present verbatim
    assert ("/af:auto treats ANYTHING other than a literal `verdict: "
            "approve` line — a crash, a timeout, truncated or malformed "
            "output, or a missing verdict line entirely — as `reject`") in r

    # F-023 co-change: the implementing skill's per-unit lens review is
    # inherited unmodified, but its "then the human decides" point has no
    # human here — the step-5 bullet ends the run the auto-reviewer way, and
    # the STOP sits in that SAME bullet, never inferred from step 5's
    # closing sentence. Break seen: bullet absent (no `   - ` line names it).
    lines = ROUTER.splitlines()
    starts = [i for i, ln in enumerate(lines)
              if ln.startswith("   - ") and "Lens review" in ln]
    assert len(starts) == 1, starts
    body, i = [lines[starts[0]]], starts[0] + 1
    while i < len(lines) and lines[i].startswith("     "):
        body.append(lines[i])
        i += 1
    b = ws(" ".join(body))
    assert "the `implementing` skill" in b and "inherited unmodified" in b
    assert "one fix iteration" in b
    assert "exactly like an `auto-reviewer` rejection" in b
    assert "gh pr comment" in b and "STOP THE RUN" in b
    assert "the human decision point has no human" in b


def test_skips_blocked_human_merges():
    # R2: blocked-check ordered first (before spec-check); "skip, surfaced,
    # STOP THE RUN" present for the blocked case; the human-merges summary
    # line present. `gh pr merge` (and `--auto`/`--admin` merge flags)
    # absent from ALL THREE of commands/auto.md, agents/auto-reviewer.md,
    # AND .github/workflows/auto.yml (round-2 A1 — the grep now covers the
    # third file too, now that it exists).
    r = ws(ROUTER)
    blocked_at = r.index("`blocked` is not null")
    spec_at = r.index("Spec-check: `requirements` is a non-empty list")
    assert blocked_at < spec_at
    assert ("`blocked` is not null → skip, surfaced: print `id` and the "
            "`blocked` text verbatim to the run report, skip, surfaced, "
            "STOP THE RUN") in r
    assert "human review + merge next" in r

    for name, text in (("commands/auto.md", ROUTER),
                        ("agents/auto-reviewer.md", REVIEWER),
                        (".github/workflows/auto.yml", AUTO_YML)):
        assert "gh pr merge" not in text, name
        assert "--auto" not in text, name
        assert "--admin" not in text, name

    assert "never merges a PR" in r
    assert "never merge a pull request" in ws(REVIEWER)

    # budget deltas (F-011/F-012 precedent, never exact global counts):
    # commands/auto.md + agents/auto-reviewer.md fall outside the
    # custom-LOC scope (bin/ af_lib/ .githooks/ hooks/); /af:auto is the
    # 7th command against a <=12 budget — under budget, no finding.
    fnds = checks.check_budgets(REPO)
    assert not [f for f in fnds if "commands" in f.message
                or "skills" in f.message or "CLAUDE.md" in f.message
                or "LOC" in f.message], fnds
    assert (REPO / "commands" / "auto.md").is_file()
    assert (REPO / "agents" / "auto-reviewer.md").is_file()


def test_ci_permission_allowlist():
    # R3: text assertions only on .github/workflows/auto.yml (no YAML parser
    # dependency — same precedent as ci.yml, never parsed as structured YAML
    # by any existing test, per tests/test_cli.py's ci.yml assertions).
    y = AUTO_YML

    # permissions: block carries exactly contents: write + pull-requests:
    # write — nothing else (no issues/actions/packages), and never write-all
    perms = y.split("permissions:", 1)[1].split("jobs:", 1)[0]
    assert "contents: write" in perms
    assert "pull-requests: write" in perms
    assert "write-all" not in y
    assert "issues:" not in perms
    assert "actions:" not in perms
    assert "packages:" not in perms

    # build-time correction (LOG 2026-08-29): CI mode authenticates via a
    # Claude-subscription OAuth token, never a separately-billed raw API key
    assert "claude_code_oauth_token" in y
    assert "anthropic_api_key" not in y

    # build-time correction (LOG 2026-08-30, checkpoint scenario (iii)
    # real-fire): an explicit github_token input maps directly to
    # claude-code-action's OVERRIDE_GITHUB_TOKEN with no OIDC exchange;
    # without it, setupGitHubToken() falls back to an OIDC-based GitHub-App
    # token exchange requiring id-token: write, which this workflow's
    # least-privilege permissions block deliberately never grants.
    assert "github_token" in y
    assert "id-token: write" not in y

    # build-time correction (LOG 2026-08-30, checkpoint scenario (iv)
    # real-fire, full closure): claude-code-action does NOT read this
    # checked-out repo's .claude/settings.json for plugin/marketplace
    # registration in headless "agent mode" — without these two
    # claude-code-action inputs (not the workflow's own `permissions:`
    # block), /af:auto is simply an unrecognized command.
    assert "plugin_marketplaces" in y
    assert "plugins:" in y

    # claude_args carries the explicit tool allowlist; never a blanket skip
    assert "--dangerously-skip-permissions" not in y
    wy = ws(y)
    assert "--allowedTools" in wy
    assert ('--allowedTools "Read,Write,Edit,Grep,Glob,Bash(git *),'
            'Bash(gh *),Bash(python3 *),Bash(./bin/af *)"') in wy

    # round-2 C4: pin SHAPE enforced (40-hex commit SHA, or a semver-shaped
    # tag vN.N.N/N.N.N) — a regex check, not a bare "not @main" substring
    # test; an equally-floating @v1 or @stable must still fail this.
    m = re.search(r"anthropics/claude-code-action@(\S+)", y)
    assert m, "claude-code-action reference not found"
    pin = m.group(1)
    assert re.fullmatch(r"[0-9a-f]{40}", pin) or re.fullmatch(r"v?\d+\.\d+\.\d+", pin), pin

    # build-time correction (LOG 2026-08-30, checkpoint scenario (iv)
    # real-fire, confirmed live via subagent_stats showing background: 0 for
    # every spawn): Claude Code v2.1.198+ defaults Agent/Task subagent
    # spawns to background execution unless run_in_background: false is
    # explicit; the (protected, unmodified) planning skill's own "spawn
    # critic + advocate in parallel" text doesn't specify this, so a live
    # headless run defaulted both to background and produced a silent
    # no-op. `prompt:` carries an explicit preface forcing foreground
    # execution for the whole run — pinned here as a tripwire so it can
    # never silently regress back to the plain-string form that dropped it.
    assert "run_in_background: false" in wy
    assert "no later turn" in wy

    assert (REPO / ".github" / "workflows" / "auto.yml").is_file()


def test_budgets_and_failure_comment():
    # R4: --max-turns, --max-budget-usd, timeout-minutes: all present with
    # numeric values; the if: failure() backstop step present and calls
    # gh pr comment / gh pr list; the shared gh pr comment prose from
    # commands/auto.md steps 5/6 is present there too (CI mode's real
    # guarantee rides the shared router prose, not just the YAML); the
    # stated honest gap is itself asserted present as documented text.
    y = AUTO_YML
    assert re.search(r"--max-turns\s+\d+", y)
    assert re.search(r"--max-budget-usd\s+\d+", y)
    assert re.search(r"timeout-minutes:\s*\d+", y)

    assert "if: failure()" in y
    backstop = y.split("if: failure()", 1)[1]
    assert "gh pr list" in backstop
    assert "gh pr comment" in backstop

    # honest gap: no PR pre-branch, stated plainly, not silently absent
    # (ws() collapses the line-wrapped YAML comment, same as ROUTER above)
    wy2 = ws(y)
    assert "Honest limit" in wy2
    assert "nothing to attach a comment to" in wy2

    # the shared prose: gh pr comment calls from router steps 5/6
    assert "gh pr comment" in ROUTER
