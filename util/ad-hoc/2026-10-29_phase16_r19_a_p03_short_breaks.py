# Archived 2026-10-29: Phase 16 review, round 19, Lane 16P-R19A (replay and re-derivation of round 18's generated pass, its template's assembly, records, probes and its two hand edits) (lane 'a').
# Its own probe, copied from the lane's scratch path 'p03_short_breaks.py'; content unchanged below this header.
# Paths and ports inside are the lane's own. Archived by util/ad-hoc/2026-10-24_archive_phase16_lane_probes.py.
"""Round 19, lane A, probe 03: lines round 18 added that break a paragraph early.

For each line the freeze added (from a saved git diff -U0 8471c092 7b300397), read the frozen file and flag the line
when the next line continues the same paragraph (same content indentation, non-blank, opening no block) and the next
line's first word would have fitted on it within the file's wrap. Also reports, for each such pair, whether the next
line was itself added by round 18.

Usage: python3 p03_short_breaks.py <diff.txt> <frozen tree root>
"""

import re
import sys
from pathlib import Path

diff_path, root = Path(sys.argv[1]), Path(sys.argv[2])
WRAP = {
    "notes/JUNIPER_2026-08-09_JUNIPER-CANOPY_E2E-VALIDATION-EVIDENCE.md": 118,
    "prompts/thread-handoff_automated-prompts/HANDOFF_2026-10-25_canopy-phase16-linux-host-checks-recorded-items-35-37-next.md": 118,
    "reports/e2e-canopy-2026-09-02/phase16-port/probe_archive_runs.md": 118,
    "prompts/thread-handoff_automated-prompts/HANDOFF_2026-10-03_canopy-consolidated.md": 135,
    "prompts/thread-handoff_automated-prompts/HANDOFF_2026-10-29_canopy-phase16-round16-frozen-round17-next.md": 117,
    "reports/e2e-canopy-2026-09-02/drafts/phase16_pr_body_draft.md": 512,
}
added = {}
cur = None
newno = 0
for line in diff_path.read_text(encoding="utf-8").split("\n"):
    if line.startswith("+++ "):
        cur = line[6:] if line.startswith("+++ b/") else None
        continue
    if line.startswith("--- "):
        continue
    if line.startswith("@@ "):
        newno = int(line.split(" ")[2][1:].split(",")[0])
        continue
    if cur and line.startswith("+"):
        added.setdefault(cur, set()).add(newno)
        newno += 1

OPEN = re.compile(r"([-*+] |#|\d+[.)] |\||```|> )")


def split_quote(s):
    q = ""
    while s.startswith("> ") or s == ">":
        q += "> "
        s = s[2:]
    return q, s


def content_indent(s):
    ind = len(s) - len(s.lstrip(" "))
    body = s[ind:]
    m = re.match(r"([-*+] |\d+[.)] )", body)
    return ind + (len(m.group(1)) if m else 0)


total = 0
for path, nums in added.items():
    wrap = WRAP[path]
    lines = (root / path).read_text(encoding="utf-8").split("\n")
    for n in sorted(nums):
        s = lines[n - 1]
        if n >= len(lines):
            continue
        t = lines[n]
        qs, sb = split_quote(s)
        qt, tb = split_quote(t)
        if qs != qt or not sb.strip() or not tb.strip():
            continue
        ci = content_indent(sb)
        ti = len(tb) - len(tb.lstrip(" "))
        if ti != ci or OPEN.match(tb[ti:]):
            continue
        body_t = tb[ti:]
        if body_t.startswith("`") and body_t.count("`") >= 2:
            close = body_t.index("`", 1)
            m = re.match(r"\S*", body_t[close + 1:])
            first_word = body_t[: close + 1] + (m.group(0) if m else "")
        else:
            first_word = body_t.split()[0]
        slack = wrap - len(s) - 1 - len(first_word)
        if slack >= 0:
            total += 1
            nxt_added = (n + 1) in nums
            print(f"{path.split('/')[-1][:44]}:{n} ({len(s)}/{wrap}) next unit {first_word[:40]!r} ({len(first_word)}) slack {slack} next-added={nxt_added}")
print(f"flagged: {total}")
