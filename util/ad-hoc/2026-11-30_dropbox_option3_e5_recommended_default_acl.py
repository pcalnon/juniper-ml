#!/usr/bin/env python3
"""Scratch experiment E5 for the option-3 design study: the default ACL the design would use on the master.

Project: juniper-ml
Sub-Project: ad-hoc tooling (backup infrastructure, Phase E route study: experiment E5, scratch only)
Author: Paul Calnon
Created: 2026-11-30
Status: ad-hoc -- investigation (a scratch experiment; runs ONLY inside the repository's tmp/phase-e/study/scratch/)
Retire when: RETAINED -- ad-hoc scripts are kept as provenance of record (Overtoad policy 2026-08-25)
Related: notes/JUNIPER_2026-11-30_JUNIPER-ECOSYSTEM_BACKUP-DROPBOX-DEDICATED-USER-ROUTE-STUDY.md (E5, §8.3);
         reports/2026-11-30_backup-dropbox-dedicated-user-study/ (experiments/e5_recommended_default_acl.out, the
         recorded output of this script's run of 2026-11-30, run directory scratch/run-20261130T003830Z-e5);
         util/ad-hoc/2026-11-30_dropbox_option3_e1_e4_acl_xattr_experiments.py (E1, named below by its old name)

Adapted from tmp/phase-e/study/probes/e5_recommended_default_acl.py (sha256 4a814153f6a8e0d5...), the script that
produced that output. Two changes only: this header replaces the original's header fields, and the study directory
is derived from the repository root instead of an absolute path. What the script does is unchanged.
Run: /usr/bin/python3 -I util/ad-hoc/2026-11-30_dropbox_option3_e5_recommended_default_acl.py

E1 (e_acl_xattr_experiments.py) used d:u::rw-, which made a new subdirectory untraversable by its own owner
(drw-rwS---). This run uses d:u::rwx,d:g::r-x,d:u:4242:rw-,d:m::rwx,d:o::--- and the access ACL
u:4242:r-x on the directory, then creates files the way the service does (mode 0666, as [A:439]'s 0660 under
UMask 0017 implies for the group bits) and one subdirectory (mode 0777), under the interim and the ruled umask.
Uid 4242 stands in for the client's uid (no account holds it). Same transfer limits as E1 (see its docstring).
Every ACL is stripped at the end.
"""
import os
import stat
import subprocess
import sys
import time
from pathlib import Path

STANDIN = 4242
STUDY = str(Path(__file__).resolve().parents[2] / "tmp" / "phase-e" / "study")  # util/ad-hoc/ -> the repository root
SCRATCH = os.path.join(STUDY, "scratch")


def run(*cmd):
    p = subprocess.run(list(cmd), capture_output=True, text=True)
    return (p.stdout + p.stderr).rstrip("\n")


def acl(rel):
    return run("getfacl", "-n", "--omit-header", "--", rel).replace("\n", " | ").replace("\t", " ")


def mode(rel):
    st = os.lstat(rel)
    return f"{stat.filemode(st.st_mode)} {stat.S_IMODE(st.st_mode):04o}"


def main():
    if os.geteuid() == 0 or not os.path.isdir(SCRATCH):
        print("REFUSED")
        sys.exit(2)
    base = os.path.join(SCRATCH, "run-" + time.strftime("%Y%m%dT%H%M%SZ", time.gmtime()) + "-e5")
    os.mkdir(base, 0o700)
    os.chdir(base)
    print(f"run directory: {os.path.relpath(base, STUDY)} ({run('findmnt', '-n', '-o', 'SOURCE,FSTYPE', '-T', base)})")
    try:
        os.mkdir("master", 0o700)
        os.chmod("master", 0o2750)
        out = run("setfacl", "-m", f"u:{STANDIN}:r-x", "master")
        out += run("setfacl", "-d", "-m", f"u::rwx,g::r-x,u:{STANDIN}:rw-,m::rwx,o::---", "master")
        print(f"setfacl output: {out!r}")
        print(f"master: {mode('master')} | {acl('master')}")
        for um in (0o017, 0o027):
            old = os.umask(um)
            try:
                fd = os.open(f"master/vol_umask{um:03o}_mode666", os.O_CREAT | os.O_EXCL | os.O_WRONLY, 0o666)
                os.close(fd)
                os.mkdir(f"master/sub_umask{um:03o}_mode777", 0o777)
            finally:
                os.umask(old)
            for rel in (f"master/vol_umask{um:03o}_mode666", f"master/sub_umask{um:03o}_mode777"):
                print(f"{rel}: {mode(rel)} | {acl(rel)}")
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
