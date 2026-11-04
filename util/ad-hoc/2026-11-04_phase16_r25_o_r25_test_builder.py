# Archived 2026-11-04: Phase 16 review, round 25, The orchestrator of round 25 (its round-25 common brief, its report and lane archives with their excludes, its re-derivation of round 25's findings, of the owner's answers in other sessions, of the primaries' reflogs, the open PRs' paths and #2360's conflicts with main, its word diff of the spec's blocks, its width gate and compile check, and its building of the round-25 pass) (lane 'o').
# Its own probe, copied from the lane's scratch path 'r25_test_builder.py'; content unchanged below this header.
# Paths and ports inside are the lane's own. Archived by util/ad-hoc/2026-10-24_archive_phase16_lane_probes.py.
"""Test round 25's spec builder before use (the round-25 handoff's step 2), against round 24's, 23's and 22's:

- T1, regression: run on round 24's own source spec (``tmp/phase16-round24/orch/r24_spec_src.txt``) with its 8 files
  as they were at ``da8a682d`` (extracted to ``tmp/phase16-round25/orch/tree_da8a/``), it must write round 24's spec
  byte for byte, and its stdout must give its one ``max end`` window's stop as ``stop: max end``, through the
  builder's own ``main()``.
- T2, regression: run on round 23's source spec with its 7 files at ``7be65215`` (round 24's
  ``tmp/phase16-round24/orch/tree_7be6/``), it must write round 23's spec byte for byte, both its ``max end`` stops
  so labelled.
- T3 and T4, round 23's ``>`` cases (Lane 16P-R23A's NIT 5): a short line followed by one beginning ``>=0.6.0`` must
  stop growing there ("paragraph end"), and a wrap that would begin a continuation line with ``>=0.6.0`` must be
  retried narrower. Round 22's builder, the control, must fail both, each for its own reason: in T3 it must grow
  through the ``>=0.6.0`` line to the end of the lines with stop ``next block`` (Lane 16P-R25A's NIT 2: round 24's
  T3 counted any failure of the control), and in T4 it must begin a continuation line with ``>``.
- T5: the builder's code, its module docstring dropped, parses to the same tree as round 24's, so the copy changed no
  behaviour (its usage line names it).
Run from the juniper-ml worktree root:
    python3 tmp/phase16-round25/o/r25_test_builder.py
"""

import ast
import contextlib
import importlib.util
import io
import subprocess  # nosec B404 - runs the builder with fixed argv
import sys
from pathlib import Path

R22 = Path("tmp/phase16-round22")
R23 = Path("tmp/phase16-round23")
R24 = Path("tmp/phase16-round24")
BUILDER = "tmp/phase16-round25/o/r25_spec_build.py"
D = "prompts/thread-handoff_automated-prompts"
COMMON = {
    "LEDGER": "notes/JUNIPER_2026-08-09_JUNIPER-CANOPY_E2E-VALIDATION-EVIDENCE.md",
    "H_1025": f"{D}/HANDOFF_2026-10-25_canopy-phase16-linux-host-checks-recorded-items-35-37-next.md",
    "H_PARENT": f"{D}/HANDOFF_2026-10-03_canopy-consolidated.md",
    "PR_DRAFT": "reports/e2e-canopy-2026-09-02/drafts/phase16_pr_body_draft.md",
    "ARCHIVE_RUNS": "reports/e2e-canopy-2026-09-02/phase16-port/probe_archive_runs.md",
}
FILES24 = dict(
    COMMON,
    H_R21P=f"{D}/HANDOFF_2026-10-30_canopy-phase16-round21-reports-in-pass-next.md",
    H_R23RP=f"{D}/HANDOFF_2026-11-01_canopy-phase16-round23-reports-in-pass-next.md",
    H_1103=f"{D}/HANDOFF_2026-11-03_canopy-phase16-round23-sources-written-build-next.md",
)
FILES23 = dict(COMMON, H_R21P=f"{D}/HANDOFF_2026-10-30_canopy-phase16-round21-reports-in-pass-next.md", H_R22P=f"{D}/HANDOFF_2026-11-01_canopy-phase16-round22-reports-in-pass-next.md")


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


