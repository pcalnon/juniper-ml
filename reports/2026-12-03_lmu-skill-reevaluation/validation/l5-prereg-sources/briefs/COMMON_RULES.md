# Common rules for every line agent of the LMU skill-study reevaluation arc (Phase 1)

Worktree (cwd): /home/pcalnon/Development/python/Juniper/juniper-ml/.claude/worktrees/snug-conjuring-meteor
Read its AGENTS.md "Hazards" section first.

## Documents of record
- Plan: notes/JUNIPER_2026-12-03_JUNIPER-RECURRENCE_LMU-SKILL-STUDY-REEVALUATION-PLAN.md (v0.5): read Parts 1.2, 3.2, 3.3,
  4.3, 4.4, 4.5 and your line's own Part in full.
- Phase-1 pre-registration: reports/2026-12-03_lmu-skill-reevaluation/preregistration_phase1.md (v1.0, PUSHED in
  juniper-ml#2771), sha256 8f1612320afbaa089b0b53ef1fe1ab3e5683ddc86a1236b2d9f50483c57e44ba (also in
  reports/2026-12-03_lmu-skill-reevaluation/preregistration_phase1.sha256). It BINDS your line: its rules decide how your
  evidence is read. Every script you write holds that sha256 as a constant, refuses to run when the file's sha256
  differs (activate(prereg_path=..., prereg_sha256=...) does this), and records it, with the version, in every output
  (its PR-0.3, PR-8.1). Read its PR-0.7 (departures from the plan): where it departs, it governs. Its PR-1.3 table (Q6)
  is PROPOSED and unratified: read nothing against it. The plan is now v0.6 (Part 14.5 records the pre-registration).
- The study under reevaluation: notes/JUNIPER_2026-12-01_JUNIPER-RECURRENCE_LMU-EQUITIES-SKILL-STUDY.md and its evidence
  reports/2026-12-01_lmu-equities-skill-study/ (README.md explains the archive and the registries).

## Pinned environment (plan Part 4.3; pre-registration PR-8.2)
- Interpreter: /opt/miniforge3/envs/JuniperCascor1/bin/python, ALWAYS with `-B` and env PYTHONDONTWRITEBYTECODE=1
  (`-I` ignores PYTHON* variables, so never rely on the variable alone).
- BLAS threads = 1 for any run that reproduces or recomputes a study cell: the infrastructure's smoke parity
  (reports/2026-12-03_lmu-skill-reevaluation/infra/smoke_parity.json) is bit-exact at 1 BLAS thread, the stored
  records' thread count, and activate() sets the thread variables before numpy loads and checks OpenBLAS's actual
  count. Parallelise by processes instead, at most 4 in total; Python 3.14 starts workers fresh, so every worker calls
  activate() in its initializer. Never use more than 4 cores in total.
- Do not run harness subcommands that run git outside this worktree (`sweep` and `parity` fingerprint the code with
  git): call the harness's functions in process (`run_crossval`, `run_holdout`, `pooled_metrics`, the block cache), or
  use the helper's `harness -- ARGS` passthrough only for commands that do not call git. The provenance to cite is
  activate()'s record, not the harness fingerprint's git fields (misleading under the pin).
- The data client (`juniper_data_client`) is the editable primary juniper-data-client checkout, verified unchanged
  by activate(); if activate() refuses because it changed, stop and report.
- Every in-process run that imports the model or the harness first calls `activate()` from
  util/ad-hoc/2026-12-03_lmu_reeval_pinned_env.py (load it with importlib.util.spec_from_file_location), which puts the
  pinned juniper-recurrence-model 0.6.0 copy first on sys.path and verifies every pinned file against
  reports/2026-12-03_lmu-skill-reevaluation/infra/pins_manifest.json; then `load_harness()` for the study harness and
  `archive_paths()` for the extracted study archive (tmp/reeval/archive/, rehomed registries inside it). Never import
  the model before activate(). Record activate()'s return value in every output.
- Never sync, edit, reinstall or pip-install into the primary juniper-recurrence or juniper-data checkouts or any conda
  environment. An extra package goes into an isolated virtual environment under tmp/reeval/venvs/ (owner ruling Q1),
  its freeze recorded.

## Hard prohibitions
- Never write under /tmp or /var/tmp. Scratch goes under tmp/reeval/<your line>/ in this worktree.
- No experiment stacks, no suites (util/experiments/run_suite.py, util/experiment_stack.bash), never the orphan reaper,
  never set KILL_WORKERS. The adjacent R1-R5 arc's no-stacks hold is in force.
- Edit no file the adjacent arc owns (plan Part 4.3: util/experiment_stack.bash, util/experiments/*, their tests,
  anything under juniper-recurrence/ or juniper-data/). Create only NEW files: your note under notes/, scripts named
  util/ad-hoc/2026-12-03_lmu_reeval_<line>_*.py, outputs under reports/2026-12-03_lmu-skill-reevaluation/<line>/.
- Never commit third-party price data (the archive's NPZs or cache CSVs, or rows copied from them) into reports/ or
  notes/: summaries, counts, dates, factors and hashes only.
- No git writes of any kind (the orchestrator lands files); read-only git inside this worktree only.
- Do not print environment variables or credentials. Never send the owner's name, email or any project detail to an
  external service (search queries, User-Agent headers, API parameters included); use a generic client name.
- Do not file issues, comment on issues or PRs, or message other sessions: write the text you propose (issue bodies,
  comments) into your line's directory and the orchestrator posts it.

## Script and document conventions
- Every script carries the util/ad-hoc/README.md header (Project: juniper-ml; Sub-Project; Author: Paul Calnon;
  Created: 2026-12-03; Status; Retire when: RETAINED; Related) and passes, before you finish:
  `python3 -B util/tmp_path_literal_check.py <files>`, `python3 -B util/home_path_literal_check.py <files>`,
  `python3 -B util/ad-hoc/2026-10-05_codeql_python_prescreen.py <files>` (see its --help) and
  `/opt/miniforge3/bin/pre-commit run --files <files>` (scripts, note and outputs). Paths derive from the script's own
  location; no home-directory or system-temp literal.
- Every output records the environment, the pin check, the pre-registration sha256, seeds, and the sha256 of every
  output file. Every headline number is computed twice by independent paths (plan Part 4.4) and compared exactly or
  within a stated tolerance.
- The note follows notes/ conventions (header block: Project, Author: Paul Calnon, Created, Status), names every
  document it cites by filename, and carries a "Validation record" section left for the result review.
- Before reading any result, write your decision rules down where the pre-registration requires it; label anything
  decided after seeing a result as post hoc.

## Your final message
Under 400 words; details belong in your files. State: files created (repo-relative), what passed and failed, the
headline findings with the output file that holds each, defects found (with the proposed issue text's path), anything
you could not do and why, and the CPU time used. Also write the same summary to tmp/reeval/<line>/AGENT_REPORT.txt.
