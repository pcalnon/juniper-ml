#!/usr/bin/env python3
"""Lane SA control C5: does a user.* xattr write, or a chmod to the same mode, move a file's ctime (G8's ledger)?
Scratch only, inside this lane directory.

Project: juniper-ml
Sub-Project: ad-hoc tooling (backup infrastructure, Phase E route study: validation round 1, lane SA, control C5)
Author: Paul Calnon
Created: 2026-11-30
Status: ad-hoc -- investigation (a scratch control; writes only under the repository's
        tmp/phase-e/study-val-r1/lane-sa/scratch/, the lane directory the original ran in; it sets no ACL, and removes
        the one xattr it sets)
Retire when: RETAINED -- ad-hoc scripts are kept as provenance of record (Overtoad policy 2026-08-25)
Related: notes/JUNIPER_2026-11-30_JUNIPER-ECOSYSTEM_BACKUP-DROPBOX-DEDICATED-USER-ROUTE-STUDY.md (SA-C5, §8.3; G8);
         reports/2026-11-30_backup-dropbox-dedicated-user-study/ (experiments/sa_control_c5.out, the recorded output
         of this script's run of 2026-11-30, run directory scratch/run-20261130T020117Z-c5)

Adapted from tmp/phase-e/study-val-r1/lane-sa/sa_control_c5.py (sha256 5eaf0b22d9f21a35...), the script that
produced that output. Two changes only: this header (with the Run line below, which replaces the original's), and
the lane directory, derived from the repository root instead of an absolute path. What the script does is unchanged.
Run: /usr/bin/python3 -I util/ad-hoc/2026-11-30_dropbox_option3_sa_control_c5.py
"""
import os
import time
from pathlib import Path

LANE = str(Path(__file__).resolve().parents[2] / "tmp" / "phase-e" / "study-val-r1" / "lane-sa")  # util/ad-hoc/ -> the repository root
d = os.path.join(LANE, "scratch", "run-" + time.strftime("%Y%m%dT%H%M%SZ", time.gmtime()) + "-c5")
os.mkdir(d, 0o700)
f = os.path.join(d, "vol.dat")
fd = os.open(f, os.O_CREAT | os.O_EXCL | os.O_WRONLY, 0o640)
os.write(fd, b"x")
os.close(fd)
st0 = os.lstat(f)
time.sleep(0.05)
os.setxattr(f, "user.study_test", b"1")
st1 = os.lstat(f)
time.sleep(0.05)
os.chmod(f, 0o640)
st2 = os.lstat(f)
print("C5 ctime moves on setxattr:", st1.st_ctime_ns != st0.st_ctime_ns,
      "| mtime moves on setxattr:", st1.st_mtime_ns != st0.st_mtime_ns,
      "| ctime moves on a same-mode chmod:", st2.st_ctime_ns != st1.st_ctime_ns,
      "| size/inode unchanged:", (st2.st_size, st2.st_ino) == (st0.st_size, st0.st_ino))
os.removexattr(f, "user.study_test")
print("run dir:", os.path.relpath(d, LANE))
