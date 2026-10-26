# Archived 2026-10-26: Phase 16 review, round 10, Lane 16P-R10B (adversarial on round 9's changes: the leg restart, what ends the /tmp writes, the reaper check, the G-TMP landing step and O13) (lane 'b').
# Its own probe, copied from the lane's scratch path 'probes/p07_killer_scan_broad.py'; content unchanged below this header.
# Paths and ports inside are the lane's own. Archived by util/ad-hoc/2026-10-24_archive_phase16_lane_probes.py.
"""Broad scan for kill commands in a `git archive` tar, outside util/ad-hoc/ and tests/ unless asked
(Lane 16P-R10B, round 10 of Phase 16's review).

Usage: python3 -I p07_killer_scan_broad.py <tar> [--include-adhoc]
A kill line is any uncommented line holding `kill`, `pkill`, `killall`, `fuser -k` or `xargs kill`, other than a
liveness probe (`kill -0`). Prints each file's kill lines (cut at 170 characters) and the live ports it names.
"""

import re
import sys
import tarfile

KILL = re.compile(r"\b(pkill|killall)\b|fuser\b[^\n]*-k|\bkill\b(?!\s+-0)|xargs[^\n]*\bkill\b|os\.kill\(|killpg")
PORTS = re.compile(r"\b(8051|8052|8053|8058|8059|8101|8202)\b")
SUFFIXES = (".bash", ".sh", ".py", ".md")


def main():
    include_adhoc = "--include-adhoc" in sys.argv[2:]
    with tarfile.open(sys.argv[1]) as tf:
        for m in sorted(tf.getmembers(), key=lambda x: x.name):
            if not m.isreg() or not m.name.endswith(SUFFIXES):
                continue
            if m.name.startswith("tests/") or "/tests/" in m.name:
                continue
            if m.name.startswith("util/ad-hoc/") and not include_adhoc:
                continue
            text = tf.extractfile(m).read().decode("utf-8", "replace")
            hits = []
            for i, ln in enumerate(text.splitlines(), 1):
                s = ln.strip()
                if s.startswith("#") or s.startswith("//"):
                    continue
                if KILL.search(ln) and "kill -0" not in ln.replace("kill  -0", "kill -0"):
                    hits.append((i, s))
            if not hits:
                continue
            ports = sorted(set(PORTS.findall(text)))
            print(f"{m.name}: {len(hits)} kill lines; ports named {ports}")
            for i, s in hits[:8]:
                print(f"    :{i}: {s[:170]}")


if __name__ == "__main__":
    main()
