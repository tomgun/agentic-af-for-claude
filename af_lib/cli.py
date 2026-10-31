"""`af` CLI (F-002): argparse front-end over af_lib.checks. Run from repo root.
Fail-closed: any internal error prints one line to stderr and exits 1."""
from __future__ import annotations

import argparse
import re
import subprocess
import sys
from pathlib import Path

from af_lib import checks
from af_lib.init import MODES

INIT_DOC = "see docs/adoption.md"

STRICT_HELP = ("with --gate: also blocks unowned tests and docs; "
               "without a range it adds no checks")


def _git_lines(root, *args) -> list:
    proc = subprocess.run(["git", *args], cwd=str(root),
                          capture_output=True, text=True)
    if proc.returncode != 0:
        raise RuntimeError(f"git {' '.join(args)}: {proc.stderr.strip()}")
    return [ln for ln in proc.stdout.splitlines() if ln.strip()]


def changed_set(root) -> set:
    """origin/main...HEAD (fallbacks: diff vs HEAD; unborn HEAD — a fresh
    `git init` — degrades to staged ∪ untracked, never a crash) ∪ staged ∪ untracked."""
    try:
        files = set(_git_lines(root, "diff", "--name-only", "origin/main...HEAD"))
    except RuntimeError:
        try:
            files = set(_git_lines(root, "diff", "--name-only", "HEAD"))
        except RuntimeError:
            files = set()
    files |= set(_git_lines(root, "diff", "--cached", "--name-only"))
    files |= set(_git_lines(root, "ls-files", "--others", "--exclude-standard"))
    return files


def _one_line(value: str) -> str:
    """The ci.yml block scalar carries exactly one command line — validated at
    the writer so the marker anchor can never diverge from what CI runs."""
    if not value.strip() or "\n" in value or "\r" in value:
        raise argparse.ArgumentTypeError("must be one non-empty line")
    return value


