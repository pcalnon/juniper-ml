# LMU skill-study reevaluation -- evidence

Evidence for the arc planned in
[`notes/JUNIPER_2026-12-03_JUNIPER-RECURRENCE_LMU-SKILL-STUDY-REEVALUATION-PLAN.md`](../../notes/JUNIPER_2026-12-03_JUNIPER-RECURRENCE_LMU-SKILL-STUDY-REEVALUATION-PLAN.md)
(the plan). It reevaluates the LMU equities skill study,
[`notes/JUNIPER_2026-12-01_JUNIPER-RECURRENCE_LMU-EQUITIES-SKILL-STUDY.md`](../../notes/JUNIPER_2026-12-01_JUNIPER-RECURRENCE_LMU-EQUITIES-SKILL-STUDY.md),
whose own evidence is [`reports/2026-12-01_lmu-equities-skill-study/`](../2026-12-01_lmu-equities-skill-study/).

Phase 0 (the design and its adversarial review) is done. Phase 1 has its pre-registration and its pinned environment
(below), and its lines LD, L0, L1 (part 1) and L3 have landed. Each line of inquiry adds its own subdirectory here when it runs (`ld/`, `l0/` to `l5/`, `s/`; the plan's
Part 4.4 gives the rules).

## The Phase-1 pre-registration

| Path | What it is |
| --- | --- |
| `preregistration_phase1.md` | v1.0: the rules by which LD's, L0's and L1's evidence is read (E0, E1 and E5, the SESOI and the plausible effect size, N8's rule, the factorial), the ratification of the plan's Parts 1.2, 10 and 11, and the use case by horizon table of metrics and thresholds proposed under Q6 for the Overtoad to ratify |
| `preregistration_phase1.sha256` | Its sha256, the constant every LD, L0 and L1 script checks (its PR-0.3, PR-8.1) |
| `preregistration_phase1_log.md` | Its ratification and deviation log, kept outside the hashed file |
| `validation/prereg_round1_record.md` | Review round 1: three lanes (PS statistics, PF fidelity and completeness, PT facts) on v0.1; 86 findings and the editor's merge into v0.2 |
| `validation/prereg_round2_record.md` | The second look: two lanes (S2, F2) on v0.2; 32 findings and the merge into v1.0 |
| `validation/frozen/prereg_v0_1.md`, `validation/frozen/prereg_v0_2.md` | The exact versions each round reviewed (sha256 prefixes `bf3d7d41`, `53afc9c1`) |
| `validation/prereg-r1/`, `validation/prereg-r2/` | Each lane's findings and text fixes, the orchestrator's decisions (`DECISIONS.txt`), the editor's and the hand merges |

## `infra/` -- the pinned environment every in-process run uses

| File | What it is |
| --- | --- |
| `pins_manifest.json` | sha256 of the pinned juniper-recurrence-model 0.6.0 source (the PyPI wheel, equal to its tag), the installed juniper-recurrence 0.8.1 app files, the study harness, the data client's contract module, and the archive |
| `setup_record.json` | How the pins and the archive extraction were built and checked (`util/ad-hoc/2026-12-03_lmu_reeval_setup_pins.py`) |
| `smoke_parity.json` | Two stored study cells re-run under the pins: every fold r2 bit-identical at one BLAS thread |

`util/ad-hoc/2026-12-03_lmu_reeval_pinned_env.py` puts the pinned model first on `sys.path` and refuses to run when any
pinned file, or the pre-registration, differs from its recorded sha256 (the plan's Part 4.3).

`q7_juniper_recurrence_env/` records the `JuniperRecurrence` conda environment the Overtoad's Q7 ruling asked for
(Phase B), created on the host on 2026-12-04 from the spec merged as juniper-recurrence#254 (`conf/conda_environment.yaml`,
copied here): `conda list` (plain and `--explicit`) and `pip freeze`. The repository's three packages are not
installed in it; nothing runs from it until Phase C reproduces the study's numbers there.

## `l4/` -- line L4, the reference environments (step 0)

