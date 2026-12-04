#!/usr/bin/env python3
"""Evaluate the two residues of the juniper-ml#2752 incident before anything is removed (read-only).

Project: juniper-ml
Sub-Project: ad-hoc tooling
Author: Paul Calnon
Created: 2026-12-03
Status: ad-hoc -- investigation (R5 of the LMU x equities study follow-ups, juniper-ml#2752)
Retire when: RETAINED -- ad-hoc scripts are kept as provenance of record (Overtoad policy 2026-08-25)
Related: util/experiment_stack.bash, tests/test_run_suite.py (GrafanaBridgeToggleTest), juniper-ml#2752

The Overtoad's rulings (2026-12-03):
  * the leaked process may be killed if it is stalled, stuck or not performing work, and/or not referenced by any
    other process, its parent and any children included;
  * the test's stray run directory may be removed once it is verified to be no longer used, needed or referenced.

    python3 util/ad-hoc/2026-12-03_r5_residue_evaluation.py pid PID [--interval SECONDS]
    python3 util/ad-hoc/2026-12-03_r5_residue_evaluation.py dir PATH

This script only READS /proc and the filesystem: it sends no signal and removes nothing. Process environments on
this host hold API tokens, so only the four run-scoped launch variables are ever printed from an environ.
"""

from __future__ import annotations

import os
import re
import subprocess
import sys
import time
from pathlib import Path

RUN_KEYS = ("JUNIPER_DATA_STORAGE_PATH", "JUNIPER_CASCOR_SNAPSHOTS_DIR", "JUNIPER_CASCOR_LOG_DIR", "JUNIPER_RECURRENCE_SNAPSHOTS_DIR")
RUN_ROOT = Path.home() / ".local" / "state" / "juniper-experiments"


def read(path: Path, default: str = "") -> str:
    try:
        return path.read_text(errors="replace")
    except OSError:
        return default


def readlink(path: Path) -> str:
    try:
        return os.readlink(path)
    except OSError:
        return ""


def proc_pids() -> "list[int]":
    return sorted(int(name) for name in os.listdir("/proc") if name.isdigit())


def cmdline(pid: int) -> str:
    try:
        return Path(f"/proc/{pid}/cmdline").read_bytes().replace(b"\0", b" ").decode(errors="replace").strip()
    except OSError:
        return ""


def stat_fields(pid: int) -> "list[str]":
    raw = read(Path(f"/proc/{pid}/stat"))
    if not raw:
        return []
    # comm may hold spaces and parentheses: split after the LAST ')'.
    head, _, tail = raw.rpartition(")")
    return [head.split("(", 1)[0].strip(), head.split("(", 1)[1]] + tail.split()


def status_map(pid: int) -> "dict[str, str]":
    out = {}
    for line in read(Path(f"/proc/{pid}/status")).splitlines():
        key, _, value = line.partition(":")
        out[key.strip()] = value.strip()
    return out


def io_map(pid: int) -> "dict[str, int]":
    out = {}
    for line in read(Path(f"/proc/{pid}/io")).splitlines():
        key, _, value = line.partition(":")
        if value.strip().isdigit():
            out[key.strip()] = int(value)
    return out


def run_keys(pid: int) -> "dict[str, str]":
    try:
        raw = Path(f"/proc/{pid}/environ").read_bytes()
    except OSError:
        return {}
    out = {}
    for entry in raw.split(b"\0"):
        key, _, value = entry.partition(b"=")
        name = key.decode(errors="replace")
        if name in RUN_KEYS:
            out[name] = value.decode(errors="replace")
    return out


def sample(pid: int) -> "dict[str, int]":
    fields = stat_fields(pid)
    status = status_map(pid)
    io = io_map(pid)
    # stat: [pid, comm, state(2), ppid(3) ... utime(13), stime(14)] counting from 0 with pid at 0.
    return {
        "utime": int(fields[13]) if len(fields) > 14 else -1,
        "stime": int(fields[14]) if len(fields) > 14 else -1,
        "voluntary_ctxt_switches": int(status.get("voluntary_ctxt_switches", "-1")),
        "nonvoluntary_ctxt_switches": int(status.get("nonvoluntary_ctxt_switches", "-1")),
        "rchar": io.get("rchar", -1),
        "wchar": io.get("wchar", -1),
        "syscr": io.get("syscr", -1),
        "syscw": io.get("syscw", -1),
    }


def socket_peers(pid: int) -> "list[str]":
    """ss lines naming the pid (unix and inet), with the peer columns kept."""
    lines = []
    for args in (["ss", "-xap"], ["ss", "-tuanp"]):
        try:
            out = subprocess.run(args, capture_output=True, text=True, timeout=30).stdout
        except (OSError, subprocess.SubprocessError):
            continue
        lines += [line for line in out.splitlines() if re.search(rf"pid={pid}\b", line)]
    return lines


def references_to_pid(pid: int) -> "list[str]":
    found = []
    word = re.compile(rf"(?<!\d){pid}(?!\d)")
    for other in proc_pids():
        if other == pid or other == os.getpid():
            continue
        line = cmdline(other)
        if word.search(line):
            found.append(f"cmdline of pid {other}: {line[:200]}")
        if status_map(other).get("TracerPid") == str(pid):
            found.append(f"pid {other} is traced by {pid}")
    if RUN_ROOT.is_dir():
        for pidfile in RUN_ROOT.glob("**/*.pid"):
            if read(pidfile).strip() == str(pid):
                found.append(f"pidfile {pidfile}")
    return found


