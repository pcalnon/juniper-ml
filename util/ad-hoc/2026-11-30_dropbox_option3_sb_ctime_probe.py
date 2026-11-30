#!/usr/bin/env python3
"""Lane SB probe (study round 1): does a user.* xattr write, or an ACL reapplication, move a file's ctime?

Project: juniper-ml
Sub-Project: ad-hoc tooling (backup infrastructure, Phase E route study: validation round 1, lane SB)
Author: Paul Calnon
Created: 2026-11-30
Status: ad-hoc -- investigation (a scratch experiment; files only inside the repository's
        tmp/phase-e/study-val-r1/lane-sb/, the lane directory the original ran in)
Retire when: RETAINED -- ad-hoc scripts are kept as provenance of record (Overtoad policy 2026-08-25)
Related: notes/JUNIPER_2026-11-30_JUNIPER-ECOSYSTEM_BACKUP-DROPBOX-DEDICATED-USER-ROUTE-STUDY.md (G8, §4);
         reports/2026-11-30_backup-dropbox-dedicated-user-study/ (experiments/sb_ctime_probe.out, the recorded output
         of this script's run of 2026-11-30, run directory scratch-ctime-20261130T014928Z)

Adapted from tmp/phase-e/study-val-r1/lane-sb/sb_ctime_probe.py (sha256 93ac9ff9e6a08def...), the script that
produced that output. Two changes only: this docstring replaces the original's header comment (its purpose text is
kept below), and the lane directory is derived from the repository root instead of from the script's own directory,
which is now util/ad-hoc/. What the script does is unchanged.
Run: /usr/bin/python3 -I util/ad-hoc/2026-11-30_dropbox_option3_sb_ctime_probe.py

Purpose (the original's): Does a user.* xattr write, or an ACL reapplication, move a file's ctime and leave its mtime,
size and inode alone? (Tests the study's guardrail G8, a ledger alerting on any ctime change.)
uid 4242 (no account holds it) stands in for the client in the ACL entry, as in the study's E2.
"""
import os
import subprocess
import sys
import time
from pathlib import Path

lane = str(Path(__file__).resolve().parents[2] / "tmp" / "phase-e" / "study-val-r1" / "lane-sb")  # util/ad-hoc/ -> the repository root
run = os.path.join(lane, "scratch-ctime-" + time.strftime("%Y%m%dT%H%M%SZ", time.gmtime()))
os.mkdir(run, 0o700)
vol = os.path.join(run, "vol.dat")
with open(vol, "wb") as fh:
    fh.write(b"volume-bytes\n")
os.chmod(vol, 0o640)


def snap(label):
    st = os.stat(vol)
    print(f"{label:<44} ino={st.st_ino} size={st.st_size} mtime_ns={st.st_mtime_ns} ctime_ns={st.st_ctime_ns}")
    return st


print(f"run directory: {os.path.relpath(run, lane)}")
print(subprocess.run(["findmnt", "-n", "-o", "SOURCE,FSTYPE", "-T", run], capture_output=True, text=True).stdout.strip())
s0 = snap("created 0640")
time.sleep(1.1)
os.setxattr(vol, "user.com.example.attr", b"1")  # stands in for the client's own user.* attribute
s1 = snap("after setxattr user.* (the client's kind)")
time.sleep(1.1)
r = subprocess.run(["setfacl", "-m", "u:4242:rw-", vol], capture_output=True, text=True)
s2 = snap(f"after setfacl -m u:4242:rw- (rc={r.returncode})")
time.sleep(1.1)
r = subprocess.run(["setfacl", "-m", "u:4242:rw-", vol], capture_output=True, text=True)
s3 = snap(f"after the SAME setfacl again (rc={r.returncode})")
time.sleep(1.1)
os.chmod(vol, 0o640)
s4 = snap("after chmod 0640 (D-14's file step)")
for a, b, what in ((s0, s1, "setxattr"), (s1, s2, "setfacl"), (s2, s3, "same setfacl again"), (s3, s4, "chmod")):
    print(f"{what:<20} ctime moved={b.st_ctime_ns != a.st_ctime_ns} mtime moved={b.st_mtime_ns != a.st_mtime_ns} "
          f"size same={b.st_size == a.st_size} inode same={b.st_ino == a.st_ino}")
# cleanup: strip every ACL so nothing grants uid 4242 anything; keep the run directory under the retention rule
r = subprocess.run(["setfacl", "-R", "-b", run], capture_output=True, text=True)
left = subprocess.run(["getfacl", "-R", "-s", "-p", run], capture_output=True, text=True).stdout.strip()
print(f"setfacl -R -b rc={r.returncode}; objects still carrying an extended ACL: {left if left else 'none'}")
sys.exit(0)
