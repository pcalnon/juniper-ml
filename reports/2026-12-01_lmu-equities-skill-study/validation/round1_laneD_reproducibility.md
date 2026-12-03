# Round 1, lane D (reproducibility) -- the validator's final report, verbatim in substance

Agent: general-purpose, run 2026-12-02 from session 75283d98; its scripts and its list of verified commands are in
`validation-laneD/` (copied from the worktree's `tmp/validation-laneD/`; the extracted archive, the re-run outputs and
the re-mint copies, 62 MB, stay in that scratch directory). Reviewed: the note
`notes/JUNIPER_2026-12-01_JUNIPER-RECURRENCE_LMU-EQUITIES-SKILL-STUDY.md` and `README.md` of this directory.

One BLOCKER (17 evidence files gitignored), five MAJOR (the README recipe does not run as written among them), three
MINOR, five NITs. Everything the lane could re-derive matched the committed evidence exactly.

## Findings

1. **BLOCKER -- 17 evidence files would be left out of the commit.** The five `service/suites/*/cells.tar.gz` match
   `.gitignore:15` (`*.tar.gz`) and the twelve `*.console.log` match `.gitignore:52` (`*.log`)
   (`git check-ignore -v --stdin`, `git status --ignored`). The tarballs are the only lasting copy of each run's
   `ports.json`, `teardown.json`, manifest, crossval/train responses and dataset metadata, on which G.3's port-race
   evidence, the three service tables and the registry checksums depend. The archiving script
   `2026-12-01_lmu_equities_archive_evidence.py` writes a `cells/` tree, not tarballs: the tarring step is recorded
   nowhere. Fix: force-add (or negation rules), then confirm nothing under the directory is ignored.
2. **MAJOR -- CI will fail.** The three `base-*.yaml` in `util/experiments/suites/lmu-equities/` are experiment
   configs, not suites; `tests/test_experiment_suite_yamls.py` (run by `ci.yml:1166`) loads every YAML in that tree as
   a suite: 3 failures, 3 errors ("unknown top-level suite keys"); their `--dry-run` exits 2. Moving them changes every
   cell id (ids hash the `base_config` string): record the old-to-new mapping.
3. **MAJOR -- the CodeQL prescreen exits 1 with 9 predicted alerts.** An unused `defaultdict` import
   (`analyze.py:32`); the `gzip.open(...) if ... else open(...)` pattern (`analyze.py:39`, `plots.py:69`,
   `select.py:63`, `service_tables.py:123`). Fix: delete the import; `opener = gzip.open if p.endswith(".gz") else
   open` then `with opener(p, "rt") as fh`.
4. **MAJOR -- the README recipe does not run as written.** Step 3 writes `g01_ofat_service_knobs.jsonl` but step 4
   reads `s1_ofat.jsonl`; step 4 has no `--out`, and `selection.json` matches byte-for-byte only with `--top 12`; the
   g06 grid hash pinned in the note reproduces only when the four inputs are passed as the exact uncompressed
   `reports/.../results/*.jsonl` paths (the grid records its own command line); three placeholders
   (`<L1 suite dir>`, `<harcot ...>`, `<the 8 names>`); registration order reversed (the committed `datasets.json`
   registers the harcot store first, then L1; the README's order changes `path` and `source_run` of the 12
   development datasets); the step-2 parity command reproduces none of the four committed parity files; no command
   for the 1-thread and L1 2-thread parity variants, `--cells`, holdout-parity, fast-check grids g00b-d (15 of 39
   records), `null --datasets`, the probes, the C1/C3 suites, the service tables, the plots, or 6 of the 7 table
   commands (two need `--by`). Working forms: `validation-laneD/verified_commands.txt`.
5. **MAJOR -- the archive cannot be fed back into the scripts, and two checks pass while comparing nothing.** The
   registries (`path`, `source_run`) and the archived `registry.jsonl` (`run_dir`) hold absolute host paths and
   nothing re-points them at the extracted archive. With `run_dir` rewired to the extracted cells (no NPZs there),
   `parity` printed "parity: 0 mismatch(es)" and `registry` printed "0 datasets", both exiting 0. juniper-data's SEC
   shares cache expires after 7 days (`_SHARES_CACHE_TTL_DAYS = 7`, by file mtime); the archived `shares/v2` files are
   stamped about 2026-12-02 00:40Z, so from about 2026-12-09 a re-mint "with the same cache" fetches shares from the
   network again. The README's "without it, re-mint ... with the same cache" is circular (the cache is inside the
   archive), and the binaries exist as one copy on one host. Fix: an archive-root option failing when nothing is
   processed or an NPZ is missing; document the cache expiry; keep a second copy.
