#!/usr/bin/env python3
"""Lane SC (study round 2): own controls for the claims round 1's fold added. Runs only inside this lane directory.

Project: juniper-ml
Sub-Project: ad-hoc tooling (backup infrastructure, Phase E route study: validation round 2, lane SC, controls K1 to K5)
Author: Paul Calnon
Created: 2026-11-30
Status: ad-hoc -- investigation (a scratch control; writes only under the repository's
        tmp/phase-e/study-val-r2/lane-sc/, the lane directory the original ran in)
Retire when: RETAINED -- ad-hoc scripts are kept as provenance of record (Overtoad policy 2026-08-25)
Related: notes/JUNIPER_2026-11-30_JUNIPER-ECOSYSTEM_BACKUP-DROPBOX-DEDICATED-USER-ROUTE-STUDY.md (SC-K1 to SC-K5, §8.3);
         reports/2026-11-30_backup-dropbox-dedicated-user-study/ (experiments/sc_controls.out, the recorded output of
         this script's run of 2026-11-30, run directory scratch-20261130T023032Z)

Adapted from tmp/phase-e/study-val-r2/lane-sc/sc_controls.py (sha256 4967e439ba9344e2...), the script that produced
that output. Two changes only: this header (and the interpreter line above it), and the lane directory, derived from
the repository root instead of from the script's own directory, which is now util/ad-hoc/. What the script does is
unchanged.
Run: /usr/bin/python3 -I util/ad-hoc/2026-11-30_dropbox_option3_sc_controls_k1_k5.py

K1  D-14's script lines D:1796-1798, verbatim in form, run over option 3's master shape (§1.3 master row and E5's
    volume): does the recalculating setfacl restore the client's rw-, and what mask, stat mode and group effective
    permission does it leave? (finding 3, R9, §8.3's SA-C3)
K2  D-14's default ACL alone (D:1798 on a 2750 directory without a default): volume modes under umask 0017 and 0027.
    (§1.4 consequence 1, SA-C4)
K3  ctime and mtime after a user.* xattr write, a same-mode chmod, a mask-changing chmod and an identical setfacl.
    (G8, SA-C5)
K4  hard links into and out of an r-x directory, as the owner. (finding 1, §1.3 master row, SA-C2)
K5  user.* xattr on a writable file, and on a 0400 file, as the owner. (R17's "needs file write", E2 row h, E4)
Stand-ins: uid 4242 and gid 4243, which no account or group holds (getent). Every run ends with setfacl -R -b.
"""

import os
import subprocess
import sys
import time
from pathlib import Path

LANE = str(Path(__file__).resolve().parents[2] / "tmp" / "phase-e" / "study-val-r2" / "lane-sc")  # util/ad-hoc/ -> the repository root
RUN = os.path.join(LANE, "scratch-" + time.strftime("%Y%m%dT%H%M%SZ", time.gmtime()))
U, G = 4242, 4243


def sh(*args):
    p = subprocess.run(list(args), capture_output=True, text=True)
    return (p.stdout + p.stderr).strip()


def acl(path):
    return sh("getfacl", "-n", "--omit-header", "-p", "--", path).replace("\n", " | ").replace("\t", " ")


def mode(path):
    st = os.stat(path)
    return f"{oct(st.st_mode & 0o7777)}"


def times(path):
    st = os.stat(path)
    return st.st_ctime_ns, st.st_mtime_ns


def create(path, perm):
    fd = os.open(path, os.O_CREAT | os.O_WRONLY | os.O_EXCL, perm)
    os.write(fd, b"volume bytes\n")
    os.close(fd)


def k1():
    print("=== K1: D:1796-1798 over option 3's master shape (stand-ins: client uid 4242, named group 4243) ===")
    m = os.path.join(RUN, "k1-master")
    os.mkdir(m)
    os.chmod(m, 0o2750)
    print("  access ACL:", sh("setfacl", "-m", f"u:{U}:r-x", m) or "ok")
    print("  default ACL:", sh("setfacl", "-d", "-m", f"u::rwx,g::r-x,u:{U}:rw-,m::rwx,o::---", m) or "ok")
    print(f"  master: {mode(m)} | {acl(m)}")
    old = os.umask(0o017)
    v = os.path.join(m, "duplicati-k1.dblock.zip.aes")
    create(v, 0o666)
    os.umask(old)
    print(f"  new volume (mode 0666, umask 017): {mode(v)} | {acl(v)}")
    print("  D:1796 find -type d -exec chmod 2750:", sh("find", m, "-type", "d", "-exec", "chmod", "2750", "{}", "+") or "ok")
    print("  D:1797 find -type f -exec chmod 0640:", sh("find", m, "-type", "f", "-exec", "chmod", "0640", "{}", "+") or "ok")
    print(f"  volume after D:1797: {mode(v)} | {acl(v)}")
    print("  D:1798 setfacl -R -m g:G:rX -m d:g:G:rX:", sh("setfacl", "-R", "-m", f"g:{G}:rX", "-m", f"d:g:{G}:rX", m) or "ok")
    print(f"  volume after D:1798: {mode(v)} | {acl(v)}")
    print(f"  master after D:1798: {mode(m)} | {acl(m)}")
    old = os.umask(0o017)
    v2 = os.path.join(m, "duplicati-k1b.dindex.zip.aes")
    create(v2, 0o666)
    os.umask(old)
    print(f"  a volume created after the script (0666, umask 017): {mode(v2)} | {acl(v2)}")


