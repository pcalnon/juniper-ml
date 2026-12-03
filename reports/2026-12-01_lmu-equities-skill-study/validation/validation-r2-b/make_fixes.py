#!/usr/bin/env python3
"""Round-2 lane b: build fixes.json -- every proposed fix as {id, file, old, new}. Asserts that each `old` is an exact
substring of the file AS IT STANDS NOW, unique in it, and that no two fixes of one file overlap. Run from the
worktree root; writes tmp/validation-r2-b/fixes.json only."""
from __future__ import annotations

import json
import os
import sys

HARNESS = "util/ad-hoc/2026-12-01_lmu_equities_harness.py"
ST = "util/ad-hoc/2026-12-01_lmu_equities_service_tables.py"
AE = "util/ad-hoc/2026-12-01_lmu_equities_archive_evidence.py"
ENV = "util/ad-hoc/2026-12-01_lmu_equities_environment.py"
RERUN = "util/ad-hoc/2026-12-02_lmu_equities_rerun_late_evidence.bash"
CMP = "util/ad-hoc/2026-12-02_lmu_equities_compare_results.py"
KCHK = "util/ad-hoc/2026-12-02_lmu_equities_note_corrections_check.py"
README = "reports/2026-12-01_lmu-equities-skill-study/README.md"
C0 = "util/experiments/suites/lmu-equities/c0-confirmation-mint.yaml"
C3 = "util/experiments/suites/lmu-equities/c3-confirmation-2019-2026.yaml"
HLOAD = "reports/2026-12-01_lmu-equities-skill-study/validation/validation-laneC/hload.py"

