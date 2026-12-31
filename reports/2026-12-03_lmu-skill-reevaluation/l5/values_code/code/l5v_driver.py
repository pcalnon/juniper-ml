#!/usr/bin/env python3
"""
The driver of line L5's values computation (values.json): runs paths A and B for every value V1 to V13, compares them
against TOLERANCES.json, refuses unnamed open-point options, and refuses real inputs without the values lane's flag.

Project: juniper-ml
Sub-Project: ad-hoc tooling
Author: Paul Calnon
Created: 2026-12-14
Status: ad-hoc -- investigation (LMU skill-study reevaluation arc, line L5 values preparation, lane L5VP; brought to
        draft v0.3 rev4 and rulings L5V-Q1 to Q11 by lane L5VC, 2026-12-21; re-pinned to rev5 the same day; brought to
        draft v0.3 rev6 (candidate) and rulings L5V-Q12 and L5V-Q13 by lane L5VC6, 2026-12-22; lane L5VC6B, 2026-12-23/24:
        V11's NF_h as V10 decided it (L5Q15C-1), identity_ambiguous into values.json (L5VR6B2-4); round 6: q's L_garch
        fit by fit (L5R7C-6), re-pinned to draft v0.3 rev7 as landed; round 8: q's combinations in each path's module,
        fits_at_higher_keys, L5VR6B4-1 and -6; round 9: q judged by its parts, the Overtoad's ruling L5V-Q16 of
        2026-12-24T10:25:30Z (A); round 11: re-pinned to draft v0.3 rev8 as landed, which carries rulings L5V-Q16 A and
        L5V-Q17 A, no code change)
Retire when: RETAINED -- ad-hoc scripts are kept as provenance of record (Overtoad policy 2026-08-25)
Related: tmp/reeval/l5/values_code_rev6b/DESIGN.md; tmp/reeval/l5/values_code_rev6b/TOLERANCES.json;
         tmp/reeval/l5/values_code_rev6b/FIT_INTERFACE.md; tmp/reeval/l5/values_code_rev6/REPIN_DONE_REV6.txt;
         tmp/reeval/l5/values_code_rev6b/REPIN_DONE_REV7.txt; tmp/reeval/l5/values_code_rev6b/REPIN_DONE_REV8.txt;
         tmp/reeval/l5/rev7_check/findings.txt (L5R7C-6);
         tmp/reeval/s14/VALUES_SPEC_v0_3_rev8.txt; tmp/reeval/s14/l5_preregistration_DRAFT_v0_3_rev8.md; pinned to rev8 as landed (lane L5VC6B round 11, 2026-12-26; the section numbers above are rev8's, unchanged from rev7's); rev7 as landed (tmp/reeval/s14/*_rev7.*) and rev6 as landed (tmp/reeval/s13/) superseded (l5v_common.py DRAFT, VALUES_SPEC)
         (L5-0.3 (d), L5-1.11, L5-2.1, L5-2.4, L5-7.4, L5-7.7, L5-7.9 (c)); tmp/reeval/l5/prereg_v0_3_rev/REPIN_LIST_rev3.txt (R1 to R18)

Later name: util/ad-hoc/<its creation date>_lmu_reeval_l5_values.py (the draft's L5-0.3 (d)); its siblings are loaded
by path from SIBLINGS below, so installing them is a rename of five files and of the table's entries.

Run (synthetic; the only mode lane L5VP ran):
    PYTHONDONTWRITEBYTECODE=1 /opt/miniforge3/envs/JuniperCascor1/bin/python -B l5v_driver.py \
        --synthetic-root DIR --out-dir DIR <every option named> <the parameters named>

Order of refusals, all before any input is read: unnamed or invalid options (exit 2); neither or both of
--synthetic-root and --real-inputs-values-lane-l5v (exit 2); in real mode, parameters other than PR-1.3's ratified
values, a draw count other than 200, a test switch, an option other than its ruled value (R5; an option still open is
refused), a fit interpreter other than the ruled ones (R17), an unpinned input (none since lane L5VC6 pinned v12_table, R16), or any input or
document whose sha256 differs from its constant (exit 2). In EVERY mode a pin naming a superseded draft or VALUES_SPEC
is refused first (R3, R15). The fits run as two subprocesses (R17): l5v_fit_garch.py in JuniperCascor1 (the GARCH(1,1)
fits of V10 and V11, ruling L5V-Q10) and l5v_fit_recurrence.py in JuniperRecurrence (HAR and the train mean); q is
combined here from both, by path A's and path B's own combine functions. A value whose paths disagree is written as null with both results under `duplicates`, and the run exits 3
after writing everything else (L5-1.11). V8 and V9 are refused unless V0 is 0 (L5-12.3 (k)).
"""

from __future__ import annotations

import argparse
import importlib.util
import json
import math
import os
import subprocess
import sys
import time
from pathlib import Path
from typing import Any

HERE = Path(__file__).resolve().parent
SIBLINGS = {"common": "l5v_common.py", "a": "l5v_path_a.py", "b": "l5v_path_b.py", "signals": "l5v_signals.py", "fit": "l5v_fit_recurrence.py", "fit_garch": "l5v_fit_garch.py", "fit_shared": "l5v_fit_shared.py"}
FIT_PYTHON = "/opt/miniforge3/envs/JuniperRecurrence/bin/python"
#: R17 (ruling L5V-Q10): the GARCH(1,1) fits run in JuniperCascor1, where line L2 ran floor_m2.
GARCH_PYTHON = "/opt/miniforge3/envs/JuniperCascor1/bin/python"
FIT_SCHEMA_IN = "l5v-fit-inputs-2"
REAL_FLAG = "--real-inputs-values-lane-l5v"
N_DRAWS_REAL = 200


def _load(role: str) -> Any:
    path = HERE / SIBLINGS[role]
    spec = importlib.util.spec_from_file_location(f"l5v_{role}", path)
    if spec is None or spec.loader is None:
        raise SystemExit(f"cannot load {path}")
    mod = importlib.util.module_from_spec(spec)
    sys.modules[spec.name] = mod
    spec.loader.exec_module(mod)
    return mod


C = _load("common")


def parse(argv: list[str] | None) -> argparse.Namespace:
    p = argparse.ArgumentParser(description=__doc__.split("\n\n", 1)[0])
    for name in C.OPTIONS:
        p.add_argument(C.option_flag(name), dest=name, default=None, help=f"{C.OPTIONS[name]['point']}: {', '.join(C.OPTIONS[name]['choices'])} (REQUIRED; no default)")
    p.add_argument("--synthetic-root", default=None, help="a directory holding manifest.json and synthetic inputs (lane L5VP's tests)")
    p.add_argument(REAL_FLAG, dest="real", action="store_true", help="the values lane's flag: run on the real archive and catalog")
    p.add_argument("--out-dir", required=True)
    p.add_argument("--tolerances", default=str(HERE.parent / "TOLERANCES.json"))
    p.add_argument("--values", default="all", help="comma list of V0..V13 to run (default all)")
    p.add_argument("--n-draws", type=int, default=None, help="draws per p_h unit (200 in a real run: L5-1.10 (a)); REQUIRED")
    p.add_argument("--param-cost-round-trip", default=None)
    p.add_argument("--param-sharpe-a", default=None)
    p.add_argument("--param-delta-s2-a", default=None)
    p.add_argument("--param-sessions-per-year", default=None)
    p.add_argument("--param-delta-3", default=None)
    p.add_argument("--fit-python", default=FIT_PYTHON, help="the HAR and train-mean process's interpreter (JuniperRecurrence)")
    p.add_argument("--garch-python", default=GARCH_PYTHON, help="the GARCH(1,1) process's interpreter (JuniperCascor1: ruling L5V-Q10)")
    p.add_argument("--test-inject-disagreement", default=None, help="synthetic only: perturb path B of one value (V2, V7 or V8) to prove the refusal")
    p.add_argument("--test-cells-limit", type=int, default=None, help="synthetic only: the first N V3 units per block")
    p.add_argument("--test-cells-configs", default=None, help="synthetic only (lane L5VC6): keep only the V3 units of these configurations or predictors (comma list), applied before --test-cells-limit")
    p.add_argument("--test-cells-max-h", type=int, default=None, help="synthetic only (lane L5VC6): keep only the V3 units at h at most this")
    return p.parse_args(argv)


def refuse(msg: str, code: int = 2) -> None:
    print(f"REFUSED: {msg}", file=sys.stderr)
    raise SystemExit(code)


def gate(args: argparse.Namespace) -> dict[str, str]:
    """Every refusal that needs no input: options, mode, parameters (the brief's item 3)."""
    named = {name: getattr(args, name) for name in C.OPTIONS}
    superseded = C.superseded_problems()
    if superseded:
        refuse("the code is pinned to a superseded document (R3, R15):\n  " + "\n  ".join(superseded))
    problems = C.check_options(named)
    params = {"cost_round_trip": args.param_cost_round_trip, "sharpe_a": args.param_sharpe_a, "delta_s2_a": args.param_delta_s2_a, "sessions_per_year": args.param_sessions_per_year, "delta_3": args.param_delta_3}
    problems += [f"--param-{k.replace('_', '-')} is not named (PR-1.3's ratified value in a real run: {C.RATIFIED[k]})" for k, v in params.items() if v is None]
    if args.n_draws is None:
        problems.append(f"--n-draws is not named ({N_DRAWS_REAL} in a real run: L5-1.10 (a))")
    if problems:
        refuse("the run must name every option (no defaults):\n  " + "\n  ".join(problems))
    if args.real and args.synthetic_root:
        refuse(f"{REAL_FLAG} and --synthetic-root together")
    if not args.real and not args.synthetic_root:
        refuse(f"name --synthetic-root DIR, or pass {REAL_FLAG} (the values lane alone does)")
    if args.real:
        bad = [f"{k}={v} (ratified {C.RATIFIED[k]})" for k, v in params.items() if v != C.RATIFIED[k]]
        if bad:
            refuse("a real run uses PR-1.3's ratified parameters: " + "; ".join(bad))
        if args.n_draws != N_DRAWS_REAL:
            refuse(f"a real run draws {N_DRAWS_REAL} per unit (L5-1.10 (a)), not {args.n_draws}")
        if args.test_inject_disagreement or args.test_cells_limit is not None or args.test_cells_configs is not None or args.test_cells_max_h is not None:
            refuse("test switches are synthetic-only")
        ruled = C.ruled_problems(named)
        if ruled:
            refuse("a real run takes every option at its ruled value (R5, R6):\n  " + "\n  ".join(ruled))
        if args.garch_python != GARCH_PYTHON or args.fit_python != FIT_PYTHON:
            refuse(f"a real run fits GARCH(1,1) in {GARCH_PYTHON} and HAR in {FIT_PYTHON} (R17, ruling L5V-Q10)")
    return {**named, **{f"param_{k}": v for k, v in params.items()}, "n_draws": str(args.n_draws)}


