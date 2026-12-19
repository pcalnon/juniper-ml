# Archived 2026-11-09: Phase 16 review, round 32, The orchestrator of round 32 (its report and lane archives with their excludes, the excluded files' comparison by blob and by bytes, two banners' writers' versions, the primaries' reflogs, the open PRs' paths and #2360's conflicts with main, its tools moved one round on, its fork's re-derivation of round 32's findings, its citation sweep by phrase class, its building of the round-32 pass and its banners, and its hand archive of the gate script) (lane 'o').
# Its own probe, copied from the lane's scratch path 'r32_rd_prompt_lines.py'; content unchanged below this header.
# Paths and ports inside are the lane's own. Archived by util/ad-hoc/2026-10-24_archive_phase16_lane_probes.py.
"""Round 32 (fork of session 6290230e): list a transcript's user records whose text (a plain string, a text block,
or a ``queued_command`` attachment) contains a given phrase, case-insensitively, with the line, the timestamp, the
record's type and the first N characters of the matching text, so that a session's merge approval is cited by its own
line and time. Reads the transcript as a file; writes nothing. Usage, from the juniper-ml worktree root:
    python3 -B tmp/phase16-round32/orch/fork_rd/rd_prompt_lines.py <transcript.jsonl> <phrase> <N>
"""

import json
import sys


def texts(rec):
    msg = rec.get("message")
    content = msg.get("content") if isinstance(msg, dict) else None
    if isinstance(content, str):
        yield content
    elif isinstance(content, list):
        for c in content:
            if isinstance(c, dict) and c.get("type") == "text":
                yield c.get("text", "")
    att = rec.get("attachment")
    if isinstance(att, dict):
        for key in ("prompt", "content", "text"):
            if isinstance(att.get(key), str):
                yield att[key]


def main():
    path, phrase, n = sys.argv[1], sys.argv[2].lower(), int(sys.argv[3])
    with open(path, encoding="utf-8", errors="replace") as fh:
        for no, line in enumerate(fh, 1):
            if phrase not in line.lower():
                continue
            try:
                rec = json.loads(line)
            except ValueError:
                continue
            if rec.get("type") not in ("user", "attachment", "queued_command"):
                continue
            for t in texts(rec):
                i = t.lower().find(phrase)
                if i >= 0:
                    print(f"{no} {rec.get('timestamp')} {rec.get('type')}: {t[max(0, i - 40):i + n]!r}")
                    break


if __name__ == "__main__":
    main()
