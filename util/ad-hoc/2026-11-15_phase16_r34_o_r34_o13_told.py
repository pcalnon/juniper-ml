# Archived 2026-11-15: Phase 16 review, round 34, The orchestrators of round 34 (the first launch's briefs; the pre-launch pass, its fork's probes, builder, banner and test, #2360's regression runner and the G-TMP count; the relaunch's brief builders; the archive of the reports and probes, their excludes compared by blob and by bytes, the CodeQL and G5 fixes; the pass's tools moved one round on with the builder test's T6, its fork's re-derivation and sweep, and the pass's build and banners) (lane 'o').
# Its own probe, copied from the lane's scratch path 'r34_o13_told.py'; content unchanged below this header.
# Paths and ports inside are the lane's own. Archived by util/ad-hoc/2026-10-24_archive_phase16_lane_probes.py.
"""Search session transcripts for records after a time that mention O13 or the canopy primary's pull, so that the
pass can say whether the consolidated plan's arc has seen the owner's answer of 2026-11-06 on O13. Prints each
matching record's line, time, type and role and a short window around each match, never a whole record.
Usage, from the juniper-ml worktree root:
    python3 tmp/phase16-round34/o/r34_o13_told.py <since ISO time> <transcript.jsonl> [...]
"""

import json
import re
import sys

PAT = re.compile(r"O13|canopy primary|Four primaries only|narrow(?:s|ed|ing)? (?:its|the|O13)", re.I)


def texts(rec):
    msg = rec.get("message")
    if not isinstance(msg, dict):
        return
    content = msg.get("content")
    if isinstance(content, str):
        yield "text", content
        return
    for part in content or []:
        if not isinstance(part, dict):
            continue
        kind = part.get("type")
        if kind == "text":
            yield "text", part.get("text", "")
        elif kind == "tool_use":
            yield "tool_use", json.dumps(part.get("input", {}))[:4000]


def main():
    since = sys.argv[1]
    for path in sys.argv[2:]:
        print(f"### {path}")
        hits = 0
        with open(path, encoding="utf-8") as fh:
            for n, line in enumerate(fh, 1):
                try:
                    rec = json.loads(line)
                except ValueError:
                    continue
                ts = rec.get("timestamp", "")
                if not ts or ts < since:
                    continue
                for kind, text in texts(rec):
                    for m in PAT.finditer(text):
                        a, b = max(0, m.start() - 90), min(len(text), m.end() + 90)
                        snippet = text[a:b].replace("\n", " ")
                        print(f"  line {n} {ts} {rec.get('type')} {kind}: …{snippet}…")
                        hits += 1
                        if hits > 60:
                            print("  (more than 60 hits; stopped)")
                            break
                    if hits > 60:
                        break
                if hits > 60:
                    break
        print(f"  hits: {hits}")


if __name__ == "__main__":
    main()
