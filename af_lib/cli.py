"""`af` CLI (F-002): argparse front-end over af_lib.checks. Run from repo root.
Fail-closed: any internal error prints one line to stderr and exits 1."""
from __future__ import annotations

import argparse
import subprocess
import sys
from pathlib import Path

from af_lib import checks

STRICT_HELP = ("reserved for CI; Phase 1: no additional checks "
               "(reverse-ownership lands with F-003)")


def _git_lines(root, *args) -> list:
    proc = subprocess.run(["git", *args], cwd=str(root),
                          capture_output=True, text=True)
    if proc.returncode != 0:
        raise RuntimeError(f"git {' '.join(args)}: {proc.stderr.strip()}")
    return [ln for ln in proc.stdout.splitlines() if ln.strip()]


def changed_set(root) -> set:
    """origin/main...HEAD (fallback: diff vs HEAD) ∪ staged ∪ untracked."""
    try:
        files = set(_git_lines(root, "diff", "--name-only", "origin/main...HEAD"))
    except RuntimeError:
        files = set(_git_lines(root, "diff", "--name-only", "HEAD"))
    files |= set(_git_lines(root, "diff", "--cached", "--name-only"))
    files |= set(_git_lines(root, "ls-files", "--others", "--exclude-standard"))
    return files


def build_parser() -> argparse.ArgumentParser:
    parser = argparse.ArgumentParser(
        prog="af", description="deterministic product-spec checker")
    sub = parser.add_subparsers(dest="command", required=True)
    chk = sub.add_parser("check", help="run the deterministic checks (from repo root)")
    grp = chk.add_mutually_exclusive_group()
    grp.add_argument("--fast", action="store_true",
                     help="schema, duplicate-id, status-scoped refs, budgets; "
                          "no test execution (default)")
    grp.add_argument("--all", action="store_true",
                     help="fast set + execute requirement tests of shipped "
                          "and in-progress features")
    chk.add_argument("--changed", action="store_true",
                     help="scope per-feature checks to features touched by the git "
                          "changed set; repo-global checks always run")
    chk.add_argument("--strict", action="store_true", help=STRICT_HELP)
    chk.set_defaults(func=cmd_check)
    return parser


def cmd_check(args) -> int:
    root = Path.cwd()
    mode = "all" if args.all else "fast"
    changed = changed_set(root) if args.changed else None
    findings, n_features = checks.run_checks(root, mode=mode, changed=changed)
    for f in findings:
        print(f"{f.check}: {f.path}: {f.message}")
    if findings:
        print(f"af check: {len(findings)} finding(s)")
        return 1
    label = mode + ("+changed" if args.changed else "") + ("+strict" if args.strict else "")
    print(f"af check: ok ({n_features} features, {label})")
    return 0


def main(argv=None) -> int:
    try:
        args = build_parser().parse_args(argv)
        return args.func(args)
    except Exception as e:  # fail-closed: an internal error never exits 0
        print(f"af: internal error: {e}", file=sys.stderr)
        return 1


if __name__ == "__main__":
    sys.exit(main())
