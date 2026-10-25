# Archived 2026-10-24: Phase 16 review, round 1, Lane 16P-A (replay and re-derivation) (lane 'a').
# Its own probe, copied from the lane's tmpfs scratch path 'probes/p01_extract_sections.py'; content unchanged below this header.
# Paths and ports inside are the lane's own. Archived by util/ad-hoc/2026-10-24_archive_phase16_lane_probes.py.
"""Lane 16P-A probe 01: extract Phase 12 (2026-10-10, a0c731e2) and Phase 16 (3050eaec) sections,
and check the archived port source is a faithful excerpt of a0c731e2."""
import sys, pathlib
S = pathlib.Path(sys.argv[1])
a0 = (S / "ledger_a0c731e2.md").read_text().splitlines()
fz = (S / "ledger_3050eaec.md").read_text().splitlines()
ps = (S / "port_source_archived.md").read_text().splitlines()

def section(lines, prefix):
    start = next(i for i, l in enumerate(lines) if l.startswith(prefix))
    end = next((j for j in range(start + 1, len(lines)) if lines[j].startswith("## ")), len(lines))
    return start, end

s, e = section(a0, "## Phase 12 — 2026-10-10")
p12 = a0[s:e]
(S / "p12_1010.md").write_text("\n".join(p12) + "\n")
print("a0c731e2 Phase 12: lines", s + 1, "to", e, "count", len(p12))
s2, e2 = section(fz, "## Phase 16 — 2026-10-23")
p16 = fz[s2:e2]
(S / "p16_freeze.md").write_text("\n".join(p16) + "\n")
print("3050eaec Phase 16: lines", s2 + 1, "to", e2, "count", len(p16))

# port source structure
print("port source lines:", len(ps))
for i, l in enumerate(ps[:5]):
    print("PS", i + 1, l[:150])
# Check: README says lines 1-631 and 1286-1453 of Phase 12 section, followed by pre-Phase-12 lines
# find whether ps[0:631] == p12[0:631]
def cmp(a, b, label):
    n = min(len(a), len(b))
    diffs = [i for i in range(n) if a[i] != b[i]]
    print(label, "len a", len(a), "len b", len(b), "first diffs", diffs[:5])
    return diffs
cmp(ps[0:631], p12[0:631], "ps[0:631] vs p12[0:631]")
# find where p12[1285] appears in ps
target = p12[1285]
idx = [i for i, l in enumerate(ps) if l == target]
print("p12 line 1286:", target[:120])
print("found in ps at", [i + 1 for i in idx])
