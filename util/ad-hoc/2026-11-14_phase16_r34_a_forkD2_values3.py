#!/usr/bin/env python3
# Archived 2026-11-14: Phase 16 review, round 34, Lane 16P-R34A (replay and re-derivation, on 1e5ac104, of round 34's pre-launch pass, its build, builder check, fork drafts and orchestrator edits, fill, windows, record and banner on main, then of round 33's pass, builder, test, template, fills, records, archive section, probes, lane o, gate script and six banners) (lane 'a').
# Its own probe, copied from the lane's scratch path 'forkD2/values3.py'; content unchanged below this header.
# Paths and ports inside are the lane's own. Archived by util/ad-hoc/2026-10-24_archive_phase16_lane_probes.py.
"""Fork D2 of Lane 16P-R34A: round 33's three fill-values files (the fork's pass1, the trial, the final), key by key.

Prints, for each key, in which files it occurs and whether the values agree; with --show, each differing value
(cut to <cut> characters) and every final value. Also counts each key's occurrences as @@KEY@@ in the record's two
parts, the archive section's template, the banner's source and the docstring's source.

usage: values3.py <round 33 orch dir> [--show] [--cut N]
"""
import json
import sys
from pathlib import Path

orch = Path(sys.argv[1])
show = "--show" in sys.argv
cut = int(sys.argv[sys.argv.index("--cut") + 1]) if "--cut" in sys.argv else 400
names = ["r33_fill_values_pass1.json", "r33_fill_values_trial.json", "r33_fill_values_final.json"]
vals = [json.loads((orch / n).read_text(encoding="utf-8")) for n in names]
srcs = {
    "part1": (orch / "r33_record_part1.txt").read_text(encoding="utf-8"),
    "part2": (orch / "r33_record_part2.txt").read_text(encoding="utf-8"),
    "archive": (orch / "r33_archive_src_tmpl.txt").read_text(encoding="utf-8"),
    "banner": (orch / "banner_r33rp_src.txt").read_text(encoding="utf-8"),
    "doc": (orch / "template_doc_src.txt").read_text(encoding="utf-8"),
}
keys = []
for v in vals:
    for k in v:
        if k not in keys:
            keys.append(k)
print("keys per file:", [len(v) for v in vals], "union", len(keys))
for k in keys:
    row = [v.get(k) for v in vals]
    occ = {s: t.count(f"@@{k}@@") for s, t in srcs.items() if t.count(f"@@{k}@@")}
    tag = []
    tag.append("pass1==trial" if row[0] == row[1] else ("pass1 absent" if row[0] is None else "pass1!=trial"))
    tag.append("trial==final" if row[1] == row[2] else ("trial absent" if row[1] is None else "trial!=final"))
    print(f"{k}: {', '.join(tag)}; final {len(str(row[2])) if row[2] is not None else 'absent'} chars; placeholders {occ}")
    if show:
        if row[0] is not None and row[0] != row[1]:
            print(f"    pass1: {str(row[0])[:cut]}")
        if row[1] is not None and row[1] != row[2]:
            print(f"    trial: {str(row[1])[:cut]}")
        print(f"    final: {str(row[2])[:cut]}")
# placeholders in the sources that no values file names
import re
for s, t in srcs.items():
    names_in = sorted(set(re.findall(r"@@([A-Z0-9]+)@@", t)))
    print(f"placeholders in {s}: {names_in}")
