#!/usr/bin/env python3
# Archived 2026-11-15: Phase 16 review, round 35, Lane 16P-R35A (replay and re-derivation, on 9645cbbc, of round 35's pre-launch pass, its replay, builder check and spec, values and fills, four gate runs, the slip's evidence, record and figures, then of round 34's pass, its replay, build, two forks and the orchestrator's edits, values and fills, records, lane o's archive, banners and figures) (lane 'a').
# Its own probe, copied from the lane's scratch path 'forkF1/values_cmp.py'; content unchanged below this header.
# Paths and ports inside are the lane's own. Archived by util/ad-hoc/2026-10-24_archive_phase16_lane_probes.py.
# CodeQL fixes by util/ad-hoc/2026-10-24_phase16_probes_codeql_fixes.py: 1 open() closed.
"""Compare JSON values files key by key.

Usage: values_cmp.py <a.json> [<b.json> ...] [--full KEY[,KEY]] [--short N]
Prints each file's key count; then, per key, the value in the first file (cut to N chars, default 70) and, for each
later file, '=' if equal, '-' if absent, or its value (cut) if different. With --full, prints those keys' values in
every file in full. Masks email shapes.
"""
import json
import re
import sys


# Helpers added by util/ad-hoc/2026-10-24_phase16_probes_codeql_fixes.py: each opens its file in a with block.
def _p16_read(*args, **kwargs):
    with open(*args, **kwargs) as fh:
        return fh.read()


EMAIL = re.compile(r"[\w.+-]+@[\w-]+(\.[\w-]+)+")


def cut(s, n):
    s = EMAIL.sub("<email>", s)
    return s if len(s) <= n else s[: n - 20] + " … " + s[-17:]


def main():
    args = sys.argv[1:]
    full = []
    n = 70
    if "--full" in args:
        i = args.index("--full")
        full = args[i + 1].split(",")
        del args[i : i + 2]
    if "--short" in args:
        i = args.index("--short")
        n = int(args[i + 1])
        del args[i : i + 2]
    data = [(p.rsplit("/", 1)[-1], json.loads(_p16_read(p, encoding="utf-8"))) for p in args]
    for name, d in data:
        print(f"{name}: {len(d)} keys")
    keys = []
    for _, d in data:
        for k in d:
            if k not in keys:
                keys.append(k)
    for k in keys:
        row = []
        base = data[0][1].get(k)
        for j, (name, d) in enumerate(data):
            v = d.get(k)
            if j == 0:
                row.append("-" if v is None else f"[{len(v)}] {cut(v, n)}")
            else:
                row.append("-" if v is None else ("=" if v == base else f"[{len(v)}] {cut(v, n)}"))
        print(f"{k}: " + " | ".join(row))
    for k in full:
        for name, d in data:
            print(f"--- {k} in {name}:")
            print(EMAIL.sub("<email>", d.get(k, "<absent>")))


if __name__ == "__main__":
    main()
