#!/usr/bin/env python3
"""
Line L2 part A (the D4 rulings): does the size-simulation script, as it now stands, reproduce the stored runs?

Project: juniper-ml
Sub-Project: ad-hoc tooling
Author: Paul Calnon
Created: 2026-12-04
Status: ad-hoc -- investigation (LMU skill-study reevaluation arc, line L2 part A: plan Part 4.4)
Retire when: RETAINED -- ad-hoc scripts are kept as provenance of record (Overtoad policy 2026-08-25)
Related: util/ad-hoc/2026-12-04_lmu_reeval_l2_size_sims.py; util/ad-hoc/2026-12-04_lmu_reeval_l2_stats.py;
         notes/JUNIPER_2026-12-04_JUNIPER-RECURRENCE_LMU-EQUITIES-BEST-PRACTICES-GAP-ANALYSIS.md (Part D4.10)

``2026-12-04_lmu_reeval_l2_size_sims.py`` was edited after some of its runs: ``_rv_iv`` was corrected after the first
volatility-truth run, the post hoc U1 probe (``u1``) was added while the volatility runs ran, and the result review
of 2026-12-05 changed R1's and U1's blocks, U1's cost and variants, added PR-3.1's bootstrap on the forecast-level
series and the large-b routes, and extended the fixed-b grid (its decisions E3 to E7). The line's first outputs do
not record the script's sha256 (the review's do), so this check recomputes, with the scripts as they now stand, in one
process, at least one chunk of every design whose producing code changed:

- the fixed-b critical-value table, whole (100,000 draws, the grid to b = 1), against ``sims/fixedb_cv_table.json``;
- chunk 0 of every return design: t1_lb64 (run A), t1_lb32 (run B), t5_lb64 (run B) and t20_lb64 (run A), against the
  merged raw records ``sims/returns_run<run>.json`` names (``tmp/reeval/l2/sim/returns_run<run>_rev1.json``: the review's
  fields recomputed by ``revise``, the two stored bootstraps carried over from the line's raw records), so every field,
  the carried bootstraps included, is checked against the script as it stands;
- chunk 0 of the U3 designs garch and sv (run A), against the raw records ``sims/vol_runA.json`` names;
- the model confidence set's run A, whole, against the summary in ``sims/mcs_runA.json``.

Every comparison is exact (canonical JSON of the recomputed object against the stored one). The calibration run and
the volatility-truth run are not recomputed (about 1,150 and 18 CPU seconds of inline code; the return chunks exercise
the calibration's own function; the result review's lane R recomputed the calibration run exactly), nor is the line's
U1 probe, whose code no edit touched. Writes reports/2026-12-03_lmu-skill-reevaluation/l2/repro_check.json, with the
pre-registration's sha256 (refusing on a mismatch). No study data is read.
"""

from __future__ import annotations

import hashlib
import importlib.util
import json
import math
import sys
import time
from collections.abc import Iterator
from pathlib import Path
from types import ModuleType
from typing import Any

HERE = Path(__file__).resolve().parent
REPO = HERE.parent.parent
PREREG_PATH = REPO / "reports" / "2026-12-03_lmu-skill-reevaluation" / "preregistration_phase1.md"
PREREG_SHA256 = "05304d7e9b6e471806c21810c4016af0f034219266483d5d8620d4faf69c859b"
CHECKED = ("2026-12-04_lmu_reeval_l2_size_sims.py", "2026-12-04_lmu_reeval_l2_stats.py", "2026-12-04_lmu_reeval_l2_common.py")
RETURN_CHUNKS = (("A", "t1_lb64", 0), ("B", "t1_lb32", 0), ("B", "t5_lb64", 0), ("A", "t20_lb64", 0))
VOL_CHUNKS = (("A", "garch", 0), ("A", "sv", 0))


def _sha256(path: Path) -> str:
    return hashlib.sha256(path.read_bytes()).hexdigest()


def _refuse_on_prereg_mismatch() -> None:
    actual = _sha256(PREREG_PATH)
    if actual != PREREG_SHA256:
        raise SystemExit(f"refusing: {PREREG_PATH.name} sha256 {actual} is not the pinned {PREREG_SHA256}")


def _load(name: str, filename: str) -> ModuleType:
    spec = importlib.util.spec_from_file_location(name, HERE / filename)
    if spec is None or spec.loader is None:
        raise RuntimeError(f"cannot load {filename}")
    module = importlib.util.module_from_spec(spec)
    sys.modules[name] = module
    spec.loader.exec_module(module)
    return module


def _canonical(obj: Any) -> str:
    """The stored raw records went through json.dumps once; give the recomputed object the same round trip."""
    return json.dumps(json.loads(json.dumps(obj)), sort_keys=True)


def _iter_json_array(path: Path) -> Iterator[Any]:
    """The elements of a top-level JSON array, decoded one at a time (the raw return files are about 340 MB)."""
    text = path.read_text(encoding="utf-8")
    decoder = json.JSONDecoder()
    pos = text.index("[") + 1
    end = len(text)
    while True:
        while pos < end and text[pos] in " \t\r\n,":
            pos += 1
        if pos >= end or text[pos] == "]":
            return
        element, pos = decoder.raw_decode(text, pos)
        yield element


def _stored_chunk(path: Path, match: dict[str, Any]) -> dict[str, Any] | None:
    for element in _iter_json_array(path):
        task = element.get("task", {})
        if all(task.get(k) == v for k, v in match.items()):
            return element
    return None


