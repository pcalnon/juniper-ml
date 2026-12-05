# Archived 2026-11-03: Phase 16 review, round 23, The orchestrator of round 23 (its round-23 common brief, its report and lane archives with their excludes, its re-derivation of round 23's findings, of the open PRs' paths and of #2360's conflicts with main, its word diff of the spec's blocks, its width gate and compile check, and its building of the round-23 pass with any > opening a block quote) (lane 'o').
# Its own probe, copied from the lane's scratch path 'r23_test_builder.py'; content unchanged below this header.
# Paths and ports inside are the lane's own. Archived by util/ad-hoc/2026-10-24_archive_phase16_lane_probes.py.
"""Test round 23's spec builder before use (the round-23 handoff's step 2), against round 22's:

- T1, regression: run on round 22's own source spec (``tmp/phase16-round22/orch/r22_spec_src.txt``) with its 12 files
  as they were at ``1b79662c`` (extracted to ``tmp/phase16-round22/orch/tree_1b79/``), it must write round 22's spec
  byte for byte.
- T2, regression and Lane 16P-R23A's MINOR 4: run on round 21's source spec with its 13 files at ``5c27a3a6``
  (``tmp/phase16-round22/orch/tree_5c27/``), it must write round 21's spec byte for byte, and its stdout must give
  the ``maxend`` window's stop as ``stop: max end``: the label is asserted in the builder's own stdout, through its
  ``main()``, never by passing it to ``grow()`` as round 22's T4 did, which could not fail.
- T3, Lane 16P-R23A's NIT 5: a short paragraph line followed by a line beginning ``>=0.6.0`` must stop growing there
  ("paragraph end"); round 22's builder grows into it.
- T4, Lane 16P-R23A's NIT 5: a wrap that would begin a continuation line with ``>=0.6.0`` must be retried narrower,
  so that no continuation line begins with ``>``; round 22's builder keeps the first wrap.
Run from the juniper-ml worktree root:
    python3 tmp/phase16-round23/o/r23_test_builder.py
"""

import contextlib
import importlib.util
import io
import subprocess  # nosec B404 - runs the builder with fixed argv
import sys
from pathlib import Path

R21 = Path("tmp/phase16-round21")
R22 = Path("tmp/phase16-round22")
BUILDER = "tmp/phase16-round23/o/r23_spec_build.py"
D = "prompts/thread-handoff_automated-prompts"
COMMON = {
    "LEDGER": "notes/JUNIPER_2026-08-09_JUNIPER-CANOPY_E2E-VALIDATION-EVIDENCE.md",
    "H_1025": f"{D}/HANDOFF_2026-10-25_canopy-phase16-linux-host-checks-recorded-items-35-37-next.md",
    "H_PARENT": f"{D}/HANDOFF_2026-10-03_canopy-consolidated.md",
    "PR_DRAFT": "reports/e2e-canopy-2026-09-02/drafts/phase16_pr_body_draft.md",
    "ARCHIVE_RUNS": "reports/e2e-canopy-2026-09-02/phase16-port/probe_archive_runs.md",
    "H_R13F": f"{D}/HANDOFF_2026-10-28_canopy-phase16-round13-frozen-round14-next.md",
    "H_R14F": f"{D}/HANDOFF_2026-10-28_canopy-phase16-round14-frozen-round15-next.md",
    "H_R15F": f"{D}/HANDOFF_2026-10-28_canopy-phase16-round15-frozen-round16-next.md",
    "H_R18F": f"{D}/HANDOFF_2026-10-29_canopy-phase16-round18-frozen-round19-next.md",
    "H_R19F": f"{D}/HANDOFF_2026-10-29_canopy-phase16-round19-frozen-round20-next.md",
}
FILES22 = dict(COMMON, H_R16F=f"{D}/HANDOFF_2026-10-29_canopy-phase16-round16-frozen-round17-next.md", H_R21P=f"{D}/HANDOFF_2026-10-30_canopy-phase16-round21-reports-in-pass-next.md")
FILES21 = dict(
    COMMON,
    H_R12F=f"{D}/HANDOFF_2026-10-27_canopy-phase16-round12-frozen-round13-next.md",
    H_R12P=f"{D}/HANDOFF_2026-10-27_canopy-phase16-round12-reports-in-pass-next.md",
    H_R20P=f"{D}/HANDOFF_2026-10-30_canopy-phase16-round20-reports-in-pass-next.md",
)


