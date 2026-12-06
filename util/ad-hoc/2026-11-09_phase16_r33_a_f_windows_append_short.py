# Rewritten 2026-10-24 for gate G5 (decision D12) by util/ad-hoc/2026-10-24_phase16_home_path_literal_rewrite.py: its home-directory path constants derive from Path.home(); --reverse restores the archived text.
# Archived 2026-11-09: Phase 16 review, round 33, Lane 16P-R33A (replay and re-derivation of round 32's generated pass, its builder, test and template, the fork's drafts and the orchestrator's edits, its filled and wrapped texts, records, archive section, probes, lane o, its hand-archived gate script, and the six banners) (lane 'a').
# Its own probe, copied from the lane's scratch path 'f_windows/append_short.py'; content unchanged below this header.
# Paths and ports inside are the lane's own. Archived by util/ad-hoc/2026-10-24_archive_phase16_lane_probes.py.
"""Lane 16P-R33A windows fork: short lines inside round 32's two appended texts.

For tmp/phase16-round32/orch/r32_record_wrapped.txt and r32_archive_wrapped.txt, lists every line that is followed by a
continuation line of the same item (deeper indent than the item's marker, no new marker) whose first token would fit
on it at 118: a break the greedy wrap should never leave.

Usage (from the lane's f_windows directory): python3 -B append_short.py
"""

import importlib.util
import re
from pathlib import Path

HERE = Path(__file__).resolve().parent
spec = importlib.util.spec_from_file_location("cw", HERE / "check_windows.py")
cw = importlib.util.module_from_spec(spec)
spec.loader.exec_module(cw)
ORCH = Path.home() / "Development/python/Juniper/juniper-ml/.claude/worktrees/distributed-giggling-clarke/tmp/phase16-round32/orch"


def main():
    for name in ("r32_record_wrapped.txt", "r32_archive_wrapped.txt"):
        lines = (ORCH / name).read_text(encoding="utf-8").rstrip("\n").split("\n")
        found = []
        for i in range(len(lines) - 1):
            x, y = lines[i], lines[i + 1]
            if not y.strip() or not x.strip():
                continue
            if re.match(r"^ *[-*+] ", y) or y.lstrip().startswith("#"):
                continue
            t0 = cw.toks(y.strip())[0]
            if len(x) + 1 + len(t0) <= 118:
                found.append((i + 1, len(x), t0[:30]))
        print(f"{name}: {len(lines)} lines; lines that could take the next token: {found}")


if __name__ == "__main__":
    main()
