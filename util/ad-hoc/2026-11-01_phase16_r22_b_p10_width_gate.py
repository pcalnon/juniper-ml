#!/usr/bin/env python3
# Archived 2026-11-01: Phase 16 review, round 22, Lane 16P-R22B (adversarial on round 21's changes: the trio-stop copies' retention, the bar on the drivers' defaults and the menu, the reply and the stop, diff -q -Z, items 25 and 28 and the legs' backends, the texts once written for a live trio, O13 and its pulls' sweeps, the demo legs' copy, the records, the banners and the landing) (lane 'b').
# Its own probe, copied from the lane's scratch path 'p10_width_gate.py'; content unchanged below this header.
# Paths and ports inside are the lane's own. Archived by util/ad-hoc/2026-10-24_archive_phase16_lane_probes.py.
"""Lane 16P-R22B p10: an independent width and backtick check on a unified diff's added lines.

Usage: p10_width_gate.py <diff.txt>
Width limits: 118 for the ledger, h1025 and the archive record; 140 for the parent; 512 for every file. Prints each
added line over its limit (path, new line number, width) and each added line with an odd count of backticks.
"""
import re
import sys

LIMIT118 = ("notes/JUNIPER_2026-08-09_JUNIPER-CANOPY_E2E-VALIDATION-EVIDENCE.md",
            "prompts/thread-handoff_automated-prompts/HANDOFF_2026-10-25_canopy-phase16-linux-host-checks-recorded-items-35-37-next.md",
            "reports/e2e-canopy-2026-09-02/phase16-port/probe_archive_runs.md")
PARENT = "prompts/thread-handoff_automated-prompts/HANDOFF_2026-10-03_canopy-consolidated.md"
HUNK = re.compile(r"^@@ -\d+(?:,\d+)? \+(\d+)(?:,(\d+))? @@")


def main():
    path = None
    lineno = 0
    over = []
    odd = []
    with open(sys.argv[1], encoding="utf-8", errors="replace") as fh:
        for raw in fh:
            line = raw.rstrip("\n")
            if line.startswith("+++ "):
                path = line[6:] if line.startswith("+++ b/") else None
                continue
            m = HUNK.match(line)
            if m:
                lineno = int(m.group(1))
                continue
            if line.startswith("+") and path:
                text = line[1:]
                w = len(text)
                if path in LIMIT118 and w > 118:
                    over.append((path, lineno, w, 118))
                elif path == PARENT and w > 140:
                    over.append((path, lineno, w, 140))
                elif w > 512:
                    over.append((path, lineno, w, 512))
                if text.count("`") % 2:
                    odd.append((path, lineno, text.count("`")))
                lineno += 1
    for p, n, w, lim in over:
        print(f"OVER {lim}: {p.rsplit('/', 1)[-1]}:{n} width {w}")
    for p, n, c in odd:
        print(f"ODD BACKTICKS: {p.rsplit('/', 1)[-1]}:{n} count {c}")
    print(f"{len(over)} over, {len(odd)} odd")


if __name__ == "__main__":
    main()