6. **MAJOR -- the environment is not recorded.** Datasets minted by juniper-data 0.17.1 in the `JuniperData` env
   (Python 3.14t) while run manifests list the driver env's editable "0.14.0"; the model is an editable install from
   juniper-recurrence branch `task/owner-is-the-overtoad` @1342ec72 (source differs from the v0.6.0 tag by one comment
   line); juniper-data-client editable @861ae435 and missing from the fingerprint; the harcot parity reference is
   committed in juniper-harcot only on branch `task/owner-is-the-overtoad` (88bb83a6); juniper-ml at 8da31214 but the
   manifests' `git` field is `{}`; OpenBLAS 0.3.34 on a Ryzen 7 2700; the fingerprint's `source_tree_sha256` hashes
   absolute paths. The service's BLAS thread count is nproc // (2 x max_parallel): 2 for L1/C3, 4 for C0, native for
   the C1 rerun -- running sequentially (the README's advice) changes it, and L1's 2-thread bit-exact parity then no
   longer applies.
7. **MINOR -- harness changes during the study are not disclosed.** The evidence carries 8 harness hashes; only
   3de20adb (g05-g07) is the committed file. S1 was stopped after 270 records and resumed under a changed harness
   (console log line 22). fast-check and holdout-parity records carry no fingerprint; `l1_service_tables.json` came
   from an older service-tables script. Measured mitigation: the committed harness re-ran 90 tasks covering every
   block of all six sweep versions from the archived NPZs and matched except wall-clock; it reproduced the service
   bit-exactly on 36 of 36 L1/harcot cells at native threads (the note claims 5 of 36 at 1 thread) and reproduced
   `holdout_parity_native.jsonl` exactly.
8. **MINOR -- L1, C0 and C3 still run in parallel** despite the README's known-trap advice; in C3, cells c001 and
   c002 shared data port 8110.
9. **MINOR -- note structure and references.** Part E sits between G.1 and G.2; G.3a sits under I.3; Part J is empty
   though the Status line says it records the review rounds; a private auto-memory slug is cited as a source; "harcot's
   base" does not name `juniper-harcot/conf/base/recurrence-equities.yaml`; lanes A and B wrote 589 files (5.3 MB)
   into `validation/`, which a `git add` of the directory would commit.
10. **NITs.** The c0 suite header names `c1-confirmation.yaml`; the c1/c3 headers cite `.jsonl` where the committed
    file is `.jsonl.gz`; the L1 comment says look-back 256 drops a fold only "in a single-ticker pool" but all six
    universe-windows have 4 folds; the README says "at most about 1e-15" then quotes 6.9e-13;
    `JUNIPER_EXP_PROJECT_DIR=$PWD` contradicts `experiment_stack.bash:63`, and Prometheus target files went to
    `<worktree>/juniper-deploy/`; `cmd_registry` pairs `meta_files[0]` with `npz[0]` from unsorted globs, so it would
    mispair the C1-first run dirs that hold two datasets.

## Verified

- **Integrity:** the archive's sha256 and all 104 members (sha256, size) match `binaries_manifest.json`; all 44
  registry entries match the manifest and the archived NPZs; across 75 archived metadata files each dataset id has
  one checksum, equal to the registry's.
- **Results:** all 7 `.jsonl.gz` decompress to the recorded sha256 and line counts, with `gzip -n` headers.
- **Byte-identical re-derivations:** all 7 tables, `selection.json`, the g06 grid, `null_reference_dev.json`, the 4
  probes, both registries. **Content-identical:** the L1, C1 and C3 service tables rebuilt from archive-only inputs;
  the archived L1 files equal the live run root (180 of 180) and the stored parity values (36 of 36).
- **Dry runs:** the four real suites validate; their cell ids and order equal the archived manifests; the YAML hashes
  match except for the first C1 run.
- **G.3 port race:** supported -- same-second groups and shared ports in the first C1 run (teardowns 01:36:08Z /
  01:36:27Z) and in C3 (c001/c002); none in L1 (33 groups), C0 (8) or the C1 rerun; three run dirs of the first C1
  run each hold two datasets.
- **Freeze order:** selection inputs end 01:33:25Z, the frozen files are written 01:33:55Z, g06 records start
  01:34:40Z, the service suites start 01:35:50Z.
- **Cache:** the live cache equals the archive (60 of 60); L1's re-mints are byte-identical NPZs (12 of 12).
- **Conventions:** script headers and the note's filename follow convention; G-TMP passes; no `/tmp` paths.