def k2():
    print("=== K2: D:1798 on a 2750 directory without a default ACL, then volumes under umask 017 and 027 ===")
    d = os.path.join(RUN, "k2-d14")
    os.mkdir(d)
    os.chmod(d, 0o2750)
    print("  setfacl -m g:G:rX -m d:g:G:rX:", sh("setfacl", "-m", f"g:{G}:rX", "-m", f"d:g:{G}:rX", d) or "ok")
    print(f"  dir: {mode(d)} | {acl(d)}")
    for um in (0o017, 0o027):
        old = os.umask(um)
        f = os.path.join(d, f"vol-umask{um:03o}")
        create(f, 0o666)
        os.umask(old)
        print(f"  umask {um:03o}: {mode(f)} | {acl(f)}")


def k3():
    print("=== K3: ctime and mtime ===")
    f = os.path.join(RUN, "k3-vol")
    create(f, 0o660)
    sh("setfacl", "-m", f"u:{U}:rw-", f)
    steps = [
        ("user.* xattr write", lambda: os.setxattr(f, "user.com.example.attrs", b"x")),
        ("same-mode chmod (0660 to 0660)", lambda: os.chmod(f, 0o660)),
        ("chmod 0640 (mask changes)", lambda: os.chmod(f, 0o640)),
        (f"setfacl -m g:{G}:r (recalculating)", lambda: sh("setfacl", "-m", f"g:{G}:r", f)),
        (f"the identical setfacl -m g:{G}:r again", lambda: sh("setfacl", "-m", f"g:{G}:r", f)),
    ]
    for name, op in steps:
        c0, m0 = times(f)
        time.sleep(0.02)
        op()
        c1, m1 = times(f)
        print(f"  {name}: ctime moved={c1 != c0} mtime moved={m1 != m0}")


def k4():
    print("=== K4: hard links and an r-x directory, as the owner ===")
    m = os.path.join(RUN, "k4-master")
    w = os.path.join(RUN, "k4-writable")
    os.mkdir(m)
    os.mkdir(w)
    v = os.path.join(m, "vol")
    create(v, 0o660)
    os.chmod(m, 0o550)
    try:
        os.link(v, os.path.join(w, "vol.link"))
        print("  link master/vol -> writable/vol.link: OK, nlink", os.stat(v).st_nlink)
    except OSError as e:
        print("  link out:", e.strerror)
    try:
        os.link(os.path.join(w, "vol.link"), os.path.join(m, "vol.second"))
        print("  link writable/vol.link -> master/vol.second: OK (unexpected)")
    except OSError as e:
        print("  link into the master:", e.strerror)
    try:
        os.rename(os.path.join(w, "vol.link"), os.path.join(m, "vol"))
        print("  rename writable/vol.link over master/vol: OK (unexpected)")
    except OSError as e:
        print("  rename over master/vol:", e.strerror)
    os.chmod(m, 0o750)


def k5():
    print("=== K5: user.* xattrs, as the owner ===")
    a = os.path.join(RUN, "k5-rw")
    b = os.path.join(RUN, "k5-ro")
    create(a, 0o600)
    create(b, 0o600)
    os.chmod(b, 0o400)
    for p in (a, b):
        try:
            os.setxattr(p, "user.com.example.ignored", b"1")
            print(f"  set on {os.path.basename(p)} ({mode(p)}): OK")
        except OSError as e:
            print(f"  set on {os.path.basename(p)} ({mode(p)}): {e.strerror}")
    os.chmod(b, 0o600)


def main():
    print("findmnt:", sh("findmnt", "-n", "-o", "TARGET,SOURCE,FSTYPE", "-T", LANE))
    print("getent 4242:", sh("getent", "passwd", str(U)) or "none", "| getent 4243:", sh("getent", "group", str(G)) or "none")
    os.mkdir(RUN, 0o700)
    print("run directory:", os.path.relpath(RUN, LANE))
    try:
        for k in (k1, k2, k3, k4, k5):
            k()
    finally:
        print("cleanup setfacl -R -b:", sh("setfacl", "-R", "-b", RUN) or "ok")
        left = sh("getfacl", "-R", "-s", "-n", "-p", RUN)
        print("objects still carrying an extended ACL:", "none" if not left else left.count("# file:"))


if __name__ == "__main__":
    sys.exit(main())
