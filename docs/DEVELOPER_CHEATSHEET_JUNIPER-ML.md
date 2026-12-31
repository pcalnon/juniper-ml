# Developer Cheatsheet — juniper-ml

**Version**: 1.0.82
**Date**: 2026-12-31
**Project**: juniper-ml

---

## Common Commands

| Command                                                | Description                                     |
|--------------------------------------------------------|-------------------------------------------------|
| `pip install -e ".[all]"`                              | Install meta-package with all extras (editable; multi-GB — pulls torch via `[worker]`) |
| `pip install -e ".[clients]"`                          | Install just the HTTP/WS client libraries (editable) |
| `pip install -e ".[worker]"`                           | Install just the distributed training worker (editable) |
| `pip install -e ".[servers]"`                          | Install just the service distributions: canopy + cascor + data, with their clients (editable) |
| `pip install -e ".[tools]"`                            | Install shared tooling: ci/doc/config tools + model-core + observability + service-core (editable) |
| `pip install -e ".[recurrence]"`                       | Install Δt-native recurrence stack: model + FastAPI app + HTTP client (editable) |
| `python -m build && twine check dist/*`                | Build and validate package                      |
| `python3 util/run_tests.py`                            | Run every regression suite and package lane with CI's own commands (`-j auto`, past failures, failures re-run alone); `--help` for the selectors. [REFERENCE — Running tests locally](REFERENCE.md#running-tests-locally) |
| `python3 util/run_tests.py safe_merge 'soak_*' doc-tools -k cap` | Run a subset: a suite, a glob of suites, a package lane, only the tests matching `cap`; `--list` shows what a selector picks |
| `python3 util/run_tests.py --changed` / `--failed`     | The jobs the branch touches (vs `origin/main`; a subset, not CI parity) / the last run's failures again |
| `python3 -m unittest -v tests/test_wake_the_claude.py` | Run launcher regression tests                   |
| `python3 -m unittest -v tests/test_pyproject_extras.py`| Lint extras schema + docs↔pyproject pin lockstep |
| `python3 -m unittest -v tests/test_publish_testpypi_verify.py` | Gate 1 two-phase verify + bounded TestPyPI poll (no `sleep 30`) |
| `python3 -m unittest -v tests/test_publish_release_only_trigger.py` | All `publish*.yml` stay `release: published` only (no `push:`) |
| `bash scripts/test_resume_file_safety.bash`            | Run resume file safety regression               |
| `pre-commit run --all-files`                           | Run all pre-commit hooks                        |
| `juniper-check-doc-links --exclude tmp --cross-repo skip` | Validate doc links (CI-parity mode, scratch `tmp/` skipped; install via `pip install juniper-doc-tools`) |
| `util/juniper_plant_all.bash`                          | Start the host-level Juniper stack with health gates |
| `util/get_cascor_status.bash`                          | Query host-mode cascor status (`CASCOR_HOST` / `CASCOR_PORT`, default `localhost:8201`) |
| `util/juniper_chop_all.bash`                           | Stop the host-level stack from `JuniperProject.pid` |
| `util/juniper_plant_all.bash --systemd`                | Start via `systemctl --user` (no pidfile; curl required) |
| `util/juniper_chop_all.bash --systemd`                 | Stop via `systemctl --user` (reverse order; soft-fail; no pidfile path) |
| `util/install_duplicati_timer.bash`                    | Install (copy, not symlink) the `systemd --user` Duplicati backup lane; does **not** enable the timer |
| `systemctl --user enable --now duplicati-backup.timer` | Enable the overnight timer **after** a first full backup and a restore drill |
| `systemctl --user list-timers duplicati-backup.timer`  | Confirm the next `duplicati-backup.timer` fire time |
| `util/juniper-backup.bash --dry-run`                   | Preview per-repo `.tbz2.gpg` archives (writes nothing) |
| `util/juniper-backup.bash`                             | Build-once, replicate ciphertext to every attached configured drive |
| `gpg -d ARCHIVE.tbz2.gpg \| tar -xjf -`                | Restore one repo archive (bzip2; needs a recipient YubiKey) |
| `util/experiment_stack.bash --dry-run --up --cascor`   | Preview a per-run experiment stack (ports 8110–8289; no side effects) |
| `util/experiment_stack.bash --up --cascor --config PATH` | Bring up data+cascor for one experiment run (`--recurrence` for LMU) |
| `python util/experiments/run_experiment.py --config PATH --run-dir RUN_DIR` | Drive one YAML against the run's `ports.json` (plots + stats + manifest) |
| `python util/experiments/run_suite.py --suite util/experiments/suites/perf/pf1-cascor-spiral-repeats.yaml --dry-run` | Expand a PF suite; inspect cells before a live run |
| `JUNIPER_SUITE_GRAFANA_BRIDGE=1 python util/experiments/run_suite.py --suite util/experiments/suites/perf/pf1-cascor-spiral-repeats.yaml` | Live PF-1 (bridge required for p50/p95 scrape) |
| `python util/experiments/run_suite.py --suite util/experiments/suites/p4/e-a-cascor-budget-sweep.yaml --dry-run` | Expand a P4 campaign suite (no writes); see [REFERENCE — P4 Campaign Suites](REFERENCE.md#p4-campaign-suites) |
| `python util/experiments/read_run_metrics.py SUITE_DIR` | Read ratified perf metrics (last-row `step_count` / `step_sum`) |
| `python util/experiments/make_baseline.py --tag TAG --suite SUITE_DIR` | Bless a suite as a named Q-8 baseline (operator-only; no `--force`) |
| `python util/experiments/compare_baseline.py --baseline TAG --suite SUITE_DIR` | Split compare vs a baseline (exit 0/1/2). Sound since #1743; CI-wiring is an open **Overtoad** decision. |
| `python util/experiments/make_baseline.py --tag TAG --suite SUITE_DIR --dry-run` | Validate a Q-8 baseline; writes nothing. No `--force`. |
| `python3 -m unittest -v tests/test_read_run_metrics.py` | Perf-lane reader regressions (last-row count, fingerprint) |
| `python3 -m unittest -v tests/test_make_baseline.py` | Baseline refusals (work invariant, mixed workload, no `--force`) |
| `python util/experiments/run_suite.py --suite PATH` | Drive a multi-cell suite; `aggregate.csv` + `REPORT.md` carry `step_count` / mean step beside de-ratified `wall_seconds` |
| `python util/experiments/run_suite.py --suite PATH --compare-baseline TAG` | Same, plus a reporting-only comparator verdict in `REPORT.md` (FAIL still exits 0) |
| `python util/experiments/run_suite.py --suite PATH --dry-run` | Preview suite expansion + `--up` / drive / `--down` (writes nothing) |
| `python util/experiments/run_suite.py --suite PATH --resume SUITE_ID` | Re-run non-`succeeded` cells only |
| `python util/experiments/run_suite.py --reaggregate SUITE_DIR` | Re-render a finished suite's `aggregate.csv` + `REPORT.md` from disk; launches nothing (APD-ML-002 backfill) |
| `jq '{outcome, phases}' "$RUN_DIR/manifest.json"` | Recurrence phase record (W0.3): `degraded` vs a plot-only exit 1 |
| `python util/experiments/read_run_metrics.py --run RUN_DIR --json` | Read ratified perf metrics; recurrence → `work_countable: false` (use JSON; the table is cascor-shaped) |
| `jq '.outcome.timings' $RUN_DIR/artifacts/results/stats.json` | Read Wave 2.6 timings; recurrence train/crossval live here, not under `.recurrence` |
| `jq '.cascor.training_step_duration.basis, .provenance.metrics_scraped.scrape_confirmed' $RUN_DIR/artifacts/results/stats.json` | Per-poll (not per-step) p50/p95; scrape_confirmed is tri-state |
| `jq '{schema, eval: .cascor.eval_scalars, in_loop: .cascor.eval_scalars_in_loop}' $RUN_DIR/artifacts/results/stats.json` | Cascor eval scalars = the final evaluation (`split`, `n_samples`, `held_out`, or `absent` + why); in-loop values beside them. `/1` files hold in-loop values in `eval_scalars` (juniper-ml#2064) |
| `jq '.cascor.eval_scalars.accuracy, .recurrence.theta' $RUN_DIR/artifacts/results/stats.json` | `0` / `0.0` is a measured value (`- accuracy: 0`, a bar of height 0, `test_*` column kept when `split` is `test`). A bool is text in `summary.md` and is dropped from the plot and from `aggregate.csv`. `train.theta: 0` stays `explicit`. [A zero is a measured value](REFERENCE.md#a-zero-is-a-measured-value) |
| `python util/experiments/read_run_metrics.py SUITE_DIR` | Read ratified `step_count` / `mean_step_seconds` (not `wall_seconds` / `timings.drive`) |
| `python util/experiments/make_baseline.py --tag TAG --suite SUITE_DIR` | Bless suite runs under `~/.local/state/juniper-experiments/baselines/<TAG>/` |
| `python util/experiments/compare_baseline.py --baseline TAG --suite SUITE_DIR` | Split-compare a suite to a Q-8 baseline (exit 0 PASS/WAIVED, 1 FAIL, 2 REFUSED) |
| `util/experiment_stack.bash --down RUN_ID`             | Tear down a run (pidfile-first; keeps `artifacts/`) |
| `python util/experiments/list_runs.py`                 | List experiment `RUN_DIR`s (directory-truth; default `~/.local/state/juniper-experiments`) |
| `python util/experiments/list_runs.py --json --state not_stopped` | List runs whose teardown left a process running. `--prune` never deletes this state |
| `python util/experiments/list_runs.py --prune --older-than 7 --dry-run` | Preview prune of `down`/`stale` runs older than 7 days (never deletes; never a `not_stopped` or `up?` run, nor a symlinked run id) |
| `/opt/miniforge3/envs/JuniperCascor1/bin/python util/ad-hoc/2026-10-04_recurrence_equities_cv_matrix.py replay --data-url URL --recurrence-url URL --out-dir DIR` | W0.8 HTTP replay of the E-H crossval body and a no-model-keys control on a per-run stack (URLs from that run's `ports.json`). Exit 0 is not HTTP 200 |
| `python3 -m unittest -v tests/test_list_runs.py`       | Lister/pruner state + `--prune` safety pins |
| `LD_LIBRARY_PATH= /opt/miniforge3/envs/JuniperCanopy1/bin/python util/ad-hoc/e2e_seg17_topology_driver.py --step probe` | Score Topology-tab rows against isolated `:8051` (`STEPS` names only) |
| `util/ad-hoc/2026-09-04_canopy_verify_instance.bash up SRC [PORT]` | Second canopy from a worktree (default `:8052`); does not restart `:8051` |
| `python util/experiments/read_run_metrics.py SUITE_DIR` | Read ratified perf metrics (last-row `step_count` / `step_sum` + `completion_reason`) |
| `python util/experiments/make_baseline.py --tag TAG --suite SUITE_DIR` | Bless a suite as a named Q-8 baseline (operator-only; no `--force`) |
| `python util/experiments/compare_baseline.py --baseline TAG --suite SUITE_DIR` | Split compare vs a baseline (exit 0/1/2). Same-branch FAIL is a real move; branch flip REFUSES. **Do not wire to CI.** |
| `python util/agent_suite_doctor.py --json`             | Custom-agent suite health check (OK/WARN/FAIL; discovery fail-closed) |
| `python util/fleet_triage/predict_merge.py --pr N --json` | Predicted-merge triage for one open PR (throwaway scratch repository on the checkout's objects; never pushes) |
| `python3 util/ruleset_scope_guard.py` | Assert this repo's rulesets are not scoped `~ALL` (Quality Gate hard need) |
| `python3 util/ruleset_scope_guard.py --fleet` | Same check across all 14 Juniper repos (the 4 private ones need `JUNIPER_RULESET_READ_TOKEN` or `GH_TOKEN=$(gh auth token)`) |
| `python3 -m unittest -v tests/test_ruleset_scope_guard.py` | Hermetic gate for the ~ALL-scope guard |
| `python util/fleet_triage/predict_merge.py --batch --json` | Batch triage + same-file cluster map + heal-first merge order |
| `juniper-symbol-loss-check --base ORIGIN --head HEAD` | AST symbol-loss screen (same CLI as `main-verify`) |
| `util/reap_pytest_orphans.bash --dry-run`              | List orphaned Juniper pytest multiprocessing children (no kill) |
| `python3 util/soak_run_probe.py --dry-run`             | Preview next pointer-follow soak probe (no `claude` required) |
| `python3 util/soak_run_probe.py`                       | Run least-covered soak probe; writes `scoring_packet.md` |
| `python3 util/soak_ledger.py status`                   | Soak verdict + escalations (exit 1 is often by design) |
| `python3 -m unittest -v tests/test_soak_ledger.py`     | Soak ledger regressions (`util/` is not pre-commit-gated) |
| `python3 util/soak_run_probe.py --probe-id ID [--force]` | Run a named soak probe; `--force` if verdict is terminal |
| `python3 -m unittest -v tests/test_soak_run_probe.py`  | Soak wrapper regressions (`util/` is not pre-commit-gated) |
| `python3 util/ad-hoc/cascor_freeze_tell.py`            | Cascor-primary freeze tell (exit 1 = in force; 0 ≠ no importer) |
| `python3 util/soak_run_probe.py --probe-id FULL-SLUG`  | Run a named soak probe (full slug; do not `--force`) |
| `python util/env_floor_drift_check.py --repo-root PATH --env NAME` | Floor-drift: installed `juniper-*` vs pyproject floors (I-2) |
| `util/check_conda_env_torch.bash JuniperCascor1` | Classify P-5 / May-7 torch._C shadow (exit 0/1/2/3/4; does not rebuild) |
| `python util/fleet_triage/predict_merge.py --pr N --json` | Predicted-merge triage for one open PR (throwaway scratch repository on the checkout's objects; never pushes) |
| `python util/fleet_triage/predict_merge.py --batch --json` | Batch triage + same-file cluster map + merge order |
| `python3 util/ad-hoc/2026-08-31_resident_gap_triage.py . --min-score 3` | Rank source comments that are hazard-shaped and resident nowhere |
| `python3 util/ad-hoc/2026-08-31_resident_gap_triage.py ../juniper-cascor --self-check --agents tmp/pre609.md` | Positive control: cascor `max_epochs` split must score ≥ 3 and rank top 5 |
| `python3 util/ad-hoc/2026-08-28_hazard_triage.py juniper-canopy --min-score 2` | Rank *already-resident* `AGENTS.md` blocks (`gh api` on GitHub `main`) |
| `python util/snapshot_index.py --scan --root ROOT` | Append-only index of `ROOT/*.h5` (`snapshots_index.jsonl`) |
| `python util/snapshot_index.py --root ROOT --stats` | Summarize the index (needs `--scan` first) |
| `python util/snapshot_classify.py --root ROOT --stats` | Index-stage population table (~1s; two axes) |
| `python util/snapshot_classify.py --root ROOT --stage load --sample 300` | Load-stage cost probe (`--write` refuses `--sample`) |
| `python util/snapshot_classify.py --root ROOT --from-sidecar --category fails_to_load` | Query stored load verdicts (do not re-derive) |
| `python util/snapshot_backfill.py --root ROOT --write` | Consolidate labeled record (`observed`/`measured`/`inferred`/`population`) |
| `python util/snapshot_backfill.py --root ROOT --explain NAME` | Print one snapshot's provenance; identity is never invented |
| `python3 -m unittest -v tests/test_snapshot_index.py tests/test_snapshot_classify.py tests/test_snapshot_backfill.py` | Sidecar-chain regressions (no `--prune` on any tool) |
| `python util/snapshot_attribute.py --null-only` | Print per-dataset untrained floors (no sidecar write) |
| `LD_LIBRARY_PATH= /opt/miniforge3/envs/JuniperCanopy1/bin/python util/ad-hoc/e2e_w6_dataset_driver.py --steps 1,2,4,7` | W6 dataset COLD-migration driver (stops before restart-confirm wipe) |
| `LD_LIBRARY_PATH= /opt/miniforge3/envs/JuniperCanopy1/bin/python util/ad-hoc/e2e_seg16_dataset_driver.py --step start,toolbar,selector` | §3.6 Dataset View driver (`--step` is required; select is inert) |
| `python util/snapshot_attribute.py --sample 300 --seed 4242 --json` | Sampled attribution probe (`--seed` samples snapshots, **not** generators) |
| `python3 -m unittest -v tests/test_snapshot_attribute.py` | Attribution regressions incl. dataset-instance pin (#1333) |
| `python util/ad-hoc/2026-09-04_x7_offload_census_v2.py` | X7 exploratory census (after #1631; the canopy gate is authority for `main.py`) |
| `LD_LIBRARY_PATH= /opt/miniforge3/envs/JuniperCanopy1/bin/python util/ad-hoc/e2e_seg17_topology_driver.py --step topostate` | Score M-TOPOLOGY-13/-18 alone (do not append after `topo`) |
| `python3 util/ad-hoc/2026-08-25_p5_port_memory_budget.py measure-growth . --days 30 --ref origin/main` | 30-day `AGENTS.md` burn (median / p90 / max); planning slack, not a CI input |
| `python3 util/ad-hoc/2026-08-26_p5_fleet_state.py` | Nine-repo memory-budget census from GitHub API (chars, not bytes) |
| `python util/memory_budget_check.py --json` | This checkout's ceiling / chars / headroom (CI gate only) |
| `python util/ad-hoc/e2e_f039_topoprobe_instrument.py apply --checkout CANOPY --target metrics` | Instrument a canopy store writer (revert before commit) |
| `LIBTORCH= LD_LIBRARY_PATH= /opt/miniforge3/envs/JuniperCanopy1/bin/python util/ad-hoc/e2e_f039_metrics_store_soak.py` | Hold a live tab so the metrics store can tick |
| `python util/ad-hoc/e2e_f039_topoprobe_instrument.py report --log LOG --target metrics` | Read the **whole** TOPOPROBE series, not its head |
| `python3 util/memory_index_check.py` | Check the Claude Code `MEMORY.md` index (200 lines / 25k bytes; new-row hook ≤ 120) |
| `python3 util/memory_index_check.py --accept` | Grandfather current slugs + record one growth sample (always exit 0) |
| `python3 -m unittest -v tests/test_memory_index_check.py` | Hermetic index-gate suite (CI cannot see `~/.claude`) |
| `python util/ad-hoc/2026-08-10_ruleset_context_audit.py` | Fleet required-context audit (BLOCKING / Tier 1 / path-gated; read-only) |
| `python util/ad-hoc/2026-08-10_ruleset_context_audit.py --json --repo juniper-ml` | Same, one repo, JSON (exit 1 on BLOCKING **or** probe error) |
| `python3 util/ad-hoc/2026-08-20_require_context_safely.py --status` | Census required contexts on the 9-repo roster (never writes) |
| `python3 util/ad-hoc/2026-08-20_require_context_safely.py --repo juniper-ml --context 'Memory Budget' --amend-integration-id` | Dry-run re-pin of an already-required context (#1612) |
| `python3 -m unittest -v tests/test_require_context_safely.py` | Hermetic ruleset-writer gate (find_ruleset, roster, amend pre-flight) |
| `python3 util/ad-hoc/e2e_unfilled_rows.py`             | List placeholder E2E matrix `status` cells (ledger, not the estimator) |
| `python3 util/ad-hoc/e2e_matrix_fill.py --verdicts TSV` | Dry-run fill of C2.*/M-* status cells (pass `--write` to apply) |
| `LD_LIBRARY_PATH= python util/ad-hoc/e2e_f027_queues.py --tab 'Candidate Metrics'` | F-CANOPY-027 queued-vs-unwired probe (live isolated canopy; `JuniperCanopy1`; `JUNIPER_E2E_CANOPY_URL` default `http://127.0.0.1:8051`) |
| `python3 util/ad-hoc/2026-09-02_worktree_inuse_probe.py WT [WT ...]` | Wider in-use check: STRONG cwd/open-fd exit 1; WEAK cmdline is CAUTION only |
| `python3 util/ad-hoc/e2e_finding_triage.py`                | Canopy E2E ledger triage (header-only; WITHDRAWN ≠ ACCEPTED ≠ FIXED ≠ OPEN) |
| `python3 util/ad-hoc/e2e_finding_triage.py --open-only`    | Same, hide FIXED/ACCEPTED/WITHDRAWN rows (totals still include them) |
| `python3 util/ad-hoc/e2e_f037_render_census.py`        | F-CANOPY-037 11-session topology-paint census (isolated stack; does not judge the rate) |
| `bash util/ad-hoc/2026-10-04_replay_redrive_stack.bash --up` | CAN-015 replay re-drive on `8113`/`8214`/`8063` (needs `JUNIPER_REDRIVE_ECO`; refuses the shared trio) |
| `python3 util/ad-hoc/register_open_set.py` | Re-derive defect-register open/fixed counts (`**FIXED` token; cwd = repo root) |
| `python3 util/ad-hoc/register_status_crosscheck.py` | Third reading of §2 / §4 / §5.1 (`AGREE` / `DISAGREE`; any cwd) |
| `python3 util/requirements_consolidate.py --check-roundtrip` | Requirements corpus gate (`by-area` only; exit 0/1) |
| `python3 util/requirements_consolidate.py --check-views` | Derived `by-repo` / `by-status` must match the `by-area` projection |
| `python3 util/requirements_consolidate.py --merge PATH.yaml` | Preview a v5 refresh (default dry-run; add `--apply` to write) |
| `./claudey`                                            | Launch default interactive Claude session       |
| `python3 util/ad-hoc/e2e_f037_render_census.py`        | F-CANOPY-037 topology-graph paint census (default 11 sessions; exit 0 is not a paint PASS) |

Tip: `register_open_set.py` and `grep -cE '\*\*FIXED'` read the same §4-shaped rows — they can agree and both miss a close that never reached §2 / §5.1. Run `register_status_crosscheck.py` after every four-touch close. `register_open_set.py` uses a relative `notes/…` path (`FileNotFoundError` unless cwd is the repo root); the crosscheck is `__file__`-relative. Token is `**FIXED` only. [REFERENCE — Defect Register Close Protocol](REFERENCE.md#defect-register-close-protocol).

**Cascor-primary freeze:** `python3 util/ad-hoc/cascor_freeze_tell.py`. Exit 1 = a user-owned process holds `/home/pcalnon/Development/python/Juniper/juniper-cascor` — do not edit it. Exit 0 is "no user-owned importer", not "no importer" (root-owned `/proc/<pid>/{fd,environ,maps}` are invisible). Sibling `juniper-cascor-client` / `-worker` and both worktree roots are not holds. [REFERENCE.md § Cascor Primary Freeze Tell](REFERENCE.md#cascor-primary-freeze-tell).

**G-SEC firewall:** `python3 util/host_state_check.py --host turing --section G-SEC --check`.
A pass needs `State >= 1` on `--getglobalstate` and, on the separate `--getblockall` capture, the phrase `is blocking all non-essential incoming connections`.
Turing's state-2 global line contains that phrase; paired with `has block all state set to disabled` the condition fails and the fix names only `--setblockall on`.
`State = 0` fails even when block-all prints the on sentence.
`--setblockall`'s confirmation (`is set to block all ...`), and the unknown and undefined getter sentences, are an error with no fix while the firewall is on.
Stealth is reported in the message.
[REFERENCE — The firewall gate reads getblockall](REFERENCE.md#the-firewall-gate-reads-getblockall).

---

## Secrets Management (SOPS)

> See: `notes/JUNIPER_2026-03-02_JUNIPER-ECOSYSTEM_SOPS-USAGE-GUIDE.md`

| Task            | Command                                                            |
|-----------------|--------------------------------------------------------------------|
| View secrets    | `sops -d --input-type dotenv --output-type dotenv .env.enc`        |
| Decrypt to file | `sops -d --input-type dotenv --output-type dotenv .env.enc > .env` |
| Re-encrypt      | `sops -e --input-type dotenv --output-type dotenv .env > .env.enc` |

**Add/change:** Decrypt, edit `.env`, re-encrypt, commit `.env.enc`. If Docker-consumed, also update `juniper-deploy/.env.example`.

**Remove:** Decrypt, delete the key, re-encrypt. Remove references in code, `docker-compose.yml`, `.env.example`.

**Add SOPS to a new repo:** Copy `.sops.yaml`, create and encrypt `.env`, add `no-unencrypted-env` hook, ensure `.env` in `.gitignore`.

**Rotate age key:** `age-keygen` new key, update `~/.config/sops/age/keys.txt`, update `.sops.yaml` in all 8 repos, re-encrypt all `.env.enc`, update `SOPS_AGE_KEY` GitHub Actions secret per repo.

---

## Claude Code Session Script

> See: `scripts/claude_interactive.bash` | `scripts/wake_the_claude.bash` | `scripts/default_interactive_session_claude_code.bash`
>
> Operator contract: [REFERENCE — Local Claude Code Launchers](REFERENCE.md#local-claude-code-launchers).

| Entry Point                                                 | Behavior                                                                                                                        |
|-------------------------------------------------------------|---------------------------------------------------------------------------------------------------------------------------------|
| `./claudey`                                                 | Interactive session: the model and effort defaults in `scripts/claude_interactive.bash`, a bare `--worktree` and `--remote-control` |
| `./claudey --prompt "..."`                                  | Custom prompt, default flags                                                                                                    |
| `./claudey -w <name>`                                       | Names the worktree; a bare `-w` lets Claude Code name it                                                                        |
| `./claudey --no-worktree --no-remote-control`               | Turns off the worktree and remote control, which are on by default                                                             |
| `./claudey --file <prompt file>`                            | Prompt from a file: `--file <file>`, `--path <file>`, or `--path <dir> --file <name>`; the default prompt is not sent           |
| `bash scripts/default_interactive_session_claude_code.bash` | Older default session (`--id --worktree --remote-control --effort high`); `CLAUDE_SKIP_PERMISSIONS=1` adds `--dangerously-skip-permissions` |
| `bash scripts/wake_the_claude.bash ...`                     | Direct launcher with full flag control                                                                                          |

`claude_interactive.bash` ships `DEBUG=TRUE`, which adds `--dangerously-skip-permissions` to every launch.
`default_interactive_session_claude_code.bash` adds it only when `CLAUDE_SKIP_PERMISSIONS=1` is set.

`wake_the_claude.bash` sends the prompt (from `--prompt`, or the contents of a `--file` / `--path` prompt file) as Claude
Code's last argument, after `--`, so a bare `--worktree` or `--remote-control` cannot take it as a value.
`--remote-control` never takes a value. In both `wake_the_claude.bash` and `claudey`, `-v`, `-V`, `--version` and
`--claude-version` print Claude Code's version, as `claude -v` does, and `--script-version` prints the launcher's own.
`claudey` refuses a prompt together with a prompt file (exit 1): `wake_the_claude.bash` would send the prompt and drop
the file. `--file ''` and `--path ''` (also `-f` and `-l`) exit 1 with `Missing value for` that flag and do not call wake; an
exported empty `CLAUDE_PROMPT_FILE` or `CLAUDE_PROMPT_PATH` is refused the same way.
An empty word exits 1 (`Unknown argument: (an empty word)`), except `-w ''`, which is a bare `--worktree` and does not end the parse.
`claudey` exits with `wake_the_claude.bash`'s status after the `Closed` line. `./claudey -v` leaves wake's debug log off
unless `WTC_DEBUG` is already set. With `WTC_DEBUG=1`, a missing `claude`, an empty `claude --version`, a prompt file
that never resolves, and a flag the parser refuses (`Error: refused "<flag>": its value is missing or invalid (WTC_DEBUG=0 logs why)`)
still print an `Error:` line on stderr. A later `--file` or `--path` that does not resolve drops the file an earlier one resolved.
`--effort auto` sends no `--effort` flag, and `--effort 0` sends `--effort max`. claudey's usage shows `--prompt` or a prompt file,
not both as separate slots. `-u` prints the usage text and exits 1.

**Interactive** (default): runs `claude` in foreground. **Headless**: add `--print` to launch via `nohup`, logs to `logs/wake_the_claude.nohup.log` (fallback: `$HOME/`).

The tracked root `settings.local.json` is not a Claude Code settings file. `"idleCompaction": false` there does not turn idle compaction off. Put that key in gitignored `.claude/settings.local.json`, or in `~/.claude/settings.json`. See [Idle compaction and the tracked settings file](REFERENCE.md#idle-compaction-and-the-tracked-settings-file).

### Session ID and Resume

```bash
bash scripts/wake_the_claude.bash --id --prompt "hello"                                      # generate session ID
bash scripts/wake_the_claude.bash --resume 7632f5ab-4bac-11e6-bcb7-0cc47a6c4dbd --prompt "..." # resume by UUID
bash scripts/wake_the_claude.bash --resume session-id.txt --prompt "..."                       # resume by file
```

**Safety:** `--id` refuses symlink targets. Resume filenames must be `.txt` basenames (no `/`). File contents must be a valid UUID. Invalid/missing files are preserved.

`claude` is invoked with the quoted array `"${CLAUDE_CODE_PARAMS[@]}"` in both the interactive and the `nohup` call, so a multi-word prompt arrives as one argument; the tests pin the interactive call's. Run the regression tests after changes.

### Resume And Fork Alias Forwarding

`scripts/wake_the_claude.bash` accepts multiple alias flags, but always forwards canonical Claude CLI flags:

| Input Alias Family | Accepted Aliases | Forwarded Canonical Flag |
|--------------------|------------------|--------------------------|
| Resume             | `-r`, `--resume`, `--resume-thread`, `--resume-session` | `--resume` |
| Fork session       | `--fork`, `--fork-session`, `--resume-fork`, `--resume-fork_session` | `--fork-session` |

Example (alias input to canonical output):

```bash
bash scripts/wake_the_claude.bash --resume 7632f5ab-4bac-11e6-bcb7-0cc47a6c4dbd --fork --prompt "hello"
# Forwards args to claude as: --resume <uuid> --fork-session -- hello
```

This behavior is regression-tested in `tests/test_wake_the_claude.py`:
- `test_resume_alias_flag_passes_session_id_to_claude`
- `test_fork_session_alias_forwards_canonical_flag`

| Resume Symptom                  | Cause                                | Fix                                                      |
|---------------------------------|--------------------------------------|----------------------------------------------------------|
| `Session ID is invalid`         | Bad UUID or file content             | Verify UUID format                                       |
| `no Valid Session ID to Resume` | Missing value after `--resume`       | Provide UUID or `.txt` basename                          |
| File resume fails immediately   | Path separator, wrong ext, wrong dir | Use basename `*.txt` in `scripts/sessions/`              |
| Alias not recognized            | Parsing regression                   | Run `python3 -m unittest -v tests/test_wake_the_claude.py`, verify alias lists and canonical forwarding |

---

## Dependencies

1. **Add**: Edit `pyproject.toml`, regenerate lockfile (`uv pip compile pyproject.toml --extra all -o requirements.lock`), install
2. **Remove**: Delete from `pyproject.toml`, remove imports, regenerate lockfile, run tests
3. **Edit optional group / pin**: Update `[project.optional-dependencies]` in `pyproject.toml` and co-update in the **same PR** (two CI gates):
   - `tests/test_pyproject_extras.py` `EXPECTED_EXTRAS` (`PyprojectExtrasTest` — pin-string / schema drift fails Regression Tests; Dependabot-only bumps cannot update it — juniper-ml#905)
   - Documented extras tables: `AGENTS.md`, `README.md`, `docs/QUICK_START.md`, `docs/REFERENCE.md` (`ExtrasDocsLockstepTest` — pin strings must match `pyproject.toml` **exactly**; juniper-ml#907)
   - When adding a new extra, include it in `[all]` (except the `[doc-tools]` alias, already covered by `[tools]`)
4. **Verify**: `python3 -m unittest -v tests/test_pyproject_extras.py` (covers both gates once #907 lands)

> Tip: Inline extras tables must keep the **full** pin in backticks (`juniper-foo>=X,<Y`). Stale `tools` ceilings (`model-core` / `service-core`) and omitted REFERENCE rows are the drift class #906 synced; after #907 merges, `ExtrasDocsLockstepTest` fails CI on that class. Current truth: `juniper-model-core>=0.1.0,<0.4.0`, `juniper-service-core>=0.7.2,<0.10.0`.
> See: per-repo `pyproject.toml` | `juniper-data/notes/DEPENDENCY_UPDATE_WORKFLOW.md` | [REFERENCE.md § Extras Reference](REFERENCE.md#extras-reference)

### Cross-Repo Version Sync

1. Create worktrees in each affected repo with consistent branch prefix (e.g., `chore/bump-pydantic`)
2. Update `pyproject.toml` and regenerate lockfiles per repo
3. Test and merge in dependency order: libraries (`data-client`, `cascor-client`) before services (`cascor`, `canopy`)

### Release Coordination

1. Bump version in `pyproject.toml`, create GitHub Release (`vX.Y.Z` tag) -- publishes via OIDC to TestPyPI then PyPI
2. Update downstream `pyproject.toml` minimum version pins after publish
3. For juniper-ml: update extra version pins, release new meta-package version
4. Merge order: data-client, cascor-client, cascor-worker, then juniper-ml

### juniper-observability Release

`juniper-observability` is a subpackage in this repository with its own CI and publish lifecycle.

| Task | Command / Procedure |
|------|---------------------|
| Local package tests | `cd juniper-observability && python -m pytest --cov=juniper_observability --cov-report=term-missing --cov-fail-under=90` |
| Local build check | `cd juniper-observability && python -m build --sdist --wheel && twine check dist/*` |
| Publish | Cut a GitHub Release with tag `juniper-observability-vX.Y.Z` (never a bare `git push <tag>`) to trigger `.github/workflows/publish-observability.yml` |
| Retry publish | A plain `workflow_dispatch` of `.github/workflows/publish-observability.yml` from its own tag rebuilds, so only before TestPyPI took the version; after that, the recovery ladder ([REFERENCE — the ladder](REFERENCE.md#one-artifact-and-recovering-a-release-that-did-not-reach-pypi)) |

Publish flow: build uploads `juniper-observability-dist` (90 days), TestPyPI downloads and publishes it with OIDC, `Verify the TestPyPI install` (a job that cannot mint a credential) retries the `--no-deps` install 5×10s for index lag and finds the package (`find_spec`), then PyPI downloads the same artifact after both TestPyPI jobs succeed.

Constraint: publish jobs currently run on GitHub-hosted `ubuntu-latest` runners with SHA-pinned artifact actions. If switching to self-hosted runners, verify compatibility with the pinned `actions/upload-artifact` and `actions/download-artifact` versions before tagging a release.

---

## Git Worktrees

> See: `notes/JUNIPER_2026-03-02_JUNIPER-ML_WORKTREE-SETUP-PROCEDURE.md` | `notes/JUNIPER_2026-06-25_JUNIPER-ML_WORKTREE-CLEANUP-PROCEDURE-V2.md`

**Create:** From repo root on clean `main`, create branch, then:

```bash
WORKTREE_DIR="/home/pcalnon/Development/python/Juniper/worktrees/${REPO_NAME}--${SAFE_BRANCH}--$(date +%Y%m%d-%H%M)--$(git rev-parse --short=8 HEAD)"
git worktree add "$WORKTREE_DIR" "$BRANCH_NAME" && cd "$WORKTREE_DIR"
```

**Clean up (V2 -- PR workflow):**

1. Push: `cd "$OLD_WORKTREE_DIR" && git push origin "$OLD_BRANCH"`
2. New worktree BEFORE removing old: `git worktree add "$NEW_DIR" -b "$NEW_BRANCH" origin/main && cd "$NEW_DIR"`
3. PR (not direct merge): `gh pr create --base main --head "$OLD_BRANCH" --title "..." --body "..."`
4. After merge: `git worktree remove "$OLD_WORKTREE_DIR" && git branch -d "$OLD_BRANCH" && git worktree prune`

**Automated**: `util/worktree_cleanup.bash --old-worktree "$DIR" --old-branch "$BRANCH" --parent-branch main`

**Phase 1 dirty gate:** Live cleanup hard-fails (`exit 1`, `Commit or stash changes before running cleanup`) when `git status --porcelain` in the old worktree is non-empty — it never reaches `git push`.
`--dry-run` skips the porcelain check (always pretends clean). Commit or stash, then re-run.
See procedure V2 § "Phase 1 dirty-tree + push gates (script)".

**Phase 3 PR reuse / non-main parent (juniper-ml#759):** if `gh pr list` already finds an open PR for the head Phase 3 would open, the script logs `PR #<n> already exists` and never calls `gh pr create`.
With `--parent-branch` ≠ `main`, Phase 3 merges the feature into the parent, pushes the parent, then opens `parent → main` (not `feature → main`).
Dry-run previews that merge/push/PR sequence. Full table: cleanup procedure V2 § "PR Already Exists for Branch (script Phase 3)".

**Phase 4 remote delete:** Prefer `--skip-remote-delete` when a PR is still open (never calls `gh`).
Without the flag, the live path auto-skips `push --delete` if `gh pr list --repo pcalnon/juniper-ml --head "$OLD_BRANCH" --state open` returns a positive length **or** if the `gh` query fails / returns a non-numeric result (fail-closed; juniper-ml#739).
Local worktree + local branch are still removed. Hard-wired to `juniper-ml` — use the flag for sibling-repo cleanups.
See procedure V2 § "Phase 4 remote-branch deletion (script)".

**Batch stale sweep** (centralized `…/Juniper/worktrees/` pool): survey → dry-run apply → apply. Survey treats gitignored debris as clean; apply still skips ignored-only `SAFE` rows unless you pass `--include-ignored` after review (decrypted-secrets class). Full contract: cleanup procedure V2 § "Batch Stale-Worktree Sweep".

```bash
bash util/ad-hoc/worktree_sweep_survey.bash > tmp/juniper-worktree-sweep.tsv
bash util/ad-hoc/worktree_sweep_apply.bash --dry-run < tmp/juniper-worktree-sweep.tsv
bash util/ad-hoc/worktree_sweep_apply.bash --include-ignored < tmp/juniper-worktree-sweep.tsv
```

**Before removing a worktree you did not just leave:** cwd-only liveness first, then the wider in-use probe (open files + argv). STRONG (cwd or an open fd inside the tree) exits 1 `REFUSE`. WEAK (cmdline substring) prints `CAUTION` and stays exit 0 — the probe's own argv used to report every tree `IN USE`. Empty argv exits 2 (the cwd-only probe exits 0 on that misuse).

```bash
python3 util/ad-hoc/2026-08-20_worktree_liveness_probe.py "$OLD_WORKTREE_DIR"
python3 util/ad-hoc/2026-09-02_worktree_inuse_probe.py "$OLD_WORKTREE_DIR"
```

Full contract: [REFERENCE — Worktree Divergence](REFERENCE.md#worktree-divergence-is-a-memory-cost).

---

## Close Merged Local Branches

Closes local branches whose content is provably on `main`, and leaves a local recovery tag for each. Read the report first; only `--apply` closes anything.

| Task | Command |
|------|---------|
| Report on juniper-ml | `python3 util/close_merged_branches.py` |
| Report on one other repo | `python3 util/close_merged_branches.py --repo canopy` |
| Report on every active repo | `python3 util/close_merged_branches.py --all-repos` |
| Tag and close | add `--apply` |

A branch is kept, with the reason printed, while a worktree uses it, its pull request is open, it moved in the last 3 days, or its content is not proven to be on `main`. Remove finished worktrees first, then run this.

**Undo it.** Run these in the branch's own repository. The restored branch is at the exact commit it was closed at, and the tag stays.

| Task | Command |
|------|---------|
| Find a closed branch | `git tag -n9 -l 'archive/branch/*<words>*'` |
| Find it by commit | `git tag --points-at <sha>` |
| Bring it back | `git branch <branch> archive/branch/<branch>--<sha8>` |
| Track its remote branch again | `git branch -u origin/<branch> <branch>` |

Bring back everything closed on one day (local time):

```bash
git for-each-ref --format='%(creatordate:short) %(refname:lstrip=4) %(refname:short)' refs/tags/archive/branch |
  while read -r day name tag; do [ "$day" = 2026-12-30 ] && git branch "${name%--*}" "$tag"; done
```

To recover a deleted recovery tag, see [REFERENCE — Bringing a branch back](REFERENCE.md#bringing-a-branch-back).

**Never `git push --tags` or `git push --follow-tags`**: both publish recovery tags. Push a release tag by name. Never `git fetch --prune-tags`: it deletes them. Do not run `util/prune_git_branches_without_working_dirs.bash`, which this replaces. Full contract: [REFERENCE — Closing Merged Local Branches](REFERENCE.md#closing-merged-local-branches).

---

## Data Contract

**Shipped NPZ keys** — SIX, all `float32`: `X_train`, `y_train`, `X_val`, `y_val`, `X_test`, `y_test`. Sequence artifacts add `{dt,target_dt}_{train,val,test}`. The third partition is `X_val` / `y_val`, never `X_eval`.

**Decision 11 shipped 2026-09-06 and is ON PyPI 2026-09-10/11:** the `*_full` family is gone from the contract. Released as juniper-data 0.14.0 / data-client 0.5.0 / cascor 0.11.0 / canopy 0.7.0 / recurrence-model 0.3.0 / recurrence-client 0.3.0 / recurrence 0.5.0 / model-core 0.3.2. juniper-ml 0.8.0 floors the first seven (and cascor-client at `>=0.8.0` for the base-URL guard); **model-core is *admitted*, not required**, by `[tools]`' `>=0.1.0,<0.4.0`: a fresh install DOES get 0.3.2 (pip takes newest satisfying), but the cap does not forbid 0.3.1, so a pin or lockfile can still hold a consumer on the old docstring — a docstring-only difference. Two rules — **never require `X_full`** (nothing emits it), and **never assert it is absent** (every artifact stored before 2026-09-06 has it, and consumers must keep loading those). Recurrence YAML `dataset.split` accepts `{train, val, test, full}`; the long form `"validation"` is exit 2.

```python
from juniper_data_client import JuniperDataClient
client = JuniperDataClient(base_url="http://localhost:8100")
dataset_id = client.create_dataset("spiral", {"n_points": 200, "noise": 0.1})
npz = client.download_artifact_npz(dataset_id)
# The whole dataset is the concatenation, in this order -- the same order juniper-data
# used when it built X_full, so it is row-for-row identical. On a LEGACY artifact the
# key is still there; prefer it if present rather than assuming either shape.
import numpy as np
whole = np.vstack([npz[f"X_{p}"] for p in ("train", "val", "test") if f"X_{p}" in npz])
```

> Exception: `equities` / `equities_seq` built `_full` entity-major while their partitions are split-major, so the concatenation differs in ROW ORDER for a multi-ticker artifact. Only matters if you slice by row index (walk-forward CV does).

Generators: `spiral`, `xor`, `gaussian`, `circles`, `checkerboard`, `csv_import`, `mnist`, `arc_agi`, `equities`, `equities_seq`. Default `equities` / `equities_seq` against the bundled 503 names is HTTP **422** at 14 symbols unless `allow_truncation` is set — [REFERENCE — Equities Symbol Cap](REFERENCE.md#equities-symbol-cap).

Full shipped-vs-design split: [REFERENCE — Train / Val / Test Partition Contract](REFERENCE.md#train--val--test-partition-contract).

REST `base_url` (data / cascor / recurrence HTTP clients on GitHub main): strip, case-insensitive `http(s)://` default, require `hostname` (not `netloc`), drop trailing `/` and `/v1`. Hostless values raise `Juniper*ConfigurationError` at init. Cascor WS streams (`CascorTrainingStream` / `CascorControlStream`) and `FakeCascorClient` stay `rstrip("/")` only. Extras floors do not yet require the new wheels — see [REFERENCE — HTTP Client Base-URL](REFERENCE.md#http-client-base-url-contract).

Tip: `csv_import` refuses sources over 128 MiB with HTTP **422** until `dataset.params.allow_truncation` or `JUNIPER_DATA_CSV_IMPORT_ALLOW_TRUNCATION`. `file_path` is relative to `JUNIPER_DATA_IMPORT_DIR` (default `/data/imports` — export a real directory before `experiment_stack --up`). Cascor cannot stage it. `equities` is bounded in symbols (14), not bytes: an over-cap universe is a 422 or, with `allow_truncation`, an annotated cut — never a silent slice (juniper-data#354). [CSV Import Byte Cap](REFERENCE.md#csv-import-byte-cap), [Equities Symbol Cap](REFERENCE.md#equities-symbol-cap).

---

## CI/CD

| Task                   | Command / Procedure                                                                         |
|------------------------|---------------------------------------------------------------------------------------------|
| Pre-commit             | `pre-commit run --all-files`                                                                |
| Fleet predicted-merge  | `python util/fleet_triage/predict_merge.py --pr N` / `--batch` (exit 0 = report; 2 = misuse) |
| Pre-commit (PR scope)  | `pre-commit run --from-ref <BASE> --to-ref HEAD` (matches `ci.yml` G4 on PR / merge_group)  |
| Sequence-safety (local)| `juniper-symbol-loss-check --base origin/main --head HEAD` (+ docs sibling) |
| Post-merge main-verify | Auto on every `push:main` (`.github/workflows/main-verify.yml`); see tip below              |
| Publish `juniper-ml`   | Create GitHub Release with `vX.Y.Z` tag (OIDC; Gate 1 = three TestPyPI installs)            |
| Publish shared package | Create GitHub Release with a `juniper-<pkg>-vX.Y.Z` tag → `publish-<pkg>.yml` (seven packages)|
| Recover a publish      | (1) after both TestPyPI jobs passed (the republish refuses otherwise): `gh workflow run publish-<pkg>.yml --repo pcalnon/juniper-ml --ref juniper-<pkg>-vX.Y.Z -f republish_from_testpypi=true` (meta: `publish.yml`, `--ref vX.Y.Z`); (2) if that fails, or a TestPyPI job failed on index lag: within 30 days, `gh run rerun <run-id> --repo pcalnon/juniper-ml --failed`, never "Re-run all jobs"; (3) otherwise, and for a failed install check, a new patch version. [REFERENCE — the ladder](REFERENCE.md#one-artifact-and-recovering-a-release-that-did-not-reach-pypi) |
| Weekly security scan   | Actions → Scheduled Security Scan (`pip-audit --strict --desc on` after `pip install -e .`) |
| CodeQL Analysis        | `.github/workflows/codeql.yml` — required context `Analyze (python)`; see tip below         |
| Weekly lockfile refresh| Actions → Update Lockfiles (`juniper-generate-dep-docs` → PR on `chore/lockfile-update`)    |
| Weekly docs-full-check | Mon 06:00 UTC / dispatch — clones `ECOSYSTEM_REPOS`, `--cross-repo check` + pin screens     |
| Audit this `claude.yml`| `bash util/validate_claude_yaml_access.bash .github/workflows/claude.yml`                   |
| Live `@claude` assistant | `.github/workflows/claude.yml` — SHA-pinned `anthropics/claude-code-action`; not a required check; see tip below |
| Audit all siblings     | `JUNIPER_ROOT=/path/to/Juniper bash util/validate_claude_yaml_access.bash`                  |
| AGENTS.md date bump    | **You bump it**; CI verifies on PRs touching `AGENTS.md` (`agents-md-touch-up.yml`; no bot commit) |
| `safe_merge` result SHA | The `MERGED #` line's SHA is the verified head. Squash commit: `gh pr view N --json mergeCommit` |
| Shared-package CI      | Path-scoped `ci-<pkg>.yml` under `.github/workflows/` (seven packages; see REFERENCE)       |
| Open-PR budget alarm   | Daily 14:00 UTC `pr-budget-alarm.yml` (report-only); `gh workflow run pr-budget-alarm.yml`  |
| Ruleset context audit  | `python util/ad-hoc/2026-08-10_ruleset_context_audit.py` (read-only; see tip below)         |
| Doc links (CI parity)  | `juniper-check-doc-links --exclude templates --exclude history --exclude legacy --exclude tmp --cross-repo skip` |
| Doc links (full local) | `juniper-check-doc-links --exclude tmp --cross-repo check`                                  |
| Re-run main-verify     | `gh workflow run main-verify.yml --repo pcalnon/juniper-ml` (dispatch; catch-up BASE still applies) |
| Sequence-safety (local) | `juniper-symbol-loss-check --base origin/main --head HEAD` (+ sibling `docs_additions_check.py`) |
| Fleet predicted-merge  | `python util/fleet_triage/predict_merge.py --pr N` / `--batch` (exit 0 = report; 2 = misuse) |

Key hooks: `ruff` (juniper-data) or `black`+`isort`+`flake8` (others), `mypy`, `bandit`, `shellcheck`, `no-unencrypted-env`.

**Sequence-safety / fleet triage (juniper-ml#895 / #908 / #910 / #926):** `predict_merge` shells out
to `juniper-symbol-loss-check (juniper-ci-tools)` on the merged RESULT (byte-identical to post-merge
`main-verify`; fail-soft: checker `skip` ≠ damage). The docs screen hands every changed `.md` to
`juniper-docs-additions-check` (a deleted heading, or 5 or more deleted lines in a hunk that adds nothing, fails; a
small swap does not) and honors `Allow-Docs-Rewrite` trailers
(path / basename / `*`). Intentional symbol removals need an `Allow-Symbol-Loss: <qualified.symbol>`
commit trailer in BASE..HEAD — the per-PR `allow-symbol-loss` label is WARN-only advisory and does
**not** green `main-verify`. Docs-only deltas skip the pre-commit battery (`no .py files in delta`).
`--batch` orders heal PRs first (a `fix/` / `heal/` / `hotfix/` branch, or a `fix(` / `fix:` / `heal` title). Verdicts:
`NEEDS-UPDATE-BRANCH` means behind-main; `DAMAGED-FIX-FIRST` is gate **or** symbol **or** docs `fail`.
Skip local pre-commit with `JUNIPER_FLEET_SKIP_PRECOMMIT=1`. The scratch is `git init` plus `objects/info/alternates` on the checkout's common object store, copies the checkout's `shallow` file, and disables filters (`* -filter`). `git fetch origin` first. A history cut above the merge base is an error (`--pr` exit 2, `--batch` `ERROR`), not `NEEDS-UPDATE-BRANCH`. Full contract:
[REFERENCE.md § Fleet Triage and Sequence Safety](REFERENCE.md#fleet-triage-and-sequence-safety).

**WEAKENED bounds.** A Python function, class, or method is `WEAKENED` / `FAIL` only when the head keeps at most 60 percent of the base line count and the body lost at least 4 lines. Both bounds include equality: 10 lines down to 6 fails; 15 down to 10 does not; 7 down to 4 does not. A bash function at those bounds is `WARN`. Gutting a method can also fail the enclosing class, and each key needs its own `Allow-Symbol-Loss` token.
[REFERENCE — WEAKENED bounds](REFERENCE.md#a-python-body-that-keeps-at-most-60-percent-and-loses-at-least-4-lines-is-weakened).

**Ruleset context audit:** a required name that never reports leaves `main` unmergeable with every
visible check green (2026-08-10 fleet-union of 30). Re-run the auditor; do not quote the note's
§1 counts. Text-mode exit 0 can still print `ERROR:` (`--json` fails closed). `advisory_predicate`
subtracts the live required set so a promoted check (ml#1011 `Sequence Safety`) stays in Tier 1.
Writer is `require_context_safely.py`, not this script.
[REFERENCE.md § Ruleset Context Audit](REFERENCE.md#ruleset-context-audit).

Meta-package publish flow: build + `twine check`, TestPyPI upload with attestations, TestPyPI install verification, then PyPI upload.

`juniper-observability` publish flow: build from `juniper-observability/`, TestPyPI upload with `verbose: true`, retry install verification to tolerate index lag, then PyPI upload. The workflow reads the version from `juniper-observability/pyproject.toml`; keep it aligned with `juniper-observability/juniper_observability/_version.py`.

**Static-package version lockstep (ml#701):** all six in-repo static packages (ci-tools, config-tools, doc-tools, logging, observability, service-core) also ship `<import>/_version.py`.
Hand-bumps and release-train proposals must move `[project].version` and `__version__` together — a pyproject-only bump ships a wheel whose `__version__` lies.
Always-on gate: `tests/test_release_train_registry.py` (`VersionDunderLockstepTest`).

`propose.py` emits the dunder co-change automatically (juniper-ml#710).
If `__version__` is already at the proposed version (re-entry / partial heal), step 3a stays silent instead of false-flagging REQUIRED (juniper-ml#712).
Gate 1 review table: release-train operator runbook §3.2.

**Re-entry caveat (juniper-ml#712):** if `__version__` already equals the proposed version, the train leaves the dunder alone and does **not** checklist REQUIRED-manual. Confirm the match before treating a pyproject-only proposal as the old failure class.

**Sibling / meta AGENTS.md Version (worker#140 / ml#706 / #720):** when hand-bumping a sibling repo's
**primary** package (`pypi_name` equals the repo name) or the meta-package, move `AGENTS.md`
`**Version**:` with the version file — CI embeds the portable `test_agents_md_version_drift` lint.
Release-train `propose.py` steps 5/5a do this automatically; already-at-target is silent success
(no false `REQUIRED`); absent / missing-header surfaces `REQUIRED` (never invents). Sub-packages
hosted in a sibling never touch the host header.

**Propose CHANGELOG refuse clears staged edits (juniper-ml#751):** `build_proposal` stages the version
(and optional dunder) bump before the CHANGELOG move. Empty / missing Unreleased or a missing CHANGELOG
clears those edits so the skipped stub is `edits=[]` + `skipped_reason` (same shape as dup-guard /
`bump=none`) — do not treat leftover version edits in dry-run JSON as a Gate 1 candidate.
Operator table: release-train runbook §3.2.

**Release-train detect / ceremony edges (monitor `NOT_FOUND`, SHIP filter, SemVer).** Ceremony
`monitor_publish_run` keeps polling when the publish run is briefly invisible (`NOT_FOUND`); a
timeout while still building *or* permanently missing reports honest `IN_PROGRESS` (never invents
`PENDING` / `RELEASED` / HALT) — re-run ceremony after confirming the publish workflow fired.
Detector SemVer: Keep-a-Changelog `Security` → patch, `Changed` → minor; `local_git_compare` treats
`.py` A/D/R/**C** as inherently substantive. Live `gh compare` at the **300-file** cap falls back to
`local_git_compare` and **keeps remote commit first-lines** for SemVer (`detect.py:368-371`; pin
juniper-ml#729). Operator tables:
[`notes/JUNIPER_2026-07-22_JUNIPER-ECOSYSTEM_RELEASE-TRAIN-OPERATOR-RUNBOOK.md`](../notes/JUNIPER_2026-07-22_JUNIPER-ECOSYSTEM_RELEASE-TRAIN-OPERATOR-RUNBOOK.md) §3.1 / §3.3.

**Daily detect `SHIP_UNCERTAIN` / hygiene:** `SHIP_UNCERTAIN` means the detector could not prove ship or
no-ship (missing declared version, missing tag, soft-fail compare, 300-file truncated empty window, or
uncertain hunks) — it is an action classification (exit 1), never a silent `UP_TO_DATE`.
Hygiene `TAG_ONLY=` counts only truthy `tag_only`; a `list_releases` blip sets `tag_only=None` and notes
`release-hygiene (tag_only) unavailable:` without failing the job. Offline `--local-git` must raise
`SourceError` for releases (open [#773](https://github.com/pcalnon/juniper-ml/pull/773)), not return
`set()` (false TAG_ONLY on every package). Operator tables: runbook §3.1.

**Release-train `packages` dispatch + `--cross-repo`.** Both write jobs reject garbage
`packages` tokens (`Juniper-Observability`, underscores, `../`, `;`) with exit **2** + `::error::`
before python runs; empty = all eligible; commas ≡ whitespace. `--cross-repo` only when `APP_TOKEN`
is non-empty. Runbook §3.2; pin juniper-ml#729 `PackagesInputRehearsalTest`.


**Release-train propose step summary:** after `mode=propose`, read the job step summary — it buckets
`propose.py`'s `opened:` / `skip:` lines into Opened / Skipped sections. An empty `propose-output.txt`
shows `produced no output` (crash); a non-empty no-op shows `0` / `0` without that banner. Detail:
runbook §3.2. Hermetic pin: juniper-ml#730 (`ProposeSummaryRehearsalTest`).


**Release-train ceremony archive reuse:** re-dispatching `ceremony` while an exempt notes-archive PR is
still open reuses it (no duplicate open; `--auto` arms on the archive **branch**). If the notes file is
already on `main`, ceremony cuts the Release only (no archive-PR / auto-merge calls). Do not close a
healthy open archive PR to "start over". Detail: runbook §3.3 / §5.5. Hermetic pin: juniper-ml#730.


**Release-train write-job git identity (ml#705):** when editing `.github/workflows/release-train.yml`, keep both `propose` and `ceremony` identity steps on `git config --global user.name|user.email|commit.gpgsign` (never bare repo-local `git config`). Cross-repo commits land in freshly-cloned sibling checkouts; a juniper-ml-only identity leaves them with `Author identity unknown` (run 30040138774). Operator detail: runbook §7 / §8.7.

**Release-train propose skips / Gate 2 park (juniper-ml#749):** `build_proposal` refusal stubs (`bump=none`, unreadable/unparseable version, empty/missing Unreleased, missing CHANGELOG) set `skipped_reason` and open no PR — never invent a bump or empty section.
Detect discounts `tests/` / `test_*.py` / `conftest.py` / `*_test.py` as nonship before the hunk filter (test-only tips stay out of Gate 1).
Ceremony `PENDING_PYPI_APPROVAL` also parks when TestPyPI succeeded and the pypi job is `queued` / `pending` / `""` (run may still be `in_progress`).
Operator tables: release-train runbook §3.2 (refusals + test-path) and §3.3 (job-level park).

**Release-train propose registry miss / execute seams (juniper-ml#764):** a proposable manifest package
absent from `registry.yaml` becomes a skip stub (`skipped_reason="package not in registry.yaml"`) —
the propose job does not crash mid-loop. `--execute` hard-fails (exit 2) if the write/git/pr seam is
missing; skipped or branchless proposals issue zero write calls. Ceremony's parallel for
`BUMPED_NOT_RELEASED` is the `not-in-registry` HALT. Operator table: release-train runbook §3.2.

**Gate 1 notes draft (`notes_render`, coverage juniper-ml#756):** meta-package title must read `# Juniper ML v…` (not `# juniper-ml v…`);
`Release Type` maps `major`→MAJOR / `minor`→MINOR / `patch|none|unknown`→PATCH;
`Breaking changes` is YES only when Unreleased has a `Removed` category;
Keep-a-Changelog accepts `*` as well as `-` (continuations fold).
Operator table: release-train runbook §3.2.

**`link_base` CHANGELOG rewrite (juniper-ml#877):** ceremony archives use the owning repo's tag-pinned
`blob/<tag>` URL; propose drafts use `blob/main`. Relative `[text](docs/…)` / `[text](notes/…)` links
become absolute so centrally archived notes under `notes/releases/` do not 404 (canopy v0.6.0 class).
Absolute / `mailto:` / `#anchor` / `//…` links stay untouched; omit `--link-base` → no rewrite.
Operator table: release-train runbook §3.2.

**Phase 4.2 propose ordering + follow-ons.** Empty `packages=` propose runs process eligible packages
**upstream-first** (registry `depends_on` DAG). A pre-1.0 MINOR/MAJOR that escapes a consumer
`<next-minor` ceiling also opens a separate standard-gated PR
`deps/<upstream>-ceiling-<new-ceiling>` in the **consumer** repo (pin ceiling only; never on the
exempt archive path). Meta (`juniper-ml`) never gets a follow-on. Operator table:
[release-train runbook](../notes/JUNIPER_2026-07-22_JUNIPER-ECOSYSTEM_RELEASE-TRAIN-OPERATOR-RUNBOOK.md) §3.2
“Phase 4.2”.

**Ceremony signed-archive failure edges (ml#709 / #714):** if a `ceremony` run dies inside
`open_archive_pr`, do **not** invent a base sha or hand-push an archive branch. Unresolvable
`origin/<base>`, non-422 refs errors (e.g. HTTP 401), and unresolvable existing tips are hard stops;
only tip-at-base or single-commit-atop-base are safe re-entry shapes. Operator table:
[`notes/JUNIPER_2026-07-22_JUNIPER-ECOSYSTEM_RELEASE-TRAIN-OPERATOR-RUNBOOK.md`](../notes/JUNIPER_2026-07-22_JUNIPER-ECOSYSTEM_RELEASE-TRAIN-OPERATOR-RUNBOOK.md) §3.3.

**Ceremony monitor: `HALT_BUILD` / `HALT_TESTPYPI` vs `HALT_PUBLISH`.** A failed separate `Build and
Validate` job → `HALT_BUILD` and a `build-failed` dedup issue (a note only until juniper-ml#2592). A failed
TestPyPI job → `HALT_TESTPYPI` and a `testpypi-verify-failed` dedup issue. Any other run
`failure`/`cancelled`/`timed_out` (no failed build or TestPyPI job) → `HALT_PUBLISH` with a note only —
**no** GitHub issue. Open the publish run; do not wait for an issue. The monitor reads the PyPI publisher's
runs on the tag (never `Publish Container Image`), its dispatches from the tag included, so a republish
dispatch (the recovery ladder's first rung) is seen. Details: operator runbook §4.1.

**Ceremony re-entry (`RESUME_MONITOR`).** If a Release tag already exists, re-dispatching
`mode=ceremony` only monitors the publish run — it does **not** re-open the archive PR or re-cut the
Release. Step summary shows **resume-monitor**; `plan_state` stays `RESUME_MONITOR` while `state` is
the monitor verdict. TestPyPI failure on resume still HALTs + files an issue (no re-cut). Distinct from
`ALREADY_RELEASED` (PyPI already serves the target). Operator details: runbook §3.3 / §5.5.

**Ceremony `notes-render-failed` + execute `RELEASED` (juniper-ml#741).** Missing/unreadable
`notes/templates/TEMPLATE_RELEASE_NOTES.md` (or the security template) → §8 HALT
`notes-render-failed` (restore template, re-run; never invent archive body). Publish run
`completed`+`success` → execute final state `RELEASED` (both gates done; no halt issue) — not
plan-time `ALREADY_RELEASED`. Runbook §3.3 / §4.

**Archive-guard FAIL triage:** the exempt notes-archive PR's required check (`Release-Train Archive Guard`)
PASSes only on pure `A` adds under `notes/releases/RELEASE_NOTES_*.md`.
Rename-OUT, Copy (`C`), and Typechange (`T`) are still archive PRs (`touches_releases` checks both rename/copy paths) and FAIL — they never SKIP.
A FAIL drops the PR back to the standard Overtoad gate (no auto-merge).
Operator tables: [`notes/JUNIPER_2026-07-22_JUNIPER-ECOSYSTEM_RELEASE-TRAIN-OPERATOR-RUNBOOK.md`](../notes/JUNIPER_2026-07-22_JUNIPER-ECOSYSTEM_RELEASE-TRAIN-OPERATOR-RUNBOOK.md) §3.3.

**R7 archive-lane `ref=` (juniper-ml#770):** a ceremony `SeamViolation` with `ref=None` / `ref=''` means
the `git/refs` POST omitted a heads ref — fail-closed code bug, not an auth blip. Do not hand-POST a
ref. Re-dispatch after #770; see runbook §7.

**Sequence-safety / fleet triage (juniper-ml#895 / #926):** `predict_merge` shells out to
`juniper-symbol-loss-check (juniper-ci-tools)` on the merge RESULT. Its docs screen is
`juniper-docs-additions-check` on every changed `.md` (the heading / `--min-run` thresholds `main-verify` uses), and honors `Allow-Docs-Rewrite: <path>` / `*`
trailers like `docs_additions_check.py` so intentional docs rewrites are not forever
`DAMAGED-FIX-FIRST`. `Allow-Symbol-Loss: *` is still rejected. Exit `0` always emits a report —
read each `verdict`. The scratch copies the checkout's `shallow` file and writes `* -filter`; `git fetch origin` first. A shallow cut above the merge base is an error, not a clean behind-main verdict. Full contract:
[REFERENCE.md § Fleet Triage and Sequence Safety](REFERENCE.md#fleet-triage-and-sequence-safety).

**Post-merge main-verify (G3 / G3.1 / notify 0.3.0):** every `push:main` runs
`.github/workflows/main-verify.yml` (per-SHA concurrency, never canceled). `symbol-screen` always
runs the sequence-safety CLIs; `battery` is path-gated (`tests/` \| `util/` \| `scripts/` \|
`.github/` \| `pyproject.toml`). On failure, `notify` upserts **one** open issue titled
`main-verify: post-merge verification failing` (later failing SHAs comment on it; not auto-closed on
green — Overtoad closes after adjudication) plus non-blocking Slack. G3.1 BASE = last successful
main-verify tip when it is an ancestor of HEAD (sweeps `[skip ci]` gaps), else `event.before`, else
`HEAD^1`. PR labels `allow-symbol-loss` / `docs-rewrite` do **not** green post-merge — use
`Allow-Symbol-Loss:` / `Allow-Docs-Rewrite:` commit trailers. Keep the battery list in lockstep with
`ci.yml`'s `tests` job. Full contract: [REFERENCE — Post-Merge Main Verification](REFERENCE.md#post-merge-main-verification).

**CodeQL Analysis (`Analyze (python)`):** `.github/workflows/codeql.yml` is Python semantic SAST
(`queries: +security-and-quality`). The check is a **ruleset** required context, not a Quality Gate
`needs:` member. All three `github/codeql-action/{init,autobuild,analyze}` pins must share one SHA —
Dependabot group `codeql-action` (`github/codeql-action*` in `.github/dependabot.yml`) is what keeps
a bump atomic (one PR, three updates). `merge_group:` is an accepted juniper-ml-only divergence so
the context re-posts on a queued merge; do not overwrite the file with the `notes/templates/ci/`
snapshot. A green `Analyze (python)` check can still leave the PR `BLOCKED` on an unresolved review
thread: the quality finding **File is not always closed** is a bare `open()` (`json.load(open(...))`,
`open(...).read()`, `open(..., "w").write(...)`) — put it in a `with` block. **Unused import** means
delete the import. Do not dismiss the thread. `util/ad-hoc/` is not excluded; run
`util/ad-hoc/2026-10-05_codeql_python_prescreen.py` on new `util/` Python before opening. Full contract:
[REFERENCE — CodeQL Analysis](REFERENCE.md#codeql-analysis).

**YubiKey ed448 `keytocard` (ml#904 / #914):** YubiKey 5 OpenPGP cannot hold Ed448/X448 — `KEYTOCARD failed:
Invalid value` is a hardware limit, not a bad PIN. Keep ed448 certify offline; put ed25519/cv25519
subkeys on the card. Procedure:
[notes/…YUBIKEY-GPG-ED448-KEYTOCARD-PROCEDURE.md](../notes/JUNIPER_2026-08-03_JUNIPER-ECOSYSTEM_YUBIKEY-GPG-ED448-KEYTOCARD-PROCEDURE.md).
Pointer: [REFERENCE — YubiKey GPG Provisioning](REFERENCE.md#yubikey-gpg-provisioning).

**X7 off-loop census (juniper-ml#1631):** slice 1a acceptance is an AST scan, not ruff. The canopy
gate `tests/regression/test_x7_off_loop_discipline.py` is **authority for `main.py` only**; the count is **58** (canopy#567), and `util/ad-hoc/2026-09-04_async_blocking_callgraph.py` covers the rest.
`util/ad-hoc/2026-09-04_x7_offload_census_v2.py` is the exploratory sibling (54; two `backend._demo`
accessors). **v1 is a negative example** — it matches receiver *names*, so overloaded `client` flags
an awaited `httpx.AsyncClient`. Do **not** reintroduce a module-global expression exemption: offloading
`backend.get_status` at one site used to hide every other `backend.get_status()`, including the three
health endpoints X7 is defined by. Both scans read `main.py` only; the metrics relay is a named miss.
Hardcoded canopy path. Full contract: [REFERENCE — X7 Off-Loop Census](REFERENCE.md#x7-off-loop-census).

**Topology step order / W-id facts (#1695):** `--step` is order-preserving on one page. `topo` fills the raw-topology store, so a later `topostate` scores M-18 `INDETERMINATE` — harness artifact. Re-drive `--step topostate` alone. `W4-01..17` / `W1-12..14` **are** matrix §4 steps (17 and 19 numbered steps) — F-E2E-007 claimed they never existed and was withdrawn. F-037 is closed: the 2026-09-05 growth probe drove `ws-cascade-add-buffer`, and triage prints `FIXED`. Triage takes the first severity token in the header. [REFERENCE](REFERENCE.md#canopy-e2e-topology-step-order-and-blast-radius-ids).

**Memory-budget slack (planning):** `headroom` from `memory_budget_check.py` is `ceiling - chars` and is **not**
a CI failure when it sits below planning slack. `measure-growth` prints `median` / nearest-rank `p90` / `max`
and has no required-slack field — size slack as `max(largest 30-day growing commit, 2000)`, never from p90.
Pass `--ref origin/main` after a fetch. `--ratchet` after a cut leaves zero headroom. Full contract:
[REFERENCE — Memory-Budget Slack (Planning)](REFERENCE.md#memory-budget-slack-planning).

**F-039 store probe:** a correct `/api/topology` body with an empty DOM is a store-apply
contradiction, not starvation. Instrument server-side (`e2e_f039_topoprobe_instrument.py`), hold a
live tab (`e2e_f039_metrics_store_soak.py` — `curl` cannot tick a Dash interval), and **read the
whole series**. Topology converges (`eq=False` ×4 then `eq=True` ×11); a head-only reading produced
"permanently empty." `--target topology` refuses on current canopy. Revert before committing.
Full contract: [REFERENCE — F-039 Store Probe](REFERENCE.md#f-039-store-probe).

---

## Environment Variables

| Variable                       | Default            | Description                                             |
|--------------------------------|--------------------|---------------------------------------------------------|
| `WTC_SESSIONS_DIR`             | `scripts/sessions` | Session ID file storage directory                       |
| `WTC_LOGS_DIR`                 | `logs/`            | Headless mode log directory                             |
| `WTC_DEBUG`                    | `0`                | Enable launcher debug output                            |
| `CLAUDE_SKIP_PERMISSIONS`      | `0`                | Add `--dangerously-skip-permissions` to default wrapper |
| `JUNIPER_CONDA_DIR`            | `/opt/miniforge3`  | Conda root for `util/check_conda_env_torch.bash` (and plant/floor defaults) |
| `JUNIPER_CASCOR_HOST`          | `localhost`        | Host stack cascor bind host for `util/juniper_plant_all.bash` |
| `JUNIPER_CASCOR_PORT`          | `8201`             | Host stack cascor listen port for `util/juniper_plant_all.bash` |
| `JUNIPER_DATA_HOST`            | `127.0.0.1`        | Host stack data-service bind host for `util/juniper_plant_all.bash` (loopback default; set `0.0.0.0` to expose) |
| `JUNIPER_DATA_PORT`            | `8100`             | Host stack data-service listen port for `util/juniper_plant_all.bash` |
| `JUNIPER_WORKER_HEALTH_HOST`   | `127.0.0.1`        | Host stack cascor-worker health listener bind host           |
| `JUNIPER_WORKER_HEALTH_PORT`   | `8210`             | Host stack cascor-worker health listener port           |
| `JUNIPER_PROJECT_DIR`          | `~/Development/python/Juniper` | Project root honored by `util/juniper_chop_all.bash`; `plant_all` derives the root from its script location |
| `KILL_WORKERS`                 | `0`                | Set to `1` so `chop_all` also runs `orphaned_worker_cleanup` (incl. on missing/empty pidfile abort); ignored under `--systemd` |
| `USE_SYSTEMD`                  | `0`                | `1` or `--systemd`: plant/chop via `systemctl --user` (no `JuniperProject.pid`) |
| `HEALTH_CHECK_TIMEOUT`         | `60`               | Seconds `util/juniper_plant_all.bash` waits for each service health gate |
| `HEALTH_CHECK_INTERVAL`        | `2`                | Seconds between health polls; non-positive/non-integer clamped to `1` (juniper-ml#782) |
| `JUNIPER_E2E_DATA_PORT`        | `8101`             | Isolated-stack juniper-data port (`util/isolated_stack.bash`) |
| `JUNIPER_E2E_CASCOR_PORT`      | `8202`             | Isolated-stack juniper-cascor port |
| `JUNIPER_E2E_CANOPY_PORT`      | `8051`             | Isolated-stack juniper-canopy port |
| `JUNIPER_E2E_CANOPY_URL`       | `http://127.0.0.1:8051` | Playwright dataset-driver target (not derived from `JUNIPER_E2E_CANOPY_PORT`) |
| `JUNIPER_E2E_CANOPY_LOG`       | `/tmp/juniper-e2e/logs/juniper-canopy.log` | Server-log byte-offset reads for W6 stage/cancel evidence |
| `JUNIPER_E2E_HEALTH_TIMEOUT`   | `60`               | Per-service health wait for isolated `--up` (2s poll; not `HEALTH_CHECK_INTERVAL`) |
| `JUNIPER_E2E_RUN_DIR`          | `tmp/juniper-e2e` of the juniper-ml primary checkout | Scratch dir for data venv / logs / pidfiles; a FIXED default, never TMPDIR-derived (2026-10-26) |
| `JUNIPER_E2E_CANOPY_URL`       | `http://127.0.0.1:8051` | Topology-driver target (Playwright) |
| `JUNIPER_E2E_SEG17_RESULTS`    | `$JUNIPER_E2E_RUN_DIR/seg17_results.json` | Topology-driver merged JSON |
| `JUNIPER_E2E_DATA_EXTRAS`      | `api`              | juniper-data pip extras (`api,mnist` for D2/I-5) |
| `CASCOR_HOST`                  | `localhost`        | CasCor query-helper target host for `util/get_cascor_*.bash` |
| `CASCOR_PORT`                  | `8201`             | CasCor query-helper target port for `util/get_cascor_*.bash` |
| `JUNIPER_FLEET_SKIP_PRECOMMIT` | unset              | When set, `predict_merge` skips the pre-commit battery (screens still run) |
| `JUNIPER_E2E_DATA_PORT`        | `8101`             | Isolated-stack juniper-data port (`util/isolated_stack.bash`) |
| `JUNIPER_E2E_CASCOR_PORT`      | `8202`             | Isolated-stack juniper-cascor port |
| `JUNIPER_E2E_CANOPY_PORT`      | `8051`             | Isolated-stack juniper-canopy port |
| `JUNIPER_E2E_HEALTH_TIMEOUT`   | `60`               | Per-service health wait for isolated `--up` |
| `JUNIPER_E2E_RUN_DIR`          | `tmp/juniper-e2e` of the juniper-ml primary checkout | Scratch dir for data venv / logs / pidfiles; a FIXED default, never TMPDIR-derived (2026-10-26) |
| `JUNIPER_E2E_DATA_EXTRAS`      | `api`              | juniper-data pip extras (`api,mnist` for D2/I-5) |
| `JUNIPER_E2E_CONDA_DIR`        | `/opt/miniforge3`  | Conda root for isolated cascor/canopy activate |
| `JUNIPER_EXP_RUN_ROOT`         | `~/.local/state/juniper-experiments` | Durable per-run root for `util/experiment_stack.bash` (not `/tmp`); also the query-time join for `snapshot_index.py --resolve-datasets` / `--dataset-id` |
| `JUNIPER_SUITE_GRAFANA_BRIDGE` | unset              | `1`/`true`/`yes`/`on` adds `--grafana-bridge` to every suite `--up` (not a YAML key) |
| `JUNIPER_EXP_LOCK_ROOT`        | `${XDG_RUNTIME_DIR}/juniper-experiments`, else juniper-ml's primary `tmp/juniper-experiments` | Ephemeral port lockdirs (`8110`–`8289`) |
| `JUNIPER_EXP_PROJECT_DIR`      | parent of juniper-ml | Ecosystem root — **set in git worktrees** |
| `JUNIPER_EXP_HEALTH_TIMEOUT`   | `90`               | Per-service health wait for experiment `--up` (cold-start sized) |
| `JUNIPER_EXP_CONDA_DIR`        | `/opt/miniforge3`  | Conda root for experiment direct env-bin launch |
| `JUNIPER_SUITE_GRAFANA_BRIDGE` | unset (off)        | `1`/`true`/`yes`/`on` adds `--grafana-bridge` to every suite `--up` (not a suite key — PF-1 `config_sha256`) |
| `JUNIPER_EXP_PROMETHEUS_URL`   | `http://127.0.0.1:9090` | Where `_metrics_scraped` asks `scrape_confirmed` |
| `JUNIPER_EXP_CASCOR_SRC_DIR`   | unset              | Cascor `src/` used by `run_suite` for the parallel version floor |
| `JUNIPER_REAP_PROC_ROOT`       | `/proc`            | Proc root for `util/reap_pytest_orphans.bash` (tests override) |
| `JUNIPER_REAP_KILL_CMD`        | `kill`             | Kill binary for `util/reap_pytest_orphans.bash` (tests override) |
| `JUNIPER_CASCOR_SNAPSHOTS_DIR` | `~/Development/python/Juniper/juniper-cascor/cascor-snapshots` | Dual-use: cascor write dir **and** snapshot-tool `--root` default. Do **not** redirect for the sidecar chain — pass `--root`. |
| `JUNIPER_CASCOR_SRC`           | `~/Development/python/Juniper/juniper-cascor/src` | Override cascor source tree for `snapshot_classify.py --stage load` and `snapshot_attribute.py` |
| `JUNIPER_DATA_ROOT`            | `~/Development/python/Juniper/juniper-data` | Override juniper-data tree for generator imports |
| `JUNIPER_DATA_EQUITIES_MAX_SYMBOLS` | `14` | Data-service ceiling for `equities` / `equities_seq`. A request may only lower this. `experiment_stack.bash` does **not** set it. |
| `JUNIPER_DATA_EQUITIES_ALLOW_TRUNCATION` | `false` | Deployment-wide opt-in to a prefix cut. Tri-state since juniper-data `APD-DATA-052`: `true` opts in, `false` REFUSES even here, `null`/omitted defers to this setting. |
| `JUNIPER_DATA_EQUITIES_CACHE_DIR` | `~/.cache/juniper_data/equities` | Equities OHLCV/SEC cache. Experiment `data_up` sets `$RUN_DIR/equities-cache`. |
| `JUNIPER_DATA_IMPORT_DIR`      | `/data/imports`    | Prefix `csv_import` `file_path` is resolved against. `experiment_stack` `data_up` does not set this. |
| `JUNIPER_DATA_CSV_IMPORT_MAX_BYTES` | `134217728` (128 MiB) | Deployment ceiling; a request `max_bytes` may only lower it (`gt=0`). |
| `JUNIPER_DATA_CSV_IMPORT_ALLOW_TRUNCATION` | `false`     | Deployment-wide opt-in to a partial csv_import. Tri-state since juniper-data `APD-DATA-052`: `true` opts in, `false` REFUSES even here, `null`/omitted defers to this setting. |
| `JUNIPER_FLEET_SKIP_PRECOMMIT` | unset              | When set, `predict_merge` skips the pre-commit battery (screens still run) |

Pitfall: `util/juniper_plant_all.bash` uses the `JUNIPER_CASCOR_*` names, while the `util/get_cascor_*.bash` query helpers use legacy `CASCOR_*` names.

Tip: before `/template-agent`, run `python util/agent_suite_doctor.py` (not `--no-discovery`). Discovery fail-closed: missing CLI, nonzero exit, non-JSON, or missing `schema_version`/`provenance.head_sha` → `FAIL`. See [REFERENCE.md § Agent Suite Doctor](REFERENCE.md#agent-suite-doctor).

Tip: before merging a Cursor-fleet batch, run `python util/fleet_triage/predict_merge.py --batch --json`. Prefer heal/`DAMAGED-FIX-FIRST` PRs first; never treat script exit `0` as “all clean” — read each `verdict`. Symbol screen matches `main-verify` (#895). See [REFERENCE.md § Fleet Triage](REFERENCE.md#fleet-triage-and-sequence-safety).

Tip: `util/isolated_stack.bash` is kill-by-port (not `JuniperProject.pid`). After `--down`, confirm `ss -tlnH 'sport = :8101 or sport = :8202 or sport = :8051'` is empty.
`data_up` needs `python3.14` on `PATH`, installs into `${JUNIPER_E2E_RUN_DIR}/.venv-data`, and launches with `PYTHON_GIL=0` (existing venv skips create but still re-pips). Use `JUNIPER_E2E_DATA_EXTRAS=api,mnist` for D2/I-5.
Post-[#785](https://github.com/pcalnon/juniper-ml/pull/785), `activate_conda` restores `set -u` after conda activate (pre-fix left nounset off for the rest of `--up`).
Full contract: [REFERENCE — Isolated Stack E2E](REFERENCE.md#isolated-stack-e2e-utilities).

Tip: a CAN-015 replay replaces that cascor's network. Bring the stack up with `util/ad-hoc/2026-10-04_replay_redrive_stack.bash` (`JUNIPER_REDRIVE_ECO` outside the primary tree; ports `8113`/`8214`/`8063`). Replay an explicit `POST /v1/snapshots`. An automatic `create_snapshot` has `length=0`. [REFERENCE — CAN-015 Replay Re-drive](REFERENCE.md#can-015-replay-re-drive).

Tip: the shared `ReplaySession` (`POST /v1/snapshots/{id}/replay/control`) clamps speed to [-10, 10]. A magnitude below 0.1 stays `paused: false` and leaves the index.
The thread sleeps `min(1/abs(speed), 0.5)`, so speed `1` advances every 0.5 s. Range `end` is exclusive, and an inverted range collapses.
A `fit` that returns while the lifecycle is PAUSED settles COMPLETED (unreleased; first in the juniper-service-core release after 0.7.2): resume is then a 409 and a start runs a new `fit`. On 0.7.2 and earlier it stays PAUSED with `monitor.status` `completed`, resume reports STARTED with the thread already gone, and a start with data is refused (409) until `POST /v1/training/stop` or `/reset`.
A start right after a stop or reset is a 409 (`Training cannot be started: The stopped run's fit is still running (a stop takes effect at its next event)`) until the stopped `fit` has ended (unreleased; first in juniper-service-core 0.8.0): retry it. A `fit` that does not end holds every start back; reset does not clear it, and the status keeps reading STOPPED. On 0.7.2 and earlier that start runs beside the stopped `fit`.
[REFERENCE — Replay speed, range, and a paused completion](REFERENCE.md#replay-speed-range-and-a-paused-completion).

Tip: F-CANOPY-027 is **12-slot dash-renderer starvation**, not missing wiring (FIXED canopy#507/#509/#511). Terminal render callbacks lose `sortPriority` DESC arbitration.
Do **not** add a new Interval/poller (F-027 rule; canopy#524 shared `metrics-panel-metrics-store`). Isolated stack only (`JuniperCanopy1`; empty `LD_LIBRARY_PATH`).
Queues/ready/slots inherit `JUNIPER_E2E_CANOPY_URL` (no `--base-url`). See [REFERENCE — F-CANOPY-027 Poller Starvation Probes](REFERENCE.md#f-canopy-027-poller-starvation-probes).

Tip: `util/experiment_stack.bash` is the **per-run** launcher (data `8110–8139` / cascor `8230–8259` / recurrence `8260–8289`) — not isolated-stack and not `plant_all`. Never canopy; never `JuniperProject.pid`; never repo `.env`. Pidfiles come from post-health `ss` (F-6), not `$!`. From a worktree set `JUNIPER_EXP_PROJECT_DIR`. Drive with `python util/experiments/run_experiment.py --config … --run-dir …` (exit `0`–`4`). Full contract: [REFERENCE — Experiment Stack](REFERENCE.md#experiment-stack-utilities).

Tip: before `serve`, the recurrence leg of both launchers runs `bash util/recurrence_env_preflight.bash` (scoped `pip check`, the installed app's model / service-core pins, the `derive_full_split` import). A finding refuses the leg and tears the partial stack down; read `$RUN_DIR/logs/launch.log`.
`--skip-env-preflight` warns and still serves. `run_suite.py` cannot pass it: export `JUNIPER_EXP_SKIP_ENV_PREFLIGHT=1` (`isolated_stack.bash` reads `JUNIPER_E2E_SKIP_ENV_PREFLIGHT`). CUDA `pip check` lines are not findings.
`juniper-recurrence` 0.8.0 with `juniper-model-core` 0.2.0 still prints `ENV PREFLIGHT OK`, then every `POST /v1/crossval` raises `TypeError: walk_forward_folds() got an unexpected keyword argument 'groups'` (HTTP 500).
The pin probe does not read model-core, and 0.8.0 declares `>=0.2.0`. Fixed in 0.8.1 (PyPI 2026-11-06): `python -m pip install -U "juniper-recurrence>=0.8.1,<0.9.0"`, or model-core `>=0.3.0,<0.4.0` alone to stay on 0.8.0.
Full contract: [REFERENCE — Recurrence Env Preflight](REFERENCE.md#recurrence-env-preflight); the 0.8.0 + model-core 0.2.0 case: [REFERENCE — Crossval 500 with model-core 0.2.0](REFERENCE.md#crossval-500-with-model-core-020).

Tip: `outputs.save_model: true` saves the recurrence model the run scored: `POST /v1/model/snapshots` with the train response's `operation_id` as `expect_operation_id`, copied to `model.npz` (juniper-ml#2211); a 409 is `outcome: degraded` (exit 1) with no re-fit. Only a service that returns no `operation_id` gets the old re-fit, which re-runs the `juniper-recurrence` CLI the launcher recorded (`ports.json` `recurrence_launch.cli`, W1.9), and only under rerun parity: the same interpreter and `juniper-recurrence-model` version that `serve` ran. A mismatch is `outcome: degraded` (exit 1) and the CLI is not started.
`recurrence_up` exports `JUNIPER_RECURRENCE_SNAPSHOTS_DIR=$RUN_DIR/snapshots` (W1.10); a YAML `service:` key still outranks it and the two log knobs. Full contract: [REFERENCE — Recurrence launch record](REFERENCE.md#recurrence-launch-record-and-service-env).

Tip: a snapshot save that gets any status but 201, loses the connection, disagrees on `size_bytes` (a missing field is `None`), or fails the copy does not re-fit either. The run stays `degraded` (exit 1), not exit 3. A bad copy deletes `artifacts/results/model.npz`; an HTTP error leaves an older file where it was. [REFERENCE — A failed snapshot save does not re-fit](REFERENCE.md#a-failed-snapshot-save-does-not-re-fit).

Tip: `compare_baseline.py` is a **split** gate (exact `step_count`, ungated speed). The #1710 counterexample is
**settled**: a corpus census (333 runs) showed all 29 divergences are explained by `completion_reason`, and #1733 made
the termination branch part of the precondition — a branch flip now REFUSES (2) instead of FAILing (1). #1741 + #1743
closed the writer/comparator asymmetry, so the comparator now refuses unmeasured / `timed_out` / zero-work cells too.
**Still do not wire it to CI** — not because it is unsound, but because *whether the run tier gates at all* is an
decision the Overtoad CLOSED on 2026-09-07 (§6 of the P1 design) — structurally: host identity is a
blocking refusal, CI is `ubuntu-latest` with no self-hosted runner, so it would exit 2 REFUSED on
every CI run. It is an operator tool, meaningful only on the baseline host.
Full contract: [REFERENCE — Perf-Lane Work Gate](REFERENCE.md#perf-lane-work-gate).

Tip: default `equities` / `equities_seq` against the bundled 503 names is HTTP **422** at 14 symbols (data#354). Cost is per request, so the cap is in **symbols**, not bytes. Set `symbols: [AAPL, …]` (E-H already does) or `allow_truncation: true`. A request may only *lower* `JUNIPER_DATA_EQUITIES_MAX_SYMBOLS`. `experiment_stack.bash` sets the cache dir, not the cap. Full contract: [REFERENCE — Equities Symbol Cap](REFERENCE.md#equities-symbol-cap).

Tip: do **not** gate on `aggregate.csv` `wall_seconds` or `manifest.timings.drive` (poll-quantized).
`python util/experiments/read_run_metrics.py SUITE_DIR` reads the last `metrics_series.csv` row.
`step_count` is exact and fail-on-mismatch (#1613); speed is reported only.
`config_sha256` is not workload identity (it sees `experiment.description`).
`make_baseline` is operator-invoked, has no `--force`, and refuses mixed fingerprints.
See [REFERENCE — Perf-lane metrics](REFERENCE.md#perf-lane-metrics-and-baselines).

Tip: `python util/experiments/compare_baseline.py --baseline TAG --suite SUITE_DIR` is the split comparator (#1622).
Identity (`workload_fingerprint`) first — a config edit is REFUSED (exit `2`), not a work FAIL (exit `1`). Speed cannot fail the gate.
`--accept-work-change` blesses a work change only (cannot override a refusal; whitespace-only is exit `2`). Prefer a new baseline tag.
Full contract: [REFERENCE — Perf-Lane Split Comparator](REFERENCE.md#perf-lane-split-comparator).

Tip: `run_suite` `aggregate.csv` / `REPORT.md` now carry both gate inputs (`step_count` WORK, mean step SPEED) beside de-ratified `wall_seconds`. `--compare-baseline TAG` pastes a verdict but **does not** change the suite exit code (P1 §6 still open). Report table is milliseconds; CSV is seconds. See [REFERENCE — Suite Report Gate Inputs](REFERENCE.md#suite-report-gate-inputs).

Tip: a recurrence cell that trained but lost an enabled predict / crossval / `save_model` phase is `degraded` (W0.3): never counted as succeeded, re-run by `--resume`, suite exit 1.
`train_r2` is `stats.recurrence.final_metrics.r2` and `cv_r2` is `crossval.eval_aggregate.r2` — blank, not 0, when crossval is null; `0.0` and `-18081.0` are real values. Cascor cells carry `train_accuracy` / `val_accuracy` from `stats.cascor.final` since 2026-10-26 (`APD-ML-002`); `val_accuracy` is selected-on, not held out. Since juniper-ml#2064 they also carry the held-out `test_accuracy` / `test_f1` / `test_precision` / `test_recall` / `test_roc_auc`, but only from a final evaluation of the TEST split (`stats.cascor.eval_scalars.split == "test"`): a validation final block, or none, leaves them blank, and `test_accuracy` needs a cascor with juniper-cascor#731. `final_accuracy` is refused. A NaN or infinite value fails any band. Backfill an older suite with `run_suite.py --reaggregate SUITE_DIR`, which launches nothing.
A readable `stats.json` that is `{}` or has no headline columns is the source, so the registry's recorded metrics stay off the report. A missing, invalid, or non-object file is what prints those recorded metrics. See [REFERENCE — An empty stats.json is not a missing file](REFERENCE.md#an-empty-statsjson-is-not-a-missing-file).
See [REFERENCE — Recurrence Degraded Outcome and Headline Metrics](REFERENCE.md#recurrence-degraded-outcome-and-headline-metrics).

Tip: on a failed `*_up` leg, `do_up` auto-calls `teardown_run` (because `ports.json` is written before launches). Expect `bring-up failed — tearing the partial run back down`, then inspect `$RUN_DIR/logs/` + `teardown.json` before retrying. Pidfile refuse → kill-by-port on the recorded port only (open #923).

Tip: orphaned cascor workers outside `JuniperProject.pid` need `KILL_WORKERS=1 util/juniper_chop_all.bash` (default `0`). Strict filter keeps `juniper-cascor-worker` / `juniper_cascor_worker` only — not the old over-greedy `cascor.*worker`. Timeout hard-coded `5s`. Full contract: [REFERENCE — Host Orchestration](REFERENCE.md#host-orchestration-utilities).

Tip: never set `HEALTH_CHECK_INTERVAL=0` to "poll faster" — that busy-loops forever (`sleep 0` never advances elapsed).
Post-[#782](https://github.com/pcalnon/juniper-ml/pull/782), invalid/zero intervals log a WARNING and clamp to `1s`. Prefer the default `2`.

Tip: `python util/env_floor_drift_check.py --repo-root PATH [--env NAME|--site-packages DIR]` — precedence is `--site-packages` then `--env` then `ecosystem.yaml` `used_by`; exit `2` means resolution failed (not a floor finding). Multi-site keeps the **highest** installed version. The shared `juniper-env-drift-check` keeps the **lowest** copy instead (PEP 440: `0.9.0` is below `0.10.0`; a string compare hides it). Coverage: [#796](https://github.com/pcalnon/juniper-ml/pull/796) / [#802](https://github.com/pcalnon/juniper-ml/pull/802). Full contract: [REFERENCE — Environment Floor Drift](REFERENCE.md#environment-floor-drift-check) ([lowest copy](REFERENCE.md#shared-checker-keeps-the-lowest-copy)).

Tip: `juniper-env-drift-check` treats `Juniper_Data`, `JUNIPER.DATA` and `juniper-data` as one distribution (PEP 503) in the floor, the lock pin and the installed `Name`, so a `0.1.0` copy under any of those spellings against `juniper-data>=0.5.0` is `BELOW_FLOOR`. `util/env_floor_drift_check.py` does not fold `.`. See [REFERENCE — A non-canonical name](REFERENCE.md#a-non-canonical-name-is-still-that-distribution).

Tip: malformed input in that YAML or in `pyproject.toml` (`conda_envs` as a list, non-UTF-8 bytes, an unquoted `NO:` key, `project` as an array) is the same exit 2, not a traceback (juniper-ml#2001). A bad extra does not drop floors declared in `dependencies`. See [Malformed operator input](REFERENCE.md#malformed-operator-input).

Tip: `util/check_conda_env_torch.bash ENV` classifies `import torch` / `torch._C` — it does not rebuild. Exit **2** is P-5 free-threaded (`cp*t` + regular wheel); exit **4** is the May-7 regular-3.14 wheel-layout class. A free-threaded **warning** with exit 0 is not a failure. Floor/editable can stay green because they never import torch. See [REFERENCE — Conda Env Torch Shadow](REFERENCE.md#conda-env-torch-shadow-diagnostic-p-5).

Tip: after a crashed Juniper pytest session, run `util/reap_pytest_orphans.bash --dry-run` first. The awk gate keeps only current-user python whose cmdline has `JuniperC*` or `Juniper/worktrees/`; `skipped` is a ps→gone / missing-`PPid:` race, not a kill. See [REFERENCE.md § Pytest Orphan Reaper](REFERENCE.md#pytest-orphan-reaper).

Tip: pointer-follow soak — `python3 util/soak_run_probe.py --dry-run` then run; **score with `--reveal` only after**.
Default pick is least-covered (pooled estimate). For characterization / a relocation decision pass `--probe-id`.
The 2026-09-04 runs (#1616) showed the strata are real, but membership is mostly unresolved at these n. **The verdict is now `BET-FAILING`** (43/35, 60.5%), so a real run refuses without `--force` — and `--force` is an open Overtoad decision. Two corrections to what that PR reported: its `p=0.0017` was a **parametric bootstrap**, not the permutation test it was labeled (a real label shuffle is far more extreme); and **nothing predicts stratum membership** — the "nearby test / owning script" account and all three successor candidates are refuted (`notes/JUNIPER_2026-09-09_JUNIPER-ML_SOAK-STRATUM-PREDICTOR-ANALYSIS.md`).
Keep `stream.jsonl` if `parse_events` crashes — a string `message` raises after the session is spent.
`status` exit 1 is often an open escalation, not a broken tool.
Full contract: [REFERENCE — Pointer-Follow Soak](REFERENCE.md#pointer-follow-soak).

Tip: `python util/editable_install_drift_check.py --fix --json` is the live mutation path (`action=FIXED` on success). `ERROR` (pip/`OSError`) truncates detail to 500 chars and continues the plan — re-scan still exits `1` while orphans remain. Preview with `--dry-run` first. Coverage: [#802](https://github.com/pcalnon/juniper-ml/pull/802). Full contract: [REFERENCE — Editable Install Drift](REFERENCE.md#editable-install-drift-check).

Tip: `FRESH` does **not** mean up to date. An editable's `*.dist-info/METADATA` is frozen at the last `pip install -e`, so `import` follows the live tree while `importlib.metadata.version()` reports the old number — that is what fails a repo's own `version == pyproject` self-check and makes a host-launched service export a wrong build-info version. The `STALE` column catches it (soft by default; `--strict-version` to fail, `--fix --fix-stale` to re-stamp). Scope with `--env NAME` when a long-lived service is running from an env.

Tip: missing **or** empty (zero-byte) `JuniperProject.pid` → `chop_all` still calls `orphaned_worker_cleanup`, then `exit 1`, and never enters the service-stop loop. Early cleanup sites are hard (no `|| true`); post-pidfile cleanup is soft. Default `KILL_WORKERS=0` only logs the short-circuit — use `KILL_WORKERS=1` when orphaned workers may be the only leftovers. See [`REFERENCE.md`](REFERENCE.md#missing--empty-juniperprojectpid-early-wire).

Tip: non-empty `JuniperProject.pid` → `chop_all` validates each PID against `/proc/<pid>/cmdline` before SIGTERM (JR-ML-SEC-045). Accepts `name=pid` and legacy `name: pid`. Reused-PID mismatch → WARNING skip (not a stop failure); successful chop still truncates the pidfile. `STOP_FAILURES > 0` preserves it. See [`REFERENCE.md`](REFERENCE.md#non-empty-pidfile-stop-path-validate_pid).

Tip: systemd plant does **not** track units in `STARTED_PIDS` — a mid-plant health failure leaves started user units running; tear down with `util/juniper_chop_all.bash --systemd` (see `docs/REFERENCE.md` § systemd mode).

Tip: systemd chop soft-fails per unit and always exits `0` without touching the pidfile / `KILL_WORKERS` path — do not expect orphaned-worker cleanup in that mode.

Tip: F-CANOPY-037 measured paint in 2 of 11 sessions — `python3 util/ad-hoc/e2e_f037_render_census.py` (default 11). Exit 0 means every session produced PASS or FAIL, even if painted==0; all-zero `hidden_units` is INVALID (nothing to draw), not a render FAIL. No `--base-url`; inherit `JUNIPER_E2E_CANOPY_URL` (default `:8051`). Full contract: [REFERENCE — F-CANOPY-037 Render Census](REFERENCE.md#f-canopy-037-render-census).

Tip: `util/install_duplicati_timer.bash` **copies** the Duplicati runner/units (a worktree symlink dies with `git worktree remove`) and does **not** `enable --now`.
Linger must be `yes`; `~/.config/duplicati-backup/env` must be mode `600` with `PASSPHRASE=`. `--no-auto-compact=true` is load-bearing.
A skip overwrites `result=OK`, so the next skip always escalates. Distinct from `util/juniper-backup.bash`.
Full contract: [REFERENCE — Scheduled Duplicati Backup Lane](REFERENCE.md#scheduled-duplicati-backup-lane).

Tip: the Yamaguchi Duplicati **server** (`127.0.0.1:8300`) is a third surface.
`python3 util/ad-hoc/yamaguchi_server_api.py` reads one `0600` web-credential file (the web-UI password, not `PASSPHRASE=`).
`export` must obtain a single-operation token; a failure leaves stdout empty. `pause` is indefinite and survives reboot until `resume`.
The watchdog has no default job id — an absent `--backup-id` records `JOB_MISSING` (exit 1), and exit 2 is undetermined.
Deploy with `bash util/ad-hoc/yamaguchi_watchdog_deploy.bash --backup-id <id>` after the primary checkout is synced; do not copy the unit alone.
Full contract: [REFERENCE — Yamaguchi Duplicati Server Client](REFERENCE.md#yamaguchi-duplicati-server-client).

Tip: Phase D's settings-key write (`util/ad-hoc/2026-10-29_write_matched_settings_key.py`) re-derives the `ENV_ACTIVE_KEY` form and never prints the value or a hash.
`--dry-run` writes nothing and still refuses an existing `--out`, an undeliverable form, or a second key hash. The real run is `O_EXCL`, mode `0600`. Trust the last `wrote` / `removed` line.
The confinement trial is a byte copy of `duplicati.service` plus `util/ad-hoc/2026-10-29_duplicati-trial-override.conf`; its wrapper stays off `/run` (`noexec` → `203/EXEC`).
Full contract: [REFERENCE — Phase D Trial Drop-In and Settings-Key Write](REFERENCE.md#phase-d-trial-drop-in-and-settings-key-write).

Tip: `util/juniper-backup.bash` writes per-repo `.tbz2.gpg` (bzip2). Restore with `gpg -d FILE | tar -xjf -`, not `-xzf`. `--dry-run` must exit without writing. Exit 4 is PARTIAL (already-verified copies stay). Unattended verify is `--list-packets` only — it does not prove the tar is intact. Distinct from the Duplicati `$HOME` lane.
Full contract: [REFERENCE — Juniper Project-Tree Backup](REFERENCE.md#juniper-project-tree-backup).

Tip: before merging a Cursor-fleet batch, run `python util/fleet_triage/predict_merge.py --batch --json`.
Prefer heal PRs first (a `fix/` / `heal/` / `hotfix/` branch, or a `fix(` / `fix:` / `heal` title, sorts ahead of colliding
feat PRs); never treat script exit `0` as “all clean” — read each `verdict`. Symbol screen matches
`main-verify` (#895). Docs screen uses `main-verify`'s thresholds on every changed `.md` (a small swap is not damage)
and honors `Allow-Docs-Rewrite` trailers (#926). Docs-only PRs skip the pre-commit battery.
The scratch is `git init` plus alternates and copies the checkout's `shallow` file. `git fetch origin` first.
See [REFERENCE.md § Fleet Triage](REFERENCE.md#fleet-triage-and-sequence-safety).

Tip: flood CI gates (#869/#880) — per-PR `Sequence Safety` is a **required** `juniper-ml-rules` context, even though it is absent from Quality Gate `needs:`. The `ci.yml` banner said advisory until 2026-10-08.
`Fleet PR Lint` is the one that is still truly advisory (never fails). Labels `allow-symbol-loss` / `docs-rewrite` green the PR job via `--advisory`; post-merge `main-verify` needs commit trailers.
G4 uses `--from-ref` on PR/merge_group and `--all-files` on push. Full contract: [REFERENCE.md § Flood-Remediation CI Gates](REFERENCE.md#flood-remediation-ci-gates).

Tip: `gpg: KEYTOCARD failed: Invalid value` for ed448 on a YubiKey 5 is expected — card has no Curve448. Do not burn Admin PIN retries; follow the ed25519/cv25519 subkey layout in [REFERENCE — YubiKey GPG](REFERENCE.md#yubikey-gpg-provisioning). Stub pinentry must greet with Assuan `OK` (#914). An Ed448 *creation* refusal needing `--compliance=gnupg` is the Ubuntu/Debian FreePG-patched build, not upstream GnuPG.

Tip: CI Quality Gate (`ci.yml` → `required-checks`) must **not** list `sequence-safety` / `fleet-pr-lint` / `release-train-archive-guard` in `needs:` — they skip on push while the gate is `if: always()`. `security` alone soft-fails (`== "failure"`, so a skip stays green); every other need is `!= "success"`. Post-merge `main-verify`'s battery path-gates on `tests/`\|`util/`\|`scripts/`\|`.github/`\|`pyproject.toml` and **fails open** to `run=true` when no base resolves (initial / force push). Full contract: [REFERENCE — Flood-Remediation CI Gates](REFERENCE.md#flood-remediation-ci-gates) / [Post-Merge Main Verification](REFERENCE.md#post-merge-main-verification).

Tip: scheduled `security-scan.yml` keeps `pip-audit --strict --desc on` (no `--skip-editable`); the per-PR `ci.yml` security job is the deliberate opposite (`--skip-editable`, no `--strict`) so an editable meta install cannot redden every PR. Weekly `lockfile-update.yml` must call `juniper-generate-dep-docs` (never resurrect `util/generate_dep_docs.sh`, deleted in #298) and open `chore/lockfile-update` with labels `dependencies` + `automated`. A Monday PR is expected even when pins are unchanged: the generator copies the previous files to `conf/*_<timestamp>.*` (the pre-rewrite copy) and re-stamps `Last Modified` plus conda `created-by`. Diff `grep -v '^#'` of the new snapshot against the untimestamped file; an empty diff is a date-stamp archive. No new or updated Monday PR means the job produced no commit. See [REFERENCE — Scheduled Security Scan and Lockfile Update](REFERENCE.md#scheduled-security-scan-and-lockfile-update).

Tip: two clone/audit lists move together. `docs-full-check.yml` `env.ECOSYSTEM_REPOS` decides which siblings are *cloned*; `DEFAULT_REPOS` in `util/validate_claude_yaml_access.bash` decides which cloned checkouts the `claude.yml` auditor *opens*. Both are "registry publishing repos plus `juniper-deploy`" — adding a sibling to one only leaves a silent gap. See [REFERENCE — Docs Full Check](REFERENCE.md#docs-full-check) and [Claude.yml Access Validation](REFERENCE.md#claudeyml-access-validation).

**Claude Code Action (`claude.yml`):** GitHub `@claude` assistant, not the local `claudey` /
`wake_the_claude.bash` launcher. SHA-pinned `anthropics/claude-code-action` (`# vX.Y.Z` comment);
only input is `secrets.ANTHROPIC_API_KEY` (a **repo** secret). The job `if:` requires the literal
`@claude` on every `on:` event. Dependabot groups only `codeql-action` — an ungrouped
`claude-code-action` SHA bump is the healthy PR. Do not overwrite the live file with
`notes/templates/ci/claude.yml` (2026-04-29 snapshot). Full contract:
[REFERENCE — Claude Code Action](REFERENCE.md#claude-code-action).

Tip: meta publish Gate 1 polls TestPyPI 10×6s (~60s ceiling) for the just-uploaded wheel, then runs **three** local-wheel installs (bare → `[clients]` → `[tools]`; never `--no-deps` on the installs, never `--extra-index-url`, never the heavy extras) before PyPI. Do not restore `sleep 30`.

Tip: the seven shared `publish-*.yml` are Release-only (`release: published`; no `push: tags` — the #555 double-publish race); a bare `git push <tag>` starts **no run**. Each is tag-prefix-guarded, with a `--no-deps` TestPyPI-only 5×10s verify. Do not resurrect a `Require a GitHub Release for this tag` step under `if: github.event_name == 'push'` — that condition is unreachable (#1310). See [REFERENCE — Build and Release](REFERENCE.md#build-and-release).

Tip: all seven publishers build once and check by sha256 (juniper-cascor#763 / #767's one-artifact template, swept by #777): both publish jobs upload the build job's artifact (dist and `SHA256SUMS`, 90 days), TestPyPI's JSON must list exactly those sha256 after the TestPyPI upload and again before the PyPI one, and PyPI's after; no `skip-existing`; only the uploading jobs hold `id-token: write`. The install check runs in its own job, `Verify the TestPyPI install` (`contents: read` alone), which PyPI needs; each workflow `env` names `PUBLISH_TAG_PREFIX`, and a plain dispatch builds only from the workflow's own tag.
A release that did not reach PyPI: dispatch its workflow from the tag with `-f republish_from_testpypi=true` (copies TestPyPI's files, builds nothing, and refuses unless the tag's newest release run passed both TestPyPI jobs); if that fails, or a TestPyPI job failed on index lag, within 30 days **Re-run failed jobs**, never "Re-run all jobs"; otherwise, and for a failed install check, cut a new patch version, never a re-cut. A failed `Verify PyPI serves exactly these files` means the files are already on PyPI: a mismatch needs a new patch version, a check that gave up waiting **Re-run failed jobs** on the run whose check gave up. See [REFERENCE — One artifact, and recovering a release that did not reach PyPI](REFERENCE.md#one-artifact-and-recovering-a-release-that-did-not-reach-pypi).

Tip: shared-package `ci-*.yml` (seven sub-packages) must keep path self-inclusion, matrix floors, `--cov-fail-under`, and a blocking `juniper-coverage-gap-map --enforce`. Dropping the workflow self-path or `--enforce` ships green while the package suite stops running or stops enforcing gaps; service-core installs sibling `juniper-model-core` from the monorepo root (no test-job `working-directory`). Full table: [REFERENCE — Shared-Package CI](REFERENCE.md#shared-package-ci-workflows).

Tip: editing `AGENTS.md` on any PR triggers `agents-md-touch-up.yml`, which **verifies** `**Last Updated**:` — it must be a valid `YYYY-MM-DD`, not in the future, and changed in your PR. Bump it yourself in the same commit (`**Last Updated**: $(date -u +%Y-%m-%d)`); the job never edits your branch. A missing field warns and passes. Since juniper-ml#1099 there is **no** bot commit: the old auto-bump produced unsigned commits (rejected by `required_signatures`) and `[skip ci]` heads that orphaned every required check. See [REFERENCE — AGENTS.md Date Check](REFERENCE.md#agentsmd-date-check).

Tip: release-train detect footers — report/propose count `UNRELEASED_CHANGES` + `BUMPED_NOT_RELEASED` + `SHIP_UNCERTAIN`; the **ceremony** footer counts only `BUMPED_NOT_RELEASED`. A missing/empty `release-manifest.json` shows the hard-fail banner (`FAILED HARD` in Slack), never a quiet clear. See [REFERENCE — Detect Summary and Slack](REFERENCE.md#release-train-detect-summary-and-slack).

Tip: on a failed `*_up` leg, isolated-stack `do_up` auto-calls `do_down` — expect `bring-up failed — tearing the partial trio back down`, then check `$JUNIPER_E2E_RUN_DIR/logs/` and confirm the ports are free before retrying. `activate_conda` is fail-closed (`if ! conda activate …; then set -u; return 1; fi`), so a bad env name aborts the leg instead of launching on the ambient PATH.

Tip: `experiment_stack.bash` legs are OR-listed (`*_up || failed=1`), which disables `set -e` inside each body — critical steps need `|| return 1` or a health timeout with a live listener false-greens `--up` and skips teardown. A `--grafana-bridge` failure after healthy services tears the run down; a **staging** failure (missing `--config`) still exits between `allocate_port` and `ports.json`, so clear stale `*.lock` dirs under `JUNIPER_EXP_LOCK_ROOT` by hand (open #979).

Tip: the NPZ contract is SIX keys — `X_val` / `y_val`, never `X_eval`. Decision 11 shipped 2026-09-06, and reached PyPI 2026-09-10/11 (juniper-ml 0.8.0 floors seven of the eight; model-core is admitted, not floored); nothing emits `*_full` any more: never require it, and never assert it is absent either, because every stored artifact predating that date still carries it. Recurrence `dataset.split: val` works (juniper-ml#1761); the long form `validation` is exit 2 — `RECURRENCE_SPLITS` is `{train, val, test, full}`. See [REFERENCE — Partition Contract](REFERENCE.md#train--val--test-partition-contract).

Tip: a renderer `ValueError` is a per-plot SKIP (exit `0`, no PNG); missing matplotlib, a failed payload fetch, or any other render exception is SKIP **and** acceptance failure (exit `1`). Inspect `jq '.driver.plots' $RUN_DIR/manifest.json`. See [REFERENCE — Plot SKIP vs acceptance](REFERENCE.md#plot-skip-vs-acceptance-valueerror-contract).

Tip: a `/ws/workers` close **4029** `Rate limited` is `ConnectionRateLimiter`, and only when `attach_worker_pool` was given one. Refill is `max_connections_per_minute / 60` tokens per second and stops at `burst_size` (defaults 10/min and 3). A refusal keeps the fractional token. The source is the client host, or `unknown`. `Too many rejected handshakes` is `HandshakeCooldown`, a `/ws/control` 4029; `/ws/workers` has no cooldown. See [REFERENCE — worker connection bucket](REFERENCE.md#the-worker-connection-bucket-refills-only-up-to-its-burst).

Tip: PF-1 repeats are a **matrix axis**, not `include` entries (`include` does not inherit `matrix`). `max_epochs` and `output_epochs` must both be `4000`. `scrape_confirmed` is not `target_file_written` — five bridged PF-1 runs wrote the file while Prometheus held zero series. Thresholds are unratified; PF-4/PF-8 are not driver suites. See [REFERENCE — PF Scenario Suites](REFERENCE.md#pf-scenario-suites).

Tip: from `juniper-service-core` **0.7.1** a non-ASCII `X-API-Key` is a **401** on HTTP and close **4001** on a WebSocket, not a 500; earlier releases compare `str`, and `hmac.compare_digest` raises `TypeError`. Do not catch that error, and do not turn Sentry frame locals back on — the comparison frame's locals hold the configured key. `juniper-observability`'s `configure_sentry` sends no frame locals from **0.4.1**. See [REFERENCE — Non-ASCII API keys](REFERENCE.md#non-ascii-api-keys-and-sentry-frame-locals).

Tip: juniper-service-core invariants — `RequestBodyLimitMiddleware` always stream-caps POST/PUT/PATCH (`Content-Length` is a hint only); auth runs before rate limiting and 429s must pass `exc.headers` through; control-WS reject logs stay single-line via `_sanitize_for_log`; `ws_control_rate_limit_per_sec=0` yields `retry_after=3600` instead of dividing by zero; `/ws/workers` closes **4001** on bad auth and **4008** on a bad registration shape. See [REFERENCE — juniper-service-core](REFERENCE.md#juniper-service-core).

Tip: `juniper_config_tools.env_with_legacy_alias` treats `""` as set, hides its `DeprecationWarning` outside `__main__`, and must not be chained with `or` when `""` is a real value (chain on `is not None`). PyPI `0.1.1` includes `py.typed`, so a fresh install is typed. The `0.1.0` wheel does not, and a pin to it still reads as `Any`. See [REFERENCE — juniper-config-tools](REFERENCE.md#juniper-config-tools).

Tip: `FailedAuthThrottle` keeps 10,000 source IPs and drops the oldest window starts. Prune runs from `record_failure` every 100 failures, before that row is stored, so the table can sit at 10,001 and climb to 10,100. An evicted IP is not blocked, and `check()` does not put it back — the next 401 starts a fresh budget. The expiry test (`window_seconds=0`) does not pin this; `test_failed_auth_throttle_caps_live_entries_by_dropping_the_oldest` does.
Full contract: [REFERENCE — The failed-auth table drops the oldest source IPs](REFERENCE.md#the-failed-auth-table-drops-the-oldest-source-ips).

Tip: `/ws/training` resume is continuous through the seq just before the buffer (`last_seq == oldest - 1`). One older (a negative cursor reads as `0` first) is `resume_failed` `out_of_range` and the socket stays up with a fresh snapshot — discard the local tail. The handshake answers as juniper-cascor's does (unreleased): a `last_seq` above the last seq numbered is `out_of_range` too (through 0.7.2, with seqs buffered, `resume_ok`), one that is not a plain integer, or a `data` that is not an object, is `malformed_resume`, and a negative one reads as `0`; `juniper-service-core/tests/fixtures/ws_resume_answers.json` pins 60 frames in four states and must match juniper-cascor's copy byte for byte. A `resume_ok` misses nothing up to the moment the socket goes live (unreleased; first in the next juniper-service-core release, 0.8.0): a broadcast is sequenced and buffered even with no socket active, one that lands during the replay reaches the client before its socket goes live, every seq up to then arrives once and in order before the first live frame, and a resume that cannot stay continuous is closed **1011** `Resume replay incomplete` (best effort). Live frames keep the ordering any active socket has: two overlapping broadcasts can interleave. Through 0.7.2 it could miss either. A live socket whose broadcast send fails or times out is closed **1011** `Broadcast send failed or timed out` (unreleased, 0.8.0): reconnect and resume, and the missed frame is replayed while it is still buffered; through 0.7.2 it was dropped and left open. The dropped socket keeps its connection and per-IP slots until its handler returns (unreleased, 0.8.0), so neither cap is exceeded while it closes: a reconnect from its address past `max_connections_per_ip` (the dropped socket counts) is refused **1013** (HTTP 403 on uvicorn) until the old socket is gone, and one under both caps is admitted at once; `transport_stats()["dropped_connections"]` counts such sockets. A broadcast no socket could be sent (a `datetime`, a lone surrogate) is refused before it takes a seq and closes nothing: ERROR `Broadcast refused`, counted in `unserializable_messages_total`. A handler of your own on a `connect()` socket must drain with `receive()` after that close: a new `receive_text()` raises `RuntimeError`. Pending handshakes count toward the **1013** cap. Sockets with no client address share `"unknown"`. A broadcast whose `json.dumps` length equals 60000 is still one frame. See [REFERENCE — Training-stream resume](REFERENCE.md#training-stream-resume-and-the-connection-cap).

Tip: a `/ws/control` or `/ws/workers` text frame of exactly **65536** characters is delivered (`len` of the decoded string). One more character closes control **1009** `Message too large` (next frame unread, rate limiter uncharged) or worker registration **4005**; the worker message loop reports the error and stays open.

`/ws/training` does not measure text length. A binary frame of exactly 100 MiB passes the per-frame check (a result's attachments must total at most 100 MiB); stock uvicorn closes the connection with 1009 at `ws_max_size` (16 MiB) first. See [REFERENCE — a frame of 65536 characters](REFERENCE.md#a-websocket-text-frame-that-fills-65536-characters-is-delivered).

Tip: a worker task assigned for exactly `task_reassignment_timeout` (default **120s**) stays assigned. Any larger age requeues on the next health sweep (default every **10s**, and only after `start_monitor()`). The worker stays registered and is not canceled; its next idle heartbeat can receive the same task. A log line of `120.0s` is already over. See [REFERENCE — reassignment timeout](REFERENCE.md#a-task-assigned-for-exactly-the-reassignment-timeout-stays-assigned).

Tip: a queue id with no pending task is dropped. `get_next_assignment` returns `None` for that call and does not assign the task behind it; the next idle dispatch does. Putting the unknown id back, as a busy refusal puts a real task back, would stall the queue. A busy refusal logs at DEBUG; this return does not. See [REFERENCE — a queue id with no task](REFERENCE.md#a-queue-id-with-no-task-is-dropped).

Tip: REST client `base_url` on GitHub-main data/cascor/recurrence clients is normalized (case-insensitive scheme, `hostname` required, trailing `/v1` stripped). `HTTPS://host` on an older wheel silently becomes `http://HTTPS://host`. Cascor WS streams stay rstrip-only. Host cascor is `:8201`, constructor default is `:8200`. See [REFERENCE — HTTP Client Base-URL](REFERENCE.md#http-client-base-url-contract).

Tip: `predict_merge --pr` **hard-fails** (exit `2`) when `gh` exits nonzero or returns non-JSON, while `--batch` soft-`ERROR`s that row and keeps going. A deleted `.py` stays in `true_delta` for the symbol screen but is filtered out of the pre-commit battery, so a pure-deletion PR can be gate-clean and still `DAMAGED-FIX-FIRST`.

Tip: snapshot sidecar chain is index → classify → attribute → backfill. Pass `--root`; do not export `JUNIPER_CASCOR_SNAPSHOTS_DIR`. Classify `--write` refuses `--sample`; `--from-sidecar` is required to read `fails_to_load`. Backfill `formerly_broken` on zero-node rows is a **population** claim (`380/380` of `15927`), not a per-file fact. See [REFERENCE — Snapshot Sidecar Chain](REFERENCE.md#snapshot-sidecar-chain).

Tip: snapshot attribution is not reproducible until juniper-ml#1333. `--seed` only samples which snapshots to score; `--dataset-seed` (default `DATASET_SEED=20260824`) pins generators that declare `seed=None`. spiral keeps its own seed. Do not export `JUNIPER_CASCOR_SNAPSHOTS_DIR` for the sidecar chain — pass `--root`. See [REFERENCE — Snapshot Attribution Dataset Pin](REFERENCE.md#snapshot-attribution-dataset-pin).

Tip: P4 `include` cells do not inherit `matrix`. Oversize cascor stall is pool ≥ 16 **or** cap ≥ 64 (`stall_seconds` > 120). `per_run_timeout_seconds` must sit **above** each cell's worst-case driver budget (equal loses the manifest); `run_suite` refuses the suite otherwise (juniper-ml#2210). `e-j-h2h-wide-cap128` is n=2 — the description still says 3. Recurrence P4 cells report; they do not gate. See [REFERENCE — P4 Campaign Suites](REFERENCE.md#p4-campaign-suites).

Tip: `MEMORY.md` truncates silently newest-first at 200 lines / 25,000 UTF-8 bytes. Run `python3 util/memory_index_check.py` on the host that writes `~/.claude` — CI never sees the real file. The 120 cap is the **hook** (`len` after the `)`), not the line. `--accept` grandfathers and always exits 0; it does not evict. See [REFERENCE — MEMORY.md Index Check](REFERENCE.md#memorymd-index-check).
Tip: after an `AGENTS.md` cut, re-run `python3 util/ad-hoc/2026-08-31_resident_gap_triage.py <repos> --min-score 3 --json OUT`. The scored **total will rise** — relocation removes resident identifiers, so the gap predicate starts matching them. Health is the score ≥ 3 count (and whether anything *new* appears there), not the total. `2026-08-28_hazard_triage.py` alone cannot find what was never in `AGENTS.md`. Full contract: [REFERENCE — Resident-Hazard Gap Triage](REFERENCE.md#resident-hazard-gap-triage).

Tip: the canopy E2E matrix is a 298-row ledger. `e2e_matrix_fill.py` is dry-run by default; `2026-09-02_matrix_set_verdicts.py` has **no dry-run** and writes immediately on a `--from` match.
`e2e_matrix_rescore.py --write` still writes found rows when some `--row` ids are missing. Do not plan from `e2e_row_coverage.py`. Do not `--overwrite` a named subset (clobbers `DIVERGENCE` cells). Full contract: [REFERENCE — Canopy E2E Matrix Writes](REFERENCE.md#canopy-e2e-matrix-writes).

Tip: before removing a worktree you did not just leave, run the cwd-only liveness probe **and** `python3 util/ad-hoc/2026-09-02_worktree_inuse_probe.py WT`. An editor whose cwd is elsewhere while a file in the tree is open is invisible to cwd-only. STRONG (cwd/open-fd) exits 1; WEAK cmdline is CAUTION and must not fail the process (the probe's own argv used to report every tree in use). Empty argv exits 2. See [REFERENCE — Worktree Divergence](REFERENCE.md#worktree-divergence-is-a-memory-cost).

Tip: Phase 2 exit is "every P0 and P1 closed or explicitly deferred". Run `python3 util/ad-hoc/e2e_finding_triage.py` rather than a hand list. It reads only the finding **header**. ACCEPTED is a third disposition (not FIXED, not OPEN). WITHDRAWN is a fourth (prints `WITHDR`: the finding was wrong). `FIXED`/`HEALED` in the last 170 characters wins, then `ACCEPTED`, then `WITHDRAWN`. `--open-only` still prints full totals; exit is always 0. See [REFERENCE — Canopy E2E Finding Triage](REFERENCE.md#canopy-e2e-finding-triage).


### Host Stack Troubleshooting

| Symptom | Fast Check |
|---------|------------|
| Gap-triage total went up after a successful cut | Expected — cutting widens the gap. Read score ≥ 3 / new rows, not the total. |
| `hazard_triage` missed a known-real source comment | It only ranks `AGENTS.md` on GitHub `main`. Use `2026-08-31_resident_gap_triage.py` for source gaps. |
| `hazard_triage` ignores local `AGENTS.md` edits | It fetches via `gh api` `?ref=main`, not the checkout. |
| Huge candidate counts on juniper-ml | Confirm `SKIP_DIRS` (`.claude` / `worktrees`) — pre-#1519 walked in-repo worktrees. |
| `@claude` mention did nothing | Job `if:` needs the literal `@claude` in that event's body (or issue title); `issues: assigned` still needs it |
| Copied `notes/templates/ci/claude.yml` onto live | Template snapshot lags Dependabot (checkout v6.0.2 / action v1.0.107); restore `.github/workflows/claude.yml` from `main` |
| L2/L3 auditor green after permissions widen | Expected — bash is structure-only; `LiveClaudeWorkflowContractTests` pins the map |
| Slack PR-budget WARN/ALARM | Open the `PR Budget Alarm` run step summary; drain oldest `cursor/` same-file clusters; confirm dashboard per-run caps. Raise thresholds only via `PR_BUDGET_WARN` / `PR_BUDGET_ALARM` repo vars. |
| Budget alarm cron green but no Slack on breach | Confirm `SLACK_WEBHOOK_URL` is set; missing secret skips notification by design (run stays green). |
| `predict_merge` exit `2` | Bad args / non-git `--repo-root` / missing `gh` / unresolved branch ref — not a damage finding. A history cut above the merge base in a shallow checkout, or a merge or ancestor check git could not complete, is the same exit in `--pr` (a soft `ERROR` row in `--batch`). |
| `DAMAGED-FIX-FIRST` on intentional delete | Add `Allow-Symbol-Loss: func:…` (qualified) on a commit in the PR; re-run `--pr`. Label alone will not green `main-verify`. |
| Local triage stuck in pre-commit | `JUNIPER_FLEET_SKIP_PRECOMMIT=1` (screens still run). |
| Startup exits before launching services | Check the preflight output for missing `curl`, `ss`, conda, sibling repo directories, or occupied ports. |
| Mid-plant abort / health timeout | Service log under that repo's `logs/`; pidfile is already removed — free leftover listeners with `ss -tlnp` before re-planting. |
| Cascor health times out | Inspect `juniper-cascor/logs/juniper-cascor_*.log`. If it dies on `import torch`, run `util/check_conda_env_torch.bash` first — exit **2** is P-5 FT, exit **4** is May-7. Keep default `JuniperCascor1`. |
| Freeze tell exit 0, then editing primary corrupts a service | Exit 0 ≠ no importer — root-owned holds are invisible. Confirm with privileged `lsof` on `PRIMARY/src` before editing. |
| Freeze tell flags `juniper-cascor-client` / a worktree | Live tell uses an exact prefix; siblings and both worktree roots are not holds. A remaining hit is importing the **primary**. |
| Worker binary missing | Run `conda activate JuniperCascor1 && pip install juniper-cascor-worker`. |
| `chop_all` cannot find `JuniperProject.pid` | Confirm `plant_all` finished in `nohup` mode and rerun with `JUNIPER_PROJECT_DIR` set to the same project root; for systemd mode, stop with `util/juniper_chop_all.bash --systemd`. |
| Doctor green but Template Agent grounding dead | Re-run without `--no-discovery`; fix `util/prompt_discovery/cli.py` until it emits `schema_version` + `provenance.head_sha`. |
| `predict_merge` exit `2` | Bad args / non-git `--repo-root` / missing `gh` — not a damage finding. (Unresolved tip in `--batch` is soft-`ERROR`, exit 0.) A history cut above the merge base in a shallow checkout is the same class: `--pr` exit 2, `--batch` `ERROR`, not `NEEDS-UPDATE-BRANCH`. |
| Docs PR `DAMAGED-FIX-FIRST` on a `.md` | Since juniper-ml#1004 the docs screen applies `juniper-docs-additions-check`'s rule (the console script itself since #1024): a deleted heading, or 5 or more deleted lines in a hunk that adds nothing. An in-place swap or a shorter deletion passes. An intended rewrite needs `Allow-Docs-Rewrite`. |
| Docs-only PR “fails” gates | No `.py` in TRUE delta → battery `skip` (`no .py files in delta`), not fail. |
| Heal PR not first in `--batch` order | The head branch must start with `fix/`, `heal/` or `hotfix/`, or the title with `fix(`, `fix:` or `heal`. `restore`, `repair` and `fix-first` no longer promote. |
| Local triage stuck in pre-commit | `JUNIPER_FLEET_SKIP_PRECOMMIT=1` (screens still run). |
| `ast_symbol_screen.status=skip` in JSON | Checker missing/exit 2/non-JSON — **not** damage (#908). |
| Isolated `--up` missing `python3.14` | Put `python3.14` on `PATH`; abort is before venv/pid create. |
| Isolated data health / GIL oddities | Confirm `PYTHON_GIL=0` in launch; check `$JUNIPER_E2E_RUN_DIR/logs/juniper-data.log`. |
| Isolated `--up` unset-var / odd conda failure | Need #785 nounset restore; check `JUNIPER_E2E_CONDA_DIR`. |
| Isolated ports still busy after `--down` | Re-run `--down` or kill the `pid=` from `ss -tlnpH`; `--dry-run` never kills. |
| Isolated health timeout | Inspect `$JUNIPER_E2E_RUN_DIR/logs/*.log` (default: juniper-ml's primary `tmp/juniper-e2e/logs`; a stack launched before 2026-10-26 logged under the system temp dir); raise `JUNIPER_E2E_HEALTH_TIMEOUT` only after fixing the service. |
| E2E matrix neighboring row now PASS | Hand-edit, or `set_verdicts` on a row with an escaped pipe. Use fill/rescore; dry-run first. See [REFERENCE](REFERENCE.md#canopy-e2e-matrix-writes). |
| `set_verdicts` wrote with no prompt | No dry-run. Review `--from` / `--set` before invoking. |
| Planned next segment from `e2e_row_coverage.py` | Estimator. Use `e2e_unfilled_rows.py` against the ledger. |
| Isolated canopy live but Candidate Metrics / Decision Boundary / Topology frozen at mount defaults | 12-slot starvation, not unwired. `e2e_f027_queues.py` first (queued-and-stuck vs never queued). Do **not** add a new Interval. See [REFERENCE — F-CANOPY-027](REFERENCE.md#f-canopy-027-poller-starvation-probes). |
| Finding triage still shows an OPEN P0 after the body says FIXED | Disposition is the last 170 chars of the **header**, not the body. Put `FIXED` / `HEALED` / `ACCEPTED` in `**F-… — …**`. |
| Finding triage counts ACCEPTED as still blocking Phase 2 | ACCEPTED is Overtoad-deferred, not OPEN. `--open-only` hides it; totals still list `accepted`. |
| Finding triage exit 0 with open P0/P1 | Always exits 0. Read the totals block. |
| One green topology paint "closes" F-037 | Need 11 sessions. Census exit 0 with `painted==0` is a measured miss, not a harness fail. `scope=invalid` means train first. [F-CANOPY-037](REFERENCE.md#f-canopy-037-render-census). |
| `list_runs.py` empty but runs exist | Default `--run-root` ignores `JUNIPER_EXP_RUN_ROOT`; pass `--run-root`. Non-convention names are invisible. |
| `WOULD PRUNE` / nothing deleted | Need `--prune --yes` without `--dry-run`. `up?` is never pruned (`SKIP (live recorded pid)`). `not_stopped` is never pruned (`SKIP (its teardown left a process running)`), including when `--state not_stopped` is the filter. |
| `SKIP (symbolic link, not followed)` after `--prune` | The run id is a symlink to a `down` or `stale` run. Prune never deletes or follows a link, and still prunes the other runs; remove the link by hand if that run should go. [Run lister / pruner](REFERENCE.md#run-lister--pruner-list_runspy). |
| `topo` PASS, depth label still `"0 of 40"` | Expected on `main` — M-06's `OR` can pass on the stats bar; M-07 never asserts the label. See [REFERENCE](REFERENCE.md#canopy-e2e-topology-driver). |
| `topoevents` M-12 FAIL, `plotly_click_events=0` | Expected on `main` — empty-space click is unreachable. Do not `gd.emit`. |
| `topo` FAIL, depth label still `"0 of 40"` | Expected until F-CANOPY-042 lands in the product — M-06 now requires **both** halves; M-07 requires `"all"`. See [REFERENCE](REFERENCE.md#canopy-e2e-topology-driver). |
| `topoevents` M-12 BLOCKED / no Clear button | Build predates `-clear-selection`. Empty-space `plotly_click_events=0` is recorded, not a FAIL. Do not `gd.emit`. |
| `unknown step(s)` from the topology driver | Name is not in `STEPS`. `topostate` / `topoexport` are valid; `w1grow` / `toposel` are not. |
| W6 `--steps 1-9` exits `2` | No range parser. Use `1,2,4,7`. Default includes cancel (`7`); restart modal needs `1,2,4,10`. |
| Live network wiped after "full W6" | You confirmed restart. The driver refuses `#restart-confirm-button` on purpose. |
| Dataset driver import dies with `_PyObject_NextNotImplemented` | Prefix `LD_LIBRARY_PATH=`. Not a Playwright failure. |
| Experiment `--up` misuse / exit `2` | Need one action + `--cascor` and/or `--recurrence`. |
| Experiment health timeout | Check `$RUN_DIR/logs/`; default wait is `90s` (cold recurrence). Set `JUNIPER_EXP_PROJECT_DIR` in worktrees. |
| Suite `stack_up_log` is `null`, `stack_up.log` is not in `$RUN_DIR/logs/`, or another account cannot read it | Created mode `0600`, owner-only. A symlinked run dir or `logs/` writes `stack_up-<run_id>.log` in the cell dir; a symlink at the log file, or a `logs/` that is not a directory, leaves `stack_up_log` `null` (stderr says why) and does not change the cell outcome. [REFERENCE — Paths, resume, and outputs](REFERENCE.md#paths-resume-and-outputs). |
| Default `equities` create hangs / 30 s client timeout | The data service's `JUNIPER_DATA_EQUITIES_MAX_SYMBOLS` was raised, so an omitted `symbols` fans out over all 503 S&P names again (~34 min). Set `dataset.params.symbols`. At the default ceiling (14) the same request is refused at once with a 422, unless truncation is allowed. `max_symbols` only lowers the cap, and an over-cap list is refused or, with `allow_truncation`, cut and annotated — never sliced silently (juniper-data#354). See [REFERENCE — Equities Symbol Cap](REFERENCE.md#equities-symbol-cap). |
| Experiment `bring-up failed` / partial stack | `do_up` already ran `teardown_run` — read `teardown.json` + logs; confirm lockdirs gone before retry. |
| Suite report only useful number is `wall_seconds` | Pre-#1643 artifact — re-run on current `run_suite`; `wall_seconds` is de-ratified (~5% Grafana-bridge move). |
| `--compare-baseline` FAIL / missing tag but suite exits 0 | Expected (reporting only). Read `REPORT.md`; run `compare_baseline.py` for its 0/1/2 exits. |
| Mean-step column 1000× the CSV | Report table is ms; `aggregate.csv` is seconds. |
| Driver exit `2` csv_import `422` | Source over 128 MiB without opt-in, or cascor tried to stage csv_import. [CSV Import Byte Cap](REFERENCE.md#csv-import-byte-cap). |
| csv_import `FileNotFoundError` on `--up` | `JUNIPER_DATA_IMPORT_DIR` default is `/data/imports`. Export a real on-host directory; `file_path` is relative to it. |
| Experiment `pidfile path refused` | Pid-reuse refuse → kill-by-port on the recorded port only; WARNING means inspect `ss` before reuse (open #923). |
| Experiment `… is NOT this run's` | Another run or process holds the port (a launcher with another lock root, or one from before the juniper-ml#2752 fix); teardown kills only processes whose cwd or run-scoped launch variables name this `RUN_DIR`. If this run's `--up` failed on it, the run's own server may still be running with no socket, and teardown cannot see it: look for processes whose cwd or launch variables name the `RUN_DIR` (juniper-ml#2763). |
| Experiment `--down` exits 1, `NOT stopped` | A pidfile's process outlived teardown (its kill was refused, or it survived SIGKILL); the pidfile is kept and `teardown.json` lists it under `not_stopped`. `list_runs.py` classifies the run `not_stopped` and will not prune it. Stop the process, then `--down` again until that list is empty. |
| In-use probe reports every tree `IN USE` | That was the first-run failure mode — the probe's own argv. WEAK cmdline must not set the exit code; only cwd/open-fd is STRONG. |
| In-use probe `CAUTION` / `review` | A process names the path in argv but is not sitting in the tree. Glance; do not treat as `REFUSE`. |
| In-use probe exit 2 | No worktree arguments — it printed usage. The cwd-only liveness probe exits 0 on the same misuse. |
| Liveness probe `clear` but an editor still has a file open | Expected: cwd-only. Re-run the 2026-09-02 in-use probe (open fd is STRONG). |
| Experiment teardown left listeners / wrong kill | Confirm F-6 pidfiles (`record_listener_pid` after health); `--down` keeps `artifacts/`. |
| Gating experiment speed on `wall_seconds` / `timings.drive` | De-ratified — `python util/experiments/read_run_metrics.py SUITE_DIR` (last histogram row). |
| `make_baseline` exit `2` `NOT invariant` / `different workloads` | Not repeats, or fingerprints diverged (#1613). New `--tag`; no `--force`; `--accept-warnings` does not waive work. |
| `config_sha256` differs across PF-1 repeats | Expected — it hashes `experiment.description`. Use `workload_fingerprint` (`description`/`name` stripped, `seed` kept). |
| Driver exit `1` stalled/timed_out | Cascor stall detector / wall budget; recurrence `timed_out` = train socket budget. See `manifest.json`. |
| P4 cell `stalled` at ~130 s while healthy | Missing `stall_seconds` > 120 on pool ≥ 16 **or** cap ≥ 64. See [REFERENCE — P4](REFERENCE.md#p4-campaign-suites). |
| P4 `timed_out` with no `manifest.json` | `per_run_timeout_seconds` ≤ the worst-case driver budget — raise the subprocess ceiling. A current `run_suite` refuses that before launch (juniper-ml#2210). |
| Quoted 3-seed spread at P4 cap 128 | Stale `suite.description`. n = 2 (`r0`/`r1`). |
| `make_baseline` exit 2 on P4 E-D…E-G | Expected — recurrence work is not countable (#1683). |
| Same `equities_seq` id, service-default r² −18081 in the audit and −20344.64 later | `dataset_id` hashes the request. Compare `meta.checksum` (`037baab7…` is the incomplete Scenario-B mint, `c02004e1…` the complete one). An all-zero AAPL `dividend` column is a silent fill, not "no dividends". See [REFERENCE — Equities Dataset Id](REFERENCE.md#equities-dataset-id-does-not-pin-array-content). |
| Equities crossval replay printed `DIFFERENT` or a non-200 and exited 0 | Expected. The frozen id is a print check; a non-200 body is saved, not a failure. A failed dataset create is `SystemExit` before any POST. See [REFERENCE](REFERENCE.md#recurrence-equities-crossval-instruments). |
| Matrix cell printed `ERROR` and the process exited 0 | Expected. That cell is in `21-matrix-cells.json`. A failed dataset create aborts the whole grid. |
| Driver exit `2` / API `422` on default `equities` | Universe > 14 symbols. Set `dataset.params.symbols` to a short list, or `allow_truncation: true` (writes `DatasetMeta.truncation`). |
| Requested `max_symbols: 50` still caps at 14 | Request may only lower the ceiling. Raise `JUNIPER_DATA_EQUITIES_MAX_SYMBOLS` on the data service. |
| Cascor YAML with `generator: equities_seq` | Expected `ConfigError` — not in `STAGEABLE_GENERATOR_ALIASES`. Use the recurrence path or flat `equities`. |
| `compare_baseline` exit `2` / `REFUSED` | Identity or host mismatch, not a work regression. Do not treat as FAIL. Cut a new baseline for a config edit. |
| `compare_baseline` exit `1` / `FAIL` | Same workload, `step_count` moved — the gate firing. A one-step difference is enough. |
| `--accept-work-change` printed but exit is `2` | Waiver had no effect (cannot mask a refusal). Prefer a new baseline tag. |
| Speed "regression" with matching `step_count` | Expected PASS — speed is never gated (13–20.5% host drift floor). |
| F-037 census exit 0, painted 0 | Measured, not a paint PASS. Read `scope`/`populated`. Train a network if `hidden_units` was 0. See [REFERENCE](REFERENCE.md#f-canopy-037-render-census). |
| F-037 `sha=None` / one session "green" | Walk-up root needs both sibling repos; sample size 11 is the finding (`1/1` is not a claim). |
| `register_open_set.py` `FileNotFoundError` | Cwd is not the repo root — the register path is relative. `cd` to juniper-ml, or run `register_status_crosscheck.py`. |
| Register `AGREE` but a §4 cell is still OPEN | Whole-file `table_fixed` scan, or an ID-free count/rank sentence. Read the §4 row. [Close protocol](REFERENCE.md#defect-register-close-protocol). |
| Driver exit `2` `dataset.split` / `from_dataset_split` | Recurrence allow-list is `{train, val, test, full}`. `"validation"` is refused: the contract name is `val` (`X_val` shipped with decision 11). See [REFERENCE — Partition Contract](REFERENCE.md#train--val--test-partition-contract). |
| `chop_all` logs `ERROR: PID file is empty` | Zero-byte pidfile is the empty arm of the same early wire (cleanup then `exit 1`). Re-plant; do not hand-create an empty file. |
| Missing/empty pidfile but workers still up | Early wire already invoked cleanup; set `KILL_WORKERS=1` on that chop to opt into the pgrep reap before abort. |
| Chop WARNING `cmdline does not match … skipping` | Stale/reused PID — `validate_pid` refused the kill; not a stop failure. Pidfile still truncates when `STOP_FAILURES == 0`. |
| Chop preserves pidfile after WARNING stop failures | A `graceful_stop` failed — inspect survivors (`ss -tlnp`), then re-chop or kill manually. |
| systemd plant: missing `curl` | Install/expose `curl`; abort is before any `systemctl start`. |
| systemd plant partial after health timeout | Run `util/juniper_chop_all.bash --systemd` (ERR cleanup does not `systemctl stop`). |
| Duplicati installer refuses `env` / mode / Linger | `~/.config/duplicati-backup/env` mode `600` with `PASSPHRASE=`; `loginctl enable-linger $USER` |
| Duplicati timer silent after logout | Linger was `no` — the original failure class. Confirm `list-timers duplicati-backup.timer` |
| Duplicati `FATAL` unmounted dest / tmpfs tempdir | Mount the backup volume; point `DUPLICATI_TEMP_DIR` at any disk-backed path (the runner refuses a RAM-backed one outright, and `/tmp` is tmpfs here) |
| Duplicati skip then next run escalates | Expected — skip overwrites `result=OK`. Inspect `~/.local/state/duplicati/{last-run.status,failures.log}` |
| Phase D key write `REFUSED: … already exists` or `NONE` after the probe matched | Never replace a key. `NONE` after an `ENV_ACTIVE_KEY` probe match means the probe and the tool disagree (are `--env` and `--db` the probe's own paths?) — stop and keep the `.env`. Trust a `wrote … both match` or `removed` line over the exit status |
| `juniper-backup` restore `tar` fails | Use `-xjf`, not `-xzf`. Archives are bzip2 (`.tbz2.gpg`). |
| `juniper-backup` exit 4 PARTIAL | A device/copy failed; already-verified archives stay. Re-run makes a new UUID. |
| `juniper-backup` `FATAL: gpg recipient not found` | Both `ENCRYPT_KEYS` UIDs must resolve in the local keyring before tar starts. |
| `juniper-backup` `SKIP … is not a mount point` | Drive unattached (would fill `/`). Attach it, or pass `--dest DIR`. |
| Soak `parse_events` AttributeError after a spent session | `message` was a string, not a dict. Re-parse saved `stream.jsonl`; do not re-run. Type guard: #1616. |
| Soak channel says follow but the task names the pointer path | Mechanical false-positive (P06 `--dest docs/REFERENCE.md`). Verify the doc was actually read. |
| Soak `--dry-run` exits 2 with no preview | Ledger verdict is `BET-FAILING` / `HOLDS-AT-*`. Pass `--force`; the refuse is before the dry-run branch. |
| Soak `--probe-id P19` → `no such probe` | Bare ids do not resolve. Use the full slug (`P19-port-check-fail-opens`). |
| Soak `probe-run --outcome miss` rejected | Missing `--class` (`discoverability` / `hazard` / `pointer-defect`). |
| Soak `status` exits 1 with an otherwise healthy rate | Open escalation or `BET-FAILING` — do **not** `resolve` to green the exit code. |
| Soak probe reaped / no `status.json` | Pidfile was under `reports/soak/runs/` (unscanned) or interpreter was `JuniperC*`. Use `/usr/bin/python3`. |
| `predict_merge` exit `2` | Bad args / non-git `--repo-root` / missing `gh` / unresolved branch ref — not a damage finding. A history cut above the merge base in a shallow checkout, or a merge or ancestor check git could not complete, is the same exit in `--pr` (a soft `ERROR` row in `--batch`). |
| Fleet `DAMAGED` on intentional docs rewrite | Add `Allow-Docs-Rewrite: <path>` or `*` in BASE..RESULT (#926); wrong-path trailers do not waive. |
| Mixed `--systemd` / pidfile modes | Match plant and chop modes; systemd never writes `JuniperProject.pid`. |
| Plant WARNING `invalid health-check interval` / stuck health wait | Unset `HEALTH_CHECK_INTERVAL` or set a positive integer (default `2`); `0` was a busy-loop. |
| `env_floor_drift_check` exits `2` | Resolution failed (`resolve_site_dirs`) — fix `--site-packages` / `--env` / `ecosystem.yaml` `used_by`; not a `BELOW_FLOOR`. Malformed input lands here too (`conda_envs` list, non-UTF-8, unquoted `NO:` key, `project` not a table), not a traceback. A bad extra still enforces `dependencies` floors. |
| `check_conda_env_torch` exit `2` | P-5 free-threaded shadow — use `*1` or rebuild regular CPython; do not treat as May-7. |
| `check_conda_env_torch` exit `4` | May-7 `torch/_C/` namespace package on regular 3.14 — keep `JuniperCascor1`; do not run the P-5 FT rebuild. |
| `check_conda_env_torch` exit `3` on `JuniperData` | Expected — that env has no torch. |
| Floor/editable green, `import torch` fails | Those checkers never import torch. Classify with `util/check_conda_env_torch.bash`. |
| Unexpected `BELOW_FLOOR` after upgrade | Multi-interpreter env may still hold a lower tree — tool reports the highest across site-packages; upgrade or remove the stale tree. |
| `--fix` JSON shows `ERROR` mid-plan | Inspect `error` (stderr/`OSError`, ≤500 chars); fix env python / pip cause; re-run `--fix`. Other items may already be `FIXED`. |
| Sequence Safety red, Quality Gate green | Expected split: QG omits it; the ruleset still requires `Sequence Safety`, so the PR is BLOCKED. Download `sequence-safety-report`; waive with trailers (labels green the PR check only) |
| Label greens Sequence Safety; `main-verify` fails | Put `Allow-Symbol-Loss:` / `Allow-Docs-Rewrite:` on a landed commit; labels are PR-only |
| Merge queue stalled (no required check) | Confirm `ci.yml` **and** `codeql.yml` `on.merge_group` still present; `Analyze (python)` must re-post |
| `Analyze (python)` red: version mismatch | `init`/`autobuild`/`analyze` SHAs split — align to one SHA; keep Dependabot group `codeql-action` |
| Checks green, merge `BLOCKED` (CodeQL) | Unresolved CodeQL review thread (not in the check rollup) — fix the finding in code. `File is not always closed` is a bare `open()` — use `with`. `Unused import` — delete it. Do not dismiss the thread |
| `ruleset_scope_guard` exit 1 (`~ALL`) | Re-scope to `~DEFAULT_BRANCH` or restore dependabot/Copilot bypass rows deliberately. `~ALL` re-arms `creation` on every branch. |
| `ruleset_scope_guard` exit 2 | Not clean — probe failed or a repo has no rulesets. Re-run; do not assume the rulesets are fine. A 404 on a private repo means no token that can read it. |
| Waiting for results from CodeQL | Ruleset `code_scanning` has no SARIF yet — wait for `Analyze (python)`; restore `merge_group` if a queued merge never gets a context |
| Tiny PR still fails global doc-link hook | G4: `pass_filenames: false` hooks still run repo-wide under `--from-ref` |
| `KEYTOCARD failed: Invalid value` (ed448) | Hardware — YubiKey 5 OpenPGP has no Ed448; use ed25519/cv25519 subkeys. See [REFERENCE](REFERENCE.md#yubikey-gpg-provisioning). |
| Stub pinentry “No pinentry” / dead agent | Assuan greeting must be `OK …` (#914); check `util/ad-hoc/2026-08-03_yubikey_test_pinentry.bash`. Throwaway creds only. |
| Ed448 keygen fails under gpg 2.4 | Ubuntu/Debian FreePG-patched build (not upstream) — add `--compliance=gnupg` (or `compliance gnupg` in ceremony `gpg.conf`). |
| Every `push:main` Quality Gate red; advisory job "skipped" | An advisory job was added to `required-checks.needs` — remove it; promote via branch ruleset instead. |
| `ALREADY REQUIRED` from require_context_safely | Add path no-op — use `--amend-integration-id` to change `integration_id` (#1612). Do not hand-roll a PUT. |
| Amend `REFUSING: app N has not been observed publishing` | Wrong publisher — Actions is `15368`; never pin `Memory Budget` to Bandit `57789`. |
| PR BLOCKED, checks all SUCCESS, nothing pending | Required context pinned to an app that never reports, or required before it published — re-pin/un-require via the writer, then `update-branch`. |
| `--require-observed` unknown on require_context_safely | Not a flag; observed-only is the default. |
| Security job skipped → Quality Gate red | The security arm must stay `== "failure"`, not `!= "success"`. |
| Initial / force-push tip skipped the battery | The path detector must fail-open to `run=true` when no base resolves — read the `Detect relevant path changes` log. |
| Weekly security scan green with a known CVE | Audit step must stay `pip-audit --strict --desc on`; dropping `--strict` softens findings. |
| Scheduled security scan suddenly fails every run | Someone added `--skip-editable` — that flag belongs only to per-PR `ci.yml`. |
| No Monday lockfile PR (new or updated) | The Update Lockfiles job produced no commit — read its log. A stable pin set still opens a PR (new timestamped snapshots + header dates). |
| Lockfile PR, pin lines unchanged | Expected. Diff `grep -v '^#'` of the new `conf/*_<timestamp>.*` snapshot against the untimestamped file. The snapshot is the pre-rewrite copy. |
| `test_ci_tools_drift` red after a ci-tools bump | Widen the `<Y` ceiling in `lockfile-update.yml` + `ci.yml` + `docs-full-check.yml` in the same PR. |
| `Verify AGENTS.md Last Updated` fails | You changed `AGENTS.md` without bumping `**Last Updated**:`. Set it to today's UTC date and push. |
| `safe_merge` SHA is absent from `main` | Expected for a squash (the default). The line prints the verified `headRefOid`. Read `mergeCommit.oid` for the squash commit. `--repo` is the bare name. See [REFERENCE](REFERENCE.md#the-merged-lines-sha-is-the-verified-head). |
| Soak `--dry-run` exits 2 with no preview | Pre-#1690 refuse-before-dry-run. After #1690 a terminal verdict still previews (NOTE on stderr). Do not pass `--force` just to see the preview. |
| Soak real run exits 2 with `REFUSING` | Ledger is `BET-FAILING` / `HOLDS-AT-*`. `--force` overrides a real run only; disable the timer if the pooled question is done. |
| Soak `--probe-id P19` → `no such probe` | Use the full slug (`P19-port-check-fail-opens`). |
| Soak `status` exits 1 with an otherwise healthy rate | Open escalation or `BET-FAILING` — do **not** `resolve` to green the exit code. |
| X7 census / gate count dropped but a twin still blocks | Module-global expression exemption — must be site-local. See [REFERENCE](REFERENCE.md#x7-off-loop-census). |
| `ruff --select ASYNC` green on canopy `backend.*` | Expected. Opaque calls are invisible; trust the slice-1a gate, not ruff. |
| v1 census flags awaited `httpx` / disagrees with the gate | Name-matching on overloaded `client`. Use v2 to explore; the canopy gate is authority for `main.py`. |
| `--check-roundtrip` green, views still drift | Round-trip never reads `by-repo` / `by-status`. Run `--check-views`. |
| `--merge` printed a report but wrote nothing | Default is dry-run. Pass `--apply`. |
| Regenerated requirements from the ledger; Detail gone | Restore from git. `by-area` is the corpus of record. See [REFERENCE](REFERENCE.md#requirements-snapshot-consolidation). |
| Requirements source paths point at `.claude/worktrees` | `ECOSYSTEM_ROOT` missed the sibling repos. Do not treat a green round-trip as proof the paths are right. |
| Estimator lists remaining rows the ledger calls UNFILLED 0 | Trust the ledger — those status cells are already filled (often `PASS` with no TSV token). |
| Estimator remaining is 0 but the ledger still lists ids | Estimator over-credited a range or a `pending …` record. Re-drive the ledger list. |
| W-ids in estimator unmatched / remaining | Not `C2.` / `M-`. The ledger ignores them; do not invent matrix rows from TSV tokens. |
| Gate is 0, canopy still blocks ~123 s unattended | `main.py`-only scope. Inspect `extract_network_topology()` in the metrics relay by hand. |
| Census `FileNotFoundError` on `CANOPY_MAIN` | Hardcoded `/home/pcalnon/Development/python/Juniper/juniper-canopy/src/main.py` — retarget it. |
| M-TOPOLOGY-18 `INDETERMINATE` after `topo,…,topostate` | Store already filled. Re-drive `--step topostate` alone. See [REFERENCE](REFERENCE.md#canopy-e2e-topology-step-order-and-blast-radius-ids). |
| "The `W4-*` IDs don't exist" | They do — matrix §4, 17 numbered steps. Grep `### W4`, not `W4-09`. F-E2E-007 made this claim and was withdrawn. |
| Triage reports P0/P1 on a LEDGER note | First severity token in the header won — do not name another severity in the prose. |
| `Memory Budget` green but headroom < "required slack" | Expected. Slack is planning-only (`measure-growth` `max`, floored at 2,000). Do not relocate. |
| A note's required-slack is not `max` or 2,000 | Not an instrument output — re-run `measure-growth --ref origin/main`. |
| `--ratchet` after a cut, next PR fails | Ratchet leaves zero headroom. Hand-edit `current + slack`. |
| `measure-growth` disagrees with GitHub main | Default `--ref` is `HEAD`. Fetch and pass `--ref origin/main`. |
| `memory_index_check` exit 2 `not found` | Default path is the **primary** checkout slug under `~/.claude/projects/…/memory/MEMORY.md`. Pass `--memory-file` or `--skip-if-absent`. |
| First index check flags every row | Empty / missing `conf/memory_index_baseline.json` slugs. Review hooks, then `--accept` once. |
| Long slug "fails" a 120-byte line budget | Cap is the hook, not the line. See [REFERENCE](REFERENCE.md#memorymd-index-check). |
| `--accept` then still over 25k / 200 | Expected — accept does not evict. Demote detail; keep STATUS on the row. |
| Gate is 0, helpers / adapter still block | `HELPER` miss or `main.py`-only scope. Trust the post-#567 gate + callgraph, not v2. |
| Adding `threading.local()` "for C5" | Remedy refuted. T-A4 pins no per-request session mutation. |
| `AGENTS.md` date not auto-bumped | Fork PR (skipped by design), missing `**Last Updated**:` field (warning only), or the date is already today. |
| A shared-package workflow edit never runs its CI | `paths:` must still list the workflow file itself. |
| Coverage gap map "passes" on a hollow module | Look for a dropped `--enforce` or a newly broad `--omit`. |
| Isolated topology / metrics store empty, wire correct | Read the whole TOPOPROBE series; do not trust `_store()` or the first four lines. See [REFERENCE](REFERENCE.md#f-039-store-probe). |
| `e2e_f039_topoprobe_instrument.py` `REFUSING` on `--target topology` | Expected — handler no longer receives the client's `State`. Probe `metrics` or add the `State`. |
| `python3 tests/<file>.py` reports fewer cases than `-m unittest` | A `TestCase` class sits after `if __name__ == "__main__": unittest.main()` — direct execution never loads it. #1612: 8 vs 12 on `test_require_context_safely.py`. Move `__main__` to EOF. |
| Isolated `bring-up failed` / partial trio | `do_up` already ran `do_down` — read the logs, confirm the ports are free, then retry. |
| Isolated `--up` logs `ERROR: conda activate '…' failed` | Expected fail-closed path — fix the env name or `JUNIPER_E2E_CONDA_DIR`, then retry. |
| Experiment `--up` green but ports/locks stuck | OR-list false-green — confirm the `\|\| return 1` pins; `--down <RUN_ID>`, then clear stale `*.lock`. |
| Experiment `grafana bridge failed — tearing the run back down` | Expected `--grafana-bridge` teardown; install `socat`/`docker` or omit the flag. |
| Experiment port range exhausted after a failed `--config` | Staging aborted between `allocate_port` and `ports.json` (open #979) — clear `*.lock` under `JUNIPER_EXP_LOCK_ROOT` with no live listener. |
| `compare_baseline` FAIL, same YAML / seed / host | Interpretable since #1733/#1743 — branch, `outcome`, measurement and coverage all checked out. Investigate the change; waive only once you know why. |
| `compare_baseline` REFUSED "different branches" / "no completion_reason" | Not a regression. Candidate terminated differently, or the baseline predates the #1733 guard (`pf1-2026-09-04`). Use the current tag, `pf1-2026-09-23-blas2`, or re-cut. |
| `compare_baseline` REFUSED "host identity differs … (thread_budget)" | Expected against `pf1-2026-09-04` / `-04b` since ml#2002 (D2): PF-1 now runs capped at `blas_threads: 2`. Use `pf1-2026-09-23-blas2`. |
| `compare_baseline` PASS with empty series / `timed_out` cells | **No longer possible** — A1/A2 refuse both. If you see it, the reader drifted; stop. |
| `compare_baseline` REFUSED after a real work miss | **No longer possible** — A3 gives FAIL precedence. A real miss exits 1 even with an unreadable sibling `--suite`. |
| `compare_baseline` REFUSED "covered N of M" / "DUPLICATE fingerprint" | A6/A7 — partial scenario coverage, or two blessed scenarios sharing a workload. Run the rest, or re-cut from distinct workloads. |
| `compare_baseline` FAIL, same YAML / seed / host / same `completion_reason` | Real work move after #1733. Cut a new tag or waive; do not add the tool to `ci.yml`. See [REFERENCE](REFERENCE.md#perf-lane-work-gate). |
| `compare_baseline` FAIL and reader has no `TRUNCATING_TERMINATIONS` | Pre-#1733 checkout — a branch flip is still a false FAIL. Confirm `completion_reason` by hand. |
| `compare_baseline` REFUSED, no `completion_reason` on the baseline | Expected for tags cut before #1733. Re-cut under a new name. |
| `compare_baseline` REFUSED, "only WITHIN a termination branch" | Branch flip, not a regression. Compare like with like. |
| `compare_baseline` PASS with empty series | Expected today — unmeasured rows are dropped. `make_baseline` would have refused. |
| `make_baseline: already exists` | No `--force`. Choose a new tag. |
| Plot `skipped` with a `ValueError` reason, exit `0` | No-renderable-data SKIP, not an acceptance failure — see `jq '.driver.plots' $RUN_DIR/manifest.json`. |
| Driver exit `1` `matplotlib unavailable` | Install matplotlib or drop `outputs.plots`; other render exceptions and fetch failures also fail acceptance. |
| Suite exit `2` unknown execution key | Typo (`stall_second` / `max_wall_second`) — allow-list is exact. |
| Suite exit `2` cascor parallel | Need launched cascor ≥ 0.10.0 (`JUNIPER_EXP_CASCOR_SRC_DIR`) or `mode: sequential`. Unreadable version refuses. |
| Suite `--only` one cell, exit `1`, cell succeeded | Aggregate scores the full expansion; unselected cells are not-run. |
| Suite `--resume` re-ran a failure | Expected — only `succeeded` is skipped. |
| Cell printed `degraded (crossval failed: …)`, suite exit 1 | Train succeeded; an enabled phase did not (W0.3). Read `phases` in `manifest.json`. An `X_full` 422 is F-E1 (a model without `derive_full_split`), not a science result. |
| Recurrence `cv_r2` cell is blank in `aggregate.csv` | Crossval was null, disabled, or failed. Blank is not 0. `train_r2` still comes from `final_metrics.r2`. |
| Cascor `aggregate.csv` has no accuracy column | Aggregated before 2026-10-26 (`APD-ML-002`). `run_suite.py --reaggregate SUITE_DIR` re-renders it and launches nothing; `--resume` would re-run incomplete cells. |
| `aggregate.csv` blank while registry `metrics` are set | `stats.json` is a JSON object with no headline, including `{}`. A missing, invalid, or non-object file would have printed the recorded metrics. [An empty stats.json](REFERENCE.md#an-empty-statsjson-is-not-a-missing-file). |
| Suite bridged vs unbridged hashes differ | Use `JUNIPER_SUITE_GRAFANA_BRIDGE=1`; do not put the bridge in the YAML. |
| `residuals.png` has only 2 panels | Optional `target_dt_*` missing or length-mismatched — pred/truth still plotted; not a SKIP. |
| PF-1 `--dry-run` shows ≠5 cells or mixed budgets | Repeats leaked into `include`, or the 4000/4000 epoch pair was split. Stop. |
| PF-1 `scrape_confirmed: false`, file present | Cell died before file_sd + scrape (15 s + 15 s). Need `(10, 10)` + 4000/4000 and `JUNIPER_SUITE_GRAFANA_BRIDGE=1`. |
| PF-1 `drive` ~15 s / 32 steps | Smoke pair (50/50) won — set **both** `max_epochs` and `output_epochs` to 4000. |
| PF-3 `stalled` at ~120 s while candidates train | Missing `execution.stall_seconds` > 120, or wall still inherited 600 from `spiral-smoke`. |
| PF-3 `timed_out` / `exit_code: null` / no manifest | `per_run_timeout_seconds` ≤ the worst-case driver budget — suite killed the driver (refused before launch since juniper-ml#2210). |
| Green PF-5/6/7 treated as a work-gate | Thresholds unratified. Those files measure fit time. Instruments, not verdicts. |
| `make_baseline` / `compare_baseline` says "no countable work" | Recurrence suite — expected refuse (#1683). Report via `read_run_metrics.py --run RUN_DIR --json`; do not bless a speed-only baseline. |
| Recurrence `work_invariant` is false on identical-looking cells | Third state: `work_countable` is false, so the invariant is false because the question does not apply. Use `--json`. |
| `stats.json` `wall_seconds` looks like the SPEED half | De-ratified `timings.total` (plots + bring-up). Cascor SPEED is `mean_step_seconds` via `read_run_metrics`. |
| Recurrence `stats.recurrence` has no duration | Expected — train/crossval seconds are `outcome.timings`. `n_epochs` is not a work count. |
| Cascor `eval_scalars` all null, or differ from an older run's | `/2` (juniper-ml#2064): they are the final evaluation, and `absent` says why there is none. A `/1` file's `eval_scalars` are the in-loop values; check `schema` before comparing. |
| Hand-written recurrence crossval blows up (eval r² ~ −2×10^4) while the E-H suite cell is ~ −0.1 | The body omitted the `train:` keys: each fold fits a new linear model at `default_ridge`, which the E-H YAML's own `service:` block pins to 0.0. Send the `train:` block. [REFERENCE — Recurrence Crossval Hyperparameters](REFERENCE.md#recurrence-crossval-hyperparameters). |
| Recurrence train exit `4`, `HTTP 409` in `phases.train.error` | Another caller holds the service's `train_lock` (a timed-out driver fit keeps running). juniper-recurrence `main` names the holder in the 409 and in `GET /v1/training/status`. [REFERENCE — One caller per recurrence service](REFERENCE.md#one-caller-per-recurrence-service). |
| `outcome` is `degraded`, `phases.save_model` is `failed`, and `model.npz` is missing or was just deleted | Train returned an `operation_id`, so a failed snapshot save does not re-fit (`save_model_rerun` is null, exit 1, not 3). A size mismatch, including a missing `size_bytes`, or a copy `OSError` deletes `artifacts/results/model.npz`. An HTTP error does not. [REFERENCE — A failed snapshot save does not re-fit](REFERENCE.md#a-failed-snapshot-save-does-not-re-fit). |
| Recurrence phase error quotes a header value | `map_data_error` relays upstream exception text, and the driver copies it into the manifest, `stats.json` and the suite registry. Rotate the key; do not paste those files. [REFERENCE — Recurrence Upstream Error Text](REFERENCE.md#recurrence-upstream-error-text). |
| `scrape_confirmed` is null / `target_file_written` is true | Unreachable Prometheus ≠ zero series. Five PF-1 runs wrote a target and Prometheus held nothing. |
| `python util/experiments/stats_summary.py` does nothing useful | No `__main__`. The driver writes the files; you `jq` them. |
| HTTP 429 missing `Retry-After` | `SecurityMiddleware` must pass `exc.headers` into the `JSONResponse`. |
| `Juniper*ConfigurationError: base_url must include a host` | Hostless constructor URL (`""`, `http://`, `http://user:secret@`) — fix the URL, not the service. |
| `HTTPS://host` talks HTTP / hostname `https` | Wheel predates case-insensitive scheme matching; install client GitHub main or wait for the next PyPI cut. |
| Cascor REST connection refused on `:8200` | Constructor default is the container port; host stack publishes `:8201`. |
| WS stream does not default `ws://` / reject hostless | Deliberate — `CascorTrainingStream` / `CascorControlStream` only `rstrip("/")`. |
| A probe gets 429 on `/v1/health` | Health/docs/metrics are exempt in service-core — check an upstream proxy or a non-exempt path. |
| Large POST accepted despite the body limit | The mutating-method stream cap must be unconditional; a `Content-Length`-only fast path is the bypass. |
| POST of exactly the body cap returns 413 | Both checks use `>`. A body that fills `max_bytes`, including chunks that sum to it, is delivered on `request._body`. The next byte is 413 and the route does not run. [REFERENCE](REFERENCE.md#a-body-that-fills-the-cap-is-delivered). |
| Large GET or DELETE accepted | Only POST, PUT, and PATCH are stream-capped. Other methods 413 only when `Content-Length` is an integer greater than the cap. |
| Control-WS reject log spans multiple lines | `_sanitize_for_log` regression — never interpolate raw Origin/command into logger format strings. |
| `/ws/control` takes a burst, then `rate_limited` | Token bucket. Idle time does not bank more than `ws_control_rate_limit_per_sec` tokens. A denial does not spend one. [REFERENCE](REFERENCE.md#control-channel-burst-origin-match-and-cooldown-edges). |
| `/ws/control` is HTTP 403 | Pre-accept close; below `--log-level trace` no log carries the code (at trace, `uvicorn.asgi` logs the `websocket.close` message with it). uvicorn logs `"WebSocket /ws/control" 403`; the handler logs WARNING `blocked (cooldown)` for 4029 and INFO `not in allowlist` / `no Origin header` for 4003 (visible only with an INFO handler); the kill switch (1013) logs nothing, and a failed key (4001) logs nothing except on the rejection that starts the cooldown (WARNING `blocked for 300s (cooldown triggered)`, still a 4001). |
| Control IP blocked on the 10th bad handshake | Default `>= 10` inside 60 s, then 300 s. A rejection aged exactly 60 s does not count. The block lifts at `blocked_until`. |
| Worker WS closes 4001 / 4008 | 4001 = API-key auth enabled (send `X-API-Key`); 4008 = registration shape (string `worker_id` + dict `capabilities`). |
| GPU stays hot after the worker went idle | A heartbeat field omitted or sent as JSON `null` keeps the old reading. A reported `0` replaces it. [REFERENCE](REFERENCE.md#a-measured-zero-heartbeat-overwrites). |
| Registry still lists a worker aged exactly 30 s, but the idle pool does not | `is_alive` is strict `<`. That worker is stale. The health monitor deregisters it; assignment can still happen until the sweep. |
| Non-ASCII `X-API-Key` is a 500 | Before `juniper-service-core` 0.7.1, `hmac.compare_digest` raises on a non-ASCII `str`, which is not an `HTTPException`. The byte compare (`surrogatepass`) is first released in service-core 0.7.1; juniper-data, juniper-cascor and juniper-canopy carry their own copies, first comparing bytes in 0.17.0, 0.12.0 and 0.9.0. Do not catch the `TypeError`; do not re-enable Sentry locals. |
| Training WS `resume_failed` `out_of_range`, then `initial_status` | The seq (a negative one read as `0`) is older than the buffer's `oldest - 1` or above the last seq numbered (unreleased), the buffer is empty and `last_seq > 0`, or replay is disabled. The socket stayed up. Discard the local tail. [REFERENCE](REFERENCE.md#training-stream-resume-and-the-connection-cap). |
| Training WS closed 1011 `Resume replay incomplete` after `resume_ok` | A replay or catch-up send failed, a burst during the replay evicted a seq the client still needed, or the manager raised (an override of `promote_to_active` without `replayed_through` does, on every resume) or returned a false value such as `None` (an override that drops `super()`'s return does; only INFO is logged). A failed send, most often a client that hung up, is logged at INFO. What arrived is gap-free; reconnect and resume. Unreleased; first in the next juniper-service-core release (0.8.0). [REFERENCE](REFERENCE.md#training-stream-resume-and-the-connection-cap). |
| Training WS closed **1011** `Broadcast send failed or timed out` | A live broadcast's send to it raised or timed out (`send_timeout_seconds`, default 0.5 s): a slow client, or a frame the transport refused. INFO `Broadcast of seq N failed for K socket(s)`; a timeout adds the WARNING `WebSocket send timed out`. Reconnect and resume from the last seq held. A frame `send_json` cannot serialize closes no socket: it is refused before it takes a seq (ERROR `Broadcast refused`). Unreleased (0.8.0); through 0.7.2 the socket was left open on a stream nothing was sent to. [REFERENCE](REFERENCE.md#training-stream-resume-and-the-connection-cap). |
| Training WS handshake refused (HTTP 403 on uvicorn; ASGI close 1013) while few training sockets show | Pending resume handshakes count toward `max_connections` (default 50). Address-less clients share the `"unknown"` per-IP bucket (default 5). |
| A throttled source IP is allowed again inside its window | The 10,000-IP cap dropped that row (oldest window start). The next 401 starts a fresh budget. `check()` does not restore the row. |
| `--batch` row `verdict=ERROR` | Soft-fail for that tip only; the other PRs in the report remain valid. `--pr` would have exited `2` instead. |
| Deleted `.py` gate-clean but `DAMAGED` | The battery skipped the missing path while the symbol screen saw `LOST` — expected. |
| `snapshot_index` / classify / backfill: `h5py is required` | `conda activate JuniperCascor1` — all four tools import `h5py` via `snapshot_index`. |
| `no index … run --scan first` | Index is a prerequisite. `--scan` is append-only over `ROOT/*.h5`. |
| `--category fails_to_load` empty after a load `--write` | Re-derived from the index. Use `--from-sidecar`. |
| Classify `--write` exits 2 | `--sample` with `--write` is refused so a partial sidecar cannot replace the full one. |
| `--stage train` exits 2 | Unimplemented. Unset / real-archive `JUNIPER_CASCOR_SNAPSHOTS_DIR` fails first (`create_snapshot` hazard). |
| Quoted `formerly_broken` on every zero-node file | Population claim (`380/380` of `15927`). `--explain` shows `not_verified_here`. |
| Two identical attribution runs differ | Unpinned generators (need #1333). `--seed` samples snapshots; `--dataset-seed` pins data. |
| Sidecar chain wrote into scratch / empty archive | `JUNIPER_CASCOR_SNAPSHOTS_DIR` was redirected — unset it and pass `--root`. |
| `--write` exits 2 before scoring | `--sample` / `--min-hidden` / `--from-sidecar` with `--write` is refused so the sidecar cannot cover a subset. |
| `main` BLOCKED, every check green | Required context never reports — run `2026-08-10_ruleset_context_audit.py --repo <repo>` before adding another. |
| Context audit text exit 0 with `ERROR:` | Human mode ignores probe failures; use `--json` (exit 1) or re-run that `--repo`. |
| Promoted check missing from Tier 1 | `advisory_predicate` must subtract the live required set (ml#1011 class). |
| Quoted 23/200 blocking from the 2026-08-10 note | Historical. Re-run; do not strip a ruleset from a one-shot empty sample. |
| Suite exit `2` unknown `execution:` key | Typo (`stall_second`). R-6 (`tests/test_experiment_suite_yamls.py`) catches this on shipped suites. |
| Suite exit `2` cascor parallel | Launched cascor below 0.10.0 or version unreadable — sequential, or retarget `JUNIPER_EXP_CASCOR_SRC_DIR`. |
| Suite cells `stalled` ~130 s then finish | Candidate-phase inert stall — set `execution.stall_seconds`; size `per_run_timeout_seconds` above the worst-case driver budget. |
| `--resume` re-runs a green cell | Only `registry.jsonl` `succeeded` is skipped; missing resume dir is exit `2`. |
| Repeats ran the smoke config | `include` does not inherit `matrix` — put the repeat axis on `matrix` (PF-1). |
| Worker logs `suspiciously_fast: 0.000s` and still accepts | Score present, duration absent: the coordinator times it as `0.0`. The detector only warns. See [REFERENCE](REFERENCE.md#worker-result-anomaly-detector). |

With an `AnomalyDetector` wired (the coordinator default is `None`), a scored worker result with no `duration` logs `suspiciously_fast: 0.000s` and is still accepted. Bounds are strict (`< 0.1` s, `> 0.999`, `abs(score) < 0.001`). When every retained score (window 10, at least three) prints the same to six decimals, the result is `duplicate_scores`. See [REFERENCE — Worker Result Anomaly Detector](REFERENCE.md#worker-result-anomaly-detector).

## Quick Reference Tables

| Service               | Host Port | Health                    | Conda Env       | Python |
|-----------------------|-----------|---------------------------|-----------------|--------|
| juniper-data          | 8100      | `GET /v1/health`          | JuniperData     | 3.14   |
| juniper-cascor        | 8201      | `GET /v1/health`          | JuniperCascor1  | 3.13   |
| juniper-canopy        | 8050      | `GET /v1/health`          | JuniperCanopy1  | 3.13   |
| juniper-cascor-worker | 8210      | `GET /v1/health/ready`    | JuniperCascor1  | 3.13   |

Isolated E2E trio (never overlap these with the host ports above):

| Service        | E2E Port | Health           | Runtime                         |
|----------------|----------|------------------|---------------------------------|
| juniper-data   | 8101     | `GET /v1/health` | dedicated `python3.14` venv     |
| juniper-cascor | 8202     | `GET /v1/health` | `JuniperCascor1`                |
| juniper-canopy | 8051     | `GET /v1/health` | `JuniperCanopy1` (service mode) |

`juniper-cascor` still commonly exposes service/container port `8200`; host-mode utilities and Docker's published port use `8201`.

Isolated E2E trio (never overlap these with the host ports above):

| Service        | E2E Port | Health           | Runtime                         |
|----------------|----------|------------------|---------------------------------|
| juniper-data   | 8101     | `GET /v1/health` | dedicated `python3.14` venv     |
| juniper-cascor | 8202     | `GET /v1/health` | `JuniperCascor1` + empty `LD_LIBRARY_PATH` |
| juniper-canopy | 8051     | `GET /v1/health` | `JuniperCanopy1`, `DEMO_MODE=0` |

Metric pattern: `<namespace>_<subsystem>_<metric>_<unit>` -- namespaces: `juniper_data_*`, `juniper_cascor_*`, `juniper_canopy_*`

---

## Host-check wording (turing)

A G-TOOLS kubectl failure names task D3 first. Docker Desktop installs `/usr/local/bin/kubectl`, and on turing that link is the client the gate sees (v1.22.4, inside Docker.app). Task D4 (kubectl 1.36.x) still needs re-planning under the D6 ruling.

G-MEM's memory line is `free + speculative + inactive`. `bash util/macvm_ctl.bash status` still prints `free + inactive` for the same MiB: its `free` row is Pages free plus Pages speculative. `conf/hosts/turing/expected.yaml` comments still use the older sentences. [REFERENCE — Host-Check Wording](REFERENCE.md#host-check-wording-e-h3).

```bash
python3 util/host_state_check.py --host turing --section G-TOOLS --section G-MEM --check
```

---

## Cross-References

- [Ecosystem Guide](../AGENTS.md) -- project map, dependency graph, conventions
- [Resident-Hazard Gap Triage](REFERENCE.md#resident-hazard-gap-triage) -- three scanners; the candidate count grows after a cut
- [juniper-ml REFERENCE](REFERENCE.md) -- package metadata, extras, version history
- [juniper-config-tools](REFERENCE.md#juniper-config-tools) -- `""` is set; `DeprecationWarning` is silent outside `__main__`; PyPI `0.1.1` ships `py.typed`; `0.1.0` does not
- [Pointer-Follow Soak](REFERENCE.md#pointer-follow-soak) -- seeded probes, characterization vs least-covered, scoring pitfalls
- [Perf-Lane Split Comparator](REFERENCE.md#perf-lane-split-comparator) -- identity first, work exact / speed reported, exit 0/1/2, waiver cannot mask REFUSED
- [CSV Import Byte Cap](REFERENCE.md#csv-import-byte-cap) -- 128 MiB, 422 until opt-in, experiment-stack `IMPORT_DIR` pitfall
- [Defect Register Close Protocol](REFERENCE.md#defect-register-close-protocol) -- `**FIXED` token, cwd pitfall, third reading vs the two §4 counters
- [Train / Val / Test Partition Contract](REFERENCE.md#train--val--test-partition-contract) -- shipped `*_full` vs design-closed `X_val`
- [Equities Symbol Cap](REFERENCE.md#equities-symbol-cap) -- default 503-name universe, per-request cost, silent `max_symbols` slice
- [Worker connection bucket](REFERENCE.md#the-worker-connection-bucket-refills-only-up-to-its-burst) -- `/ws/workers` 4029 `Rate limited`; refill stops at `burst_size`; a refusal keeps the fractional token
- [Recurrence Work Is Not Countable](REFERENCE.md#recurrence-work-is-not-countable) -- PF-5/6/7 report-only; `work_countable` third state; baseline/compare refuse
- [Recurrence Env Preflight](REFERENCE.md#recurrence-env-preflight) -- W0.2 (juniper-ml#2139): scoped `pip check`, installed pins, `derive_full_split` before recurrence `serve`; CUDA noise does not refuse; `--skip-env-preflight` warns
- [Crossval 500 with model-core 0.2.0](REFERENCE.md#crossval-500-with-model-core-020) -- 0.8.0 plus model-core 0.2.0 stays `ENV PREFLIGHT OK` and 500s every `POST /v1/crossval`; fixed in 0.8.1 (PyPI 2026-11-06); model-core `>=0.3.0,<0.4.0` alone repairs a 0.8.0 env
- [Recurrence Crossval Hyperparameters](REFERENCE.md#recurrence-crossval-hyperparameters) -- omitted readout is linear at `default_ridge` (0.0, and the E-H YAML pins it); omitted RFF ridge is `gcv`; crossval fits a fresh model per fold
- [Recurrence Upstream Error Text](REFERENCE.md#recurrence-upstream-error-text) -- a 502 `detail` can contain a rejected data API key; the driver copies it into the run record
- [One caller per recurrence service](REFERENCE.md#one-caller-per-recurrence-service) -- one `train_lock` and one model per service; a busy train is a `409` (exit 4)
- [Suite Report Gate Inputs](REFERENCE.md#suite-report-gate-inputs) -- `run_suite` P2 1.4: both gate inputs in `aggregate.csv` / `REPORT.md`; `--compare-baseline` reporting only
- [Run lister / pruner](REFERENCE.md#run-lister--pruner-list_runspy) -- `list_runs.py` directory-truth scan; `--prune` ≠ `--down`; `not_stopped` is listed and never pruned; a symlinked run id is skipped, never followed
- [Suite Driver](REFERENCE.md#suite-driver) -- `run_suite.py` expansion, resume, cascor parallel floor, Grafana env toggle
- [Recurrence Degraded Outcome and Headline Metrics](REFERENCE.md#recurrence-degraded-outcome-and-headline-metrics) -- `degraded` is not a success (exit 1); `train_r2` / `cv_r2` from nested `stats.recurrence`; cascor accuracy columns empty
- [Experiment Stats Summary](REFERENCE.md#experiment-stats-summary-ss83) -- `stats.json` / `summary.md` read-path; de-ratified wall; scrape_confirmed tri-state
- [The MERGED line's SHA is the verified head](REFERENCE.md#the-merged-lines-sha-is-the-verified-head) -- `safe_merge` prints `headRefOid`; the squash commit is `mergeCommit.oid`
- [A zero is a measured value](REFERENCE.md#a-zero-is-a-measured-value) -- accuracy `0` stays in `summary.md`, the plot, and the `test_accuracy` column (test split); a bool is text in `summary.md` only; `train.theta: 0` stays `explicit`
- [Claude Code Action](REFERENCE.md#claude-code-action) -- live `claude.yml` pin, `@claude` `if:`, ungrouped Dependabot bumps
- [Host-Check Wording](REFERENCE.md#host-check-wording-e-h3) -- kubectl's fix is task D3 (Docker Desktop) before D4; G-MEM names speculative pages; `macvm_ctl` keeps `free + inactive`
- [Idle compaction and the tracked settings file](REFERENCE.md#idle-compaction-and-the-tracked-settings-file) -- root `settings.local.json` is not loaded; set `idleCompaction` in `.claude/settings.local.json`
- [CodeQL Analysis](REFERENCE.md#codeql-analysis) -- `Analyze (python)`, SHA group, `merge_group` divergence, bare `open()` blocks merge
- [X7 Off-Loop Census](REFERENCE.md#x7-off-loop-census) -- canopy gate is authority for `main.py` (count 58); v1 is the name-matching negative example
- [PF Scenario Suites](REFERENCE.md#pf-scenario-suites) -- Wave 7.3 instruments; PF-1 matched epoch pair + matrix-axis repeats; PF-4/PF-8 are not driver suites
- [Topology Step Order and Blast-Radius IDs](REFERENCE.md#canopy-e2e-topology-step-order-and-blast-radius-ids) -- `topostate` first or alone; the W4/W1 blast-radius IDs are real matrix §4 steps (F-E2E-007 claimed otherwise and was withdrawn)
- [P4 Campaign Suites](REFERENCE.md#p4-campaign-suites) -- 19 YAML catalog; include ≠ matrix; cap-128 H2H is n=2; recurrence P4 cells do not gate
- [Perf-Lane Work Gate](REFERENCE.md#perf-lane-work-gate) -- `read_run_metrics` / `make_baseline` / `compare_baseline`; sound since #1743; NEVER CI-wired — P1 §6 closed 2026-09-07, host identity blocks on hosted runners
- [Memory-Budget Slack (Planning)](REFERENCE.md#memory-budget-slack-planning) -- headroom is not a CI input; size slack from `measure-growth` `max`, floored at 2,000
- [Equities Symbol Cap](REFERENCE.md#equities-symbol-cap) -- default `equities` is 422 at 14 symbols; unit is symbols because cost is per request
- [Equities Dataset Id Does Not Pin Array Content](REFERENCE.md#equities-dataset-id-does-not-pin-array-content) -- `dataset_id` hashes the request; compare `meta.checksum`; `dividend` / `split_ratio` zero-fill when yfinance omits the columns
- [Recurrence Equities Crossval Instruments](REFERENCE.md#recurrence-equities-crossval-instruments) -- W0.8/W0.9 replay and matrix; exit 0 is not a passing crossval
- [Lane A3 checks](REFERENCE.md#lane-a3-checks) -- numpy-only NPZ report; an all-constant last step exits 0 with `min-nonzero=none (no column has a std > 0)`
- [Actions outage re-run](REFERENCE.md#actions-outage-re-run) -- exact `Actions` status `operational`; a malformed status page reads `unknown`, and the wait gives up with exit 2
- [GnuPG long-option abbreviations](REFERENCE.md#gnupg-long-option-abbreviations) -- the agent guard denies a prefix of 2 or more characters of a secret or sign option (`gpg --list`, `gpg --ex`, `gpg --cl`); exact `gpg --export` stays allowed; one character is below the floor
- [F-039 Store Probe](REFERENCE.md#f-039-store-probe) -- apply / soak / report / revert; read the whole series; `--target topology` refuses
- [CAN-015 Replay Re-drive](REFERENCE.md#can-015-replay-re-drive) -- throwaway wrapper on `8113`/`8214`/`8063`; explicit `POST /v1/snapshots`; Stop or `reset()` before the next Start
- [Replay speed, range, and a paused completion](REFERENCE.md#replay-speed-range-and-a-paused-completion) -- shared replay clamps speed to [-10, 10]; below 0.1 the index stays; a fit that returns while paused settles COMPLETED (unreleased; 0.7.2 and earlier stay wedged, PAUSED and then STARTED after a resume, until stop or reset); a start while a stopped run's fit is still running is a 409 (unreleased; 0.7.2 and earlier run it beside that fit)
- [Conda Env Torch Shadow](REFERENCE.md#conda-env-torch-shadow-diagnostic-p-5) -- exit **2** is P-5 free-threaded; exit **4** is May-7 wheel layout
- [Environment Floor Drift — Malformed Input](REFERENCE.md#malformed-operator-input) -- a truthy non-mapping exits 2 with a reason; a bad extra does not drop `dependencies` floors
- [Environment Floor Drift — lowest copy](REFERENCE.md#shared-checker-keeps-the-lowest-copy) -- `juniper-env-drift-check` keeps the lowest installed copy (PEP 440): `1.0.0a1` stays below `1.0.0`, `1.0.0.post1` above it; `util/env_floor_drift_check.py` keeps the highest
- [Environment Floor Drift — non-canonical name](REFERENCE.md#a-non-canonical-name-is-still-that-distribution) -- `Juniper_Data`, `JUNIPER.DATA` and `juniper-data` are one distribution for `juniper-env-drift-check`; the local script does not fold `.`
- [MEMORY.md Index Check](REFERENCE.md#memorymd-index-check) -- local `MEMORY.md` gate; hook-not-line; CI cannot see `~/.claude`
- [Canopy E2E Topology Driver](REFERENCE.md#canopy-e2e-topology-driver) -- `e2e_seg17_topology_driver.py`; `STEPS` is the authority; M-06/M-07/M-12 can PASS the easier half
- [Juniper Project-Tree Backup](REFERENCE.md#juniper-project-tree-backup) -- per-repo `.tbz2.gpg` (restore `-xjf`); not the Duplicati `$HOME` lane
- [Yamaguchi Duplicati Server Client](REFERENCE.md#yamaguchi-duplicati-server-client) -- `127.0.0.1:8300`; export token; watchdog `--backup-id` has no default
- [The failed-auth table drops the oldest source IPs](REFERENCE.md#the-failed-auth-table-drops-the-oldest-source-ips) -- 10,000-IP cap; eviction resets the budget; `check()` does not put the IP back
- [Phase D Trial Drop-In and Settings-Key Write](REFERENCE.md#phase-d-trial-drop-in-and-settings-key-write) -- throwaway `duplicati-trial` drop-in; Procedure A re-derives the key and never prints it
- [Ruleset Context Audit](REFERENCE.md#ruleset-context-audit) -- required-context classifier; 2026-08-10 class; text-mode 0 can still carry `ERROR:`
- [Canopy E2E Finding Triage](REFERENCE.md#canopy-e2e-finding-triage) -- header-only parser; ACCEPTED is a third disposition; WITHDRAWN (`WITHDR`) is a fourth
- [F-CANOPY-037 Render Census](REFERENCE.md#f-canopy-037-render-census) -- 11-session topology-paint instrument; exit 2 = failed to measure; idle populated is VALID
- [X7 Off-Loop Census](REFERENCE.md#x7-off-loop-census) -- shipped count is 58; v1 is the name-matching negative example; C5 remedy refuted
- [Pointer-Follow Soak](REFERENCE.md#pointer-follow-soak) -- unprimed probe loop; do not run n≈8–10; `--force` is an open Overtoad decision; full slugs; `--class` on miss
- [Requirements Snapshot Consolidation](REFERENCE.md#requirements-snapshot-consolidation) -- `by-area` is the corpus of record; ledger has no `detail`; `--check-roundtrip` is by-area only
- [Canopy E2E Unfilled-Rows Ledger](REFERENCE.md#canopy-e2e-unfilled-rows-ledger) -- plan re-drives from the matrix status cells, not the TSV estimator
- [Deprecated Master Cheatsheet](../notes/legacy/DEVELOPER_CHEATSHEET-ORIGINAL.md) -- archived monolithic cross-project reference (relocated to `notes/history/` in 2026-04, consolidated into `notes/legacy/` 2026-05-05)
- [Cascor Primary Freeze Tell](REFERENCE.md#cascor-primary-freeze-tell) -- exact-prefix hold test; exit 0 is "no user-owned importer"
- [Worktree Setup](../notes/JUNIPER_2026-03-02_JUNIPER-ML_WORKTREE-SETUP-PROCEDURE.md) | [Worktree Cleanup V2](../notes/JUNIPER_2026-06-25_JUNIPER-ML_WORKTREE-CLEANUP-PROCEDURE-V2.md)
- [Canopy E2E Matrix Writes](REFERENCE.md#canopy-e2e-matrix-writes) -- fill / set-verdicts / rescore; do not plan from `e2e_row_coverage.py`
- [F-CANOPY-027 Poller Starvation Probes](REFERENCE.md#f-canopy-027-poller-starvation-probes) -- 12-slot dash-renderer starvation (FIXED canopy#507/#509/#511); do not add a new Interval
- [F-CANOPY-037 Render Census](REFERENCE.md#f-canopy-037-render-census) -- 11-session `topodiag` tally; exit 0 is not a paint PASS
- [SOPS Usage Guide](../notes/JUNIPER_2026-03-02_JUNIPER-ECOSYSTEM_SOPS-USAGE-GUIDE.md) -- complete secrets management reference
- [Agent-guard brace cap](REFERENCE.md#utility-script-reference) (the `util/claude_agent_guard.py` entry, 1.3.0) -- a word whose brace expansion needs more than 64 alternatives is refused (hook exit 2), not judged on its first 64; a list of exactly 64 is still expanded, so a `.ssh` assembled in its last alternative is denied; `for i in {1..100}` is refused and `$(seq 1 100)` is not

---

**Last Updated:** 2026-12-31
**Version:** 1.0.82
**Maintainer:** Paul Calnon
