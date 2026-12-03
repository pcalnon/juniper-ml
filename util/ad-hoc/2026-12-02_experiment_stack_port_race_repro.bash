#!/usr/bin/env bash
#####################################################################################################################
# Project: juniper-ml
# Sub-Project: ad-hoc tooling
# Author: Paul Calnon
# Created: 2026-12-02
# Status: ad-hoc -- investigation (R5 of the LMU equities study, juniper-ml#2752: the experiment_stack port race)
# Retire when: RETAINED -- ad-hoc scripts are kept as provenance of record (Overtoad policy 2026-08-25)
# Related: util/experiment_stack.bash (allocate_port, port_in_use), juniper-ml#2752,
#          notes/JUNIPER_2026-12-01_JUNIPER-RECURRENCE_LMU-EQUITIES-SKILL-STUDY.md (G.3)
#
# Does the real allocator hand one port to two concurrent launchers? Extracts port_in_use and allocate_port VERBATIM
# from util/experiment_stack.bash, starts N allocators in background subshells against ONE fresh lock root, releases
# them at the same instant (a barrier file), and prints the port each got. Takes locks only under its own lock root
# (default: the repo's tmp/), binds nothing, starts no service. Run from the juniper-ml checkout root:
#
#     bash util/ad-hoc/2026-12-02_experiment_stack_port_race_repro.bash [N] [MIN] [MAX]    # default 8 18110 18139
#
# Exit 1 when two allocators got the same port (the race reproduced), 0 when every port is distinct, 2 when an
# allocator FAILED or the functions could not be extracted.
#
# 2026-12-03 (the fix, juniper-ml#2752): allocate_port now takes its lock through create_lockdir (and frees one over a
# bound port through release_lockdir), which this script extracts too when the launcher defines them; an allocator that
# fails (e.g. a helper undefined) is exit 2, never "no duplicate", so a fixed launcher cannot pass this check vacuously.
#####################################################################################################################
set -u
N="${1:-8}"
MIN="${2:-18110}"
MAX="${3:-18139}"
STACK="util/experiment_stack.bash"
[[ -f "${STACK}" ]] || { echo "run from the juniper-ml checkout root (${STACK} not found)" >&2; exit 2; }
WORK="$(mktemp -d "${TMPDIR:?TMPDIR must point at the repo tmp/}/port-race-repro.XXXXXX")"
LOCK_ROOT="${WORK}/locks"
mkdir -p "${LOCK_ROOT}"
FUNCS="${WORK}/funcs.bash"
# The two functions exactly as the launcher defines them, plus the minimal context they read.
{
    echo 'is_dry() { return 1; }'
    echo 'log() { echo "[repro] $*" >&2; }'
    echo 'HELD_LOCK_PORTS=()'
    sed -n '/^port_in_use() {/,/^}/p' "${STACK}"
    # Absent before the fix (sed prints nothing), so the script still runs the old allocator unchanged.
    sed -n '/^create_lockdir() {/,/^}/p' "${STACK}"
    sed -n '/^release_lockdir() {/,/^}/p' "${STACK}"
    sed -n '/^allocate_port() {/,/^}/p' "${STACK}"
} >"${FUNCS}"
grep -c '^allocate_port() {\|^port_in_use() {' "${FUNCS}" | grep -qx 2 || { echo "could not extract both functions from ${STACK}" >&2; exit 2; }
echo "lock root: ${LOCK_ROOT}; ${N} allocators over ${MIN}-${MAX}; functions from ${STACK} (sha256 $(sha256sum "${STACK}" | cut -c1-12))"
GO="${WORK}/go"
for i in $(seq 1 "${N}"); do
    (
        LOCK_ROOT="${LOCK_ROOT}"
        # shellcheck source=/dev/null
        source "${FUNCS}"
        while [[ ! -e "${GO}" ]]; do sleep 0.001; done
        if allocate_port "juniper-data" "${MIN}" "${MAX}"; then
            echo "${ALLOCATED_PORT}" >"${WORK}/got.${i}"
        else
            echo "FAILED" >"${WORK}/got.${i}"
        fi
    ) &
done
sleep 0.5
touch "${GO}"
wait
cat "${WORK}"/got.* | sort | uniq -c | sort -rn
dups="$(cat "${WORK}"/got.* | sort | uniq -d | grep -v FAILED || true)"
echo "lock dirs left: $(find "${LOCK_ROOT}" -mindepth 1 -maxdepth 1 -name '*.lock' | wc -l)"
if [[ -n "${dups}" ]]; then
    echo "RACE: port(s) handed to more than one allocator: ${dups//$'\n'/ }"
    exit 1
fi
failed="$(grep -lx FAILED "${WORK}"/got.* 2>/dev/null | wc -l)"
if (( failed > 0 )); then
    echo "INCONCLUSIVE: ${failed} of ${N} allocators FAILED (range ${MIN}-${MAX} too small, or the extracted functions do not run)"
    exit 2
fi
echo "no duplicate: every allocator got a distinct port"
exit 0
