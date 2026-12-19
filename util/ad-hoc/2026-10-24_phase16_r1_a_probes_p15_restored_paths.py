# Archived 2026-10-24: Phase 16 review, round 1, Lane 16P-A (replay and re-derivation) (lane 'a').
# Its own probe, copied from the lane's tmpfs scratch path 'probes/p15_restored_paths.py'; content unchanged below this header.
# Paths and ports inside are the lane's own. Archived by util/ad-hoc/2026-10-24_archive_phase16_lane_probes.py.
"""Lane 16P-A probe 15: write the list of files the freeze restores from the 2026-10-10 work (every A/M path except
the ledger, phase16-port/ and the relocator), one per line, for a pathspec-from-file git diff against 1c38266a."""
import sys
from pathlib import Path

S = Path(sys.argv[1])
rows = [l.rstrip("\n").split("\t") for l in (S / "freeze_name_status.txt").read_text().splitlines() if l.strip()]
keep = []
for st, p in rows:
    if p.startswith("notes/JUNIPER_2026-08-09_JUNIPER-CANOPY_E2E-VALIDATION-EVIDENCE.md"):
        continue
    if p.startswith("reports/e2e-canopy-2026-09-02/phase16-port/"):
        continue
    if p == "util/ad-hoc/2026-10-23_phase16_canopy_line_relocator.py":
        continue
    keep.append(p)
(S / "restored_paths.txt").write_text("\n".join(keep) + "\n")
print(len(keep))
