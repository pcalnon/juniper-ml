# Archived 2026-11-09: Phase 16 review, round 33, The orchestrator of round 33 (its report and lane archives with their excludes, the excluded files compared by blob and by bytes, the G5 fixes with their reverse check, the primaries' reflogs and pull-actor probes, the open PRs' paths and #2360's conflicts with main, its tools moved one round on, its fork's re-derivation of round 33's findings, its citation sweep, its building of the round-33 pass and banner, and the gate script's hand archive) (lane 'o').
# Its own probe, copied from the lane's scratch path 'r33_prompt_records.py'; content unchanged below this header.
# Paths and ports inside are the lane's own. Archived by util/ad-hoc/2026-10-24_archive_phase16_lane_probes.py.
"""Round 30 (orchestrator): for one session transcript given by its full path, list each ``user`` record whose message
content is a plain string, as ``line timestamp length compact=<isCompactSummary> approval=<phrase found>``, printing
none of its text, so that the brief can name the record holding this round's session's merge approval. Usage, from the
juniper-ml worktree root:
    python3 -B tmp/phase16-round33/o/r33_prompt_records.py <transcript.jsonl>
"""

import json
import sys
from pathlib import Path

PHRASE = "merge approval granted"


def main():
    path = Path(sys.argv[1])
    with path.open(encoding="utf-8", errors="replace") as fh:
        for n, line in enumerate(fh, 1):
            try:
                rec = json.loads(line)
            except json.JSONDecodeError:
                continue
            if rec.get("type") != "user":
                continue
            msg = rec.get("message")
            if not isinstance(msg, dict) or not isinstance(msg.get("content"), str):
                continue
            text = msg["content"]
            print(f"{n} {rec.get('timestamp')} {len(text)} compact={rec.get('isCompactSummary') is True} approval={PHRASE in text.lower()}")


if __name__ == "__main__":
    main()
