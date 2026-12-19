#!/usr/bin/env python
# Archived 2026-10-28: Phase 16 review, round 15, Lane 16P-R15A (replay and re-derivation of round 14's pass, records, probes, the G5 tool's fourth refusal and the lane-o re-archive) (lane 'a').
# Its own probe, copied from the lane's scratch path 'p05_g5_rebuild_marked.py'; content unchanged below this header.
# Paths and ports inside are the lane's own. Archived by util/ad-hoc/2026-10-24_archive_phase16_lane_probes.py.
"""Lane 16P-R15A probe p05: every file in 216b4985's util/ad-hoc/ that carries the G5 tool's marker as a whole line
must rebuild exactly: rewrite(reverse(f)) == f, by the tool at 216b4985 (g5/g5_tool_216.py). Counts the files that
hold the marker line, the files that only mention its text, and the rebuilds that differ or are refused. Reads
gitobj/adhoc_216b4985.tar (git archive). Writes nothing.
"""

import importlib.util
import sys
import tarfile
from pathlib import Path

HERE = Path(__file__).resolve().parent
MENTION = "Rewritten 2026-10-24 for gate G5 (decision D12)"


def load_tool():
    spec = importlib.util.spec_from_file_location("g5_tool_216", HERE / "g5" / "g5_tool_216.py")
    mod = importlib.util.module_from_spec(spec)
    sys.modules["g5_tool_216"] = mod
    spec.loader.exec_module(mod)
    return mod


def main():
    tool = load_tool()
    marked, mention_only, bad = [], [], []
    with tarfile.open(HERE / "gitobj" / "adhoc_216b4985.tar") as tf:
        for m in tf.getmembers():
            if not m.isfile():
                continue
            text = tf.extractfile(m).read().decode("utf-8")
            if MENTION not in text:
                continue
            lines = text.splitlines(keepends=True)
            if tool.MARKER in lines:
                marked.append(m.name)
                try:
                    again, _changes = tool.rewrite(tool.reverse(text))
                except ValueError as e:
                    bad.append((m.name, f"REFUSED {e}"))
                    continue
                if again != text:
                    bad.append((m.name, "DIFFERS"))
            else:
                mention_only.append(m.name)
    print("files holding the marker line:", len(marked))
    print("files only mentioning its text:", len(mention_only))
    for f in mention_only:
        print("   mention only:", f)
    print("rebuild failures:", len(bad))
    for f, why in bad:
        print("   ", f, why)
    by_round = {}
    for f in marked:
        key = f.split("/")[-1][:10]
        by_round[key] = by_round.get(key, 0) + 1
    print("marked by date prefix:", by_round)
    return 0 if not bad else 1


if __name__ == "__main__":
    sys.exit(main())
