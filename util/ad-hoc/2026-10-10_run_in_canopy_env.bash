#!/usr/bin/env bash
# ---------------------------------------------------------------------------
# Project     : Juniper
# Sub-Project : juniper-ml (ad-hoc)
# Application : canopy E2E validation arc
# Author      : Paul Calnon
# License     : MIT License
# Created     : 2026-10-10
# Status      : ad-hoc — run wrapper for one phase's live checks; RETAINED as provenance (owner policy 2026-08-25)
# ---------------------------------------------------------------------------
# Run one juniper-ml ad-hoc Python instrument in the JuniperCanopy1 interpreter, with rust_mudgeon's libtorch
# variables unset (the conda hooks that strip them do not run when the interpreter is called directly), its console
# output written to <log>, the exit status appended, and `uptime` stamped in UTC before and after.
#
# Usage (from the juniper-ml worktree root):
#   bash util/ad-hoc/2026-10-10_run_in_canopy_env.bash <log-file> <script.py> [script args...]
# Pass JUNIPER_E2E_CANOPY_URL / JUNIPER_E2E_BROWSER_GPU in the environment when the instrument reads them.
# ---------------------------------------------------------------------------
set -uo pipefail

LOG="${1:?log file}"
SCRIPT="${2:?script}"
shift 2
PY=/opt/miniforge3/envs/JuniperCanopy1/bin/python
mkdir -p "$(dirname "$LOG")"
unset LD_LIBRARY_PATH LIBTORCH LIBTORCH_LIB
{
    printf 'load before %s  ' "$(date -u +%Y-%m-%dT%H:%M:%SZ)"
    uptime
} >"$LOG"
"$PY" -B "$SCRIPT" "$@" >>"$LOG" 2>&1
STATUS=$?
{
    echo "exit=$STATUS"
    printf 'load after  %s  ' "$(date -u +%Y-%m-%dT%H:%M:%SZ)"
    uptime
} >>"$LOG"
exit "$STATUS"