def evaluate_pid(pid: int, interval: float) -> int:
    base = Path(f"/proc/{pid}")
    if not base.exists():
        print(f"pid {pid}: not running")
        return 0
    fields = stat_fields(pid)
    status = status_map(pid)
    ppid = int(fields[3])
    print(f"pid {pid}: {cmdline(pid)}")
    print(f"  state={fields[2]} ppid={ppid} ({cmdline(ppid)[:80]}) pgid={fields[4]} sid={fields[5]} tty_nr={fields[6]} threads={status.get('Threads')} TracerPid={status.get('TracerPid')}")
    hz = os.sysconf("SC_CLK_TCK")
    boot = float(read(Path("/proc/uptime")).split()[0])
    print(f"  elapsed={boot - int(fields[21]) / hz:.0f}s uid={status.get('Uid', '').split()[:1]}")
    print(f"  cwd={readlink(base / 'cwd')}")
    print(f"  cgroup={read(base / 'cgroup').strip()}")
    for key, value in run_keys(pid).items():
        print(f"  env {key}={value}")
    tasks = sorted(int(t) for t in os.listdir(base / "task"))
    for tid in tasks:
        tstat = stat_fields(tid) if Path(f"/proc/{tid}").exists() else []
        wchan = read(base / "task" / str(tid) / "wchan").strip() or "-"
        print(f"  thread {tid}: state={tstat[2] if tstat else '?'} wchan={wchan}")
    children = [other for other in proc_pids() if (f := stat_fields(other)) and len(f) > 3 and f[3] == str(pid)]
    task_children = sorted({c for tid in tasks for c in read(base / "task" / str(tid) / "children").split()})
    print(f"  children (by ppid)={children or 'none'} (by task/*/children)={task_children or 'none'}")
    fd_types: "dict[str, int]" = {}
    files = []
    for fd in sorted(os.listdir(base / "fd"), key=int):
        target = readlink(base / "fd" / fd)
        kind = target.split(":", 1)[0] if target.startswith(("socket:", "pipe:", "anon_inode:")) else "file"
        fd_types[kind] = fd_types.get(kind, 0) + 1
        if kind == "file":
            files.append((fd, target))
    print(f"  fds by type={fd_types}")
    for fd, target in files:
        try:
            st = os.stat(target)
            stamp = time.strftime("%Y-%m-%dT%H:%M:%SZ", time.gmtime(st.st_mtime))
            print(f"    fd {fd} -> {target} (size {st.st_size}, mtime {stamp})")
        except OSError:
            print(f"    fd {fd} -> {target}")
    peers = socket_peers(pid)
    print(f"  sockets via ss ({len(peers)}):")
    for line in peers:
        print(f"    {' '.join(line.split())[:220]}")
    first = sample(pid)
    time.sleep(interval)
    if not base.exists():
        print(f"  pid {pid} exited during the {interval:.0f}s sample")
        return 0
    second = sample(pid)
    deltas = {key: second[key] - first[key] for key in first}
    print(f"  activity over {interval:.0f}s: " + " ".join(f"{k}+{v}" for k, v in deltas.items()))
    print(f"  totals: utime={second['utime']} stime={second['stime']} ticks (HZ={hz}) rchar={second['rchar']} wchar={second['wchar']}")
    refs = references_to_pid(pid)
    print(f"  references to {pid} ({len(refs)}):")
    for ref in refs:
        print(f"    {ref}")
    return 0


def evaluate_dir(path: Path) -> int:
    path = path.expanduser()
    if not path.exists():
        print(f"{path}: does not exist")
        return 0
    real = str(path.resolve())
    print(f"{path} (resolves to {real})")
    for entry in sorted(path.rglob("*")):
        st = entry.lstat()
        stamp = time.strftime("%Y-%m-%dT%H:%M:%SZ", time.gmtime(st.st_mtime))
        print(f"  {entry.relative_to(path)}  size={st.st_size} mtime={stamp}")
        if entry.is_file() and st.st_size <= 4096:
            print("    | " + read(entry)[:400].replace("\n", "\n    | "))
    users = []
    for pid in proc_pids():
        base = Path(f"/proc/{pid}")
        targets = [readlink(base / "cwd"), readlink(base / "root")]
        try:
            targets += [readlink(base / "fd" / fd) for fd in os.listdir(base / "fd")]
        except OSError:
            # Another user's process, or one that exited since proc_pids(): its fds cannot be listed, so only its
            # cwd, root and command line are compared below.
            pass
        if any(t == real or t.startswith(real + "/") for t in targets if t) or real in cmdline(pid):
            users.append(f"pid {pid}: {cmdline(pid)[:160]}")
    print(f"  processes using or naming it ({len(users)}):")
    for user in users:
        print(f"    {user}")
    name = path.name
    mentions = []
    for root in (RUN_ROOT, Path(os.environ.get("XDG_RUNTIME_DIR", "/nonexistent")) / "juniper-experiments"):
        if not root.is_dir():
            continue
        for candidate in root.rglob("*"):
            if candidate == path or path in candidate.parents or not candidate.is_file():
                continue
            if candidate.stat().st_size > 4 * 1024 * 1024:
                continue
            if name in candidate.name or name in read(candidate):
                mentions.append(str(candidate))
    print(f"  files under the run root / lock root that name {name!r} ({len(mentions)}):")
    for mention in mentions:
        print(f"    {mention}")
    return 0


def main(argv: "list[str]") -> int:
    if len(argv) >= 2 and argv[0] == "pid":
        interval = float(argv[argv.index("--interval") + 1]) if "--interval" in argv else 30.0
        return evaluate_pid(int(argv[1]), interval)
    if len(argv) >= 2 and argv[0] == "dir":
        return evaluate_dir(Path(argv[1]))
    print(__doc__)
    return 2


if __name__ == "__main__":
    sys.exit(main(sys.argv[1:]))
