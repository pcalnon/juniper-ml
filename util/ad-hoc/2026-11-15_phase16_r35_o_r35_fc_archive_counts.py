# Archived 2026-11-15: Phase 16 review, round 35, The orchestrators of round 35 (the pre-launch pass, its fork's helpers, builder, banner and gate script, and the briefs' fork's builders and checks; the archive of the reports and probes, their excludes compared by blob and by bytes, the CodeQL and G5 fixes; the pass's tools moved one round on by its tools fork, its drafting fork's re-derivation and sweep, and the pass's build and banners) (lane 'o').
# Its own probe, copied from the lane's scratch path 'fc_archive_counts.py'; content unchanged below this header.
# Paths and ports inside are the lane's own. Archived by hand in round 35 with the header of util/ad-hoc/2026-10-24_archive_phase16_lane_probes.py, after round 35's lane-o archive had run.
"""Round 35's check fork: count the lane archive's ARCHIVE lines per lane and per directory (the lane's root, or its
first path component), from the kept dry run, and list every ``.bash`` file under each lane's scratch directory with the
directory it stands in, so that the archive section's per-directory counts and its account of the lanes' ``.bash``
files can be checked. Read-only. Run from the juniper-ml worktree root:
    python3 -B tmp/phase16-round35/orch/fork_check/fc_archive_counts.py
"""

import collections
from pathlib import Path

R = Path("tmp/phase16-round35")
counts = collections.Counter()
for line in (R / "r35_archive_dryrun_kept.txt").read_text(encoding="utf-8").splitlines():
    if not line.startswith("ARCHIVE "):
        continue
    lane, rel = line.split(None, 1)[1].split(": ", 1)
    rel = rel.split(" -> ", 1)[0]
    top = rel.split("/", 1)[0] if "/" in rel else "(root)"
    counts[(lane, top)] += 1
for (lane, top), n in sorted(counts.items()):
    print(f"ARCHIVED {lane} {top}: {n}")
print("TOTAL", sum(counts.values()))
for lane in ("lane16PR35A", "lane16PR35B"):
    found = sorted((R / lane).rglob("*.bash"))
    tops = collections.Counter(str(p.relative_to(R / lane)).split("/")[0] + ("/" + str(p.relative_to(R / lane)).split("/")[1] if str(p.relative_to(R / lane)).count("/") >= 2 else "") for p in found)
    print(f"BASH {lane}: {len(found)} files")
    for top, n in sorted(tops.items()):
        print(f"   {top}: {n}")
    for p in found:
        rel = p.relative_to(R / lane)
        if str(rel).count("/") <= 1:
            print(f"   file {rel}")
