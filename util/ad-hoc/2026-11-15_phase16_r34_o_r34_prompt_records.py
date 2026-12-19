# Archived 2026-11-15: Phase 16 review, round 34, The orchestrators of round 34 (the first launch's briefs; the pre-launch pass, its fork's probes, builder, banner and test, #2360's regression runner and the G-TMP count; the relaunch's brief builders; the archive of the reports and probes, their excludes compared by blob and by bytes, the CodeQL and G5 fixes; the pass's tools moved one round on with the builder test's T6, its fork's re-derivation and sweep, and the pass's build and banners) (lane 'o').
# Its own probe, copied from the lane's scratch path 'r34_prompt_records.py'; content unchanged below this header.
# Paths and ports inside are the lane's own. Archived by util/ad-hoc/2026-10-24_archive_phase16_lane_probes.py.
"""Round 30 (orchestrator): for one session transcript given by its full path, list each ``user`` record whose message
content is a plain string, as ``line timestamp length compact=<isCompactSummary> approval=<phrase found>``, printing
none of its text, so that the brief can name the record holding this round's session's merge approval. Usage, from the
juniper-ml worktree root:
    python3 -B tmp/phase16-round34/o/r34_prompt_records.py <transcript.jsonl>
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
