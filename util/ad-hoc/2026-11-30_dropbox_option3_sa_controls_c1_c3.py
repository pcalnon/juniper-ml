#!/usr/bin/env python3
"""Lane SA (study round 1): controls the study's E1-E5 lack. Scratch only, inside this lane directory.

Project: juniper-ml
Sub-Project: ad-hoc tooling (backup infrastructure, Phase E route study: validation round 1, lane SA, controls C1 to C3)
Author: Paul Calnon
Created: 2026-11-30
Status: ad-hoc -- investigation (a scratch control; writes only under the repository's
        tmp/phase-e/study-val-r1/lane-sa/scratch/, the lane directory the original ran in)
Retire when: RETAINED -- ad-hoc scripts are kept as provenance of record (Overtoad policy 2026-08-25)
Related: notes/JUNIPER_2026-11-30_JUNIPER-ECOSYSTEM_BACKUP-DROPBOX-DEDICATED-USER-ROUTE-STUDY.md (SA-C1 to SA-C3, §8.3);
         reports/2026-11-30_backup-dropbox-dedicated-user-study/ (experiments/sa_controls.out, the recorded output
         of this script's run of 2026-11-30, run directory scratch/run-20261130T014458Z-controls)

Adapted from tmp/phase-e/study-val-r1/lane-sa/sa_controls.py (sha256 9edee85c4936fca3...), the script that produced
that output. Three changes only: this header (with the Run line below, which replaces the original's); the lane
directory, derived from the repository root instead of an absolute path; and, for CodeQL's file-not-always-closed
rule, the two bare open() calls (C2i's append through the outside link, and main()'s read of protected_hardlinks)
moved into with statements, each file closed before the next step reads, as before. What the script does is unchanged.

C1  acl(5)'s owner step decides for the owner even when a named-user entry for the owner's uid says otherwise:
    shows that E2 (every object owned by the caller) measured the OWNER class only, never step 2.
C2  file write without directory write: overwrite variants E2 did not run (O_CREAT|O_TRUNC on an existing name,
    ftruncate, append, path truncate), with the inode before and after; O_TMPFILE in the master; RENAME_EXCHANGE
    with a file outside; and a hard link OUT of the master into a writable directory (and back in).
C3  D-14's script order on a file that carries the client's entry: `chmod 0640` (the mask drops to r--), then the
    script's next line, a `setfacl -m` of a named group (the mask is recalculated as the union).
Stand-ins: uid 4242 and gid 4243 (no account or group holds either; checked with getent); uid 1000 only in C1,
naming the caller itself. Every ACL is stripped at the end and the tree is made deletable.
Run: /usr/bin/python3 -I util/ad-hoc/2026-11-30_dropbox_option3_sa_controls_c1_c3.py
"""
import ctypes
import errno
import os
import stat
import subprocess
import sys
import time
from pathlib import Path

LANE = str(Path(__file__).resolve().parents[2] / "tmp" / "phase-e" / "study-val-r1" / "lane-sa")  # util/ad-hoc/ -> the repository root
SCRATCH = os.path.join(LANE, "scratch")
ME = os.getuid()
STANDIN_U = 4242
STANDIN_G = 4243
libc = ctypes.CDLL("libc.so.6", use_errno=True)


def run(*cmd):
    p = subprocess.run(list(cmd), capture_output=True, text=True)
    return (p.stdout + p.stderr).rstrip("\n")


def acl(path):
    return run("getfacl", "-n", "--omit-header", "-p", "--", path).replace("\n", " | ").replace("\t", " ")


def mode(path):
    st = os.lstat(path)
    return f"{stat.filemode(st.st_mode)} {stat.S_IMODE(st.st_mode):04o} ino={st.st_ino} nlink={st.st_nlink}"


def attempt(label, fn):
    try:
        out = fn()
        print(f"  {label}: OK" + (f" ({out})" if out else ""))
        return True
    except OSError as e:
        print(f"  {label}: {errno.errorcode.get(e.errno, e.errno)} ({os.strerror(e.errno)})")
        return False


def write_new(path, data, m=0o600):
    old = os.umask(0)
    try:
        fd = os.open(path, os.O_CREAT | os.O_EXCL | os.O_WRONLY, m)
        os.write(fd, data)
        os.close(fd)
    finally:
        os.umask(old)


def content(path):
    with open(path, "rb") as fh:
        return fh.read()


