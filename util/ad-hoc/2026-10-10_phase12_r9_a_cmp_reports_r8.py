#!/usr/bin/env python3
<<<<<<< HEAD
# Rewritten 2026-10-24 for gate G5 (decision D12) by util/ad-hoc/2026-10-24_phase16_home_path_literal_rewrite.py: its home-directory path constants derive from Path.home(); --reverse restores the archived text.
=======
>>>>>>> dee7b01c0 (freeze: canopy E2E ledger Phase 16 (the Linux host's 2026-10-10 checks on canopy#731's merge, ported), round 1 (local, never pushed))
# ---------------------------------------------------------------------------
# ARCHIVED VERBATIM, 2026-10-10: a probe from round 9 of the canopy E2E ledger's Phase 12 validation.
# Source: a tmpfs scratch directory, lane12R9A.qrbWIB/bin/cmp_reports_r8.py
# Written by Lane 12-R9A (measurement re-creation, on round 8's corrections), a review lane (a subagent), not by the orchestrator.
# Project: juniper-ml / Sub-Project: ad-hoc tooling / Author: Paul Calnon
# Retire when: RETAINED -- ad-hoc scripts are kept as provenance of record (owner policy 2026-08-25)
# Related: notes/JUNIPER_2026-08-09_JUNIPER-CANOPY_E2E-VALIDATION-EVIDENCE.md, Phase 12;
#   reports/e2e-canopy-2026-09-02/consensus/2026-10-10_validator_reports_phase12_round9.md
# Everything below this block is the lane's file, unmodified.
# ---------------------------------------------------------------------------
# ---------------------------------------------------------------------------
# ARCHIVED VERBATIM, 2026-10-10: a probe from round 8 of the canopy E2E ledger's Phase 12 validation.
# Source: a tmpfs scratch directory, lane12R8A.KEhEbh/bin/cmp_reports.py
# Written by Lane 12-R8A (measurement re-creation, on round 7's corrections), a review lane (a subagent), not by the orchestrator.
# Project: juniper-ml / Sub-Project: ad-hoc tooling / Author: Paul Calnon
# Retire when: RETAINED -- ad-hoc scripts are kept as provenance of record (owner policy 2026-08-25)
# Related: notes/JUNIPER_2026-08-09_JUNIPER-CANOPY_E2E-VALIDATION-EVIDENCE.md, Phase 12;
#   reports/e2e-canopy-2026-09-02/consensus/2026-10-10_validator_reports_phase12_round8.md
# Everything below this block is the lane's file, modified 2026-10-10 only for CodeQL (py/file-not-always-closed: it closes the files it opens),
# predicted before its PR by util/ad-hoc/2026-10-05_codeql_python_prescreen.py; what it computes is unchanged.
# The edits: util/ad-hoc/2026-10-10_phase12_probes_codeql_fixes.py.
# ---------------------------------------------------------------------------
"""Lane 12-R8A: compare each lane body in a verbatim-reports file with the lane's subagent transcript.

Prints only lengths, equality and the first differing offset; never prints transcript or report content.
Usage: cmp_reports.py REPORTS.md [REPORTS.md ...]
"""
import json
import re
import sys
<<<<<<< HEAD
<<<<<<< HEAD
from pathlib import Path  # added by 2026-10-24_phase16_home_path_literal_rewrite.py

T = str(Path.home()) + "/.claude/projects/-home-pcalnon-Development-python-Juniper-juniper-ml--claude-worktrees-distributed-giggling-clarke/60fd9f01-0659-4302-90c1-952ce784c71d/subagents/agent-{}.jsonl"
=======

T = "/home/pcalnon/.claude/projects/-home-pcalnon-Development-python-Juniper-juniper-ml--claude-worktrees-distributed-giggling-clarke/60fd9f01-0659-4302-90c1-952ce784c71d/subagents/agent-{}.jsonl"
>>>>>>> dee7b01c0 (freeze: canopy E2E ledger Phase 16 (the Linux host's 2026-10-10 checks on canopy#731's merge, ported), round 1 (local, never pushed))
=======
from pathlib import Path  # added by 2026-10-24_phase16_home_path_literal_rewrite.py

T = str(Path.home() / ".claude/projects/-home-pcalnon-Development-python-Juniper-juniper-ml--claude-worktrees-distributed-giggling-clarke/60fd9f01-0659-4302-90c1-952ce784c71d/subagents/agent-{}.jsonl")
>>>>>>> 432ac21a5 (freeze: canopy E2E ledger Phase 16 (the port), round 1's pass applied; the Linux-host handoff, the handoff chain, round 1's records and probes (local, never pushed))


def last_assistant_text(path):
    last, n = None, 0
    with open(path, encoding="utf-8") as fh:
        for line in fh:
            try:
                rec = json.loads(line)
            except ValueError:
                continue
            msg = rec.get("message") if isinstance(rec, dict) else None
            if not isinstance(msg, dict) or msg.get("role") != "assistant":
                continue
            c = msg.get("content")
            if isinstance(c, str):
                t = c
            elif isinstance(c, list):
                t = "".join(x.get("text", "") for x in c if isinstance(x, dict) and x.get("type") == "text")
            else:
                t = ""
            if t.strip():
                last, n = t, n + 1
    return last, n


def main():
    for rep in sys.argv[1:]:
        with open(rep, encoding="utf-8") as rep_fh:
            text = rep_fh.read()
        print("==", rep.rsplit("/", 1)[-1])
        for part in re.split(r"^## ", text, flags=re.M)[1:]:
            title = part.split("\n", 1)[0][:40]
            m = re.search(r"^\*agent `([^`]+)` · .*· (\d+) chars\*\n", part, re.M)
            if not m:
                print(" ", title, "no agent line")
                continue
            body = re.sub(r"\n+---\n*\Z", "", part[m.end():].lstrip("\n"))
            try:
                last, n = last_assistant_text(T.format(m.group(1)))
            except FileNotFoundError:
                print(" ", title, m.group(1), "NO TRANSCRIPT")
                continue
            if last is None:
                print(" ", title, "no assistant text")
                continue
            eq = last == body
            off = "-" if eq else next((i for i, (a, b) in enumerate(zip(last, body)) if a != b), min(len(last), len(body)))
            print(f"  {title}: agent {m.group(1)} declared {m.group(2)}; body {len(body)}; transcript last text {len(last)}; identical={eq}; strip-identical={last.strip() == body.strip()}; first diff={off}; text turns={n}")


if __name__ == "__main__":
    main()
