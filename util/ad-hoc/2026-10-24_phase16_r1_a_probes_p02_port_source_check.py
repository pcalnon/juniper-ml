# Archived 2026-10-24: Phase 16 review, round 1, Lane 16P-A (replay and re-derivation) (lane 'a').
# Its own probe, copied from the lane's tmpfs scratch path 'probes/p02_port_source_check.py'; content unchanged below this header.
# Paths and ports inside are the lane's own. Archived by util/ad-hoc/2026-10-24_archive_phase16_lane_probes.py.
# CodeQL fixes by util/ad-hoc/2026-10-24_phase16_probes_codeql_fixes.py: 0 open() closed; dropped import(s): re (from `import sys, pathlib, re`, recorded 2026-10-25 from the lane's scratch).
"""Lane 16P-A probe 02: verify the archived port source = Phase 12 lines 1-631 + 1286-1453 + pre-Phase-12 additions,
and that the pre-Phase-12 additions are exactly the lines a0c731e2's passes added (vs 2a69b817)."""
import sys, pathlib
S = pathlib.Path(sys.argv[1])
p12 = (S / "p12_1010.md").read_text().splitlines()
ps = (S / "port_source_archived.md").read_text().splitlines()
part2 = ps[631:631 + (1453 - 1285)]
ok2 = part2 == p12[1285:1453]
print("ps[631:799] == p12[1285:1453]:", ok2, len(part2))
rest = ps[631 + 168:]
print("remaining lines after part 2:", len(rest))
for i, l in enumerate(rest[:12]):
    print("R", i + 1, l[:160])
# pre-Phase-12 added lines in the diff 2a69b817..a0c731e2
d = (S / "diff_1010_base_to_a0c.txt").read_text().splitlines()
added_pre = []
in_p12 = False
for l in d:
    if l.startswith("+## Phase 12 — 2026-10-10"):
        in_p12 = True
    if l.startswith("+") and not l.startswith("+++") and not in_p12:
        added_pre.append(l[1:])
removed_pre = [l[1:] for l in d if l.startswith("-") and not l.startswith("---")]
print("added lines before Phase 12 in diff:", len(added_pre))
print("removed lines in diff:", len(removed_pre))
for l in removed_pre:
    print("REMOVED:", l[:200])
# Check that each added_pre line appears in rest
rs = set(rest)
missing = [l for l in added_pre if l not in rs and l.strip()]
print("added_pre lines missing from port-source tail:", len(missing))
for l in missing[:20]:
    print("MISSING:", l[:200])
extra = [l for l in rest if l not in set(added_pre) and l.strip()]
print("port-source tail lines not among added_pre:", len(extra))
for l in extra[:40]:
    print("EXTRA:", l[:200])
