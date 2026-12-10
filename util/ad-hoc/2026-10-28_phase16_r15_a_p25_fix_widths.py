#!/usr/bin/env python
# Archived 2026-10-28: Phase 16 review, round 15, Lane 16P-R15A (replay and re-derivation of round 14's pass, records, probes, the G5 tool's fourth refusal and the lane-o re-archive) (lane 'a').
# Its own probe, copied from the lane's scratch path 'p25_fix_widths.py'; content unchanged below this header.
# Paths and ports inside are the lane's own. Archived by util/ad-hoc/2026-10-24_archive_phase16_lane_probes.py.
"""Lane 16P-R15A probe p25: widths of the replacement texts this lane proposes for the G5 tool's docstring (the
--self-test bullet's count, and the fourth refusal's description), checked against 120; and a check that each old
text occurs once in the tool as frozen at 216b4985 (g5/g5_tool_216.py). Writes nothing.
"""

import sys
from pathlib import Path

HERE = Path(__file__).resolve().parent
OLD_A = """  the round trip, and an import line inside a string, which is not taken for the module's (round 12); and, since
  round 13, the three refusals above, three modules with no top-level import (a docstring only, no import, imports
  only inside ``try``), and the import placed after a ``from __future__`` import and before a ``try`` (17 checks).
"""
NEW_A = """  the round trip, and an import line inside a string, which is not taken for the module's (round 12); since round
  13, the first three refusals above, three modules with no top-level import (a docstring only, no import, imports
  only inside ``try``), and the import placed after a ``from __future__`` import and before a ``try``; and, since
  round 14, the fourth refusal (18 checks).
"""
OLD_B = """module's last top-level import, after which the added import would go. Since round 14 (Lane 16P-R14A) a fourth is: a
module-level use of ``Path`` before the module's own ``from pathlib import Path``. The checks are wider than the
failures they guard, so a few shapes that run are refused too; a refusal writes nothing.
"""
NEW_B = """module's last top-level import, after which the added import would go. Since round 14 (Lane 16P-R14A) a fourth is: a
mention of the name ``Path`` anywhere in a top-level statement that starts before the module's own first
``from pathlib import Path``. The checks are wider than the failures they guard, so a few shapes that run are refused
too; a refusal writes nothing.
"""


def main():
    tool = (HERE / "g5" / "g5_tool_216.py").read_text(encoding="utf-8")
    for label, old, new in (("A --self-test count", OLD_A, NEW_A), ("B fourth refusal", OLD_B, NEW_B)):
        print(label, "old occurs:", tool.count(old), " new widths:", [len(x) for x in new.rstrip("\n").split("\n")])
    return 0


if __name__ == "__main__":
    sys.exit(main())
