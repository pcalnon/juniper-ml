# Archived 2026-11-16: Phase 16 review, round 36, Lane 16P-R36A (replay and re-derivation, on b35c3e5e, of round 36's pre-launch pass, its replay, builder check, values, four gate runs, the slip's and the clause's evidence, record and figures, then of round 35's pass, its replay, the tools fork's move, the three forks and the edits after them, values, five gate runs and the size prediction, build, windows, records, lane o's archive, banners and figures) (lane 'a').
# Its own probe, copied from the lane's scratch path 'f1/s/pass_blocks.py'; content unchanged below this header.
# Paths and ports inside are the lane's own. Archived by util/ad-hoc/2026-10-24_archive_phase16_lane_probes.py.
# CodeQL fixes by util/ad-hoc/2026-10-24_phase16_probes_codeql_fixes.py: 0 open() closed; dropped import(s): re (from `import re`).
"""Fork F1 probe: list a generated pass's SUBS blocks: their comment and the file constant each targets, in order.

Usage: python3 -B pass_blocks.py <pass.py>
Loads the pass as a module only for SUBS and the file constants (it runs nothing: the pass's main is guarded), and
reads the comment lines above each tuple from the source. Prints index, file constant and comment. Writes nothing.
"""

import importlib.util
import sys
from pathlib import Path


def main():
    src = Path(sys.argv[1]).read_text(encoding="utf-8").split("\n")
    comments = [ln.strip()[len("# ==== "):] for ln in src if ln.strip().startswith("# ==== ")]
    spec = importlib.util.spec_from_file_location("passmod", sys.argv[1])
    mod = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(mod)
    names = {v: k for k, v in vars(mod).items() if isinstance(v, str) and k.isupper() and "/" in v and len(v) < 200}
    subs = mod.SUBS
    print(f"{len(subs)} blocks, {len(comments)} comments")
    counts = {}
    for i, sub in enumerate(subs):
        f = names.get(sub[0], sub[0])
        counts[f] = counts.get(f, 0) + 1
        c = comments[i] if i < len(comments) else "?"
        print(f"{i:2d} {f:12s} {c}")
    print(counts)


if __name__ == "__main__":
    main()
