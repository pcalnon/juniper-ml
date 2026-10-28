#!/usr/bin/env python3
# Archived 2026-10-27: Phase 16 review, round 12, Lane 16P-R12A (replay and re-derivation of round 11's pass, records, probes and archived orchestrator scripts) (lane 'a').
# Its own probe, copied from the lane's scratch path 'p04_rebuild_24.py'; content unchanged below this header.
# Paths and ports inside are the lane's own. Archived by util/ad-hoc/2026-10-24_archive_phase16_lane_probes.py.
"""Lane 16P-R12A probe p04: rebuild round 11's 21 archived probes and round 10's 3 orchestrator scripts from source.

For each of the 24 ``util/ad-hoc/2026-10-26_phase16_r1{0_o,1_a,1_b_probes}_*.py`` at 4dcd0cd7 (read from
tars/adhoc_4dcd.tar), rebuilds ``shebang + header + body`` with the archiver's own ``header()`` (its 4dcd0cd7 copy in
tools/, imported, not run), taking the label from the archived first header line, and compares. Where the archived
file holds the G5 tool's marker, the tool's own ``reverse()`` is applied first, and the probe also checks that the
tool's ``rewrite()`` of the rebuild gives the archived text back. Prints, per file, IDENTICAL, or each differing line.

Usage: python3 p04_rebuild_24.py <worktree tmp dir>
"""

import difflib
import importlib.util
import re
import sys
import tarfile
from pathlib import Path

HERE = Path(__file__).resolve().parent


def load(name, path):
    spec = importlib.util.spec_from_file_location(name, path)
    mod = importlib.util.module_from_spec(spec)
    sys.modules[name] = mod
    spec.loader.exec_module(mod)
    return mod


ARCH = load("archiver_real", HERE / "tools" / "real" / "2026-10-24_archive_phase16_lane_probes.py")
G5 = load("g5_real", HERE / "tools" / "real" / "2026-10-24_phase16_home_path_literal_rewrite.py")
HEAD1 = re.compile(r"^# Archived (?P<date>[\d-]+): Phase 16 review, round (?P<round>\d+), (?P<label>.*) \(lane '(?P<lane>\w+)'\)\.$")


def source_for(tmp, name):
    m = re.match(r"2026-10-26_phase16_r(\d+)_(\w)_(.*)$", name)
    rnd, lane, rest = m.group(1), m.group(2), m.group(3)
    if rnd == "10" and lane == "o":
        return tmp / "phase16-round10" / "orch" / rest, rest
    if rnd == "11" and lane == "a":
        return tmp / "phase16-round11" / "lane16PR11A" / rest, rest
    if rnd == "11" and lane == "b":
        assert rest.startswith("probes_")
        rel = "probes/" + rest[len("probes_"):]
        return tmp / "phase16-round11" / "lane16PR11B" / rel, rel
    raise SystemExit(f"no source rule for {name}")


def main():
    tmp = Path(sys.argv[1])
    with tarfile.open(HERE / "tars" / "adhoc_4dcd.tar") as tf:
        members = [m for m in tf.getmembers() if m.isfile() and re.search(r"/2026-10-26_phase16_r1(0_o|1_a|1_b)_", m.name)]
        archived = {Path(m.name).name: tf.extractfile(m).read().decode("utf-8") for m in members}
    print(f"archived files found: {len(archived)}")
    summary = {"identical": 0, "differs": 0}
    for name in sorted(archived):
        a_text = archived[name]
        src_path, rel = source_for(tmp, name)
        src = src_path.read_text(encoding="utf-8")
        lines = a_text.splitlines(keepends=True)
        h1 = next((ln for ln in lines[:4] if ln.startswith("# Archived ")), None)
        m = HEAD1.match(h1.rstrip("\n")) if h1 else None
        if not m:
            print(f"{name}: NO ARCHIVE HEADER")
            continue
        body, shebang = src, ""
        if body.startswith("#!"):
            first, _, body = body.partition("\n")
            shebang = first + "\n"
        rebuilt = shebang + ARCH.header(m["date"], int(m["round"]), m["lane"], m["label"], rel) + body
        g5 = G5.MARKER in a_text
        compare = G5.reverse(a_text) if g5 else a_text
        tag = f"[label '{m['label']}', lane {m['lane']}, round {m['round']}, date {m['date']}{', G5-marker' if g5 else ''}]"
        if g5:
            fwd, _ch = G5.rewrite(rebuilt) if G5.NEEDLE in rebuilt else (rebuilt, [])
            print(f"{name}: G5 rewrite(rebuild) == archived: {fwd == a_text}; reverse(archived) == rebuild: {compare == rebuilt}")
        if compare == rebuilt:
            summary["identical"] += 1
            print(f"{name}: IDENTICAL {tag}")
            continue
        summary["differs"] += 1
        print(f"{name}: DIFFERS {tag}")
        for d in difflib.unified_diff(rebuilt.splitlines(), compare.splitlines(), "rebuild", "archived", n=0, lineterm=""):
            if d.startswith(("---", "+++")):
                continue
            print("    " + d[:230])
    print(summary)
    return 0


if __name__ == "__main__":
    sys.exit(main())
