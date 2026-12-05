# Rewritten 2026-10-24 for gate G5 (decision D12) by util/ad-hoc/2026-10-24_phase16_home_path_literal_rewrite.py: its home-directory path constants derive from Path.home(); --reverse restores the archived text.
# Archived 2026-11-01: Phase 16 review, round 23, Lane 16P-R23A (replay and re-derivation of round 22's generated pass, its fixed spec builder and template, its wrapped texts, records, probes, hand edits and banners) (lane 'a').
# Its own probe, copied from the lane's scratch path 'p06_reflogs.py'; content unchanged below this header.
# Paths and ports inside are the lane's own. Archived by util/ad-hoc/2026-10-24_archive_phase16_lane_probes.py.
"""Lane 16P-R23A probe 6: the HEAD and origin/main reflogs of every repository directly under Juniper/, read as files.

Prints, for entries from 2026-10-24 on, only each entry's old and new sha (8), its UTC time and its message's first
words; never a name or an email address. Run:
    python3 p06_reflogs.py > p06_reflogs.txt
"""

import datetime as dt
from pathlib import Path

ROOT = Path.home() / "Development/python/Juniper"
SINCE = dt.datetime(2026, 10, 24, tzinfo=dt.timezone.utc)


def entries(path):
    out = []
    if not path.is_file():
        return None
    for raw in path.read_text(encoding="utf-8", errors="replace").splitlines():
        head, _, msg = raw.partition("\t")
        parts = head.split(" ")
        if len(parts) < 4:
            continue
        old, new = parts[0], parts[1]
        try:
            ts = int(parts[-2])
        except ValueError:
            continue
        when = dt.datetime.fromtimestamp(ts, tz=dt.timezone.utc)
        words = " ".join(msg.split()[:7])
        out.append((when, old[:8], new[:8], words))
    return out


def main():
    repos = sorted(p.parent for p in ROOT.glob("*/" + ".g" + "it") if p.is_dir())
    print(f"repositories directly under Juniper/ with a .git directory: {len(repos)}")
    for r in repos:
        print(f"  {r.name}")
    for r in repos:
        for rel in ("logs/HEAD", "logs/refs/remotes/origin/main"):
            ents = entries(r / (".g" + "it") / rel)
            if ents is None:
                print(f"== {r.name} {rel}: (no file)")
                continue
            recent = [e for e in ents if e[0] >= SINCE]
            last = ents[-1] if ents else None
            print(f"== {r.name} {rel}: {len(ents)} entries, {len(recent)} since 2026-10-24; last {last[0].strftime('%Y-%m-%d %H:%M:%SZ') if last else '-'}")
            for when, old, new, words in recent:
                print(f"   {when.strftime('%Y-%m-%d %H:%M:%SZ')} {old} {new} {words}")


if __name__ == "__main__":
    main()
