# Archived 2026-11-01: Phase 16 review, round 22, The orchestrator of round 22 (its round-22 common brief, its report and lane archives with their excludes, its re-derivation of round 22's findings and of #2360's conflicts and the branch's overlap with main, its width gate and compile check, and its building of the round-22 pass with the builder's window-start check, block openers and stop label fixed) (lane 'o').
# Its own probe, copied from the lane's scratch path 'r22_test_builder.py'; content unchanged below this header.
# Paths and ports inside are the lane's own. Archived by util/ad-hoc/2026-10-24_archive_phase16_lane_probes.py.
"""Test round 22's spec builder before use (the round-22 handoff's step 2), against round 21's:

- T1, regression: run on round 21's own source spec (``tmp/phase16-round21/orch/r21_spec_src.txt``) with its 13 files
  as they were at ``5c27a3a6`` (extracted to ``tmp/phase16-round22/orch/tree_5c27/``), it must write round 21's spec
  byte for byte; only its stdout may differ, in the ``maxend`` window's stop label.
- T2, Lane 16P-R22A's MINOR 2: a window starting at h1025's ``:706`` at ``1b79662c`` (the extracted
  ``tree_1b79/``), after the item's first line ``:705``, must warn of a window-start seam; round 21's builder does not.
- T3, Lane 16P-R22A's NIT 2: a short paragraph line followed by a fence (backticks or tildes), a bare ``>`` or an
  HTML start must stop growing there ("paragraph end"); round 21's builder grows into each.
- T4, Lane 16P-R22A's NIT 3: the ``maxend`` window's stop says ``max end``.
Run from the juniper-ml worktree root:
    python3 tmp/phase16-round22/o/r22_test_builder.py
"""

import contextlib
import importlib.util
import io
import subprocess  # nosec B404 - runs the builder with fixed argv
import sys
from pathlib import Path

R21 = Path("tmp/phase16-round21")
ORCH = Path("tmp/phase16-round22/orch")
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


def main():
    new = load("tmp/phase16-round22/o/r22_spec_build.py", "b22")
    old = load("tmp/phase16-round21/o/r21_spec_build.py", "b21")
    fails = 0

    # T1
    out = ORCH / "r22_test_t1_spec.txt"
    argv = [sys.executable, "tmp/phase16-round22/o/r22_spec_build.py", str(R21 / "orch/r21_spec_src.txt"), str(out)]
    argv += [f"{c}={ORCH / 'tree_5c27' / p}" for c, p in FILES21.items()]
    r = subprocess.run(argv, capture_output=True, text=True, check=False)  # nosec B603 - fixed argv
    same = r.returncode == 0 and out.read_bytes() == (R21 / "orch/r21_spec.txt").read_bytes()
    stops = [ln for ln in r.stdout.splitlines() if "max end" in ln or "WARNING" in ln]
    print(f"T1 round 21's spec rebuilt byte for byte: {same} (exit {r.returncode}); max-end/warning lines: {len(stops)}")
    for ln in stops:
        print(f"   | {ln}")
    fails += not same

    # T2
    lines = (ORCH / "tree_1b79" / FILES21["H_1025"]).read_text(encoding="utf-8").split("\n")
    for label, mod in (("round 22", new), ("round 21", old)):
        _end, _out, printed = quiet_grow(mod, lines, 706, 707, "    ", "    ", 118, [], len(lines))
        warned = "window-start seam" in printed
        print(f"T2 {label}: h1025 :706-707 warns of a start seam after the item line :705: {warned}")
        if label == "round 22":
            fails += not warned
            print(f"   | {printed.strip()}")

    # T3
    # A line well under 80% of the width, so that only the opener can stop growth (a longer line let round 21's
    # builder stop as "full" before two of the openers).
    para = ["  a short line"]
    for opener in ("  ```bash", "  ~~~", "  >", "  <details>", "  <!-- note -->"):
        syn = para + [opener, "  more text after the opener"]
        for label, mod in (("round 22", new), ("round 21", old)):
            mod.STOPS.clear()
            end, _out, _p = quiet_grow(mod, syn, 1, 1, "  ", "  ", 60, [], len(syn))
            stop = mod.STOPS[-1] if mod.STOPS else "(raised)"
            ok = end == 1 and stop == "paragraph end"
            print(f"T3 {label}: next line {opener.strip()!r}: grew to {end}, stop {stop!r}: {'stops' if ok else 'GROWS'}")
            if label == "round 22":
                fails += not ok

    # T4
    led = (ORCH / "tree_5c27" / FILES21["LEDGER"]).read_text(encoding="utf-8").split("\n")
    new.STOPS.clear()
    quiet_grow(new, led, 15707, 15707, "    ", "    ", 118, [], 15712, "max end")
    print(f"T4 the maxend window's stop: {new.STOPS[-1]!r}")
    fails += new.STOPS[-1] != "max end"

    print(f"{'PASS' if not fails else 'FAIL'}: {fails} failure(s)")
    return 1 if fails else 0


if __name__ == "__main__":
    sys.exit(main())
