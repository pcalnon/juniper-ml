#!/usr/bin/env python3
"""Scratch POSIX ACL / xattr experiments for the option-3 design study (a dedicated Dropbox user).

Project: juniper-ml
Sub-Project: ad-hoc tooling (backup infrastructure, Phase E route study: experiments E1 to E4, scratch only)
Author: Paul Calnon
Created: 2026-11-30
Status: ad-hoc -- investigation (a scratch experiment; runs ONLY inside the repository's tmp/phase-e/study/scratch/,
        ext4 on /dev/sdb3 when measured)
Retire when: RETAINED -- ad-hoc scripts are kept as provenance of record (Overtoad policy 2026-08-25)
Related: notes/JUNIPER_2026-11-30_JUNIPER-ECOSYSTEM_BACKUP-DROPBOX-DEDICATED-USER-ROUTE-STUDY.md (E1 to E4, §8.3);
         reports/2026-11-30_backup-dropbox-dedicated-user-study/ (experiments/e_acl_xattr_experiments.out, the
         recorded output of this script's run of 2026-11-30, run directory scratch/run-20261130T003743Z)

Adapted from tmp/phase-e/study/probes/e_acl_xattr_experiments.py (sha256 6187bab8c94d6562...), the script that
produced that output. Two changes only: this header replaces the original's header fields, and the study directory
is derived from the repository root instead of an absolute path. What the script does is unchanged.
Run: /usr/bin/python3 -I util/ad-hoc/2026-11-30_dropbox_option3_e1_e4_acl_xattr_experiments.py

What it can and cannot show. Every process here runs as pcalnon, which OWNS every object it creates, so
acl(5)'s access check always takes step 1 (the owner entry). The dedicated client's uid would take step 2
(its named ACL_USER entry AND the mask). What transfers: (a) what the KERNEL computes at creation (default
ACL inheritance, the mask from the mode parameter, the umask being ignored); (b) which permission bit each
operation needs (directory w+x for create, unlink, rename; file w for O_TRUNC, in-place writes and user.*
xattrs; read for inotify); (c) how chmod and setfacl move the mask. What does NOT transfer: anything only an
OWNER may do (chmod, setfacl, utimensat with explicit times, O_NOATIME, user.* xattrs in a sticky
directory); a non-owner gets EPERM there (chmod(2), utimensat(2), open(2), xattr(7)). Uid 4242 stands in for
the client's uid inside ACL entries only: no account holds it (getent, 2026-11-30), so no process exercises it.

At the end every ACL is stripped (setfacl -R -b) and modes are made deletable, so nothing grants uid 4242
anything; the evidence is this script's output.
"""
import ctypes
import errno
import os
import stat
import subprocess
import sys
import time
from pathlib import Path

STANDIN = 4242
STUDY = str(Path(__file__).resolve().parents[2] / "tmp" / "phase-e" / "study")  # util/ad-hoc/ -> the repository root
SCRATCH = os.path.join(STUDY, "scratch")
XNAME = "user.study_test"  # a neutral name: never one the Dropbox client uses


def die(msg):
    print(f"REFUSED: {msg}")
    sys.exit(2)


def run(*cmd):
    p = subprocess.run(list(cmd), capture_output=True, text=True)
    return (p.stdout + p.stderr).rstrip("\n")


def acl(path):
    """getfacl, numeric, header and path omitted, one line."""
    return run("getfacl", "-n", "--omit-header", "--", path).replace("\n", " | ")


def mode(path):
    st = os.lstat(path)
    return f"{stat.filemode(st.st_mode)} {stat.S_IMODE(st.st_mode):04o}"


def attempt(label, fn):
    try:
        out = fn()
        print(f"  {label}: OK" + (f" ({out})" if out else ""))
        return True
    except OSError as e:
        print(f"  {label}: {errno.errorcode.get(e.errno, e.errno)} ({os.strerror(e.errno)})")
        return False


def create(path, m):
    fd = os.open(path, os.O_CREAT | os.O_EXCL | os.O_WRONLY, m)
    os.close(fd)


def write_file(path, data, m=0o600):
    old = os.umask(0)
    try:
        fd = os.open(path, os.O_CREAT | os.O_EXCL | os.O_WRONLY, m)
        os.write(fd, data)
        os.close(fd)
    finally:
        os.umask(old)


def read_file(path):
    with open(path, "rb") as fh:
        return fh.read()


