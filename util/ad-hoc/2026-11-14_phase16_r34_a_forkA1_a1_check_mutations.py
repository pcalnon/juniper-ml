#!/usr/bin/env python3
# Archived 2026-11-14: Phase 16 review, round 34, Lane 16P-R34A (replay and re-derivation, on 1e5ac104, of round 34's pre-launch pass, its build, builder check, fork drafts and orchestrator edits, fill, windows, record and banner on main, then of round 33's pass, builder, test, template, fills, records, archive section, probes, lane o, gate script and six banners) (lane 'a').
# Its own probe, copied from the lane's scratch path 'forkA1/a1_check_mutations.py'; content unchanged below this header.
# Paths and ports inside are the lane's own. Archived by util/ad-hoc/2026-10-24_archive_phase16_lane_probes.py.
"""Fork A1 of Lane 16P-R34A: would r34_pre_test_builder.py's P2 fail if a stop changed? Deliberate controls.

usage: a1_check_mutations.py   (from forkA1/; needs chk_root/ as a1_setup_check.py made it)

Each control copies chk_root/ to chk_mut_<name>/, applies one mutation there, and reruns the check:
- label:   the builder's ``STOPS.append("full")`` says ``"fulL"`` (the spec's bytes cannot change; only the printed stop does);
- ref:     the kept round-33 build output's first ``stop: full`` reads ``stop: paragraph end`` (the builder untouched);
- rule:    the builder's 80% rule becomes 50% (windows stop earlier: the spec's bytes and the stops change);
- maxend:  the builder ignores a maximum end line (``if len(blk["head"]) > 7`` never true): round 33's spec has none, so
           P2 cannot see it;
- hashcol: the builder's column-0 ``#`` rule is dropped from ``opens()``: round 33's spec never reaches it.
Prints each control's output and exit status.
"""
import shutil
import subprocess  # nosec B404 - fixed argv
import sys
from pathlib import Path

HERE = Path(__file__).resolve().parent
BASE = HERE / "chk_root"
B = "tmp/phase16-round34/o/r34_spec_build.py"
REF = "tmp/phase16-round33/orch/r33_build_stdout.txt"


def sub_once(path, old, new):
    text = path.read_text(encoding="utf-8")
    assert text.count(old) >= 1, (path, old)
    path.write_text(text.replace(old, new, 1), encoding="utf-8")
    return text.count(old)


CONTROLS = {
    "label": (B, 'STOPS.append("full")', 'STOPS.append("fulL")'),
    "ref": (REF, "stop: full", "stop: paragraph end"),
    "rule": (B, "len(out[-1]) >= 0.8 * width", "len(out[-1]) >= 0.5 * width"),
    "maxend": (B, 'if len(blk["head"]) > 7:', 'if len(blk["head"]) > 99:'),
    "hashcol": (B, 'return bool(OPENS.match(body)) or (not rest and body.startswith("#"))', "return bool(OPENS.match(body))"),
}
for name, (rel, old, new) in CONTROLS.items():
    root = HERE / f"chk_mut_{name}"
    if root.exists():
        shutil.rmtree(root)
    shutil.copytree(BASE, root)
    n = sub_once(root / rel, old, new)
    r = subprocess.run([sys.executable, "-B", "tmp/phase16-round34/o/r34_pre_test_builder.py"], cwd=root, capture_output=True, text=True, check=False)  # nosec B603
    print(f"== control {name}: {rel}: {old!r} -> {new!r} ({n} occurrence(s), first replaced); exit {r.returncode}")
    for ln in r.stdout.splitlines():
        print("   " + ln[:200])
