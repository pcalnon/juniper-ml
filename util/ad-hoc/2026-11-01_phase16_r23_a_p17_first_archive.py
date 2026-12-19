# Archived 2026-11-01: Phase 16 review, round 23, Lane 16P-R23A (replay and re-derivation of round 22's generated pass, its fixed spec builder and template, its wrapped texts, records, probes, hand edits and banners) (lane 'a').
# Its own probe, copied from the lane's scratch path 'p17_first_archive.py'; content unchanged below this header.
# Paths and ports inside are the lane's own. Archived by util/ad-hoc/2026-10-24_archive_phase16_lane_probes.py.
"""Lane 16P-R23A probe 17: round 22's first lane-o archive (tmp/phase16-round22/orch/o_first_archive/) against the
final one (7be65215, extracted to adhoc7/): which lines differ in each file, and the header lines' widths.
    python3 p17_first_archive.py
"""

from pathlib import Path

HERE = Path(__file__).resolve().parent
FIRST = HERE.parent.parent / "phase16-round22/orch/o_first_archive"
FINAL = HERE / "adhoc7/util/ad-hoc"
HOME = str(Path.home())

widest_first, widest_final = 0, 0
for p in sorted(FIRST.iterdir()):
    a = p.read_text(encoding="utf-8").split("\n")
    b = (FINAL / p.name).read_text(encoding="utf-8").split("\n")
    diff = [k + 1 for k, (x, y) in enumerate(zip(a, b)) if x != y]
    head_a = [ln for ln in a[:5] if ln.startswith("# ")]
    head_b = [ln for ln in b[:5] if ln.startswith("# ")]
    widest_first = max([widest_first] + [len(x) for x in head_a])
    widest_final = max([widest_final] + [len(x) for x in head_b])
    print(f"{p.name[19:]}: lines {len(a)} vs {len(b)}; differing line numbers {diff}; header widths first {[len(x) for x in head_a]} final {[len(x) for x in head_b]}")
    for k in diff:
        if k > 4:
            print(f"   :{k} first : {a[k - 1].replace(HOME, '<home>')[:150]}")
            print(f"   :{k} final : {b[k - 1].replace(HOME, '<home>')[:150]}")
print(f"widest header line: first {widest_first}, final {widest_final}")
