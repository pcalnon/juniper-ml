#!/usr/bin/env python3
# Archived 2026-11-01: Phase 16 review, round 22, Lane 16P-R22B (adversarial on round 21's changes: the trio-stop copies' retention, the bar on the drivers' defaults and the menu, the reply and the stop, diff -q -Z, items 25 and 28 and the legs' backends, the texts once written for a live trio, O13 and its pulls' sweeps, the demo legs' copy, the records, the banners and the landing) (lane 'b').
# Its own probe, copied from the lane's scratch path 'p04_legs_state.py'; content unchanged below this header.
# Paths and ports inside are the lane's own. Archived by util/ad-hoc/2026-10-24_archive_phase16_lane_probes.py.
"""Lane 16P-R22B p04: the four legs' state, read narrowly.

For each leg pid: its cwd, fd 1 and fd 2 targets, its start time, and only the two environ variables the brief
allows (JUNIPER_CANOPY_JUNIPER_DATA_URL, JUNIPER_CANOPY_DEMO_MODE). Then each guard file's first line, and stat
(never a read) of each leg's /tmp log and of the guard directory's files. Prints no command line and no other
variable.
"""
import datetime as dt
import os

LEGS = {8052: 2902773, 8053: 2913427, 8058: 2913613, 8059: 2913899}
ALLOWED = ("JUNIPER_CANOPY_JUNIPER_DATA_URL", "JUNIPER_CANOPY_DEMO_MODE")
GUARD_DIR = os.path.expanduser("~/.local/state/juniper-experiments/e2e-legs-2026-10-10")
TRIO_GUARD = os.path.expanduser("~/.local/state/juniper-experiments/e2e-trio-2026-09-22")


def utc(ts):
    return dt.datetime.fromtimestamp(ts, dt.timezone.utc).strftime("%Y-%m-%dT%H:%M:%S.%fZ")


def main():
    clk = os.sysconf("SC_CLK_TCK")
    with open("/proc/stat", encoding="ascii") as fh:
        btime = next(int(ln.split()[1]) for ln in fh if ln.startswith("btime"))
    for port, pid in LEGS.items():
        base = f"/proc/{pid}"
        cwd = os.readlink(base + "/cwd")
        fd1 = os.readlink(base + "/fd/1")
        fd2 = os.readlink(base + "/fd/2")
        with open(base + "/stat", encoding="ascii") as fh:
            start_ticks = int(fh.read().rsplit(")", 1)[1].split()[19])
        start = utc(btime + start_ticks / clk)
        with open(base + "/environ", "rb") as fh:
            env = dict(kv.split(b"=", 1) for kv in fh.read().split(b"\0") if b"=" in kv)
        shown = {k: env.get(k.encode(), b"<unset>").decode() for k in ALLOWED}
        del env
        print(f":{port} pid={pid} start={start} cwd={cwd} fd1={fd1} fd2={fd2} {shown}")
        guard = os.path.join(GUARD_DIR, f"canopy-{port}.pid")
        if os.path.exists(guard):
            with open(guard, encoding="ascii") as fh:
                first = fh.readline().strip()
            print(f"   guard {guard}: first line {first} (matches pid: {first == str(pid)})")
        else:
            print(f"   guard {guard}: ABSENT")
        log = f"/tmp/juniper-e2e/canopy-{port}.log"
        st = os.stat(log)
        print(f"   {log}: size={st.st_size} atime={utc(st.st_atime)} mtime={utc(st.st_mtime)} ctime={utc(st.st_ctime)}")
    print("legs guard dir:", sorted(os.listdir(GUARD_DIR)))
    print("trio guard dir:", sorted(os.listdir(TRIO_GUARD)) if os.path.isdir(TRIO_GUARD) else "ABSENT",
          "mtime", utc(os.stat(TRIO_GUARD).st_mtime) if os.path.isdir(TRIO_GUARD) else "")
    for name in sorted(os.listdir(GUARD_DIR)):
        st = os.stat(os.path.join(GUARD_DIR, name))
        print(f"   {name}: size={st.st_size} atime={utc(st.st_atime)} mtime={utc(st.st_mtime)} ctime={utc(st.st_ctime)}")


if __name__ == "__main__":
    main()
