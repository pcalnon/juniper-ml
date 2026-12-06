#!/usr/bin/env python3
# Archived 2026-10-26: Phase 16 review, round 9, Lane 16P-R9A (replay and re-derivation of round 8's pass, records, probes, archiver change and fifth helper) (lane 'a').
# Its own probe, copied from the lane's scratch path 'p06_g5_marked_count.py'; content unchanged below this header.
# Paths and ports inside are the lane's own. Archived by util/ad-hoc/2026-10-24_archive_phase16_lane_probes.py.
"""Lane 16P-R9A probe p06: count files that carry the G5 rewrite's marker as their first line (or second, after a
shebang), i.e. files the rewrite actually rewrote, as opposed to files that only mention the marker text.

Usage: p06_g5_marked_count.py TAR [TAR ...]   (git-archive tars of util/ad-hoc/ at a commit)
Reads the tars only; writes nothing.
"""
import re
import sys
import tarfile
from collections import Counter

MARK = "# Rewritten 2026-10-24 for gate G5 (decision D12) by util/ad-hoc/2026-10-24_phase16_home_path_literal_rewrite.py:"


def main(tars):
    for t in tars:
        rewritten, mention_only = [], []
        with tarfile.open(t) as tf:
            for m in tf.getmembers():
                if not m.isfile() or not m.name.endswith(".py"):
                    continue
                text = tf.extractfile(m).read().decode("utf-8", errors="replace")
                if "Rewritten 2026-10-24 for gate G5" not in text:
                    continue
                lines = text.split("\n")
                head = lines[1] if lines and lines[0].startswith("#!") else lines[0]
                (rewritten if head.startswith(MARK) else mention_only).append(m.name.split("/")[-1])
        groups = Counter(re.sub(r"_r\d+_[a-z]_.*$", "", n) for n in rewritten)
        print(f"{t}: rewritten {len(rewritten)} {dict(groups)}; mention only {len(mention_only)}: {sorted(mention_only)}")
    return 0


if __name__ == "__main__":
    sys.exit(main(sys.argv[1:]))
