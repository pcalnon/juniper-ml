# Archived 2026-11-03: Phase 16 review, round 24, The orchestrator of round 24 (its round-24 common brief, its report and lane archives with their excludes, its re-derivation of round 24's findings, of the primaries' reflogs, the open PRs' paths and #2360's conflicts with main, its word diff of the spec's blocks, its width gate and compile check, and its building of the round-24 pass with its builder's attribution put back) (lane 'o').
# Its own probe, copied from the lane's scratch path 'r24_test_builder.py'; content unchanged below this header.
# Paths and ports inside are the lane's own. Archived by util/ad-hoc/2026-10-24_archive_phase16_lane_probes.py.
"""Test round 24's spec builder before use (the round-24 handoff's step 2), against round 23's and round 22's:

- T1, regression: run on round 23's own source spec (``tmp/phase16-round23/orch/r23_spec_src.txt``) with its 7 files
  as they were at ``7be65215`` (extracted to ``tmp/phase16-round24/orch/tree_7be6/``), it must write round 23's spec
  byte for byte, and its stdout must give both ``max end`` windows' stops as ``stop: max end``, through the builder's
  own ``main()``.
- T2, regression: run on round 22's source spec with its 12 files at ``1b79662c``
  (``tmp/phase16-round22/orch/tree_1b79/``), it must write round 22's spec byte for byte.
- T3 and T4, round 23's ``>`` cases (Lane 16P-R23A's NIT 5): a short line followed by one beginning ``>=0.6.0`` must
  stop growing there ("paragraph end"), and a wrap that would begin a continuation line with ``>=0.6.0`` must be
  retried narrower. Round 22's builder, the control, must fail both, and that is now asserted too (Lane 16P-R24A's
  NIT 6: round 23's test printed the control's result without asserting it).
- T5, Lane 16P-R24A's NIT 2: the builder's code, its module docstring dropped, parses to the same tree as round 23's,
  so the attribution moved in its comment changed no behaviour.
Run from the juniper-ml worktree root:
    python3 tmp/phase16-round24/o/r24_test_builder.py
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
BUILDER = "tmp/phase16-round24/o/r24_spec_build.py"
D = "prompts/thread-handoff_automated-prompts"
COMMON = {
    "LEDGER": "notes/JUNIPER_2026-08-09_JUNIPER-CANOPY_E2E-VALIDATION-EVIDENCE.md",
    "H_1025": f"{D}/HANDOFF_2026-10-25_canopy-phase16-linux-host-checks-recorded-items-35-37-next.md",
    "H_PARENT": f"{D}/HANDOFF_2026-10-03_canopy-consolidated.md",
    "PR_DRAFT": "reports/e2e-canopy-2026-09-02/drafts/phase16_pr_body_draft.md",
    "ARCHIVE_RUNS": "reports/e2e-canopy-2026-09-02/phase16-port/probe_archive_runs.md",
}
FILES23 = dict(COMMON, H_R21P=f"{D}/HANDOFF_2026-10-30_canopy-phase16-round21-reports-in-pass-next.md", H_R22P=f"{D}/HANDOFF_2026-11-01_canopy-phase16-round22-reports-in-pass-next.md")
FILES22 = dict(
    COMMON,
    H_R13F=f"{D}/HANDOFF_2026-10-28_canopy-phase16-round13-frozen-round14-next.md",
    H_R14F=f"{D}/HANDOFF_2026-10-28_canopy-phase16-round14-frozen-round15-next.md",
    H_R15F=f"{D}/HANDOFF_2026-10-28_canopy-phase16-round15-frozen-round16-next.md",
    H_R18F=f"{D}/HANDOFF_2026-10-29_canopy-phase16-round18-frozen-round19-next.md",
    H_R19F=f"{D}/HANDOFF_2026-10-29_canopy-phase16-round19-frozen-round20-next.md",
    H_R16F=f"{D}/HANDOFF_2026-10-29_canopy-phase16-round16-frozen-round17-next.md",
    H_R21P=f"{D}/HANDOFF_2026-10-30_canopy-phase16-round21-reports-in-pass-next.md",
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


def code_tree(path):
    mod = ast.parse(Path(path).read_text(encoding="utf-8"))
    mod.body = mod.body[1:]  # the module docstring
    return ast.dump(mod)


def main():
    new = load(BUILDER, "b24")
    old = load(R22 / "o/r22_spec_build.py", "b22")
    scratch = Path("tmp/phase16-round24/orch")
    fails = 0

    # T1
    same, r = rebuild(R23 / "orch/r23_spec_src.txt", R23 / "orch/r23_spec.txt", scratch / "tree_7be6", FILES23, scratch / "r24_test_t1_spec.txt")
    label = [ln for ln in r.stdout.splitlines() if "max end" in ln]
    labelled = len(label) == 2 and all(ln.endswith("stop: max end") for ln in label)
    print(f"T1 round 23's spec rebuilt byte for byte: {same} (exit {r.returncode}, {len(FILES23)} files); both maxend windows say 'stop: max end': {labelled}")
    for ln in r.stdout.splitlines():
        if "WARNING" in ln or "max end" in ln:
            print(f"   | {ln}")
    fails += not same
    fails += not labelled

    # T2
    same, r = rebuild(R22 / "orch/r22_spec_src.txt", R22 / "orch/r22_spec.txt", R22 / "orch/tree_1b79", FILES22, scratch / "r24_test_t2_spec.txt")
    print(f"T2 round 22's spec rebuilt byte for byte: {same} (exit {r.returncode}, {len(FILES22)} files)")
    fails += not same

    # T3
    syn = ["  a short line", "  >=0.6.0 floors it", "  more text after the opener"]
    for name, mod in (("round 24", new), ("round 22", old)):
        mod.STOPS.clear()
        end, _out, _p = quiet_grow(mod, syn, 1, 1, "  ", "  ", 60, [], len(syn))
        stop = mod.STOPS[-1] if mod.STOPS else "(raised)"
        ok = end == 1 and stop == "paragraph end"
        print(f"T3 {name}: next line '>=0.6.0 floors it': grew to {end}, stop {stop!r}: {'stops' if ok else 'GROWS'}")
        fails += (not ok) if name == "round 24" else ok

    # T4
    one = ["  aaaa bbbb cccc dddd eeee >=0.6.0 gggg"]
    for name, mod in (("round 24", new), ("round 22", old)):
        mod.STOPS.clear()
        _end, out, _p = quiet_grow(mod, one, 1, 1, "  ", "  ", 30, [], len(one))
        bad = bool([ln for ln in out[1:] if ln[2:].startswith(">")])
        print(f"T4 {name}: wrapped at most 30 as {out!r}: a continuation line begins with '>': {bad}")
        fails += (bad or len(out) < 2) if name == "round 24" else not bad

    # T5
    equal = code_tree(BUILDER) == code_tree(R23 / "o/r23_spec_build.py")
    print(f"T5 round 24's builder's code equals round 23's but for its docstring and comments: {equal}")
    fails += not equal

    print(f"{'PASS' if not fails else 'FAIL'}: {fails} failure(s)")
    return 1 if fails else 0


if __name__ == "__main__":
    sys.exit(main())
