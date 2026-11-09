# Archived 2026-11-09: Phase 16 review, round 33, Lane 16P-R33A (replay and re-derivation of round 32's generated pass, its builder, test and template, the fork's drafts and the orchestrator's edits, its filled and wrapped texts, records, archive section, probes, lane o, its hand-archived gate script, and the six banners) (lane 'a').
# Its own probe, copied from the lane's scratch path 'f_facts/prompt_records.py'; content unchanged below this header.
# Paths and ports inside are the lane's own. Archived by util/ad-hoc/2026-10-24_archive_phase16_lane_probes.py.
"""Plain-string user records of a transcript: line, timestamp, length, isCompactSummary, and whether the string holds
'merge approval granted' (case-sensitive and case-insensitive). Prints no prompt text. (Lane 16P-R33A facts fork.)

Usage: python3 -B prompt_records.py <transcript.jsonl>
"""

import json
import sys
from pathlib import Path


def main():
    for i, ln in enumerate(Path(sys.argv[1]).read_text(encoding="utf-8", errors="replace").splitlines(), 1):
        try:
            rec = json.loads(ln)
        except ValueError:
            continue
        if not isinstance(rec, dict) or rec.get("type") != "user":
            continue
        msg = rec.get("message") or {}
        content = msg.get("content") if isinstance(msg, dict) else None
        if isinstance(content, str):
            print(f"line {i} {rec.get('timestamp')} len={len(content)} compact={rec.get('isCompactSummary') is True} "
                  f"phrase={'merge approval granted' in content} phrase_ci={'merge approval granted' in content.lower()}")


if __name__ == "__main__":
    main()
