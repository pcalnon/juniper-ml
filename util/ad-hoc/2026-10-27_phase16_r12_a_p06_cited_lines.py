#!/usr/bin/env python3
# Archived 2026-10-27: Phase 16 review, round 12, Lane 16P-R12A (replay and re-derivation of round 11's pass, records, probes and archived orchestrator scripts) (lane 'a').
# Its own probe, copied from the lane's scratch path 'p06_cited_lines.py'; content unchanged below this header.
# Paths and ports inside are the lane's own. Archived by util/ad-hoc/2026-10-24_archive_phase16_lane_probes.py.
"""Lane 16P-R12A probe p06: every citation of the three pinned files in the 7 pass files at 4dcd0cd7, mapped to #2360.

Heuristic attribution, then read by hand: within one paragraph (a blank line or a new list item ends it), a bare
``:N`` or ``:N-M`` in backticks belongs to the last file named before it; a ``file:N`` form names its own file. A
token naming any other file (``*.bash``, ``*.py``, ``*.md``, ``*.yaml``, ``*.toml``, ``*.json``, ``*.txt``) or the
words "the README", "the launcher", "the stack", "the reaper" switches the attribution. Prints each attributed
citation with its file, line in the document, and its mapping (p05's), flagging lines the pin does not state.

Usage: python3 p06_cited_lines.py
"""

import re
import sys
from pathlib import Path

HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE))
import p05_line_map as p05  # noqa: E402

DOCS = [
    "want/notes/JUNIPER_2026-08-09_JUNIPER-CANOPY_E2E-VALIDATION-EVIDENCE.md",
    "want/prompts/thread-handoff_automated-prompts/HANDOFF_2026-10-25_canopy-phase16-linux-host-checks-recorded-items-35-37-next.md",
    "want/prompts/thread-handoff_automated-prompts/HANDOFF_2026-10-03_canopy-consolidated.md",
    "want/prompts/thread-handoff_automated-prompts/HANDOFF_2026-10-21_canopy-items-34-20-done-canopy762-763-phase16-owed.md",
    "want/prompts/thread-handoff_automated-prompts/HANDOFF_2026-10-26_canopy-phase16-round10-next.md",
    "want/reports/e2e-canopy-2026-09-02/drafts/phase16_pr_body_draft.md",
    "want/reports/e2e-canopy-2026-09-02/phase16-port/probe_archive_runs.md",
]
NAMES = {"isolated_stack.bash": "stack", "reap_pytest_orphans.bash": "reaper", "2026-09-04_canopy_verify_instance.bash": "launcher"}
WORDS = {"the stack's": "stack", "the stack": "stack", "the reaper's": "reaper", "the reaper": "reaper", "the launcher's": "launcher", "the launcher": "launcher"}
TOKEN = re.compile(r"(?P<file>[\w./-]+\.(?:bash|py|md|yaml|yml|toml|json|txt|lock|cfg))(?::(?P<fl>\d+(?:-\d+)?))?|`:(?P<bare>\d+(?:-\d+)?)`|(?P<word>the (?:stack|reaper|launcher)(?:'s)?|the README(?:'s)?|the manual(?:'s)?)")
# Pin statements: what the ledger's pin (and h1025's) says about each file.
PIN = {
    "stack": lambda n: n in (86, 87, 88, 115, 116) or 355 <= n <= 360 or n >= 361,
    "reaper": lambda n: n in (88, 89, 103, 113, 114, 115, 116, 117, 161),
    "launcher": lambda n: n >= 53,
}


def main():
    maps = {}
    for name, (a, b) in p05.FILES.items():
        old = (HERE / a).read_text(encoding="utf-8").splitlines()
        new = (HERE / b).read_text(encoding="utf-8").splitlines()
        maps[name], _ = p05.line_map(old, new)
    found = []
    for doc in DOCS:
        text = (HERE / doc).read_text(encoding="utf-8").splitlines()
        cur = None
        start = 1
        if "VALIDATION-EVIDENCE" in doc:
            start = next(i for i, ln in enumerate(text, 1) if ln.startswith("## Phase 16 "))
        for i, ln in enumerate(text, 1):
            if i < start:
                continue
            if not ln.strip() or re.match(r"^\s*(?:[-*]|\d+\.)\s", ln) or ln.startswith("#"):
                cur = None
            for m in TOKEN.finditer(ln):
                if m["file"]:
                    base = m["file"].split("/")[-1]
                    cur = NAMES.get(base)
                    if cur and m["fl"]:
                        found.append((doc, i, cur, m["fl"], "file:line"))
                elif m["word"]:
                    w = m["word"]
                    cur = WORDS.get(w)
                elif m["bare"] and cur:
                    found.append((doc, i, cur, m["bare"], "bare"))
    seen = {}
    for doc, i, f, spec, form in found:
        lo, _, hi = spec.partition("-")
        lo, hi = int(lo), int(hi or lo)
        tgt = [maps[f].get(n) for n in range(lo, hi + 1)]
        moved = any(t is None or t != n for n, t in zip(range(lo, hi + 1), tgt))
        stated = all(PIN[f](n) for n in range(lo, hi + 1))
        if not moved:
            status = "unmoved"
        elif stated:
            status = "moved, in the pin"
        else:
            status = "MOVED, NOT IN THE PIN"
        desc = ",".join("R" if t is None else str(t) for t in tgt) if moved else ""
        key = (f, spec)
        seen.setdefault(key, []).append((doc.split("/")[-1][:40], i, status, desc))
    for (f, spec), locs in sorted(seen.items(), key=lambda kv: (kv[0][0], int(kv[0][1].split("-")[0]))):
        st = locs[0][2]
        print(f"{f}:{spec}: {st} {locs[0][3]} | cited at {[(d, i) for d, i, _s, _d in locs][:6]}{' ...' if len(locs) > 6 else ''}")
    return 0


if __name__ == "__main__":
    sys.exit(main())
