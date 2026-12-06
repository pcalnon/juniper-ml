# Archived 2026-11-16: Phase 16 review, round 36, The orchestrators of round 36 (the pre-launch pass, its fork's helpers, builder, banner and gate script, and the briefs' fork's builders and checks; the archive of the reports and probes, their excludes compared by blob and by bytes, the CodeQL and G5 fixes; the pass's tools moved one round on by its tools fork, the copied tools' dead paths repointed, its drafting fork's re-derivation and sweep, and the pass's build and banners) (lane 'o').
# Its own probe, copied from the lane's scratch path 'r36_rd_values_cmp.py'; content unchanged below this header.
# Paths and ports inside are the lane's own. Archived by util/ad-hoc/2026-10-24_archive_phase16_lane_probes.py.
"""Round 36's drafting fork: compare JSON values files key by key, in order given, and print, for each consecutive
pair, the keys that differ with each value's length, and for short values (at most 40 characters) the values
themselves. Read-only. Usage, from the juniper-ml worktree root:
    python3 -B tmp/phase16-round36/orch/fork_rd/rd_values_cmp.py <a.json> <b.json> [<c.json> ...]
"""

import json
import sys
from pathlib import Path


def main():
    files = sys.argv[1:]
    data = [json.loads(Path(f).read_text(encoding="utf-8")) for f in files]
    for f, d in zip(files, data):
        print(f"{f}: {len(d)} keys")
    for (fa, a), (fb, b) in zip(zip(files, data), zip(files[1:], data[1:])):
        print(f"--- {Path(fa).name} -> {Path(fb).name}")
        for k in sorted(set(a) | set(b)):
            va, vb = a.get(k), b.get(k)
            if va != vb:
                sa = "" if va is None else str(va)
                sb = "" if vb is None else str(vb)
                show = f" {sa!r} -> {sb!r}" if len(sa) <= 40 and len(sb) <= 40 else ""
                print(f"  {k}: {len(sa)} -> {len(sb)} chars{show}")


if __name__ == "__main__":
    main()
