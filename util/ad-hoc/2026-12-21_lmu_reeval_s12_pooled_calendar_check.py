"""Check that the pooled design's four 2015-2022 sources share one calendar.

Project: juniper-ml
Sub-Project: LMU skill-study reevaluation (line L5, values lane prerequisite)
Author: Paul Calnon
Created: 2026-12-21
Status: ad-hoc
Retire when: RETAINED
Related: draft L5-2.4 (a) and L5-1.4 (tmp/reeval/s11/l5_preregistration_DRAFT_v0_3_rev4.md);
    lane L5T's assumption in tmp/reeval/l5/values_triage/TRIAGE.txt (finding F2)

Reads only the window_end_date_* and ticker_code_* keys of the archived NPZs (dates and codes, no
return or feature), for megacap5, sector5, c1 and c2 at look-backs 32 and 64, and reports whether
every (source, ticker) has the same set of window-end dates. Prints counts and dates only.
"""

import hashlib
import json
import sys
from pathlib import Path

import numpy as np

REPO = Path(__file__).resolve().parents[2]
ARCHIVE = REPO / "tmp" / "reeval" / "archive" / "datasets"
SOURCES = ("megacap5", "sector5", "c1", "c2")
SPLITS = ("train", "val", "test")


def _sha256(path):
    return hashlib.sha256(path.read_bytes()).hexdigest()


def _dates_by_ticker(path):
    with np.load(path, allow_pickle=False) as z:
        ends = np.concatenate([z[f"window_end_date_{s}"] for s in SPLITS])
        codes = np.concatenate([z[f"ticker_code_{s}"] for s in SPLITS])
    return {int(c): np.unique(ends[codes == c]) for c in np.unique(codes)}


def main(out_path):
    report = {"sources": SOURCES, "lookbacks": {}}
    for lb in (32, 64):
        per = {}
        files = {}
        for src in SOURCES:
            (path,) = sorted(ARCHIVE.glob(f"{src}_2015-2022_lb{lb}__*.npz"))
            files[src] = {"file": path.name, "sha256": _sha256(path)}
            for code, dates in _dates_by_ticker(path).items():
                per[f"{src}:{code}"] = dates
        ref_key = next(iter(per))
        ref = per[ref_key]
        differ = {k: {"n": int(v.size), "first": int(v[0]), "last": int(v[-1]), "only_here": int(np.setdiff1d(v, ref).size), "missing_here": int(np.setdiff1d(ref, v).size)} for k, v in per.items() if not np.array_equal(v, ref)}
        report["lookbacks"][str(lb)] = {
            "files": files,
            "n_series": len(per),
            "reference": ref_key,
            "reference_n_dates": int(ref.size),
            "reference_first_last": [int(ref[0]), int(ref[-1])],
            "n_differing": len(differ),
            "differing": differ,
            "shared_calendar": not differ,
        }
    text = json.dumps(report, indent=1, sort_keys=True) + "\n"
    Path(out_path).write_text(text)
    print(text)
    return 0 if all(v["shared_calendar"] for v in report["lookbacks"].values()) else 1


if __name__ == "__main__":
    sys.exit(main(sys.argv[1]))
