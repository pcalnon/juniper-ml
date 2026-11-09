# Rewritten 2026-10-24 for gate G5 (decision D12) by util/ad-hoc/2026-10-24_phase16_home_path_literal_rewrite.py: its home-directory path constants derive from Path.home(); --reverse restores the archived text.
# Archived 2026-11-09: Phase 16 review, round 33, Lane 16P-R33A (replay and re-derivation of round 32's generated pass, its builder, test and template, the fork's drafts and the orchestrator's edits, its filled and wrapped texts, records, archive section, probes, lane o, its hand-archived gate script, and the six banners) (lane 'a').
# Its own probe, copied from the lane's scratch path 'f_sessions/rd_compare.py'; content unchanged below this header.
# Paths and ports inside are the lane's own. Archived by util/ad-hoc/2026-10-24_archive_phase16_lane_probes.py.
"""Compare each archived ``util/ad-hoc/2026-11-09_phase16_r32_o_r32_rd_*.py`` (from a ``git archive`` tar of
``36ef1019``'s ``util/ad-hoc/``) with its source in ``tmp/phase16-round32/orch/fork_rd/``, below the archiver's three
header lines, and with the CodeQL fixer's pre-fix copy in ``orch/pre_codeql_o/`` (Lane 16P-R33A, sessions fork).

For each file prints: body == fork_rd source; pre-fix copy == archived header + fork_rd source; the archived body's
diff from the source (unified, short) when they differ. Also checks the copy in ``tmp/phase16-round32/o/``.

Usage: python3 -B rd_compare.py <tar>
"""

import difflib
import sys
import tarfile
from pathlib import Path

WT = Path.home() / "Development/python/Juniper/juniper-ml/.claude/worktrees/distributed-giggling-clarke"
R32 = WT / "tmp/phase16-round32"
NAMES = [
    "extract", "g5_counts", "joined", "local_sig", "main_merges", "parity", "prompt_lines", "relocated",
    "spec_trial", "suite_lines", "sweep", "tools_run_cmp", "tools_run_fixed", "tx_grep", "tx_lines", "verify_flags",
]


def main():
    with tarfile.open(sys.argv[1]) as t:
        arch = {}
        for n in NAMES:
            m = t.getmember(f"util/ad-hoc/2026-11-09_phase16_r32_o_r32_rd_{n}.py")
            arch[n] = t.extractfile(m).read().decode("utf-8")
    for n in NAMES:
        a = arch[n]
        head, body = a.split("\n", 3)[:3], a.split("\n", 3)[3]
        src = (R32 / "orch/fork_rd" / f"rd_{n}.py").read_text(encoding="utf-8")
        pre = (R32 / "orch/pre_codeql_o" / f"2026-11-09_phase16_r32_o_r32_rd_{n}.py").read_text(encoding="utf-8")
        ocopy = (R32 / "o" / f"r32_rd_{n}.py").read_text(encoding="utf-8")
        pre_body = pre.split("\n", 3)[3]
        print(f"rd_{n}: body==fork_rd {body == src}; pre-fix body==fork_rd {pre_body == src}; pre-fix header==archived header {pre.split(chr(10), 3)[:3] == head}; o/ copy==fork_rd {ocopy == src}; o/ copy==archived body {ocopy == body}")
        print(f"   header line 2: {head[1][:140]}")
        if body != src:
            d = list(difflib.unified_diff(src.split("\n"), body.split("\n"), "fork_rd", "archived", n=0, lineterm=""))
            for ln in d[:40]:
                print("   | " + ln[:200])


if __name__ == "__main__":
    main()
