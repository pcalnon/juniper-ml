# Archived 2026-11-15: Phase 16 review, round 35, The orchestrators of round 35 (the pre-launch pass, its fork's helpers, builder, banner and gate script, and the briefs' fork's builders and checks; the archive of the reports and probes, their excludes compared by blob and by bytes, the CodeQL and G5 fixes; the pass's tools moved one round on by its tools fork, its drafting fork's re-derivation and sweep, and the pass's build and banners) (lane 'o').
# Its own probe, copied from the lane's scratch path 'r35_rd_answer_labels.py'; content unchanged below this header.
# Paths and ports inside are the lane's own. Archived by util/ad-hoc/2026-10-24_archive_phase16_lane_probes.py.
"""Round 35's pass (drafting fork of session 74ae8526): print the chosen labels of the AskUserQuestion answers at given
lines of one transcript, with each record's timestamp and the answer text's length, and nothing of the questions'
background (Lane 16P-R35B's fork F2's NIT 11.5: the ask sweep cuts every answer at 900 characters, before its labels,
so no kept output held the labels of the owner's answers of 2026-11-13). An answer reads ``Your questions have been
answered: "<question>"="<label>", …``; each ``"="<label>"`` is printed. Read-only. Usage, from the juniper-ml worktree
root:
    python3 -B tmp/phase16-round35/orch/fork_rd/rd_answer_labels.py <transcript.jsonl> <line> [<line> ...]
"""

import json
import re
import sys

LABEL = re.compile(r'"="([^"]*)"')
path, wanted = sys.argv[1], {int(a) for a in sys.argv[2:]}
with open(path, encoding="utf-8") as fh:
    for n, line in enumerate(fh, 1):
        if n not in wanted:
            continue
        rec = json.loads(line)
        msg = rec.get("message") if isinstance(rec.get("message"), dict) else {}
        texts = []
        for part in msg.get("content") or []:
            if isinstance(part, dict) and part.get("type") == "tool_result":
                c = part.get("content")
                texts += [c] if isinstance(c, str) else [b.get("text", "") for b in c or [] if isinstance(b, dict)]
        text = "\n".join(texts)
        print(f"line {n} {rec.get('timestamp')} answer {len(text)} characters; labels: {LABEL.findall(text)}")
