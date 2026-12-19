# Archived 2026-11-15: Phase 16 review, round 34, The orchestrators of round 34 (the first launch's briefs; the pre-launch pass, its fork's probes, builder, banner and test, #2360's regression runner and the G-TMP count; the relaunch's brief builders; the archive of the reports and probes, their excludes compared by blob and by bytes, the CodeQL and G5 fixes; the pass's tools moved one round on with the builder test's T6, its fork's re-derivation and sweep, and the pass's build and banners) (lane 'o').
# Its own probe, copied from the lane's scratch path 'r34_phrase_records.py'; content unchanged below this header.
# Paths and ports inside are the lane's own. Archived by util/ad-hoc/2026-10-24_archive_phase16_lane_probes.py.
"""Round 32 (orchestrator): for one session transcript given by its full path and a phrase, list each record that
holds the phrase, as ``line type timestamp origin`` (for a ``user`` record, whether its content is a plain string;
for an ``attachment`` or ``queued_command`` record, its attachment type), printing none of its text, so that the brief
can name the record that holds a prompt sent mid-turn (this round's merge approval arrived so, not in the task
prompt). Usage, from the juniper-ml worktree root:
    python3 -B tmp/phase16-round34/o/r34_phrase_records.py <transcript.jsonl> "<phrase>"
"""

import json
import sys
from pathlib import Path


def main():
    path, phrase = Path(sys.argv[1]), sys.argv[2]
    with path.open(encoding="utf-8", errors="replace") as fh:
        for n, line in enumerate(fh, 1):
            if phrase not in line:
                continue
            try:
                j = json.loads(line)
            except ValueError:
                print(n, "unparsed")
                continue
            kind = j.get("type", "")
            origin = ""
            if kind == "user":
                content = (j.get("message") or {}).get("content")
                if isinstance(content, str):
                    origin = "plain-string"
                elif isinstance(content, list):
                    origin = "parts:" + ",".join(sorted({str(p.get("type")) for p in content if isinstance(p, dict)}))
            elif kind in ("attachment", "queued_command"):
                att = j.get("attachment") or {}
                origin = "attachment:" + str(att.get("type", "")) if isinstance(att, dict) else "attachment"
            print(n, kind, j.get("timestamp", ""), origin)


if __name__ == "__main__":
    main()
