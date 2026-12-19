#!/usr/bin/env python3
# Archived 2026-10-28: Phase 16 review, round 15, Lane 16P-R15B (adversarial on round 14's changes: the baseline last under the armed auto-merge, the drivers' defaults, the trio's log copy, the ageing of the system temp directory, a restarted leg's log) (lane 'b').
# Its own probe, copied from the lane's scratch path 'p02_stored_body_vs_commits.py'; content unchanged below this header.
# Paths and ports inside are the lane's own. Archived by util/ad-hoc/2026-10-24_archive_phase16_lane_probes.py.
"""Lane 16P-R15B probe p02: is #2360's stored auto-merge body the COMMIT_MESSAGES default of the commits it had when armed?

Reads gh_2360_view.json.txt and gh_2360_body.json.txt in this directory. Prints each commit's oid prefix, committed
date and headline, the stored body's '* ' headlines, and whether the stored body equals the '* headline\\n\\nbody'
join of the commits committed before the arm time. No email address is printed.
"""

import json
import re
import sys
from pathlib import Path

HERE = Path(__file__).resolve().parent
EMAIL = re.compile(r"[\w.+-]+@[\w-]+(\.[\w-]+)+")


def main():
    view = json.loads((HERE / "gh_2360_view.json.txt").read_text())
    body = json.loads((HERE / "gh_2360_body.json.txt").read_text())
    am = view.get("autoMergeRequest") or {}
    armed = am.get("enabledAt")
    stored = am.get("commitBody") or ""
    commits = body.get("commits") or []
    print("armed at", armed)
    for c in commits:
        print("  commit", c.get("oid", "")[:8], c.get("committedDate"), EMAIL.sub("<email>", c.get("messageHeadline") or "")[:110])
    heads = [ln for ln in stored.splitlines() if ln.startswith("* ")]
    print("stored '* ' headlines:", len(heads))
    for h in heads:
        print("   ", EMAIL.sub("<email>", h)[:120])
    before = [c for c in commits if (c.get("committedDate") or "") <= armed]
    for sep in ("\n\n", "\n"):
        joined = sep.join("* " + (c.get("messageHeadline") or "") + ("\n\n" + c["messageBody"] if c.get("messageBody") else "") for c in before)
        print(f"stored == join(before arm, sep={sep!r}):", stored.strip() == joined.strip())
    return 0


if __name__ == "__main__":
    sys.exit(main())
