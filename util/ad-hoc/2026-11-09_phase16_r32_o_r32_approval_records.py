# Archived 2026-11-09: Phase 16 review, round 32, The orchestrator of round 32 (its report and lane archives with their excludes, the excluded files' comparison by blob and by bytes, two banners' writers' versions, the primaries' reflogs, the open PRs' paths and #2360's conflicts with main, its tools moved one round on, its fork's re-derivation of round 32's findings, its citation sweep by phrase class, its building of the round-32 pass and its banners, and its hand archive of the gate script) (lane 'o').
# Its own probe, copied from the lane's scratch path 'r32_approval_records.py'; content unchanged below this header.
# Paths and ports inside are the lane's own. Archived by util/ad-hoc/2026-10-24_archive_phase16_lane_probes.py.
"""For each named session transcript, print the records that carry the phrase "merge approval granted" in a user
prompt, as ``line type timestamp kind``, and nothing of the prompt's text, so that round 25's brief can tell its lanes
which record shape holds a session's approval (the round-24 banners' claims). Run from the juniper-ml worktree root:
    python3 tmp/phase16-round32/o/r32_approval_records.py <session id> [<session id> ...]
"""

import json
import sys
from pathlib import Path

PROJ = Path.home() / ".claude/projects/-home-pcalnon-Development-python-Juniper-juniper-ml"
PHRASE = "merge approval granted"


def prompt_texts(rec):
    """Yield (kind, text) for the user-typed text a record holds, by shape."""
    msg = rec.get("message")
    if rec.get("type") == "user" and isinstance(msg, dict) and msg.get("role") == "user":
        content = msg.get("content")
        if isinstance(content, str):
            yield "user:str", content
        elif isinstance(content, list):
            for block in content:
                if isinstance(block, dict) and block.get("type") == "text":
                    yield "user:text-block", block.get("text", "")
    att = rec.get("attachment")
    if isinstance(att, dict) and att.get("type") == "queued_command":
        yield "attachment:queued_command", str(att.get("prompt", ""))


def main():
    for sid in sys.argv[1:]:
        path = PROJ / f"{sid}.jsonl"
        hits = 0
        with path.open(encoding="utf-8", errors="replace") as fh:
            for n, line in enumerate(fh, 1):
                try:
                    rec = json.loads(line)
                except json.JSONDecodeError:
                    continue
                for kind, text in prompt_texts(rec):
                    if PHRASE in text.lower():
                        hits += 1
                        print(f"{sid[:8]} line {n} type={rec.get('type')} ts={rec.get('timestamp')} kind={kind}")
        print(f"{sid[:8]}: {hits} record(s) with the phrase")


if __name__ == "__main__":
    main()
