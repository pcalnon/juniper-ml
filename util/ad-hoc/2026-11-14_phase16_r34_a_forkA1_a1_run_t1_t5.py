#!/usr/bin/env python3
# Archived 2026-11-14: Phase 16 review, round 34, Lane 16P-R34A (replay and re-derivation, on 1e5ac104, of round 34's pre-launch pass, its build, builder check, fork drafts and orchestrator edits, fill, windows, record and banner on main, then of round 33's pass, builder, test, template, fills, records, archive section, probes, lane o, gate script and six banners) (lane 'a').
# Its own probe, copied from the lane's scratch path 'forkA1/a1_run_t1_t5.py'; content unchanged below this header.
# Paths and ports inside are the lane's own. Archived by util/ad-hoc/2026-10-24_archive_phase16_lane_probes.py.
"""Fork A1 of Lane 16P-R34A: round 33's builder test (T1 to T5), run on ROUND 34's copy of the builder, in a scratch
root; and a sixth case of the fork's own for the column-0 ``#`` rule, which none of T1 to T5 reaches.

usage: a1_run_t1_t5.py   (from forkA1/)

Builds t15_root/ with copies of what round 33's test reads (rounds 22's and 32's builders, rounds 25's, 31's and 32's
source specs, specs and build outputs, the three kept trees), round 33's test itself, and, at the path the test names
as its builder (tmp/phase16-round33/o/r33_spec_build.py), the bytes of tmp/phase16-round34/o/r34_spec_build.py. Runs
the test there (it writes its three specs under t15_root/tmp/phase16-round33/orch/). T5 then compares round 34's
copy with round 32's builder. Then T6: with rest "" (column 0), a text whose greedy wrap at the asked width would
begin a continuation line with ``#2360`` must be wrapped narrower so that no continuation line begins with ``#``;
with rest "  " the same text may begin a continuation line with ``#2360`` (CommonMark reads no heading there).
"""
import importlib.util
import shutil
import subprocess  # nosec B404 - fixed argv
import sys
from pathlib import Path

HERE = Path(__file__).resolve().parent
WT = HERE.parent.parent.parent.parent
TMP = WT / "tmp"
ROOT = HERE / "t15_root"
COPY_FILES = [
    "phase16-round22/o/r22_spec_build.py",
    "phase16-round32/o/r32_spec_build.py",
    "phase16-round33/o/r33_test_builder.py",
    "phase16-round25/orch/r25_spec_src.txt",
    "phase16-round25/orch/r25_spec.txt",
    "phase16-round31/orch/r31_spec_src.txt",
    "phase16-round31/orch/r31_spec.txt",
    "phase16-round31/orch/r31_build_stdout.txt",
    "phase16-round32/orch/r32_spec_src.txt",
    "phase16-round32/orch/r32_spec.txt",
    "phase16-round32/orch/r32_build_stdout.txt",
]
COPY_TREES = ["phase16-round26/orch/tree_c356", "phase16-round32/orch/tree_36f4", "phase16-round33/orch/tree_1067"]

if ROOT.exists():
    shutil.rmtree(ROOT)
for rel in COPY_FILES:
    dst = ROOT / "tmp" / rel
    dst.parent.mkdir(parents=True, exist_ok=True)
    shutil.copyfile(TMP / rel, dst)
for rel in COPY_TREES:
    shutil.copytree(TMP / rel, ROOT / "tmp" / rel)
builder34 = TMP / "phase16-round34/o/r34_spec_build.py"
shutil.copyfile(builder34, ROOT / "tmp/phase16-round33/o/r33_spec_build.py")
print("the builder under test is round 34's copy:", (ROOT / "tmp/phase16-round33/o/r33_spec_build.py").read_bytes() == builder34.read_bytes())
r = subprocess.run([sys.executable, "-B", "tmp/phase16-round33/o/r33_test_builder.py"], cwd=ROOT, capture_output=True, text=True, check=False)  # nosec B603
print("T1-T5 exit", r.returncode)
for ln in r.stdout.splitlines():
    print("   " + ln[:230])
if r.stderr.strip():
    print("   stderr:", r.stderr.strip()[-300:])
kept = (TMP / "phase16-round33/orch/r33_test_builder_stdout.txt").read_text(encoding="utf-8")
print("output equals round 33's kept r33_test_builder_stdout.txt:", r.stdout == kept)

# T6: the column-0 '#' rule
spec = importlib.util.spec_from_file_location("b34", builder34)
b34 = importlib.util.module_from_spec(spec)
sys.dont_write_bytecode = True
spec.loader.exec_module(b34)
text = "aaaa bbbb cccc dddd eeee #2360 gggg hhhh"
for rest in ("", "  "):
    b34.STOPS.clear()
    lines = [rest + text]
    end, out = b34.grow(lines, 1, 1, rest, rest, 26 + len(rest), [], len(lines))
    greedy = b34.wrap(text, 26 + len(rest), rest, rest)
    bad = [ln for ln in out[1:] if ln[len(rest):].startswith("#")]
    print(f"T6 rest {rest!r}: greedy wrap at {26 + len(rest)} = {greedy!r}; the builder's = {out!r}; a continuation line begins with '#': {bool(bad)}; widest {max(map(len, out))}")
