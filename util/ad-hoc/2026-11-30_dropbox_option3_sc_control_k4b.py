#!/usr/bin/env python3
"""Lane SC control K4b (study round 2): rename over a file in an r-x directory, as the owner.

Project: juniper-ml
Sub-Project: ad-hoc tooling (backup infrastructure, Phase E route study: validation round 2, lane SC, control K4b)
Author: Paul Calnon
Created: 2026-11-30
Status: ad-hoc -- investigation (a scratch control; writes only under the repository's
        tmp/phase-e/study-val-r2/lane-sc/, the lane directory the original ran in: "beside this script" below means
        beside the original; it sets no ACL)
Retire when: RETAINED -- ad-hoc scripts are kept as provenance of record (Overtoad policy 2026-08-25)
Related: notes/JUNIPER_2026-11-30_JUNIPER-ECOSYSTEM_BACKUP-DROPBOX-DEDICATED-USER-ROUTE-STUDY.md (SC-K4's rename, §8.3);
         reports/2026-11-30_backup-dropbox-dedicated-user-study/ (experiments/sc_control_k4b.out, the recorded output
         of this script's run of 2026-11-30, run directory scratch-k4b-20261130T024657Z)

Adapted from tmp/phase-e/study-val-r2/lane-sc/sc_control_k4b.py (sha256 368e9d7a0177ac5a...), the script that
produced that output. Two changes only: this header (and the interpreter line above it), and the lane directory,
derived from the repository root instead of from the script's own directory, which is now util/ad-hoc/. What the
script does is unchanged.
Run: /usr/bin/python3 -I util/ad-hoc/2026-11-30_dropbox_option3_sc_control_k4b.py

A different file renamed over the entry (E2 row d's staged replacement) against a hard link to the same inode renamed
over it, which rename(2) makes a no-op: "If oldpath and newpath are existing hard links referring to the same file,
then rename() does nothing, and returns a success status." Writes only a scratch directory beside this script; no ACLs.
"""

import os
import time
from pathlib import Path

lane = str(Path(__file__).resolve().parents[2] / "tmp" / "phase-e" / "study-val-r2" / "lane-sc")  # util/ad-hoc/ -> the repository root
run = os.path.join(lane, "scratch-k4b-" + time.strftime("%Y%m%dT%H%M%SZ", time.gmtime()))
os.mkdir(run, 0o700)
m = os.path.join(run, "master")
w = os.path.join(run, "writable")
os.mkdir(m)
os.mkdir(w)
with open(os.path.join(m, "vol"), "w") as fh:
    fh.write("orig\n")
with open(os.path.join(w, "staged"), "w") as fh:
    fh.write("new revision\n")
os.link(os.path.join(m, "vol"), os.path.join(w, "same-inode-link"))
os.chmod(m, 0o550)
for src in ("staged", "same-inode-link"):
    try:
        os.rename(os.path.join(w, src), os.path.join(m, "vol"))
        print(f"rename writable/{src} over master/vol: OK")
    except OSError as e:
        print(f"rename writable/{src} over master/vol: {e.strerror}")
with open(os.path.join(m, "vol")) as fh:
    print("master/vol content after:", fh.read().strip())
os.chmod(m, 0o750)
print("run directory:", os.path.basename(run))
