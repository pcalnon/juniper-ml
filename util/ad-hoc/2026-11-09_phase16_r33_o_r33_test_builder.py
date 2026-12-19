# Archived 2026-11-09: Phase 16 review, round 33, The orchestrator of round 33 (its report and lane archives with their excludes, the excluded files compared by blob and by bytes, the G5 fixes with their reverse check, the primaries' reflogs and pull-actor probes, the open PRs' paths and #2360's conflicts with main, its tools moved one round on, its fork's re-derivation of round 33's findings, its citation sweep, its building of the round-33 pass and banner, and the gate script's hand archive) (lane 'o').
# Its own probe, copied from the lane's scratch path 'r33_test_builder.py'; content unchanged below this header.
# Paths and ports inside are the lane's own. Archived by util/ad-hoc/2026-10-24_archive_phase16_lane_probes.py.
"""Test round 33's spec builder before use (the round-33 reports-in handoff's step 3), against round 32's, 31's, 25's
and 22's. Round 32's test moved one round on: T1 rebuilds round 32's spec, T2 round 31's, and T2b keeps round 25's
spec, because it is the only spec with a ``max end`` window (none of rounds 26 to 32 printed one); T5 compares against
round 32's builder.

- T1, regression: run on round 32's own source spec (``tmp/phase16-round32/orch/r32_spec_src.txt``) with its 9 files
  as they were at ``1067347f`` (extracted to ``tmp/phase16-round33/orch/tree_1067/``), it must write round 32's spec
  byte for byte, and every window's stop it prints must be the one round 32's own build printed
  (``tmp/phase16-round32/orch/r32_build_stdout.txt``), through the builder's own ``main()``.
- T2, regression: run on round 31's source spec with its 10 files at ``36f40700`` (round 32's
  ``tmp/phase16-round32/orch/tree_36f4/``), it must write round 31's spec byte for byte, every stop the one round
  31's build printed (``tmp/phase16-round31/orch/r31_build_stdout.txt``).
- T2b, regression: run on round 25's source spec with its 8 files at ``c356c26c`` (round 26's
  ``tmp/phase16-round26/orch/tree_c356/``), it must write round 25's spec byte for byte, its one ``max end`` window's
  stop labelled ``stop: max end``.
- T3 and T4, round 23's ``>`` cases (Lane 16P-R23A's NIT 5): a short line followed by one beginning ``>=0.6.0`` must
  stop growing there ("paragraph end"), and a wrap that would begin a continuation line with ``>=0.6.0`` must be
  retried narrower. Round 22's builder, the control, must fail both, each for its own reason: in T3 it must grow
  through the ``>=0.6.0`` line to the end of the lines with stop ``next block`` (Lane 16P-R25A's NIT 2), and in T4 it
  must begin a continuation line with ``>``. T3's lines print the values observed, a raise as ``raised`` (Lane
  16P-R26A's NIT 7).
- T5: the builder's code, its module docstring dropped, parses to the same tree as round 32's, so the copy changed no
  behaviour.
Run from the juniper-ml worktree root, its output kept in a file before the first build (Lane 16P-R28A's NIT 6):
    python3 tmp/phase16-round33/o/r33_test_builder.py > tmp/phase16-round33/orch/r33_test_builder_stdout.txt
"""

import ast
import contextlib
import importlib.util
import io
import subprocess  # nosec B404 - runs the builder with fixed argv
import sys
from pathlib import Path

