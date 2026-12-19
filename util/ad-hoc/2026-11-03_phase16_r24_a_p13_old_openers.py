# Archived 2026-11-03: Phase 16 review, round 24, Lane 16P-R24A (replay and re-derivation of round 23's generated pass, its builder and template, its wrapped texts, records, probes, hand edit and banners) (lane 'a').
# Its own probe, copied from the lane's scratch path 'p13_old_openers.py'; content unchanged below this header.
# Paths and ports inside are the lane's own. Archived by util/ad-hoc/2026-10-24_archive_phase16_lane_probes.py.
# CodeQL fixes by util/ad-hoc/2026-10-24_phase16_probes_codeql_fixes.py: 0 open() closed; dropped import(s): re (from `import re`).
"""Lane 16P-R24A probe: for each GROW block of round 23's spec source, check the OLD lines 2..n of its grown window
(as the spec gives them) for a line that opens a block (the builder's opens() and a wider CommonMark test), a
table row, a fence, a heading, or an over-width line holding a code span; such a line inside a window would be
merged by the rewrap. Also report each window's old lines' prefixes.

Usage (from the lane's build root): python3 ../p13_old_openers.py <spec_src> <spec> <builder.py>
"""

import importlib.util
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).parent))
from p02_blocks import CM_OPEN, parse_spec, parse_src  # noqa: E402


def load(path):
    spec = importlib.util.spec_from_file_location("bld", path)
    mod = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(mod)
    return mod


def main():
    src_blocks = parse_src(sys.argv[1])
    spec_blocks = parse_spec(sys.argv[2])
    bld = load(sys.argv[3])
    for i, (sb, xb) in enumerate(zip(src_blocks, spec_blocks)):
        if sb["head"][0] != "GROW":
            continue
        first, rest, width = bld.prefix(sb["head"][4]), bld.prefix(sb["head"][5]), int(sb["head"][6])
        old = xb["old"]
        issues = []
        for j, ln in enumerate(old[1:], 1):
            body = ln[len(rest):]
            if bld.opens(body, rest) or CM_OPEN.match(body):
                issues.append(f"old line {j} opens: {body[:40]!r}")
            if len(ln) > width and "`" in ln:
                issues.append(f"old line {j} over width {len(ln)} with a code span")
        prefixes = sorted({len(ln) - len(ln.lstrip(' ')) for ln in old[1:]}) if len(old) > 1 else []
        print(f"[{i:2d}] {sb['head'][1]} {sb['head'][2]}-{int(sb['head'][2]) + len(old) - 1}: first {len(first) if first != '> ' else 'q'} rest {len(rest) if rest != '> ' else 'q'}; old continuation indents {prefixes}; {'; '.join(issues) or 'ok'}")


if __name__ == "__main__":
    main()
