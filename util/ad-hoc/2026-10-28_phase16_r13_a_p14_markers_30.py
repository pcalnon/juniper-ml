#!/usr/bin/env python3
# Archived 2026-10-28: Phase 16 review, round 13, Lane 16P-R13A (replay and re-derivation of round 12's pass, records, probes, the G5 tool's ast change and p06's fix) (lane 'a').
# Its own probe, copied from the lane's scratch path 'p14_markers_30.py'; content unchanged below this header.
# Paths and ports inside are the lane's own. Archived by util/ad-hoc/2026-10-24_archive_phase16_lane_probes.py.
"""Lane 16P-R13A probe 14: the 30 archived files (arch30/): detect-private-key markers (built by concatenation, so this
file holds none whole), the archiver's secret and email shapes. Prints counts and file names only."""

import importlib.util
from pathlib import Path

HERE = Path(__file__).resolve().parent
spec = importlib.util.spec_from_file_location("arch", HERE / "tools" / "archiver_cc2.py")
arch = importlib.util.module_from_spec(spec)
spec.loader.exec_module(arch)
B = "BEGIN "
K = " PRIVATE KEY"
MARKERS = [B + "RSA" + K, B + "DSA" + K, B + "EC" + K, B + "OPENSSH" + K, B + "PRIVATE KEY", "PuTTY-User-" + "Key-File-2", B + "SSH2 ENCRYPTED" + K, B + "PGP" + K + " BLOCK", B + "ENCRYPTED" + K, B + "OpenVPN Static key V1"]
hits = []
for p in sorted((HERE / "arch30").glob("*.py")):
    t = p.read_text(encoding="utf-8")
    m = [i for i, s in enumerate(MARKERS) if s in t]
    s = bool(arch.SECRET.search(t))
    e = len(arch.emails(t))
    if m or s or e:
        hits.append((p.name, m, s, e))
print("files", len(list((HERE / "arch30").glob("*.py"))), "hits (name, marker idx, secret-shape, email count):", hits)
