#!/usr/bin/env python3
"""Lane SA control C4: does D-14's OWN layout (D:1740's default ACL, applied by D:1798's
`setfacl -R -m g:duplicati:rX -m d:g:duplicati:rX`) already take the master's volume modes away from the unit's UMask?
A stand-in gid 4243 (no group holds it) replaces `duplicati`. Files are created with mode 0666 under umask 0017 and 0027.
Scratch only, inside this lane directory; every ACL is stripped at the end.

Project: juniper-ml
Sub-Project: ad-hoc tooling (backup infrastructure, Phase E route study: validation round 1, lane SA, control C4)
Author: Paul Calnon
Created: 2026-11-30
Status: ad-hoc -- investigation (a scratch control; writes only under the repository's
        tmp/phase-e/study-val-r1/lane-sa/scratch/, the lane directory the original ran in)
Retire when: RETAINED -- ad-hoc scripts are kept as provenance of record (Overtoad policy 2026-08-25)
Related: notes/JUNIPER_2026-11-30_JUNIPER-ECOSYSTEM_BACKUP-DROPBOX-DEDICATED-USER-ROUTE-STUDY.md (SA-C4, §8.3);
         reports/2026-11-30_backup-dropbox-dedicated-user-study/ (experiments/sa_control_c4.out, the recorded output
         of this script's run of 2026-11-30, run directory scratch/run-20261130T015214Z-c4)

Adapted from tmp/phase-e/study-val-r1/lane-sa/sa_control_c4.py (sha256 935e00120232cb7d...), the script that
produced that output. Two changes only: this header (with the Run line below, which replaces the original's), and
the lane directory, derived from the repository root instead of an absolute path. What the script does is unchanged.
Run: /usr/bin/python3 -I util/ad-hoc/2026-11-30_dropbox_option3_sa_control_c4.py
"""
import os
import stat
import subprocess
import sys
import time
from pathlib import Path

LANE = str(Path(__file__).resolve().parents[2] / "tmp" / "phase-e" / "study-val-r1" / "lane-sa")  # util/ad-hoc/ -> the repository root
STANDIN_G = 4243


def run(*cmd):
    p = subprocess.run(list(cmd), capture_output=True, text=True)
    return (p.stdout + p.stderr).rstrip("\n")


def show(path):
    st = os.lstat(path)
    a = run("getfacl", "-n", "--omit-header", "-p", "--", path).replace("\n", " | ").replace("\t", " ")
    return f"{stat.filemode(st.st_mode)} {stat.S_IMODE(st.st_mode):04o} | {a}"


def main():
    if os.geteuid() == 0 or run("getent", "group", str(STANDIN_G)):
        print("REFUSED")
        sys.exit(2)
    base = os.path.join(LANE, "scratch", "run-" + time.strftime("%Y%m%dT%H%M%SZ", time.gmtime()) + "-c4")
    os.mkdir(base, 0o700)
    print(f"run directory: {os.path.relpath(base, LANE)} ({run('findmnt', '-n', '-o', 'SOURCE,FSTYPE', '-T', base)})")
    try:
        d = os.path.join(base, "d14_master")
        os.mkdir(d, 0o700)
        os.chmod(d, 0o2750)
        print("  " + (run("setfacl", "-R", "-m", f"g:{STANDIN_G}:rX", "-m", f"d:g:{STANDIN_G}:rX", d) or "setfacl -R -m g:4243:rX -m d:g:4243:rX: ok"))
        print(f"  dir: {show(d)}")
        for um in (0o017, 0o027):
            p = os.path.join(d, f"vol_umask{um:03o}_mode666")
            old = os.umask(um)
            try:
                os.close(os.open(p, os.O_CREAT | os.O_EXCL | os.O_WRONLY, 0o666))
            finally:
                os.umask(old)
            print(f"  {os.path.basename(p)}: {show(p)}")
    finally:
        print("cleanup: " + (run("setfacl", "-R", "-b", base) or "setfacl -R -b ok"))
        for root, dirs, files in os.walk(base):
            for n in dirs:
                os.chmod(os.path.join(root, n), 0o700)
            for n in files:
                os.chmod(os.path.join(root, n), 0o600)
        left = run("getfacl", "-R", "-s", "-n", base)
        print("objects still carrying an extended ACL: " + ("none" if not left.strip() else left))


if __name__ == "__main__":
    main()
