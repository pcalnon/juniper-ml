#!/usr/bin/env python3
# Archived 2026-10-26: Phase 16 review, round 6, Lane 16P-R6B (adversarial on round 5's changes, the provenance refs, the trio and the landing) (lane 'b').
# Its own probe, copied from the lane's tmpfs scratch path 'probes/p07_reaper_view.py'; content unchanged below this header.
# Paths and ports inside are the lane's own. Archived by util/ad-hoc/2026-10-24_archive_phase16_lane_probes.py.
"""Lane 16P-R6B probe p07: what util/reap_pytest_orphans.bash (at 78e5fd8f) would decide for each
listener on the trio's and the legs' ports -- WITHOUT running it, signalling or contacting anything.

Reads ../out/ss_listeners.txt (ss -ltnpH output), /proc/<pid>/{cmdline,status,cwd} and the *.pid
files under the reaper's two roots (find -maxdepth 3, as reaper:103). Prints, per pid, only
booleans, pids, the parent's pattern booleans and the working directory -- never a command line.

The reaper's tests (reaper:161, :108-119, :207-214):
  candidate  cmdline =~ /python/ and (/JuniperC[a-z0-9]+/ or /Juniper\\/worktrees\\//)
  protected  pid in a *.pid under a root (P1), or cmdline contains a root (P2)
  orphan     ppid == 1, or ppid is the user's `systemd --user`, or ppid is gone
"""
import os
import re
from pathlib import Path

OUT = Path(__file__).resolve().parent.parent / "out"
HOME = Path.home()
ROOTS = [str(HOME / ".local/state/juniper-experiments"), "/tmp/juniper-e2e"]


def cmdline(pid):
    try:
        with open(f"/proc/{pid}/cmdline", "rb") as fh:
            return fh.read().replace(b"\0", b" ").decode("utf-8", "replace")
    except OSError:
        return None


def ppid_of(pid):
    try:
        with open(f"/proc/{pid}/status", encoding="utf-8") as fh:
            for ln in fh:
                if ln.startswith("PPid:"):
                    return int(ln.split()[1])
    except OSError:
        return None


protected_pids = {}
for root in ROOTS:
    if not os.path.isdir(root):
        print(f"root {root}: absent")
        continue
    n = 0
    base_depth = root.rstrip("/").count("/")
    for dirpath, dirnames, filenames in os.walk(root):
        depth = dirpath.rstrip("/").count("/") - base_depth
        if depth >= 3:
            dirnames[:] = []
        for fn in filenames:
            if fn.endswith(".pid") and depth < 3:
                n += 1
                try:
                    with open(os.path.join(dirpath, fn), encoding="utf-8") as fh:
                        first = fh.readline().strip()
                except OSError:
                    continue
                if first.isdigit():
                    protected_pids.setdefault(int(first), []).append(os.path.relpath(os.path.join(dirpath, fn), root))
    print(f"root {root.replace(str(HOME), '~')}: {n} *.pid files at depth <= 3")

listeners = []
with open(OUT / "ss_listeners.txt", encoding="utf-8") as fh:
    for ln in fh:
        port = ln.split()[3].rsplit(":", 1)[1]
        for pid in sorted(set(re.findall(r"pid=(\d+)", ln))):
            listeners.append((port, int(pid)))

for port, pid in sorted(listeners):
    c = cmdline(pid)
    if c is None:
        print(f":{port} pid {pid}: gone")
        continue
    is_py = "python" in c
    env_hit = bool(re.search(r"JuniperC[a-z0-9]+", c))
    wt_hit = "Juniper/worktrees/" in c
    candidate = is_py and (env_hit or wt_hit)
    p1 = pid in protected_pids
    p2 = any(r in c for r in ROOTS)
    pp = ppid_of(pid)
    pc = cmdline(pp) if pp else None
    parent_is_user_systemd = bool(pc) and "systemd" in pc and "--user" in pc
    orphan = pp == 1 or parent_is_user_systemd or pc is None
    try:
        cwd = os.readlink(f"/proc/{pid}/cwd").replace(str(HOME), "~")
    except OSError:
        cwd = "?"
    verdict = "REAPABLE" if (candidate and not (p1 or p2) and orphan) else "safe"
    print(f":{port} pid {pid} ppid {pp} parent=systemd--user:{parent_is_user_systemd} | python:{is_py} "
          f"JuniperC-env:{env_hit} worktree-path:{wt_hit} -> candidate:{candidate} | P1-pidfile:{p1} "
          f"P2-root-in-cmdline:{p2} | orphan:{orphan} => {verdict} | cwd {cwd}")