def _verdict(name: str, recomputed: Any, stored: Any, seconds: float, detail: dict[str, Any]) -> dict[str, Any]:
    if stored is None:
        return {"check": name, "pass": False, "reason": "stored object not found", "cpu_seconds": seconds, **detail}
    same = _canonical(recomputed) == json.dumps(stored, sort_keys=True)
    return {"check": name, "pass": same, "reason": "identical" if same else "differs", "cpu_seconds": seconds, **detail}


def main() -> int:
    _refuse_on_prereg_mismatch()
    ss = _load("lmu_reeval_l2_size_sims", "2026-12-04_lmu_reeval_l2_size_sims.py")
    np = ss.np
    c = ss.C
    sims_out = c.OUT / "sims"
    checks: list[dict[str, Any]] = []

    stored_fb = json.loads((sims_out / "fixedb_cv_table.json").read_text(encoding="utf-8"))
    t0 = time.process_time()
    grid = ss.fixedb_grid()
    rng = np.random.default_rng(ss._seed(stored_fb["seed"]["run"], "fixedb", 1))
    table = ss.S.fixedb_cv_table(1280, grid, stored_fb["draws"], rng)
    checks.append(_verdict("fixed-b table, whole", table, stored_fb["table_T1280"], time.process_time() - t0, {"draws": stored_fb["draws"]}))

    fb = stored_fb["table_T1280"]
    for run, design, c_idx in RETURN_CHUNKS:
        meta = json.loads((sims_out / f"returns_run{run}.json").read_text(encoding="utf-8"))
        task = next(t for t in ss.returns_tasks(run, meta["reps"], meta["reps_t20"], [design]) if t["chunk"] == c_idx)
        t0 = time.process_time()
        recomputed = ss.run_returns_chunk(task)
        seconds = time.process_time() - t0
        stored = _stored_chunk(c.REPO / meta["raw_records"], {"design": design, "run": run, "chunk": c_idx})
        checks.append(_verdict(f"returns run {run}, {design}, chunk {c_idx}", recomputed, stored, seconds, {"records": len(recomputed["records"]), "raw_records": meta["raw_records"]}))

    truth = json.loads((sims_out / "vol_truth.json").read_text(encoding="utf-8"))
    for run, dgp, c_idx in VOL_CHUNKS:
        meta = json.loads((sims_out / f"vol_run{run}.json").read_text(encoding="utf-8"))
        d_idx = 0 if dgp == "garch" else 1
        reps_total = meta["reps_garch"] if dgp == "garch" else meta["reps_sv"]
        n = min(25, reps_total - c_idx * 25)
        task = {"dgp": dgp, "reps": n, "seed": ss._seed(run, "vol", d_idx, c_idx), "truth": truth["truth"], "floor_table": truth["floor_table"], "fb_table": fb, "run": run, "chunk": c_idx}
        t0 = time.process_time()
        recomputed = ss.run_vol_chunk(task)
        seconds = time.process_time() - t0
        stored = _stored_chunk(c.REPO / meta["raw_records"], {"dgp": dgp, "run": run, "chunk": c_idx})
        checks.append(_verdict(f"vol run {run}, {dgp}, chunk {c_idx}", recomputed, stored, seconds, {"records": len(recomputed["records"]), "raw_records": meta["raw_records"]}))

    stored_mcs = json.loads((sims_out / "mcs_runA.json").read_text(encoding="utf-8"))
    t0 = time.process_time()
    recs: list[dict[str, Any]] = []
    for c_idx in range(math.ceil(stored_mcs["reps"] / 25)):
        n = min(25, stored_mcs["reps"] - c_idx * 25)
        recs.extend(ss.run_mcs_chunk({"reps": n, "seed": ss._seed("A", "mcs", 0, c_idx), "run": "A", "chunk": c_idx})["records"])
    summary = {str(h): {"alpha_0.10": ss._rate([rec[str(h)]["p_first"] < 0.10 for rec in recs]), "alpha_0.05": ss._rate([rec[str(h)]["p_first"] < 0.05 for rec in recs]), "b_mean": float(np.mean([rec[str(h)]["b"] for rec in recs]))} for h in ss.HORIZONS}
    checks.append(_verdict("mcs run A, whole (summary)", summary, stored_mcs["summary"], time.process_time() - t0, {"reps": stored_mcs["reps"]}))

    out = {
        "prereg": c.check_prereg(),
        "activation": ss._activation_summary(),
        "scripts_sha256_at_check": {name: _sha256(HERE / name) for name in CHECKED},
        "checks": checks,
        "all_pass": all(ch["pass"] for ch in checks),
        "not_recomputed": "the calibration run (sims/calibration_centers.json; the result review's lane R recomputed it exactly) and the volatility-truth run (sims/vol_truth.json); the line's U1 probe (sims/u1probe_run*.json), whose code no edit touched",
    }
    sha = c.write_json(c.OUT / "repro_check.json", out)
    passed = sum(1 for ch in checks if ch["pass"])
    c.log_line(f"repro check: {passed} of {len(checks)} recomputations identical to the stored runs, sha256 {sha[:16]}")
    for ch in checks:
        print(f"{'PASS' if ch['pass'] else 'FAIL'}  {ch['check']}  ({ch['cpu_seconds']:.1f} s CPU)")
    return 0 if out["all_pass"] else 1


if __name__ == "__main__":
    sys.exit(main())
