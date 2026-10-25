# Archived 2026-10-24: Phase 16 review, round 1, Lane 16P-A (replay and re-derivation) (lane 'a').
# Its own probe, copied from the lane's tmpfs scratch path 'probes/p03_extract_main_phases.py'; content unchanged below this header.
# Paths and ports inside are the lane's own. Archived by util/ad-hoc/2026-10-24_archive_phase16_lane_probes.py.
"""Lane 16P-A probe 03: extract main's Phases 12-15 from the parent ledger (f694a450) for quote checks."""
import sys, pathlib
S = pathlib.Path(sys.argv[1])
L = (S / "ledger_f694a450.md").read_text().splitlines()
heads = [i for i, l in enumerate(L) if l.startswith("## ")]
for name in ("## Phase 12 — 2026-10-19", "## Phase 13 —", "## Phase 14 —", "## Phase 15 —"):
    s = next(i for i in heads if L[i].startswith(name))
    e = next((j for j in heads if j > s), len(L))
    tag = name.split("—")[0].strip("# ").replace(" ", "")
    (S / f"main_{tag}.md").write_text("\n".join(L[s:e]) + "\n")
    print(tag, s + 1, e, e - s)
