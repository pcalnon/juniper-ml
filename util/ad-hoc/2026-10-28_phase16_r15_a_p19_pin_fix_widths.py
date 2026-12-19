#!/usr/bin/env python
# Archived 2026-10-28: Phase 16 review, round 15, Lane 16P-R15A (replay and re-derivation of round 14's pass, records, probes, the G5 tool's fourth refusal and the lane-o re-archive) (lane 'a').
# Its own probe, copied from the lane's scratch path 'p19_pin_fix_widths.py'; content unchanged below this header.
# Paths and ports inside are the lane's own. Archived by util/ad-hoc/2026-10-24_archive_phase16_lane_probes.py.
"""Lane 16P-R15A probe p19: widths of a hand-wrapped replacement for the ledger's line-pin lines 13503-13506 at
216b4985, and a check that its words equal the frozen lines' words (so the replacement changes wrapping only).
Reads gitobj/216/. Writes nothing.
"""

import sys
from pathlib import Path

HERE = Path(__file__).resolve().parent
NEW = [
    "    `:105` → `:112`; `:116` → `:130`; `:213-224` → `:227-238`; `:231-244` → `:245-258`; and every cited line from",
    "    `:361` on +16, among them `:379` → `:395`, `:521` → `:537`, `:556-560` → `:572-576`, `:572-576` → `:588-592`,",
    "    `:599-602` → `:615-618` and `:608` → `:624`; `:115` and part of `:355-360` rewritten) and",
]


def main():
    lines = (HERE / "gitobj" / "216" / "notes" / "JUNIPER_2026-08-09_JUNIPER-CANOPY_E2E-VALIDATION-EVIDENCE.md").read_text(encoding="utf-8").split("\n")
    old = lines[13502:13506]
    print("old widths:", [len(x) for x in old])
    print("new widths:", [len(x) for x in NEW])
    print("same words:", " ".join(" ".join(old).split()) == " ".join(" ".join(NEW).split()))
    return 0


if __name__ == "__main__":
    sys.exit(main())
