#!/usr/bin/env python3
# Archived 2026-10-26: Phase 16 review, round 6, Lane 16P-R6A (replay and re-derivation of round 5's pass, records and probes) (lane 'a').
# Its own probe, copied from the lane's tmpfs scratch path 'p05_proc_bools.py'; content unchanged below this header.
# Paths and ports inside are the lane's own. Archived by util/ad-hoc/2026-10-24_archive_phase16_lane_probes.py.
"""Lane 16P-R6A probe 05: booleans about processes, never printing a command line.

Usage:
  p05_proc_bools.py systemd-user          -> pids (ascending) of this user's processes whose space-joined cmdline
                                             contains "systemd --user" (the reaper's resolve_user_systemd_pid picks
                                             the first line of `ps -eo pid=,user=,cmd=` that matches, i.e. the lowest)
  p05_proc_bools.py check <pid> [<pid>...] -> for each pid: the reaper's candidate filter (:161) on "pid user cmd",
                                             its P2 key against both run roots, and some named-pattern booleans
Only booleans, pids and counts are printed.
"""
import os
import pwd
import re
import sys
from pathlib import Path

ME = pwd.getpwuid(os.getuid()).pw_name
HOME = os.environ.get("HOME", "")
EXP_RUN_ROOT = HOME + "/.local/state/juniper-experiments"
E2E_RUN_DIR = "/tmp/juniper-e2e"  # the reaper's default with TMPDIR unset


def cmdline(pid: int) -> str:
    raw = Path(f"/proc/{pid}/cmdline").read_bytes()
    return raw.replace(b"\0", b" ").decode("utf-8", "replace").strip()


def owner(pid: int) -> str:
    return pwd.getpwuid(os.stat(f"/proc/{pid}").st_uid).pw_name


def main() -> int:
    mode = sys.argv[1]
    if mode == "systemd-user":
        hits = []
        for d in sorted((int(p) for p in os.listdir("/proc") if p.isdigit())):
            try:
                if owner(d) == ME and "systemd --user" in cmdline(d):
                    hits.append(d)
            except (OSError, KeyError):
                continue
        print("systemd --user pids (ascending):", hits)
        return 0
    for p in sys.argv[2:]:
        pid = int(p)
        c = cmdline(pid)
        line = f"{pid} {owner(pid)} {c}"
        cand = owner(pid) == ME and "python" in line and (re.search(r"JuniperC[a-z0-9]+", line) is not None or "Juniper/worktrees/" in line)
        p2_exp = EXP_RUN_ROOT in c
        p2_e2e = E2E_RUN_DIR in c
        print(
            f"pid={pid} candidate_filter_161={cand} P2_exp_root={p2_exp} P2_e2e_root={p2_e2e} "
            f"has_uvicorn={'uvicorn' in c} has_JuniperCascor1={'JuniperCascor1' in c} "
            f"has_JuniperCanopy1={'JuniperCanopy1' in c} has_python={'python' in c} "
            f"has_main_py={'main.py' in c} has_juniper_data={'juniper_data' in c} "
            f"has_python3_13={'python3.13' in c} has_python3_14={'python3.14' in c}"
        )
    return 0


if __name__ == "__main__":
    sys.exit(main())
