#!/usr/bin/env python3
# Archived 2026-11-14: Phase 16 review, round 34, Lane 16P-R34A (replay and re-derivation, on 1e5ac104, of round 34's pre-launch pass, its build, builder check, fork drafts and orchestrator edits, fill, windows, record and banner on main, then of round 33's pass, builder, test, template, fills, records, archive section, probes, lane o, gate script and six banners) (lane 'a').
# Its own probe, copied from the lane's scratch path 'forkG/g_named_scripts.py'; content unchanged below this header.
# Paths and ports inside are the lane's own. Archived by util/ad-hoc/2026-10-24_archive_phase16_lane_probes.py.
"""Lane 16P-R34A, fork G: every script path or name (ending .py or .bash) that round 33's kept inline-command lists
and its gate script name, classed by where a reader of the freeze finds it: an archived round-33 lane-o file, a
tracked file of 4963cb52 (by path, or by the archive name of a scratch tool of an earlier round), or neither.

usage: g_named_scripts.py <ref_4963 root> <lstree_full_4963.txt> <file> [<file> ...]
Prints, per input file, the distinct names and each one's class; reads only.
"""
import re
import sys
from pathlib import Path

REF, LST = Path(sys.argv[1]), Path(sys.argv[2])
tracked = set()
for raw in LST.read_text(encoding="utf-8").splitlines():
    tracked.add(raw.split("\t", 1)[1])
adhoc = sorted(p.split("/")[-1] for p in tracked if p.startswith("util/ad-hoc/"))
NAME = re.compile(r"[A-Za-z0-9_./<>{},*-]*[A-Za-z0-9_*}]\.(?:py|bash)(?![A-Za-z0-9_])")


def classify(tok):
    base = tok.split("/")[-1]
    if tok in tracked:
        return "tracked path"
    if base in (p.split("/")[-1] for p in tracked) and "/" not in tok:
        return "tracked (by base name)"
    m = re.match(r"^r(\d+)_(.+)$", base)
    if m:
        cands = [a for a in adhoc if a.endswith(f"_phase16_r{m.group(1)}_o_{base}")]
        if cands:
            return f"archived as util/ad-hoc/{cands[0]}"
    if re.match(r"^rd_.+\.py$", base):
        cands = [a for a in adhoc if a.endswith(f"_phase16_r33_o_r33_{base}")]
        if cands:
            return f"fork probe, archived as util/ad-hoc/{cands[0]}"
        cands = [a for a in adhoc if a.endswith(f"_o_r32_{base}")]
        if cands:
            return f"fork probe, NOT archived in round 33; round 32's copy is util/ad-hoc/{cands[0]}"
    if any(c in tok for c in "*{<"):
        return "pattern"
    return "NOT FOUND in the freeze"


for f in sys.argv[3:]:
    text = Path(f).read_text(encoding="utf-8", errors="replace")
    toks = sorted(set(NAME.findall(text)))
    print(f"== {f}: {len(toks)} distinct script names")
    counts = {}
    for t in toks:
        c = classify(t)
        key = c.split(" util/")[0] if c.startswith(("archived", "fork probe")) else c
        counts[key] = counts.get(key, 0) + 1
        if c in ("NOT FOUND in the freeze", "pattern") or c.startswith("fork probe, NOT"):
            print(f"   {t}: {c}")
    print("   classes:", counts)
