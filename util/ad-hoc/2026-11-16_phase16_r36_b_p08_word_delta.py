#!/usr/bin/env python3
# Archived 2026-11-16: Phase 16 review, round 36, Lane 16P-R36B (adversarial on round 36's pre-launch pass and round 35's changes where they stand at b35c3e5e: the slip's paragraph, the gates clause, what was recorded and dropped, the landing's figures, the record's account of itself and the lines it moved, then h1025's landing resume, the precedent and the budget, the recipe, the G5 account, C6 and O13, what lands next, whether round 35 got answered, and its record) (lane 'b').
# Its own probe, copied from the lane's scratch path 'p08_word_delta.py'; content unchanged below this header.
# Paths and ports inside are the lane's own. Archived by util/ad-hoc/2026-10-24_archive_phase16_lane_probes.py.
"""Lane 16P-R36B probe 08: for the pre-launch pass's EXACT blocks, compare each old and new text with whitespace
normalised and print the word-level difference (what the rewrap changed besides line breaks).

Reads the pass file's SUBS list by importing it from a scratch copy (it defines SUBS at module level and runs main()
only under __main__).  Prints, per block, its file constant and the inserted / deleted word runs.  '@' is masked.
"""
import difflib
import importlib.util
import sys


def main():
    spec = importlib.util.spec_from_file_location("p", sys.argv[1])
    mod = importlib.util.module_from_spec(spec)
    sys.modules["p"] = mod
    spec.loader.exec_module(mod)
    for i, sub in enumerate(mod.SUBS):
        const, old, new = sub[0], sub[1], sub[2]
        a, b = old.split(), new.split()
        sm = difflib.SequenceMatcher(a=a, b=b, autojunk=False)
        print(f"== block {i} ({const}): {len(a)} -> {len(b)} words")
        for tag, i1, i2, j1, j2 in sm.get_opcodes():
            if tag == "equal":
                continue
            olds = " ".join(a[i1:i2]).replace("@", "<at>")
            news = " ".join(b[j1:j2]).replace("@", "<at>")
            print(f"  {tag}: [{olds[:300]}] -> [{news[:300]}]")
    return 0


if __name__ == "__main__":
    sys.exit(main())
