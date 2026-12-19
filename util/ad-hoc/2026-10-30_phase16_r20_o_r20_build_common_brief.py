# Archived 2026-10-30: Phase 16 review, round 20, The orchestrator of round 20 (its assembly of the round-20 common brief, its runs of the report and lane archives with their excludes, the prescreen and one hook on a path list, its re-derivation of #2360's conflicts with main, the branch's overlap with main and the primaries' reflogs, and its building of the round-20 pass from a span-safe spec) (lane 'o').
# Its own probe, copied from the lane's scratch path 'r20_build_common_brief.py'; content unchanged below this header.
# Paths and ports inside are the lane's own. Archived by util/ad-hoc/2026-10-24_archive_phase16_lane_probes.py.
# Edited 2026-10-30 by hand for gate G5 (decision D12): line 22's path to the trio-stop copies derives from Path.home() (the rewrite tool refuses a path inside a longer string); as archived it read "- **The trio's log copies** in `<home>/Development/python/Juniper/juniper-ml/tmp/2026-10-30-trio-stop/`,\n".
"""Assemble round 20's common brief: the new head and "Since the freeze", then round 19's tail with exact edits."""

import sys
from pathlib import Path

ROOT = Path(sys.argv[1])
LAUNCH = sys.argv[2]
ORCH = ROOT / "tmp/phase16-round20/orch"
R19 = ROOT / "reports/e2e-canopy-2026-09-02/drafts/lane16PR19_common_brief.md"
OUT = ROOT / "reports/e2e-canopy-2026-09-02/drafts/lane16PR20_common_brief.md"

text = R19.read_text()
tail = text[text.index("## Sources you may read") :]
EDITS = [
    (
        "  use `stat`, never `cat`, `cmp`, `md5sum` or a copy, on anything there.\n",
        "  use `stat`, never `cat`, `cmp`, `md5sum` or a copy, on anything there.\n"
        "- **The trio's log copies** in `" + str(Path.home()) + "/Development/python/Juniper/juniper-ml/tmp/2026-10-30-trio-stop/`,\n"
        "  read-only: `ls`, `stat` and `sha256sum` on the three logs, and its `MANIFEST.tsv` and `README.md` in full. Print\n"
        "  no line of a log.\n",
    ),
    (
        "Never touch ports 8051, 8101 or 8202 (a live trio) or\n"
        "  8052, 8053, 8058 or 8059 (verify legs), and write nothing under `/tmp/juniper-e2e/` or the experiment root. Run no\n"
        "  reaper, not even with `--dry-run`, and no skill or script that reaps or kills by pattern.",
        "Never touch ports 8051, 8101 or 8202 (the trio's, free\n"
        "  since its stop) or 8052, 8053, 8058 or 8059 (verify legs), and write nothing under `/tmp/juniper-e2e/` or the\n"
        "  experiment root. Run no reaper, not even with `--dry-run`, and no skill or script that reaps or kills by pattern.",
    ),
    ("tmp/phase16-round19/<your lane>/", "tmp/phase16-round20/<your lane>/"),
]
for old, new in EDITS:
    if tail.count(old) != 1:
        sys.exit(f"edit does not match once: {old[:60]!r} ({tail.count(old)})")
    tail = tail.replace(old, new)
cut, rest = tail.index("## Since the freeze"), tail.index("## Rules")
since = (ORCH / "r20_common_since.md").read_text()
if since.count("@@LAUNCH@@") != 1:
    sys.exit("the launch placeholder does not occur once")
tail = tail[:cut] + since.replace("@@LAUNCH@@", LAUNCH) + tail[rest:]
OUT.write_text((ORCH / "r20_common_head.md").read_text() + tail)
print("wrote", OUT, len(OUT.read_text().splitlines()), "lines")
