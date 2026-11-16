# Archived 2026-11-16: Phase 16 review, round 36, The orchestrators of round 36 (the pre-launch pass, its fork's helpers, builder, banner and gate script, and the briefs' fork's builders and checks; the archive of the reports and probes, their excludes compared by blob and by bytes, the CodeQL and G5 fixes; the pass's tools moved one round on by its tools fork, the copied tools' dead paths repointed, its drafting fork's re-derivation and sweep, and the pass's build and banners) (lane 'o').
# Its own probe, copied from the lane's scratch path 'r36_pre_fill_old.py'; content unchanged below this header.
# Paths and ports inside are the lane's own. Archived by util/ad-hoc/2026-10-24_archive_phase16_lane_probes.py.
"""Round 34, pre-launch pass (the orchestrator's fork): put a long old phrase, copied from its file by
``r36_pre_join.py``, into a spec source, so that no ``<<<`` phrase of thousands of characters is typed by hand. Reads
a skeleton source and writes the source: each skeleton line that is exactly ``<<< @NAME@`` becomes ``<<< `` followed
by the one-line content of the file given as ``NAME=<file>`` (its final newline dropped). Every NAME given must occur
on exactly one skeleton line, no ``<<< @...@`` marker may be left, and a phrase file must hold one line. Usage, from
the juniper-ml worktree root:
    python3 -B tmp/phase16-round36/o/r36_pre_fill_old.py <skeleton> <out> NAME=<phrase file> [NAME=<phrase file> ...]
It prints each marker's phrase length and the output's block count.
"""

import re
import sys
from pathlib import Path


def main():
    skel, out = Path(sys.argv[1]), Path(sys.argv[2])
    names = dict(arg.split("=", 1) for arg in sys.argv[3:])
    lines = skel.read_text(encoding="utf-8").split("\n")
    for name, path in names.items():
        phrase = Path(path).read_text(encoding="utf-8")
        if phrase.endswith("\n"):
            phrase = phrase[:-1]
        if "\n" in phrase or not phrase:
            sys.exit(f"{path}: not one line")
        hits = [k for k, ln in enumerate(lines) if ln == f"<<< @{name}@"]
        if len(hits) != 1:
            sys.exit(f"marker @{name}@ occurs on {len(hits)} lines")
        lines[hits[0]] = "<<< " + phrase
        print(f"@{name}@: {len(phrase)} characters, from {path}")
    left = [ln for ln in lines if re.fullmatch(r"<<< @[A-Z0-9_]+@", ln)]
    if left:
        sys.exit(f"markers left: {left}")
    out.write_text("\n".join(lines), encoding="utf-8")
    print(f"wrote {out}: {sum(1 for ln in lines if ln.startswith('@@ '))} blocks, {len(lines)} lines")


if __name__ == "__main__":
    main()
