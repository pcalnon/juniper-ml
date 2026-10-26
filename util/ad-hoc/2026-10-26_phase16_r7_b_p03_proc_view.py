#!/usr/bin/env python3
# Archived 2026-10-26: Phase 16 review, round 7, Lane 16P-R7B (adversarial on round 6's changes: the reaper rule, the trio, the holders and the landing) (lane 'b').
# Its own probe, copied from the lane's tmpfs scratch path 'p03_proc_view.py'; content unchanged below this header.
# Paths and ports inside are the lane's own. Archived by util/ad-hoc/2026-10-24_archive_phase16_lane_probes.py.
"""Lane 16P-R7B probe p03: read-only view of the trio and the four legs.

Prints, per pid: port, ppid, whether ppid is the user's `systemd --user` (boolean), start time, cwd,
whether the cmdline matches the reaper's :161 candidate filter (boolean), whether it contains
`/tmp/juniper-e2e` or the experiment root (P2, boolean), and, for the four legs only, the two
variables the brief allows from /proc/<pid>/environ. Never prints a command line or any other
environment value."""
import os
import re
import subprocess

PORTS = {"8051": 2858037, "8101": 2856834, "8202": 2857489,
         "8052": 2902773, "8053": 2913427, "8058": 2913613, "8059": 2913899}
LEGS = {"8052", "8053", "8058", "8059"}
ALLOWED_ENV = ("JUNIPER_CANOPY_JUNIPER_DATA_URL", "JUNIPER_CANOPY_DEMO_MODE")
HOME = os.path.expanduser("~")
EXP_ROOT = HOME + "/.local/state/juniper-experiments"


def status_field(pid, key):
    with open(f"/proc/{pid}/status", encoding="utf-8") as fh:
        for line in fh:
            if line.startswith(key + ":"):
                return line.split(":", 1)[1].strip()
    return None


def cmdline(pid):
    with open(f"/proc/{pid}/cmdline", "rb") as fh:
        return fh.read().replace(b"\0", b" ").decode("utf-8", "replace")


def is_systemd_user(pid):
    try:
        c = cmdline(pid)
    except OSError:
        return False
    return "systemd" in c and "--user" in c


for port, pid in PORTS.items():
    if not os.path.isdir(f"/proc/{pid}"):
        print(port, pid, "GONE")
        continue
    ppid = status_field(pid, "PPid")
    lstart = subprocess.run(["ps", "-o", "lstart=", "-p", str(pid)], capture_output=True, text=True).stdout.strip()
    cwd = os.readlink(f"/proc/{pid}/cwd")
    c = cmdline(pid)
    cand = ("python" in c) and (re.search(r"JuniperC[a-z0-9]+", c) is not None or "Juniper/worktrees/" in c)
    p2_e2e = "/tmp/juniper-e2e" in c
    p2_exp = EXP_ROOT in c
    exe_deleted = os.readlink(f"/proc/{pid}/exe").endswith(" (deleted)")
    print(f"{port} pid={pid} ppid={ppid} ppid_is_systemd_user={is_systemd_user(ppid)} start='{lstart}' cwd={cwd}")
    print(f"     candidate_161={cand} p2_tmp_e2e={p2_e2e} p2_exp_root={p2_exp} exe_deleted={exe_deleted}")
    if port in LEGS:
        with open(f"/proc/{pid}/environ", "rb") as fh:
            env = fh.read().split(b"\0")
        vals = {}
        for kv in env:
            k, _, v = kv.partition(b"=")
            k = k.decode("utf-8", "replace")
            if k in ALLOWED_ENV:
                vals[k] = v.decode("utf-8", "replace")
        print("     env:", {k: vals.get(k, "<unset>") for k in ALLOWED_ENV})
