#!/usr/bin/env python3
# Rewritten 2026-10-24 for gate G5 (decision D12) by util/ad-hoc/2026-10-24_phase16_home_path_literal_rewrite.py: its home-directory path constants derive from Path.home(); --reverse restores the archived text.
# Archived 2026-11-16: Phase 16 review, round 36, Lane 16P-R36B (adversarial on round 36's pre-launch pass and round 35's changes where they stand at b35c3e5e: the slip's paragraph, the gates clause, what was recorded and dropped, the landing's figures, the record's account of itself and the lines it moved, then h1025's landing resume, the precedent and the budget, the recipe, the G5 account, C6 and O13, what lands next, whether round 35 got answered, and its record) (lane 'b').
# Its own probe, copied from the lane's scratch path 'p06_reflogs.py'; content unchanged below this header.
# Paths and ports inside are the lane's own. Archived by util/ad-hoc/2026-10-24_archive_phase16_lane_probes.py.
"""Lane 16P-R36B probe 06: read, as files, .git/logs/HEAD and .git/logs/refs/remotes/origin/main of every
repository directly under Juniper/, and print each entry at or after a cutoff: repo, ref, old and new sha (8),
UTC time, and the message's first three words.  No git is run; nothing else is printed (no identity, no email).

Usage: p06_reflogs.py <cutoff-epoch-seconds>
"""
import sys
from datetime import datetime, timezone
from pathlib import Path

ROOT = Path.home() / "Development/python/Juniper"


def main():
    cutoff = int(sys.argv[1])
    repos = sorted(p.parent.name for p in ROOT.glob("*/.git") if p.is_dir())
    print(f"{len(repos)} repositories: {', '.join(repos)}")
    for repo in repos:
        for ref in ("HEAD", "refs/remotes/origin/main"):
            f = ROOT / repo / ".git" / "logs" / ref
            if not f.exists():
                print(f"{repo} {ref}: no reflog file")
                continue
            for line in f.read_text(encoding="utf-8", errors="replace").splitlines():
                if "\t" not in line:
                    continue
                meta, msg = line.split("\t", 1)
                parts = meta.split()
                # old new <identity...> <epoch> <tz>
                old, new, epoch = parts[0], parts[1], int(parts[-2])
                if epoch < cutoff:
                    continue
                t = datetime.fromtimestamp(epoch, tz=timezone.utc).strftime("%Y-%m-%d %H:%M:%SZ")
                words = " ".join(msg.split()[:3]).replace("@", "<at>")
                print(f"{repo}\t{ref}\t{old[:8]} -> {new[:8]}\t{t}\t{words}")
    return 0


if __name__ == "__main__":
    sys.exit(main())
