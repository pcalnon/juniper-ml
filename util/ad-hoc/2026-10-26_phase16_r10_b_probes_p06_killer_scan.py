# Archived 2026-10-26: Phase 16 review, round 10, Lane 16P-R10B (adversarial on round 9's changes: the leg restart, what ends the /tmp writes, the reaper check, the G-TMP landing step and O13) (lane 'b').
# Its own probe, copied from the lane's scratch path 'probes/p06_killer_scan.py'; content unchanged below this header.
# Paths and ports inside are the lane's own. Archived by util/ad-hoc/2026-10-24_archive_phase16_lane_probes.py.
"""Scan a `git archive` tar for commands that kill by pattern, by port or by a pid file, and name the ports and
patterns each file can reach (Lane 16P-R10B, round 10 of Phase 16's review).

Usage: python3 -I p06_killer_scan.py <tar> [--files-only]
Prints, per file holding a kill command: the kill lines (cut at 160 characters), and whether the file names one of
the live ports or a pattern that matches the trio's or the legs' command lines.
"""

import re
import sys
import tarfile

KILL = re.compile(
    r"fuser\s+(-\w+\s+)*-k|fuser\s+-k|\bpkill\b|\bkillall\b|kill\s+(-\w+\s+)*\"?\$\(|xargs\s+(-\w+\s+)*kill|"
    r"\bkill\s+(-\w+\s+)*-?9?\s*\"?\$\{?\w*PID|os\.kill\(|\.kill\(\)|signal\.SIGKILL|\.terminate\(\)|"
    r"stop_port\b|kill_port|kill_by_port"
)
PORTS = re.compile(r"\b(8051|8052|8053|8058|8059|8101|8202)\b")
PATTERNS = re.compile(r"main\.py|uvicorn|juniper_data|JuniperCa|JuniperC\b|python")
SUFFIXES = (".bash", ".sh", ".py", ".md", ".yml", ".yaml")


def main():
    files_only = "--files-only" in sys.argv[2:]
    n_files = 0
    with tarfile.open(sys.argv[1]) as tf:
        for m in sorted(tf.getmembers(), key=lambda x: x.name):
            if not m.isreg() or not m.name.endswith(SUFFIXES):
                continue
            if "/tests/" in m.name or m.name.startswith("tests/") or "_phase16_r" in m.name or "_phase12_r" in m.name or "_phase16_ledger" in m.name or "_phase12_ledger" in m.name:
                continue
            text = tf.extractfile(m).read().decode("utf-8", "replace")
            lines = text.splitlines()
            hits = [(i, ln) for i, ln in enumerate(lines, 1) if KILL.search(ln) and not ln.lstrip().startswith("#")]
            if not hits:
                continue
            n_files += 1
            ports = sorted(set(PORTS.findall(text)))
            pats = sorted(set(PATTERNS.findall(text)))
            print(f"{m.name}: {len(hits)} kill lines; ports named {ports}; patterns {pats[:6]}")
            if not files_only:
                for i, ln in hits[:6]:
                    print(f"    :{i}: {ln.strip()[:160]}")
    print(f"--- {n_files} files")


if __name__ == "__main__":
    main()
