# Archived 2026-11-15: Phase 16 review, round 35, Lane 16P-R35A (replay and re-derivation, on 9645cbbc, of round 35's pre-launch pass, its replay, builder check and spec, values and fills, four gate runs, the slip's evidence, record and figures, then of round 34's pass, its replay, build, two forks and the orchestrator's edits, values and fills, records, lane o's archive, banners and figures) (lane 'a').
# Its own probe, copied from the lane's scratch path 'p1_where_names_land.py'; content unchanged below this header.
# Paths and ports inside are the lane's own. Archived by util/ad-hoc/2026-10-24_archive_phase16_lane_probes.py.
"""Lane 16P-R35A, Part 1 item 3: where each values-file name lands (which template), and the filled text around it.

Reads (read-only) the pre-launch pass's templates and values in tmp/phase16-round35/orch/; prints, per name, the
templates holding @@NAME@@ and the count; then checks the filled copies equal the templates with the final values
(and PRPATHS 2,499, LINKFILES 1,791) substituted. Prints no '@'-bearing line of any source.
Usage: python3 -B p1_where_names_land.py <orch dir>
"""

import json
import re
import sys
from pathlib import Path

orch = Path(sys.argv[1])
vals = json.loads((orch / "r35_pre_values_final.json").read_text(encoding="utf-8"))
vals = dict(vals, PRPATHS="2,499", LINKFILES="1,791")
tmpls = {
    "record_part1": orch / "r35_pre_record_part1.txt",
    "record_part2": orch / "r35_pre_record_part2.txt",
    "doc_src": orch / "r35_pre_doc_src.txt",
    "src_h1025": orch / "r35_pre_src_h1025.txt",
    "src_ledger": orch / "r35_pre_src_ledger.txt",
    "src_rest": orch / "r35_pre_src_rest.txt",
}
texts = {k: p.read_text(encoding="utf-8") for k, p in tmpls.items()}
for name in sorted(vals):
    where = {k: t.count(f"@@{name}@@") for k, t in texts.items() if f"@@{name}@@" in t}
    print(f"{name:11s} {where}")
names_in_tmpls = set()
for t in texts.values():
    names_in_tmpls |= set(re.findall(r"@@([A-Z][A-Z0-9_]*)@@", t))
print("names in templates not in values:", sorted(names_in_tmpls - set(vals)))
# filled copies
pairs = [("record", texts["record_part1"] + texts["record_part2"], orch / "r35_pre_record_src_filled.txt"),
         ("doc", texts["doc_src"], orch / "r35_pre_doc_src_filled.txt"),
         ("src_h1025", texts["src_h1025"], orch / "r35_pre_src_h1025_filled.txt"),
         ("src_ledger", texts["src_ledger"], orch / "r35_pre_src_ledger_filled.txt"),
         ("src_rest", texts["src_rest"], orch / "r35_pre_src_rest_filled.txt")]
tmpl_join = (orch / "r35_pre_record_src_tmpl.txt").read_text(encoding="utf-8")
print("record_src_tmpl == part1+part2:", tmpl_join == texts["record_part1"] + texts["record_part2"])
for label, t, fpath in pairs:
    for k, v in vals.items():
        t = t.replace(f"@@{k}@@", v)
    print(f"{label} filled == template with final values: {t == fpath.read_text(encoding='utf-8')}")
