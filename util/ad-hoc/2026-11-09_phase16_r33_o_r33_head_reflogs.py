# Archived 2026-11-09: Phase 16 review, round 33, The orchestrator of round 33 (its report and lane archives with their excludes, the excluded files compared by blob and by bytes, the G5 fixes with their reverse check, the primaries' reflogs and pull-actor probes, the open PRs' paths and #2360's conflicts with main, its tools moved one round on, its fork's re-derivation of round 33's findings, its citation sweep, its building of the round-33 pass and banner, and the gate script's hand archive) (lane 'o').
# Its own probe, copied from the lane's scratch path 'r33_head_reflogs.py'; content unchanged below this header.
# Paths and ports inside are the lane's own. Archived by util/ad-hoc/2026-10-24_archive_phase16_lane_probes.py.
"""Read the HEAD reflog of every repository directly under ``Juniper/`` as a file (no ``git -C``), and print each entry
on the given UTC dates as ``repo old new HH:MM:SSZ message``, with no name or email address, for the orchestrator's
re-derivation of round 22's MAJOR 1 (O13's pulls). Usage, from the juniper-ml worktree root:
    python3 tmp/phase16-round33/o/r33_head_reflogs.py 2026-10-26 2026-10-29 2026-10-30 [--since 2026-10-30T18:18:35]
        [--ref refs/remotes/origin/main]
``--ref`` reads that ref's reflog instead of HEAD's (for the primaries' fetches of ``origin/main``).
"""

import re
import sys
from datetime import datetime, timezone
from pathlib import Path

ROOT = Path.home() / "Development/python/Juniper"
ENTRY = re.compile(r"^([0-9a-f]{40}) ([0-9a-f]{40}) .*? (\d{9,11}) ([+-]\d{4})\t(.*)$")


def main():
    args = sys.argv[1:]
    since, ref = None, "HEAD"
    if "--ref" in args:
        k = args.index("--ref")
        ref = args[k + 1]
        del args[k : k + 2]
    if "--since" in args:
        k = args.index("--since")
        since = datetime.fromisoformat(args[k + 1]).replace(tzinfo=timezone.utc)
        del args[k : k + 2]
    dates = set(args)
    repos = sorted(p.parent.name for p in ROOT.glob("*/.git") if p.is_dir())
    print(f"{len(repos)} repositories with a .git directory under {ROOT.name}/: {', '.join(repos)}")
    rows = []
    for repo in repos:
        log = ROOT / repo / ".git" / "logs" / ref
        if not log.exists():
            print(f"  {repo}: no {ref} reflog")
            continue
        for line in log.read_text(encoding="utf-8", errors="replace").split("\n"):
            m = ENTRY.match(line)
            if not m:
                continue
            when = datetime.fromtimestamp(int(m.group(3)), tz=timezone.utc)
            if (dates and when.strftime("%Y-%m-%d") in dates) or (since and when >= since):
                rows.append((when, repo, m.group(1)[:8], m.group(2)[:8], m.group(5)))
    for when, repo, old, new, msg in sorted(rows):
        print(f"{when:%Y-%m-%d %H:%M:%S}Z {repo:22s} {old} -> {new} {msg[:110]}")


if __name__ == "__main__":
    main()
