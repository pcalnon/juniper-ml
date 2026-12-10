# Archived 2026-11-09: Phase 16 review, round 33, Lane 16P-R33A (replay and re-derivation of round 32's generated pass, its builder, test and template, the fork's drafts and the orchestrator's edits, its filled and wrapped texts, records, archive section, probes, lane o, its hand-archived gate script, and the six banners) (lane 'a').
# Its own probe, copied from the lane's scratch path 'code_eq.py'; content unchanged below this header.
# Paths and ports inside are the lane's own. Archived by util/ad-hoc/2026-10-24_archive_phase16_lane_probes.py.
"""Lane 16P-R33A item 2: compare the archived spec builders' code (module docstring dropped, comments ignored by ast),
round by round, and report which docstring paragraphs differ between consecutive rounds.

Usage: python3 -B code_eq.py <arch dir>
"""

import ast
import difflib
import sys
from pathlib import Path


def code(path):
    mod = ast.parse(path.read_text(encoding="utf-8"))
    mod.body = mod.body[1:]
    return ast.dump(mod)


def doc(path):
    mod = ast.parse(path.read_text(encoding="utf-8"))
    return ast.get_docstring(mod, clean=False) or ""


def comments(path):
    return [ln.strip() for ln in path.read_text(encoding="utf-8").split("\n")[3:] if ln.strip().startswith("#")]


def main():
    arch = Path(sys.argv[1])
    rounds = [(r, arch / f"r{r}_spec_build.py") for r in range(20, 32)] + [(32, arch / "spec_build.py")]
    for (ra, pa), (rb, pb) in zip(rounds, rounds[1:]):
        same = code(pa) == code(pb)
        cm = comments(pa) == comments(pb)
        da, db = doc(pa).split("\n"), doc(pb).split("\n")
        changed = [ln for ln in difflib.unified_diff(da, db, lineterm="", n=0) if ln[:1] in "+-" and not ln.startswith(("+++", "---"))]
        print(f"r{ra} -> r{rb}: code equal {same}; comments equal {cm}; docstring lines changed {len(changed)}")
    base = code(arch / "r26_spec_build.py")
    print("rounds with code equal to round 26's:", [r for r, p in rounds if code(p) == base])


if __name__ == "__main__":
    main()
