# Archived 2026-11-16: Phase 16 review, round 36, The orchestrators of round 36 (the pre-launch pass, its fork's helpers, builder, banner and gate script, and the briefs' fork's builders and checks; the archive of the reports and probes, their excludes compared by blob and by bytes, the CodeQL and G5 fixes; the pass's tools moved one round on by its tools fork, the copied tools' dead paths repointed, its drafting fork's re-derivation and sweep, and the pass's build and banners) (lane 'o').
# Its own probe, copied from the lane's scratch path 'r36_prompt_records.py'; content unchanged below this header.
# Paths and ports inside are the lane's own. Archived by util/ad-hoc/2026-10-24_archive_phase16_lane_probes.py.
"""Round 30 (orchestrator): for one session transcript given by its full path, list each ``user`` record whose message
content is a plain string, as ``line timestamp length compact=<isCompactSummary> approval=<phrase found>``, printing
none of its text, so that the brief can name the record holding this round's session's merge approval. Usage, from the
juniper-ml worktree root:
    python3 -B tmp/phase16-round36/o/r36_prompt_records.py <transcript.jsonl>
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
