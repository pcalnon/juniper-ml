#!/usr/bin/env python3
"""Session 7: prove each of the 14 arc scripts' own cheapest pre-registration check accepts v1.3, with a control.

For each script, two fresh subprocesses (the pinned interpreter, -B, PYTHONDONTWRITEBYTECODE=1) load the script as a
module (its __main__ block does not run) and run the script's own check: "accept" as the file stands (expects
acceptance of the worktree's v1.3), "control" with the script's pre-registration path pointed at the frozen v1.2 copy
(expects a refusal). No script's main() runs and no output under reports/ is written; the l0 checks and l0p scripts
call activate(), which only verifies the pins. Usage (from the checkout root): prove_checks.py [--out FILE]
"""

from __future__ import annotations

import json
import os
import shutil
import subprocess  # nosec B404 -- runs the pinned interpreter with an argument list
import sys
from pathlib import Path

ROOT = Path.cwd()
PY = "/opt/miniforge3/envs/JuniperCascor1/bin/python"
AD = "util/ad-hoc/"
FROZEN_REL = "reports/2026-12-03_lmu-skill-reevaluation/validation/frozen/prereg_v1_2.md"
LIVE_REL = "reports/2026-12-03_lmu-skill-reevaluation/preregistration_phase1.md"

LOAD = """
import importlib.util, sys
from pathlib import Path
REPO = Path.cwd()
FROZEN = REPO / {frozen!r}
spec = importlib.util.spec_from_file_location({name!r}, REPO / {path!r})
mod = importlib.util.module_from_spec(spec)
sys.modules[spec.name] = mod
spec.loader.exec_module(mod)
if {control!r}:
{patch}
{check}
print("ACCEPTED")
"""

# script -> (patch for the control, the script's own check)
SCRIPTS: dict[str, tuple[str, str]] = {
    "2026-12-03_lmu_reeval_l0_checks.py": ("    mod.PREREG_REL = {frozen!r}", "mod.env()"),
    "2026-12-03_lmu_reeval_l0_n8_recompute.py": ("    mod.PREREG_REL = {frozen!r}", "mod.env()"),
    "2026-12-03_lmu_reeval_l0p_annotations.py": ("    mod.PREREG_PATH = {frozen!r}", "mod.load_pinned().activate(prereg_path=mod.PREREG_PATH, prereg_sha256=mod.PREREG_SHA256, blas_threads='1')"),
    "2026-12-03_lmu_reeval_l0p_ledger.py": ("    mod.PREREG_PATH = {frozen!r}", "mod.load_pinned().activate(prereg_path=mod.PREREG_PATH, prereg_sha256=mod.PREREG_SHA256, blas_threads='1')"),
    "2026-12-03_lmu_reeval_l1_common.py": ("    mod.PREREG_PATH = FROZEN", "mod.check_prereg()"),
    "2026-12-03_lmu_reeval_l3_topology_viz.py": ("    mod.PREREG_PATH = FROZEN", "mod.check_prereg()"),
    "2026-12-03_lmu_reeval_ld_common.py": ("    mod.PREREG_REL = {frozen!r}", "mod.check_prereg()"),
    "2026-12-04_lmu_reeval_l2_common.py": ("    mod.PREREG_PATH = FROZEN", "mod.check_prereg()"),
    # main() refuses on a mismatch before it OCRs; past the check it imports the OCR engine, which only the isolated
    # environment has: ModuleNotFoundError there means the check accepted.
    "2026-12-04_lmu_reeval_l2_ocr.py": ("    mod.PREREG_PATH = FROZEN", "try:\n    mod.main(['__no_such_key__'])\nexcept ModuleNotFoundError as exc:\n    print('past the check:', exc.name)"),
    "2026-12-04_lmu_reeval_l2_repro_check.py": ("    mod.PREREG_PATH = FROZEN", "mod._refuse_on_prereg_mismatch()"),
    # it records matches=true/false in finish(); this is that comparison, with the script's own function and constants
    "2026-12-04_lmu_reeval_l3_v4_output_checks.py": ("    mod.PREREG = FROZEN", "assert mod.sha256_file(mod.PREREG) == mod.PREREG_SHA256, 'matches=false'"),
    "2026-12-04_lmu_reeval_l4_envs.py": ("    mod.PREREG = FROZEN", "mod.check_prereg()"),
    "2026-12-07_lmu_reeval_l4_compare_common.py": ("    mod.PREREG = FROZEN", "mod.check_prereg()"),
}
# its check sits in the __main__ block, on a path derived from __file__: run it whole, then a copy under a control tree
MAIN_BLOCK = "2026-12-04_lmu_reeval_l2_claims.py"


def run(code: str) -> dict[str, object]:
    env = dict(os.environ, PYTHONDONTWRITEBYTECODE="1")
    proc = subprocess.run([PY, "-B", "-c", code], cwd=ROOT, env=env, capture_output=True, text=True, timeout=600, check=False)  # nosec B603
    tail = (proc.stdout + proc.stderr).strip().splitlines()[-2:]
    return {"rc": proc.returncode, "accepted": proc.returncode == 0 and "ACCEPTED" in proc.stdout, "tail": tail}


def main() -> int:
    results = {}
    for script, (patch, check) in SCRIPTS.items():
        name = "s7probe_" + script.split("lmu_reeval_")[1].removesuffix(".py")
        row = {}
        for control in (False, True):
            code = LOAD.format(frozen=FROZEN_REL, name=name, path=AD + script, control=control, patch=patch.format(frozen=FROZEN_REL), check=check)
            row["control" if control else "accept"] = run(code)
        results[script] = row
    # l2_claims: the script whole (it only prints counts), then a copy whose checkout root holds v1.2
    ctl = ROOT / "tmp" / "reeval" / "s7" / "ctl_l2_claims"
    shutil.rmtree(ctl, ignore_errors=True)
    (ctl / AD).mkdir(parents=True)
    (ctl / Path(LIVE_REL).parent).mkdir(parents=True)
    shutil.copy2(ROOT / AD / MAIN_BLOCK, ctl / AD / MAIN_BLOCK)
    shutil.copy2(ROOT / FROZEN_REL, ctl / LIVE_REL)
    row = {}
    for label, path in (("accept", ROOT / AD / MAIN_BLOCK), ("control", ctl / AD / MAIN_BLOCK)):
        res = run(f"import runpy\nrunpy.run_path({str(path)!r}, run_name='__main__')\nprint('ACCEPTED')")
        row[label] = res
    results[MAIN_BLOCK] = row
    ok = all(r["accept"]["accepted"] and not r["control"]["accepted"] for r in results.values())
    for script, r in results.items():
        verdict = "OK" if r["accept"]["accepted"] and not r["control"]["accepted"] else "PROBLEM"
        print(f"{verdict:8} {script}: accept rc {r['accept']['rc']} {r['accept']['tail'][-1:]} | control rc {r['control']['rc']} {r['control']['tail'][-1:]}")
    print(f"{sum(1 for r in results.values() if r['accept']['accepted'] and not r['control']['accepted'])} of {len(results)} scripts accept v1.3 and refuse v1.2")
    if "--out" in sys.argv:
        Path(sys.argv[sys.argv.index("--out") + 1]).write_text(json.dumps(results, indent=1) + "\n", encoding="utf-8")
    return 0 if ok else 1


if __name__ == "__main__":
    raise SystemExit(main())
