#!/usr/bin/env python3
# Archived 2026-11-14: Phase 16 review, round 34, Lane 16P-R34A (replay and re-derivation, on 1e5ac104, of round 34's pre-launch pass, its build, builder check, fork drafts and orchestrator edits, fill, windows, record and banner on main, then of round 33's pass, builder, test, template, fills, records, archive section, probes, lane o, gate script and six banners) (lane 'a').
# Its own probe, copied from the lane's scratch path 'forkF/f_placeholders.py'; content unchanged below this header.
# Paths and ports inside are the lane's own. Archived by util/ad-hoc/2026-10-24_archive_phase16_lane_probes.py.
"""Fork F (Lane 16P-R34A): list every @@NAME@@ placeholder in the pre-launch pass's five unfilled sources, per source
with counts, and compare the set with the values file's keys + the gate script's two and with the names that
fork_pre/pre_fill_names.md mentions. Also: does any `@@` survive in the filled copies, the wrapped texts, the spec or
the pass? Reads only; prints names and counts.
"""
import json
import re
import sys
from pathlib import Path

ORCH = Path(sys.argv[1])
SOURCES = {
    "record_part1": ORCH / "r34_pre_record_part1.txt",
    "record_part2": ORCH / "r34_pre_record_part2.txt",
    "doc_src": ORCH / "r34_pre_doc_src.txt",
    "src_h1025": ORCH / "r34_pre_src_h1025.txt",
    "src_ledger": ORCH / "r34_pre_src_ledger.txt",
    "src_rest": ORCH / "r34_pre_src_rest.txt",
}
PAT = re.compile(r"@@([A-Z0-9_]+)@@")
allnames = {}
for label, p in SOURCES.items():
    text = p.read_text(encoding="utf-8")
    found = PAT.findall(text)
    per = {}
    for n in found:
        per[n] = per.get(n, 0) + 1
        allnames.setdefault(n, {})[label] = per[n]
    print(f"{label}: {len(found)} placeholders, {len(per)} names; stray '@@' pairs beyond names: {text.count('@@') - 2 * len(found)}")
print()
for n in sorted(allnames):
    print(f"  {n}: " + ", ".join(f"{k} x{v}" for k, v in allnames[n].items()))
for vf in ("r34_pre_values_trial.json", "r34_pre_values_trial2.json", "r34_pre_values_final.json"):
    keys = set(json.loads((ORCH / vf).read_text(encoding="utf-8")))
    gate = {"PRPATHS", "LINKFILES"}
    print(f"\n{vf}: {len(keys)} keys; with the gate script's two: {len(keys | gate)}")
    print("  in sources, not in values+gate:", sorted(set(allnames) - keys - gate))
    print("  in values+gate, not in sources:", sorted((keys | gate) - set(allnames)))
names_md = (ORCH / "fork_pre" / "pre_fill_names.md").read_text(encoding="utf-8")
mentioned = set(re.findall(r"\b([A-Z][A-Z0-9_]{3,})\b", names_md))
print("\npre_fill_names.md: placeholders in sources it does not mention:", sorted(set(allnames) - mentioned))
print("pre_fill_names.md mentions (upper-case tokens) not in sources:", sorted(n for n in mentioned if n not in allnames))
fpv = set(json.loads((ORCH / "fork_pre" / "pre_fill_values_trial.json").read_text(encoding="utf-8")))
print("fork_pre/pre_fill_values_trial.json keys:", len(fpv), "; vs sources: missing", sorted(set(allnames) - fpv - {"PRPATHS", "LINKFILES"}), "extra", sorted(fpv - set(allnames)))
print()
for f in ("r34_pre_record_src_filled.txt", "r34_pre_record_wrapped.txt", "r34_pre_doc_src_filled.txt", "r34_pre_doc_wrapped.txt", "r34_pre_src_h1025_filled.txt", "r34_pre_src_ledger_filled.txt", "r34_pre_src_rest_filled.txt", "r34_pre_spec_src.txt", "r34_pre_spec.txt", "pass_r34_pre_template.py.txt"):
    t = (ORCH / f).read_text(encoding="utf-8")
    print(f"{f}: '@@' count {t.count('@@')}")