`environments.json`, one `freeze_l4-k<n>.txt` per environment and `SHA256SUMS` record the isolated environments line
L4 compares against (the plan's Part 9; owner ruling Q1: uv virtual environments under the worktree's `tmp/`, no conda
change): K1, keras-lmu 0.9.0 on TensorFlow 2.19.1 at Python 3.12; K2, the HiPPO and S4 matrices code (`state-spaces/s4`
at `e757cef5`) with torch on CPU; K3, nengolib 0.5.2 at Python 3.8 (it runs, but outside its declared Pythons). K0, the
paper's own code, was fetched and is read, not run. `util/ad-hoc/2026-12-04_lmu_reeval_l4_envs.py --verify --smoke`
checks them against this record, and `--rebuild` recreates them. No comparison has run yet.

## `ld/` -- line LD, the dataset audit

The evidence of
[`notes/JUNIPER_2026-12-03_JUNIPER-RECURRENCE_LMU-EQUITIES-DATASET-AUDIT.md`](../../notes/JUNIPER_2026-12-03_JUNIPER-RECURRENCE_LMU-EQUITIES-DATASET-AUDIT.md):
checks LD1 to LD8 over the study's 44 archived datasets, the 44 dataset metas with their sha256, the rulings (USABLE,
CORRECTED or EXCLUDED per dataset and column, frozen before any recomputation was read), and the recomputations of the
touched study cells, each first reproduced bit for bit. Every output carries a `.sha256` sidecar, and
`util/ad-hoc/2026-12-03_lmu_reeval_ld_verify_outputs.py` checks them against hashes the note records. The scripts
(`util/ad-hoc/2026-12-03_lmu_reeval_ld_*.py`) write here only with `--publish`. No price row is written to any file. Its
result review (three lanes, HIGH rigor) is in `validation/ld-review/`, with the note as it stood when the rulings were
frozen (`ld_note_at_rulings_freeze.md`, sha256 in `rulings_frozen.sha256`).

## `l3/` -- line L3, topology visualization

The figures and data of
[`notes/JUNIPER_2026-12-03_JUNIPER-RECURRENCE_LMU-TOPOLOGY-VISUALIZATION-SURVEY.md`](../../notes/JUNIPER_2026-12-03_JUNIPER-RECURRENCE_LMU-TOPOLOGY-VISUALIZATION-SURVEY.md),
regenerated by `util/ad-hoc/2026-12-03_lmu_reeval_l3_topology_viz.py` from the pins and the archive. V1 (architecture),
V2 (Legendre basis and delay), V3 (mode impulse responses), V5 (memory trajectories) and V6 (readout weights) are each
a PNG with the JSON behind it; `survey_index.json` records every package-index fetch; `manifest.json` and
`determinism_check.json` record the run. V4 (the dead-mode map, `v4_dead_mode_map.png` and its JSON) was drawn on
2026-12-04 from L0's N7 table by `figures --only V4`; V7 waits for L5. No price value is written to any file.
Its result review (one lane) is in `validation/l3-review/`: findings, fixes, and the reviewer's independent V2
computation and V6 ablation. V4's own review (one lane) is in `validation/l3v4-review/`: findings, fixes, and the
reviewer's exact-eigenvalue, DEFECT-count and d 32 re-derivations.

## `l1/` -- line L1, the literature review (parts 1 and 2)

The evidence of
[`notes/JUNIPER_2026-12-03_JUNIPER-RECURRENCE_LMU-AND-EQUITIES-FORECASTING-LITERATURE-REVIEW.md`](../../notes/JUNIPER_2026-12-03_JUNIPER-RECURRENCE_LMU-AND-EQUITIES-FORECASTING-LITERATURE-REVIEW.md):
the protocol (written before the first search), the search log and PRISMA counts, the catalog (every source fetched
raw, its sha256, excerpts of at most 50 words, the screen grades and the mapped effects), the effects tables, the
identity check and the verify report. Raw source texts stay outside git. Part 2 (2026-12-04) adds the sources part 1's
review found missing, a second snowballing round, the check of the pre-registration's proposed Q6 values against
sources (`q6_values_check.md` and `.json`) and the determinability counts (`determinability.json`: whether each
plausible effect size and each E5 row could be computed, counts only, under both readings of the screen's grading
unit; the Overtoad ruled per claim on 2026-12-04). Neither part computes a plausible effect size or an E5 verdict; the
note's Part 9 lists what a part 3 must do first. The result reviews (two lanes each) are in `validation/l1-review/`
(part 1) and `validation/l1-review-p2/` (part 2).

## `l0/` -- line L0, the implementation audit

