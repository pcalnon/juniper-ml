"""Round-2 lane c: write fixes.json and check that every `old` is an exact substring of its file, unique in it, and that
the fixes apply in order without one consuming another's `old` (applied to an in-memory copy; nothing is written but
fixes.json and the applied preview in this directory).
Usage: python3 -I s30_make_fixes.py WORKTREE_ROOT"""

import json
import os
import sys

W = sys.argv[1]
README = "reports/2026-12-01_lmu-equities-skill-study/README.md"
V = os.path.join(W, "tmp", "validation-r2-c")

F = []


def fix(fid, old, new, file=README):
    F.append({"id": fid, "file": file, "old": old, "new": new})


fix(
    "R2C-01-cache-absolute",
    'CACHE="$HOME/.local/state/juniper-harcot/equities-cache"   # or tmp/lmu-archive/equities-cache',
    'CACHE="$HOME/.local/state/juniper-harcot/equities-cache"   # or "$PWD/tmp/lmu-archive/equities-cache": run_suite refuses a relative path (exit 2)',
)
fix(
    "R2C-02-k15-both-registries-k21-juniper-data",
    "Section K15 opens the NPZs through the committed registry's paths. On another host, point those paths at a rehomed\nregistry first (copy it over `datasets.json` in a scratch checkout).",
    "Section K15 opens the NPZs through BOTH committed registries' paths. On another host, copy the two rehomed\nregistries over `datasets.json` and `datasets_confirmation.json` in a scratch checkout: replacing `datasets.json`\nalone fails in K15 (`FileNotFoundError` on a confirmation NPZ, exit 1). Section K21 reads\n`juniper_data/generators/equities/defaults.py` from a juniper-data checkout beside the juniper-ml checkout (beside the\nprimary checkout when run from a worktree); without one it fails too.",
)
fix(
    "R2C-03-g07-check",
    "$PY $H holdout --registry $REG --grid $R/grids/g07_holdout_dev.json --out tmp/g07_holdout_dev.jsonl",
    "$PY $H holdout --registry $REG --grid $R/grids/g07_holdout_dev.json --out tmp/g07_holdout_dev.jsonl > tmp/g07_holdout_dev.console.log\ncmp tmp/g07_holdout_dev.console.log $R/results/g07_holdout_dev.console.log   # BYTE; the 48 records equal the committed ones in order, apart from `fingerprint`\n# (holdout records carry no task_id: section 3's compare script fails on them with KeyError)",
)
fix(
    "R2C-04-compare-script-limits",
    "and ignoring wall-clock, use `python3 util/ad-hoc/2026-12-02_lmu_equities_compare_results.py tmp/X.jsonl $R/results/X.jsonl.gz`.",
    "and ignoring wall-clock, use `python3 util/ad-hoc/2026-12-02_lmu_equities_compare_results.py tmp/X.jsonl $R/results/X.jsonl.gz`\n(for g01 the committed file is `results/s1_ofat.jsonl.gz`). It pairs records by `task_id`, so it cannot read `holdout`\noutput; it counts distinct task ids, not records (g06: 32 for 40 records; a fresh g01 writes 1188 records for S1's\n1152, with the same 1140 ids); and it does not flag a fresh task that the committed file lacks.",
)
fix(
    "R2C-05-rerun-script-export-and-exit",
    "`bash util/ad-hoc/2026-12-02_lmu_equities_rerun_late_evidence.bash` runs the last six commands and checks each one\n(note B.5; output `validation/rerun_late_evidence.txt`). It honours `REG` and `REGC` from the environment.",
    "`bash util/ad-hoc/2026-12-02_lmu_equities_rerun_late_evidence.bash` runs the last six commands and checks each one\n(note B.5; `validation/rerun_late_evidence.txt` holds its comparisons section). It reads `REG` and `REGC` from the\nenvironment, and the assignments above are not exported: run `export REG REGC` first, or it uses the committed\nregistries. Its exit status reflects only the last comparison: a failed `cmp` prints a complaint (on stderr when one\nfile is a prefix of the other), the file's \"byte-identical\" line is simply missing, and the script carries on to exit\n0; check that all three lines are present.",
)
fix(
    "R2C-06-holdout-parity-fingerprint",
    "# records equal holdout_parity_native.jsonl",
    "# 4 of 4 exact; records equal holdout_parity_native.jsonl apart from `fingerprint`, which that file predates",
)
fix(
    "R2C-07-parity-off-host",
    "`parity` needs each run's NPZ, which lives in the harcot store or a live run root, not in the archived cells. It\nexits 1 when it compares nothing.",
    "`parity` needs each run's NPZ, which lives in the harcot store or a live run root, not in the archived cells. It\nexits 1 when it compares nothing. juniper-harcot does not track its store's NPZs (its `.gitignore` lists\n`reports/studies/**/binaries/`), so off the study host no command of this section runs as written. The archive holds\nevery NPZ: copy into each run dir the archive member whose `dataset_id` the run's `manifest.json` names, as\n`<run>/binaries/data/<dataset_id>.npz` in the harcot store or `<run>/data/<dataset_id>.npz` in a rehomed suite, and\npoint `parity` (or `holdout-parity`) at that store or suite dir. Round 2 reproduced two harcot cells this way (parity\nand holdout-parity) and five L1 and C3 cells, C3's `c001` included, all exactly.",
)
fix(
    "R2C-25-c3-c001-from-archive",
    "- C3, 11 of 11 at 2 threads (its `c001` has no NPZ of its own to re-read);",
    "- C3, 11 of 11 at 2 threads (its `c001` has no NPZ of its own to re-read; given the archive's NPZ for the dataset\n  its manifest names, it is exact too, round 2);",
)
fix(
    "R2C-08-gzip-level-and-counts",
    "written by `gzip -n -9`; `jsonl_sha256_before_gzip.txt` holds the uncompressed hashes and line counts",
    "written by `gzip -n -9`, except the two `g10_posthoc_*` files (`gzip -n`, default level 6); `jsonl_sha256_before_gzip.txt` holds the uncompressed hashes, and the line counts of all but the two g10 files (108 and 24 lines)",
)
fix(
    "R2C-09-registry-merges-into-out",
    "$PY $H registry --harcot-study $HARCOT --out tmp/datasets.json",
    "rm -f tmp/datasets.json tmp/datasets_confirmation.json   # registry merges into an existing --out: a leftover file keeps its entries\n$PY $H registry --harcot-study $HARCOT --out tmp/datasets.json",
)
fix(
    "R2C-10-native-threads",
    "Numbers reproduce bit for bit at the BLAS thread count the service used:",
    "Numbers reproduce bit for bit at the BLAS thread count the service used. \"Native\" is OpenBLAS's default: 16 threads\non the study host's 16 logical CPUs, and only while `OMP_NUM_THREADS`, `OPENBLAS_NUM_THREADS` and `MKL_NUM_THREADS`\nare unset (`--blas-threads native` leaves the caller's environment alone). On another host pass `--blas-threads 16`;\nbit-exactness on another CPU was not tested.",
)
fix(
    "R2C-11-service-tables-scope",
    "The service tables are CONTENT-identical (their `suite` and run paths differ by host).",
    "Built from the archived suites (rehomed), the service tables are CONTENT-identical (their `suite`, `run` and\n`stored_run` paths differ); built from the study's live suite dirs they are BYTE. The L1 table's `duplicates` come\nfrom the harcot store: without it the script writes none and still exits 0. A fresh run of the suites above has new\ncell ids (below), so its tables differ in every `cell_id`; it also runs C3 at native threads instead of 2 (not\nmeasured).",
)
fix(
    "R2C-12-environment-host-only",
    "python3 util/ad-hoc/2026-12-01_lmu_equities_environment.py --study-dir $R --out tmp/environment.json   # refresh the record",
    "python3 util/ad-hoc/2026-12-01_lmu_equities_environment.py --study-dir $R --out tmp/environment.json   # refresh the record (study host only: it reads /home/pcalnon/Development/python/Juniper and runs git in the sibling checkouts)",
)
fix(
    "R2C-13-data-client",
    "OpenBLAS 0.3.34, juniper-recurrence 0.8.1, juniper-recurrence-model 0.6.0 (editable, juniper-recurrence `1342ec72`) and\njuniper-model-core 0.3.2.",
    "OpenBLAS 0.3.34, juniper-recurrence 0.8.1, juniper-recurrence-model 0.6.0 (editable, juniper-recurrence `1342ec72`),\njuniper-model-core 0.3.2 and juniper-data-client 0.6.0 (editable, `861ae435`; the harness calls its\n`validate_npz_contract`).",
)
fix("R2C-14-run-suite-lines", "`util/experiments/run_suite.py:500-528`", "`util/experiments/run_suite.py:502-530`")
fix(
    "R2C-15-round-2-claim",
    "round-1 corrections; round 2 executed them from a clean extraction of the archive.",
    "round-1 corrections; round 2 re-executed them from a clean extraction of the archive (its findings: note Part J).",
)
fix(
    "R2C-16-sec-mtimes-utc",
    "The archived files carry\n  2026-12-02 mtimes, so without `-m` a re-mint from this cache after 2026-12-09 fetches share counts from the network\n  again instead of reusing the cached ones. `-m` stamps them with the extraction time.",
    "The 20 archived SEC files carry\n  mtimes from 2026-12-02T00:34Z to 00:44Z (the evening of 2026-12-01 on the study host's US Central clock), so without\n  `-m` a re-mint from this cache from 2026-12-09T00:34Z on fetches share counts from the network again instead of\n  reusing the cached ones. `-m` stamps them with the extraction time, which buys 7 days from the extraction.",
)
fix(
    "R2C-17-known-trap-mtime",
    "- Extract the archive with `tar -xzmf`, or a re-mint after 2026-12-09 refetches SEC share counts.",
    "- Extract the archive with `tar -xzmf`, or a re-mint from 2026-12-09T00:34Z (UTC) refetches SEC share counts; with\n  `-m`, a re-mint more than 7 days after the extraction still does.",
)
fix(
    "R2C-18-rehome-comment",
    "# an archived suite (SUITE = one of service/suites/*): its cells hold no NPZs, which only `parity` needs",
    "# an archived suite (SUITE = one of service/suites/*): its cells hold no NPZs, which `parity`, `holdout-parity` and `registry` need",
)
fix(
    "R2C-19-both-commands",
    "Both commands are BYTE against the\n# committed registries when run against the study's run roots.",
    "The two registries are BYTE against\n# the committed ones when the three commands run against the study's run roots.",
)
fix("R2C-20-21-MB", "(11 MB of untracked .jsonl", "(21 MB of untracked .jsonl")
fix(
    "R2C-21-run-root-cell-ids",
    "- the C1 rerun, 12 of 12 at native threads.",
    "- the C1 rerun, 12 of 12 at native threads.\n\nThe parity records of a run-root suite carry `cell_id` \"juniper-experiments\" (the run manifests' `cell_id` is null):\nmap each record's `run` through the suite's `registry.jsonl`. For the same reason `--cells` selects nothing in a run\nroot (exit 1).",
)
fix(
    "R2C-22-known-traps-cache-and-append",
    "- The registries' absolute paths must be rehomed on any other host; `parity` and `registry` exit 1 when they find\n  nothing.",
    "- The registries' absolute paths must be rehomed on any other host; `parity` and `registry` exit 1 when they find\n  nothing.\n- `--shared-equities-cache` must be an absolute path (run_suite exits 2 otherwise).\n- `parity`, `holdout-parity`, `holdout`, `fast-check` and `dm-lags` append to `--out`, and `registry` merges into it:\n  start each from an absent output, or its BYTE comparison fails.",
)
fix(
    "R2C-23-cell-id-hash-string",
    "`run_suite` hashes the base\nconfig's path into each cell id",
    "`run_suite` hashes the suite's\n`base_config` string (the relative reference as written, not the resolved path) into each cell id",
)
fix(
    "R2C-24-fast-check-append",
    "done                                                                                                                # 67 of 67 identical",
    "done                                                                                                                # 67 of 67 identical (fast-check appends: start without tmp/fast_check.jsonl)",
)

ok = True
texts = {}
for f in F:
    path = os.path.join(W, f["file"])
    texts.setdefault(f["file"], open(path).read())
    n = texts[f["file"]].count(f["old"])
    if n != 1:
        ok = False
    print(f"{f['id']}: occurrences of old in {f['file']}: {n}")
# apply in order to an in-memory copy: each old must still be present exactly once when its turn comes
preview = {k: v for k, v in texts.items()}
for f in F:
    n = preview[f["file"]].count(f["old"])
    if n != 1:
        ok = False
        print(f"  SEQUENTIAL CONFLICT {f['id']}: {n} occurrence(s) when applied in order")
    preview[f["file"]] = preview[f["file"]].replace(f["old"], f["new"], 1)
with open(os.path.join(V, "fixes.json"), "w") as fh:
    json.dump(F, fh, indent=1)
with open(os.path.join(V, "README.with_fixes.preview.md"), "w") as fh:
    fh.write(preview[README])
print("all olds unique and sequentially applicable:", ok, "| fixes:", len(F))
