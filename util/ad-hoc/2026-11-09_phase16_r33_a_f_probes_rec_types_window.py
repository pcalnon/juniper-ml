# Archived 2026-11-09: Phase 16 review, round 33, Lane 16P-R33A (replay and re-derivation of round 32's generated pass, its builder, test and template, the fork's drafts and the orchestrator's edits, its filled and wrapped texts, records, archive section, probes, lane o, its hand-archived gate script, and the six banners) (lane 'a').
# Its own probe, copied from the lane's scratch path 'f_probes/rec_types_window.py'; content unchanged below this header.
# Paths and ports inside are the lane's own. Archived by util/ad-hoc/2026-10-24_archive_phase16_lane_probes.py.
"""Lane 16P-R33A (probes fork): print each record's line, ``type`` and ``timestamp`` keys only (the common brief's
allowance) for a range of lines of a session transcript. Usage:
    python3 -B rec_types_window.py <transcript.jsonl> <first line> <last line>
"""

import json
import sys


def main():
    path, a, b = sys.argv[1], int(sys.argv[2]), int(sys.argv[3])
    with open(path, encoding="utf-8", errors="replace") as fh:
        for n, line in enumerate(fh, 1):
            if n < a:
                continue
            if n > b:
                break
            try:
                rec = json.loads(line)
            except json.JSONDecodeError:
                print(f"{n}: not JSON")
                continue
            print(f"{n}: {rec.get('type')} {rec.get('timestamp')}")


if __name__ == "__main__":
    main()