def c1(base):
    print("\n=== C1: acl(5) step 1 -- the owner entry decides for the owner; a named entry for the owner's own uid is ignored ===")
    a = os.path.join(base, "c1_dir_owner_rx_named_rwx")
    os.mkdir(a, 0o700)
    os.chmod(a, 0o500)
    print("  " + (run("setfacl", "-m", f"u:{ME}:rwx", a) or f"setfacl -m u:{ME}:rwx: ok"))
    print(f"  {os.path.basename(a)}: {mode(a)} | {acl(a)}")
    attempt("C1a create in a dir whose OWNER entry is r-x while u:<me>:rwx (mask rwx) is present", lambda: os.close(os.open(os.path.join(a, "x"), os.O_CREAT | os.O_EXCL | os.O_WRONLY, 0o600)))
    b = os.path.join(base, "c1_dir_owner_rwx_named_rx")
    os.mkdir(b, 0o700)
    print("  " + (run("setfacl", "-m", f"u:{ME}:r-x", b) or f"setfacl -m u:{ME}:r-x: ok"))
    print(f"  {os.path.basename(b)}: {mode(b)} | {acl(b)}")
    attempt("C1b create in a dir whose OWNER entry is rwx while u:<me>:r-x is present", lambda: os.close(os.open(os.path.join(b, "x"), os.O_CREAT | os.O_EXCL | os.O_WRONLY, 0o600)))
    f = os.path.join(base, "c1_file_owner_r_named_rw")
    write_new(f, b"x\n", 0o600)
    os.chmod(f, 0o400)
    print("  " + (run("setfacl", "-m", f"u:{ME}:rw-", f) or f"setfacl -m u:{ME}:rw-: ok"))
    print(f"  {os.path.basename(f)}: {mode(f)} | {acl(f)}")
    attempt("C1c open O_WRONLY a file whose OWNER entry is r-- while u:<me>:rw- (mask rw-) is present", lambda: os.close(os.open(f, os.O_WRONLY)))


def c2(base):
    print("\n=== C2: file write WITHOUT directory write (owner class, as E2): overwrite variants, O_TMPFILE, RENAME_EXCHANGE, links out ===")
    parent = os.path.join(base, "c2_root")
    os.mkdir(parent, 0o700)
    master = os.path.join(parent, "master")
    os.mkdir(master, 0o700)
    cache = os.path.join(parent, "cache")
    os.mkdir(cache, 0o700)
    vol = os.path.join(master, "vol.dat")
    write_new(vol, b"original-content\n", 0o600)
    other = os.path.join(cache, "other.dat")
    write_new(other, b"cache-file\n", 0o600)
    os.chmod(master, 0o500)
    ino0 = os.lstat(vol).st_ino
    print(f"  master: {mode(master)}; vol.dat: {mode(vol)}")

    def creat_trunc():
        fd = os.open(vol, os.O_WRONLY | os.O_CREAT | os.O_TRUNC, 0o600)
        os.write(fd, b"creat-trunc\n")
        os.close(fd)
        return f"same inode={os.lstat(vol).st_ino == ino0}; content {content(vol)!r}"

    def creat_excl():
        os.close(os.open(vol, os.O_WRONLY | os.O_CREAT | os.O_EXCL, 0o600))

    def ftrunc():
        fd = os.open(vol, os.O_WRONLY)
        os.ftruncate(fd, 0)
        os.write(fd, b"ftruncate-then-write\n")
        os.close(fd)
        return f"same inode={os.lstat(vol).st_ino == ino0}; content {content(vol)!r}"

    def append():
        fd = os.open(vol, os.O_WRONLY | os.O_APPEND)
        os.write(fd, b"appended\n")
        os.close(fd)
        return f"same inode={os.lstat(vol).st_ino == ino0}"

    def path_trunc():
        os.truncate(vol, 4)
        return f"size={os.lstat(vol).st_size}; same inode={os.lstat(vol).st_ino == ino0}"

    def tmpfile_in_master():
        os.close(os.open(master, os.O_TMPFILE | os.O_WRONLY, 0o600))

    def rename_exchange():
        AT_FDCWD = -100
        RENAME_EXCHANGE = 2
        rc = libc.renameat2(AT_FDCWD, os.fsencode(other), AT_FDCWD, os.fsencode(vol), RENAME_EXCHANGE)
        if rc != 0:
            e = ctypes.get_errno()
            raise OSError(e, os.strerror(e))

    attempt("C2a open(O_WRONLY|O_CREAT|O_TRUNC) on the EXISTING name, then write", creat_trunc)
    attempt("C2b open(O_WRONLY|O_CREAT|O_EXCL) on the existing name", creat_excl)
    attempt("C2c open(O_WRONLY), ftruncate(0), write", ftrunc)
    attempt("C2d open(O_WRONLY|O_APPEND), write", append)
    attempt("C2e truncate(path, 4)", path_trunc)
    attempt("C2f open(master, O_TMPFILE|O_WRONLY): an unnamed temporary file IN the master", tmpfile_in_master)
    attempt("C2g renameat2(cache/other.dat, master/vol.dat, RENAME_EXCHANGE)", rename_exchange)
    link_out = os.path.join(cache, "vol.link")
    attempt("C2h link master/vol.dat -> cache/vol.link (a hard link OUT, into a writable directory)", lambda: (os.link(vol, link_out), f"nlink now {os.lstat(vol).st_nlink}")[1])
    def write_via_link():
        with open(link_out, "ab") as fh:
            fh.write(b"via-link\n")
        return f"master content {content(vol)!r}"

    attempt("C2i write through the outside link changes the master's file", write_via_link)
    attempt("C2j rename cache/vol.link back INTO the master under a new name", lambda: os.rename(link_out, os.path.join(master, "vol.back")))
    os.chmod(master, 0o700)
    os.unlink(vol)
    print(f"  (as the directory's owner, vol.dat unlinked from the master; the outside link keeps the inode: {mode(link_out)})")