def check_real_documents() -> dict[str, Any]:
    """In a real run: the draft and every input at the sha256 its constant names, else refuse."""
    out: dict[str, Any] = {}
    draft = C.REPO / C.DRAFT_PATH
    digest = C.sha256_file(draft) if draft.is_file() else None
    if digest != C.DRAFT_SHA256:
        refuse(f"the draft {C.DRAFT_PATH} has sha256 {digest}, not {C.DRAFT_SHA256} ({C.DRAFT_VERSION})")
    out["draft"] = {"path": C.DRAFT_PATH, "version": C.DRAFT_VERSION, "sha256": digest}
    if C.INPUTS_UNPINNED:
        refuse("inputs declared but not pinned (R2, R16): " + "; ".join(f"{k}: {v}" for k, v in C.INPUTS_UNPINNED.items()))
    for key, (relpath, sha) in C.INPUTS.items():
        path = C.REPO / relpath
        got = C.sha256_file(path) if path.is_file() else None
        if got != sha:
            refuse(f"input {key} {relpath} has sha256 {got}, not {sha}")
        out[key] = {"path": relpath, "sha256": got}
    return out


def synthetic_inputs(root: Path) -> tuple[dict[str, Any], dict[str, Any]]:
    """A synthetic run's inputs from ROOT/manifest.json; each file's sha256 recorded (never a real input)."""
    with open(root / "manifest.json", encoding="utf-8") as fh:
        man = json.load(fh)
    if man.get("synthetic") is not True:
        refuse(f"{root}/manifest.json does not declare synthetic: true")
    rec: dict[str, Any] = {}
    for key in ("catalogue", "determinability", "floor_table", "v0", "ld_rulings", "v12_table"):
        path = root / man[key]
        rec[key] = {"path": C.rel(path), "sha256": C.sha256_file(path)}
    for name, entry in man["registry"].items():
        path = root / entry["path"]
        got = C.sha256_file(path)
        if got != entry["npz_sha256"]:
            refuse(f"synthetic NPZ {name} has sha256 {got}, not its manifest's {entry['npz_sha256']}")
        entry["abs_path"] = str(path)
    return man, rec


def main(argv: list[str] | None = None) -> int:
    args = parse(argv)
    options = gate(args)
    t0 = time.time()
    out_dir = Path(args.out_dir).resolve()
    out_dir.mkdir(parents=True, exist_ok=True)
    if args.real:
        docs = check_real_documents()
        manifest: dict[str, Any] = {}
    else:
        manifest, docs = synthetic_inputs(Path(args.synthetic_root).resolve())
    tolerances = C.load_tolerances(args.tolerances)
    docs["tolerances"] = {"path": C.rel(args.tolerances), "sha256": C.sha256_file(args.tolerances)}

    pinned_spec = importlib.util.spec_from_file_location("lmu_reeval_pinned_env", C.REPO / C.PINNED_ENV_HELPER)
    pinned = importlib.util.module_from_spec(pinned_spec)
    sys.modules[pinned_spec.name] = pinned
    pinned_spec.loader.exec_module(pinned)
    activation = pinned.activate(prereg_path=C.PREREG_PATH, prereg_sha256=C.PREREG_SHA256, blas_threads="1")
    harness = pinned.load_harness()
    import numpy as np  # after activate(): one BLAS thread

    from juniper_recurrence._folds import build_folds, yyyymmdd_to_days
    from juniper_recurrence_model import sequence_data_from_arrays
    from juniper_recurrence_model.units.lmu_varstep import VariableStepLMUMemory

    A, B, S = _load("a"), _load("b"), _load("signals")
    runner = Runner(args, options, tolerances, manifest, docs, activation, harness, np, A, B, S, build_folds, yyyymmdd_to_days, sequence_data_from_arrays, VariableStepLMUMemory, pinned, out_dir)
    code = runner.run()
    print(f"done in {time.time() - t0:.1f} s; exit {code}")
    return code


