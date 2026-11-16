# Archived 2026-11-16: Phase 16 review, round 36, Lane 16P-R36A (replay and re-derivation, on b35c3e5e, of round 36's pre-launch pass, its replay, builder check, values, four gate runs, the slip's and the clause's evidence, record and figures, then of round 35's pass, its replay, the tools fork's move, the three forks and the edits after them, values, five gate runs and the size prediction, build, windows, records, lane o's archive, banners and figures) (lane 'a').
# Its own probe, copied from the lane's scratch path 'f1/s/scan_counts.py'; content unchanged below this header.
# Paths and ports inside are the lane's own. Archived by util/ad-hoc/2026-10-24_archive_phase16_lane_probes.py.
"""Fork F1 probe: run the archived email and secret scan's own patterns and rule over a path list, printing only counts
and file names (no match text, no masked form, no line).

Usage (from the scratch tree's root): python3 -B scan_counts.py <copy of the scan script> <path list>
Writes nothing.
"""

import collections
import importlib.util
import sys
from pathlib import Path


def main():
    spec = importlib.util.spec_from_file_location("scan", sys.argv[1])
    mod = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(mod)
    paths = [p.strip() for p in Path(sys.argv[2]).read_text(encoding="utf-8").splitlines() if p.strip()]
    emails, secrets, unread = collections.Counter(), collections.Counter(), []
    for p in paths:
        try:
            text = Path(p).read_text(encoding="utf-8")
        except (UnicodeDecodeError, FileNotFoundError) as e:
            unread.append((p, type(e).__name__))
            continue
        for m in mod.EMAIL.finditer(text):
            if m.group(1).lower().endswith("noreply") or mod.HEXISH.match(m.group(2)):
                continue
            emails[p] += 1
        for _m in mod.SECRET.finditer(text):
            secrets[p] += 1
    print(f"paths {len(paths)}; email shapes {sum(emails.values())}; secret shapes {sum(secrets.values())}; unreadable {len(unread)}")
    for p, n in sorted(emails.items()):
        print(f"  email shapes {n} in {p}")
    for p, n in sorted(secrets.items()):
        print(f"  secret shapes {n} in {p}")
    for u in unread:
        print("  unreadable", u)


if __name__ == "__main__":
    main()