The evidence of
[`notes/JUNIPER_2026-12-03_JUNIPER-RECURRENCE_LMU-VS-VOELKER-2019-IMPLEMENTATION-AUDIT.md`](../../notes/JUNIPER_2026-12-03_JUNIPER-RECURRENCE_LMU-VS-VOELKER-2019-IMPLEMENTATION-AUDIT.md):
the clause ledger (`ledger.md`, `ledger.json`), the numeric checks N1 to N8 (`n1_` to `n8_` JSON files,
`checks_summary.md` with each output's sha256), the cell grades for gate G1 (`cell_grades.json`), the study's operating
points (`n7_operating_points.json`, the input of L3's figure V4), and `annotations/` (the owner's annotated copy: every
stroke located, its disposition, and the crops, as Git LFS pointers). Its result review (three lanes, HIGH rigor) is in
`validation/l0-review/`.

## `validation/` -- the design review of the plan

| Path | What it is |
| --- | --- |
| `design_round1_record.md` | Round 1: four lanes (D-A numerics and faithfulness, D-B statistics, D-C coverage, D-D factual re-probe) on v0.1; one row per finding (87), its verdict, and where v0.2 changed |
| `design_round2_record.md` | Round 2: three lanes (R2-X correction fidelity, R2-Y re-probe, R2-Z technical soundness) on v0.2; 60 findings |
| `design_round3_record.md` | Round 3: two lanes on the changes from v0.2 to v0.3 |
| `frozen/plan_v0_1.md`, `frozen/plan_v0_2.md`, `frozen/plan_v0_3.md` | The exact versions each round reviewed (sha256 prefixes `a9efc7e5`, `4dbcdc4d`, `a98eb0c7`; the plan's Part 14 gives the full values) |
| `design-r1/lane-*_findings.txt`, `design-r1/lane-*_fixes.json` | Each round-1 lane's findings and proposed text fixes, as the lane wrote them |
| `design-r1/DECISIONS.txt` | The orchestrator's binding decisions for round 1: what was re-derived before acceptance, the actions taken, how overlapping findings were merged |
| `design-r2/lane-*_findings.txt`, `design-r2/lane-*_fixes.json` | Each round-2 lane's findings and fixes |
| `design-r2/merge_fixes.json`, `design-r2/orchestrator_fixes.json` | The two hand merges of round 2's fixes, and the orchestrator's corrections made before round 3 |
| `design-r3/` | Round 3's lanes' findings and fixes |

The lanes' probe scripts and scratch files are not committed. They stay in the session worktree's `tmp/` under the
retention rule. Every claim that a plan Part relies on was re-derived by the orchestrator with the evidence below or with
the two committed scripts.

## `evidence/` -- the orchestrator's re-derivations during the design review

| File | What it shows | Produced by |
| --- | --- | --- |
| `split_scan_all.out` | Row-to-row jumps in `total_shares` and `market_cap` at stock splits, and zero-filled GOOGL rows, in every archived study dataset (juniper-data#562) | lane D-C's scan, re-run on the study's binary archive (sha256 prefix `6448748aa37d525a`; kept outside git) |
| `zoh_conditioning_probe_DD.out` | The eigendecomposition-route ZOH against `scipy.linalg.expm` at d 8 to 64 (juniper-recurrence#248) | lane D-D's probe, re-run by the orchestrator with identical output |
| `crossing_d_check.out` | The d at which that route's memory error crosses 1e-8 (d 17) and 1e-6 (d 20) | `util/ad-hoc/2026-12-03_lmu_reeval_crossing_d_check.py` |
| `mackey_glass_notebooks.txt` | The paper's Mackey-Glass code: the published numbers came from a 15-step recall; the authors' 2020 fix gives a forecast and the 2021 paper's numbers | read from `abr/keras-lmu` branches `paper` and `fix-mackey-glass` |

## Not here, on purpose

- The study's binary archive (third-party price data). It lives outside git, at
  `Juniper/backups/2026-12-01_lmu-equities-skill-study/`.
- Running services, experiment stacks or suites. None was used: the adjacent R1 to R5 arc held the experiment
  interface until juniper-ml#2752 was fixed (juniper-ml#2764, 2026-12-03), and this arc's measurements run in process
  against the pins. The plan's Part 4.3 covers this.
