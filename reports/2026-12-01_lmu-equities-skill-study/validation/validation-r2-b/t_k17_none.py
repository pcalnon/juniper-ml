#!/usr/bin/env python3
"""Round-2 lane b: round 1 made service_tables write ``max_abs_fold_r2_diff: null`` when fold counts differ. Does the
round-1 corrections check's K17 (which reads those tables) survive such a row? The committed check script is loaded
in place (its module-level reads use the committed evidence); only its ``path()`` is redirected, for the service
tables, to copies under tmp/validation-r2-b/fx_k17/ in which one row carries the null. Run from the worktree root."""
from __future__ import annotations

import importlib.util
import json
import os
import shutil
import sys
import traceback

W = os.getcwd()
FX = os.path.join(W, "tmp", "validation-r2-b", "fx_k17")
R = os.path.join(W, "reports", "2026-12-01_lmu-equities-skill-study")


def main() -> int:
    shutil.rmtree(FX, ignore_errors=True)
    os.makedirs(os.path.join(FX, "service"))
    for name in ("c3_confirmation_service_tables.json", "c1_confirmation_service_tables.json", "l1_service_tables.json"):
        shutil.copy2(os.path.join(R, "service", name), os.path.join(FX, "service", name))
    t = json.load(open(os.path.join(FX, "service", "c3_confirmation_service_tables.json")))
    t["harness_comparison"][0].update(max_abs_fold_r2_diff=None, fold_counts_equal=False, exact=False)
    json.dump(t, open(os.path.join(FX, "service", "c3_confirmation_service_tables.json"), "w"))

    spec = importlib.util.spec_from_file_location("k_check", os.path.join(W, "util", "ad-hoc", "2026-12-02_lmu_equities_note_corrections_check.py"))
    mod = importlib.util.module_from_spec(spec)
    sys.modules["k_check"] = mod
    spec.loader.exec_module(mod)
    real_path = mod.path
    mod.path = lambda *parts: os.path.join(FX, *parts) if parts and parts[0] == "service" else real_path(*parts)
    try:
        mod.k17_service_vs_harness()
        print("K17 completed")
    except Exception:
        print("K17 raised:")
        print(traceback.format_exc().strip().splitlines()[-1])
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
