#!/usr/bin/env python3
# Archived 2026-11-08: Phase 16 review, round 31, Lane 16P-R31B (adversarial on round 30's changes: the G5 account, the G-TMP step and the count #2360 owes, the sweep's selection, item 29, the primaries since the freeze, the banners and r30f, and the landing) (lane 'b').
# Its own probe, copied from the lane's scratch path 'tx_types.py'; content unchanged below this header.
# Paths and ports inside are the lane's own. Archived by util/ad-hoc/2026-10-24_archive_phase16_lane_probes.py.
"""Print a transcript's line count and, for chosen lines, only each record's `type` and `timestamp` keys.

Lane 16P-R31B probe. Prints no message content. For `user` records whose message content is a plain string it
prints only the string's length, whether `isCompactSummary` is true and whether it contains the merge-approval
phrase (as the common brief allows). Usage: tx_types.py <jsonl> [<line> ...] [--strings]
"""

import json
import sys

PHRASE = "merge approval granted"


def main():
    path = sys.argv[1]
    args = sys.argv[2:]
    want_strings = "--strings" in args
    lines_wanted = {int(a) for a in args if a.isdigit()}
    n = 0
    with open(path, encoding="utf-8", errors="replace") as fh:
        for n, raw in enumerate(fh, 1):
            if n not in lines_wanted and not want_strings:
                continue
            try:
                rec = json.loads(raw)
            except json.JSONDecodeError:
                if n in lines_wanted:
                    print(f"line {n}: not JSON")
                continue
            typ = rec.get("type")
            ts = rec.get("timestamp")
            if n in lines_wanted:
                print(f"line {n}: type={typ} timestamp={ts}")
            if want_strings and typ == "user":
                msg = rec.get("message") or {}
                content = msg.get("content") if isinstance(msg, dict) else None
                if isinstance(content, str):
                    print(
                        f"line {n}: user plain-string timestamp={ts} len={len(content)} "
                        f"compact={bool(rec.get('isCompactSummary'))} "
                        f"approval_exact={PHRASE in content} approval_nocase={PHRASE in content.lower()}"
                    )
    print(f"lines: {n}")


if __name__ == "__main__":
    main()
