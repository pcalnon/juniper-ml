#!/usr/bin/env python3
# Archived 2026-11-15: Phase 16 review, round 35, Lane 16P-R35A (replay and re-derivation, on 9645cbbc, of round 35's pre-launch pass, its replay, builder check and spec, values and fills, four gate runs, the slip's evidence, record and figures, then of round 34's pass, its replay, build, two forks and the orchestrator's edits, values and fills, records, lane o's archive, banners and figures) (lane 'a').
# Its own probe, copied from the lane's scratch path 'forkF1/t6_mutation.py'; content unchanged below this header.
# Paths and ports inside are the lane's own. Archived by util/ad-hoc/2026-10-24_archive_phase16_lane_probes.py.
# Edited 2026-11-15 by hand for gate G5 (decision D12): line 23's TMPDIR value (its number counts this line) derives from Path.home() (the rewrite tool refuses the needle as a value in a dict display); as archived, at line 22, it read "TMPDIR": "<home>/Development/python/Juniper/juniper-ml/tmp".
"""Lane 16P-R35A fork F1, item 10: cut the column-0 ``#`` clause from round 34's builder, in scratch copies only,
then (1) rerun round 34's builder test against the cut builder, and (2) rebuild round 34's spec with it from the
final joined source on 1e5ac104's eight files, comparing with the kept spec.

Uses root_tb (the builder test's scratch root) and root10 (the final build's scratch root, already built), copying
each to *_mut first. Prints the test's PASS/FAIL lines and T1/T2/T2b/T5/T6 lines, and whether the cut builder's spec
equals the kept one (and, if not, the first differing line). Prints no file content otherwise.
"""
import shutil
import subprocess  # nosec B404 - runs the copied tools with fixed argv
import sys
from pathlib import Path

HERE = Path(__file__).resolve().parent
BUILDER = "tmp/phase16-round34/o/r34_spec_build.py"
OLD = 'return bool(OPENS.match(body)) or (not rest and body.startswith("#"))'
NEW = "return bool(OPENS.match(body))"
ENV = {"PATH": "/usr/bin:/bin", "PYTHONDONTWRITEBYTECODE": "1", "TMPDIR": str(Path.home() / "Development/python/Juniper/juniper-ml/tmp")}
FILES = [
    "LEDGER=notes/JUNIPER_2026-08-09_JUNIPER-CANOPY_E2E-VALIDATION-EVIDENCE.md",
    "H_1025=prompts/thread-handoff_automated-prompts/HANDOFF_2026-10-25_canopy-phase16-linux-host-checks-recorded-items-35-37-next.md",
    "PR_DRAFT=reports/e2e-canopy-2026-09-02/drafts/phase16_pr_body_draft.md",
    "ARCHIVE_RUNS=reports/e2e-canopy-2026-09-02/phase16-port/probe_archive_runs.md",
    "H_PARENT=prompts/thread-handoff_automated-prompts/HANDOFF_2026-10-03_canopy-consolidated.md",
    "H_R30F=prompts/thread-handoff_automated-prompts/HANDOFF_2026-11-08_canopy-phase16-round30-frozen-round31-next.md",
    "H_R31F=prompts/thread-handoff_automated-prompts/HANDOFF_2026-11-08_canopy-phase16-round31-frozen-round32-next.md",
    "H_R33RP=prompts/thread-handoff_automated-prompts/HANDOFF_2026-11-09_canopy-phase16-round33-reports-in-pass-next.md",
]


def mutate(root):
    p = root / BUILDER
    t = p.read_text(encoding="utf-8")
    assert t.count(OLD) == 1, "clause not found once"
    p.write_text(t.replace(OLD, NEW), encoding="utf-8")


def copy(name):
    src, dst = HERE / name, HERE / f"{name}_mut"
    if dst.exists():
        shutil.rmtree(dst)
    shutil.copytree(src, dst)
    mutate(dst)
    return dst


def main():
    tb = copy("root_tb")
    r = subprocess.run([sys.executable, "-B", "tmp/phase16-round34/o/r34_test_builder.py"], cwd=tb, capture_output=True, text=True, env=ENV, check=False)  # nosec B603
    print(f"(1) builder test against the cut builder: exit {r.returncode}")
    for ln in r.stdout.splitlines():
        if ln.startswith(("T1", "T2", "T5", "T6", "PASS", "FAIL")):
            print("    " + ln[:200])
    b = copy("root10")
    out = b / "tmp/phase16-round34/orch/r34_spec_mut.txt"
    r = subprocess.run([sys.executable, "-B", BUILDER, "tmp/phase16-round34/orch/r34_spec_src.txt", str(out), *FILES], cwd=b, capture_output=True, text=True, env=ENV, check=False)  # nosec B603
    kept = (HERE / "root10/tmp/phase16-round34/orch/r34_spec.txt").read_bytes()
    got = out.read_bytes() if out.exists() else b""
    print(f"(2) round 34's spec by the cut builder: exit {r.returncode}; equals the kept spec: {got == kept} ({len(got)} vs {len(kept)} bytes)")
    if got != kept and got:
        la, lb = kept.split(b"\n"), got.split(b"\n")
        first = next((i + 1 for i, (x, y) in enumerate(zip(la, lb)) if x != y), min(len(la), len(lb)) + 1)
        print(f"    first differing line {first}")


if __name__ == "__main__":
    main()
