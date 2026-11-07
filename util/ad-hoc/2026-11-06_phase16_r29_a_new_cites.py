#!/usr/bin/env python3
# Archived 2026-11-06: Phase 16 review, round 29, Lane 16P-R29A (replay and re-derivation of round 28's generated pass, its builder, test and template, its filled and wrapped texts, records, archive section, probes, lane o, its hand-archived gate script and banners) (lane 'a').
# Its own probe, copied from the lane's scratch path 'new_cites.py'; content unchanged below this header.
# Paths and ports inside are the lane's own. Archived by util/ad-hoc/2026-10-24_archive_phase16_lane_probes.py.
"""List the line-number cites (`:N`, `:N-M`, "line N", "lines N") that round 28's pass adds: in each substitution's new
text but not its old, with 80 characters of context, by importing the frozen pass's SUBS from my scratch copy."""
import importlib.util
import re
from pathlib import Path

HERE = Path(__file__).resolve().parent
spec = importlib.util.spec_from_file_location("p28", HERE / "pass_r28.py")
p = importlib.util.module_from_spec(spec)
spec.loader.exec_module(p)
PAT = re.compile(r"(`:\d+(?:-\d+)?`|\blines? \d+(?:, \d+)*(?: and \d+)?)")
for k, (path, old, new) in enumerate(p.SUBS):
    olds = set(PAT.findall(old))
    flat = re.sub(r"\s+", " ", new)
    for m in PAT.finditer(flat):
        if m.group(0) in olds:
            continue
        ctx = flat[max(0, m.start() - 90):m.end() + 40]
        print(f"sub {k:2d} {Path(path).name[:40]:40s} {m.group(0):24s} ...{ctx}")
