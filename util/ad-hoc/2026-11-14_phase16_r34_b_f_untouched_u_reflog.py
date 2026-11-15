# Rewritten 2026-10-24 for gate G5 (decision D12) by util/ad-hoc/2026-10-24_phase16_home_path_literal_rewrite.py: its home-directory path constants derive from Path.home(); --reverse restores the archived text.
# Archived 2026-11-14: Phase 16 review, round 34, Lane 16P-R34B (adversarial on round 34's pre-launch pass and round 33's standing changes: h1025's G-TMP step and landing, O13's extended and closed list, C6, the pull history, item 37, the Git state and the primary's scripts, the record, what the pass left untouched, the date rule, the ask sweep, the G5 account, the banners and the records) (lane 'b').
# Its own probe, copied from the lane's scratch path 'f_untouched/u_reflog.py'; content unchanged below this header.
# Paths and ports inside are the lane's own. Archived by util/ad-hoc/2026-10-24_archive_phase16_lane_probes.py.
"""Lane 16P-R34B, fork "untouched": print a primary's reflog entries in a UTC window, read as a file (no git run).

Prints only each entry's old and new sha (8 characters), its UTC time and its message's first words, never the
committer's name or address (the reflog line's identity field is dropped).

Usage: python3 -B u_reflog.py <repo dir name under Juniper/> <HEAD|origin> <from YYYY-MM-DDTHH:MM:SSZ> <to ...>
"""

import re
import sys
import time
from calendar import timegm
from pathlib import Path

ROOT = Path.home() / "Development/python/Juniper"


def parse(ts):
    return timegm(time.strptime(ts, "%Y-%m-%dT%H:%M:%SZ"))


def main():
    repo, which, t0, t1 = sys.argv[1:5]
    rel = "HEAD" if which == "HEAD" else "refs/remotes/origin/main"
    path = ROOT / repo / ".git" / "logs" / rel
    a, b = parse(t0), parse(t1)
    n = 0
    for ln in path.read_text(encoding="utf-8", errors="replace").split("\n"):
        m = re.match(r"^([0-9a-f]{40}) ([0-9a-f]{40}) .*? (\d{9,11}) [+-]\d{4}\t(.*)$", ln)
        if not m:
            continue
        t = int(m.group(3))
        if not a <= t <= b:
            continue
        n += 1
        words = " ".join(m.group(4).split()[:9])
        print(f"{time.strftime('%Y-%m-%dT%H:%M:%SZ', time.gmtime(t))} {m.group(1)[:8]} -> {m.group(2)[:8]}  {words}")
    print(f"# {repo} {rel}: {n} entries from {t0} to {t1}")


if __name__ == "__main__":
    main()
