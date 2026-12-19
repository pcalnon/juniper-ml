# Archived 2026-11-16: Phase 16 review, round 36, The orchestrators of round 36 (the pre-launch pass, its fork's helpers, builder, banner and gate script, and the briefs' fork's builders and checks; the archive of the reports and probes, their excludes compared by blob and by bytes, the CodeQL and G5 fixes; the pass's tools moved one round on by its tools fork, the copied tools' dead paths repointed, its drafting fork's re-derivation and sweep, and the pass's build and banners) (lane 'o').
# Its own probe, copied from the lane's scratch path 'fc_sweep_living.py'; content unchanged below this header.
# Paths and ports inside are the lane's own. Archived by hand in round 36 with the header of util/ad-hoc/2026-10-24_archive_phase16_lane_probes.py, after round 36's lane-o archive had run.
"""Round 36's check fork (session 5c37c94e): from the sweep's outputs on the applied tree
(``tmp/phase16-round36/orch/r36_para_sweep_<class>_final1.txt``), keep the living documents' hits that stand in living
text, and print each once (class, location, snippet cut to 230 characters). Dated text is left out: the ledger before
Phase 16 (``:13370``) and Phase 16's Consensus record (``:14345`` to ``:19059``, round records); the probe-archive
record's ``## Round`` sections (from its ``:15``). Everything else (Phase 16's living sections, h1025, the parent, the
PR body draft and the archive record's head) is printed for reading. The round handoffs are not read here. Read-only.
Usage, from the juniper-ml worktree root:
    python3 -B tmp/phase16-round36/orch/fork_check/fc_sweep_living.py
"""

import re
from pathlib import Path

ORCH = Path("tmp/phase16-round36/orch")
HIT = re.compile(r"^(\S+?):(\d+)(?:-(\d+))?: (.*)$")
LEDGER = "notes/JUNIPER_2026-08-09_JUNIPER-CANOPY_E2E-VALIDATION-EVIDENCE.md"
ARCHIVE = "reports/e2e-canopy-2026-09-02/phase16-port/probe_archive_runs.md"


def dated(path, start):
    if path == LEDGER:
        return start < 13370 or 14345 <= start <= 19059
    if path == ARCHIVE:
        return start >= 15
    return False


def main():
    seen = set()
    total = kept = 0
    for out in sorted(ORCH.glob("r36_para_sweep_*_final1.txt")):
        cls = out.name[len("r36_para_sweep_"):-len("_final1.txt")]
        section = None
        for line in out.read_text(encoding="utf-8").splitlines():
            if line.startswith("== "):
                section = "living" if line.startswith("== living") else "handoffs"
                continue
            if section != "living":
                continue
            m = HIT.match(line)
            if not m:
                continue
            total += 1
            path, start, rest = m.group(1), int(m.group(2)), m.group(4)
            if dated(path, start):
                continue
            key = (cls, path, start, rest[:120])
            if key in seen:
                continue
            seen.add(key)
            kept += 1
            short = path.split("/")[-1][:28]
            print(f"{cls:11} {short}:{m.group(2)}{'-' + m.group(3) if m.group(3) else ''}  {rest[:230]}")
    print(f"TOTAL living-doc hits {total}; in living text, distinct {kept}")


if __name__ == "__main__":
    main()
