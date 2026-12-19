#!/usr/bin/env python3
# Archived 2026-10-25: Phase 16 review, round 5, Lane 16P-R5A (replay and re-derivation of round 4's pass, records and probes) (lane 'a').
# Its own probe, copied from the lane's tmpfs scratch path 'probes/p13_subs_words.py'; content unchanged below this header.
# Paths and ports inside are the lane's own. Archived by util/ad-hoc/2026-10-24_archive_phase16_lane_probes.py.
"""For each substitution of a correction pass, say whether old and new differ only in whitespace, and list the added
and removed words otherwise. Also report each new line's length and any new line over 512 characters.

Usage: p13_subs_words.py PASS_SCRIPT
The pass is imported by path (its SUBS list is read; main() is not run).
"""
import difflib
import importlib.util
import sys


def main():
    spec = importlib.util.spec_from_file_location("passmod", sys.argv[1])
    mod = importlib.util.module_from_spec(spec)
    sys.modules["passmod"] = mod
    spec.loader.exec_module(mod)
    for k, (path, old, new) in enumerate(mod.SUBS):
        ow, nw = old.split(), new.split()
        tag = "WHITESPACE-ONLY" if ow == nw else "TEXT"
        long_new = [len(x) for x in new.splitlines() if len(x) > 512]
        print(f"[{k:2}] {path.rsplit('/', 1)[-1][:40]:40} {tag:15} old {len(old.splitlines())} lines, new {len(new.splitlines())} lines; max new line {max(len(x) for x in new.splitlines())}{' OVER-512 ' + str(long_new) if long_new else ''}")
        if tag == "TEXT" and len(sys.argv) > 2 and str(k) in sys.argv[2].split(","):
            sm = difflib.SequenceMatcher(a=ow, b=nw, autojunk=False)
            for op, a1, a2, b1, b2 in sm.get_opcodes():
                if op != "equal":
                    print(f"      {op}: -{' '.join(ow[a1:a2])[:200]!r} +{' '.join(nw[b1:b2])[:300]!r}")


if __name__ == "__main__":
    main()