R22 = Path("tmp/phase16-round22")
R25 = Path("tmp/phase16-round25")
R26 = Path("tmp/phase16-round26")
R31 = Path("tmp/phase16-round31")
R32 = Path("tmp/phase16-round32")
BUILDER = "tmp/phase16-round33/o/r33_spec_build.py"
D = "prompts/thread-handoff_automated-prompts"
COMMON = {
    "LEDGER": "notes/JUNIPER_2026-08-09_JUNIPER-CANOPY_E2E-VALIDATION-EVIDENCE.md",
    "H_1025": f"{D}/HANDOFF_2026-10-25_canopy-phase16-linux-host-checks-recorded-items-35-37-next.md",
    "H_PARENT": f"{D}/HANDOFF_2026-10-03_canopy-consolidated.md",
    "PR_DRAFT": "reports/e2e-canopy-2026-09-02/drafts/phase16_pr_body_draft.md",
    "ARCHIVE_RUNS": "reports/e2e-canopy-2026-09-02/phase16-port/probe_archive_runs.md",
}
FILES25 = dict(
    COMMON,
    H_R23RP=f"{D}/HANDOFF_2026-11-01_canopy-phase16-round23-reports-in-pass-next.md",
    H_1103=f"{D}/HANDOFF_2026-11-03_canopy-phase16-round23-sources-written-build-next.md",
    H_R24RP=f"{D}/HANDOFF_2026-11-03_canopy-phase16-round24-reports-in-pass-next.md",
)
FILES26 = dict(
    COMMON,
    H_R24F=f"{D}/HANDOFF_2026-11-03_canopy-phase16-round24-frozen-round25-next.md",
    H_R24RP=f"{D}/HANDOFF_2026-11-03_canopy-phase16-round24-reports-in-pass-next.md",
    H_R25RP=f"{D}/HANDOFF_2026-11-04_canopy-phase16-round25-reports-in-pass-next.md",
)
FILES27 = dict(
    COMMON,
    H_R25RP=f"{D}/HANDOFF_2026-11-04_canopy-phase16-round25-reports-in-pass-next.md",
    H_R25F=f"{D}/HANDOFF_2026-11-04_canopy-phase16-round25-frozen-round26-next.md",
    H_R26RP=f"{D}/HANDOFF_2026-11-04_canopy-phase16-round26-reports-in-pass-next.md",
)
FILES28 = dict(
    FILES27,
    H_R27RP=f"{D}/HANDOFF_2026-11-04_canopy-phase16-round27-reports-in-pass-next.md",
)
FILES29 = dict(
    COMMON,
    H_R25F=f"{D}/HANDOFF_2026-11-04_canopy-phase16-round25-frozen-round26-next.md",
    H_R27RP=f"{D}/HANDOFF_2026-11-04_canopy-phase16-round27-reports-in-pass-next.md",
    H_R28RP=f"{D}/HANDOFF_2026-11-06_canopy-phase16-round28-reports-in-pass-next.md",
)
# Round 30's seven: the four common files but the parent, and three handoffs.
FILES30 = dict(
    {c: p for c, p in COMMON.items() if c != "H_PARENT"},
    H_R25F=f"{D}/HANDOFF_2026-11-04_canopy-phase16-round25-frozen-round26-next.md",
    H_R28RP=f"{D}/HANDOFF_2026-11-06_canopy-phase16-round28-reports-in-pass-next.md",
    H_R29RP=f"{D}/HANDOFF_2026-11-06_canopy-phase16-round29-reports-in-pass-next.md",
)
# Round 31's ten: the five common files, and five handoffs.
FILES31 = dict(
    COMMON,
    H_R25F=f"{D}/HANDOFF_2026-11-04_canopy-phase16-round25-frozen-round26-next.md",
    H_R28RP=f"{D}/HANDOFF_2026-11-06_canopy-phase16-round28-reports-in-pass-next.md",
    H_R29RP=f"{D}/HANDOFF_2026-11-06_canopy-phase16-round29-reports-in-pass-next.md",
    H_R29F=f"{D}/HANDOFF_2026-11-07_canopy-phase16-round29-frozen-round30-next.md",
    H_R30RP=f"{D}/HANDOFF_2026-11-07_canopy-phase16-round30-reports-in-pass-next.md",
)
# Round 32's nine: the five common files, and four handoffs.
FILES32 = dict(
    COMMON,
    H_R25F=f"{D}/HANDOFF_2026-11-04_canopy-phase16-round25-frozen-round26-next.md",
    H_R28RP=f"{D}/HANDOFF_2026-11-06_canopy-phase16-round28-reports-in-pass-next.md",
    H_R30F=f"{D}/HANDOFF_2026-11-08_canopy-phase16-round30-frozen-round31-next.md",
    H_R31RP=f"{D}/HANDOFF_2026-11-08_canopy-phase16-round31-reports-in-pass-next.md",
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


def stops_of(text):
    return [ln.split("stop: ", 1)[1] for ln in text.splitlines() if "stop: " in ln]


def code_tree(path):
    mod = ast.parse(Path(path).read_text(encoding="utf-8"))
    mod.body = mod.body[1:]  # the module docstring
    return ast.dump(mod)


def regression(tag, rnd, src_dir, tree, files, scratch):
    same, r = rebuild(src_dir / f"orch/r{rnd}_spec_src.txt", src_dir / f"orch/r{rnd}_spec.txt", tree, files, scratch / f"r33_test_{tag.lower()}_spec.txt")
    want = stops_of((src_dir / f"orch/r{rnd}_build_stdout.txt").read_text(encoding="utf-8"))
    got = stops_of(r.stdout)
    stops = bool(want) and got == want
    print(f"{tag} round {rnd}'s spec rebuilt byte for byte: {same} (exit {r.returncode}, {len(files)} files); its {len(got)} stops are round {rnd}'s build's {len(want)}: {stops}")
    for ln in r.stdout.splitlines():
        if "WARNING" in ln or "max end" in ln:
            print(f"   | {ln}")
    return (not same) + (not stops)


def main():
    new = load(BUILDER, "b33")
    old = load(R22 / "o/r22_spec_build.py", "b22")
    scratch = Path("tmp/phase16-round33/orch")
    fails = 0

    # T1 and T2
    fails += regression("T1", 32, R32, scratch / "tree_1067", FILES32, scratch)
    fails += regression("T2", 31, R31, R32 / "orch/tree_36f4", FILES31, scratch)

    # T2b
    same, r = rebuild(R25 / "orch/r25_spec_src.txt", R25 / "orch/r25_spec.txt", R26 / "orch/tree_c356", FILES25, scratch / "r33_test_t2b_spec.txt")
    label = [ln for ln in r.stdout.splitlines() if "max end" in ln]
    labelled = len(label) == 1 and all(ln.endswith("stop: max end") for ln in label)
    print(f"T2b round 25's spec rebuilt byte for byte: {same} (exit {r.returncode}, {len(FILES25)} files); its maxend window says 'stop: max end': {labelled}")
    fails += not same
    fails += not labelled

    # T3
    syn = ["  a short line", "  >=0.6.0 floors it", "  more text after the opener"]
    for name, mod in (("round 33", new), ("round 22", old)):
        mod.STOPS.clear()
        end, _out, _p = quiet_grow(mod, syn, 1, 1, "  ", "  ", 60, [], len(syn))
        stop = mod.STOPS[-1] if mod.STOPS else "(raised)"
        ok = end == 1 and stop == "paragraph end"
        grew = "raised" if end is None else f"grew to {end}"
        print(f"T3 {name}: next line '>=0.6.0 floors it': {grew}, stop {stop!r}: {'stops' if ok else 'does not stop'}")
        # Lane 16P-R25A's NIT 2: the control must fail for the reason it failed in round 24, growing through the
        # ">=0.6.0" line to the end of the lines with stop "next block", not for any other; Lane 16P-R26A's NIT 7: the
        # line prints what was observed.
        control = end == len(syn) and stop == "next block"
        if name == "round 22":
            print(f"   control fails as round 24 recorded (grow to {len(syn)}, stop 'next block'): {control} (observed: {grew}, stop {stop!r})")
        fails += (not ok) if name == "round 33" else (ok or not control)

    # T4
    one = ["  aaaa bbbb cccc dddd eeee >=0.6.0 gggg"]
    for name, mod in (("round 33", new), ("round 22", old)):
        mod.STOPS.clear()
        _end, out, _p = quiet_grow(mod, one, 1, 1, "  ", "  ", 30, [], len(one))
        bad = bool([ln for ln in out[1:] if ln[2:].startswith(">")])
        print(f"T4 {name}: wrapped at most 30 as {out!r}: a continuation line begins with '>': {bad}")
        fails += (bad or len(out) < 2) if name == "round 33" else not bad

    # T5
    equal = code_tree(BUILDER) == code_tree(R32 / "o/r32_spec_build.py")
    print(f"T5 round 33's builder's code equals round 32's but for its docstring and comments: {equal}")
    fails += not equal

    print(f"{'PASS' if not fails else 'FAIL'}: {fails} failure(s)")
    return 1 if fails else 0


if __name__ == "__main__":
    sys.exit(main())