def e1(base):
    print("\n=== E1: a default ACL on the master directory, Duplicati-like creation under several umasks and create modes ===")
    d = os.path.join(base, "e1_master")
    os.mkdir(d, 0o700)
    os.chmod(d, 0o2750)
    print("setfacl on the directory: access u:4242:r-x (search, no write); default u::rw-,g::r--,o::---,u:4242:rw-,m::rw-")
    print("  " + run("setfacl", "-m", f"u:{STANDIN}:r-x", d))
    print("  " + run("setfacl", "-d", "-m", f"u::rw-,g::r--,o::---,u:{STANDIN}:rw-,m::rw-", d))
    print(f"  dir: {mode(d)} | {acl(d)}")
    for um in (0o017, 0o027, 0o022, 0o077):
        for m in (0o666, 0o644, 0o600):
            name = f"f_umask{um:03o}_mode{m:03o}"
            old = os.umask(um)
            try:
                create(os.path.join(d, name), m)
            finally:
                os.umask(old)
            p = os.path.join(d, name)
            print(f"  {name}: {mode(p)} | {acl(p)}")
    old = os.umask(0o027)
    try:
        os.mkdir(os.path.join(d, "subdir_umask027_mode777"), 0o777)
    finally:
        os.umask(old)
    p = os.path.join(d, "subdir_umask027_mode777")
    print(f"  subdir_umask027_mode777: {mode(p)} | {acl(p)}")

    print("--- E1 control: the same directory shape WITHOUT a default ACL (the umask applies) ---")
    c = os.path.join(base, "e1_control")
    os.mkdir(c, 0o700)
    os.chmod(c, 0o2750)
    for um in (0o017, 0o027):
        name = f"f_umask{um:03o}_mode666"
        old = os.umask(um)
        try:
            create(os.path.join(c, name), 0o666)
        finally:
            os.umask(old)
        p = os.path.join(c, name)
        print(f"  {name}: {mode(p)} | {acl(p)}")
    old = os.umask(0o017)
    try:
        os.mkdir(os.path.join(c, "subdir_umask017_mode777"), 0o777)
    finally:
        os.umask(old)
    p = os.path.join(c, "subdir_umask017_mode777")
    print(f"  subdir_umask017_mode777: {mode(p)} | {acl(p)}")


def inotify_watch(path):
    libc = ctypes.CDLL("libc.so.6", use_errno=True)
    fd = libc.inotify_init1(0)
    if fd < 0:
        raise OSError(ctypes.get_errno(), "inotify_init1")
    try:
        wd = libc.inotify_add_watch(fd, os.fsencode(path), 0x00000FFF)
        if wd < 0:
            e = ctypes.get_errno()
            raise OSError(e, os.strerror(e))
        return f"wd={wd}"
    finally:
        os.close(fd)


def e2(base):
    print("\n=== E2: file write WITHOUT directory write (the owner class stands in for the named-user class; see the docstring) ===")
    parent = os.path.join(base, "e2_root")  # writable: stands for the client's own root
    os.mkdir(parent, 0o700)
    master = os.path.join(parent, "master")
    os.mkdir(master, 0o700)
    cache = os.path.join(parent, "cache")  # writable, same filesystem: stands for the client's own cache
    os.mkdir(cache, 0o700)
    vol = os.path.join(master, "vol.dat")
    write_file(vol, b"original-content\n", 0o600)
    os.chmod(master, 0o500)  # r-x: list and search, no write
    print(f"  master dir: {mode(master)}; vol.dat: {mode(vol)}; parent: {mode(parent)}; cache: {mode(cache)}")

    def trunc_write():
        fd = os.open(vol, os.O_WRONLY | os.O_TRUNC)
        os.write(fd, b"overwritten-in-place\n")
        os.close(fd)
        return f"content now {read_file(vol)!r}"

    def pwrite_rdwr():
        fd = os.open(vol, os.O_RDWR)
        os.pwrite(fd, b"OVER", 0)
        os.close(fd)
        return f"content now {read_file(vol)!r}"

    def temp_then_rename():
        tmp = os.path.join(cache, "download.tmp")
        write_file(tmp, b"downloaded-new-version\n", 0o600)
        try:
            os.rename(tmp, vol)
        finally:
            if os.path.exists(tmp):
                os.unlink(tmp)
        return f"content now {read_file(vol)!r}"

    attempt("a. open(O_WRONLY|O_TRUNC) and write: an overwrite IN PLACE", trunc_write)
    attempt("b. open(O_RDWR) and pwrite at offset 0", pwrite_rdwr)
    attempt("c. create a temporary file inside the master directory", lambda: create(os.path.join(master, "new.tmp"), 0o600))
    attempt("d. write cache/download.tmp, then rename it OVER master/vol.dat (temp file + rename)", temp_then_rename)
    print(f"     vol.dat after d: {read_file(vol)!r}")
    attempt("e. rename vol.dat to vol.renamed in the same directory", lambda: os.rename(vol, os.path.join(master, "vol.renamed")))
    attempt("f. unlink vol.dat (a delete)", lambda: os.unlink(vol))
    attempt("g. link vol.dat to a second name in the master directory", lambda: os.link(vol, os.path.join(master, "vol.link")))
    attempt("h. setxattr user.* on the FILE", lambda: os.setxattr(vol, XNAME, b"1"))
    attempt("i. removexattr user.* on the FILE", lambda: os.removexattr(vol, XNAME))
    attempt("j. setxattr user.* on the master DIRECTORY", lambda: os.setxattr(master, XNAME, b"1"))
    attempt("k. utimensat(times=NULL): set both times to now (write access suffices: transfers)", lambda: os.utime(vol))
    attempt("l. utimensat with explicit times (OWNER ONLY: does not transfer)", lambda: os.utime(vol, (1_000_000_000, 1_000_000_000)))
    attempt("m. chmod the file (OWNER ONLY: does not transfer)", lambda: os.chmod(vol, 0o600))
    attempt("n. open(O_RDONLY|O_NOATIME) (OWNER ONLY: does not transfer)", lambda: os.close(os.open(vol, os.O_RDONLY | os.O_NOATIME)))
    attempt("o. inotify_add_watch on the master directory (needs read)", lambda: inotify_watch(master))
    renamed = os.path.join(parent, "master.renamed")
    if attempt("p. rename the master DIRECTORY within its writable parent", lambda: os.rename(master, renamed)):
        os.rename(renamed, master)
        print("     (renamed back)")
    attempt("q. move the master DIRECTORY into another writable directory (cross-parent: needs write on it, for '..')", lambda: os.rename(master, os.path.join(cache, "master")))
    attempt("r. rmdir the (non-empty) master directory", lambda: os.rmdir(master))
    noread = os.path.join(base, "e2_noread_dir")
    os.mkdir(noread, 0o300)  # -wx: no read
    attempt("s. inotify_add_watch on a directory without read (-wx)", lambda: inotify_watch(noread))
    os.chmod(master, 0o700)
    os.chmod(noread, 0o700)


