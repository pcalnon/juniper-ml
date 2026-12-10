# Archived 2026-11-09: Phase 16 review, round 33, Lane 16P-R33A (replay and re-derivation of round 32's generated pass, its builder, test and template, the fork's drafts and the orchestrator's edits, its filled and wrapped texts, records, archive section, probes, lane o, its hand-archived gate script, and the six banners) (lane 'a').
# Its own probe, copied from the lane's scratch path 'r25f_window.py'; content unchanged below this header.
# Paths and ports inside are the lane's own. Archived by util/ad-hoc/2026-10-24_archive_phase16_lane_probes.py.
"""Lane 16P-R33A item 3: r25f's banner window that round 32's pass rewrapped (lines 33-35 at 36ef1019), rewrapped by
the archived builder's rule at 117 (retried narrower while a continuation line would open a block); and, for the
whole banner, at which widths a continuation line would open a block, and which.

Usage: python3 -B r25f_window.py <frozen_h dir> <arch dir>
"""

import importlib.util
import sys
from pathlib import Path

REL = "prompts/thread-handoff_automated-prompts/HANDOFF_2026-11-04_canopy-phase16-round25-frozen-round26-next.md"


def main():
    root, arch = Path(sys.argv[1]), Path(sys.argv[2])
    spec = importlib.util.spec_from_file_location("b32", arch / "spec_build.py")
    b = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(b)
    rows = (root / REL).read_text(encoding="utf-8").split("\n")
    win = rows[32:35]
    text = " ".join(ln[2:].strip() for ln in win)
    for w in range(117, 106, -1):
        out = b.wrap(text, w, "> ", "> ")
        opened = [ln for ln in out[1:] if b.opens(ln[2:], "> ")]
        if not opened:
            break
        print(f"  window at {w}: opens {opened[0][:30]!r}")
    print("window :33-35 rewrap at", w, "identical:", out == win)
    for ln in win:
        print(f"  {len(ln):3d} {ln[:60]!r}")
    # the line before the window: could it take the window's first token? (window-start seam)
    prev, tok0 = rows[31], b.tokens(text)[0]
    print("line 32 len", len(prev), "first token", repr(tok0), "fits on line 32:", len(prev) + 1 + len(tok0) <= 117)
    banner = rows[2:35]
    full = " ".join(ln[2:].strip() for ln in banner)
    for w in (117, 116):
        out = b.wrap(full, w, "> ", "> ")
        print(f"whole banner at {w}: continuation lines opening a block: {[ln[:20] for ln in out[1:] if b.opens(ln[2:], '> ')]}")


if __name__ == "__main__":
    main()
