#!/usr/bin/env python3
# Archived 2026-10-25: Phase 16 review, round 3, Lane 16P-R3B (adversarial on round 2's changes, the handoff chain and the landing) (lane 'b').
# Its own probe, copied from the lane's tmpfs scratch path 'p07_reloc_rows.py'; content unchanged below this header.
# Paths and ports inside are the lane's own. Archived by util/ad-hoc/2026-10-24_archive_phase16_lane_probes.py.
"""Lane 16P-R3B: the relocation JSONL at 5b6fdb57 against 486e05ba's.

- the rows 5b6fdb57 adds, and whether any 486e05ba row changed;
- rows attributing a known service port to a file (a port inherited as a line number);
- NOFILE rows with their rev, to check the README's three misattributions;
- code fences or other runs of 3+ backticks in the port source.
"""
import json
import re
from collections import Counter
from pathlib import Path

OUT = Path(__file__).resolve().parent / "out"
new = [json.loads(x) for x in (OUT / "reloc_5b6f.jsonl").read_text().splitlines()]
old = [json.loads(x) for x in (OUT / "reloc_486e.jsonl").read_text().splitlines()]


def key(r):
    return (r.get("file"), tuple(r["old"]), r.get("rev"), r["status"], tuple(r["new"]) if r.get("new") else None)


oc = Counter(key(r) for r in old)
nc = Counter(key(r) for r in new)
added = nc - oc
removed = oc - nc
print("rows added at 5b6f:", sum(added.values()))
for k in added:
    print("  +", k)
print("rows removed at 5b6f:", sum(removed.values()))
for k in removed:
    print("  -", k)
PORTS = {8051, 8052, 8053, 8058, 8059, 8101, 8202}
for i, r in enumerate(new, 1):
    if r.get("file") and r["old"][0] == r["old"][1] and r["old"][0] in PORTS:
        print("PORT-SHAPED LINE IN A FILE:", i, r.get("file"), r["old"], r["status"], r["context"][:120])
print("NOFILE rows:")
for i, r in enumerate(new, 1):
    if r["status"] == "NOFILE":
        print(f"  line {i}: old {r['old']} rev {r['rev']} | {r['context'][:110]}")
print("status tally:", Counter(r["status"] for r in new))
src = (OUT / "port_source.md").read_text()
for m in re.finditer(r"`{3,}", src):
    ln = src.count("\n", 0, m.start()) + 1
    print("3+ backticks at port source line", ln)
dbl = [src.count("\n", 0, m.start()) + 1 for m in re.finditer(r"(?<!`)``(?!`)", src)]
print("double-backtick runs at lines:", dbl)
