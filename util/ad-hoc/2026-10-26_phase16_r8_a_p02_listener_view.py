#!/usr/bin/env python3
# Archived 2026-10-26: Phase 16 review, round 8, Lane 16P-R8A (replay and re-derivation of round 7's pass, records, probes and gate helpers) (lane 'a').
# Its own probe, copied from the lane's scratch path 'p02_listener_view.py'; content unchanged below this header.
# Paths and ports inside are the lane's own. Archived by util/ad-hoc/2026-10-24_archive_phase16_lane_probes.py.
"""Lane 16P-R8A probe 02: the seven listeners as util/reap_pytest_orphans.bash (f694a450) and the two
pattern killers would see them. READ-ONLY. Prints booleans, pids, times and working directories only:
never a command line, never an environment value.

Mirrors the reaper's :88-89 (roots), :93-105 (pid files, maxdepth 3, first line, digits only), :108-119
(P1, P2), :123-129 (the user's `systemd --user` pid, first in pid order), :161 (candidate filter) and
:207-214 (orphan test). Also `util/kill_all_pythons.bash:4` (any ps line holding "python") and
`util/juniper_worker_kill.bash:4` (ps line holding "juniper" and the user name, not "grep").
"""

import os
import re
import subprocess
from pathlib import Path

PORTS = {8101: "trio data", 8202: "trio cascor", 8051: "trio canopy", 8052: "leg merge svc", 8058: "leg merge demo", 8053: "leg parent svc", 8059: "leg parent demo"}
HOME = str(Path.home())
EXP_ROOT = HOME + "/.local/state/juniper-experiments"
TMP_E2E = "/tmp/juniper-e2e"
SYSTEMD_USER_PAT = "systemd " + "--user"
LEG_DATA_SVC = "http://127.0.0.1:" + "8101"
LEG_DATA_DEMO = "http://127.0.0.1:" + "9"


def listeners():
    out = subprocess.run(["ss", "-ltnpH"], capture_output=True, text=True, check=False).stdout
    res = {}
    for line in out.splitlines():
        parts = line.split()
        if len(parts) < 4:
            continue
        local = parts[3]
        m = re.search(r":(\d+)$", local)
        if not m:
            continue
        port = int(m.group(1))
        if port in PORTS:
            res.setdefault(port, set()).update(int(p) for p in re.findall(r"pid=(\d+)", line))
    return res


def cmdline(pid):
    try:
        return Path(f"/proc/{pid}/cmdline").read_bytes().replace(b"\0", b" ").decode("utf-8", "replace").strip()
    except OSError:
        return None


def status_field(pid, key):
    try:
        for line in Path(f"/proc/{pid}/status").read_text().splitlines():
            if line.startswith(key + ":"):
                return line.split(":", 1)[1].strip()
    except OSError:
        return None
    return None


def systemd_user_pid():
    me = os.getuid()
    pids = sorted(int(d) for d in os.listdir("/proc") if d.isdigit())
    for pid in pids:
        uid = status_field(pid, "Uid")
        if uid is None or int(uid.split()[0]) != me:
            continue
        c = cmdline(pid)
        if c and SYSTEMD_USER_PAT in c:
            return pid
    return None


def pidfiles(root):
    found = {}
    rp = Path(root)
    if not rp.is_dir():
        return found
    base_depth = len(rp.parts)
    for dirpath, dirnames, filenames in os.walk(rp):
        depth = len(Path(dirpath).parts) - base_depth
        if depth >= 2:
            # like `find -maxdepth 3`: list directories at depth 0..2 only (their files sit at depth 1..3)
            dirnames[:] = []
        for fn in filenames:
            if not fn.endswith(".pid"):
                continue
            if depth + 1 > 3:
                continue
            fp = Path(dirpath) / fn
            if not fp.is_file() or fp.is_symlink():
                continue
            try:
                with fp.open(encoding="utf-8", errors="replace") as fh:
                    first = fh.readline().rstrip("\n")
            except OSError:
                continue
            if re.fullmatch(r"[0-9]+", first):
                found.setdefault(int(first), []).append(str(fp))
    return found


def environ_two(pid):
    want = {"JUNIPER_CANOPY_JUNIPER_DATA_URL": None, "JUNIPER_CANOPY_DEMO_MODE": None}
    try:
        raw = Path(f"/proc/{pid}/environ").read_bytes().split(b"\0")
    except OSError:
        return want
    for item in raw:
        k, _, v = item.partition(b"=")
        ks = k.decode("utf-8", "replace")
        if ks in want:
            want[ks] = v.decode("utf-8", "replace")
    return want


def main():
    sd = systemd_user_pid()
    print(f"reaper SYSTEMD_USER_PID (first {SYSTEMD_USER_PAT!r} of this uid, pid order): {sd}")
    exp = pidfiles(EXP_ROOT)
    tmp = pidfiles(TMP_E2E)
    print(f"experiment root pid files with a digits-only first line: {sum(len(v) for v in exp.values())}; /tmp/juniper-e2e: {sum(len(v) for v in tmp.values())}")
    ls = listeners()
    for port in PORTS:
        pids = sorted(ls.get(port, []))
        if len(pids) != 1:
            print(f":{port} {PORTS[port]}: listener pids {pids}")
            continue
        pid = pids[0]
        c = cmdline(pid) or ""
        ppid = int(status_field(pid, "PPid") or -1)
        lstart = subprocess.run(["ps", "-o", "lstart=", "-p", str(pid)], capture_output=True, text=True, check=False).stdout.strip()
        try:
            cwd = os.readlink(f"/proc/{pid}/cwd")
        except OSError:
            cwd = "?"
        line = f"{pid} pcalnon {c}"
        cand = ("python" in line) and (re.search(r"JuniperC[a-z0-9]+", line) is not None or "Juniper/worktrees/" in line)
        p1_exp = pid in exp
        p1_tmp = pid in tmp
        p2_exp = EXP_ROOT in c
        p2_tmp = TMP_E2E in c
        orphan = ppid == 1 or (sd is not None and ppid == sd) or not Path(f"/proc/{ppid}").exists()
        reap_default = cand and not (p1_exp or p1_tmp or p2_exp or p2_tmp) and orphan
        reap_exp_only = cand and not (p1_exp or p2_exp) and orphan
        kap = "python" in line
        jwk = ("juniper" in line) and ("pcalnon" in line) and ("grep" not in line)
        print(f":{port} {PORTS[port]}: pid={pid} ppid={ppid} ppid_is_systemd_user={ppid == sd} start='{lstart}' cwd={cwd}")
        print(f"    candidate_161={cand} P1_exp_root={p1_exp} {exp.get(pid, [])} P1_tmp_e2e={p1_tmp} P2_exp={p2_exp} P2_tmp={p2_tmp} orphan={orphan}")
        print(f"    reapable(TMPDIR unset)={reap_default} reapable(run dir elsewhere, exp root default)={reap_exp_only} kill_all_pythons_matches={kap} juniper_worker_kill_matches={jwk}")
        if port in (8052, 8053, 8058, 8059):
            env = environ_two(pid)
            du = env["JUNIPER_CANOPY_JUNIPER_DATA_URL"]
            dm = env["JUNIPER_CANOPY_DEMO_MODE"]
            print(f"    data_url_is_trio_8101={du == LEG_DATA_SVC} data_url_is_port_9={du == LEG_DATA_DEMO} demo_mode_is_0={dm == '0'} demo_mode_is_1={dm == '1'}")


if __name__ == "__main__":
    main()
