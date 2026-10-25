<<<<<<< HEAD
# Rewritten 2026-10-24 for gate G5 (decision D12) by util/ad-hoc/2026-10-24_phase16_home_path_literal_rewrite.py: its home-directory path constants derive from Path.home(); --reverse restores the archived text.
=======
>>>>>>> dee7b01c0 (freeze: canopy E2E ledger Phase 16 (the Linux host's 2026-10-10 checks on canopy#731's merge, ported), round 1 (local, never pushed))
# ---------------------------------------------------------------------------
# ARCHIVED VERBATIM, 2026-10-10: a probe from round 7 of the canopy E2E ledger's Phase 12 validation.
# Source: a tmpfs scratch directory, lane12R7A.5JjGiQ/bin/cmp_transcripts.py
# Written by Lane 12-R7A (measurement re-creation, on round 6's corrections), a review lane (a subagent), not by the orchestrator.
# Project: juniper-ml / Sub-Project: ad-hoc tooling / Author: Paul Calnon
# Retire when: RETAINED -- ad-hoc scripts are kept as provenance of record (owner policy 2026-08-25)
# Related: notes/JUNIPER_2026-08-09_JUNIPER-CANOPY_E2E-VALIDATION-EVIDENCE.md, Phase 12;
#   reports/e2e-canopy-2026-09-02/consensus/2026-10-10_validator_reports_phase12_round7.md
# Everything below this block is the lane's file, modified 2026-10-10 only for CodeQL (py/file-not-always-closed: it closes the files it opens),
# predicted before its PR by util/ad-hoc/2026-10-05_codeql_python_prescreen.py; what it computes is unchanged.
# The edits: util/ad-hoc/2026-10-10_phase12_probes_codeql_fixes.py.
# ---------------------------------------------------------------------------
"""Compare each round-6 lane's last assistant text in its subagent transcript with the archived report body.

Prints only equality / lengths / first differing offset; never prints transcript content.
"""
import json
import re
<<<<<<< HEAD
<<<<<<< HEAD
from pathlib import Path  # added by 2026-10-24_phase16_home_path_literal_rewrite.py

T = str(Path.home()) + "/.claude/projects/-home-pcalnon-Development-python-Juniper-juniper-ml--claude-worktrees-distributed-giggling-clarke/afdd6855-d0bf-4031-ba5a-00221554bed6/subagents/agent-{}.jsonl"
=======

T = "/home/pcalnon/.claude/projects/-home-pcalnon-Development-python-Juniper-juniper-ml--claude-worktrees-distributed-giggling-clarke/afdd6855-d0bf-4031-ba5a-00221554bed6/subagents/agent-{}.jsonl"
>>>>>>> dee7b01c0 (freeze: canopy E2E ledger Phase 16 (the Linux host's 2026-10-10 checks on canopy#731's merge, ported), round 1 (local, never pushed))
=======
from pathlib import Path  # added by 2026-10-24_phase16_home_path_literal_rewrite.py

T = str(Path.home() / ".claude/projects/-home-pcalnon-Development-python-Juniper-juniper-ml--claude-worktrees-distributed-giggling-clarke/afdd6855-d0bf-4031-ba5a-00221554bed6/subagents/agent-{}.jsonl")
>>>>>>> 432ac21a5 (freeze: canopy E2E ledger Phase 16 (the port), round 1's pass applied; the Linux-host handoff, the handoff chain, round 1's records and probes (local, never pushed))
REP = "/tmp/claude-1000/-home-pcalnon-Development-python-Juniper-juniper-ml/afdd6855-d0bf-4031-ba5a-00221554bed6/scratchpad/lane12R7A.5JjGiQ/at_edf/round6.md"
with open(REP, encoding="utf-8") as rep_fh:
    text = rep_fh.read()
bodies = {}
for part in re.split(r"^## ", text, flags=re.M)[1:]:
    m = re.search(r"^\*agent `([^`]+)` · .*· (\d+) chars\*\n", part, re.M)
    body = part[m.end():].lstrip("\n")
    body = re.sub(r"\n+---\n*\Z", "", body)
    bodies[m.group(1)] = body
for aid, body in bodies.items():
    last = None
    n_asst = 0
    with open(T.format(aid), encoding="utf-8") as fh:
        for line in fh:
            try:
                rec = json.loads(line)
            except ValueError:
                continue
            msg = rec.get("message") if isinstance(rec, dict) else None
            if not isinstance(msg, dict) or msg.get("role") != "assistant":
                continue
            content = msg.get("content")
            texts = []
            if isinstance(content, str):
                texts = [content]
            elif isinstance(content, list):
                texts = [c.get("text", "") for c in content if isinstance(c, dict) and c.get("type") == "text"]
            t = "".join(texts)
            if t.strip():
                last = t
                n_asst += 1
    if last is None:
        print(aid, "no assistant text found")
        continue
    eq = last == body
    eq_strip = last.strip() == body.strip()
    off = next((i for i, (a, b) in enumerate(zip(last, body)) if a != b), min(len(last), len(body)))
    print(f"{aid}: transcript last text {len(last)} chars, report body {len(body)}; identical={eq}; identical-after-strip={eq_strip}; first diff offset={off if not eq else '-'}; assistant text turns={n_asst}")
