#!/usr/bin/env python3
# Archived 2026-10-28: Phase 16 review, round 15, Lane 16P-R15B (adversarial on round 14's changes: the baseline last under the armed auto-merge, the drivers' defaults, the trio's log copy, the ageing of the system temp directory, a restarted leg's log) (lane 'b').
# Its own probe, copied from the lane's scratch path 'p01_automerge_body.py'; content unchanged below this header.
# Paths and ports inside are the lane's own. Archived by util/ad-hoc/2026-10-24_archive_phase16_lane_probes.py.
"""Lane 16P-R15B probe p01: compare #2360's stored auto-merge commit body with its PR body and its commits' messages.

Reads two gh JSON dumps in this directory; prints lengths, equality, and the lines of the stored body that state
G-TMP figures, with any email address masked. Writes nothing.
"""

import json
import re
import sys
from pathlib import Path

HERE = Path(__file__).resolve().parent
EMAIL = re.compile(r"[\w.+-]+@[\w-]+(\.[\w-]+)+")


def mask(s):
    return EMAIL.sub("<an email address>", s)


def main():
    view = json.loads((HERE / "gh_2360_view.json.txt").read_text())
    body = json.loads((HERE / "gh_2360_body.json.txt").read_text())
    stored = (view.get("autoMergeRequest") or {}).get("commitBody") or ""
    pr_body = body.get("body") or ""
    print("stored commitBody chars", len(stored), "PR body chars", len(pr_body))
    print("stored == PR body:", stored == pr_body)
    print("stored == PR body (strip):", stored.strip() == pr_body.strip())
    commits = body.get("commits") or []
    print("commits on PR:", len(commits))
    joined = "\n\n".join(((c.get("messageHeadline") or "") + "\n\n" + (c.get("messageBody") or "")).strip() for c in commits)
    print("stored == joined commit messages:", stored.strip() == joined.strip())
    # The first and last 3 lines of each, masked, to see what the stored body is made of.
    sl = stored.splitlines()
    print("--- stored first lines")
    for ln in sl[:4]:
        print("   ", mask(ln)[:200])
    print("--- stored lines naming figures (2656|452|314|289|260)")
    for i, ln in enumerate(sl, 1):
        if re.search(r"\b(2656|2,656|452|314|289|260)\b", ln):
            print(f"   {i}: {mask(ln)[:300]}")
    print("--- PR body lines naming figures (2656|452|314|289|260)")
    for i, ln in enumerate(pr_body.splitlines(), 1):
        if re.search(r"\b(2656|2,656|452|314|289|260)\b", ln):
            print(f"   {i}: {mask(ln)[:300]}")
    # Where they differ, roughly.
    import difflib

    d = list(difflib.unified_diff(pr_body.splitlines(), sl, "pr_body", "stored", n=0, lineterm=""))
    print("--- diff PR body -> stored (masked, first 40 lines)")
    for ln in d[:40]:
        print("   ", mask(ln)[:220])
    return 0


if __name__ == "__main__":
    sys.exit(main())
