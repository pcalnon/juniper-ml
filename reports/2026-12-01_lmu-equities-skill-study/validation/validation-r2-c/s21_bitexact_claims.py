"""Round-2 lane c: the README's "Bit-exactness" section against the committed evidence.

Claims:
  B1 the harcot cells, 36 of 36 at native threads            (validation/validation-laneD/parity_native_all.jsonl)
  B2 L1, 36 of 36 at 2 threads                                (parity_l1_blas2.jsonl)
  B3 C3, 11 of 11 at 2 threads (its c001 has no NPZ ...)      (validation/parity_confirmation_service_threads.jsonl)
  B4 the C1 rerun, 12 of 12 at native threads                 (same file)
  B5 across thread counts, fold r2 moved by at most 5.3e-15, except one linear/gcv cell (C3 c011, 6.9e-13 at 1
     thread against the service's 2)
Each parity record's `run` is mapped back to its suite and cell through the committed suite registries (the records
themselves carry cell_id "juniper-experiments" for run-root suites).
Usage: python3 -I s21_bitexact_claims.py WORKTREE_ROOT"""

import glob
import gzip
import json
import os
import sys

W = sys.argv[1]
R = os.path.join(W, "reports", "2026-12-01_lmu-equities-skill-study")
run2cell = {}
for reg in glob.glob(os.path.join(R, "service", "suites", "*", "registry.jsonl")):
    suite = os.path.basename(os.path.dirname(reg))
    for line in open(reg):
        row = json.loads(line)
        if row.get("run_dir"):
            run2cell[os.path.normpath(row["run_dir"])] = (suite, row["cell_id"], row.get("outcome"))


def load(p):
    return [json.loads(x) for x in open(os.path.join(R, p)) if x.strip()]


def summarize(label, recs):
    by = {}
    for r in recs:
        suite, cell, outcome = run2cell.get(os.path.normpath(r["run"]), ("harcot", r.get("cell_id") or os.path.basename(os.path.dirname(r["run"])), None))
        by.setdefault(suite, []).append((cell, r))
    for suite, rows in sorted(by.items()):
        blas = sorted({str((r.get("fingerprint") or {}).get("blas_threads")) for _, r in rows})
        svc = sorted({json.dumps(r.get("service_thread_env"), sort_keys=True) for _, r in rows})
        exact = sum(1 for _, r in rows if r["exact"])
        mx = max(r["max_abs_diff"] for _, r in rows)
        cells = sorted(c[:4] for c, _ in rows)
        print(f"{label}: {suite}: records {len(rows)}, exact {exact}, max|d| {mx:.3g}, harness blas {blas}, service_thread_env {svc}")
        print(f"     cells {cells}")
    return by


print("[B1]")
summarize("parity_native_all", load("validation/validation-laneD/parity_native_all.jsonl"))
print("[B2]")
summarize("parity_l1_blas2", load("parity_l1_blas2.jsonl"))
print("[B3/B4]")
by = summarize("parity_confirmation_service_threads", load("validation/parity_confirmation_service_threads.jsonl"))
c3 = [c for c in by if "c3-" in c]
if c3:
    present = {c[:4] for c, _ in by[c3[0]]}
    print(f"     C3 cells absent from the parity file: {sorted({'c%03d' % i for i in range(12)} - present)}")
print("[B5] every cross-thread-count comparison in the evidence")
rows = []
for r in load("parity_blas1.jsonl"):
    rows.append(("harcot native svc vs harness blas1 (parity_blas1.jsonl)", r["run"], r["max_abs_diff"], r["cfg"].get("readout"), r["cfg"].get("ridge")))
for name in ("l1_service_tables.json", "c3_confirmation_service_tables.json", "c1_confirmation_service_tables.json"):
    t = json.load(open(os.path.join(R, "service", name)))
    for d in t.get("duplicates") or []:
        rows.append((f"{name} duplicates (service {json.dumps(d['this_threads'])} vs stored {json.dumps(d['stored_threads'])})", d["cell_id"], d["max_abs_fold_r2_diff"], None, None))
    for c in t.get("harness_comparison") or []:
        rows.append((f"{name} harness_comparison (g06 harness blas1 vs service)", c["cell_id"], c["max_abs_fold_r2_diff"], c["model"]["readout"], c["model"]["ridge"]))
groups = {}
for g, cell, d, ro, ri in rows:
    groups.setdefault(g, []).append((d if d is not None else 0.0, cell, ro, ri))
for g, lst in groups.items():
    lst.sort(reverse=True)
    over = [x for x in lst if x[0] > 5.3e-15 + 1e-30]
    print(f"  {g}: n {len(lst)}, max {lst[0][0]:.3g} ({str(lst[0][1])[-40:]} {lst[0][2]}/{lst[0][3]}), above 5.3e-15: {[(f'{x[0]:.2g}', str(x[1])[-14:], x[2], x[3]) for x in over]}")
# the g06 harness file's BLAS threads (the 'harness side' of the C1/C3 comparisons)
g06 = [json.loads(x) for x in gzip.open(os.path.join(R, "results", "g06_confirmation.jsonl.gz"), "rt")]
print("  g06 harness blas_threads:", sorted({str(r["fingerprint"]["blas_threads"]) for r in g06}))