def load(path, name):
    spec = importlib.util.spec_from_file_location(name, path)
    mod = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(mod)
    return mod


def quiet_grow(mod, *args):
    buf = io.StringIO()
    with contextlib.redirect_stdout(buf):
        try:
            end, out = mod.grow(*args)
        except SystemExit as exc:
            return None, [str(exc)], buf.getvalue()
    return end, out, buf.getvalue()


def rebuild(src, want, tree, files, out):
    argv = [sys.executable, BUILDER, str(src), str(out)] + [f"{c}={tree / p}" for c, p in files.items()]
    r = subprocess.run(argv, capture_output=True, text=True, check=False)  # nosec B603 - fixed argv
    same = r.returncode == 0 and out.read_bytes() == Path(want).read_bytes()
    return same, r


def main():
    new = load(BUILDER, "b23")
    old = load(R22 / "o/r22_spec_build.py", "b22")
    scratch = Path("tmp/phase16-round23/orch")
    fails = 0

    # T1
    same, r = rebuild(R22 / "orch/r22_spec_src.txt", R22 / "orch/r22_spec.txt", R22 / "orch/tree_1b79", FILES22, scratch / "r23_test_t1_spec.txt")
    print(f"T1 round 22's spec rebuilt byte for byte: {same} (exit {r.returncode}, {len(FILES22)} files)")
    for ln in r.stdout.splitlines():
        if "WARNING" in ln or "max end" in ln:
            print(f"   | {ln}")
    fails += not same

    # T2
    same, r = rebuild(R21 / "orch/r21_spec_src.txt", R21 / "orch/r21_spec.txt", R22 / "orch/tree_5c27", FILES21, scratch / "r23_test_t2_spec.txt")
    label = [ln for ln in r.stdout.splitlines() if ln.startswith("LEDGER") and "GROW 15707-15712" in ln]
    labelled = len(label) == 1 and label[0].endswith("stop: max end")
    print(f"T2 round 21's spec rebuilt byte for byte: {same} (exit {r.returncode}); its maxend window's stdout line says 'stop: max end': {labelled}")
    for ln in label:
        print(f"   | {ln}")
    fails += not same
    fails += not labelled

    # T3
    syn = ["  a short line", "  >=0.6.0 floors it", "  more text after the opener"]
    for name, mod in (("round 23", new), ("round 22", old)):
        mod.STOPS.clear()
        end, _out, _p = quiet_grow(mod, syn, 1, 1, "  ", "  ", 60, [], len(syn))
        stop = mod.STOPS[-1] if mod.STOPS else "(raised)"
        ok = end == 1 and stop == "paragraph end"
        print(f"T3 {name}: next line '>=0.6.0 floors it': grew to {end}, stop {stop!r}: {'stops' if ok else 'GROWS'}")
        if name == "round 23":
            fails += not ok

    # T4
    one = ["  aaaa bbbb cccc dddd eeee >=0.6.0 gggg"]
    for name, mod in (("round 23", new), ("round 22", old)):
        mod.STOPS.clear()
        _end, out, _p = quiet_grow(mod, one, 1, 1, "  ", "  ", 30, [], len(one))
        bad = [ln for ln in out[1:] if ln[2:].startswith(">")]
        print(f"T4 {name}: wrapped at most 30 as {out!r}: a continuation line begins with '>': {bool(bad)}")
        if name == "round 23":
            fails += bool(bad) or len(out) < 2

    print(f"{'PASS' if not fails else 'FAIL'}: {fails} failure(s)")
    return 1 if fails else 0


if __name__ == "__main__":
    sys.exit(main())
