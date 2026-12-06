# Archived 2026-11-09: Phase 16 review, round 33, Lane 16P-R33A (replay and re-derivation of round 32's generated pass, its builder, test and template, the fork's drafts and the orchestrator's edits, its filled and wrapped texts, records, archive section, probes, lane o, its hand-archived gate script, and the six banners) (lane 'a').
# Its own probe, copied from the lane's scratch path 'f_shape/role_cites2.py'; content unchanged below this header.
# Paths and ports inside are the lane's own. Archived by util/ad-hoc/2026-10-24_archive_phase16_lane_probes.py.
"""Undated cites into lines round 32's pass moved, anywhere in the given files (Lane 16P-R33A, shape fork, item 7.4).

For every backticked ``:N`` / ``:N-M`` cite, finds the nearest file role named in the 100 characters before it (h1025,
the parent, the ledger, the archive record, the PR body draft, and the round-25 frozen, round-28 reports-in, round-30
frozen and round-31 reports-in handoffs), skips it when a dating phrase follows within 50 characters, and prints it
when its first line lies after the first line round 32 changed in that file (its numbering moved, unless the cite is
read at an earlier commit). Usage: python3 -B role_cites2.py <file> [<file> ...]
"""

import re
import sys
from pathlib import Path

# first line (at 1067347f) after which round 32's pass shifted the file's numbering
FIRST = {"h1025": 40, "parent": 624, "ledger": 14247, "archive": 1377, "prdraft": 51, "r28rp": 22, "r30f": 28, "r31rp": 19}
ROLES = [
    ("h1025", r"h1025"),
    ("parent", r"parent's|the parent\b|O13|\bC6\b"),
    ("ledger", r"ledger"),
    ("archive", r"archive record|probe_archive_runs"),
    ("prdraft", r"PR body draft"),
    ("r28rp", r"round-28 reports-in|r28rp"),
    ("r30f", r"round-30 frozen|r30f"),
    ("r31rp", r"round-31 reports-in|r31rp"),
]
DATED = re.compile(r"^[^;]{0,50}?(at `[0-9a-f]{7,8}`|as archived|there\b|at the freeze|at its writing|as round \d+ placed|as written|are `[0-9a-f]{7,8}`'s)")
CITE = re.compile(r"`:(\d+)(?:-(\d+))?`")


def main():
    for f in sys.argv[1:]:
        flat = re.sub(r"\s+", " ", re.sub(r"\n> ?", " ", Path(f).read_text(encoding="utf-8")))
        for m in CITE.finditer(flat):
            before = flat[max(0, m.start() - 100):m.start()]
            best, pos = None, -1
            for role, pat in ROLES:
                for r in re.finditer(pat, before):
                    if r.start() > pos:
                        best, pos = role, r.start()
            if best is None:
                continue
            if DATED.match(flat[m.end():m.end() + 70]):
                continue
            n = int(m.group(1))
            if n >= FIRST[best]:
                print(f"{Path(f).name[:34]}\t{best}\t{m.group(0)}\t...{before[-110:]}<<{m.group(0)}>>{flat[m.end():m.end() + 45]}")


if __name__ == "__main__":
    main()