def build_parser() -> argparse.ArgumentParser:
    parser = argparse.ArgumentParser(
        prog="af", description="deterministic product-spec checker")
    sub = parser.add_subparsers(dest="command", required=True)
    chk = sub.add_parser("check", help="run the deterministic checks (from repo root)")
    grp = chk.add_mutually_exclusive_group()
    grp.add_argument("--fast", action="store_true",
                     help="schema, duplicate-id, status-scoped refs, lenses, dead refs, "
                          "budgets; "
                          "no test execution (default)")
    grp.add_argument("--all", action="store_true",
                     help="fast set + execute requirement tests of shipped "
                          "and in-progress features")
    chk.add_argument("--changed", action="store_true",
                     help="scope per-feature checks to features touched by the git "
                          "changed set; repo-global checks always run")
    chk.add_argument("--strict", action="store_true", help=STRICT_HELP)
    chk.add_argument("--gate", metavar="BASE...HEAD",
                     help="also run the diff gate checks (F-003) on the committed range "
                          "(docs/gates.md); in the discovery phase: the trace check over "
                          "the range, or `staged` for the index (docs/checks.md)")
    chk.set_defaults(func=cmd_check)
    ini = sub.add_parser("init", help="adopt af into this repo: scaffold, git hooks, "
                                      "CI, baseline, vendored checker, self-verified "
                                      f"activation (idempotent — {INIT_DOC})")
    path = ini.add_mutually_exclusive_group()
    path.add_argument("--upgrade", action="store_true",
                      help="stage updated ci.yml, hooks, and vendored checker as "
                           "<path>.new with diff instructions; originals are never touched")
    path.add_argument("--discovery", action="store_true",
                      help="start in the discovery phase: VISION, LOG, BACKLOG Ideas, "
                           f"proto-plans, tests + trace CI, a pre-commit trace hook — no "
                           f"specs ({INIT_DOC})")
    path.add_argument("--graduate", action="store_true",
                      help="in discovery: open the graduating phase (baseline = HEAD, hooks, "
                           "adopter wall); in graduating: the finish — drops the phase once "
                           f"every feature is shipped or retired and watched ({INIT_DOC})")
    ini.add_argument("--mode", choices=MODES,
                     help="record the involvement-mode preset in product/af.json "
                          "(absent = tech-lead; consumed by /af:auto, F-013)")
    ini.add_argument("--test", metavar="CMD", type=_one_line,
                     help="with --discovery: the CI test command (a shell line, run once "
                          "informationally); replaces only the placeholder")
    ini.add_argument("--setup", metavar="CMD", type=_one_line,
                     help="with --discovery: the CI dependency-install line")
    ini.add_argument("--statusline", action="store_true",
                     help="also wire the af status bar into the project's .claude/settings.json "
                          "— a committed, project-wide key that outranks personal ~/.claude "
                          "statusLines; never overwrites an existing statusLine; not with --upgrade")
    ini.set_defaults(func=cmd_init, parser=ini)
    st = sub.add_parser("status", help="derived dashboard — fail-soft, the dashboard always "
                                       "exits 0; --where exits 1 when not located "
                                       "(see docs/status.md)")
    st.add_argument("-v", "--verbose", action="store_true",
                    help="add per-feature lines, the full finding list, the full "
                         "PR list, and every worktrees: record with its age")
    mode = st.add_mutually_exclusive_group()
    mode.add_argument("--where", metavar="F-NNN",
                      help="locate one feature: here, a worktree, or an unmerged local "
                           "branch — one line; exit 1 = not located (docs/status.md)")
    mode.add_argument("--hook", metavar="PLUGIN_ROOT",
                      help="print the SessionStart hook payload — the dashboard as context "
                           "plus the three-line brief; docs/hooks.md")
    st.set_defaults(func=cmd_status)
    sub.add_parser("statusline", help="print the Claude Code status bar from the statusLine "
                                      "JSON payload on stdin; at a terminal, or with echo '{}' "
                                      "| ./bin/af statusline, a preview with the repo and af "
                                      "segments (docs/adoption.md)").set_defaults(func=cmd_statusline)
    sp = sub.add_parser("spec", help="deterministic backend for spec elicitation "
                                     "(F-008): mint IDs, render feature files, "
                                     "append [Discovered] entries")
    ssub = sp.add_subparsers(dest="spec_command", required=True)
    nid = ssub.add_parser("next-id", help="print the next feature ID — max existing "
                                          "+ 1, local checkout + open PRs via gh "
                                          "when available (never gap-filling)")
    nid.add_argument("--nfr", action="store_true",
                     help="mint in the NFR- space instead of F-")
    new = ssub.add_parser("new", help="render an interview JSON handoff into a "
                                      "schema-valid feature file (status: backlog; "
                                      "refuses existing IDs and paths)")
    new.add_argument("--json", required=True, metavar="PATH|-",
                     help="JSON document ('-' = stdin)")
    new.add_argument("--harvest", action="store_true",
                     help="graduating phase only: mint a harvest proposal (af spec new is "
                          "otherwise refused while graduating — docs/workflow.md)")
    evo = ssub.add_parser("evolve", help="append a dated [Discovered] entry to "
                                         "## Notes / decisions — byte-identical "
                                         "elsewhere, unknown ID refused")
    evo.add_argument("id", metavar="F-NNN", help="existing feature id")
    evo.add_argument("--discovered", required=True, metavar="TEXT",
                     help="one-line finding (newlines refused)")
    lns = ssub.add_parser("lenses", help="print the effective lens set (F-023): the project "
                                         "defaults, or with an ID `<slug>  project default|"
                                         "added` per lens and `off: <slug> — <reason>` per drop")
    lns.add_argument("id", nargs="?", metavar="F-NNN", help="existing feature id")
    sp.set_defaults(func=cmd_spec)
    from af_lib.backlog import ORIGIN_RULE, ORIGINS, TAGS
    bl = sub.add_parser("backlog", help="deterministic BACKLOG.md backend "
                                        "(F-010): sweep stale Queue entries, "
                                        "Ideas intake, next live entry, queue order")
    bsub = bl.add_subparsers(dest="backlog_command", required=True)
    bsub.add_parser("sweep", help="drop stale ## Queue entries and renumber, move "
                                  "'follow-up for F-NNN' Ideas lines to ## Follow-ups, "
                                  "print the counts line — byte-identical elsewhere; any "
                                  "dead or malformed Queue line refused, file untouched")
    ide = bsub.add_parser("idea", help="append one '- [tag][origin] text' line at the "
                                       "end of ## Ideas — byte-identical "
                                       "elsewhere, never restructures")
    ide.add_argument("--tag", required=True, metavar="|".join(TAGS),
                     help="intake tag (unknown tags refused)")
    ide.add_argument("--origin", metavar="|".join(ORIGINS), help=ORIGIN_RULE)
    ide.add_argument("text", metavar="TEXT|-",
                     help="one-line idea text ('-' = stdin)")
    nxt = bsub.add_parser("next", help="print the top live ## Queue entry's "
                                       "feature id (stale skipped; a dead "
                                       "entry at/above the answer refused)")
    nxt.add_argument("--area", metavar="AREA",
                     help="top live entry whose feature carries this area:")
    q = bsub.add_parser("queue", help="rewrite ## Queue to exactly the given order of "
                                      "backlog leaf feature ids — byte-identical elsewhere; "
                                      "unknown, non-backlog, parent or duplicate ids refused")
    q.add_argument("ids", nargs="+", metavar="ID", help="F-NNN or NFR-NNN")
    bl.set_defaults(func=cmd_backlog)
    return parser


