# Archived 2026-11-01: Phase 16 review, round 23, Lane 16P-R23A (replay and re-derivation of round 22's generated pass, its fixed spec builder and template, its wrapped texts, records, probes, hand edits and banners) (lane 'a').
# Its own probe, copied from the lane's scratch path 'p01_builder_tests.py'; content unchanged below this header.
# Paths and ports inside are the lane's own. Archived by util/ad-hoc/2026-10-24_archive_phase16_lane_probes.py.
# CodeQL fixes by util/ad-hoc/2026-10-24_phase16_probes_codeql_fixes.py: 0 open() closed; dropped import(s): re (from `import re`); renamed: bad -> _bad, end -> _end, out -> _out.
"""Lane 16P-R23A probe 1: test round 22's spec builder against round 21's on known inputs.

Run from tmp/phase16-round23/lane16PR23A/trb (the builder-test root):
    python3 ../p01_builder_tests.py

A. T1's docstring: "only its stdout may differ, in the maxend window's stop label" -- run both builders on round 21's
   source spec and 5c27a3a6's files and diff their stdouts.
B. T4's vacuity: a copy of round 22's builder whose main() never sets "max end" -- does the archived test still pass?
C. T2's control: why round 21's builder does not warn after h1025 :705 (the line, the test, the exception if any).
D. "refuses a continuation line": a paragraph whose greedy wrap would start a continuation line with each opener.
E. Openers CommonMark has that OPENS lacks: '>x' (a block quote with no space), a setext underline.
"""

import contextlib
import importlib.util
import io
import subprocess  # nosec B404 - fixed argv
import sys
from pathlib import Path

ROOT = Path(".")
NEW = ROOT / "tmp/phase16-round22/o/r22_spec_build.py"
OLD = ROOT / "tmp/phase16-round21/o/r21_spec_build.py"
D = "prompts/thread-handoff_automated-prompts"
FILES21 = {
    "LEDGER": "notes/JUNIPER_2026-08-09_JUNIPER-CANOPY_E2E-VALIDATION-EVIDENCE.md",
    "H_1025": f"{D}/HANDOFF_2026-10-25_canopy-phase16-linux-host-checks-recorded-items-35-37-next.md",
    "H_PARENT": f"{D}/HANDOFF_2026-10-03_canopy-consolidated.md",
    "PR_DRAFT": "reports/e2e-canopy-2026-09-02/drafts/phase16_pr_body_draft.md",
    "ARCHIVE_RUNS": "reports/e2e-canopy-2026-09-02/phase16-port/probe_archive_runs.md",
    "H_R12F": f"{D}/HANDOFF_2026-10-27_canopy-phase16-round12-frozen-round13-next.md",
    "H_R12P": f"{D}/HANDOFF_2026-10-27_canopy-phase16-round12-reports-in-pass-next.md",
    "H_R13F": f"{D}/HANDOFF_2026-10-28_canopy-phase16-round13-frozen-round14-next.md",
    "H_R14F": f"{D}/HANDOFF_2026-10-28_canopy-phase16-round14-frozen-round15-next.md",
    "H_R15F": f"{D}/HANDOFF_2026-10-28_canopy-phase16-round15-frozen-round16-next.md",
    "H_R18F": f"{D}/HANDOFF_2026-10-29_canopy-phase16-round18-frozen-round19-next.md",
    "H_R19F": f"{D}/HANDOFF_2026-10-29_canopy-phase16-round19-frozen-round20-next.md",
    "H_R20P": f"{D}/HANDOFF_2026-10-30_canopy-phase16-round20-reports-in-pass-next.md",
}
T5C = ROOT / "tmp/phase16-round22/orch/tree_5c27"


def load(path, name):
    spec = importlib.util.spec_from_file_location(name, path)
    mod = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(mod)
    return mod


def run_builder(builder, out):
    argv = [sys.executable, str(builder), "tmp/phase16-round21/orch/r21_spec_src.txt", str(out)]
    argv += [f"{c}={T5C / p}" for c, p in FILES21.items()]
    return subprocess.run(argv, capture_output=True, text=True, check=False)  # nosec B603 - fixed argv


def part_a():
    print("== A. T1: round 21's and round 22's builders on round 21's source")
    scratch = Path("../p01_out")
    scratch.mkdir(exist_ok=True)
    r_new = run_builder(NEW, scratch / "spec_new.txt")
    r_old = run_builder(OLD, scratch / "spec_old.txt")
    same_spec = (scratch / "spec_new.txt").read_bytes() == (scratch / "spec_old.txt").read_bytes()
    print(f"   exits new {r_new.returncode} old {r_old.returncode}; specs equal: {same_spec}")
    print(f"   new spec == round 21's frozen r21_spec.txt: {(scratch / 'spec_new.txt').read_bytes() == Path('tmp/phase16-round21/orch/r21_spec.txt').read_bytes()}")
    a, b = r_old.stdout.splitlines(), r_new.stdout.splitlines()
    import difflib

    diff = [d for d in difflib.unified_diff(a, b, "round21", "round22", lineterm="", n=0) if not d.startswith(("---", "+++", "@@"))]
    print(f"   stdout lines old {len(a)} new {len(b)}; differing lines:")
    for d in diff:
        print(f"   | {d[:200]}")


