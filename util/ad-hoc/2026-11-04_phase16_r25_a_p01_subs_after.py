#!/usr/bin/env python3
# Archived 2026-11-04: Phase 16 review, round 25, Lane 16P-R25A (replay and re-derivation of round 24's generated pass, its builder, test and template, its wrapped texts, records, archive section, probes, lane o and banners) (lane 'a').
# Its own probe, copied from the lane's scratch path 'p01_subs_after.py'; content unchanged below this header.
# Paths and ports inside are the lane's own. Archived by util/ad-hoc/2026-10-24_archive_phase16_lane_probes.py.
"""Lane 16P-R25A probe 01: for each of round 24's 24 substitutions, count its old and new text in the
da8a682d copy (before) and in the c356c26c copy (after), and report which substitution would match again
on a second run.  Run: python3 p01_subs_after.py <pass.py> <before_root> <after_root>"""
import importlib.util
import sys
from pathlib import Path

pass_path, before_root, after_root = sys.argv[1], Path(sys.argv[2]), Path(sys.argv[3])
spec = importlib.util.spec_from_file_location("pass_r24", pass_path)
mod = importlib.util.module_from_spec(spec)
spec.loader.exec_module(mod)
for k, (path, old, new) in enumerate(mod.SUBS):
    b = (before_root / path).read_text(encoding="utf-8")
    a = (after_root / path).read_text(encoding="utf-8")
    print(f"{k:2d} {Path(path).name[:48]:48s} before: old={b.count(old)} new={b.count(new)}  after: old={a.count(old)} new={a.count(new)}  old_lines={old.count(chr(10))+1} new_lines={new.count(chr(10))+1}")
