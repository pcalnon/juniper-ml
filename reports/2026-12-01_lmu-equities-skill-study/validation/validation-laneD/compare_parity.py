"""Lane D validation: committed-harness parity output vs the committed parity evidence.

argv: MINE_JSONL BLAS1_JSONL NATIVE_JSONL
"""
import json
import sys


def load(p):
    with open(p) as fh:
        # keyed by the run dir's cell component: parity_blas1.jsonl predates the cell_id field
        return {json.loads(line)["run"].rstrip("/").split("/")[-2]: json.loads(line) for line in fh if line.strip()}


mine, b1, nat = load(sys.argv[1]), load(sys.argv[2]), load(sys.argv[3])
exact = sum(r["exact"] for r in mine.values())
diag = sum(r["diagnostics_equal"] for r in mine.values())
mx = max(r["max_abs_diff"] for r in mine.values()) if mine else None
print(f"committed harness, native threads: {len(mine)} cells; exact {exact}; diagnostics equal {diag}; max |diff| {mx}")
same_stored = sum(1 for c, r in mine.items() if c in b1 and r["stored_fold_r2"] == b1[c]["stored_fold_r2"])
print(f"stored service fold r2 identical to parity_blas1.jsonl's: {same_stored} of {sum(1 for c in mine if c in b1)}")
for c, r in sorted(mine.items()):
    if c in nat:
        print(f"  {c}: harness fold r2 == parity_blas_native.jsonl's: {r['harness_fold_r2'] == nat[c]['harness_fold_r2']}; exact vs service: {r['exact']}")
nonexact = [(c, r["max_abs_diff"]) for c, r in sorted(mine.items()) if not r["exact"]]
print("non-exact cells:", nonexact)
print("fingerprint harness:", {r["fingerprint"]["harness_sha256"][:12] for r in mine.values()}, "threads:", {r["fingerprint"]["blas_threads"] for r in mine.values()})
