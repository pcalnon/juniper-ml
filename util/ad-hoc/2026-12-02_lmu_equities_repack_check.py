#!/usr/bin/env python3
"""
Re-pack each committed cells.tar.gz with the fixed pack_cells and compare every member (name, type, size, sha256 of
the content, mtime, owner) with the committed archive's.

Project: juniper-ml
Sub-Project: ad-hoc tooling
Author: Paul Calnon
Created: 2026-12-02
Status: ad-hoc -- investigation (LMU equities skill study, round-2 re-verification of lane B's MAJOR 3)
Retire when: RETAINED -- ad-hoc scripts are kept as provenance of record (Overtoad policy 2026-08-25)
Related: notes/JUNIPER_2026-12-01_JUNIPER-RECURRENCE_LMU-EQUITIES-SKILL-STUDY.md (Part J.2)

Run from the juniper-ml checkout root: python3 util/ad-hoc/2026-12-02_lmu_equities_repack_check.py
It extracts each suite's committed tarball under tmp/packtest_r2/ and exits 1 if any re-pack differs.
"""
import calendar
import hashlib
import importlib.util
import os
import shutil
import sys
import tarfile
import time

spec = importlib.util.spec_from_file_location("ae", "util/ad-hoc/2026-12-01_lmu_equities_archive_evidence.py")
ae = importlib.util.module_from_spec(spec)
spec.loader.exec_module(ae)
mtime = calendar.timegm(time.strptime("2026-12-02T00:00:00Z", "%Y-%m-%dT%H:%M:%SZ"))
root = "reports/2026-12-01_lmu-equities-skill-study/service/suites"
work = "tmp/packtest_r2"
shutil.rmtree(work, ignore_errors=True)
ok_all = True


def members(path):
    out = []
    with tarfile.open(path, "r:gz") as tf:
        for m in tf.getmembers():
            data = tf.extractfile(m).read() if m.isfile() else b""
            out.append((m.name, m.type, m.size, hashlib.sha256(data).hexdigest(), m.mtime, m.uid, m.gid))
    return out


for suite in sorted(os.listdir(root)):
    committed = os.path.join(root, suite, "cells.tar.gz")
    d = os.path.join(work, suite)
    os.makedirs(d)
    with tarfile.open(committed, "r:gz") as tf:
        tf.extractall(d, filter="data")
    out = ae.pack_cells(d, mtime)
    a, b = members(committed), members(out)
    same = a == b
    ok_all &= same
    print(f"{suite}: committed {len(a)} members, re-packed {len(b)}; identical members (name, type, size, sha256, mtime, owner): {same}")
    if not same:
        print("   first difference:", next(((x, y) for x, y in zip(a, b) if x != y), (len(a), len(b))))
sys.exit(0 if ok_all else 1)
