#!/usr/bin/env python3
# Archived 2026-10-28: Phase 16 review, round 14, Lane 16P-R14A (replay and re-derivation of round 13's pass, records, probes, the G5 tool's three new refusals and the archive of round 12's rebuild check) (lane 'a').
# Its own probe, copied from the lane's scratch path 'p16_by_content.py'; content unchanged below this header.
# Paths and ports inside are the lane's own. Archived by util/ad-hoc/2026-10-24_archive_phase16_lane_probes.py.
"""Lane 16P-R14A p16: the blob ids of the four files round 13's by-content split did not recognise, and of the
orchestrator's excluded copies, against #2360's checker at 96c54b9f (136957546e59768a311ba8fe9d0b2f3a329431a3) and
canopy's src/frontend/dashboard_manager.py at 3f0fb949 (c752bfe1a90e717345f41c35c6a823e018419a1f), both from
``git rev-parse <rev>:<path>``; and whether any of round 13's 24 blob listings holds either id."""

import hashlib
from pathlib import Path

HERE = Path(__file__).resolve().parent
R13 = HERE.parents[1] / "phase16-round13"
R12 = HERE.parents[1] / "phase16-round12"
CHECKER = "136957546e59768a311ba8fe9d0b2f3a329431a3"
DM = "c752bfe1a90e717345f41c35c6a823e018419a1f"
FILES = {
    "lane a canary/canary_prescreen.py": R13 / "lane16PR13A" / "canary" / "canary_prescreen.py",
    "lane a tools/gtmp_96c5.py": R13 / "lane16PR13A" / "tools" / "gtmp_96c5.py",
    "lane b tools/tmp_path_literal_check_96c54b9f.py": R13 / "lane16PR13B" / "tools" / "tmp_path_literal_check_96c54b9f.py",
    "lane b canopy/dm_3f0f.py": R13 / "lane16PR13B" / "canopy" / "dm_3f0f.py",
    "orch canopy_dm_3f0fb949.py": R13 / "orch" / "canopy_dm_3f0fb949.py",
    "round 12 orch tmp_path_literal_check_96c54b9f.py": R12 / "orch" / "tmp_path_literal_check_96c54b9f.py",
}


def blob_id(data):
    return hashlib.sha1(b"blob %d\0" % len(data) + data).hexdigest()


def main():
    listed = set()
    for p in sorted((R13 / "blobs").glob("*.txt")):
        for ln in p.read_text(encoding="utf-8").splitlines():
            if ln.strip():
                listed.add(ln.split(" ", 1)[0])
    print(f"24 listings: {len(list((R13 / 'blobs').glob('*.txt')))} files, {len(listed)} distinct ids; checker listed: {CHECKER in listed}; dm listed: {DM in listed}")
    for label, p in FILES.items():
        b = blob_id(p.read_bytes())
        print(f"  {label}: {b[:12]} = checker {b == CHECKER}, = dashboard_manager@3f0fb949 {b == DM}, in a listing {b in listed}")


if __name__ == "__main__":
    main()
