# Archived 2026-11-09: Phase 16 review, round 33, Lane 16P-R33A (replay and re-derivation of round 32's generated pass, its builder, test and template, the fork's drafts and the orchestrator's edits, its filled and wrapped texts, records, archive section, probes, lane o, its hand-archived gate script, and the six banners) (lane 'a').
# Its own probe, copied from the lane's scratch path 'f_shape/cites.py'; content unchanged below this header.
# Paths and ports inside are the lane's own. Archived by util/ad-hoc/2026-10-24_archive_phase16_lane_probes.py.
"""List every line-number cite in round 32's new texts (Lane 16P-R33A, shape fork, item 7.4).

Loads the pass at 36ef1019 (a scratch copy; only its constants are read, ``main()`` is not run) and scans
``R32_RECORD``, ``R32_ARCHIVE`` and each substitution's new text, minus the cites its old text already held (so only
cites round 32 wrote are listed), plus the two new handoffs' banners (lines 3 to the first blank line), for:
``:N`` / ``:N-M`` in a code span, and ``line N`` / ``lines N`` in prose. Each is printed with its source, a dating
word if one follows within 40 characters (``at `<sha>```, ``as archived``, ``pre-fix``, ``as the lane wrote``,
``there``, ``in the pre-fix copy``), and up to 160 characters of text before it, on one line.

Usage: python3 -B cites.py <pass copy> <r31f at 36ef1019> <r32rp at 36ef1019>
"""

import importlib.util
import re
import sys
from collections import Counter
from pathlib import Path

CITE = re.compile(r"`:(\d+)(?:-(\d+))?`|`[\w./~-]+:\d+(?:-\d+)?`|\blines? (\d+)(?:(?: to |-)(\d+))?\b")
DATED = re.compile(r"^.{0,40}?(at `[0-9a-f]{7,8}`|as archived|pre-fix|as the lane wrote|there\b|at the freeze|at its writing|as sent|in round 3\d's)")


def banner(path):
    lines = Path(path).read_text(encoding="utf-8").split("\n")
    out = []
    for ln in lines[2:]:
        if not ln.strip():
            break
        out.append(ln[2:] if ln.startswith("> ") else ln)
    return " ".join(out)


def scan(name, text, skip=None):
    skip = skip or Counter()
    flat = re.sub(r"\s+", " ", text)
    seen = Counter()
    for m in CITE.finditer(flat):
        key = m.group(0)
        seen[key] += 1
        if seen[key] <= skip.get(key, 0):
            continue
        after = flat[m.end():m.end() + 60]
        d = DATED.match(after)
        before = flat[max(0, m.start() - 160):m.start()]
        print(f"{name}\t{key}\t{(d.group(1) if d else '-')}\t...{before}<<{key}>>{after[:40]}")


def main():
    spec = importlib.util.spec_from_file_location("pass32", sys.argv[1])
    mod = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(mod)
    scan("RECORD", mod.R32_RECORD)
    scan("ARCHIVE", mod.R32_ARCHIVE)
    all_cites = len(sys.argv) > 4 and sys.argv[4] == "--all"
    for k, (path, old, new) in enumerate(mod.SUBS):
        old_c = Counter() if all_cites else Counter(m.group(0) for m in CITE.finditer(re.sub(r"\s+", " ", old)))
        scan(f"SUB{k:02d}:{Path(path).name[:40]}", new, old_c)
    scan("BANNER_r31f", banner(sys.argv[2]))
    scan("BANNER_r32rp", banner(sys.argv[3]))


if __name__ == "__main__":
    main()