def e3(base):
    print("\n=== E3: mask drift: how chmod and setfacl move the ACL mask, and what stat(2) then shows ===")
    d = os.path.join(base, "e3_mask")
    os.mkdir(d, 0o750)
    f = os.path.join(d, "vol.dat")
    write_file(f, b"x\n", 0o640)
    print(f"  start: {mode(f)} | {acl(f)}")
    run("setfacl", "-m", f"u:{STANDIN}:rw-", f)
    print(f"  setfacl -m u:4242:rw- (mask recalculated): {mode(f)} | {acl(f)}")
    os.chmod(f, 0o640)
    print(f"  chmod 0640 afterwards (D-14's file step): {mode(f)} | {acl(f)}")
    os.chmod(f, 0o660)
    print(f"  chmod 0660: {mode(f)} | {acl(f)}")
    run("setfacl", "-m", "g::rw-", f)
    print(f"  setfacl -m g::rw- (the owning group gains write): {mode(f)} | {acl(f)}")
    run("setfacl", "-m", "g::r--", f)
    run("setfacl", "-m", f"u:{STANDIN}:rwx", d)
    print(f"  directory, setfacl -m u:4242:rwx (mask recalculated to the union): {mode(d)} | {acl(d)}")
    run("setfacl", "-n", "-m", f"u:{STANDIN}:rwx,m::r-x", d)
    print(f"  directory, setfacl -n -m u:4242:rwx,m::r-x (an explicit mask caps it): {mode(d)} | {acl(d)}")
    os.chmod(d, 0o770)
    print(f"  directory, chmod 0770 afterwards (a group-write chmod also widens the MASK): {mode(d)} | {acl(d)}")
    os.chmod(d, 0o750)


def e4(base):
    print("\n=== E4: user.* xattr permission matrix (the rule is the permission bits, not ownership) ===")
    d = os.path.join(base, "e4_xattr")
    os.mkdir(d, 0o700)
    for m in (0o400, 0o600, 0o200):
        p = os.path.join(d, f"file_{m:03o}")
        write_file(p, b"x\n", 0o600)
        os.chmod(p, m)
        attempt(f"set on a file {m:04o}", lambda p=p: os.setxattr(p, XNAME, b"1"))
        attempt(f"get on a file {m:04o}", lambda p=p: str(os.getxattr(p, XNAME)))
        os.chmod(p, 0o600)
    for m in (0o500, 0o700):
        p = os.path.join(d, f"dir_{m:03o}")
        os.mkdir(p, 0o700)
        os.chmod(p, m)
        attempt(f"set on a directory {m:04o}", lambda p=p: os.setxattr(p, XNAME, b"1"))
        os.chmod(p, 0o700)
    p = os.path.join(d, "dir_sticky_1777")
    os.mkdir(p, 0o700)
    os.chmod(p, 0o1777)
    attempt("set on a sticky directory 1777, as its OWNER (a non-owner is refused: xattr(7); does not transfer)", lambda: os.setxattr(p, XNAME, b"1"))
    os.chmod(p, 0o700)


def main():
    real = os.path.realpath(SCRATCH)
    if real != SCRATCH or not os.path.isdir(real):
        die(f"{SCRATCH} is not a real directory")
    fs = run("findmnt", "-n", "-o", "SOURCE,FSTYPE", "-T", real)
    print(f"scratch: {real} on {fs}; uid={os.getuid()} euid={os.geteuid()}; standin uid {STANDIN}")
    if os.geteuid() == 0:
        die("must not run as root")
    stamp = time.strftime("%Y%m%dT%H%M%SZ", time.gmtime())
    base = os.path.join(real, f"run-{stamp}")
    os.mkdir(base, 0o700)
    print(f"run directory: {os.path.relpath(base, STUDY)}")
    os.chdir(base)
    try:
        e1(base)
        e2(base)
        e3(base)
        e4(base)
    finally:
        print("\n=== cleanup: strip every ACL (nothing grants uid 4242 anything) and make the tree deletable ===")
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
