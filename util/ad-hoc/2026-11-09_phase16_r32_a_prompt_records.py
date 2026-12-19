# Archived 2026-11-09: Phase 16 review, round 32, Lane 16P-R32A (replay and re-derivation of round 31's generated pass, its builder, test and template, the fork's drafts, its filled and wrapped texts, records, archive section, probes, lane o, its hand-archived gate script, and the seven banners) (lane 'a').
# Its own probe, copied from the lane's scratch path 'prompt_records.py'; content unchanged below this header.
# Paths and ports inside are the lane's own. Archived by util/ad-hoc/2026-10-24_archive_phase16_lane_probes.py.
"""For each transcript given, print its size and record count, its first and last record timestamps, the line, type and
timestamp of each ``relocated`` record, and, for each ``user`` record whose message content is a plain string: its
line, its timestamp, its length, whether ``isCompactSummary`` is true and whether the string contains
``merge approval granted``. Prints no prompt text (Lane 16P-R32A; the common brief's allowance).

Usage: python3 -B prompt_records.py <transcript.jsonl> [...]
"""

import json
import os
import sys
from pathlib import Path

PHRASE = "merge approval granted"


def main():
    for arg in sys.argv[1:]:
        p = Path(arg).expanduser()
        st = os.stat(p)
        recs = []
        with p.open(encoding="utf-8") as fh:
            for n, line in enumerate(fh, 1):
                try:
                    recs.append((n, json.loads(line)))
                except json.JSONDecodeError:
                    recs.append((n, None))
        stamps = [r.get("timestamp") for _, r in recs if isinstance(r, dict) and isinstance(r.get("timestamp"), str)]
        print(f"== {p.name}: {st.st_size} bytes, {len(recs)} lines, first ts {min(stamps) if stamps else None}, last ts {max(stamps) if stamps else None}")
        for n, r in recs:
            if not isinstance(r, dict):
                continue
            t = r.get("type")
            if t == "relocated":
                print(f"   line {n}: relocated {r.get('timestamp')}")
            if t != "user":
                continue
            msg = r.get("message")
            content = msg.get("content") if isinstance(msg, dict) else None
            if isinstance(content, str):
                print(f"   line {n}: user plain-string {r.get('timestamp')} len {len(content)} compact {bool(r.get('isCompactSummary'))} approval {PHRASE in content} approval-any-case {PHRASE in content.lower()}")
        tail = [(n, r.get("type") if isinstance(r, dict) else None, r.get("timestamp") if isinstance(r, dict) else None) for n, r in recs[-3:]]
        print(f"   last three records: {tail}")


if __name__ == "__main__":
    main()
