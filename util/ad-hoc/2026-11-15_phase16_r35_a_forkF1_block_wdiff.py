#!/usr/bin/env python3
# Archived 2026-11-15: Phase 16 review, round 35, Lane 16P-R35A (replay and re-derivation, on 9645cbbc, of round 35's pre-launch pass, its replay, builder check and spec, values and fills, four gate runs, the slip's evidence, record and figures, then of round 34's pass, its replay, build, two forks and the orchestrator's edits, values and fills, records, lane o's archive, banners and figures) (lane 'a').
# Its own probe, copied from the lane's scratch path 'forkF1/block_wdiff.py'; content unchanged below this header.
# Paths and ports inside are the lane's own. Archived by util/ad-hoc/2026-10-24_archive_phase16_lane_probes.py.
"""For each SUBS block of a pass, print its comment and a compact word-level diff of old -> new.

Usage: block_wdiff.py <pass.py> [first] [last] [maxchars]
Replaced/inserted/deleted word runs are shown as [-old-]{+new+}, each run cut to maxchars/4. Masks email shapes.
"""
import difflib
import importlib.util
import re
import sys
from pathlib import Path

EMAIL = re.compile(r"[\w.+-]+@[\w-]+\.[\w.]+")


def mask(s):
    return EMAIL.sub("<email>", s)


def cut(s, n):
    s = " ".join(s)
    return s if len(s) <= n else s[: n // 2] + " … " + s[-n // 2 :]


def main():
    p = Path(sys.argv[1])
    first = int(sys.argv[2]) if len(sys.argv) > 2 else 0
    last = int(sys.argv[3]) if len(sys.argv) > 3 else 10**6
    maxc = int(sys.argv[4]) if len(sys.argv) > 4 else 600
    src = p.read_text(encoding="utf-8").splitlines()
    comments = [l.strip()[len("# ==== "):] for l in src if l.startswith("    # ====")]
    spec = importlib.util.spec_from_file_location("passmod", p)
    mod = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(mod)
    names = {getattr(mod, k): k for k in dir(mod) if k.isupper() and isinstance(getattr(mod, k), str) and "/" in getattr(mod, k)}
    for k, (c, (path, old, new)) in enumerate(zip(comments, mod.SUBS)):
        if k < first or k > last:
            continue
        a, b = old.split(), new.split()
        sm = difflib.SequenceMatcher(None, a, b, autojunk=False)
        parts = []
        for op, i1, i2, j1, j2 in sm.get_opcodes():
            if op == "equal":
                continue
            seg = ""
            if i2 > i1:
                seg += "[-" + cut(a[i1:i2], maxc // 4) + "-]"
            if j2 > j1:
                seg += "{+" + cut(b[j1:j2], maxc // 4) + "+}"
            parts.append(seg)
        body = " | ".join(parts)
        if len(body) > maxc:
            body = body[:maxc] + f" …(+{len(body) - maxc} chars, {len(parts)} runs)"
        print(f"[{k}] {names.get(path, path)} :: {c}")
        print("    " + mask(body))


if __name__ == "__main__":
    main()
