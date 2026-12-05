# Archived 2026-10-24: Phase 16 review, round 1, Lane 16P-A (replay and re-derivation) (lane 'a').
# Its own probe, copied from the lane's tmpfs scratch path 'probes/p14_number_trace.py'; content unchanged below this header.
# Paths and ports inside are the lane's own. Archived by util/ad-hoc/2026-10-24_archive_phase16_lane_probes.py.
"""Lane 16P-A probe 14: every numeric token in Phase 16 and the eight edits, traced to the 2026-10-10 port source
and to the parent ledger (main's text). Prints numbers found in neither, and numbers found only in main.

Numbers are matched as tokens (e.g. 30.1, 34.9-42.0, 4f69524b are not numbers; 31.7 is). Line references (:NNN)
are excluded here; they are checked by the relocation probes.
"""
import re
import sys
from pathlib import Path

S = Path(sys.argv[1])
diff = (S / "ledger_diff.txt").read_text().splitlines()
added = [l[1:] for l in diff if l.startswith("+") and not l.startswith("+++")]
src = (S / "port_source_archived.md").read_text()
main = (S / "ledger_f694a450.md").read_text()
a0 = (S / "ledger_a0c731e2.md").read_text()

NUM = re.compile(r"(?<![\w.:#`/-])(\d+(?:[.,]\d+)?)(?:\s?(?:%|s|ms|min))?(?![\w`/])")
LINEREF = re.compile(r":\d+(?:-\d+)?")


def numbers(text):
    t = LINEREF.sub(" ", text)
    t = re.sub(r"`[^`]*`", " ", t)  # drop code spans (shas, paths, ids)
    t = re.sub(r"F-[A-Z]+-\d+", " ", t)
    t = re.sub(r"#\d+", " ", t)
    t = re.sub(r"\b(?:item|items|Phase|Phases|round|rounds|segment|segments|Lane|O)\s+\d+", " ", t)
    t = re.sub(r"\b\d{4}-\d{2}-\d{2}\b", " ", t)
    t = re.sub(r"\b\d{2}:\d{2}(?::\d{2})?\b", " ", t)
    return set(m.group(1) for m in NUM.finditer(t))


add_nums = set()
per_line = {}
for i, l in enumerate(added):
    ns = numbers(l)
    for n in ns:
        per_line.setdefault(n, []).append(i)
    add_nums |= ns
src_nums = numbers(src)
main_nums = numbers(main)
a0_nums = numbers(a0)
only_main = sorted(n for n in add_nums if n not in src_nums and n in main_nums)
neither = sorted(n for n in add_nums if n not in src_nums and n not in main_nums)
in_a0_not_src = sorted(n for n in neither if n in a0_nums)
print("numbers in Phase 16 + edits:", len(add_nums))
print("in port source:", len(add_nums & src_nums))
print("not in port source but in main's ledger:", only_main)
print("in neither:", neither)
print("of those, in the full a0c731e2 ledger:", in_a0_not_src)
for n in neither:
    for i in per_line[n][:3]:
        print(f"  {n}: {added[i][:220]}")
