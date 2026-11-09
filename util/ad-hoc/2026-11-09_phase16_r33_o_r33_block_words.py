# Archived 2026-11-09: Phase 16 review, round 33, The orchestrator of round 33 (its report and lane archives with their excludes, the excluded files compared by blob and by bytes, the G5 fixes with their reverse check, the primaries' reflogs and pull-actor probes, the open PRs' paths and #2360's conflicts with main, its tools moved one round on, its fork's re-derivation of round 33's findings, its citation sweep, its building of the round-33 pass and banner, and the gate script's hand archive) (lane 'o').
# Its own probe, copied from the lane's scratch path 'r33_block_words.py'; content unchanged below this header.
# Paths and ports inside are the lane's own. Archived by util/ad-hoc/2026-10-24_archive_phase16_lane_probes.py.
"""Print each EXACT block of a built spec as a word diff: the block's comment, its old and new line counts, and every
run of words its new text deletes or inserts, with a few words of context, so that a window that reflows a long
paragraph can be read for its changed words only. The new lines are compared with the old as whitespace-split words,
so a reflow alone shows nothing; a ``{{+ NAME}}`` line is shown as itself. Usage, from the juniper-ml worktree root:
    python3 tmp/phase16-round33/o/r33_block_words.py <spec> [context words, default 6]
"""

import difflib
import sys
from pathlib import Path


def blocks(path):
    # The whole spec is parsed before any block is returned: a generator yielding each block at its ``@@`` line hands
    # it over before its lines are read.
    out, cur = [], None
    for line in Path(path).read_text(encoding="utf-8").split("\n"):
        if line.startswith("@@ "):
            cur = {"head": line, "old": [], "new": [], "side": None}
            out.append(cur)
        elif cur is not None:
            if line == "<<<":
                cur["side"] = "old"
            elif line == ">>>":
                cur["side"] = "new"
            elif cur["side"]:
                cur[cur["side"]].append(line)
    return out


def main():
    spec = sys.argv[1]
    ctx = int(sys.argv[2]) if len(sys.argv) > 2 else 6
    for k, blk in enumerate(blocks(spec), 1):
        tail = [ln for ln in blk["new"] if ln.startswith("{{+ ")]
        new = [ln for ln in blk["new"] if not ln.startswith("{{+ ")]
        a, b = " ".join(blk["old"]).split(), " ".join(new).split()
        print(f"[{k}] {blk['head'][:200]}")
        print(f"    old {len(blk['old'])} lines, new {len(new)} lines{' + ' + tail[0] if tail else ''}")
        for op, i1, i2, j1, j2 in difflib.SequenceMatcher(None, a, b, autojunk=False).get_opcodes():
            if op == "equal":
                continue
            before = " ".join(a[max(0, i1 - ctx):i1])
            after = " ".join(a[i2:i2 + ctx])
            print(f"    {op}: …{before} [-{' '.join(a[i1:i2])}-] {{+{' '.join(b[j1:j2])}+}} {after}…")
        print()


if __name__ == "__main__":
    main()
