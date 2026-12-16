#!/usr/bin/env bash
# Install the juniper-local-llm MCP server and register it with Claude Code, Amp and Cursor.
#
# Project:    juniper-ml
# Sub-Project: local LLM routing
# Author:     Paul Calnon (authored via Amp)
# Created:    2026-12-16
# Status:     permanent utility
# Related:    notes/JUNIPER_2026-12-15_JUNIPER-ECOSYSTEM_OLLAMA-LOCAL-LLM-INSTALL-AND-INTEGRATION-PLAN.md (§6.2, §8);
#             util/local_llm/mcp_server.py
#
# Copies util/local_llm/{mcp_server.py,triage.py} to ~/.local/share/mcp-servers/juniper-local-llm/, so
# the registration names a path that no checkout, branch switch or worktree removal can move, then
# registers that copy at user scope:
#   Claude Code  claude mcp add --scope user
#   Amp          amp mcp add (global settings, ~/.config/amp/settings.json)
#   Cursor       the mcpServers entry in ~/.cursor/mcp.json
# Rerun it after changing the server: it recopies and re-registers. A tool whose CLI or config directory
# is absent is skipped with a note.
#
# Usage:
#   bash util/local_llm/install_mcp.bash [--model NAME] [--dry-run]
#   bash util/local_llm/install_mcp.bash --uninstall [--dry-run]
set -euo pipefail

NAME="juniper-local-llm"
DEST="${HOME}/.local/share/mcp-servers/${NAME}"
MODEL="juniper-local-fast"
PYTHON="/usr/bin/python3"
MODE="install"
DRY_RUN=0

while [ $# -gt 0 ]; do
    case "$1" in
        --model) MODEL="${2:?--model needs a value}"; shift 2 ;;
        --uninstall) MODE="uninstall"; shift ;;
        --dry-run) DRY_RUN=1; shift ;;
        -h|--help) sed -n '2,23p' "$0"; exit 0 ;;
        *) echo "install_mcp: unknown argument: $1" >&2; exit 2 ;;
    esac
done

run() {
    if [ "$DRY_RUN" -eq 1 ]; then printf '[dry-run]'; printf ' %q' "$@"; printf '\n'; else "$@"; fi
}
say() { echo ">>> $*" >&2; }

# Add or remove the Cursor entry, keeping every other server in the file.
cursor_edit() {
    local action="$1" file="${HOME}/.cursor/mcp.json"
    if [ "$DRY_RUN" -eq 1 ]; then echo "[dry-run] ${action} ${NAME} in ${file}"; return; fi
    "$PYTHON" - "$action" "$file" "$NAME" "$PYTHON" "${DEST}/mcp_server.py" "$MODEL" <<'EOF'
import json, sys
from pathlib import Path
action, path, name, python, server, model = sys.argv[1:]
p = Path(path)
text = p.read_text() if p.exists() else ""
data = json.loads(text) if text.strip() else {}
servers = data.setdefault("mcpServers", {})
if action == "add":
    servers[name] = {"command": python, "args": [server], "env": {"JUNIPER_LOCAL_LLM_MODEL": model}}
else:
    servers.pop(name, None)
p.write_text(json.dumps(data, indent=2) + "\n")
EOF
}

if [ "$MODE" = "uninstall" ]; then
    if command -v claude >/dev/null; then run claude mcp remove --scope user "$NAME" || true; fi
    if command -v amp >/dev/null; then run amp mcp remove "$NAME" || true; fi
    if [ -d "${HOME}/.cursor" ]; then cursor_edit remove; fi
    run rm -rf "$DEST"
    say "Uninstalled ${NAME}"
    exit 0
fi

src="$(cd "$(dirname "${BASH_SOURCE[0]}")" && pwd)"
[ -x "$PYTHON" ] || { echo "install_mcp: ${PYTHON} not found" >&2; exit 1; }
say "Copying the server to ${DEST}"
run mkdir -p "$DEST"
run install -m644 "${src}/mcp_server.py" "${src}/triage.py" "$DEST/"

if command -v claude >/dev/null; then
    say "Registering with Claude Code (user scope)"
    run claude mcp remove --scope user "$NAME" >/dev/null 2>&1 || true
    run claude mcp add --scope user "$NAME" -e "JUNIPER_LOCAL_LLM_MODEL=${MODEL}" -- "$PYTHON" "${DEST}/mcp_server.py"
else
    say "Claude Code CLI not found; skipped"
fi
if command -v amp >/dev/null; then
    say "Registering with Amp (global settings)"
    run amp mcp remove "$NAME" >/dev/null 2>&1 || true
    run amp mcp add "$NAME" --env "JUNIPER_LOCAL_LLM_MODEL=${MODEL}" -- "$PYTHON" "${DEST}/mcp_server.py"
else
    say "Amp CLI not found; skipped"
fi
if [ -d "${HOME}/.cursor" ]; then
    say "Registering with Cursor (~/.cursor/mcp.json)"
    cursor_edit add
else
    say "${HOME}/.cursor not found; Cursor skipped"
fi
say "Installed ${NAME} (model ${MODEL}). Restart open sessions to load it."
