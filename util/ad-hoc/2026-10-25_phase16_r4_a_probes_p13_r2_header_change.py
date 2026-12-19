# Archived 2026-10-25: Phase 16 review, round 4, Lane 16P-R4A (replay and re-derivation of round 3's pass and tools) (lane 'a').
# Its own probe, copied from the lane's tmpfs scratch path 'probes/p13_r2_header_change.py'; content unchanged below this header.
# Paths and ports inside are the lane's own. Archived by util/ad-hoc/2026-10-24_archive_phase16_lane_probes.py.
"""Lane 16P-R4A probe p13: round 3's glob substitution on round 2's 51 probes changes exactly one line in each, the
archive header line, from "# Archived 2026-10-24: ..." to "# Archived 2026-10-25 (under round 1's date prefix): ...",
and nothing else; and no other file under util/ad-hoc changed between 5b6fdb57 and 45f3281f except those the brief
names (the pass's targets, the three tools, the new probes and the pass)."""
from pathlib import Path

LANE = Path("/tmp/claude-1000/-home-pcalnon-Development-python-Juniper-juniper-ml/537acbf9-3e35-4f0c-987e-c0012459ad15/scratchpad/lane16PR4A")
A = LANE / "trees" / "t_5b6fdb57" / "util" / "ad-hoc"
B = LANE / "trees" / "t_45f3281f" / "util" / "ad-hoc"
r2 = sorted(p.name for p in A.glob("2026-10-24_phase16_r2_*.py"))
ok = 0
where = {}
for n in r2:
    a = (A / n).read_text(encoding="utf-8").split("\n")
    b = (B / n).read_text(encoding="utf-8").split("\n")
    if len(a) != len(b):
        print("line count differs:", n)
        continue
    diffs = [i for i in range(len(a)) if a[i] != b[i]]
    good = (len(diffs) == 1 and a[diffs[0]].startswith("# Archived 2026-10-24: Phase 16 review, round 2, ")
            and b[diffs[0]] == a[diffs[0]].replace("# Archived 2026-10-24: ", "# Archived 2026-10-25 (under round 1's date prefix): ", 1)
            and (diffs[0] == 0 or (diffs[0] == 1 and a[0].startswith("#!"))))
    where[diffs[0] if diffs else None] = where.get(diffs[0] if diffs else None, 0) + 1
    ok += good
    if not good:
        print("NOT as stated:", n, diffs[:3])
print(f"round-2 probes: {len(r2)}; exactly the header line changed as stated: {ok}; changed line index -> files: {where}")
# remaining '2026-10-24' mentions in the 51 headers' first four lines (the archiver's own name is expected)
left = 0
for n in r2:
    head = (B / n).read_text(encoding="utf-8").split("\n")[:5]
    for ln in head:
        s = ln.replace("2026-10-24_archive_phase16_lane_probes.py", "").replace("2026-10-24_phase16_probes_codeql_fixes.py", "")
        if "2026-10-24" in s:
            left += 1
            print("   still 2026-10-24 in a header line:", n, ln[:120])
print("other 2026-10-24 dates left in the 51 headers:", left)

changed = []
names = sorted({p.name for p in A.iterdir()} | {p.name for p in B.iterdir()})
for n in names:
    pa, pb = A / n, B / n
    if not pa.exists():
        changed.append(("A", n))
    elif not pb.exists():
        changed.append(("D", n))
    elif pa.is_file() and pa.read_bytes() != pb.read_bytes():
        changed.append(("M", n))
kinds = {}
for st, n in changed:
    key = ("r2 probe" if "_phase16_r2_" in n else "r3 probe" if "_phase16_r3_" in n else n)
    kinds.setdefault((st, key if key in ("r2 probe", "r3 probe") else n), 0)
    kinds[(st, key if key in ("r2 probe", "r3 probe") else n)] += 1
for k, v in sorted(kinds.items()):
    print(" ", k, v)