FIXES = [
    # ------------------------------------------------------------------------------------------------ rerun script
    ("RERUN-SETE", RERUN,
     '''cmp "$O"/null_reference_ticker_dev.json $R/results/null_reference_ticker_dev.json && echo "null_reference_ticker_dev.json: byte-identical"
cmp "$O"/null_reference_ticker_confirm.json $R/results/null_reference_ticker_confirm.json && echo "null_reference_ticker_confirm.json: byte-identical"
cmp "$O"/dm_lags.jsonl $R/validation/dm_lags.jsonl && echo "dm_lags.jsonl (dev then confirmation): byte-identical"
''',
     '''# Each cmp stands alone. A failing command on the left of `&&` does not trip `set -e`, so `cmp A B && echo ...` let
# a difference through with exit status 0 (round-2 lane b). Alone, a differing cmp ends the script with status 1.
cmp "$O"/null_reference_ticker_dev.json $R/results/null_reference_ticker_dev.json
echo "null_reference_ticker_dev.json: byte-identical"
cmp "$O"/null_reference_ticker_confirm.json $R/results/null_reference_ticker_confirm.json
echo "null_reference_ticker_confirm.json: byte-identical"
cmp "$O"/dm_lags.jsonl $R/validation/dm_lags.jsonl
echo "dm_lags.jsonl (dev then confirmation): byte-identical"
'''),
    # --------------------------------------------------------------------------------------------- service tables
    ("ST-HARNESS-PROTOCOL", ST,
     '''                    protocol = {**HARNESS_PROTOCOL_DEFAULTS, **(rec["cfg"].get("protocol") or {})}''',
     '''                    # The harness keeps its protocol keys at the TOP level of cfg (run_crossval, cfg_from_run); it never
                    # writes cfg["protocol"], so reading that key paired every harness record as default-protocol.
                    protocol = {**HARNESS_PROTOCOL_DEFAULTS, **{k: rec["cfg"][k] for k in PROTOCOL_KEYS if k in rec["cfg"]}}'''),
    ("ST-DUP-SUMMARY", ST,
     '''    print(f"\\n{len(dups)} duplicate service measurement(s): {sum(d['exact'] for d in dups)} exact, max |fold r2 diff| {max((d['max_abs_fold_r2_diff'] or 0) for d in dups) if dups else 0:.2e}")''',
     '''    print(f"\\n{len(dups)} duplicate service measurement(s): {sum(d['exact'] for d in dups)} exact, max |fold r2 diff| {max((d['max_abs_fold_r2_diff'] or 0) for d in dups) if dups else 0:.2e}")
    unequal_dups = sum(not d["fold_counts_equal"] for d in dups)
    if unequal_dups:  # their max |diff| is None, which the max above reads as 0
        print(f"WARNING: {unequal_dups} duplicate(s) with unequal fold counts were not compared")'''),
    ("ST-TABLE-PER-MODEL", ST,
     '''    print("| universe | window | " + " | ".join(f"lb{lb}" for lb in lookbacks) + " |")
    print("|---|---|" + "---|" * len(lookbacks))
    for uni in sorted({r["universe"] for r in rows}):
        for win in windows:
            cells = {r["lookback"]: r for r in rows if r["universe"] == uni and r["window"] == win}
            if cells:
                print(f"| {uni} | {win} | " + " | ".join(f"{cells[lb]['cv_r2']:+.4f} ({cells[lb]['n_folds']}f)" if lb in cells else "--" for lb in lookbacks) + " |")''',
     '''    # One row per (universe, window, model): with several models per dataset (C1, C3) the table printed only the last
    # cell of each, unlabelled (round-2 lane b). A one-model suite (L1) prints exactly as before.
    models = sorted({json.dumps(r["model"], sort_keys=True) for r in rows})
    many = len(models) > 1
    print("| universe | window | " + ("model | " if many else "") + " | ".join(f"lb{lb}" for lb in lookbacks) + " |")
    print("|---|---|" + ("---|" if many else "") + "---|" * len(lookbacks))
    for uni in sorted({r["universe"] for r in rows}):
        for win in windows:
            for model in models:
                cells = {r["lookback"]: r for r in rows if r["universe"] == uni and r["window"] == win and json.dumps(r["model"], sort_keys=True) == model}
                if cells:
                    m = json.loads(model)
                    print(f"| {uni} | {win} | " + (f"{m['readout']}/{m['ridge']} | " if many else "") + " | ".join(f"{cells[lb]['cv_r2']:+.4f} ({cells[lb]['n_folds']}f)" if lb in cells else "--" for lb in lookbacks) + " |")'''),
    # ------------------------------------------------------------------------------------------- archive evidence
    ("AE-PACK-PATHS", AE,
     '''    paths = [src] + sorted(p for p in glob.glob(os.path.join(src, "**"), recursive=True) if p != src)''',
     '''    # glob("cells/**") also yields "cells/" (trailing slash), which `p != src` let through as a SECOND "cells" member,
    # and it skips dot-files, which the rmtree below then deleted unpacked. Sorting by path components is the order GNU
    # tar's --sort=name writes; with both, the committed tarballs' members are reproduced exactly (round-2 lane b).
    found = [p for p in glob.glob(os.path.join(src, "**"), recursive=True, include_hidden=True) if os.path.normpath(p) != src]
    paths = [src] + sorted(found, key=lambda p: os.path.relpath(p, src).split(os.sep))'''),
    ("AE-RERUN-GONE-INIT", AE,
     '''    out_root = os.path.join(args.study_dir, "service", "suites")
    copied = 0''',
     '''    out_root = os.path.join(args.study_dir, "service", "suites")
    copied = 0
    gone: dict[str, list[str]] = {}  # suite -> run dirs its registry names that the run root no longer holds'''),
    ("AE-RERUN-GONE-RECORD", AE,
     '''                run = row.get("run_dir")
                if not run or not os.path.isdir(run):
                    continue''',
     '''                run = row.get("run_dir")
                if not run or not os.path.isdir(run):
                    if run:
                        gone.setdefault(sid, []).append(run)
                    continue'''),
    ("AE-RERUN-GONE-REFUSE", AE,
     '''            if os.path.isdir(os.path.join(out_root, sid, "cells")):
                print(f"packed {pack_cells(os.path.join(out_root, sid), mtime)}")''',
     '''            if gone.get(sid) and os.path.exists(os.path.join(out_root, sid, "cells.tar.gz")):
                # A pruned run root would otherwise replace the complete committed tarball by a partial one, exit 0.
                raise SystemExit(f"refusing to replace {sid}/cells.tar.gz: {len(gone[sid])} run dir(s) its registry names are gone from the run root (first: {gone[sid][0]}); the copied cells/ tree is left beside it")
            if os.path.isdir(os.path.join(out_root, sid, "cells")):
                print(f"packed {pack_cells(os.path.join(out_root, sid), mtime)}")'''),
    # ---------------------------------------------------------------------------------------------------- harness
    ("H-CELLID", HARNESS,
     '''    """The cell id of a run dir: its parent's name in a harcot store, the manifest's ``cell_id`` in the run root."""
    manifest = os.path.join(run, "manifest.json")
    if os.path.exists(manifest):
        cell = _read_json(manifest).get("cell_id")
        if cell:
            return str(cell)
    return os.path.basename(os.path.dirname(run))''',
     '''    """The cell id of a run dir: the manifest's ``cell_id``; else the cell dir of the materialised config the manifest
    names (``<suite>/cells/<cell_id>/experiment.yaml``); else the run dir's parent's name (a harcot store's cell dir)."""
    manifest = os.path.join(run, "manifest.json")
    if os.path.exists(manifest):
        doc = _read_json(manifest)
        if doc.get("cell_id"):
            return str(doc["cell_id"])
        # run_experiment leaves cell_id null, and a run_suite run dir lives in the run root, so the parent's name was
        # "juniper-experiments" for every run of a suite and --cells matched none (round-2 lane b).
        config_path = doc.get("config_path") or ""
        if os.path.basename(os.path.dirname(os.path.dirname(config_path))) == "cells":
            return os.path.basename(os.path.dirname(config_path))
    return os.path.basename(os.path.dirname(run))'''),
    ("H-NPZ", HARNESS,
     '''    """The NPZ a run trained on: its only one, or -- a run dir holding two datasets (the port race, note G.3) -- the one
    named by the manifest's dataset id; None when that cannot be decided."""
    npz = sorted(_run_npz(run))
    if len(npz) <= 1:
        return npz[0] if npz else None
    manifest = os.path.join(run, "manifest.json")
    if os.path.exists(manifest):
        ds_id = (_read_json(manifest).get("dataset") or {}).get("dataset_id")
        hits = [p for p in npz if ds_id and os.path.basename(p) == f"{ds_id}.npz"]
        if len(hits) == 1:
            return hits[0]
    return None''',
     '''    """The NPZ a run trained on: the one named by the manifest's dataset id -- a run dir can hold two datasets, or only
    a neighbour's (the port race, note G.3) -- or, with no manifest, its only one; None when that cannot be decided."""
    npz = sorted(_run_npz(run))
    manifest = os.path.join(run, "manifest.json")
    if os.path.exists(manifest):
        ds_id = (_read_json(manifest).get("dataset") or {}).get("dataset_id")
        if ds_id:  # the manifest decides even for ONE NPZ: a lone neighbour's NPZ gave a false parity DIFF (round-2 lane b)
            hits = [p for p in npz if os.path.basename(p) == f"{ds_id}.npz"]
            return hits[0] if len(hits) == 1 else None
    return npz[0] if len(npz) == 1 else None'''),
    ("H-PARITY-SKIPS", HARNESS,
     '''    mismatches = 0
    compared = 0
    with open(args.out, "a") as out:
        for run in _harcot_runs(args.harcot_study):
            cell_id = _run_cell_id(run)
            if args.cells and not any(cell_id.startswith(c) for c in args.cells):
                continue
            resp_path = os.path.join(run, "artifacts", "results", "crossval_response.json")
            npz_path = _run_dataset_npz(run)
            if not os.path.exists(resp_path) or npz_path is None:
                continue''',
     '''    mismatches = 0
    compared = 0
    skipped: list[str] = []  # said aloud: a silent skip (C3 c001: no NPZ of its own) printed as "11 compared" (round-2 lane b)
    with open(args.out, "a") as out:
        for run in _harcot_runs(args.harcot_study):
            cell_id = _run_cell_id(run)
            if args.cells and not any(cell_id.startswith(c) for c in args.cells):
                continue
            resp_path = os.path.join(run, "artifacts", "results", "crossval_response.json")
            npz_path = _run_dataset_npz(run)
            if not os.path.exists(resp_path) or npz_path is None:
                skipped.append(f"{cell_id} ({'no crossval response' if not os.path.exists(resp_path) else 'no NPZ of its own'}): {run}")
                continue'''),
    ("H-PARITY-SUMMARY", HARNESS,
     '''    print(f"parity: {compared} cell(s) compared, {mismatches} mismatch(es)")''',
     '''    print(f"parity: {compared} cell(s) compared, {mismatches} mismatch(es), {len(skipped)} run(s) skipped")
    for line in skipped:
        print(f"  skipped {line}")'''),
    ("H-GIT-NO-LOCKS", HARNESS,
     '''        dirty = bool(subprocess.run(["git", "-C", path, "status", "--porcelain", "--", "."], capture_output=True, text=True, check=True, timeout=20).stdout.strip())''',
     '''        # --no-optional-locks: a plain `git status` refreshes and REWRITES the other checkout's index under index.lock,
        # which can fail a concurrent session's commit there (git-status(1), "BACKGROUND REFRESH"; round-2 lane b)
        dirty = bool(subprocess.run(["git", "--no-optional-locks", "-C", path, "status", "--porcelain", "--", "."], capture_output=True, text=True, check=True, timeout=20).stdout.strip())'''),
    ("H-RESUME-KEY-DEF", HARNESS,
     '''def cmd_sweep(args: argparse.Namespace) -> int:
    registry = _read_json(args.registry)''',
     '''def _resume_key(fp: dict[str, Any]) -> tuple:
    """What must match for records to share an output file: the harness file, the model / app / model-core sources
    (the portable hash when the record has one) and the BLAS threads (round-2 lane b)."""
    return (fp.get("harness_sha256"), fp.get("source_tree_sha256_portable") or fp.get("source_tree_sha256"), fp.get("blas_threads"))


def cmd_sweep(args: argparse.Namespace) -> int:
    registry = _read_json(args.registry)'''),
    ("H-RESUME-CHECK", HARNESS,
     '''    this_sha = sha256_file(os.path.abspath(__file__))
    foreign: dict[str, int] = {}
    if os.path.exists(args.out) and not args.repeat:
        with open(args.out) as fh:
            for line in fh:
                rec = json.loads(line)
                if rec.get("ok"):
                    done.add(rec["task_id"])
                    sha = str((rec.get("fingerprint") or {}).get("harness_sha256"))
                    if sha != this_sha:
                        foreign[sha] = foreign.get(sha, 0) + 1
    if foreign and not args.allow_foreign_resume:
        listing = ", ".join(f"{k[:8]} x{v}" for k, v in sorted(foreign.items()))
        print(f"refusing to resume into {args.out}: {sum(foreign.values())} record(s) come from other harness versions ({listing}); re-derive a sample with this code, then pass --allow-foreign-resume, or write to a new file", file=sys.stderr)
        return 2''',
     '''    # Round-2 lane b: the harness file is not all that decides a number -- the model / app sources and the BLAS thread
    # count do too (note B.1: 6.9e-13 on a GCV cell between 1 and 2 threads) -- and --repeat appends to the same file,
    # so it is checked as well.
    fingerprint = code_fingerprint()
    this_key = _resume_key(fingerprint)
    foreign: dict[str, int] = {}
    if os.path.exists(args.out):
        with open(args.out) as fh:
            for line in fh:
                if not line.strip():
                    continue
                rec = json.loads(line)
                if rec.get("ok"):
                    if not args.repeat:
                        done.add(rec["task_id"])
                    key = _resume_key(rec.get("fingerprint") or {})
                    if key != this_key:
                        label = f"harness {str(key[0])[:8]} sources {str(key[1])[:8]} threads {key[2]}"
                        foreign[label] = foreign.get(label, 0) + 1
    if foreign and not args.allow_foreign_resume:
        listing = ", ".join(f"{k} x{v}" for k, v in sorted(foreign.items()))
        print(f"refusing to write into {args.out}: {sum(foreign.values())} record(s) come from another harness version or environment ({listing}; this run: harness {str(this_key[0])[:8]} sources {str(this_key[1])[:8]} threads {this_key[2]}); re-derive a sample with this code, then pass --allow-foreign-resume, or write to a new file", file=sys.stderr)
        return 2'''),
    ("H-RESUME-FP-ONCE", HARNESS,
     '''    fingerprint = code_fingerprint()
    errors = 0''',
     '''    errors = 0'''),
    # ------------------------------------------------------------------------------------------- compare_results
    ("CMP-LOAD-ALL-COPIES", CMP,
     '''def load(p: str) -> dict:
    opener = gzip.open if p.endswith(".gz") else open
    with opener(p, "rt") as fh:
        return {r["task_id"]: r for r in (json.loads(line) for line in fh if line.strip())}''',
     '''def load(p: str) -> dict:
    """task_id -> EVERY record of it: a task run twice must agree with itself too (round-2 lane b: a dict keyed by
    task_id kept only the last copy, so a wrong first copy passed)."""
    opener = gzip.open if p.endswith(".gz") else open
    out: dict[str, list] = {}
    with opener(p, "rt") as fh:
        for line in fh:
            if line.strip():
                rec = json.loads(line)
                out.setdefault(rec["task_id"], []).append(rec)
    return out'''),
    ("CMP-MAIN", CMP,
     '''    new, old = load(sys.argv[1]), load(sys.argv[2])
    common = sorted(set(new) & set(old))
    missing = sorted(set(old) - set(new))
    differ = [t for t in common if strip(new[t]["result"]) != strip(old[t]["result"])]
    versions_new = sorted({r["fingerprint"]["harness_sha256"][:12] for r in new.values()})
    versions_old = sorted({r["fingerprint"]["harness_sha256"][:12] for r in old.values()})
    print(f"{sys.argv[2]}: committed {len(old)}, fresh {len(new)}, compared {len(common)}, differ {len(differ)}, missing {len(missing)}; harness fresh {versions_new}, committed {versions_old}")
    for t in differ[:10]:
        print("  DIFF", t, new[t]["dataset"], json.dumps(new[t]["cfg"], sort_keys=True))''',
     '''    new, old = load(sys.argv[1]), load(sys.argv[2])
    common = sorted(set(new) & set(old))
    missing = sorted(set(old) - set(new))
    extra = sorted(set(new) - set(old))

    def outcome(rec: dict) -> str:  # an error record compares as its error, not as a KeyError
        return json.dumps(strip(rec["result"]) if rec.get("ok") else {"error": rec.get("error")}, sort_keys=True)

    differ = [t for t in common if len({outcome(r) for r in new[t] + old[t]}) > 1]
    versions_new = sorted({(r.get("fingerprint") or {}).get("harness_sha256", "none")[:12] for rs in new.values() for r in rs})
    versions_old = sorted({(r.get("fingerprint") or {}).get("harness_sha256", "none")[:12] for rs in old.values() for r in rs})
    print(f"{sys.argv[2]}: committed {len(old)} task(s) in {sum(map(len, old.values()))} record(s), fresh {len(new)} in {sum(map(len, new.values()))}, compared {len(common)}, differ {len(differ)}, missing {len(missing)}, extra {len(extra)}; harness fresh {versions_new}, committed {versions_old}")
    for t in differ[:10]:
        print("  DIFF", t, new[t][0]["dataset"], json.dumps(new[t][0]["cfg"], sort_keys=True))'''),
    # ------------------------------------------------------------------------------------- corrections check K17
    ("K17-NONE-WORST", KCHK,
     '''            worst = max(hc, key=lambda x: x["max_abs_fold_r2_diff"])
            print(f"{name}: compared {len(hc)}, exact {sum(1 for x in hc if x['exact'])}, fold counts equal {sum(1 for x in hc if x['fold_counts_equal'])}, max |diff| {worst['max_abs_fold_r2_diff']:.2g} ({worst['cell_id']} {worst['model']['readout']}/{worst['model']['ridge']})")
            for x in hc:
                if x["cell_id"][:4] in ("c001", "c002") and "c3_" in name:
                    print(f"   {x['cell_id']} {x['dataset']}: max |diff| {x['max_abs_fold_r2_diff']:.2g}")''',
     '''            # None = unequal fold counts (service_tables since round 1): it sorts first and prints as "--"
            worst = max(hc, key=lambda x: float("inf") if x["max_abs_fold_r2_diff"] is None else x["max_abs_fold_r2_diff"])
            print(f"{name}: compared {len(hc)}, exact {sum(1 for x in hc if x['exact'])}, fold counts equal {sum(1 for x in hc if x['fold_counts_equal'])}, max |diff| {g(worst['max_abs_fold_r2_diff'], '.2g')} ({worst['cell_id']} {worst['model']['readout']}/{worst['model']['ridge']})")
            for x in hc:
                if x["cell_id"][:4] in ("c001", "c002") and "c3_" in name:
                    print(f"   {x['cell_id']} {x['dataset']}: max |diff| {g(x['max_abs_fold_r2_diff'], '.2g')}")'''),
    ("K17-NONE-DUPS", KCHK,
     '''max(d.get('max_abs_fold_r2_diff', 0) for d in dups):.2g}''',
     '''max((d.get('max_abs_fold_r2_diff') or 0) for d in dups):.2g}'''),
    # ---------------------------------------------------------------------------------------------- environment
    ("ENV-GIT-NO-LOCKS", ENV,
     '''"dirty_tracked": bool(run(["git", "-C", path, "status", "--porcelain", "--untracked-files=no"]))}''',
     '''"dirty_tracked": bool(run(["git", "--no-optional-locks", "-C", path, "status", "--porcelain", "--untracked-files=no"]))}'''),
    ("ENV-NOTE-1E-15", ENV,
     '''"The harness pins BLAS threads itself (--blas-threads, default 1); parity at a thread count matching the service is bit-exact, across counts about 1e-15 (note Part B).",''',
     '''"The harness pins BLAS threads itself (--blas-threads, default 1); parity at a thread count matching the service is bit-exact; across thread counts fold r2 moved by at most 5.3e-15, except one linear/gcv cell (C3 c011, 6.9e-13), where GCV amplifies the summation order (note B.1).",'''),
    # ------------------------------------------------------------------------------------------- suites, README
    ("C3-ULP-COMMENT", C3,
     '''  # (2 x max_parallel) = 2: results move by ULPs (about 1e-15), not more (note Part B).''',
     '''  # (2 x max_parallel) = 2: an rff cell moves by ULPs (at most 5.3e-15), a linear/gcv cell by up to 6.9e-13 (c011, 1 vs 2 threads; note B.1).'''),
    ("C0-NINE-CELLS", C0,
     '''  # Its 8 cells show no shared port (lane D),''',
     '''  # Its 9 runs (the base cell c000 and the 8 includes) show no shared port (lane D; K16),'''),
    ("README-HOLDOUT-FP", README,
     '''# records equal holdout_parity_native.jsonl''',
     '''# records equal holdout_parity_native.jsonl's but for the fingerprint, which the committed records predate'''),
    ("README-GZIP", README,
     '''written by `gzip -n -9`; `jsonl_sha256_before_gzip.txt` holds the uncompressed hashes and line counts |''',
     '''written by `gzip -n -9` (the two `g10_posthoc_*` files by `gzip -n`, level 6); `jsonl_sha256_before_gzip.txt` holds the uncompressed hashes (and line counts for the seven files before g10) |'''),
    ("README-APPEND", README,
     '''Write outputs to `tmp/`, then `cmp` them with the committed files.''',
     '''Write outputs to `tmp/`, then `cmp` them with the committed files. `parity`, `holdout-parity`, `holdout`,
`dm-lags` and `fast-check` APPEND to `--out` (and `sweep` resumes into it): delete an earlier output first, or a
second run of a command reads as a difference.'''),
    # ------------------------------------------------------------------------------------------ lane C evidence
    ("HLOAD-ROOT", HLOAD,
     '''ROOT = "/home/pcalnon/Development/python/Juniper/juniper-ml/.claude/worktrees/mossy-swimming-beaver"''',
     '''# The checkout holding this file (validation-laneC -> validation -> study -> reports -> ROOT), not the worktree the
# lane ran in: that one is removed when the arc lands (round-2 lane b).
ROOT = os.path.abspath(os.path.join(os.path.dirname(os.path.abspath(__file__)), "..", "..", "..", ".."))'''),
]


def main() -> int:
    out = []
    spans: dict[str, list[tuple[int, int, str]]] = {}
    for fid, path, old, new in FIXES:
        text = open(path).read()
        n = text.count(old)
        if n != 1:
            print(f"FAIL {fid}: `old` occurs {n} times in {path}")
            return 1
        start = text.index(old)
        spans.setdefault(path, []).append((start, start + len(old), fid))
        out.append({"id": fid, "file": path, "old": old, "new": new})
    for path, sp in spans.items():
        sp.sort()
        for (a0, a1, fa), (b0, b1, fb) in zip(sp, sp[1:]):
            if b0 < a1:
                print(f"FAIL overlap in {path}: {fa} / {fb}")
                return 1
    with open(os.path.join("tmp", "validation-r2-b", "fixes.json"), "w") as fh:
        json.dump(out, fh, indent=1)
    print(f"{len(out)} fixes, every `old` unique in its file, no overlaps -> tmp/validation-r2-b/fixes.json")
    return 0


if __name__ == "__main__":
    sys.exit(main())
