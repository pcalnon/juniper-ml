# Archived 2026-11-15: Phase 16 review, round 34, The orchestrators of round 34 (the first launch's briefs; the pre-launch pass, its fork's probes, builder, banner and test, #2360's regression runner and the G-TMP count; the relaunch's brief builders; the archive of the reports and probes, their excludes compared by blob and by bytes, the CodeQL and G5 fixes; the pass's tools moved one round on with the builder test's T6, its fork's re-derivation and sweep, and the pass's build and banners) (lane 'o').
# Its own probe, copied from the lane's scratch path 'r34_transcript_grep.py'; content unchanged below this header.
# Paths and ports inside are the lane's own. Archived by util/ad-hoc/2026-10-24_archive_phase16_lane_probes.py.
"""Print a transcript's text and tool-call records after a time whose text matches a pattern: line, time, record
type, part type and the first 260 characters, never a whole record. Used to find which session ran a command
(a commit, a checkout, a pull, a merge) at a time a reflog records with no actor.
Usage, from the juniper-ml worktree root:
    python3 tmp/phase16-round34/o/r34_transcript_grep.py <since ISO time> <regex> <transcript.jsonl> [...]
"""

import json
import re
import sys


def parts(rec):
    msg = rec.get("message")
    if not isinstance(msg, dict):
        return []
    content = msg.get("content")
    if isinstance(content, str):
        return [("text", content)]
    out = []
    for part in content or []:
        if not isinstance(part, dict):
            continue
        if part.get("type") == "tool_use":
            out.append(("tool_use", json.dumps(part.get("input", {}))))
        elif part.get("type") == "text":
            out.append(("text", part.get("text", "")))
        elif part.get("type") == "tool_result":
            body = part.get("content")
            if isinstance(body, list):
                body = " ".join(b.get("text", "") for b in body if isinstance(b, dict))
            out.append(("tool_result", str(body)))
    return out


def main():
    since, pattern = sys.argv[1], re.compile(sys.argv[2], re.I)
    for path in sys.argv[3:]:
        print(f"### {path}")
        with open(path, encoding="utf-8") as fh:
            for n, line in enumerate(fh, 1):
                try:
                    rec = json.loads(line)
                except ValueError:
                    continue
                ts = rec.get("timestamp", "")
                if not ts or ts < since:
                    continue
                for kind, text in parts(rec):
                    m = pattern.search(text)
                    if m:
                        a = max(0, m.start() - 60)
                        print(n, ts, rec.get("type"), kind, text[a:a + 260].replace("\n", " "))


if __name__ == "__main__":
    main()
