# Archived 2026-11-16: Phase 16 review, round 36, The orchestrators of round 36 (the pre-launch pass, its fork's helpers, builder, banner and gate script, and the briefs' fork's builders and checks; the archive of the reports and probes, their excludes compared by blob and by bytes, the CodeQL and G5 fixes; the pass's tools moved one round on by its tools fork, the copied tools' dead paths repointed, its drafting fork's re-derivation and sweep, and the pass's build and banners) (lane 'o').
# Its own probe, copied from the lane's scratch path 'r36_prompt_verbatim.py'; content unchanged below this header.
# Paths and ports inside are the lane's own. Archived by util/ad-hoc/2026-10-24_archive_phase16_lane_probes.py.
"""Round 34 (orchestrator): check that a lane agent's prompt is its brief, verbatim. Reads the agent's transcript (a
subagent ``.jsonl``) as a file, takes its first ``user`` record whose content is a plain string (the prompt), and
compares it with the brief file: equal byte for byte, or equal but for trailing whitespace; prints both lengths and
sha256s and the first differing offset, never the text. Written new by the session that froze round 33 (4d06bd18),
which launched round 34's lanes with their briefs pasted as their prompts. Usage, from the juniper-ml worktree root:
    python3 -B tmp/phase16-round36/o/r36_prompt_verbatim.py <agent transcript.jsonl> <brief.md>
"""

import hashlib
import json
import sys
from pathlib import Path


def first_prompt(path):
    with Path(path).open(encoding="utf-8") as fh:
        for n, line in enumerate(fh, 1):
            try:
                rec = json.loads(line)
            except ValueError:
                continue
            msg = rec.get("message") or {}
            if rec.get("type") == "user" and isinstance(msg.get("content"), str):
                return n, rec.get("timestamp"), msg["content"]
            if rec.get("type") == "user" and isinstance(msg.get("content"), list):
                texts = [c.get("text", "") for c in msg["content"] if isinstance(c, dict) and c.get("type") == "text"]
                if texts:
                    return n, rec.get("timestamp"), "".join(texts)
    return None, None, None


def main():
    n, ts, prompt = first_prompt(sys.argv[1])
    brief = Path(sys.argv[2]).read_text(encoding="utf-8")
    if prompt is None:
        sys.exit("no prompt record found")
    h = lambda s: hashlib.sha256(s.encode("utf-8")).hexdigest()[:16]
    exact = prompt == brief
    loose = prompt.rstrip() == brief.rstrip()
    diff_at = next((i for i, (a, b) in enumerate(zip(prompt, brief)) if a != b), min(len(prompt), len(brief)))
    print(f"prompt record line {n} at {ts}: {len(prompt)} chars sha256 {h(prompt)}; brief {len(brief)} chars sha256 {h(brief)}")
    print(f"equal byte for byte: {exact}; equal but for trailing whitespace: {loose}; first difference at offset {diff_at if not exact else '-'}")


if __name__ == "__main__":
    main()
