#!/usr/bin/env python3
# Archived 2026-11-14: Phase 16 review, round 34, Lane 16P-R34B (adversarial on round 34's pre-launch pass and round 33's standing changes: h1025's G-TMP step and landing, O13's extended and closed list, C6, the pull history, item 37, the Git state and the primary's scripts, the record, what the pass left untouched, the date rule, the ask sweep, the G5 account, the banners and the records) (lane 'b').
# Its own probe, copied from the lane's scratch path 'f_scripts/fs_map_check.py'; content unchanged below this header.
# Paths and ports inside are the lane's own. Archived by util/ad-hoc/2026-10-24_archive_phase16_lane_probes.py.
"""Lane 16P-R34B, fork f_scripts: check the ledger's f694a450 -> main line map for three scripts.

For every line or range the artifact cites in util/isolated_stack.bash, util/reap_pytest_orphans.bash
and util/ad-hoc/2026-09-04_canopy_verify_instance.bash (f694a450's numbering), map it to origin/main's
numbering with the piecewise map read off `diff -u` of the two blobs, and compare the two texts line by
line. Prints SAME (every line byte-equal at the mapped place), or REWRITTEN / DIFF with both texts.

The scratch copies are src_f694/ and src_main/ beside this script (git show of f694a450 and origin/main).
"""
import os
import sys

HERE = os.path.dirname(os.path.abspath(__file__))


def load(rel):
    with open(os.path.join(HERE, rel), encoding="utf-8") as fh:
        return fh.read().split("\n")


def stack_map(n):
    if n <= 56:
        return n
    if n == 57:
        return None  # rewritten -> main 57-60
    if n <= 81:
        return n + 3
    if n <= 114:
        return n + 7
    if n == 115:
        return None  # rewritten -> main 122-129
    if n <= 354:
        return n + 14
    if n <= 357:
        return None  # rewritten -> main 369-373
    return n + 16


def reaper_map(n):
    if n <= 31:
        return n
    if n <= 39:
        return n + 2
    if n <= 66:
        return n + 7
    if n == 67:
        return None  # rewritten -> main 74-80
    if n <= 87:
        return n + 13
    if n == 88:
        return 110
    if n == 89:
        return None  # rewritten -> main 111-116
    if n <= 94:
        return n + 27
    if n == 95:
        return None  # rewritten -> main 122
    if n <= 112:
        return n + 27
    if n == 113:
        return None  # rewritten -> main 140
    if n <= 152:
        return n + 27
    return n + 35


def leg_map(n):
    if n <= 29:
        return n
    if n <= 32:
        return None  # rewritten -> main 30-35
    if n <= 52:
        return n + 3
    if n == 53:
        return None  # rewritten -> main 56-65
    return n + 12


STACK = [
    (60, 66, "WS extra origins header comment"),
    (79, 81, "SCRIPT_NAME / SCRIPT_DIR"),
    (82, 88, "ecosystem root, DATA_DIR, CASCOR_SRC_DIR, CANOPY_SRC_DIR"),
    (86, 88, "the three source dirs"),
    (94, 96, "default ports"),
    (105, 105, "RECURRENCE_PORT"),
    (112, 112, "ENV_PREFLIGHT"),
    (115, 115, "RUN_DIR default"),
    (116, 116, "DATA_VENV"),
    (128, 128, "CASCOR_WS_ALLOWED_ORIGINS"),
    (213, 224, "port_pid / port_in_use"),
    (231, 244, "wait_for_health"),
    (322, 323, "run_env_preflight: the bash ENV_PREFLIGHT call"),
    (355, 360, "data_up venv comment"),
    (361, 363, "unusable venv rebuilt"),
    (361, 380, "venv, install, launch, pid"),
    (368, 368, "pip install -e DATA_DIR"),
    (378, 380, "cd RUN_DIR, nohup, pid"),
    (411, 412, "cascor nohup and pid"),
    (521, 522, "canopy python main.py and pid"),
    (531, 542, "stop_port"),
    (538, 538, "kill"),
    (556, 560, "recurrence port pre-check in do_up"),
    (572, 576, "failed bring-up runs do_down"),
    (596, 602, "do_down's port stops"),
    (604, 608, "do_down's rm"),
    (623, 623, "canopy snapshots rm"),
]
REAPER = [
    (88, 89, "EXP_RUN_ROOT / E2E_RUN_DIR"),
    (93, 105, "collect_protected_pids"),
    (103, 103, "find *.pid"),
    (113, 117, "cmdline root match"),
    (159, 162, "candidate filter"),
    (161, 161, "awk filter"),
]
LEG = [
    (53, 53, "RUN_DIR default"),
    (58, 58, "PORT default"),
    (64, 64, "LOG path"),
    (67, 70, "already up"),
    (77, 78, "backend URL defaults"),
    (79, 89, "WS origin comment"),
    (90, 90, "WS origin"),
    (92, 96, "demo mode"),
    (97, 97, "demo/service env"),
    (108, 110, "sha / build date / sha file name"),
    (113, 115, "nohup, pid file, sha file"),
    (122, 127, "health wait"),
    (136, 154, "down"),
]


def check(name, f694, main, mapper, cites):
    print(f"==== {name}: f694a450 {len(f694) - 1} lines, origin/main {len(main) - 1} lines")
    for lo, hi, label in cites:
        rows = []
        same = True
        rewritten = False
        for n in range(lo, hi + 1):
            m = mapper(n)
            if m is None:
                rewritten = True
                same = False
                rows.append((n, None, f694[n - 1], None))
                continue
            a, b = f694[n - 1], main[m - 1]
            if a != b:
                same = False
            rows.append((n, m, a, b))
        first = next((m for _, m, _, _ in rows if m is not None), None)
        last = next((m for _, m, _, _ in reversed(rows) if m is not None), None)
        verdict = "SAME" if same else ("REWRITTEN" if rewritten else "DIFF")
        print(f"-- :{lo}-{hi} -> main :{first}-{last}  {verdict}  [{label}]")
        show = rows if (not same or "-v" in sys.argv) else rows[:1] + (rows[-1:] if len(rows) > 1 else [])
        for n, m, a, b in show:
            print(f"     f694 {n:4d}: {a[:170]}")
            if m is None:
                print("     main  (rewritten)")
            elif a != b:
                print(f"     main {m:4d}: {b[:170]}")


def main():
    check("util/isolated_stack.bash", load("src_f694/isolated_stack.bash"), load("src_main/isolated_stack.bash"), stack_map, STACK)
    check("util/reap_pytest_orphans.bash", load("src_f694/reap_pytest_orphans.bash"), load("src_main/reap_pytest_orphans.bash"), reaper_map, REAPER)
    check("util/ad-hoc/2026-09-04_canopy_verify_instance.bash", load("src_f694/canopy_verify_instance.bash"), load("src_main/canopy_verify_instance.bash"), leg_map, LEG)
    # whole-file sanity: every non-rewritten f694 line equals its mapped main line
    for name, a, b, mp in (
        ("stack", load("src_f694/isolated_stack.bash"), load("src_main/isolated_stack.bash"), stack_map),
        ("reaper", load("src_f694/reap_pytest_orphans.bash"), load("src_main/reap_pytest_orphans.bash"), reaper_map),
        ("leg", load("src_f694/canopy_verify_instance.bash"), load("src_main/canopy_verify_instance.bash"), leg_map),
    ):
        bad = []
        for n in range(1, len(a)):
            m = mp(n)
            if m is None:
                continue
            if a[n - 1] != b[m - 1]:
                bad.append(n)
        print(f"map sanity {name}: {len(bad)} unequal mapped lines {bad[:20]}")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
