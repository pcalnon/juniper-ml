# Archived 2026-11-01: Phase 16 review, round 22, Lane 16P-R22A (replay and re-derivation of round 21's generated pass, its fixed spec builder and template, its wrapped texts, records, probes, hand edit and banners) (lane 'a').
# Its own probe, copied from the lane's scratch path 'p07_precommit_global_exclude.py'; content unchanged below this header.
# Paths and ports inside are the lane's own. Archived by util/ad-hoc/2026-10-24_archive_phase16_lane_probes.py.
"""Lane 16P-R22A probe 07: which paths does pre-commit's top-level ``exclude`` remove before any hook runs?

Reads the frozen ``.pre-commit-config.yaml`` (a copy), extracts its top-level ``exclude: |`` block scalar, compiles it
as pre-commit does (``re.compile(pattern)``, then ``search`` per path), and reports, for a list of paths, which it
excludes. pre-commit applies this filter to ``--files`` lists and ``--all-files`` alike, before each hook's own
``files`` / ``exclude`` / ``types``.

Usage: python3 p07_precommit_global_exclude.py <config copy> <file of paths>
"""

import re
import sys
from pathlib import Path


def top_level_exclude(cfg_text):
    lines = cfg_text.split("\n")
    for i, ln in enumerate(lines):
        if ln.startswith("exclude: |"):
            body = []
            for nxt in lines[i + 1:]:
                if nxt and not nxt.startswith(" "):
                    break
                body.append(nxt[2:] if nxt.startswith("  ") else nxt)
            return "\n".join(body).rstrip("\n") + "\n"
    raise SystemExit("no top-level exclude block")


def main():
    pattern = top_level_exclude(Path(sys.argv[1]).read_text(encoding="utf-8"))
    rx = re.compile(pattern)
    paths = [p for p in Path(sys.argv[2]).read_text(encoding="utf-8").split("\n") if p.strip()]
    excl = [p for p in paths if rx.search(p)]
    print(f"{len(paths)} paths; {len(excl)} removed by the top-level exclude; {len(paths) - len(excl)} reach the hooks")
    for p in excl:
        print(f"  EXCLUDED {p}")


if __name__ == "__main__":
    main()
