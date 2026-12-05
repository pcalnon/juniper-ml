# Archived 2026-11-09: Phase 16 review, round 33, Lane 16P-R33A (replay and re-derivation of round 32's generated pass, its builder, test and template, the fork's drafts and the orchestrator's edits, its filled and wrapped texts, records, archive section, probes, lane o, its hand-archived gate script, and the six banners) (lane 'a').
# Its own probe, copied from the lane's scratch path 'f_probes/rec_types_at.py'; content unchanged below this header.
# Paths and ports inside are the lane's own. Archived by util/ad-hoc/2026-10-24_archive_phase16_lane_probes.py.
"""Lane 16P-R33A (probes fork): print, for given lines of a session transcript, each record's ``type`` and
``timestamp`` keys only (the common brief's allowance), and whether the record's message content holds a ``tool_use``
part named Bash (a boolean; no command text). Usage:
    python3 -B rec_types_at.py <transcript.jsonl> <line> [<line> ...]
"""

import json
import sys


def main():
    path, want = sys.argv[1], {int(x) for x in sys.argv[2:]}
    with open(path, encoding="utf-8", errors="replace") as fh:
        for n, line in enumerate(fh, 1):
            if n not in want:
                continue
            try:
                rec = json.loads(line)
            except json.JSONDecodeError:
                print(f"line {n}: not JSON")
                continue
            content = (rec.get("message") or {}).get("content") if isinstance(rec.get("message"), dict) else None
            bash = isinstance(content, list) and any(isinstance(p, dict) and p.get("type") == "tool_use" and p.get("name") == "Bash" for p in content)
            print(f"line {n}: type={rec.get('type')!r} timestamp={rec.get('timestamp')!r} bash_tool_use={bash}")
            if n == max(want):
                break


if __name__ == "__main__":
    main()
