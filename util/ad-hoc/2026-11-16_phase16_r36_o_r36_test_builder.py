# Archived 2026-11-16: Phase 16 review, round 36, The orchestrators of round 36 (the pre-launch pass, its fork's helpers, builder, banner and gate script, and the briefs' fork's builders and checks; the archive of the reports and probes, their excludes compared by blob and by bytes, the CodeQL and G5 fixes; the pass's tools moved one round on by its tools fork, the copied tools' dead paths repointed, its drafting fork's re-derivation and sweep, and the pass's build and banners) (lane 'o').
# Its own probe, copied from the lane's scratch path 'r36_test_builder.py'; content unchanged below this header.
# Paths and ports inside are the lane's own. Archived by util/ad-hoc/2026-10-24_archive_phase16_lane_probes.py.
"""Test round 36's spec builder before use (the round-36 reports-in handoff's step 3), against round 35's, 34's,
25's and 22's. Round 35's test moved one round on: T1 rebuilds round 35's spec, T2 round 34's, and T2b keeps round
25's spec, whose one window stopped by its maximum end line must be labelled ``stop: max end``. Round 35's spec,
which T1 rebuilds, has such a window too, h1025's ``:330`` at ``9645cbbc`` (round 35's build printed it), the first
round pass's since round 25's: none of rounds 26 to 34 printed one, nor round 35's or round 36's pre-launch pass,
while round 34's pre-launch pass printed one, for h1025's ``:41-42`` at ``4963cb52``. T5 compares against round
35's builder; and T6, round 34's, tests the column-0 ``#`` rule.

- T1, regression: run on round 35's own source spec (``tmp/phase16-round35/orch/r35_spec_src.txt``) with its 6 files
  as they were at ``9645cbbc`` (extracted to ``tmp/phase16-round36/orch/tree_9645/`` by round 36's pre-launch pass),
  it must write round 35's spec byte for byte, and every window's stop it prints must be the one round 35's own
  build printed (``tmp/phase16-round35/orch/r35_build_stdout.txt``), through the builder's own ``main()``.
- T2, regression: run on round 34's source spec with its 8 files at ``1e5ac104`` (round 35's
  ``tmp/phase16-round35/orch/tree_1e5a/``), it must write round 34's spec byte for byte, every stop the one round
  34's build printed (``tmp/phase16-round34/orch/r34_build_stdout.txt``).
- T2b, regression: run on round 25's source spec with its 8 files at ``c356c26c`` (round 26's
  ``tmp/phase16-round26/orch/tree_c356/``), it must write round 25's spec byte for byte, its one ``max end`` window's
  stop labelled ``stop: max end``.
- T3 and T4, round 23's ``>`` cases (Lane 16P-R23A's NIT 5): a short line followed by one beginning ``>=0.6.0`` must
  stop growing there ("paragraph end"), and a wrap that would begin a continuation line with ``>=0.6.0`` must be
  retried narrower. Round 22's builder, the control, must fail both, each for its own reason: in T3 it must grow
  through the ``>=0.6.0`` line to the end of the lines with stop ``next block`` (Lane 16P-R25A's NIT 2), and in T4 it
  must begin a continuation line with ``>``. T3's lines print the values observed, a raise as ``raised`` (Lane
  16P-R26A's NIT 7).
- T5: the builder's code, its module docstring dropped, parses to the same tree as round 35's, so the copy changed no
  behaviour.
- T6, the column-0 ``#`` rule (Lane 16P-R34A's calls: round 34's pre-launch pass's two narrower retries came from
  it, and no test covered it before round 34's): a window at column 0 whose wrap would begin a continuation line
  with ``#2360's`` must be retried narrower, so that none begins with ``#``; the same text two spaces in must keep
  that line, ``#2360's`` opening no heading there; and the control, the builder with the rule's clause cut from
  ``opens()``, must begin a column-0 continuation line with ``#``.
Run from the juniper-ml worktree root, its output kept in a file before the first build (Lane 16P-R28A's NIT 6):
    python3 tmp/phase16-round36/o/r36_test_builder.py > tmp/phase16-round36/orch/r36_test_builder_stdout.txt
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
R34 = Path("tmp/phase16-round34")
R35 = Path("tmp/phase16-round35")
BUILDER = "tmp/phase16-round36/o/r36_spec_build.py"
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
# Round 33's ten: the five common files, and five handoffs.
FILES33 = dict(
    COMMON,
    H_R30RP=f"{D}/HANDOFF_2026-11-07_canopy-phase16-round30-reports-in-pass-next.md",
    H_R30F=f"{D}/HANDOFF_2026-11-08_canopy-phase16-round30-frozen-round31-next.md",
    H_R31RP=f"{D}/HANDOFF_2026-11-08_canopy-phase16-round31-reports-in-pass-next.md",
    H_R31F=f"{D}/HANDOFF_2026-11-08_canopy-phase16-round31-frozen-round32-next.md",
    H_R32RP=f"{D}/HANDOFF_2026-11-09_canopy-phase16-round32-reports-in-pass-next.md",
)
# Round 34's eight: the five common files, and three handoffs.
FILES34 = dict(
    COMMON,
    H_R30F=f"{D}/HANDOFF_2026-11-08_canopy-phase16-round30-frozen-round31-next.md",
    H_R31F=f"{D}/HANDOFF_2026-11-08_canopy-phase16-round31-frozen-round32-next.md",
    H_R33RP=f"{D}/HANDOFF_2026-11-09_canopy-phase16-round33-reports-in-pass-next.md",
)
# Round 35's six: the five common files, and one handoff.
FILES35 = dict(
    COMMON,
    H_R34RP=f"{D}/HANDOFF_2026-11-15_canopy-phase16-round34-reports-in-pass-next.md",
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
    same, r = rebuild(src_dir / f"orch/r{rnd}_spec_src.txt", src_dir / f"orch/r{rnd}_spec.txt", tree, files, scratch / f"r36_test_{tag.lower()}_spec.txt")
    want = stops_of((src_dir / f"orch/r{rnd}_build_stdout.txt").read_text(encoding="utf-8"))
    got = stops_of(r.stdout)
    stops = bool(want) and got == want
    print(f"{tag} round {rnd}'s spec rebuilt byte for byte: {same} (exit {r.returncode}, {len(files)} files); its {len(got)} stops are round {rnd}'s build's {len(want)}: {stops}")
    for ln in r.stdout.splitlines():
        if "WARNING" in ln or "max end" in ln:
            print(f"   | {ln}")
    return (not same) + (not stops)


def main():
    new = load(BUILDER, "b36")
    old = load(R22 / "o/r22_spec_build.py", "b22")
    scratch = Path("tmp/phase16-round36/orch")
    fails = 0

    # T1 and T2
    fails += regression("T1", 35, R35, scratch / "tree_9645", FILES35, scratch)
    fails += regression("T2", 34, R34, R35 / "orch/tree_1e5a", FILES34, scratch)

    # T2b
    same, r = rebuild(R25 / "orch/r25_spec_src.txt", R25 / "orch/r25_spec.txt", R26 / "orch/tree_c356", FILES25, scratch / "r36_test_t2b_spec.txt")
    label = [ln for ln in r.stdout.splitlines() if "max end" in ln]
    labelled = len(label) == 1 and all(ln.endswith("stop: max end") for ln in label)
    print(f"T2b round 25's spec rebuilt byte for byte: {same} (exit {r.returncode}, {len(FILES25)} files); its maxend window says 'stop: max end': {labelled}")
    fails += not same
    fails += not labelled

    # T3
    syn = ["  a short line", "  >=0.6.0 floors it", "  more text after the opener"]
    for name, mod in (("round 36", new), ("round 22", old)):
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
        fails += (not ok) if name == "round 36" else (ok or not control)

    # T4
    one = ["  aaaa bbbb cccc dddd eeee >=0.6.0 gggg"]
    for name, mod in (("round 36", new), ("round 22", old)):
        mod.STOPS.clear()
        _end, out, _p = quiet_grow(mod, one, 1, 1, "  ", "  ", 30, [], len(one))
        bad = bool([ln for ln in out[1:] if ln[2:].startswith(">")])
        print(f"T4 {name}: wrapped at most 30 as {out!r}: a continuation line begins with '>': {bad}")
        fails += (bad or len(out) < 2) if name == "round 36" else not bad

    # T5
    equal = code_tree(BUILDER) == code_tree(R35 / "o/r35_spec_build.py")
    print(f"T5 round 36's builder's code equals round 35's but for its docstring and comments: {equal}")
    fails += not equal

    # T6: the column-0 ``#`` rule (Lane 16P-R34A's calls). At column 0 a wrap that would begin a continuation line
    # with ``#2360's`` is retried narrower; two spaces in, that line is kept; the control has the rule's clause cut.
    nohash = load(BUILDER, "b36_no_column0_hash")
    nohash.opens = lambda body, _rest: bool(nohash.OPENS.match(body))
    hashed_text = "aaaa bbbb cccc dddd #2360's eeee"
    for name, mod, ind, want in (("round 36, column 0", new, "", False), ("round 36, two spaces in", new, "  ", True), ("control, column 0", nohash, "", True)):
        mod.STOPS.clear()
        width = 20 + len(ind)
        _end, out, _p = quiet_grow(mod, [ind + hashed_text], 1, 1, ind, ind, width, [], 1)
        hashed = any(ln[len(ind):].startswith("#") for ln in out[1:])
        print(f"T6 {name}: wrapped at most {width} as {out!r}: a continuation line begins with '#': {hashed} (expected {want})")
        fails += hashed != want

    print(f"{'PASS' if not fails else 'FAIL'}: {fails} failure(s)")
    return 1 if fails else 0


if __name__ == "__main__":
    sys.exit(main())
