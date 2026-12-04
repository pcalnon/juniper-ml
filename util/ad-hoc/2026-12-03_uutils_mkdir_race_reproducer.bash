#!/usr/bin/env bash
#####################################################################################################################
# Project: juniper-ml
# Sub-Project: ad-hoc tooling
# Author: Paul Calnon
# Created: 2026-12-03
# Status: ad-hoc -- investigation (evidence for the uutils mkdir race report, juniper-ml#2752)
# Retire when: RETAINED -- ad-hoc scripts are kept as provenance of record (Overtoad policy 2026-08-25)
# Related: util/ad-hoc/2026-12-02_experiment_stack_port_race_repro.bash (the launcher-level repro),
#          uutils/coreutils#13970, uutils/coreutils PR #13986 (commit bf423f3), Launchpad bug 2171333
#
# Is `mkdir DIR` (no -p) exclusive under concurrency? Each round, N contenders wait on one barrier, then all run the
# same mkdir on one fresh path; a round where more than one exits 0 is a double winner. The kernel lets exactly one
# mkdir(2) succeed, so any double winner is the binary reporting success for a failed syscall.
#
#     bash util/ad-hoc/2026-12-03_uutils_mkdir_race_reproducer.bash [N] [ROUNDS] [MKDIR...]
#
# MKDIR is a command (default /usr/bin/mkdir); `python-os-mkdir` runs os.mkdir as a syscall control. Works only in a
# fresh `mktemp -d` under $TMPDIR (the repo's tmp/, never the system temp dir), which it removes. Prints one line per command:
#     <command>: <double-winner rounds>/<rounds> rounds with >1 winner (max winners in a round: K); zero-winner rounds: Z
# Exit 1 when any command had a double winner, else 0.
#####################################################################################################################
set -u
N="${1:-20}"
ROUNDS="${2:-100}"
shift 2 2>/dev/null || shift $#
(( $# > 0 )) || set -- /usr/bin/mkdir
WORK="$(mktemp -d "${TMPDIR:?TMPDIR must point at the repo tmp/}/mkdir-race.XXXXXX")"
trap 'rm -rf "${WORK}"' EXIT
any_double=0

contender() {
    local cmd="$1" target="$2" go="$3" out="$4"
    while [[ ! -e "${go}" ]]; do :; done
    if [[ "${cmd}" == "python-os-mkdir" ]]; then
        python3 -I -S -c 'import os, sys
try:
    os.mkdir(sys.argv[1])
except FileExistsError:
    sys.exit(1)' "${target}" 2>/dev/null
    else
        "${cmd}" "${target}" 2>/dev/null
    fi
    echo "$?" >"${out}"
}

for cmd in "$@"; do
    double=0 zero=0 max=0 round=0
    while (( round < ROUNDS )); do
        dir="${WORK}/r${round}"
        mkdir -p "${dir}/rc"
        for i in $(seq 1 "${N}"); do
            contender "${cmd}" "${dir}/d" "${dir}/go" "${dir}/rc/${i}" &
        done
        sleep 0.05
        : >"${dir}/go"
        wait
        winners="$(grep -lx 0 "${dir}"/rc/* 2>/dev/null | wc -l)"
        (( winners > 1 )) && double=$(( double + 1 ))
        (( winners == 0 )) && zero=$(( zero + 1 ))
        (( winners > max )) && max="${winners}"
        rm -rf "${dir}"
        round=$(( round + 1 ))
    done
    (( double > 0 )) && any_double=1
    echo "${cmd}: ${double}/${ROUNDS} rounds with >1 winner (max winners in a round: ${max}); zero-winner rounds: ${zero}"
done
exit "${any_double}"
