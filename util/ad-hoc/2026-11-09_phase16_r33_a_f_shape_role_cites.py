# Archived 2026-11-09: Phase 16 review, round 33, Lane 16P-R33A (replay and re-derivation of round 32's generated pass, its builder, test and template, the fork's drafts and the orchestrator's edits, its filled and wrapped texts, records, archive section, probes, lane o, its hand-archived gate script, and the six banners) (lane 'a').
# Its own probe, copied from the lane's scratch path 'f_shape/role_cites.py'; content unchanged below this header.
# Paths and ports inside are the lane's own. Archived by util/ad-hoc/2026-10-24_archive_phase16_lane_probes.py.
"""Undated role-qualified line cites into the four files round 32's pass moved (Lane 16P-R33A, shape fork, item 7.4).

Scans the given files (each wrapped text flattened per paragraph-free stream) for ``<role> `:N``` cites whose role
names h1025, the parent, the ledger or the archive record, and prints those not followed within 40 characters by a
dating word (``at `<sha>```, ``as archived``, ``there``, ``at the freeze``, ``at its writing``), with the cited
line's number, whether it lies at or after the first line round 32 changed in that file (so it moved), and context.

Usage: python3 -B role_cites.py <first-changed json-ish: h1025=11,parent=585,ledger=14242,archive=1371> <file> ...
"""

import re
import sys
from pathlib import Path

ROLES = {
    "h1025": r"h1025(?:'s)?",
    "parent": r"(?:the )?parent(?:'s)?(?: O13| C6)?",
    "ledger": r"(?:the )?ledger(?:'s)?",
    "archive": r"(?:the )?(?:probe-)?archive record(?:'s)?",
}
DATED = re.compile(r"^[^.;]{0,40}?(at `[0-9a-f]{7,8}`|as archived|there\b|at the freeze|at its writing|at `HEAD`)")


def main():
    first = dict(kv.split("=") for kv in sys.argv[1].split(","))
    for f in sys.argv[2:]:
        flat = re.sub(r"\s+", " ", re.sub(r"\n> ?", " ", Path(f).read_text(encoding="utf-8")))
        for role, pat in ROLES.items():
            for m in re.finditer(pat + r",? \(?`:(\d+)(?:-(\d+))?`", flat):
                n = int(m.group(1))
                after = flat[m.end():m.end() + 60]
                d = DATED.match(after)
                if d:
                    continue
                moved = n >= int(first[role])
                print(f"{Path(f).name[:40]}\t{role}\t:{n}\t{'AFTER-FIRST-CHANGE' if moved else 'before'}\t...{flat[max(0, m.start() - 90):m.end()]}{after[:40]}")


if __name__ == "__main__":
    main()
