#!/usr/bin/env bash
# SessionStart hook (F-006): the dashboard as agent context, three lines as the human's message.
# Fail direction: this hook INJECTS, it NEVER blocks — every path emits valid JSON and exits 0.
set -u
root="${CLAUDE_PROJECT_DIR:-$(git rev-parse --show-toplevel 2>/dev/null || true)}"
plugin="$(cd "$(dirname "$0")/.." && pwd)"
hint() { printf '{"hookSpecificOutput": {"hookEventName": "SessionStart", "additionalContext": "%s"}, "systemMessage": "%s"}\n' "$1" "$1"; exit 0; }
[ -n "$root" ] && [ -f "$root/bin/af" ] || hint "af status unavailable: no repo root / bin/af — run ./bin/af status manually"
out="$(cd "$root" && ./bin/af status --hook "$plugin" 2>/dev/null)"; rc=$?
# rc 2 = argparse: the vendored checker predates --hook. The plugin's own checker has it by
# construction; its is_behind compare then shows the stale checker on line 1 (R9).
[ "$rc" -eq 2 ] && { out="$(cd "$root" && "$plugin/bin/af" status --hook "$plugin" 2>/dev/null)"; rc=$?; }
[ "$rc" -ne 0 ] && hint "af status unavailable: the checker exited nonzero — run ./bin/af status manually"
printf '%s\n' "$out"