def code_tree(path):
    mod = ast.parse(Path(path).read_text(encoding="utf-8"))
    mod.body = mod.body[1:]  # the module docstring
    return ast.dump(mod)


def main():
    new = load(BUILDER, "b25")
    old = load(R22 / "o/r22_spec_build.py", "b22")
    scratch = Path("tmp/phase16-round25/orch")
    fails = 0

    # T1
    same, r = rebuild(R24 / "orch/r24_spec_src.txt", R24 / "orch/r24_spec.txt", scratch / "tree_da8a", FILES24, scratch / "r25_test_t1_spec.txt")
    label = [ln for ln in r.stdout.splitlines() if "max end" in ln]
    labelled = len(label) == 1 and all(ln.endswith("stop: max end") for ln in label)
    print(f"T1 round 24's spec rebuilt byte for byte: {same} (exit {r.returncode}, {len(FILES24)} files); its maxend window says 'stop: max end': {labelled}")
    for ln in r.stdout.splitlines():
        if "WARNING" in ln or "max end" in ln:
            print(f"   | {ln}")
    fails += not same
    fails += not labelled

    # T2
    same, r = rebuild(R23 / "orch/r23_spec_src.txt", R23 / "orch/r23_spec.txt", R24 / "orch/tree_7be6", FILES23, scratch / "r25_test_t2_spec.txt")
    label = [ln for ln in r.stdout.splitlines() if "max end" in ln]
    labelled = len(label) == 2 and all(ln.endswith("stop: max end") for ln in label)
    print(f"T2 round 23's spec rebuilt byte for byte: {same} (exit {r.returncode}, {len(FILES23)} files); both maxend windows say 'stop: max end': {labelled}")
    fails += not same
    fails += not labelled

    # T3
    syn = ["  a short line", "  >=0.6.0 floors it", "  more text after the opener"]
    for name, mod in (("round 25", new), ("round 22", old)):
        mod.STOPS.clear()
        end, _out, _p = quiet_grow(mod, syn, 1, 1, "  ", "  ", 60, [], len(syn))
        stop = mod.STOPS[-1] if mod.STOPS else "(raised)"
        ok = end == 1 and stop == "paragraph end"
        print(f"T3 {name}: next line '>=0.6.0 floors it': grew to {end}, stop {stop!r}: {'stops' if ok else 'GROWS'}")
        # Lane 16P-R25A's NIT 2: the control must fail for the reason it failed in round 24, growing through the
        # ">=0.6.0" line to the end of the lines with stop "next block", not for any other.
        control = end == len(syn) and stop == "next block"
        if name == "round 22":
            print(f"   control fails as round 24 recorded (grew to {len(syn)}, stop 'next block'): {control}")
        fails += (not ok) if name == "round 25" else (ok or not control)

    # T4
    one = ["  aaaa bbbb cccc dddd eeee >=0.6.0 gggg"]
    for name, mod in (("round 25", new), ("round 22", old)):
        mod.STOPS.clear()
        _end, out, _p = quiet_grow(mod, one, 1, 1, "  ", "  ", 30, [], len(one))
        bad = bool([ln for ln in out[1:] if ln[2:].startswith(">")])
        print(f"T4 {name}: wrapped at most 30 as {out!r}: a continuation line begins with '>': {bad}")
        fails += (bad or len(out) < 2) if name == "round 25" else not bad

    # T5
    equal = code_tree(BUILDER) == code_tree(R24 / "o/r24_spec_build.py")
    print(f"T5 round 25's builder's code equals round 24's but for its docstring and comments: {equal}")
    fails += not equal

    print(f"{'PASS' if not fails else 'FAIL'}: {fails} failure(s)")
    return 1 if fails else 0


if __name__ == "__main__":
    sys.exit(main())
