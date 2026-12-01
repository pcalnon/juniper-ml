#!/usr/bin/env python3
"""Lane SE (study round 3): re-derive, in this lane directory only, the measurements round 2's text relies on.

Project: juniper-ml
Sub-Project: ad-hoc tooling (backup infrastructure, Phase E route study: validation round 3, lane SE, controls C1 to C3)
Author: Paul Calnon
Created: 2026-11-30
Status: ad-hoc -- investigation (a scratch control; writes only under the repository's
        tmp/phase-e/study-val-r3/lane-se/, the lane directory the original ran in)
Retire when: RETAINED -- ad-hoc scripts are kept as provenance of record (Overtoad policy 2026-08-25)
Related: notes/JUNIPER_2026-11-30_JUNIPER-ECOSYSTEM_BACKUP-DROPBOX-DEDICATED-USER-ROUTE-STUDY.md (R2, after the
         round-3 fold: the uutils ls measurement);
         reports/2026-11-30_backup-dropbox-dedicated-user-study/ (experiments/se_controls.out, the recorded output of
         this script's run of 2026-11-30, run directory scratch-20261130T033249Z)

Adapted from tmp/phase-e/study-val-r3/lane-se/se_controls.py (sha256 5e966a241c823ba2...), the script that produced
that output. Two changes only: this header, and the lane directory, derived from the repository root instead of from
the script's own directory, which is now util/ad-hoc/. What the script does is unchanged.
Run: /usr/bin/python3 -I util/ad-hoc/2026-11-30_dropbox_option3_se_controls_c1_c3.py

C1  SC-K1 re-run: D-14's script lines D:1796-1798 in form over study section 1.3's master shape and an E5-shaped volume.
    Claims under test: finding 3, R9, G3 and section 8.3 ("mask::rwx", "stat 0670", "the group effective r-x").
C2  R2's "this host's uutils ls prints + for a lone user.* xattr on a directory" (and on a file), against GNU ls.
C3  5(d)2's "cp -a also copies ... xattr ... copy with --no-preserve=xattr": GNU cp on a stand-in user.* xattr.
Stand-ins: uid 4242 and gid 4243, which no account or group holds. Ends with setfacl -R -b on the run directory.
Nothing here signals, starts or stops anything; nothing is written outside this lane directory.
"""

import os
import subprocess
import sys
import time
from pathlib import Path

LANE = str(Path(__file__).resolve().parents[2] / "tmp" / "phase-e" / "study-val-r3" / "lane-se")  # util/ad-hoc/ -> the repository root
RUN = os.path.join(LANE, "scratch-" + time.strftime("%Y%m%dT%H%M%SZ", time.gmtime()))
U, G = 4242, 4243


def sh(*args):
    p = subprocess.run(list(args), capture_output=True, text=True)
    return (p.stdout + p.stderr).strip()


def acl(path):
    return sh("getfacl", "-n", "--omit-header", "-p", "-e", "--", path).replace("\n", " | ").replace("\t", " ")


def mode(path):
    return oct(os.stat(path).st_mode & 0o7777)


def create(path, perm, umask=0o017):
    old = os.umask(umask)
    try:
        fd = os.open(path, os.O_CREAT | os.O_WRONLY | os.O_EXCL, perm)
        os.write(fd, b"volume bytes\n")
        os.close(fd)
    finally:
        os.umask(old)


def c1():
    print("=== C1: SC-K1 re-run (D:1796-1798 over the section 1.3 master and an E5-shaped volume) ===")
    m = os.path.join(RUN, "c1-master")
    os.mkdir(m)
    os.chmod(m, 0o2750)
    print("  access u:4242:r-x:", sh("setfacl", "-m", f"u:{U}:r-x", m) or "ok")
    print("  default u::rwx,g::r-x,u:4242:rw-,m::rwx,o::---:", sh("setfacl", "-d", "-m", f"u::rwx,g::r-x,u:{U}:rw-,m::rwx,o::---", m) or "ok")
    v = os.path.join(m, "duplicati-c1.dblock.zip.aes")
    create(v, 0o666)
    print(f"  new volume: {mode(v)} | {acl(v)}")
    sh("find", m, "-type", "d", "-exec", "chmod", "2750", "{}", "+")
    sh("find", m, "-type", "f", "-exec", "chmod", "0640", "{}", "+")
    print(f"  after D:1797 chmod 0640: {mode(v)} | {acl(v)}")
    print("  D:1798 setfacl -R -m g:4243:rX -m d:g:4243:rX:", sh("setfacl", "-R", "-m", f"g:{G}:rX", "-m", f"d:g:{G}:rX", m) or "ok")
    print(f"  after D:1798: {mode(v)} | {acl(v)}")
    print("  G3's explicit mask on the volume, setfacl -m m::rw-:", sh("setfacl", "-m", "m::rw-", v) or "ok")
    print(f"  after m::rw-: {mode(v)} | {acl(v)}")


def c2():
    print("=== C2: ls and a lone user.* xattr (no ACL) ===")
    d = os.path.join(RUN, "c2-dir")
    f = os.path.join(RUN, "c2-file")
    os.mkdir(d, 0o755)
    create(f, 0o644, umask=0o022)
    for p in (d, f):
        os.setxattr(p, "user.com.example.attrs", b"1")
        print(f"  {os.path.basename(p)} getfacl (no named entries expected): {acl(p)}")
        for lsbin in ("ls", "gnuls"):
            out = sh(lsbin, "-ld", "--", p).split()[0]
            print(f"  {lsbin} -ld {os.path.basename(p)}: {out}")


def c3():
    print("=== C3: GNU cp -a and a user.* xattr ===")
    src = os.path.join(RUN, "c3-src")
    create(src, 0o640)
    os.setxattr(src, "user.com.example.attrs", b"1")
    a = os.path.join(RUN, "c3-copy-a")
    b = os.path.join(RUN, "c3-copy-a-noxattr")
    print("  cp -a:", sh("cp", "-a", "--", src, a) or "ok")
    print("  cp -a --no-preserve=xattr:", sh("cp", "-a", "--no-preserve=xattr", "--", src, b) or "ok")
    for p in (src, a, b):
        print(f"  {os.path.basename(p)} user xattrs: {sorted(os.listxattr(p))}")


def main():
    print("findmnt:", sh("findmnt", "-n", "-o", "TARGET,SOURCE,FSTYPE,OPTIONS", "-T", LANE))
    print("getent 4242:", sh("getent", "passwd", str(U)) or "none", "| getent 4243:", sh("getent", "group", str(G)) or "none")
    os.mkdir(RUN, 0o700)
    print("run directory:", os.path.relpath(RUN, LANE))
    try:
        for c in (c1, c2, c3):
            c()
    finally:
        print("cleanup setfacl -R -b:", sh("setfacl", "-R", "-b", RUN) or "ok")
        left = sh("getfacl", "-R", "-s", "-n", "-p", RUN)
        print("objects still carrying an extended ACL:", "none" if not left else left.count("# file:"))


if __name__ == "__main__":
    sys.exit(main())
