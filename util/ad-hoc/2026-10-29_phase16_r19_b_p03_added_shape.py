#!/usr/bin/env python3
# Archived 2026-10-29: Phase 16 review, round 19, Lane 16P-R19B (adversarial on round 18's changes: the f039 relaunch's bar, the apply bar's reach, the canopy log's readers, f008 in a step list, the email-free reads of #2360's request, the menu, the G5 totals and the PR body draft's exception) (lane 'b').
# Its own probe, copied from the lane's scratch path 'p03_added_shape.py'; content unchanged below this header.
# Paths and ports inside are the lane's own. Archived by util/ad-hoc/2026-10-24_archive_phase16_lane_probes.py.
"""Lane 16P-R19B probe 3: shape of the lines round 18 added in its six files.

Reads a zero-context unified diff (git diff -U0 8471c092 7b300397 -- <files>) and, per file, reports:
- the widest added line and every added line wider than the file's own widest unchanged-context norm (a fixed width
  per file, given below: the wrap width each file's text was written to);
- added lines with an odd number of backticks (a code span that a wrap may have split);
- added lines shorter than 70 characters that are followed by another added line of the same paragraph (a short line
  without cause), skipping list starts, headings and block lines.
New-file line numbers are printed (the line in the file at 7b300397).
"""
import re
import sys
from pathlib import Path

WIDTH = {
    "notes/JUNIPER_2026-08-09_JUNIPER-CANOPY_E2E-VALIDATION-EVIDENCE.md": 118,
    "prompts/thread-handoff_automated-prompts/HANDOFF_2026-10-25_canopy-phase16-linux-host-checks-recorded-items-35-37-next.md": 118,
    "prompts/thread-handoff_automated-prompts/HANDOFF_2026-10-03_canopy-consolidated.md": 140,
    "reports/e2e-canopy-2026-09-02/drafts/phase16_pr_body_draft.md": 100000,
    "reports/e2e-canopy-2026-09-02/phase16-port/probe_archive_runs.md": 118,
    "prompts/thread-handoff_automated-prompts/HANDOFF_2026-10-29_canopy-phase16-round16-frozen-round17-next.md": 118,
}


def main() -> int:
    diff = Path(sys.argv[1]).read_text(encoding="utf-8").splitlines()
    cur = None
    newno = 0
    added = {}
    for ln in diff:
        if ln.startswith("+++ b/"):
            cur = ln[6:]
            added.setdefault(cur, [])
            continue
        if ln.startswith("@@"):
            m = re.search(r"\+(\d+)(?:,(\d+))?", ln)
            newno = int(m.group(1))
            continue
        if cur and ln.startswith("+") and not ln.startswith("+++"):
            added[cur].append((newno, ln[1:]))
            newno += 1
    for f, rows in added.items():
        w = WIDTH.get(f, 118)
        widest = max(rows, key=lambda r: len(r[1])) if rows else (0, "")
        print(f"== {f}: {len(rows)} added lines; widest {len(widest[1])} at :{widest[0]} (width {w})")
        for n, t in rows:
            if len(t) > w:
                print(f"   WIDE :{n} len={len(t)}: {t[:90]!r}...")
            if t.count("`") % 2 == 1:
                print(f"   ODD-BACKTICKS :{n}: {t[:100]!r}")
        nums = {n for n, _ in rows}
        for n, t in rows:
            s = t.strip()
            if not s or s.startswith(("#", "|", ">", "```")):
                continue
            nxt = [r for r in rows if r[0] == n + 1]
            if nxt and len(t) < 70:
                ns = nxt[0][1].strip()
                if ns and not re.match(r"^([-*]|\d+\.)\s", ns) and not ns.startswith(("#", "|", ">", "```")):
                    print(f"   SHORT :{n} len={len(t)}: {t!r}")
        del nums
    return 0


if __name__ == "__main__":
    sys.exit(main())
