#!/usr/bin/env python
# Archived 2026-10-28: Phase 16 review, round 15, Lane 16P-R15A (replay and re-derivation of round 14's pass, records, probes, the G5 tool's fourth refusal and the lane-o re-archive) (lane 'a').
# Its own probe, copied from the lane's scratch path 'p01_e2e_default_census.py'; content unchanged below this header.
# Paths and ports inside are the lane's own. Archived by util/ad-hoc/2026-10-24_archive_phase16_lane_probes.py.
"""Lane 16P-R15A probe p01: re-derive the census of util/ad-hoc/ scripts at c77b7be5 that default a path under
the canopy E2E run directory, split undated e2e_* vs dated and run directory vs results/log/screenshot, compare each
file's G-TMP line count with #2360's baseline at 96c54b9f, and list which of them #2360 changes.

Reads two tar archives written by ``git archive`` (gitobj/adhoc_c77b7be5.tar, gitobj/adhoc_96c54b9f.tar), #2360's
checker and baseline extracted from 96c54b9f (gitobj/gtmp/), and prints the classification. Writes nothing.
"""

import importlib.util
import json
import re
import sys
import tarfile
from pathlib import Path

HERE = Path(__file__).resolve().parent
RUN_TOKEN = "juniper" + "-e2e"


def load_checker():
    spec = importlib.util.spec_from_file_location("gtmp_checker", HERE / "gitobj" / "gtmp" / "tmp_path_literal_check.py")
    mod = importlib.util.module_from_spec(spec)
    sys.modules["gtmp_checker"] = mod
    spec.loader.exec_module(mod)
    return mod


def read_tar(path):
    out = {}
    with tarfile.open(path) as tf:
        for m in tf.getmembers():
            if m.isfile():
                out[m.name] = tf.extractfile(m).read()
    return out


# A default: bash ${VAR:-...juniper-e2e...}, python os.environ.get("VAR", "...juniper-e2e..."), argparse default="..."
DEFAULT_RES = [
    re.compile(r"\$\{[A-Za-z0-9_]+:-.*" + re.escape(RUN_TOKEN)),
    re.compile(r"environ\.get\(\s*\"[A-Za-z0-9_]+\"\s*,\s*\"[^\"]*" + re.escape(RUN_TOKEN)),
    re.compile(r"default=\"[^\"]*" + re.escape(RUN_TOKEN)),
]
VALUE_RE = re.compile(re.escape(RUN_TOKEN) + r"([^\"}'\s]*)")


def main():
    chk = load_checker()
    base = json.loads((HERE / "gitobj" / "gtmp" / "tmp_path_literal_baseline.json").read_text(encoding="utf-8"))["files"]
    c77 = read_tar(HERE / "gitobj" / "adhoc_c77b7be5.tar")
    h96 = read_tar(HERE / "gitobj" / "adhoc_96c54b9f.tar")
    rows = []
    for rel, data in sorted(c77.items()):
        if not rel.endswith((".py", ".bash", ".sh")):
            continue
        text = data.decode("utf-8", "replace")
        hits = []
        for no, line in enumerate(text.split("\n"), 1):
            if RUN_TOKEN not in line or line.lstrip().startswith("#"):
                continue
            if any(r.search(line) for r in DEFAULT_RES):
                tail = VALUE_RE.search(line).group(1)
                hits.append((no, "run" if tail in ("", "/") else "other", tail))
        if not hits:
            continue
        name = rel.split("/")[-1]
        dated = bool(re.match(r"\d{4}-\d{2}-\d{2}_", name))
        kind = "run" if any(h[1] == "run" for h in hits) else "other"
        n77 = len(chk.literal_lines(data))
        n96 = len(chk.literal_lines(h96[rel])) if rel in h96 else None
        allowed = base.get(rel, 0)
        changed = rel not in h96 or h96[rel] != data
        rows.append((rel, dated, kind, hits, n77, n96, allowed, changed))
    for rel, dated, kind, hits, n77, n96, allowed, changed in rows:
        print(f"{'dated  ' if dated else 'undated'} {kind:5} gtmp@c77={n77} gtmp@96c5={n96} baseline={allowed} {'CHANGED-by-2360' if changed else 'same'} {rel.split('/')[-1]} {[(h[0], h[2]) for h in hits]}")
    print("total", len(rows))
    print("undated", sum(1 for r in rows if not r[1]), "dated", sum(1 for r in rows if r[1]))
    print("run", sum(1 for r in rows if r[2] == "run"), "other", sum(1 for r in rows if r[2] == "other"))
    print("undated e2e_ prefix", sum(1 for r in rows if not r[1] and r[0].split("/")[-1].startswith("e2e_")))
    print("within baseline at c77 (n77 <= allowed)", sum(1 for r in rows if r[4] <= r[6]))
    print("over baseline at c77", [r[0].split("/")[-1] for r in rows if r[4] > r[6]])
    print("changed by #2360", [r[0].split("/")[-1] for r in rows if r[7]])
    print("in baseline (allowed>0)", sum(1 for r in rows if r[6] > 0))
    return 0


if __name__ == "__main__":
    sys.exit(main())
