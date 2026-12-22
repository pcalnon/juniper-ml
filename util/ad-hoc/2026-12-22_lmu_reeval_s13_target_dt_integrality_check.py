"""Count rows whose target_dt is not a whole number of days, in every archived dataset NPZ.

Project: juniper-ml
Sub-Project: LMU skill-study reevaluation (line L5, values lane prerequisite)
Author: Paul Calnon
Created: 2026-12-22
Status: ad-hoc
Retire when: RETAINED
Related: lane L5VC6's point L5VC6-N2 (tmp/reeval/l5/values_code_rev6/NEW_POINTS_REV6.txt); draft L5-7.4 (b)
    (tmp/reeval/s13/l5_preregistration_DRAFT_v0_3_rev6.md); its sibling
    util/ad-hoc/2026-12-21_lmu_reeval_s12_pooled_calendar_check.py

Reads only the target_dt_* keys (calendar days from a window's end to its target, a calendar fact; no return or
feature) and prints, per file, the row count, the count of non-finite values and the count of finite values that are
not whole numbers. Prints counts only. Exit 0 when every value is a finite whole number, 1 otherwise.
"""

import hashlib
import json
import sys
from pathlib import Path

import numpy as np

REPO = Path(__file__).resolve().parents[2]
ARCHIVE = REPO / "tmp" / "reeval" / "archive" / "datasets"
SPLITS = ("train", "val", "test")


def main(out_path):
    report = {"archive": str(ARCHIVE.relative_to(REPO)), "files": {}}
    for path in sorted(ARCHIVE.glob("*.npz")):
        with np.load(path, allow_pickle=False) as z:
            keys = [f"target_dt_{s}" for s in SPLITS if f"target_dt_{s}" in z.files]
            if not keys:
                report["files"][path.name] = {"target_dt": "absent"}
                continue
            dt = np.concatenate([z[k].astype(np.float64).ravel() for k in keys])
        finite = np.isfinite(dt)
        report["files"][path.name] = {
            "sha256": hashlib.sha256(path.read_bytes()).hexdigest(),
            "rows": int(dt.size),
            "non_finite": int((~finite).sum()),
            "not_whole": int((dt[finite] != np.round(dt[finite])).sum()),
        }
    with_dt = [v for v in report["files"].values() if v.get("target_dt") != "absent"]
    report["n_files"] = len(report["files"])
    report["n_files_with_target_dt"] = len(with_dt)
    report["total_not_whole"] = sum(v["not_whole"] for v in with_dt)
    report["total_non_finite"] = sum(v["non_finite"] for v in with_dt)
    text = json.dumps(report, indent=1, sort_keys=True) + "\n"
    Path(out_path).write_text(text)
    print(text)
    return 0 if with_dt and report["total_not_whole"] == 0 and report["total_non_finite"] == 0 else 1


if __name__ == "__main__":
    sys.exit(main(sys.argv[1]))
