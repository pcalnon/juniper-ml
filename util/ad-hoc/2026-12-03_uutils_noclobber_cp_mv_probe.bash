#!/usr/bin/env bash
#####################################################################################################################
# Project: juniper-ml
# Sub-Project: ad-hoc tooling
# Author: Paul Calnon
# Created: 2026-12-03
# Status: ad-hoc -- investigation (evidence for the uutils mkdir race report, section 5: the same pattern in cp and mv)
# Retire when: RETAINED -- ad-hoc scripts are kept as provenance of record (Overtoad policy 2026-08-25)
# Related: notes/JUNIPER_2026-12-03_JUNIPER-ECOSYSTEM_UUTILS-MKDIR-RACE-REPORT.md,
#          util/ad-hoc/2026-12-03_uutils_mkdir_race_reproducer.bash (the mkdir race),
#          uutils/coreutils#7791 (mv -n), #15329 and PR #15330 (cp's exclusive create)
#
# Do uutils cp's and mv's no-clobber modes (-n, --update=none, --update=none-fail) refuse a destination that appears
# between their existence check and their create, as GNU's do? Two modes, each comparing uutils with GNU:
#
#     bash util/ad-hoc/2026-12-03_uutils_noclobber_cp_mv_probe.bash inject
#     bash util/ad-hoc/2026-12-03_uutils_noclobber_cp_mv_probe.bash race [N] [ROUNDS]
#
# inject (needs strace; the syscall names are x86_64's): dst is made first, holding OLD, then ENOENT is injected into
#   every stat of the path dst. That is what a destination created just after the check looks like from inside the
#   loser. An exclusive create (an O_EXCL open, or renameat2 with RENAME_NOREPLACE) still refuses, so dst stays OLD.
#   Prints the exit status, dst's content, whether src survived, whether dst now has src's inode (a rename replaced
#   it), and cp's open of dst.
# race: N contenders per round (default 20) spin on one barrier, then each runs `IMPL FLAG src.<i> dst` into one
#   fresh, absent dst; ROUNDS rounds (default 50). Exactly one creator per round is allowed. Prints the rounds with
#   more than one exit 0 (meaningful for --update=none-fail, whose refusal must exit nonzero) and the sources
#   consumed: an exclusive mv consumes exactly one per round, so consumed minus ROUNDS = destinations clobbered.
#
# UU (default /usr/lib/cargo/bin/coreutils), GNU_CP and GNU_MV (default /usr/bin/gnucp, /usr/bin/gnumv) name the
# binaries. Works only in a fresh `mktemp -d` under $TMPDIR (the repo's tmp/, never the system temp dir), which it
# removes. Exit 0 always for inject; for race, 1 when a uutils command clobbered, else 0.
#####################################################################################################################
set -u
mode="${1:-}"
UU="${UU:-/usr/lib/cargo/bin/coreutils}"
GNU_CP="${GNU_CP:-/usr/bin/gnucp}"
GNU_MV="${GNU_MV:-/usr/bin/gnumv}"
FLAGS=(-n --update=none --update=none-fail)
WORK="$(mktemp -d "${TMPDIR:?TMPDIR must point at the repo tmp/}/noclobber-probe.XXXXXX")"
trap 'rm -rf "${WORK}"' EXIT

inject() {
    command -v strace >/dev/null || { echo "inject needs strace" >&2; return 2; }
    "${UU}/cp" --version | head -n 1
    "${GNU_CP}" --version | head -n 1
    local impl flag rc dst_now src_state src_inode replaced
    for impl in "${UU}/cp" "${GNU_CP}" "${UU}/mv" "${GNU_MV}"; do
        for flag in "${FLAGS[@]}"; do
            cd "${WORK}" || return 2
            rm -f src dst trace
            printf 'NEW\n' >src
            printf 'OLD\n' >dst
            src_inode="$(stat -c %i src)"
            strace -f -qq -P dst -o trace -e trace=statx,newfstatat,stat,lstat,openat \
                -e inject=statx,newfstatat,stat,lstat:error=ENOENT \
                "${impl}" "${flag}" src dst >/dev/null 2>&1
            rc=$?
            dst_now="$(cat dst 2>/dev/null || echo MISSING)"
            src_state="$([[ -e src ]] && echo kept || echo gone)"
            replaced="$([[ "$(stat -c %i dst 2>/dev/null)" == "${src_inode}" ]] && echo "yes (rename)" || echo no)"
            printf '%-42s %-20s exit=%-3s dst=%-7s src=%-4s dst-has-src-inode=%s\n' "${impl}" "${flag}" "${rc}" "${dst_now}" "${src_state}" "${replaced}"
            { grep -E 'openat\(.*"dst"' trace | sed -E 's/^[0-9]+ +//; s/^/        /' | head -n 2; } || true
        done
    done
}

race_one() {
    local impl="$1" flag="$2" n="$3" rounds="$4"
    local multi=0 max=0 consumed=0 r i d wins
    for ((r = 0; r < rounds; r++)); do
        d="${WORK}/race-$(basename "${impl}")-${flag//[^a-z]/_}-${r}"
        mkdir -p "${d}"
        for ((i = 0; i < n; i++)); do printf 'from-%d\n' "${i}" >"${d}/src.${i}"; done
        for ((i = 0; i < n; i++)); do
            (
                while [[ ! -e "${d}/go" ]]; do :; done
                "${impl}" "${flag}" "${d}/src.${i}" "${d}/dst" >/dev/null 2>&1
                echo "$?" >"${d}/rc.${i}"
            ) &
        done
        sleep 0.05
        : >"${d}/go"
        wait
        wins="$(grep -lx 0 "${d}"/rc.* 2>/dev/null | wc -l)"
        ((wins > 1)) && multi=$((multi + 1))
        ((wins > max)) && max="${wins}"
        for ((i = 0; i < n; i++)); do [[ -e "${d}/src.${i}" ]] || consumed=$((consumed + 1)); done
        rm -rf "${d}"
    done
    printf '%-42s %-20s rounds=%-4s rounds-with->1-exit-0=%-4s max-exit-0=%-3s sources-consumed=%s\n' "${impl}" "${flag}" "${rounds}" "${multi}" "${max}" "${consumed}"
    # A uutils clobber: two exit-0s under none-fail, or an mv that consumed more than one source per round.
    [[ "${impl}" == "${UU}/"* ]] && { ((multi > 0 && rounds > 0)) && [[ "${flag}" == --update=none-fail ]] || ((consumed > rounds)); }
}

race() {
    local n="${1:-20}" rounds="${2:-50}" clobbered=0
    date -u +%Y-%m-%dT%H:%M:%SZ
    uptime
    race_one "${UU}/cp" --update=none-fail "${n}" "${rounds}" && clobbered=1
    race_one "${GNU_CP}" --update=none-fail "${n}" "${rounds}"
    race_one "${UU}/mv" --update=none-fail "${n}" "${rounds}" && clobbered=1
    race_one "${GNU_MV}" --update=none-fail "${n}" "${rounds}"
    race_one "${UU}/mv" -n "${n}" "${rounds}" && clobbered=1
    race_one "${GNU_MV}" -n "${n}" "${rounds}"
    return "${clobbered}"
}

case "${mode}" in
    inject) inject ;;
    race) shift; race "$@" ;;
    *) echo "usage: $0 inject | race [N] [ROUNDS]" >&2; exit 2 ;;
esac
