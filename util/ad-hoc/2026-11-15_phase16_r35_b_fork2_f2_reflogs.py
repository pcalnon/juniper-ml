# Archived 2026-11-15: Phase 16 review, round 35, Lane 16P-R35B (adversarial on round 35's pre-launch pass and round 34's standing changes: the re-pointed cite and its like, the pre-launch conclusion, what the pass recorded, the landing's figures, the record's account of itself and the lines it moved, then h1025's landing, the G-TMP step, step 2's pin, O13, C6, item 37, the recipe, the G5 account, whether round 34 got answered, its record and what lands next) (lane 'b').
# Its own probe, copied from the lane's scratch path 'fork2/f2_reflogs.py'; content unchanged below this header.
# Paths and ports inside are the lane's own. Archived by util/ad-hoc/2026-10-24_archive_phase16_lane_probes.py.
"""Fork F2 of Lane 16P-R35B: read the HEAD and refs/remotes/origin/main reflogs of every repository directly under
Juniper/ AS FILES (no git), and print each entry from a UTC instant on as
``YYYY-MM-DD HH:MM:SSZ repo ref old8 -> new8 first-words``. No name or email address is printed (the reflog line's
identity field is skipped). For juniper-harcot (private) only the message's verb up to its first colon is printed,
plus ``Fast-forward`` when the message holds it.

    python3 -B f2_reflogs.py 2026-11-12T00:00:00 [--until 2026-11-16T00:00:00]
"""

import re
import sys
from datetime import datetime, timezone
from pathlib import Path

ROOT = Path.home() / "Development/python/Juniper"
ENTRY = re.compile(r"^([0-9a-f]{40}) ([0-9a-f]{40}) .*? (\d{9,11}) ([+-]\d{4})\t(.*)$")
PRIVATE = {"juniper-harcot"}


def first_words(repo, msg):
    if repo in PRIVATE:
        head = msg.split(":", 1)[0] + ":"
        if "Fast-forward" in msg:
            head += " Fast-forward"
        return head
    words = msg.split()
    return " ".join(words[:7])


def main():
    args = sys.argv[1:]
    until = None
    if "--until" in args:
        k = args.index("--until")
        until = datetime.fromisoformat(args[k + 1]).replace(tzinfo=timezone.utc)
        del args[k : k + 2]
    since = datetime.fromisoformat(args[0]).replace(tzinfo=timezone.utc)
    repos = sorted(p.parent.name for p in ROOT.glob("*/.git") if p.is_dir())
    print(f"{len(repos)} repositories with a .git directory: {', '.join(repos)}")
    rows = []
    for repo in repos:
        for ref, tag in (("HEAD", "HEAD"), ("refs/remotes/origin/main", "o/main")):
            log = ROOT / repo / ".git" / "logs" / ref
            if not log.exists():
                print(f"  {repo}: no {ref} reflog")
                continue
            for line in log.read_text(encoding="utf-8", errors="replace").split("\n"):
                m = ENTRY.match(line)
                if not m:
                    continue
                when = datetime.fromtimestamp(int(m.group(3)), tz=timezone.utc)
                if when < since or (until and when >= until):
                    continue
                rows.append((when, repo, tag, m.group(1)[:8], m.group(2)[:8], first_words(repo, m.group(5))))
    for when, repo, tag, old, new, msg in sorted(rows):
        print(f"{when:%Y-%m-%d %H:%M:%S}Z {repo:22s} {tag:6s} {old} -> {new} {msg}")


if __name__ == "__main__":
    main()
