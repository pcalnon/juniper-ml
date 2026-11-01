# Archived 2026-11-01: Phase 16 review, round 21, The orchestrator of round 21 (its assembly of the round-21 common brief, its runs of the report and lane archives with their excludes, its re-derivation of round 21's findings at source, of #2360's conflicts with main, the branch's overlap with main and the stopping session's notice, its diff controls, its width gate, and its building of the round-21 pass from a span-safe spec with the builder's q wrap, # test and window ends fixed) (lane 'o').
# Its own probe, copied from the lane's scratch path 'r21_notice_show.py'; content unchanged below this header.
# Paths and ports inside are the lane's own. Archived by util/ad-hoc/2026-10-24_archive_phase16_lane_probes.py.
"""Print the prompt text of one queued_command record (an inbound cross-session message) from a transcript, by its
1-based line number, up to a length, to quote the stopping session's notice exactly (Lane 16P-R21B's NIT 2). Usage:
    python3 tmp/phase16-round21/o/r21_notice_show.py <transcript.jsonl> <line> [max chars]
"""

import json
import sys


def main():
    path, want = sys.argv[1], int(sys.argv[2])
    cap = int(sys.argv[3]) if len(sys.argv) > 3 else 4000
    with open(path, encoding="utf-8") as f:
        for n, line in enumerate(f, 1):
            if n == want:
                rec = json.loads(line)
                print(rec.get("timestamp"), rec.get("attachment", {}).get("type"))
                print(str(rec.get("attachment", {}).get("prompt", ""))[:cap])
                return


if __name__ == "__main__":
    main()
