#!/usr/bin/env python3
# Archived 2026-10-26: Phase 16 review, round 7, Lane 16P-R7A (replay and re-derivation of round 6's pass, records and probes) (lane 'a').
# Its own probe, copied from the lane's tmpfs scratch path 'p03_reaper_view.py'; content unchanged below this header.
# Paths and ports inside are the lane's own. Archived by util/ad-hoc/2026-10-24_archive_phase16_lane_probes.py.
"""Lane 16P-R7A probe: apply util/reap_pytest_orphans.bash's tests READ-ONLY to given listener pids.

Emulates, at 9c285e55:
  :89      E2E_RUN_DIR="${JUNIPER_E2E_RUN_DIR:-${TMPDIR:-/tmp}/juniper-e2e}"
  :88      EXP_RUN_ROOT="${JUNIPER_EXP_RUN_ROOT:-${HOME:-}/.local/state/juniper-experiments}"
  :93-105  P1: pids read (first line) from *.pid files at find -maxdepth 3 under both roots
  :108-119 P2: the cmdline (NUL -> space) contains a root
  :123-129 SYSTEMD_USER_PID: first `ps -eo pid=,user=,cmd=` line of this user matching /systemd --user/
  :159-162 candidate: `$2 == me && /python/ && (/JuniperC[a-z0-9]+/ || /Juniper\\/worktrees\\//)` on the ps line
  :207-214 orphan: ppid == 1, or ppid == SYSTEMD_USER_PID, or /proc/<ppid> absent

Prints booleans, pids, counts and the run-dir variants only: never a command line, never an environment value
(the two leg variables are printed by a separate probe). Kills nothing, signals nothing, contacts nothing.

usage: p03_reaper_view.py <pid> [<pid> ...]
"""

import getpass
import os
import re
import subprocess
import sys


def ps_lines():
    out = subprocess.run(["ps", "-eo", "pid=,user=,cmd="], capture_output=True, text=True, check=True).stdout
    return out.splitlines()


def pidfile_pids(root):
    """find <root> -maxdepth 3 -type f -name '*.pid', first line numeric."""
    found = set()
    nfiles = 0
    if not root or not os.path.isdir(root):
        return found, nfiles, False
    base = root.rstrip("/").count("/")
    for dirpath, dirnames, filenames in os.walk(root):
        depth = dirpath.rstrip("/").count("/") - base
        if depth >= 3:
            dirnames[:] = []
        for fn in filenames:
            if depth + 1 > 3:
                continue
            if not fn.endswith(".pid"):
                continue
            p = os.path.join(dirpath, fn)
            if not os.path.isfile(p) or os.path.islink(p) and not os.path.isfile(p):
                continue
            nfiles += 1
            try:
                with open(p, encoding="utf-8", errors="replace") as fh:
                    first = fh.readline().strip()
            except OSError:
                continue
            if re.fullmatch(r"[0-9]+", first):
                found.add(first)
    return found, nfiles, True


def main():
    pids = sys.argv[1:]
    me = getpass.getuser()
    lines = ps_lines()
    # :123-129
    sd_pid = ""
    for ln in lines:
        f = ln.split(None, 2)
        if len(f) >= 2 and f[1] == me and re.search(r"systemd --user", ln):
            sd_pid = f[0]
            break
    print(f"me-is-set={bool(me)} SYSTEMD_USER_PID(as the reaper resolves it)={sd_pid}")
    home = os.environ.get("HOME", "")
    exp_root = home + "/.local/state/juniper-experiments"
    scratch = "/tmp/claude-1000/-home-pcalnon-Development-python-Juniper-juniper-ml/1bb096b9-4c2f-4b8b-b51c-06c3dad5e03f/scratchpad/lane16PR7A"
    e2e_variants = {
        "TMPDIR unset or /tmp": "/tmp/juniper-e2e",
        "TMPDIR=<scratch>": scratch + "/juniper-e2e",
    }
    p1_exp, n_exp, exp_exists = pidfile_pids(exp_root)
    print(f"EXP_RUN_ROOT exists={exp_exists} pidfiles(maxdepth 3)={n_exp}")
    p1_e2e = {}
    for label, d in e2e_variants.items():
        s, n, ex = pidfile_pids(d)
        p1_e2e[label] = s
        print(f"E2E_RUN_DIR[{label}] exists={ex} pidfiles(maxdepth 3)={n}")
    byid = {}
    for ln in lines:
        f = ln.split(None, 2)
        if f:
            byid[f[0]] = ln
    cand_re = re.compile(r"JuniperC[a-z0-9]+|Juniper/worktrees/")
    for pid in pids:
        ln = byid.get(pid)
        if ln is None:
            print(f"pid {pid}: not in ps")
            continue
        f = ln.split(None, 2)
        candidate = f[1] == me and ("python" in ln) and bool(cand_re.search(ln))
        has_canopy1 = "JuniperCanopy1" in ln
        has_cascor1 = "JuniperCascor1" in ln
        with open(f"/proc/{pid}/status", encoding="utf-8") as fh:
            ppid = next((x.split()[1] for x in fh if x.startswith("PPid:")), "")
        orphan = ppid == "1" or (sd_pid != "" and ppid == sd_pid) or not os.path.isdir(f"/proc/{ppid}")
        with open(f"/proc/{pid}/cmdline", "rb") as fh:
            cmd = fh.read().replace(b"\0", b" ").decode("utf-8", "replace")
        p2_exp = bool(exp_root) and exp_root in cmd
        res = []
        for label, d in e2e_variants.items():
            p1 = pid in p1_exp or pid in p1_e2e[label]
            p2 = p2_exp or (d in cmd)
            reapable = candidate and not (p1 or p2) and orphan
            res.append(f"[{label}: P1={p1} P2={p2} reapable={reapable}]")
        print(f"pid {pid}: candidate_161={candidate} JuniperCanopy1={has_canopy1} JuniperCascor1={has_cascor1} ppid={ppid} ppid_is_systemd_user={ppid == sd_pid} orphan={orphan} " + " ".join(res))
    return 0


if __name__ == "__main__":
    sys.exit(main())
