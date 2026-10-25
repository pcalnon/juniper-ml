<<<<<<< HEAD
# Rewritten 2026-10-24 for gate G5 (decision D12) by util/ad-hoc/2026-10-24_phase16_home_path_literal_rewrite.py: its home-directory path constants derive from Path.home(); --reverse restores the archived text.
=======
>>>>>>> dee7b01c0 (freeze: canopy E2E ledger Phase 16 (the Linux host's 2026-10-10 checks on canopy#731's merge, ported), round 1 (local, never pushed))
# ---------------------------------------------------------------------------
# ARCHIVED VERBATIM, 2026-10-10: a probe from round 7 of the canopy E2E ledger's Phase 12 validation.
# Source: a tmpfs scratch directory, lane12R7B.YMiD9P/census_probe.py
# Written by Lane 12-R7B (analysis review, adversarial, on round 6's corrections), a review lane (a subagent), not by the orchestrator.
# Project: juniper-ml / Sub-Project: ad-hoc tooling / Author: Paul Calnon
# Retire when: RETAINED -- ad-hoc scripts are kept as provenance of record (owner policy 2026-08-25)
# Related: notes/JUNIPER_2026-08-09_JUNIPER-CANOPY_E2E-VALIDATION-EVIDENCE.md, Phase 12;
#   reports/e2e-canopy-2026-09-02/consensus/2026-10-10_validator_reports_phase12_round7.md
# Everything below this block is the lane's file, modified 2026-10-10 only for CodeQL (py/unused-import: an import nothing reads is gone),
# predicted before its PR by util/ad-hoc/2026-10-05_codeql_python_prescreen.py; what it computes is unchanged.
# The edits: util/ad-hoc/2026-10-10_phase12_probes_codeql_fixes.py.
# ---------------------------------------------------------------------------
"""Lane 12-R7B: does any Phase 12 transcript hold the WS append's (or the charts') activity on a training demo leg?

Extracts the two demo-training census transcripts and the liveness probes from the worktree object store and
reports their structure: top-level keys, record kinds, and any record naming ws-metrics-buffer or the append.
"""
import json
import os
import subprocess
<<<<<<< HEAD
<<<<<<< HEAD
from pathlib import Path  # added by 2026-10-24_phase16_home_path_literal_rewrite.py

SCR = os.path.dirname(os.path.abspath(__file__))
os.environ["TMPDIR"] = SCR
WT = str(Path.home()) + "/Development/python/Juniper/juniper-ml/.claude/worktrees/distributed-giggling-clarke"
=======

SCR = os.path.dirname(os.path.abspath(__file__))
os.environ["TMPDIR"] = SCR
WT = "/home/pcalnon/Development/python/Juniper/juniper-ml/.claude/worktrees/distributed-giggling-clarke"
>>>>>>> dee7b01c0 (freeze: canopy E2E ledger Phase 16 (the Linux host's 2026-10-10 checks on canopy#731's merge, ported), round 1 (local, never pushed))
=======
from pathlib import Path  # added by 2026-10-24_phase16_home_path_literal_rewrite.py

SCR = os.path.dirname(os.path.abspath(__file__))
os.environ["TMPDIR"] = SCR
WT = str(Path.home() / "Development/python/Juniper/juniper-ml/.claude/worktrees/distributed-giggling-clarke")
>>>>>>> 432ac21a5 (freeze: canopy E2E ledger Phase 16 (the port), round 1's pass applied; the Linux-host handoff, the handoff chain, round 1's records and probes (local, never pushed))
BASE = "reports/e2e-canopy-2026-09-02/pacer-merged-live/"
FILES = [
    "f058-census-demo-training-merge-25c5c887.json",
    "f058-census-demo-training-parent-4f69524b.json",
    "2026-10-10_ws_liveness_demo_merge_25c5c887.json",
    "2026-10-10_full_mode_cadence_demo_merge-25c5c887.json",
]
os.makedirs(os.path.join(SCR, "ev"), exist_ok=True)


def walk_strings(o, acc, path="$", depth=0):
    if depth > 12:
        return
    if isinstance(o, dict):
        for k, v in o.items():
            walk_strings(v, acc, f"{path}.{k}", depth + 1)
    elif isinstance(o, list):
        for i, v in enumerate(o[:100000]):
            walk_strings(v, acc, f"{path}[]", depth + 1)
    elif isinstance(o, str):
        acc[path].update([o[:120]])


for fn in FILES:
    r = subprocess.run(["git", "-C", WT, "show", f"edf8984a:{BASE}{fn}"], capture_output=True)
    if r.returncode:
        print("MISSING", fn)
        continue
    p = os.path.join(SCR, "ev", fn)
    with open(p, "wb") as f:
        f.write(r.stdout)
    d = json.loads(r.stdout)
    print("==", fn, len(r.stdout), "bytes")
    if isinstance(d, dict):
        print("top keys:", list(d.keys())[:40])
    raw = r.stdout.decode("utf-8", "replace")
    for needle in ("ws-metrics-buffer", "append_ws", "metrics-panel-metrics-store", "loss-plot", "extendTraces", "metrics_live"):
        print(f"  count {needle!r}:", raw.count(needle))
