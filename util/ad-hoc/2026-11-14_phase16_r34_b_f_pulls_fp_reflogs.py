# Archived 2026-11-14: Phase 16 review, round 34, Lane 16P-R34B (adversarial on round 34's pre-launch pass and round 33's standing changes: h1025's G-TMP step and landing, O13's extended and closed list, C6, the pull history, item 37, the Git state and the primary's scripts, the record, what the pass left untouched, the date rule, the ask sweep, the G5 account, the banners and the records) (lane 'b').
# Its own probe, copied from the lane's scratch path 'f_pulls/fp_reflogs.py'; content unchanged below this header.
# Paths and ports inside are the lane's own. Archived by util/ad-hoc/2026-10-24_archive_phase16_lane_probes.py.
"""Fork f_pulls (Lane 16P-R34B): read each Juniper repository's reflog as a FILE (no git run in it) and print, for each
entry at or after --since (UTC), the repository, old sha, new sha, UTC time and the first words of the message.
No name and no email address is printed (the regex skips the identity field).

Usage: python3 fp_reflogs.py --since 2026-11-09T00:00:00 [--until 2026-11-14T00:00:00] [--ref HEAD|refs/remotes/origin/main]
                             [--words 8] [--repo NAME ...]
"""

import re
import sys
from datetime import datetime, timezone
from pathlib import Path

ROOT = Path.home() / "Development/python/Juniper"
ENTRY = re.compile(r"^([0-9a-f]{40}) ([0-9a-f]{40}) .*? (\d{9,11}) ([+-]\d{4})\t(.*)$")


def main():
    args = sys.argv[1:]
    since = until = None
    ref = "HEAD"
    words = 8
    only = []
    k = 0
    while k < len(args):
        a = args[k]
        if a == "--since":
            since = datetime.fromisoformat(args[k + 1]).replace(tzinfo=timezone.utc)
            k += 2
        elif a == "--until":
            until = datetime.fromisoformat(args[k + 1]).replace(tzinfo=timezone.utc)
            k += 2
        elif a == "--ref":
            ref = args[k + 1]
            k += 2
        elif a == "--words":
            words = int(args[k + 1])
            k += 2
        elif a == "--repo":
            only.append(args[k + 1])
            k += 2
        else:
            raise SystemExit(f"unknown argument {a}")
    repos = sorted(p.parent.name for p in ROOT.glob("*/.git") if p.is_dir())
    print(f"{len(repos)} repositories with a .git directory under {ROOT.name}/: {', '.join(repos)}")
    rows = []
    for repo in repos:
        if only and repo not in only:
            continue
        log = ROOT / repo / ".git" / "logs" / ref
        if not log.exists():
            print(f"  {repo}: no {ref} reflog")
            continue
        n = 0
        for line in log.read_text(encoding="utf-8", errors="replace").split("\n"):
            m = ENTRY.match(line)
            if not m:
                continue
            n += 1
            when = datetime.fromtimestamp(int(m.group(3)), tz=timezone.utc)
            if since and when < since:
                continue
            if until and when >= until:
                continue
            msg = " ".join(m.group(5).split()[:words])
            rows.append((when, repo, m.group(1)[:8], m.group(2)[:8], msg))
        print(f"  {repo}: {n} entries in {ref} reflog")
    for when, repo, old, new, msg in sorted(rows):
        print(f"{when:%Y-%m-%d %H:%M:%S}Z {repo:22s} {old} -> {new} {msg}")
    print(f"rows: {len(rows)}")


if __name__ == "__main__":
    main()
