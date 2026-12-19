# Archived 2026-11-09: Phase 16 review, round 32, The orchestrator of round 32 (its report and lane archives with their excludes, the excluded files' comparison by blob and by bytes, two banners' writers' versions, the primaries' reflogs, the open PRs' paths and #2360's conflicts with main, its tools moved one round on, its fork's re-derivation of round 32's findings, its citation sweep by phrase class, its building of the round-32 pass and its banners, and its hand archive of the gate script) (lane 'o').
# Its own probe, copied from the lane's scratch path 'r32_fill_facts.py'; content unchanged below this header.
# Paths and ports inside are the lane's own. Archived by util/ad-hoc/2026-10-24_archive_phase16_lane_probes.py.
"""Fill round 32's own figures into the record's and the archive section's sources from their placeholder templates
(``orch/r32_{record,archive}_src_tmpl.txt``), so that the facts re-read right before the final build and lane o's
archive figures go in without a hand edit; the builder's four figures (@@PRPATHS@@, @@LINKFILES@@, @@ONUM@@,
@@OEXCL@@) are left for ``r32_build_pass.py``. Every key given must occur, and none of the template's own may be
left. Usage, from the juniper-ml worktree root:
    python3 -B tmp/phase16-round32/o/r32_fill_facts.py KEY=value [KEY=value ...]
"""

import sys
from pathlib import Path

ORCH = Path("tmp/phase16-round32/orch")
BUILDER_KEYS = ("PRPATHS", "LINKFILES", "ONUM", "OEXCL")


def main():
    values = dict(arg.split("=", 1) for arg in sys.argv[1:])
    used = set()
    for name in ("r32_record", "r32_archive"):
        text = (ORCH / f"{name}_src_tmpl.txt").read_text(encoding="utf-8")
        for key, val in values.items():
            if f"@@{key}@@" in text:
                used.add(key)
                text = text.replace(f"@@{key}@@", val)
        left = sorted(set(t for t in text.split("@@")[1::2] if t.isupper() and t not in BUILDER_KEYS and f"@@{t}@@" in text))
        if left:
            sys.exit(f"{name}: unfilled: {left}")
        (ORCH / f"{name}_src.txt").write_text(text, encoding="utf-8")
    unused = sorted(set(values) - used)
    if unused:
        sys.exit(f"keys not in either template: {unused}")
    print(f"filled {sorted(used)}")


if __name__ == "__main__":
    main()
