# Rewritten 2026-10-24 for gate G5 (decision D12) by util/ad-hoc/2026-10-24_phase16_home_path_literal_rewrite.py: its home-directory path constants derive from Path.home(); --reverse restores the archived text.
# Archived 2026-11-09: Phase 16 review, round 32, Lane 16P-R32A (replay and re-derivation of round 31's generated pass, its builder, test and template, the fork's drafts, its filled and wrapped texts, records, archive section, probes, lane o, its hand-archived gate script, and the seven banners) (lane 'a').
# Its own probe, copied from the lane's scratch path 'rd_check.py'; content unchanged below this header.
# Paths and ports inside are the lane's own. Archived by util/ad-hoc/2026-10-24_archive_phase16_lane_probes.py.
"""Compare each archived r31_rd_* (below the archiver's three header lines) with its fork_rd/ source, and with the
o/ copy it was archived from (Lane 16P-R32A item 2). Prints each header's second line (which names the scratch path).

Usage: python3 -B rd_check.py <dir holding the extracted util/ad-hoc/ archived rd files>
"""

import sys
from pathlib import Path

WT = Path.home() / "Development/python/Juniper/juniper-ml/.claude/worktrees/distributed-giggling-clarke"
FORK = WT / "tmp/phase16-round31/orch/fork_rd"
O = WT / "tmp/phase16-round31/o"
PRE = WT / "tmp/phase16-round31/orch/pre_codeql_o"


def main():
    d = Path(sys.argv[1])
    for p in sorted(d.glob("2026-11-08_phase16_r31_o_r31_rd_*.py")):
        name = p.name.split("_r31_o_r31_rd_", 1)[1]
        lines = p.read_text(encoding="utf-8").splitlines(keepends=True)
        body = "".join(lines[3:])
        src = (FORK / name).read_text(encoding="utf-8")
        ocopy = (O / f"r31_rd_{name}").read_text(encoding="utf-8")
        pre = (PRE / p.name).read_text(encoding="utf-8")
        print(f"{name:22s} fork_rd==archived-body: {src == body}  o/==archived-body: {ocopy == body}  pre_codeql_o==archived: {pre == ''.join(lines)}  header2: {lines[1].strip()[:110]}")


if __name__ == "__main__":
    main()