class Runner:
    """Holds the run's state; every stage writes its partial output as soon as it is complete."""

    def __init__(self, args, options, tolerances, manifest, docs, activation, harness, np, A, B, S, build_folds, yyyymmdd_to_days, seq_from_arrays, memory_cls, pinned, out_dir) -> None:
        self.args, self.options, self.tol, self.manifest, self.docs = args, options, tolerances["values"], manifest, docs
        self.activation, self.harness, self.np, self.A, self.B, self.S = activation, harness, np, A, B, S
        self.build_folds, self.to_days, self.seq_from_arrays, self.memory_cls, self.pinned = build_folds, yyyymmdd_to_days, seq_from_arrays, memory_cls, pinned
        self.out_dir = out_dir
        self.duplicates: list[dict[str, Any]] = []
        self.values: dict[str, Any] = {}
        self.timings: dict[str, float] = {}
        self.outputs: dict[str, str] = {}
        self.cache: dict[str, Any] = {}
        want = args.values
        self.want = {f"V{i}" for i in range(14)} if want == "all" else set(want.split(","))
        self.registry = self._registry()

    # ---------------------------------------------------------------- inputs
    def _registry(self) -> dict[str, dict[str, Any]]:
        if not self.args.real:
            return self.manifest["registry"]
        paths = self.pinned.archive_paths()
        self.docs["archive"] = {k: v for k, v in paths.items() if k not in ("archive_root", "datasets_dir")}
        reg: dict[str, dict[str, Any]] = {}
        for key in ("datasets_registry", "confirmation_registry"):
            with open(paths[key], encoding="utf-8") as fh:
                for name, entry in json.load(fh).items():
                    reg[name] = {"abs_path": entry["path"], "npz_sha256": entry["npz_sha256"]}
        return reg

    def plan(self) -> dict[str, Any]:
        """The datasets each value class needs: the real lists, or the synthetic manifest's subset of them."""
        lbs = C.pooled_lookbacks(self.options)
        study = [d for d in C.STUDY_DATASETS if d in self.registry]
        conf = [d for d in C.C_DATASETS if d in self.registry]
        pooled = [p for p in C.pooled_names(lbs) if all(f"{s}_lb{C.lookback_of(p)}" in self.registry for s in C.POOLED_SOURCES)]
        if self.args.real and (len(study) != 20 or len(pooled) != len(lbs)):
            refuse(f"the registry holds {len(study)} of the 20 study datasets and {len(pooled)} pooled designs", 2)
        return {"study": study, "confirmation": conf, "pooled": pooled}

    def load_arrays(self, name: str) -> dict[str, Any]:
        """One dataset's arrays (the archive NPZ, sha256 against its registry entry), or a pooled design built from its
        four sources (ticker codes offset by 5 per source, vocabularies concatenated)."""
        np = self.np
        if name.startswith("pooled_"):
            lb = C.lookback_of(name)
            parts = [self.load_arrays(f"{s}_lb{lb}") for s in C.POOLED_SOURCES]
            out: dict[str, Any] = {}
            for split in ("train", "val", "test"):
                for base in ("X", "y", "y_reg", "date", "dt", "target_dt", "window_end_date", "observed_mask"):
                    key = f"{base}_{split}"
                    if all(key in p for p in parts):
                        out[key] = np.concatenate([p[key] for p in parts], axis=0)
                key = f"ticker_code_{split}"
                out[key] = np.concatenate([np.asarray(p[key]) + 5 * i for i, p in enumerate(parts)], axis=0).astype(np.int32)
            out["ticker_vocab"] = np.concatenate([p["ticker_vocab"] for p in parts])
            return out
        entry = self.registry[name]
        got = C.sha256_file(entry["abs_path"])
        if got != entry["npz_sha256"]:
            refuse(f"{name}: NPZ sha256 {got}, registry {entry['npz_sha256']}", 2)
        self.docs.setdefault("npz", {})[name] = got
        with np.load(entry["abs_path"], allow_pickle=False) as z:
            return {k: z[k] for k in z.files}

    # ---------------------------------------------------------------- comparison
    def dup(self, value: str, key: str, a: Any, b: Any, tol_key: str) -> bool:
        ok, diff = C.compare(a, b, self.tol[tol_key])
        blocking = bool(self.tol[tol_key].get("blocking", True))
        self.duplicates.append({"value": value, "key": key, "tolerance": tol_key, "a": a, "b": b, "agree": ok, "diff": diff, "blocking": blocking})
        return ok or not blocking

    def partial(self, stage: str, obj: Any) -> None:
        self.outputs[f"partial/{stage}.json"] = C.write_json(self.out_dir / "partial" / f"{stage}.json", obj)

    # ---------------------------------------------------------------- stages
    def run(self) -> int:
        plan = self.plan()
        self.values["v0"] = self.stage_v0()
        if "V1" in self.want:
            self.values["sesoi_u2"] = self.stage_v1()
        if self.want & {"V2", "V3", "V4", "V5", "V6", "V7", "V10", "V11"}:
            self.stage_pools_and_v2(plan)
        if "V7" in self.want or self.want & {"V8", "V9"}:
            self.values["idiosyncratic_share"] = self.stage_v7(plan)
        if "V3" in self.want:
            self.values["p_h"] = self.stage_v3(plan)
        if self.want & {"V4", "V5", "V6"}:
            self.stage_v4_v5_v6(plan)
        if self.want & {"V8", "V9"}:
            self.stage_v8_v9()
        if "V12" in self.want:
            self.values["lists_l5_2_7"] = self.stage_v12()
        if self.want & {"V10", "V11"}:
            self.stage_fit(plan)
        if "V13" in self.want:  # VALUES_SPEC.txt G6: V0 first, V9 after V7 and V8, V13 last
            self.values["levels"] = self.stage_v13()
        return self.finish()

    def stage_v0(self) -> dict[str, Any]:
        path = (C.REPO / C.INPUTS["v0"][0]) if self.args.real else (Path(self.args.synthetic_root).resolve() / self.manifest["v0"])
        with open(path, encoding="utf-8") as fh:
            v0 = json.load(fh)
        out = {"count": v0["V0"], "lane": v0.get("lane"), "utc": v0.get("utc"), "agreement": v0.get("agreement"), "source": C.rel(path), "sha256": C.sha256_file(path)}
        self.values["count_l5_12_3k"] = out
        self.partial("v0", out)
        return out

    def stage_v1(self) -> dict[str, Any]:
        o = self.options
        out = {}
        for h in C.GRID:
            a = self.A.sesoi_u2_a(h, o["param_sharpe_a"], o["param_delta_s2_a"], o["param_sessions_per_year"])
            b, _exact = self.B.sesoi_u2_b(h, o["param_sharpe_a"], o["param_delta_s2_a"], o["param_sessions_per_year"])
            out[str(h)] = a if self.dup("V1", f"h{h}", a, b, "V1") else None
        self.cache["u2_exact"] = {h: self.B.sesoi_u2_b(h, o["param_sharpe_a"], o["param_delta_s2_a"], o["param_sessions_per_year"])[1] for h in C.GRID}
        self.partial("v1", out)
        return out

    def stage_pools_and_v2(self, plan: dict[str, Any]) -> None:
        """Pools, folds (A against B, exactly), y_h, blocks and m_h per (dataset, h); kept for V3, V7 and the fits."""
        np = self.np
        t0 = time.time()
        m_h: dict[str, Any] = {}
        self.cache["pools"] = {}
        # folds at every h for every dataset (the fits read q at every h on all twenty: V11); m_h only where V2 asks
        need = {d: list(C.GRID) for d in plan["study"] + plan["pooled"]}
        for name, horizons in need.items():
            t_ds = time.process_time()
            arrays = self.load_arrays(name)
            pa = self.A.pool_a(arrays, self.seq_from_arrays)
            pb = self.B.pool_b(arrays)
            same_pool = all(np.array_equal(pa[k], pb[k]) for k in ("y1", "date", "ticker"))
            self.dup("V2", f"{name}|pool", bool(same_pool), True, "V2_blocks")
            entry = {"y1": pa["y1"], "date": pa["date"], "ticker": pa["ticker"], "lookback": pa["lookback"], "folds": {}, "vocab": [str(v) for v in arrays.get("ticker_vocab", [])], "target_dt": pa["target_dt"]}
            entry["dt"] = np.asarray(pa["seq"].dt, dtype=float)
            for h in horizons:
                fa = self.A.folds_a(pa, h, self.build_folds, self.to_days)
                fb = self.B.folds_b(pb, h)
                same = len(fa) == len(fb) and all(np.array_equal(x["train"], y["train"]) and np.array_equal(x["eval"], y["eval"]) for x, y in zip(fa, fb))
                self.dup("V2", f"{name}|h{h}|folds", bool(same), True, "V2_blocks")
                ba = self.A.blocks_a(pa, fa, h)
                bb = self.B.blocks_b(pb, fb, h)
                same_b = all(sorted(x) == sorted(y) and all(list(x[t]) == [blk[0] for blk in y[t]] for t in x) for x, y in zip(ba, bb))
                self.dup("V2", f"{name}|h{h}|blocks", bool(same_b), True, "V2_blocks")
                entry["folds"][h] = fa
                if h == 1 or name in plan["confirmation"] or name in plan["pooled"]:
                    ra = self.A.m_h_a(pa, fa, h, self.options["p14_mh_unit"])
                    rb = self.B.m_h_b(pb, fb, h, self.options["p14_mh_unit"])
                    b_val = rb["m_h"]
                    if self.args.test_inject_disagreement == "V2" and b_val is not None:
                        b_val = b_val * (1 + 1e-6)
                    ok = self.dup("V2", f"{name}|h{h}", ra["m_h"], b_val, "V2") and ra["n_terms"] == rb["n_terms"]
                    m_h.setdefault(name, {})[str(h)] = {"m_h": ra["m_h"] if ok else None, "n_terms": ra["n_terms"], "n_scored_blocks": ra["n_scored_blocks"]}
            self.cache["pools"][name] = entry
            if name.startswith("pooled_"):
                # R14: the pooled pool's source and ticker order (load_arrays concatenates C.POOLED_SOURCES in order,
                # each source's vocabulary in its own order, codes offset by 5 per source); R9c: the tickers whose
                # pool-row dates differ from the pool's union (the common arm's copies differ there)
                self.docs.setdefault("pooled_pool", {})[name] = {"sources_in_order": [f"{s}_lb{C.lookback_of(name)}" for s in C.POOLED_SOURCES], "ticker_order": entry["vocab"], "code_offset_per_source": 5, "tickers_whose_dates_differ": self.S.tickers_dates_differ(entry["ticker"], entry["date"], entry["vocab"])}
            self.timings.setdefault("v2_dataset_cpu_s", {})[name] = {"cpu_s": time.process_time() - t_ds, "rows": int(len(entry["ticker"]))}
            del arrays, pa, pb
        self.values["m_h"] = m_h
        self.timings["pools_folds_v2_s"] = time.time() - t0
        self.partial("v2", m_h)

    def _x(self, name: str) -> Any:
        """One dataset's windows X (float64), reloaded on demand so that one dataset's X is in memory at a time."""
        if self.cache.get("x_name") != name:
            self.cache.pop("x", None)
            arrays = self.load_arrays(name)
            self.cache["x"] = self.np.asarray(self.A.pool_a(arrays, self.seq_from_arrays)["seq"].X, dtype=float)
            self.cache["x_name"] = name
            del arrays
        return self.cache["x"]

    def stage_v7(self, plan: dict[str, Any]) -> dict[str, Any]:
        """The pooled design's returns matrix (dates where all its tickers have a row), per P4's options."""
        np = self.np
        o = self.options
        out: dict[str, Any] = {}
        groups = [plan["pooled"]] if o["p4_lookback_combination"] == "union_of_lookbacks" else [[p] for p in plan["pooled"]]
        for group in groups:
            label = "+".join(group)
            horizons = (1,) if o["p4_returns"] == "y1_daily" else C.GRID
            res: dict[str, Any] = {}
            for h in horizons:
                mats = []
                for name in group:
                    e = self.cache["pools"][name]
                    rows = np.arange(len(e["ticker"]))
                    if o["p4_dates"] == "training_rows":
                        rows = np.unique(np.concatenate([f["train"] for f in e["folds"][1]]))
                    vals = e["y1"] if h == 1 else self.A.yh_a(e, h)
                    if h > 1:
                        starts = np.unique(np.concatenate([np.concatenate(list(per.values())) for per in self.A.blocks_a(e, e["folds"][h], h)]))
                        rows = np.intersect1d(rows, starts)
                    mats.append(_returns_matrix(np, e["date"][rows], e["ticker"][rows], vals[rows]))
                mat = np.concatenate(mats, axis=0)
                ra = self.A.share_a(mat, o["p4_estimator"])
                rb = self.B.share_b(mat, o["p4_estimator"])
                b_val = rb["share"] * (1 + 1e-6) if self.args.test_inject_disagreement == "V7" else rb["share"]
                ok = self.dup("V7", f"{label}|h{h}", ra["share"], b_val, "V7")
                res[str(h)] = {**ra, "share": ra["share"] if ok else None}
            out[label] = res
        self.partial("v7", out)
        return out

    def _share_for_pes(self) -> float | None:
        """The share V8 and V9 multiply by: one value (a single pooled look-back or the union, at h 1 daily)."""
        shares = self.values.get("idiosyncratic_share") or {}
        vals = [r["1"]["share"] for r in shares.values() if "1" in r]
        if len(vals) != 1 or vals[0] is None:
            return None
        return vals[0]

    def stage_v3(self, plan: dict[str, Any]) -> dict[str, Any]:
        """p_h per V3 unit: signals saved once per distinct signal, counted by both paths."""
        np = self.np
        o = self.options
        cells = sorted((c for c in C.cells_v3(o) if c["dataset"] in self.cache["pools"]), key=lambda c: c["dataset"])
        if self.args.test_cells_configs is not None:
            keep_cfg = set(self.args.test_cells_configs.split(","))
            cells = [c for c in cells if c["config"] in keep_cfg]
        if self.args.test_cells_max_h is not None:
            cells = [c for c in cells if c["h"] <= self.args.test_cells_max_h]
        if self.args.test_cells_limit is not None:
            kept, seen = [], {}
            for c in cells:
                seen[c["block"]] = seen.get(c["block"], 0) + 1
                if seen[c["block"]] <= self.args.test_cells_limit:
                    kept.append(c)
            cells = kept
        n_draws = int(o["n_draws"])
        level = C.level_index(o["p5_draws"])
        sig_dir = self.out_dir / "signals"
        sig_dir.mkdir(parents=True, exist_ok=True)
        results: dict[str, Any] = {}
        done_signals: dict[tuple, dict[str, Any]] = {}
        t0 = time.time()
        for cell in cells:
            if not cell["prepared"]:
                results[_cell_key(cell)] = {"p_h": None, "not_prepared": f"{cell['config']}: no feature builder (every E5 predictor has one since lane L5VC6)"}
                continue
            sig_key = cell["signal"] + (cell["h"],)
            t_sig = time.process_time()
            if sig_key not in done_signals:
                done_signals[sig_key] = self._make_signal(cell, n_draws, level, sig_dir)
                done_signals[sig_key]["signal_cpu_s"] = time.process_time() - t_sig
            sig = done_signals[sig_key]
            e = self.cache["pools"][cell["dataset"]]
            folds = e["folds"][cell["h"]]
            with np.load(sig["path"], allow_pickle=False) as z:
                by_fold = [z[f"f{k}"] for k in range(len(folds))]
            evs = [f["eval"] for f in folds]
            t_a = time.process_time()
            ra = self.A.p_h_a(by_fold, evs, e, folds, cell["h"])
            t_b = time.process_time()
            pb_pool = {"ticker": e["ticker"], "date": e["date"], "y1": e["y1"], "lookback": e["lookback"]}
            rb = self.B.p_h_b(by_fold, evs, pb_pool, folds, cell["h"])
            t_e = time.process_time()
            self.timings.setdefault("v3_unit_cpu_s", []).append({"unit": _cell_key(cell), "rows": int(len(e["ticker"])), "signal": sig.get("signal_cpu_s"), "path_a": t_b - t_a, "path_b": t_e - t_b})
            ok = self.dup("V3", _cell_key(cell), ra["p_h"], rb["p_h"], "V3") and ra["changes"] == rb["changes"]
            results[_cell_key(cell)] = {"p_h": ra["p_h"] if ok else None, "pairs_per_draw": ra["pairs_per_draw"], "n_draws": ra["n_draws"], "signal_file": sig["file"], "signal_sha256": sig["sha256"], "lag1_autocorr": sig["lag1"], "seed": sig["seed"], "memory_check": sig.get("memory_check"), "e5_feature": sig.get("e5_feature"), "tickers_whose_dates_differ": sig.get("tickers_whose_dates_differ"), "construction": sig.get("construction")}
        self.timings["v3_s"] = time.time() - t0
        self.timings["v3_units"] = len(cells)
        self.partial("v3", results)
        return results

    def _make_signal(self, cell: dict[str, Any], n_draws: int, level: int, sig_dir: Path) -> dict[str, Any]:
        """One distinct signal's draws (per fold, at the fold's eval rows), saved as an NPZ both paths read."""
        np, S, o = self.np, self.S, self.options
        e = self.cache["pools"][cell["dataset"]]
        h = cell["h"]
        folds = e["folds"][h]
        evs = [f["eval"] for f in folds]
        trs = [f["train"] for f in folds]
        block, cfg_name, ds, structure, _arm = cell["signal"]
        seed: dict[str, Any] = {"entropy": C.ENTROPY_PRIMARY}
        info: dict[str, Any] = {}
        if cfg_name in C.E5_PREDICTORS:
            # R9: an E5 predictor's own in-span structure, a random direction of its own feature vector (L5-7.7),
            # standardized per ticker after the arm's averaging (L5V-Q4 A, L5V-Q5 A). Lane L5VC6 (draft v0.3 rev6):
            # the idiosyncratic arm by the predictor's fit unit (ruling L5V-Q13 B: one shared direction over the
            # date-demeaned columns for a pooled unit, one per ticker for a per-ticker one); the column scaling by
            # ruling L5V-Q12 A (T3.4's (iii) and (iv) on fold k's training rows); no sign drawn for T3.1 (i) and T3.3's
            # two statistics (L5-7.7); T3.4's builders (L5-7.4 (a), (b))
            pspec = C.E5_PREDICTORS[cfg_name]
            x_raw = self._x(ds)
            ret_window = self.harness.transform_features(x_raw, "returns_min")[:, :, 0]
            if pspec["builder"] == "returns_min_memory":
                cfg = C.CONFIGS["returns_min"]
                xt = self.harness.transform_features(x_raw, cfg["features"])
                mask = S.memory_column_mask(xt.shape[2], cfg["d"], S.allowed_feature_columns(cfg["features"], None))
                feats_by_fold = [self.harness._BlockCache(xt, e["dt"]).block(cfg["d"], S.theta_for_fold(e["dt"], tr), cfg["alignment"], None) for tr in trs]
                info["memory_check"] = S.check_memory_against_model_api(S_aligned(np, xt, cfg["alignment"]), e["dt"], cfg["d"], S.theta_for_fold(e["dt"], trs[0]), self.harness, self.memory_cls)
            else:
                source = (e["ticker"] // C.POOLED_CODE_OFFSET) if ds.startswith("pooled_") else None
                feats = S.e5_feature_matrix(cfg_name, ret_window, e["ticker"], e["date"], o.get("e5_t33_xs_feature"), x_raw=x_raw, target_dt=e["target_dt"], source=source)
                feats_by_fold = [feats] * len(trs)
                mask = np.ones(feats.shape[1], dtype=bool)
            del x_raw, ret_window
            if cell["arm"] == "idiosyncratic":
                arm = C.idiosyncratic_construction(cfg_name, o["g4_pooled_idiosyncratic_arm"])
            elif cell["arm"] == "common":
                arm = "common"
            else:
                arm = "idiosyncratic" if o["g4_direction_sharing"] == "independent_per_ticker" else "shared"
            scaling = C.e5_column_scaling(cfg_name, o["g4_column_scaling"])
            keys = [C.seed_key(block, C.config_index(cfg_name), C.dataset_index(ds), "in_span", cell["arm"], level, r) for r in range(n_draws)]
            by_fold = S.in_span_signal(feats_by_fold, trs, evs, e["ticker"], mask, keys, C.ENTROPY_PRIMARY, o["g4_signal_standardization"], scaling, arm=arm, date=e["date"], fixed_sign=pspec["fixed_sign"])
            seed["keys_first_last"] = [keys[0], keys[-1]] if pspec["fixed_sign"] is None else None
            info["e5_feature"] = {"predictor": cfg_name, "columns": int(feats_by_fold[0].shape[1]), "definition": pspec["feature"]}
            info["construction"] = {"arm": arm, "fit_unit": pspec["fit_unit"], "column_scaling": scaling, "fixed_sign": pspec["fixed_sign"]}
            if arm == "common":
                info["tickers_whose_dates_differ"] = S.tickers_dates_differ(e["ticker"], e["date"], e.get("vocab"))
        elif structure == "iid":
            keys = [C.seed_key(block, C.config_index(cfg_name), C.dataset_index(ds), "iid", cell["arm"], level, r) for r in range(n_draws)]
            by_fold = S.iid_signal(evs, len(e["ticker"]), keys, C.ENTROPY_PRIMARY)
            seed["keys_first_last"] = [keys[0], keys[-1]]
        elif structure == "o3":
            r_t = self.harness.transform_features(self._x(ds), "returns_min")[:, -1, 0]
            by_fold = S.o3_signal(r_t, e["ticker"], evs, o["g4_signal_standardization"])
            seed["keys_first_last"] = None
        else:
            base_cfg = cfg_name.replace("_d32", "")
            spec = dict(C.CONFIGS[base_cfg])
            d = 32 if cfg_name.endswith("_d32") else spec["d"]
            features = "logrel" if structure == "representation" else spec["features"]
            rulings = self._ld_rulings().get(ds) if not ds.startswith("pooled_") else None
            allowed = S.allowed_feature_columns(features, rulings)
            xt = self.harness.transform_features(self._x(ds), features)
            mask = S.memory_column_mask(xt.shape[2], d, allowed)
            memories = []
            for tr in trs:
                theta = S.theta_for_fold(e["dt"], tr)
                if d == 32:
                    memories.append(self._ref_cache(xt, e["dt"]).block(d, theta, spec["alignment"], None))
                else:
                    memories.append(self.harness._BlockCache(xt, e["dt"]).block(d, theta, spec["alignment"], None))
            if d != 32:
                info["memory_check"] = S.check_memory_against_model_api(S_aligned(np, xt, spec["alignment"]), e["dt"], d, S.theta_for_fold(e["dt"], trs[0]), self.harness, self.memory_cls)
            # the pooled arms are fixed by L5-7.9 (c) (the idiosyncratic one by ruling L5V-Q13 B and the configuration's
            # fit unit: lane L5VC6); elsewhere a multi-ticker dataset's direction per gap L5VP-G4 (d)
            default_arm = "idiosyncratic" if o["g4_direction_sharing"] == "independent_per_ticker" else "shared"
            if cell["arm"] == "idiosyncratic":
                arm = C.idiosyncratic_construction(base_cfg, o["g4_pooled_idiosyncratic_arm"])
            else:
                arm = {"common": "common"}.get(cell["arm"], default_arm)
            info["construction"] = {"arm": arm, "fit_unit": C.fit_unit(base_cfg) if cell["arm"] in ("idiosyncratic", "common") else None, "column_scaling": o["g4_column_scaling"], "fixed_sign": None}
            st_index = "in_span" if structure in ("in_span", "representation") else structure
            if arm == "common":
                info["tickers_whose_dates_differ"] = S.tickers_dates_differ(e["ticker"], e["date"], e.get("vocab"))
            keys = [C.seed_key(block, C.config_index(base_cfg), C.dataset_index(ds), st_index if structure != "representation" else "representation", cell["arm"] if structure != "representation" else "logrel_input", level, r) for r in range(n_draws)]
            by_fold = S.in_span_signal(memories, trs, evs, e["ticker"], mask, keys, C.ENTROPY_PRIMARY, o["g4_signal_standardization"], o["g4_column_scaling"], nonlinear=(structure == "non_linear"), arm=arm, date=e["date"])
            seed["keys_first_last"] = [keys[0], keys[-1]]
            info["allowed_columns"] = [S.FEATURE_NAMES[i] if features in ("raw", "logrel") else i for i in allowed]
        fname = "sig_" + "_".join(str(x) for x in cell["signal"]) + f"_h{h}.npz"
        path = sig_dir / fname.replace("|", "-").replace("/", "-")
        np.savez(path, **{f"f{k}": arr for k, arr in enumerate(by_fold)})
        return {"path": str(path), "file": C.rel(path), "sha256": C.sha256_file(path), "lag1": S.lag1_autocorr(by_fold), "seed": seed, **info}

    def _ld_rulings(self) -> dict[str, Any]:
        if "ld" not in self.cache:
            path = (C.REPO / C.INPUTS["ld_rulings"][0]) if self.args.real else (Path(self.args.synthetic_root).resolve() / self.manifest["ld_rulings"])
            with open(path, encoding="utf-8") as fh:
                self.cache["ld"] = json.load(fh)["rulings"]
        return self.cache["ld"]

    def _ref_cache(self, xt: Any, dt: Any) -> Any:
        """N3's reference memory for block D (the L0 note's N8 path)."""
        if "n8" not in self.cache:
            # The L0 checks module would activate() a second copy of the pinned helper, which refuses once the model is
            # imported; it is loaded here and handed this run's activation record and numpy instead (its env() then
            # returns that record), and the N8 module is handed the checks module, as its own env() would.
            checks_path = C.REPO / "util" / "ad-hoc" / "2026-12-03_lmu_reeval_l0_checks.py"
            cspec = importlib.util.spec_from_file_location("lmu_reeval_l0_checks", checks_path)
            checks = importlib.util.module_from_spec(cspec)
            sys.modules[cspec.name] = checks
            cspec.loader.exec_module(checks)
            if checks.PREREG_SHA256 != C.PREREG_SHA256:
                refuse("the L0 checks module was written against another pre-registration", 2)
            checks._ENV.update(record=self.activation, pinned=self.pinned)
            checks.np = self.np
            spec = importlib.util.spec_from_file_location("lmu_reeval_l0_n8_recompute", C.REPO / C.N8_HELPER)
            mod = importlib.util.module_from_spec(spec)
            sys.modules[spec.name] = mod
            spec.loader.exec_module(mod)
            mod.C, mod.np = checks, self.np
            self.cache["n8"] = mod
            self.cache["n8_mats"] = {}
            self.docs["n8_helper"] = {"path": C.N8_HELPER, "sha256": C.sha256_file(C.REPO / C.N8_HELPER), "checks_sha256": C.sha256_file(checks_path)}
        return self.cache["n8"].make_ref_cache(self.harness, xt, dt, self.cache["n8_mats"])

    def stage_v4_v5_v6(self, plan: dict[str, Any]) -> None:
        o = self.options
        c = o["param_cost_round_trip"]
        u2_exact = self.cache.get("u2_exact") or {h: self.B.sesoi_u2_b(h, o["param_sharpe_a"], o["param_delta_s2_a"], o["param_sessions_per_year"])[1] for h in C.GRID}
        u2_float = self.values.get("sesoi_u2") or {}
        m_h = self.values.get("m_h", {})
        u1, u1half, u5 = {}, {}, {}
        for key, r in (self.values.get("p_h") or {}).items():
            ds, h = key.split("|")[2], int(key.split("|")[-1][1:])
            m = (m_h.get(ds) or {}).get(str(h), {}).get("m_h")
            if r.get("p_h") is None or m is None:
                u1[key] = None
                continue
            a = self.A.sesoi_u1_a(c, r["p_h"], m)
            b, bq = self.B.sesoi_u1_b(c, r["p_h"], m)
            u1[key] = a if self.dup("V4", key, a, b, "V4") else None
            if u1[key] is not None and u2_float.get(str(h)) is not None:
                a5 = self.A.sesoi_u5_a(a, u2_float[str(h)])
                b5, _ = self.B.sesoi_u5_b(bq, u2_exact[h])
                u5[key] = a5 if self.dup("V6", key, a5, b5, "V6") else None
        e4 = [(d, 1) for d in plan["study"]] + [(d, h) for d in plan["confirmation"] for h in C.GRID[1:]]
        lit = [(p, h) for p in plan["pooled"] for h in C.GRID]
        for ds, h in e4 + lit:
            m = (m_h.get(ds) or {}).get(str(h), {}).get("m_h")
            if m is None:
                continue
            a = self.A.sesoi_u1_half_a(c, m)
            b, bq = self.B.sesoi_u1_half_b(c, m)
            key = f"{ds}|h{h}|{'pr54' if ds.startswith('pooled_') else 'e4'}"
            u1half[key] = a if self.dup("V5", key, a, b, "V5") else None
            if u1half[key] is not None and u2_float.get(str(h)) is not None and not ds.startswith("pooled_"):
                a5 = self.A.sesoi_u5_a(a, u2_float[str(h)])
                b5, _ = self.B.sesoi_u5_b(bq, u2_exact[h])
                u5[key] = a5 if self.dup("V6", key, a5, b5, "V6") else None
        self.values["sesoi_u1"], self.values["sesoi_u1_half"], self.values["sesoi_u5"] = u1, u1half, u5
        self.values["sesoi_u5_volatility"] = o["param_delta_3"]
        self.partial("v4_v5_v6", {"sesoi_u1": u1, "sesoi_u1_half": u1half, "sesoi_u5": u5})

    def _json(self, key: str) -> Any:
        path = (C.REPO / C.INPUTS[key][0]) if self.args.real else (Path(self.args.synthetic_root).resolve() / self.manifest[key])
        with open(path, encoding="utf-8") as fh:
            return json.load(fh)

    def stage_v8_v9(self) -> None:
        v0 = self.values["v0"]["count"]
        if v0 != 0:
            self.values["pes"] = self.values["c3_16"] = {"refused": f"V0 = {v0}: the reading of L5-12.3 (k) goes to the Overtoad before any PES value"}
            return
        share = self._share_for_pes()
        if share is None:
            self.values["pes"] = self.values["c3_16"] = {"refused": "no single idiosyncratic share (V7) agreed by both paths: V8 and V9 wait on it (open points P4, P7)"}
            return
        det = self._json("determinability")
        if self.args.real:  # L5-2.3's table (way (iv)) first: every cell's class and counts, else no PES at all
            for kind, rows in C.WAY_IV.items():
                for h, (eff, grp) in zip(C.GRID, rows):
                    row = det["pes_by_h_kind"].get(f"{h}|{kind}")
                    if row is None or (row.get("class"), row["effects"], row["groups"]) != (C.WAY_IV_CLASS, eff, grp):
                        refuse(f"determinability {h}|{kind} is {None if row is None else (row.get('class'), row['effects'], row['groups'])}, not way (iv)'s (2, {eff}, {grp})", 2)
            self.docs["way_iv_check"] = "24 cells equal L5-2.3's table"
        else:
            self.docs["way_iv_check"] = "skipped: synthetic determinability"
        catalog = self._json("catalogue")
        # line L1's own recorded share, reported beside V7's and never used (VALUES_SPEC.txt V7)
        if isinstance(self.values.get("idiosyncratic_share"), dict):
            self.values["idiosyncratic_share"]["l1_recorded_beside_never_used"] = catalog.get("idiosyncratic_share")
        effects = {eff["id"]: eff for src in catalog["sources"] for eff in (src.get("effects") or [])}
        pa = self.A.pes_a(det, effects, share, self.options)
        pb = self.B.pes_b(det, catalog, share, self.options)
        del catalog
        pes, c316 = {}, {}
        for cell, ra in pa.items():
            rb = pb[cell]
            counts_ok = self.dup("V8", f"{cell}|counts", [ra["class"], ra["effects"], ra["groups"]], [rb["class"], rb["effects"], rb["groups"]], "V8_counts")
            ids_ok = self.dup("V8", f"{cell}|ids", ra["counted_effect_ids"], rb.get("counted_effect_ids"), "V8_counts")
            for eid, er in (rb.get("effect_r2") or {}).items():
                listed = next((v["r2"] for v in det["pes_by_h_kind"][cell]["counted_values_listed_never_a_median"].values() if v["effect"] == eid), None)
                self.dup("V8", f"{cell}|{eid}|r2({er['route']})", listed, er["r2"], "V8_effect_r2")
            b_pes = rb.get("pes")
            if self.args.test_inject_disagreement == "V8" and b_pes is not None:
                b_pes = b_pes + 1e-6
            ok = self.dup("V8", cell, ra["pes"], b_pes, "V8") and counts_ok and ids_ok
            # identity_ambiguous: path B's listing of the source pairs joined only through P3-6's ambiguous case
            # (protocol_part3.md P3-6: "Each ambiguous case is listed"; L5VR6B-4, L5VR6B2-4): a count and source ids, no value
            pes[cell] = {**{k: ra[k] for k in ("class", "effects", "groups", "counted_effect_ids", "kind_mix", "n_values")}, "pes": ra["pes"] if ok else None, "reading": "multiplied (L5D-Q9)" if ra["c3_16_members"] else "as mapped", "identity_ambiguous": rb.get("identity_ambiguous")}
            if ra["c3_16_members"]:
                ok9 = self.dup("V9", cell, ra["pes_as_mapped"], rb.get("pes_as_mapped"), "V9")
                for ma, mb in zip(sorted(ra["c3_16_members"], key=lambda m: m["effect"]), sorted(rb["c3_16_members"], key=lambda m: m["effect"])):
                    self.dup("V9", f"{cell}|{ma['effect']}|multiplied", ma["multiplied"], mb["multiplied"], "V9")
                c316[cell] = {"pes_as_mapped": ra["pes_as_mapped"] if ok9 else None, "members": ra["c3_16_members"], "share": share}
        self.values["pes"], self.values["c3_16"] = pes, c316
        self.partial("v8_v9", {"pes": pes, "c3_16": c316})

    def stage_v12(self) -> dict[str, Any]:
        spec = self.options["g8_v12_match"].split(":", 1)[1]
        path = Path(spec) if Path(spec).is_absolute() else (C.REPO / spec)
        got = C.sha256_file(path)
        if self.args.real and (C.rel(path) != C.INPUTS["v12_table"][0] or got != C.INPUTS["v12_table"][1]):
            refuse(f"V12's table {C.rel(path)} (sha256 {got}) is not the pinned {C.INPUTS['v12_table'][0]} ({C.INPUTS['v12_table'][1]}) (R16)")
        with open(path, encoding="utf-8") as fh:
            table = json.load(fh)
        self.docs["v12_table"] = {"path": C.rel(path), "sha256": got}
        rows, targets = v12_table_rows(table)
        catalog = self._json("catalogue")
        la = self.A.v12_lists_a(catalog, rows, C.GRID, targets)
        lb = self.B.v12_lists_b(catalog, rows, C.GRID, targets)
        del catalog
        out = {k: (v if self.dup("V12", k, v, lb.get(k), "V12") else None) for k, v in la.items()}
        # VALUES_SPEC V12 (lane L5V12C's U1 as lane L5Q12C corrected it): each T3.3 list prints L5-7.3's statement
        self.values["lists_l5_2_7_t33_statement"] = {t: V12_T33_STATEMENT for t in targets if t.startswith("T3.3")}
        self.partial("v12", out)
        return out

    def stage_v13(self) -> dict[str, Any]:
        u2 = self.values.get("sesoi_u2") or {}
        pes = self.values.get("pes") or {}
        c316 = self.values.get("c3_16") or {}
        out = {}
        for key, u1 in (self.values.get("sesoi_u1") or {}).items():
            h = key.split("|")[-1][1:]
            vals = [x for x in (u1, u2.get(h)) if x is not None]
            vals += [r["pes"] for cell, r in pes.items() if isinstance(r, dict) and cell.startswith(f"{h}|") and r.get("pes") is not None and r["pes"] > 0]
            vals += [r["pes_as_mapped"] for cell, r in c316.items() if isinstance(r, dict) and cell.startswith(f"{h}|") and r.get("pes_as_mapped") is not None and r["pes_as_mapped"] > 0]
            la = self.A.levels_a(vals, C.BASE_GRID)
            lb = self.B.levels_b(vals, C.BASE_GRID)
            ok = self.dup("V13", key, la["levels"], lb["levels"], "V13") and la["dropped_equal_to_base"] == lb["dropped_equal_to_base"]
            out[key] = la if ok else None
        self.partial("v13", out)
        return out

    # ---------------------------------------------------------------- fits (V10, V11): two processes (R17)
    def stage_fit(self, plan: dict[str, Any]) -> None:
        np = self.np
        t0 = time.time()
        datasets = plan["study"] + plan["pooled"]
        arrays: dict[str, Any] = {"schema": np.array(FIT_SCHEMA_IN)}
        meta = []
        floor = self._floor_table()
        arrays.update(floor_nu=np.asarray(floor["nu"], dtype=float), floor_h=np.asarray(floor["h"], dtype=np.int64), floor_vals=np.asarray([floor["floor"][str(h)] for h in floor["h"]], dtype=float), floor_source=np.array(floor["source"]))
        for i, name in enumerate(datasets):
            e = self.cache["pools"][name]
            order = np.lexsort((e["date"], e["ticker"]))
            inv = np.empty_like(order)
            inv[order] = np.arange(len(order))
            ret = self.harness.transform_features(self._x(name), "returns_min")[:, :, 0]
            past = ret[:, ::-1][:, :23]
            arrays[f"d{i}_ticker"] = e["ticker"][order].astype(np.int32)
            arrays[f"d{i}_date"] = e["date"][order].astype(np.int32)
            arrays[f"d{i}_y1"] = e["y1"][order].astype(float)
            arrays[f"d{i}_past"] = past[order].astype(float)
            horizons = sorted(e["folds"])
            for h in horizons:
                for k, f in enumerate(e["folds"][h]):
                    arrays[f"d{i}_h{h}_f{k}_train"] = np.sort(inv[f["train"]]).astype(np.int64)
                    arrays[f"d{i}_h{h}_f{k}_eval"] = np.sort(inv[f["eval"]]).astype(np.int64)
            pooled_sources = None
            if name.startswith("pooled_"):
                lb = C.lookback_of(name)
                pooled_sources = [[f"{s}_lb{lb}", sym] for s in C.POOLED_SOURCES for sym in self.cache["pools"][f"{s}_lb{lb}"]["vocab"]] if all(f"{s}_lb{lb}" in self.cache["pools"] for s in C.POOLED_SOURCES) else None
            meta.append({"name": name, "index": i, "lookback": e["lookback"], "tickers": e["vocab"], "horizons": horizons, "role": "pooled" if name.startswith("pooled_") else "study", "pooled_sources": pooled_sources})
        o = self.options
        fit_opts = {k: o[k] for k in ("p8a_fit_unit", "p8b_b_rule", "p8b_b_and_2b", "p8c_table_read", "p8d_pool_nf", "p8e_pooled_fits", "g1_garch_convention", "g2_har_variant", "g2_h1_target", "g3_har_pooling")}
        fit_opts.update(p8b_B=int(o["p8b_B"]), seed_entropy=C.ENTROPY_PRIMARY, delta_3=float(o["param_delta_3"]), qlike_floor_fraction=0.01)
        arrays["datasets_json"] = np.array(json.dumps(meta))
        arrays["options_json"] = np.array(json.dumps(fit_opts))
        inp = self.out_dir / "fit_inputs.npz"
        np.savez(inp, **arrays)
        inp_sha = C.sha256_file(inp)
        self.outputs["fit_inputs.npz"] = inp_sha
        env = {k: v for k, v in os.environ.items() if not k.startswith("PYTHON")}
        env.update(PYTHONDONTWRITEBYTECODE="1", OPENBLAS_NUM_THREADS="1", OMP_NUM_THREADS="1", MKL_NUM_THREADS="1")
        only = "both" if {"V10", "V11"} <= self.want else ("nf" if "V10" in self.want else "q")
        # R17: the GARCH(1,1) process (JuniperCascor1, ruling L5V-Q10), then, for V11, the HAR process (JuniperRecurrence);
        # one at a time (the driver and one fit process: two of the three processes allowed)
        runs = [("garch", self.args.garch_python, SIBLINGS["fit_garch"], ["fit", "--only", only], "garch_outputs.json")]
        if "V11" in self.want:
            runs.append(("har", self.args.fit_python, SIBLINGS["fit"], [], "har_outputs.json"))
        outs: dict[str, Any] = {}
        for role, python, script, extra, out_name in runs:
            outp = self.out_dir / out_name
            t_role = time.time()
            proc = subprocess.run([python, "-B", "-s", str(HERE / script), *extra, "--inputs", str(inp), "--inputs-sha256", inp_sha, "--out", str(outp)], env=env, capture_output=True, text=True, check=False)
            self.timings[f"fit_{role}_subprocess_s"] = time.time() - t_role
            (self.out_dir / f"fit_{role}_stderr.txt").write_text(proc.stderr[-20000:], encoding="utf-8")
            if proc.returncode != 0:
                self.values["nf_h"] = self.values["q"] = {"failed": f"the {role} fit process exited {proc.returncode}; see fit_{role}_stderr.txt"}
                return
            with open(outp, encoding="utf-8") as fh:
                outs[role] = json.load(fh)
            self.outputs[out_name] = C.sha256_file(outp)
            if outs[role]["inputs"]["sha256_read"] != inp_sha:
                refuse(f"the {role} fit process read other inputs than the driver wrote", 3)
            self.docs[f"fit_env_{role}"] = outs[role].get("env")
        self.timings["fit_subprocesses_s"] = time.time() - t0
        self._compare_nf(outs["garch"])
        if "V11" in self.want:
            self._compare_q(outs["garch"], outs["har"])

    def _floor_table(self) -> dict[str, Any]:
        path = (C.REPO / C.INPUTS["vol_truth"][0]) if self.args.real else (Path(self.args.synthetic_root).resolve() / self.manifest["floor_table"])
        with open(path, encoding="utf-8") as fh:
            data = json.load(fh)
        table = data["floor_table"]
        return {"nu": table["nu"], "h": table["h"], "floor": table["floor"], "source": f"{C.rel(path)} sha256 {C.sha256_file(path)}"}

    def _same_function_ok(self, value: str, key: str, sf: Any) -> bool:
        """R11: the two paths maximize ONE function at both estimates: each path's likelihood at the other's estimate
        reproduces the other's reported maximum within the fit's loglik tolerance (recorded as two duplicates)."""
        if not isinstance(sf, dict):
            return False
        tol = "V10_loglik" if value == "V10" else "V11_garch_loglik"
        ok_a = self.dup(value, f"{key}|same_function_at_a", sf.get("a_reported_at_a"), sf.get("b_function_at_a"), tol)
        ok_b = self.dup(value, f"{key}|same_function_at_b", sf.get("b_reported_at_b"), sf.get("a_function_at_b"), tol)
        return ok_a and ok_b

    def _probe(self, a: Any, b: Any, tol_key: str) -> bool:
        """A comparison recorded nowhere (the decision of which rule applies); the recorded ones follow it."""
        return C.compare(a, b, self.tol[tol_key])[0]

    def _compare_nf(self, fit: dict[str, Any]) -> None:
        """V10 per draft L5-1.11 as ruled (L5V-Q7, R11): nu and the maximum agree -> path A's value; else, where the
        same-function check passes, the value at the higher maximum by both paths' formulas (marked weakly identified
        when the maxima agree within the tolerance but the estimates differ), both maxima and estimates recorded;
        otherwise null. The interval (R11b, L5V-Q8): a disagreeing endpoint withholds that interval only (V10_interval
        is non-blocking). R13: the below-table count per (dataset, ticker)."""
        nf: dict[str, Any] = {}
        for ds, per in (fit.get("nf_h") or {}).items():
            for sym, r in per.items():
                parts = [("all", r)] if r.get("folds") is None else [(f"fold{k}", f) for k, f in enumerate(r["folds"])]
                out_sym: dict[str, Any] = {"unit": r.get("unit"), "n_used": r.get("n_used"), "dropped_zero": r.get("dropped_zero"), "pooled_fit": r.get("pooled_fit"), "copied_from": r.get("copied_from"), "by_part": {}, "nu_below_table_count": {"path_a": 0, "path_b": 0}}
                for label, part in parts:
                    key = f"{ds}|{sym}|{label}"
                    a, b = part.get("path_a") or {}, part.get("path_b") or {}
                    for path_key, path in (("path_a", a), ("path_b", b)):
                        if path.get("nu_below_table_count") is not None:
                            out_sym["nu_below_table_count"][path_key] += int(path["nu_below_table_count"])
                    ok_nu = self._probe(a.get("nu"), b.get("nu"), "V10_nu")
                    ok_ll = self._probe(a.get("loglik"), b.get("loglik"), "V10_loglik")
                    sf = part.get("same_function")
                    resolution, chosen = "paths_agree", "a"
                    if ok_nu and ok_ll:
                        ok = self.dup("V10", f"{key}|nu", a.get("nu"), b.get("nu"), "V10_nu") and self.dup("V10", f"{key}|loglik", a.get("loglik"), b.get("loglik"), "V10_loglik")
                        fa_by, fb_by = a.get("F") or {}, b.get("F") or {}
                    else:
                        self.dup("V10", f"{key}|nu", a.get("nu"), b.get("nu"), "V10_nu_diagnostic")
                        self.dup("V10", f"{key}|loglik", a.get("loglik"), b.get("loglik"), "V10_loglik_diagnostic")
                        ok = self._same_function_ok("V10", key, sf)
                        chosen = (sf or {}).get("higher", "a")
                        resolution = ("weakly_identified" if ok_ll else "higher_maximum") if ok else "blocked_same_function_failed"
                        fa_by = (a.get("F") if chosen == "a" else a.get("F_at_other")) or {}
                        fb_by = (b.get("F_at_other") if chosen == "a" else b.get("F")) or {}
                    vals = {}
                    for h, fa in fa_by.items():
                        okh = self.dup("V10", f"{key}|F{h}", fa, fb_by.get(h), "V10_F")
                        ia, ib = (a.get("interval") or {}).get(h), (b.get("interval") or {}).get(h)
                        oki = ia is not None and ib is not None and all(C.compare(x, y, self.tol["V10_interval"])[0] for x, y in zip(ia, ib))
                        if ia is not None or ib is not None:
                            self.dup("V10", f"{key}|F{h}|lo", (ia or [None])[0], (ib or [None])[0], "V10_interval")
                            self.dup("V10", f"{key}|F{h}|hi", (ia or [None, None])[1], (ib or [None, None])[1], "V10_interval")
                        vals[h] = {"nf": fa if (ok and okh) else None, "interval": ia if (ok and oki) else None, "interval_withheld": bool(ia is not None and not oki)}
                    out_sym["by_part"][label] = {"nu": (a.get("nu") if chosen == "a" else b.get("nu")) if ok else None, "resolution": resolution, "by_h": vals}
                    if resolution != "paths_agree":
                        out_sym["by_part"][label]["both"] = {"maxima": {"a": a.get("loglik"), "b": b.get("loglik")}, "estimates": {p: {k: (a if p == "a" else b).get(k) for k in ("omega_over_var", "alpha", "beta", "nu")} for p in ("a", "b")}, "higher": chosen}
                nf.setdefault(ds, {})[sym] = out_sym
        self.values["nf_h"] = nf
        self.partial("v10", nf)

    def _compare_q(self, garch: dict[str, Any], har: dict[str, Any]) -> None:
        """V11: q per path from its own two processes' halves (path A's combine with path A's halves, B's with B's); the
        GARCH baseline fits judged per L5-1.11 as ruled (R11), fit by fit (lane L5VC6B round 6, lane L5R7C's L5R7C-6):
        a fit whose maxima agree keeps each path's own estimate; a disagreeing fit that passes the same-function check
        takes the higher maximum by both paths' formulas (_q_l_garch); a disagreeing fit that fails it makes q null. The two processes must have scored the same rows
        (R17). NF_h is read ticker by ticker as V10 decided it (_q_nf_as_decided; lane L5VC6B for lane L5Q15C's
        L5Q15C-1), whatever the baseline fits needed; a q that reads an NF_h V10 withheld is withheld. Both paths' q read
        one noise floor, NF_h's printed value, ticker by ticker (the Overtoad's ruling L5V-Q15 of 2026-12-24T00:54:06Z
        (A)): each path's NF is its own mean of V10's printed values (printed_a, printed_b); each
        path's own NF_h is recorded beside q (nf_own), not compared: NF_h's difference is judged once, in V10. q's
        duplicate is judged by its parts (the Overtoad's ruling L5V-Q16 of 2026-12-24T10:25:30Z (A), post hoc): strong
        choice, L_garch in every unit, L_har where HAR is the stronger, L_trainmean, the noise floor each path's q reads,
        and the two formulas on the same inputs; q's and m_U3's own differences are recorded (q_rel_diff, m_u3_rel_diff,
        and the V11_q / V11_m_u3 duplicates), not blocking."""
        q, mu3 = {}, {}
        d3 = float(self.options["param_delta_3"])
        variant = self.options["g2_har_variant"]
        for ds, per in (garch.get("q") or {}).items():
            for h, g in per.items():
                hr = ((har.get("q") or {}).get(ds) or {}).get(h)
                key = f"{ds}|h{h}"
                same_rows = hr is not None and hr["rows"] == g["rows"] and all(hr[p]["n_rows"] == g["rows"]["n_rows"] == g[p]["n_rows"] and hr[p]["dropped_rv0"] == g[p]["dropped_rv0"] for p in ("path_a", "path_b"))
                self.dup("V11", f"{key}|rows_same_in_both_processes", bool(same_rows), True, "V11_rows")
                if not same_rows:
                    q.setdefault(ds, {})[h] = {"q": None, "blocked": "the two fit processes scored different rows"}
                    mu3.setdefault(ds, {})[h] = None
                    continue
                ga, gb, ha, hb = g["path_a"], g["path_b"], hr["path_a"], hr["path_b"]
                ok_tm = self.dup("V11", f"{key}|L_trainmean", ha["L_trainmean"], hb["L_trainmean"], "V11_trainmean_qlike")
                # HAR's coefficients: V11's own least-squares duplicate (G2), blocking for the run on its own key, but not
                # a part of q (round 10, lane L5VR6B5's L5VR6B5-1: the Overtoad's ruling L5V-Q16 of 2026-12-24T10:25:30Z (A)
                # names q's parts exhaustively, and HAR's coefficients are not among them)
                for field in ("har_coef",):
                    self._dup_elementwise("V11", f"{key}|{field}", _flat(ha.get(field)), _flat(hb.get(field)), "V11_har")
                self._dup_elementwise("V11", f"{key}|garch_params", _flat(ga.get("garch_params")), _flat(gb.get("garch_params")), "V11_garch_params")
                # every baseline fit's maximum: agree, or resolvable by the same-function check (R11); the resolved fits
                # are collected one by one (lane L5VC6B round 6, L5R7C-6)
                all_agree, resolvable, weak = True, True, 0
                resolved: set[tuple[int, int]] = set()
                for k_fold, row in enumerate(g.get("same_function") or []):
                    for code, sf in enumerate(row or []):
                        la, lb = ga["garch_loglik"][k_fold][code], gb["garch_loglik"][k_fold][code]
                        if la is None and lb is None:
                            continue
                        fit_key = f"{key}|fold{k_fold}|ticker{code}"
                        pa, pb = ga["garch_params"][k_fold][code], gb["garch_params"][k_fold][code]
                        ll_agree = self._probe(la, lb, "V11_garch_loglik")
                        params_agree = bool(pa and pb) and all(C.compare(x, y, self.tol["V11_garch_params"])[0] for x, y in zip(pa, pb))
                        if ll_agree and params_agree:
                            continue
                        # L5-1.11 (L5V-Q7 A): maxima apart, or equal maxima at different estimates (weakly identified)
                        all_agree = False
                        weak += 1 if ll_agree else 0
                        self.dup("V11", f"{fit_key}|garch_loglik", la, lb, "V11_garch_loglik_diagnostic")
                        sf_ok = self._same_function_ok("V11", fit_key, sf)
                        resolvable &= sf_ok
                        if sf_ok:
                            resolved.add((k_fold, code))
                ok_fits = all_agree or resolvable
                # q's L_garch fit by fit (lane L5VC6B round 6; settled by lane L5R7C's L5R7C-6, tmp/reeval/l5/rev7_check/
                # findings.txt): draft L5-1.11 and VALUES_SPEC G2 (ruling L5V-Q7 A) resolve each maximum-likelihood fit
                # separately and only when that fit's own duplication fails; L5-2.4 (b) and the Overtoad's ruling L5V-Q15
                # of 2026-12-24T00:54:06Z (A) judge NF_h once, in V10. So a baseline fit takes its higher-maximum estimate
                # only if its own maxima disagree and its same-function check passes; every other fit keeps each path's
                # own estimate, with no tie to whether any NF_h fit was resolved, and one disagreeing fit does not move
                # the others. It replaces round 5's `use_higher = (not all_agree) or nf_rows_resolved`.
                lg = self._q_l_garch(g, resolved)
                if lg["missing"]:
                    q.setdefault(ds, {})[h] = {"q": None, "blocked": "the fit outputs record no per-fit baseline losses (L5R7C-6)", "n_rows": g["rows"]["n_rows"], "dropped_rv0": g["rows"]["dropped_rv0"], "resolution": "blocked_no_per_fit_losses", "fits_at_higher": len(resolved), "fits_at_higher_keys": [f"fold{k}|ticker{j}" for k, j in sorted(resolved)]}
                    mu3.setdefault(ds, {})[h] = None
                    continue
                # NF_h as V10 decided it, ticker by ticker (v1.5 PR-2.1: q "with theta from the baselines and NF_h alone",
                # NF_h the value L5's file records; VALUES_SPEC V10 and G2: NF_h's point by its own comparison, L5V-Q8 A;
                # draft L5-1.11: the higher-maximum resolution is per fit). Settled: lane L5Q15C's L5Q15C-1
                # (tmp/reeval/l5/q15_check/settled_fixes_*_checked.json); it replaces reading NF_mean_at_higher for every
                # ticker whenever the rev6 code's use_higher held.
                nf = self._q_nf_as_decided(ds, h, g)
                if nf["withheld"]:
                    q.setdefault(ds, {})[h] = {"q": None, "blocked": "q reads an NF_h that V10 withheld (L5Q15C-1)", "nf_withheld": nf["withheld"], "nf_read": nf["read"], "n_rows": g["rows"]["n_rows"], "dropped_rv0": g["rows"]["dropped_rv0"], "resolution": "blocked_nf_h_withheld"}
                    mu3.setdefault(ds, {})[h] = None
                    continue
                # The Overtoad's ruling L5V-Q15 of 2026-12-24T00:54:06Z (A): both paths' q at NF_h's printed value (V10's
                # point, ticker by ticker): path A reads printed_a and path B printed_b, each its own mean of the printed
                # values (round 5, L5VR6B3-3: path A's no longer rests on V10 printing path A's point), not its own NF_h.
                # Each path keeps its own formulas for everything else; NF_h's accepted difference is judged once, in V10.
                nf_a = nf["printed_a"]  # the noise floor path A's q reads
                nf_b = nf["printed_b"]  # the noise floor path B's q reads
                in_a = (_num(ha["L_trainmean"]), _num(ha["L_har_full"]), _num(ha["L_har_lagged"]), lg["path_a"], nf_a, variant, d3)
                ca = self.A.q_combine_a(*in_a)
                cb = self.B.q_combine_b(_num(hb["L_trainmean"]), _num(hb["L_har_full"]), _num(hb["L_har_lagged"]), lg["path_b"], nf_b, variant, d3)
                # q's duplicate judged by its parts (the Overtoad's ruling L5V-Q16 of 2026-12-24T10:25:30Z (A), post hoc,
                # PR-0.5; ruled text tmp/reeval/l5/q16_check/candidate_fixes_checked_A_draft.json (L5-1.11) and
                # candidate_fixes_checked_A_values_spec.json (V11, G2); TOLERANCES.json revision 5): the same stronger
                # baseline exactly; L_garch within 1e-3 relative in EVERY unit (V11_l_garch, L5Q16C-6); the chosen L_har,
                # where HAR is the stronger, within 1e-6 relative (V11_har); L_trainmean within 1e-12 (ok_tm above); the
                # noise floor each path's q reads (nf_a, nf_b), within 1e-12 relative (V11_q_nf_read,
                # L5Q16C-1: a kept-row fault in one path's pooling fails here, not only against a known answer); and
                # the two paths' formulas for q (and so m_U3) applied to the same inputs, path A's, within 1e-12 relative
                # (V11_q_formula). q and m_U3 and their differences are recorded, not blocking (V11_q, V11_m_u3).
                ok = ok_fits and ok_tm
                ok &= self.dup("V11", f"{key}|L_garch{lg['tag']}", lg["path_a"], lg["path_b"], "V11_l_garch")
                ok &= self.dup("V11", f"{key}|strong", ca["strong"], cb["strong"], "V11_strong_choice")
                if "har" in (ca["strong"], cb["strong"]):
                    ok &= self.dup("V11", f"{key}|L_har", ca["L_har"], cb["L_har"], "V11_har")
                ok &= self.dup("V11", f"{key}|q_nf_read", nf_a, nf_b, "V11_q_nf_read")  # what each q reads, as passed to q_combine_a / q_combine_b above
                cx = self.B.q_combine_b(*in_a)  # path B's formula on path A's inputs
                ok &= self.dup("V11", f"{key}|q_formula", ca["q"], cx["q"], "V11_q_formula")
                ok &= self.dup("V11", f"{key}|m_u3_formula", ca["m_u3"], cx["m_u3"], "V11_q_formula")
                self.dup("V11", f"{key}|q", ca["q"], cb["q"], "V11_q")
                self.dup("V11", f"{key}|m_u3", ca["m_u3"], cb["m_u3"], "V11_m_u3")
                ok_m = ok
                # the label says how q's baseline fits were read (round 6: per fit; NF_h is V10's, nf_source)
                if all_agree:
                    resolution = "paths_agree"
                elif not ok_fits:
                    resolution = "blocked_same_function_failed"
                elif weak:
                    resolution = "weakly_identified (higher maximum in the disagreeing fits; equal maxima at different estimates in some)"
                else:
                    resolution = "higher_maximum"
                # fits_at_higher_keys (round 8, lane L5VR6B4's L5VR6B4-6): WHICH baseline fits were read at the higher maximum
                # (fold, ticker code), beside the count; both maxima of every non-agreeing fit are V11 duplicates above
                q.setdefault(ds, {})[h] = {"q": ca["q"] if ok else None, "strong": ca["strong"], "har_used": ca["har_used"], "n_rows": g["rows"]["n_rows"], "dropped_rv0": g["rows"]["dropped_rv0"], "resolution": resolution, "fits_weakly_identified": weak, "fits_at_higher": len(resolved), "fits_at_higher_keys": [f"fold{k}|ticker{j}" for k, j in sorted(resolved)], "nf_read": nf["read"], "nf_source": "NF_h's printed value, both paths (the Overtoad's ruling L5V-Q15 of 2026-12-24T00:54:06Z (A))", "nf_own": {"path_a": nf["path_a"], "path_b": nf["path_b"]}}
                # q's and m_U3's two values and their relative differences, recorded beside them, not blocking (the
                # Overtoad's ruling L5V-Q16 of 2026-12-24T10:25:30Z (A))
                q[ds][h].update({"q_by_path": {"path_a": ca["q"], "path_b": cb["q"]}, "q_rel_diff": _rel_diff(ca["q"], cb["q"]), "m_u3_by_path": {"path_a": ca["m_u3"], "path_b": cb["m_u3"]}, "m_u3_rel_diff": _rel_diff(ca["m_u3"], cb["m_u3"]), "q_judged_by": "its parts (the Overtoad's ruling L5V-Q16 of 2026-12-24T10:25:30Z (A))"})
                mu3.setdefault(ds, {})[h] = ca["m_u3"] if ok_m else None
        self.values["q"], self.values["m_u3"] = q, mu3
        self.partial("v11", {"q": q, "m_u3": mu3})

    def _q_nf_as_decided(self, ds: str, h: str, g: dict[str, Any]) -> dict[str, Any]:
        """Each path's NF_h mean over q's kept rows with every (fold, ticker) NF_h as V10 decided it (lane L5Q15C's
        L5Q15C-1; v1.5 PR-2.1, VALUES_SPEC V10 and G2, draft L5-1.11): the path's own F where V10's two fits agreed,
        its F at the higher maximum where V10 resolved the fit by L5-1.11; an NF_h V10 printed null is withheld, and so
        is any the fit outputs do not record. The fit process gives, per path, its own NF_h per (fold, ticker code) at
        each estimate and the kept-row counts; where every NF_h read takes one estimate, that path's own NF_mean or
        NF_mean_at_higher is used as the fit wrote it, otherwise the row-weighted mean is formed here under the run's
        p8d_pool_nf (path A summing in order, path B by math.fsum). Also printed_a and printed_b (the Overtoad's ruling
        L5V-Q15 of 2026-12-24T00:54:06Z (A)): each path's row-weighted mean of V10's printed NF_h over the same reads,
        which that path's q reads; path_a and path_b stay each path's own NF_h, recorded beside q."""
        read = {"own": 0, "at_higher": 0}
        tickers, pool = g.get("tickers"), g.get("nf_pool")
        if not tickers or pool not in ("row_own_ticker", "dataset_mean_of_tickers") or any(g[p].get("nf_kept_rows") is None for p in ("path_a", "path_b")):
            return {"withheld": ["the fit outputs record no per-ticker NF_h"], "read": read}
        per = (self.values.get("nf_h") or {}).get(ds) or {}
        kept = [[max(x, y) for x, y in zip(ra, rb)] for ra, rb in zip(g["path_a"]["nf_kept_rows"], g["path_b"]["nf_kept_rows"])]
        choice: dict[tuple[int, int], str] = {}
        printed: dict[tuple[int, int], float] = {}
        withheld: list[str] = []
        seen: dict[str, str] = {}
        for k, row in enumerate(kept):
            for j, sym in enumerate(tickers):
                if not (row[j] > 0 if pool == "row_own_ticker" else sum(row) > 0):
                    continue
                by_part = (per.get(sym) or {}).get("by_part") or {}
                label = "all" if "all" in by_part else f"fold{k}"
                part = by_part.get(label)
                v = (part or {}).get("by_h", {}).get(str(h))
                if v is None or v.get("nf") is None:
                    if f"{sym}|{label}" not in withheld:
                        withheld.append(f"{sym}|{label}")
                    continue
                choice[(k, j)] = "own" if part["resolution"] == "paths_agree" else "at_higher"
                printed[(k, j)] = float(v["nf"])  # V10's printed NF_h (ruling L5V-Q15 A)
                seen[f"{sym}|{label}"] = choice[(k, j)]
        for kind in seen.values():
            read[kind] += 1
        if withheld:
            return {"withheld": withheld, "read": read}
        out: dict[str, Any] = {"withheld": [], "read": read}
        kinds = set(choice.values())
        for p in ("path_a", "path_b"):
            gp = g[p]
            if kinds <= {"own"}:
                out[p] = _num(gp["NF_mean"])
                continue
            if kinds == {"at_higher"}:
                out[p] = _num(gp["NF_mean_at_higher"])
                continue
            vals = [[_num((gp["nf_by_fold"] if choice.get((k, j), "own") == "own" else gp["nf_at_higher_by_fold"])[k][j]) for j in range(len(tickers))] for k in range(len(kept))]
            add = math.fsum if p == "path_b" else sum
            terms: list[float] = []
            for k, row in enumerate(gp["nf_kept_rows"]):
                if pool == "row_own_ticker":
                    terms.extend(c * vals[k][j] for j, c in enumerate(row) if c)
                elif sum(row):
                    terms.append(sum(row) * (add(vals[k]) / len(tickers)))
            n_rows = sum(sum(row) for row in gp["nf_kept_rows"])
            out[p] = add(terms) / n_rows if n_rows else float("nan")
        # The Overtoad's ruling L5V-Q15 of 2026-12-24T00:54:06Z (A): both paths' q read NF_h's printed value, ticker by
        # ticker: each path's own row-weighted mean (over its own kept rows, under the run's p8d_pool_nf) of V10's
        # printed NF_h, not of its own. Path A's is formed from the printed values themselves (round 5, lane L5VR6B3's
        # L5VR6B3-3), not from the fact that V10 prints path A's point. Round 8 (lane L5VR6B4's L5VR6B4-1; G2 and draft
        # L5-1.11: every value computed twice by independent paths): the pooling is each path's own function
        # (l5v_path_a.py q_printed_nf_a, numpy; l5v_path_b.py q_printed_nf_b, loops and math.fsum); only `printed`, which
        # NF_h V10 printed, is shared. out["path_a"] and out["path_b"] stay each path's own NF_h, recorded beside q.
        out["printed_a"] = self.A.q_printed_nf_a(g["path_a"]["nf_kept_rows"], printed, pool, len(tickers))
        out["printed_b"] = self.B.q_printed_nf_b(g["path_b"]["nf_kept_rows"], printed, pool, len(tickers))
        return out

    def _q_l_garch(self, g: dict[str, Any], resolved: set[tuple[int, int]]) -> dict[str, Any]:
        """Each path's L_garch with the baseline fits read one by one (lane L5VC6B round 6; lane L5R7C's L5R7C-6; draft
        L5-1.11, VALUES_SPEC G2, ruling L5V-Q7 A): a fit in `resolved` (its own maxima disagree, its same-function check
        passed) at the per-fit higher estimate, every other fit at the path's own. Round 8 (lane L5VR6B4's L5VR6B4-1):
        the combination is each path's own function over its own record (l5v_path_a.py q_l_garch_a, numpy;
        l5v_path_b.py q_l_garch_b, loops and math.fsum); only `resolved` is shared. 'missing' when either path needs the
        per-fit sums and its record lacks them (a hand-built or older fit record only, L5VR6B4-5). The NF_h half is
        V10's (_q_nf_as_decided)."""
        out: dict[str, Any] = {"tag": "" if not resolved else "_per_fit"}
        for p, fn in (("path_a", self.A.q_l_garch_a), ("path_b", self.B.q_l_garch_b)):
            gp = g[p]
            out[p] = fn(gp.get("nf_kept_rows") or [], resolved, gp.get("L_garch"), gp.get("L_garch_at_higher"), gp.get("L_garch_sum_by_fit"), gp.get("L_garch_at_higher_sum_by_fit"))
        out["missing"] = out["path_a"] is None or out["path_b"] is None
        for p in ("path_a", "path_b"):
            out[p] = float("nan") if out[p] is None else out[p]
        return out

    def _dup_elementwise(self, value: str, key: str, fa: list[float], fb: list[float], tol_key: str) -> bool:
        """Every element pair judged by the tolerance entry (never only the worst-by-relative one, which an absolute
        floor could pass while another element fails); one duplicates entry: the first failing pair, else the pair with
        the largest relative difference, with the counts."""
        if not fa and not fb:
            return True
        if len(fa) != len(fb):
            return self.dup(value, f"{key}|lengths", len(fa), len(fb), "V12")
        verdicts = [C.compare(x, y, self.tol[tol_key])[0] for x, y in zip(fa, fb)]
        failing = [i for i, v in enumerate(verdicts) if not v]
        pick = failing[0] if failing else max(range(len(fa)), key=lambda i: abs(fa[i] - fb[i]) / max(abs(fa[i]), abs(fb[i]), 1e-300))
        return self.dup(value, f"{key}|{'first_failing' if failing else 'worst'}_of_{len(fa)}_failing_{len(failing)}", fa[pick], fb[pick], tol_key)

    # ---------------------------------------------------------------- output
    def finish(self) -> int:
        disagree = [d for d in self.duplicates if not d["agree"] and d.get("blocking", True)]
        diagnostics = [d for d in self.duplicates if not d["agree"] and not d.get("blocking", True)]
        meta = {
            "what": "line L5's values (VALUES_SPEC.txt V0 to V13), each computed twice (L5-1.11)" + ("" if self.args.real else ": SYNTHETIC INPUTS, no value of record"),
            "synthetic": not self.args.real,
            "run_scope": {"values": self.args.values, "fit_python": self.args.fit_python, "garch_python": self.args.garch_python, "test_cells_limit": self.args.test_cells_limit, "test_inject_disagreement": self.args.test_inject_disagreement},
            "utc": C.utc_now(),
            "prereg": {"path": C.PREREG_PATH, "version": C.PREREG_VERSION, "sha256": C.PREREG_SHA256},
            "draft": {"path": C.DRAFT_PATH, "version": C.DRAFT_VERSION, "sha256": C.DRAFT_SHA256},
            "values_spec": {"path": C.VALUES_SPEC[0], "sha256": C.VALUES_SPEC[1]},
            "ruled_options": {k: {"value": v, "source": src} for k, (v, src) in C.RULED.items()},
            "inputs_unpinned": C.INPUTS_UNPINNED,
            "inputs": self.docs,
            "options": self.options,
            "activate": self.activation,
            "fixed_numbers": C.FIXED_NUMBERS,
            "seeds": {"entropy_primary": C.ENTROPY_PRIMARY, "seed_key_encoding": self.options["g7_seed_key"], "level_index": C.level_index(self.options["p5_draws"])},
            "timings": self.timings,
            "driver": {"path": C.rel(Path(__file__)), "sha256": C.sha256_file(Path(__file__)), "siblings": {r: C.sha256_file(HERE / f) for r, f in SIBLINGS.items() if (HERE / f).is_file()}},
            "duplicates_summary": {"compared": len(self.duplicates), "disagree": len(disagree), "diagnostic_differences_not_blocking": len(diagnostics)},
            "outputs": self.outputs,
        }
        doc = {"meta": meta, **self.values, "duplicates": self.duplicates}
        sha = C.write_json(self.out_dir / "values.json", doc)
        with open(self.out_dir / "values.sha256", "w", encoding="utf-8") as fh:
            fh.write(f"{sha}  values.json\n")
        print(f"values.json sha256 {sha}; {len(self.duplicates)} comparisons, {len(disagree)} disagree, {len(diagnostics)} diagnostic differences (not blocking)")
        return 3 if disagree else 0


def S_aligned(np: Any, x: Any, alignment: str) -> Any:
    """The drive the memory integrates (the harness's aligned_input), for the memory check."""
    return np.concatenate([x[:, 1:, :], x[:, -1:, :]], axis=1) if alignment == "current" else x


def _returns_matrix(np: Any, dates: Any, tickers: Any, vals: Any) -> Any:
    """(dates, tickers) for the dates on which every ticker has a row."""
    uniq_t = np.unique(tickers)
    by_date: dict[int, dict[int, float]] = {}
    for d, t, v in zip(dates.tolist(), tickers.tolist(), vals.tolist()):
        by_date.setdefault(d, {})[t] = v
    rows = [[by_date[d][t] for t in uniq_t.tolist()] for d in sorted(by_date) if len(by_date[d]) == len(uniq_t)]
    return np.asarray(rows, dtype=float)


def _num(x: Any) -> float:
    """A JSON number or null as a float (null -> nan)."""
    return float("nan") if x is None else float(x)


def _rel_diff(a: Any, b: Any) -> float | None:
    """|a - b| / max(|a|, |b|) as C.compare records it (0 where both are 0); null where either is not finite. q's and
    m_U3's own gap, recorded beside them (the Overtoad's ruling L5V-Q16 of 2026-12-24T10:25:30Z (A))."""
    if a is None or b is None or not (math.isfinite(float(a)) and math.isfinite(float(b))):
        return None
    scale = max(abs(float(a)), abs(float(b)))
    return abs(float(a) - float(b)) / scale if scale > 0 else 0.0


def _flat(x: Any) -> list[float]:
    """Every finite number in a nested list (HAR coefficients per fold and ticker, GARCH parameters)."""
    if x is None:
        return []
    if isinstance(x, (int, float)) and not isinstance(x, bool):
        return [float(x)]
    if isinstance(x, dict):
        return [v for k in sorted(x) for v in _flat(x[k])]
    if isinstance(x, (list, tuple)):
        return [v for item in x for v in _flat(item)]
    return []


#: VALUES_SPEC V12 (rev6): the statement each T3.3 list prints beside its entries or its "none detectable" (no value).
V12_T33_STATEMENT = "L5-7.3: the published sign (reversal) and no size; the published sizes (Jegadeesh 1990, not in the catalog; Lehmann 1990, leh-pA-1wk-w, screen PASS, unmapped) are a setting-mismatched bound that no PR-2.3 form maps; no value of leh-pA-1wk-w is extracted"


def v12_table_rows(table: dict[str, Any]) -> tuple[list[dict[str, Any]], list[str]]:
    """Lane L5VC6 (R16): V12's match rows {"target", "effect"} and every target, from either table form: the synthetic
    list form {"rows": [{"target", "effect"}, ...]} (its targets those its rows name), or the checked table's form
    (tmp/reeval/l5/v12_table_check/TABLE_checked.json: "rows" a mapping from each of the six targets to its
    "entries", each naming its "catalog_effect_id"), where a target with no entry stays a target, so that its eight
    lists read "none detectable" (VALUES_SPEC V12: 6 x 8 = 48 lists)."""
    rows = table["rows"]
    if isinstance(rows, list):
        return rows, sorted({row["target"] for row in rows})
    out = [{"target": target, "effect": entry["catalog_effect_id"]} for target, spec in rows.items() for entry in spec["entries"]]
    return out, sorted(rows)


def _cell_key(cell: dict[str, Any]) -> str:
    return f"{cell['block']}|{cell['config']}|{cell['dataset']}|{cell['structure']}|{cell['arm']}|h{cell['h']}"


if __name__ == "__main__":
    raise SystemExit(main())
