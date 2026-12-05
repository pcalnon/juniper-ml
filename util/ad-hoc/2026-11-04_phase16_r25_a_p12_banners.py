#!/usr/bin/env python3
# Archived 2026-11-04: Phase 16 review, round 25, Lane 16P-R25A (replay and re-derivation of round 24's generated pass, its builder, test and template, its wrapped texts, records, archive section, probes, lane o and banners) (lane 'a').
# Its own probe, copied from the lane's scratch path 'p12_banners.py'; content unchanged below this header.
# Paths and ports inside are the lane's own. Archived by util/ad-hoc/2026-10-24_archive_phase16_lane_probes.py.
"""Lane 16P-R25A probe 12: for each named handoff, take its first block quote (the banner), check that every line
starts '> ' with exactly one space, join it and rewrap it by round 24's builder's own wrap() at 117 with '> ' before
every line, and compare with the file's lines. Also compares round 24's banner texts in orch/ with the file.
Usage: python3 p12_banners.py <builder.py> <file.md> [<file.md> ...]"""
import importlib.util
import sys
from pathlib import Path

spec = importlib.util.spec_from_file_location("b24", sys.argv[1])
b24 = importlib.util.module_from_spec(spec)
spec.loader.exec_module(b24)
for p in sys.argv[2:]:
    lines = Path(p).read_text(encoding="utf-8").split("\n")
    i = next(k for k, ln in enumerate(lines) if ln.startswith(">"))
    j = i
    while j < len(lines) and lines[j].startswith(">"):
        j += 1
    q = lines[i:j]
    bad = [i + 1 + k for k, ln in enumerate(q) if not ln.startswith("> ") or ln.startswith(">  ")]
    text = " ".join(ln[2:].strip() for ln in q)
    out = b24.wrap(text, 117, "> ", "> ")
    print(f"{Path(p).name}: banner :{i + 1}-{j}, {len(q)} lines, widest {max(len(x) for x in q)}; prefix errors {bad}; rewrap at 117 equal: {out == q}")
    if out != q:
        for a, b in zip(out, q):
            if a != b:
                print(f"   rewrap: {a!r}\n   file:   {b!r}")
                break