def subcommands(parser=None) -> dict:
    """The registered subcommand tree read from the built parser — R7's registry, never a
    hand list: {name: subcommands-of-name}, an empty dict where nothing nests. Reads
    argparse's private `_actions`: the alternative is naming every subparser twice."""
    if parser is None:
        parser = build_parser()
    return {name: subcommands(p) for a in parser._actions
            if isinstance(a, argparse._SubParsersAction) for name, p in a.choices.items()}


def cmd_check(args) -> int:
    root = Path.cwd()
    mode = "all" if args.all else "fast"
    changed = changed_set(root) if args.changed else None
    findings, n_features = checks.run_checks(root, mode=mode, changed=changed,
                                             verbs=subcommands())
    if args.gate:
        from af_lib import gate
        findings += gate.run_gate(root, args.gate, strict=args.strict)
    for f in findings:
        print(f"{f.check}: {f.path}: {f.message}")
    if findings:
        print(f"af check: {len(findings)} finding(s)")
        return 1
    label = (mode + ("+changed" if args.changed else "")
             + ("+gate" if args.gate else "") + ("+strict" if args.strict else ""))
    print(f"af check: ok ({n_features} features, {label})")
    return 0


def cmd_init(args) -> int:
    # fail-CLOSED: internal errors reach main's handler (exit 1); a deliberate
    # refusal (RuntimeError, nothing written) is `error:` + exit 1, no traceback
    from af_lib import init
    if (args.test or args.setup) and not args.discovery:
        args.parser.error("--test/--setup require --discovery")
    if args.statusline and args.upgrade:
        args.parser.error("--statusline: not with --upgrade (--upgrade never touches the "
                          "statusLine key — run af init --statusline on its own)")
    try:
        return init.run_init(Path.cwd(), upgrade=args.upgrade, mode=args.mode,
                             discovery=args.discovery, graduate=args.graduate,
                             test_cmd=args.test, setup_cmd=args.setup,
                             statusline=args.statusline)
    except RuntimeError as e:
        print(f"error: {e}", file=sys.stderr)
        return 1


def cmd_spec(args) -> int:
    from af_lib import specgen
    return specgen.run(args)


def cmd_backlog(args) -> int:
    from af_lib import backlog
    return backlog.run(args)


def cmd_status(args) -> int:
    # dashboard != gate: the catch-all lives HERE, not in main() — `check`
    # keeps its fail-closed exit 1; status renders one degraded line, exit 0
    if args.hook is not None:  # payload degrades inside; what escapes it exits 1 via main, never 2
        from af_lib import hook
        print(hook.payload(Path.cwd(), Path(args.hook)))
        return 0
    if args.where is not None:  # the locator's exit code is its answer: never the degraded exit 0
        from af_lib import status
        try:
            line, code = status.where(Path.cwd(), args.where)
        except Exception as e:
            line, code = f"{status._line(args.where)}: location unknown ({status._line(e)})", 1
        print(line)
        return code
    try:
        from af_lib import status
        print(status.build_status(Path.cwd(), verbose=args.verbose))
    except Exception as e:
        print("status: degraded — " + _degraded(e))
    return 0


def cmd_statusline(args) -> int:
    # bytes both ways: a non-UTF-8 stdin or stdout encoding can never blank the bar
    from af_lib import bar
    sys.stdout.buffer.write(bar.line(sys.stdin.buffer).encode("utf-8", "replace") + b"\n")
    return 0


def _degraded(error) -> str:
    """The marker is session context like the dashboard it replaces: one line, no
    control characters. Local, not status._line: it must work when status cannot import."""
    return re.sub(r"[\x00-\x08\x0b-\x1f\x7f]", "", " ".join(str(error).split()))


def main(argv=None) -> int:
    try:
        args = build_parser().parse_args(argv)
        return args.func(args)
    except Exception as e:  # fail-closed: an internal error never exits 0
        print(f"af: internal error: {e}", file=sys.stderr)
        return 1


if __name__ == "__main__":
    sys.exit(main())