def part_b():
    print("== B. T4's vacuity: a mutant whose main() keeps 'next block' at a maxend stop")
    src = NEW.read_text(encoding="utf-8")
    mutant = src.replace('limit, label = int(blk["head"][7]), "max end"', 'limit, label = int(blk["head"][7]), "next block"')
    assert mutant != src
    mdir = Path("../p01_mut/tmp/phase16-round22/o")
    mdir.mkdir(parents=True, exist_ok=True)
    (mdir / "r22_spec_build.py").write_text(mutant, encoding="utf-8")
    mod = load(mdir / "r22_spec_build.py", "mut")
    led = (T5C / FILES21["LEDGER"]).read_text(encoding="utf-8").split("\n")
    mod.STOPS.clear()
    buf = io.StringIO()
    with contextlib.redirect_stdout(buf):
        mod.grow(led, 15707, 15707, "    ", "    ", 118, [], 15712, "max end")
    print(f"   T4's own call on the mutant: stop {mod.STOPS[-1]!r} -> T4 would pass: {mod.STOPS[-1] == 'max end'}")
    r = subprocess.run([sys.executable, str(mdir / "r22_spec_build.py"), "tmp/phase16-round21/orch/r21_spec_src.txt", "../p01_out/spec_mut.txt"] + [f"{c}={T5C / p}" for c, p in FILES21.items()], capture_output=True, text=True, check=False)  # nosec B603
    lab = [ln for ln in r.stdout.splitlines() if "15707" in ln]
    print(f"   the mutant's main() on round 21's source: {lab}")


def part_c():
    print("== C. T2's control: round 21's builder after h1025 :705 at 1b79662c")
    lines = (ROOT / "tmp/phase16-round22/orch/tree_1b79" / FILES21["H_1025"]).read_text(encoding="utf-8").split("\n")
    for k in (704, 705, 706, 707, 708):
        print(f"   :{k} ({len(lines[k - 1])}) {lines[k - 1][:110]!r}")
    old = load(OLD, "b21")
    prev, rest = lines[704], "    "
    print(f"   round 21's test: prev.startswith(rest) = {prev.startswith(rest)}; so its warning cannot fire")
    buf = io.StringIO()
    with contextlib.redirect_stdout(buf):
        try:
            end, _out = old.grow(lines, 706, 707, "    ", "    ", 118, [], len(lines))
            print(f"(no exception: end {end})")
        except SystemExit as exc:
            print(f"(SystemExit {exc})")
    print(f"   round 21's grow printed: {buf.getvalue().strip()!r}")


def part_d():
    print("== D. a wrapped continuation line that would START with an opener: refused (narrower) or not")
    new, old = load(NEW, "n2"), load(OLD, "o2")
    filler = "aaaa bbbb cccc dddd eeee ffff gggg hhhh"  # 39 chars
    for tok in ("```", "~~~", ">", "<div>", "<!--", "#2360's", "- x", "1. y", ">=0.6.0"):
        text = filler + " " + tok + " tail words here"
        res = []
        for label, mod in (("r22", new), ("r21", old)):
            mod.STOPS.clear()
            lines = ["  " + text]
            buf = io.StringIO()
            with contextlib.redirect_stdout(buf):
                try:
                    _end, out = mod.grow(lines, 1, 1, "  ", "  ", 42, [], 1)
                except SystemExit as exc:
                    out = [f"SystemExit {exc}"]
            starts = [ln[2:].split(" ")[0] for ln in out[1:]]
            _bad = [s for s in starts if mod.opens(s + " x", "  ") or s == tok.split(" ")[0]]
            res.append(f"{label}: lines {out!r}")
        print(f"   token {tok!r}:")
        for r in res:
            print(f"     {r[:230]}")


def part_e():
    print("== E. CommonMark openers OPENS does not match")
    new = load(NEW, "n3")
    for body in (">=0.6.0 floors", ">foo", "===", "---", "***", "    code"):
        print(f"   {body!r}: OPENS match = {bool(new.OPENS.match(body))}")


def main():
    part_a()
    part_b()
    part_c()
    part_d()
    part_e()


if __name__ == "__main__":
    main()