def c3(base):
    print("\n=== C3: D-14's script order on a file carrying the client's entry: chmod 0640, then setfacl -m (mask recalculated) ===")
    d = os.path.join(base, "c3")
    os.mkdir(d, 0o700)
    f = os.path.join(d, "vol.dat")
    write_new(f, b"x\n", 0o640)
    run("setfacl", "-m", f"u:{STANDIN_U}:rw-", f)
    print(f"  after setfacl -m u:{STANDIN_U}:rw-: {mode(f)} | {acl(f)}")
    os.chmod(f, 0o640)
    print(f"  after chmod 0640 (D:1797): {mode(f)} | {acl(f)}")
    run("setfacl", "-m", f"g:{STANDIN_G}:r", f)
    print(f"  after setfacl -m g:{STANDIN_G}:r (D:1798's form, a named group, recalculating): {mode(f)} | {acl(f)}")
    dd = os.path.join(base, "c3_dir")
    os.mkdir(dd, 0o700)
    os.chmod(dd, 0o2750)
    run("setfacl", "-m", f"u:{STANDIN_U}:r-x", dd)
    os.chmod(dd, 0o2750)
    print(f"  directory: u:{STANDIN_U}:r-x then chmod 2750 (D:1796): {mode(dd)} | {acl(dd)}")


def main():
    if os.geteuid() == 0:
        print("REFUSED: must not run as root")
        sys.exit(2)
    if run("getent", "passwd", str(STANDIN_U)) or run("getent", "group", str(STANDIN_G)):
        print("REFUSED: a stand-in id is held")
        sys.exit(2)
    os.makedirs(SCRATCH, exist_ok=True)
    real = os.path.realpath(SCRATCH)
    base = os.path.join(real, "run-" + time.strftime("%Y%m%dT%H%M%SZ", time.gmtime()) + "-controls")
    os.mkdir(base, 0o700)
    with open('/proc/sys/fs/protected_hardlinks') as fh:
        protected_hardlinks = fh.read().strip()
    print(f"run directory: {os.path.relpath(base, LANE)} ({run('findmnt', '-n', '-o', 'SOURCE,FSTYPE', '-T', base)}); uid={ME}; protected_hardlinks={protected_hardlinks}")
    try:
        c1(base)
        c2(base)
        c3(base)
    finally:
        print("\n=== cleanup ===")
        print("  " + (run("setfacl", "-R", "-b", base) or "setfacl -R -b: ok"))
        for root, dirs, files in os.walk(base):
            for n in dirs:
                os.chmod(os.path.join(root, n), 0o700)
            for n in files:
                os.chmod(os.path.join(root, n), 0o600)
        left = run("getfacl", "-R", "-s", "-n", base)
        print("  objects still carrying an extended ACL: " + ("none" if not left.strip() else left))


if __name__ == "__main__":
    main()
