# Archived 2026-11-15: Phase 16 review, round 34, The orchestrators of round 34 (the first launch's briefs; the pre-launch pass, its fork's probes, builder, banner and test, #2360's regression runner and the G-TMP count; the relaunch's brief builders; the archive of the reports and probes, their excludes compared by blob and by bytes, the CodeQL and G5 fixes; the pass's tools moved one round on with the builder test's T6, its fork's re-derivation and sweep, and the pass's build and banners) (lane 'o').
# Its own probe, copied from the lane's scratch path 'r34_last_report_text.py'; content unchanged below this header.
# Paths and ports inside are the lane's own. Archived by util/ad-hoc/2026-10-24_archive_phase16_lane_probes.py.
"""Write a lane transcript's LAST assistant text (the lane's report) to a file, as the orchestrator's read copy, and
print where it came from: the record's line number and time, the text's length and sha256, and how many assistant
text records follow the transcript's last user record (more than one would mean the report is split). It copies
nothing else of the transcript and is not the round's archive, which goes through ``r34_archive_reports.py``. Written
by session 07e7105d after both of round 34's relaunched lanes had reported (2026-11-13), to check the handoff's
paraphrase of their findings at source. Run from the juniper-ml worktree root:
    python3 -B tmp/phase16-round34/o/r34_last_report_text.py <transcript.jsonl> <out.md>
"""

import hashlib
import json
import sys
from pathlib import Path


def text_of(record: dict) -> str:
    """The joined text parts of an assistant record, or the empty string."""
    message = record.get("message") or {}
    content = message.get("content")
    if isinstance(content, str):
        return content
    if not isinstance(content, list):
        return ""
    return "".join(part.get("text", "") for part in content if isinstance(part, dict) and part.get("type") == "text")


def main() -> int:
    if len(sys.argv) != 3:
        print(__doc__)
        return 2
    transcript, out = Path(sys.argv[1]), Path(sys.argv[2])
    last = None
    last_user_line = 0
    assistant_text_lines = []
    with transcript.open(encoding="utf-8") as handle:
        for number, line in enumerate(handle, 1):
            line = line.strip()
            if not line:
                continue
            record = json.loads(line)
            kind = record.get("type")
            if kind == "user":
                content = (record.get("message") or {}).get("content")
                is_tool_result = isinstance(content, list) and any(isinstance(p, dict) and p.get("type") == "tool_result" for p in content)
                if not is_tool_result:
                    last_user_line = number
            elif kind == "assistant":
                text = text_of(record)
                if text.strip():
                    last = (number, record.get("timestamp", ""), text)
                    assistant_text_lines.append(number)
    if last is None:
        print("no assistant text in", transcript)
        return 1
    number, stamp, text = last
    out.parent.mkdir(parents=True, exist_ok=True)
    out.write_text(text if text.endswith("\n") else text + "\n", encoding="utf-8")
    after_user = [n for n in assistant_text_lines if n > last_user_line]
    print(f"transcript: {transcript.name}")
    print(f"lines: {number} is the last assistant text record; time {stamp}")
    print(f"last human-origin (non tool-result) user record: line {last_user_line}; assistant text records after it: {len(after_user)}")
    print(f"text: {len(text)} characters, {text.count(chr(10)) + 1} lines, sha256 {hashlib.sha256(text.encode('utf-8')).hexdigest()}")
    print(f"first line: {text.strip().splitlines()[0][:160]}")
    print(f"written: {out}")
    return 0


if __name__ == "__main__":
    sys.exit(main())
