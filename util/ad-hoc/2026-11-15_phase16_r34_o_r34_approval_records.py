# Archived 2026-11-15: Phase 16 review, round 34, The orchestrators of round 34 (the first launch's briefs; the pre-launch pass, its fork's probes, builder, banner and test, #2360's regression runner and the G-TMP count; the relaunch's brief builders; the archive of the reports and probes, their excludes compared by blob and by bytes, the CodeQL and G5 fixes; the pass's tools moved one round on with the builder test's T6, its fork's re-derivation and sweep, and the pass's build and banners) (lane 'o').
# Its own probe, copied from the lane's scratch path 'r34_approval_records.py'; content unchanged below this header.
# Paths and ports inside are the lane's own. Archived by util/ad-hoc/2026-10-24_archive_phase16_lane_probes.py.
"""For each named session transcript, print the records that carry the phrase "merge approval granted" in a user
prompt, as ``line type timestamp kind``, and nothing of the prompt's text, so that round 25's brief can tell its lanes
which record shape holds a session's approval (the round-24 banners' claims). Run from the juniper-ml worktree root:
    python3 tmp/phase16-round34/o/r34_approval_records.py <session id> [<session id> ...]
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
