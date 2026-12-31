# LMU skill-study reevaluation -- evidence

Evidence for the arc planned in
[`notes/JUNIPER_2026-12-03_JUNIPER-RECURRENCE_LMU-SKILL-STUDY-REEVALUATION-PLAN.md`](../../notes/JUNIPER_2026-12-03_JUNIPER-RECURRENCE_LMU-SKILL-STUDY-REEVALUATION-PLAN.md)
(the plan). It reevaluates the LMU equities skill study,
[`notes/JUNIPER_2026-12-01_JUNIPER-RECURRENCE_LMU-EQUITIES-SKILL-STUDY.md`](../../notes/JUNIPER_2026-12-01_JUNIPER-RECURRENCE_LMU-EQUITIES-SKILL-STUDY.md),
whose own evidence is [`reports/2026-12-01_lmu-equities-skill-study/`](../2026-12-01_lmu-equities-skill-study/).

Phase 0 (the design and its adversarial review) is done. Phase 1 has its pre-registration and its pinned environment
(below), and its lines LD, L0, L1 (parts 1 to 5), L2 (part A) and L3 have landed, with line L4's reference environments
(step 0) and its comparisons C1 to C4 and C6 with the independent reference K5; the Phase-1 pre-registration is at v1.5. Line L5's own pre-registration is pushed as v1.0, before any run of line L5 (`l5/`, below). Each line of inquiry adds its own subdirectory here when it runs (`ld/`, `l0/` to `l5/`, `s/`; the plan's
Part 4.4 gives the rules).

## The Phase-1 pre-registration

| Path | What it is |
| --- | --- |
| `preregistration_phase1.md` | v1.5 (sha256 prefix `837bb5de`), which carries the Overtoad's rulings of 2026-12-04, 2026-12-05, 2026-12-08, 2026-12-10, 2026-12-11 and 2026-12-12: the rules by which LD's, L0's and L1's evidence is read (E0, E1 and E5, the SESOI and the plausible effect size, N8's rule, the factorial), the ratification of the plan's Parts 1.2, 10 and 11, and the use case by horizon table of metrics and thresholds under Q6 (PR-1.3), ratified by the Overtoad on 2026-12-04 and amended by the rulings since |
| `preregistration_phase1.sha256` | Its sha256 (v1.5's), the constant every arc script checks: LD's, L0's, L1's, L2's, L3's V4, L4's environments and L4's comparisons (its PR-0.3, PR-8.1) |
| `preregistration_phase1_log.md` | Its ratification and deviation log, kept outside the hashed file |
| `validation/prereg_round1_record.md` | Review round 1: three lanes (PS statistics, PF fidelity and completeness, PT facts) on v0.1; 86 findings and the editor's merge into v0.2 |
| `validation/prereg_round2_record.md` | The second look: two lanes (S2, F2) on v0.2; 32 findings and the merge into v1.0 |
| `validation/prereg_v1_1_record.md` | v1.1's review record: the one-lane fidelity review of the FINAL (0 BLOCKER, 1 MAJOR, 5 MINOR, 11 NIT; 22 fixes) and the pre-push check of the landing pull request |
| `validation/frozen/prereg_v0_1.md`, `validation/frozen/prereg_v0_2.md` | The exact versions each round reviewed (sha256 prefixes `bf3d7d41`, `53afc9c1`) |
| `validation/frozen/prereg_v1_0.md` | v1.0 as pushed on 2026-12-03 (sha256 prefix `8f161232`), frozen when v1.1 replaced it |
| `validation/prereg_v1_3_record.md` | v1.3's review record: the one-lane fidelity review of the DRAFT (0 BLOCKER, 0 MAJOR, 4 MINOR, 3 NIT; 11 fixes) and the pre-push check of the landing pull request |
| `validation/prereg_v1_4_record.md` | v1.4's review record: the one-lane fidelity review of the DRAFT (0 BLOCKER, 1 MAJOR, 2 MINOR, 5 NIT; 11 fixes) and the pre-push check of the landing pull request |
| `validation/prereg_v1_5_record.md` | v1.5's review record: the one-lane fidelity review of the DRAFT (0 BLOCKER, 0 MAJOR, 2 MINOR, 3 NIT; 11 fixes) and the pre-push check of the landing pull request |
| `validation/frozen/prereg_v1_2.md` | v1.2 as pushed on 2026-12-10 (sha256 prefix `0058f770`), frozen when v1.3 replaced it |
| `validation/frozen/prereg_v1_3.md` | v1.3 as pushed on 2026-12-11 (sha256 prefix `05304d7e`), frozen when v1.4 replaced it |
| `validation/frozen/prereg_v1_4.md` | v1.4 as pushed on 2026-12-12 (sha256 prefix `03cfac65`), frozen when v1.5 replaced it |
| `validation/frozen/prereg_v1_3_draft.md` | The DRAFT of v1.3 that its fidelity review read (sha256 prefix `1e26f3b0`); the review's 2 fixes to it give v1.3 |
| `validation/frozen/prereg_v1_4_draft.md` | The DRAFT of v1.4 that its fidelity review read (sha256 prefix `a0377682`); the review's 2 fixes to it give v1.4 |
| `validation/frozen/prereg_v1_5_draft.md` | The DRAFT of v1.5 that its fidelity review read (sha256 prefix `2a75256c`); the review's one fix to it gives v1.5 |
| `validation/prereg_v1_2_record.md` | v1.2's review record: the one-lane fidelity review of the DRAFT (0 BLOCKER, 1 MAJOR, 4 MINOR, 7 NIT; 17 fixes) and the pre-push check of the landing pull request |
| `validation/frozen/prereg_v1_1.md` | v1.1 as pushed on 2026-12-07 (sha256 prefix `705b5d9e`), frozen when v1.2 replaced it |
| `validation/frozen/prereg_v1_2_draft.md` | The DRAFT of v1.2 that its fidelity review read (sha256 prefix `8173b227`); the review's 7 fixes to it give v1.2 |
| `validation/frozen/prereg_v1_1_final.md` | The FINAL of v1.1 that its fidelity review read (sha256 prefix `fb054b64`); the review's 16 fixes to it give v1.1 |
| `validation/prereg-r1/`, `validation/prereg-r2/` | Each lane's findings and text fixes, the orchestrator's decisions (`DECISIONS.txt`), the editor's and the hand merges |
| `validation/prereg-v1_1-review/` | The v1.1 fidelity review's findings, fixes and two-path number checks (`lane-V11/`); the drafter's change table, the candidate texts the Overtoad was shown and the moved numbers (`drafter/`); and the landing's reviewed plan change list, the scripts that applied it, moved the scripts' constants and appended the log row, and the scripts' checks (`landing/`); the pre-push check of the landing pull request (`prepush/`) |
| `validation/prereg-v1_3-review/` | The v1.3 fidelity review's findings and fixes (`lane-V13/`); the drafter's change table, plan change list, log row and version census (`drafter/`); the landing's scripts and the scripts' checks (`landing/`); the pre-push check of the landing pull request (`prepush/`) |
| `validation/prereg-v1_4-review/` | The v1.4 fidelity review's findings and fixes (`lane-V14/`); the drafter's change table, plan change list, log row and version census (`drafter/`); the landing's scripts and the scripts' checks (`landing/`); the pre-push check of the landing pull request (`prepush/`) |
| `validation/prereg-v1_5-review/` | The v1.5 fidelity review's findings and fixes (`lane-V15/`); the drafter's change table, plan change list, log row and version census (`drafter/`); the landing's scripts and the scripts' checks (`landing/`); the pre-push check of the landing pull request (`prepush/`) |
| `validation/prereg-v1_2-review/` | The v1.2 fidelity review's findings and fixes (`lane-V12/`); the drafter's change table, plan change list and log row (`drafter/`); the landing's scripts and the scripts' checks (`landing/`); the pre-push check of the landing pull request (`prepush/`) |
| `validation/prereg-v1_2-rulings/` | The candidate texts (`RULINGS_NEEDED.txt`, items R1 to R12, with the counts each moves) the Overtoad ruled on at 2026-12-08T04:30:09Z, after line L1's part 3 (the log's four rows of that time), and a `SHA256SUMS`; v1.2 carries the rulings |
| `validation/prereg-v1_5-rulings/` | The candidate texts the Overtoad ruled on at 2026-12-12T04:26:35Z, after line L1's catalog re-edit (the log's two rows of that time): `RULINGS_NEEDED.txt` (items S1 to S4 before any PES value, S9 before an E5 verdict, with the counts each moves, and the editor's recorded limits L1 to L9) and a `SHA256SUMS`; v1.5 carries the texts of S2, S3 and S4 |
| `validation/l5-prereg-rulings/` | Line L5's questions for the Overtoad and the answers, 2026-12-13, asked before any SESOI or PES value was computed: `QUESTIONS_FOR_THE_OVERTOAD.txt` (the 22 questions as asked, L5D-Q1 to Q9 and Q11 to Q23, each with its candidate texts), `DIALOG.txt` (their dialog forms), `ANSWERS.txt` (the answers, verbatim from the session's transcript, with each dialog's times: candidate A for 20, candidate B for L5D-Q6 and L5D-Q12) and `lane-L5Q/` (the one-lane check of the drafted questions before they were asked: its findings, its fixes and the questions as drafted), with a `SHA256SUMS`; line L5's pre-registration carries them. `print/` holds what sixteen of these rulings name "as printed": the draft v0.1 and lane L5Q's 24 fixes to it, with their own `SHA256SUMS` |
| `validation/l5-open-points-rulings/` | Line L5's questions on its draft's open points and the Overtoad's answers, 2026-12-14 and 2026-12-19, asked before any SESOI or PES value was computed: `ANSWERS.txt` (the 21 answers, L5P-Q1 to Q4 and Q6 to Q22, verbatim as recorded when each of six dialogs was answered, with their times: candidate A for 20, candidate C for L5P-Q16; L5P-Q5 was dropped as moot), `QUESTIONS_FOR_THE_OVERTOAD.txt`, `QUESTIONS_Q12_Q16_Q17_Q19_Q20.txt` and `QUESTIONS_Q21_Q22.txt` (the questions as asked, each with its candidate texts, after their independent checks) and the three `DIALOG_*.txt` files (their dialog forms) |
| `validation/l5-values-rulings/` | Line L5's questions from triaging the values lane's preparation against its draft v0.3, and the Overtoad's answers, 2026-12-20, asked before any SESOI or PES value was computed: `ANSWERS.txt` (the 11 answers, L5V-Q1 to Q11, verbatim as recorded when each of five dialogs was answered, with their times: candidate A for all; and, appended 2026-12-21, L5V-Q12 (A) and L5V-Q13 (B) from re-pinning the values code; and, appended 2026-12-24 to 2026-12-29, L5V-Q15 to Q19, A for all, post hoc, made after the values lane's first run), the ten `QUESTIONS_L5V_*.txt` files (the questions as asked, each with its candidate texts, after their independent checks) and the ten `DIALOG_*.txt` files (their dialog forms). `ruled-texts/` holds the 14 JSON files whose texts rulings L5V-Q13 and L5V-Q15 to Q19 adopted or were asked on, with their own `SHA256SUMS` |
| `validation/l5-prereg-r1-rulings/` | The three questions review round 1 raised on line L5's draft v0.4 and the Overtoad's answers, 2026-12-30, asked after the values were printed and before any run of line L5: `QUESTIONS_L5R.txt`, `DIALOG_L5R.txt`, `ANSWERS.txt` (L5R-Q1 to Q3, candidate A for all), the three candidate files whose texts were ruled, `REPLAY_BASE.txt` (what they replay on) and a `SHA256SUMS` |
| `validation/l5-prereg-r2-rulings/` | The one question the second look raised on draft v0.5 and the Overtoad's answer, recorded 2026-12-31T10:49:48Z, in the same form: L5R-Q6, how E3's presence controls the number of its tests. Candidate A: one Holm family over the units of its supported branch, the unadjusted verdict beside |
| `validation/prereg-v1_4-rulings/` | The candidate texts the Overtoad ruled on at 2026-12-11T22:32:51Z, after line L1's part 5 (the log's three rows of that time): `RULINGS_NEEDED.txt` (items R1 to R4 before any PES value, R3 and R4 before an E5 verdict too, A1 to A5 for the stopping rule's accounting, with the counts each moves) and `proposed_prereg_note_part5.txt` (part 5's readings p5-a to p5-l), and a `SHA256SUMS`; v1.4 carries the rulings |
| `validation/prereg-v1_3-rulings/` | The candidate texts the Overtoad ruled on at 2026-12-10T22:53:54Z, after line L1's part 4 (the log's four rows of that time): `RULINGS_NEEDED.txt` (items Q1 to Q6 before any PES value, S1 to S10 for the stopping rule's accounting, with the counts each moves) and `proposed_prereg_note_part4.txt` (part 4's readings p4-a to p4-j, the texts S1 to S10 name), and a `SHA256SUMS`; v1.3 carries the rulings |

## `l5/` -- line L5's pre-registration (known-outcome benchmarks and detection floors)

The file the plan's Part 10 asks for before the first L5 run (the plan's Part 14.11 records it). No run of line L5 exists. Computed
values are printed in `l5/preregistration.md`, in its frozen drafts from v0.4 on, in `l5/values.json` and in some files of the review.

| Path | What it is |
| --- | --- |
| `l5/preregistration.md` | v1.0, of 2026-12-31 (sha256 `403fa815d67affb9e38749e834ba893d07551281f7636b8dd5cd490132446a97`): the rules, tests, margins, budget and order of line L5's tiers 1 to 3, the pooled design and line L4's C5, with the values the Phase-1 rules yield (its Part 2). The Phase-1 pre-registration governs it |
| `l5/preregistration.sha256` | Its sha256, the constant every L5 script checks |
| `l5/preregistration_log.md` | Its deviation log, kept outside the hashed file; its first row records the push and the sha256 of `l5/SHA256SUMS` |
| `l5/VALUES_SPEC.txt` | What the values lane computed: every value, its rule, its inputs and its checks |
| `l5/values.json`, `l5/values.sha256` | The values of record, as their run wrote them |
| `l5/values_code/` | The code of that run, bytes unchanged, with its tolerances and the four inputs it pins. Its `SHA256SUMS` is the code directory's own and lists files that are not installed here |
| `l5/values_run/`, `l5/values_run_first/` | The run of record's command, arguments, wrapper and status; and the status of the first run, which failed and gave no value of record |
| `l5/SHA256SUMS` | The sha256 of every other file here but the log |
| `validation/l5_prereg_round1_record.md` | Review round 1: six lanes (S statistics, D design, F fidelity, V values, T traceability, B budget and the push) on v0.4; 66 findings and the merge into v0.5 |
| `validation/l5_prereg_round2_record.md` | The second look: two lanes (L5R2S the rules, L5R2F fidelity) on v0.5, and lane L5R2C's check of both; 20 findings and the merge into v1.0 |
| `validation/frozen/l5_prereg_v0_4.md`, `validation/frozen/l5_prereg_v0_5.md` | The exact versions each round reviewed (sha256 prefixes `15d988e5`, `2c396766`) |
| `validation/frozen/l5_values_spec_v0_4.txt`, `validation/frozen/l5_values_spec_v0_5.txt` | Their VALUES_SPEC files (sha256 prefixes `c304b885`, `67ce1b65`) |
| `validation/l5-prereg-r1/`, `validation/l5-prereg-r2/` | Each round's findings and text fixes by lane, the triages or the check, the merged fixes in the order they replay, the simulations the second look's texts cite, and the orchestrator's decisions (`DECISIONS.txt`), each with a `SHA256SUMS` |
| `validation/l5-prereg-sources/` | The scratch documents the pre-registration's rules read, bytes unchanged, each at its path below the worktree's `tmp/reeval/`, the traceability table at the top level, and a `SHA256SUMS` |

The Overtoad's rulings it carries are in the five `validation/l5-*-rulings/` directories listed above.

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
checks them against this record, and `--rebuild` recreates them. The comparisons that use them are in `l4/comparisons/` and the paper-alone reference K5 in `l4/k5/` (below). The record was re-recorded
under the pre-registration's v1.1 on 2026-12-07 (`--build record`, no rebuild: only the pre-registration, the script's
and the plan's sha256, the times and the disk count changed; the freeze files are byte-identical; `--verify` passes;
`validation/prereg_v1_1_record.md`), under its v1.2 on 2026-12-10 in the same way (`validation/prereg_v1_2_record.md`),
under its v1.3 on 2026-12-11 likewise, its disk count unchanged (`validation/prereg_v1_3_record.md`), under its v1.4 on 2026-12-12
likewise (`validation/prereg_v1_4_record.md`), and under its v1.5 on 2026-12-13 likewise (`validation/prereg_v1_5_record.md`).

## `l4/comparisons/` -- line L4, comparisons C1 to C4 and C6 against known-good implementations

The evidence of
[`notes/JUNIPER_2026-12-07_JUNIPER-RECURRENCE_LMU-KNOWN-GOOD-IMPLEMENTATION-COMPARISON.md`](../../notes/JUNIPER_2026-12-07_JUNIPER-RECURRENCE_LMU-KNOWN-GOOD-IMPLEMENTATION-COMPARISON.md):
the decision rules (`decision_rules.md`), written before any comparison ran, with addendum 1 (before C3 ran), addendum 2
(K5's mapping, before any K5 output was compared) and addendum 3 (post hoc, after the result review: C3 graded per
memory column on a window set as PR-6.3 grades a trajectory, and PR-6.4 read at the study's operating points only; the
note gives each version's sha256); one JSON per comparison (`c6_operational.json` with its table
`c6_operational.md`, `c2_discretization.json`, `c4_capacity.json`, `c1_matrices.json`, `c3_trajectories.json`); the K5
legs of C1 and C3 (`c1_k5.json`, `c3_k5.json`); and `SHA256SUMS`. Every output records the pre-registration's v1.1
sha256, the decision rules' sha256 it ran under, `activate()`'s record of the pins and each reference's versions as its
own interpreter reported them. The outcomes: C1 PASS; C2 FAIL at d 24 and d 32; C3 FAIL (d 24 and d 32, and per memory column d 16 at the study's theta 5 and 21); C4's calibration
PASS (Figure 3 reproduced to 2e-5); C6 PASS (70 cells, 157 verified locators). C5 is line L5's (Phase 2). The scripts are
the eight `util/ad-hoc/2026-12-07_lmu_reeval_l4_*.py` (K5's module among them); the arrays exchanged with the reference
processes stay under `tmp/reeval/l4/compare/xfer/` and, for the editor's re-runs, `tmp/reeval/l4/editor/rerun/xfer/`,
not committed. C3, the K5 legs and C6 were re-run on 2026-12-08 after the result review: every value the earlier
outputs held reproduced bit for bit. The result review (three lanes, HIGH rigor) is in `validation/l4c-review/`: each
lane's findings and text fixes, lane R3's audit of K5's author's transcript (`k5_tool_calls.json`,
`k5_access_audit.txt`) and a `SHA256SUMS` (each file the lane's own, but for one quotation put in a code span so that the
doc-link check passes); the note's Validation record gives every finding's disposition.

## `l4/k5/` -- reference K5, the LMU memory written from the paper alone

`k5_statement.md` (equations (2) to (4) of the paper, each tied to its page; the exact zero-order hold, computed in
mpmath at 60 and 100 digits and rounded to float64, without scipy; the two drive conventions on irregular gaps and their
DC group delays; the self-tests; and the independence record), `selftest.json` (10 tests and 625 criteria, all passed,
with the module's sha256) and `SHA256SUMS`. The module is `util/ad-hoc/2026-12-07_lmu_reeval_l4_k5_reference.py`,
written by an agent that opened only its brief, the paper, the scripts' header convention and numerical documentation; the result review's lane R3
audited its transcript (`validation/l4c-review/lane-R3/`). The statement's independence record was edited after the
comparisons first used it (three quotations of the memory index put in code spans, so that the doc-link check passes,
and two sentences corrected: the review's R3-1 to R3-3), which moved its sha256 from `554ab039` to `34e5bf62`; the K5
legs and C6 were re-run to record the new value.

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

## `l1/` -- line L1, the literature review (parts 1 to 5)

The evidence of
[`notes/JUNIPER_2026-12-03_JUNIPER-RECURRENCE_LMU-AND-EQUITIES-FORECASTING-LITERATURE-REVIEW.md`](../../notes/JUNIPER_2026-12-03_JUNIPER-RECURRENCE_LMU-AND-EQUITIES-FORECASTING-LITERATURE-REVIEW.md):
the protocol (written before the first search), the search log and PRISMA counts, the catalog (every source fetched raw,
its sha256, excerpts of at most 50 words, the screen grades and the mapped effects), the effects tables, the identity
check and the verify report. Raw source texts stay outside git. Part 2 (2026-12-04) adds the sources part 1's review
found missing, a second snowballing round, the check of the pre-registration's proposed Q6 values against sources
(`q6_values_check.md` and `.json`) and the determinability counts (`determinability.json`: whether each plausible effect
size and each E5 row could be computed, counts only). Part 3 (2026-12-07), bound by the pre-registration's v1.1 and by
its own protocol (`protocol_part3.md`), regrades the catalog under v1.1's rulings (`regrade_part3.json`) and continues
the coverage work; its result review (2026-12-08) edited four sources. Part 4 (2026-12-10), bound by v1.2 and by
`protocol_part4.md`, applies R4 and R5 in the build, makes the backward snowballing fetch singly every reference a batch
lookup drops, and adds 240 sources (`additions_part4.json`); its result review (2026-12-10) edited ten of them. Part 5
(2026-12-11), bound by the pre-registration's v1.3 (the Overtoad's rulings of 2026-12-10T22:53:54Z: Q1 to Q6, S1 to S10,
and one bounded part of line L1 before L5's pre-registration) and by its own protocol (`protocol_part5.md`, written
before any grade, build or screening change), first applies v1.3's catalog changes (two fixed rules and a portfolio sort
cataloged as out of sample, seven claims-only entries whose horizon is never stated, the effects coded "all US stocks"
checked against Q6, and the missing all-citer counts of ten keyword-filtered sets logged: no PES cell and no PR-5.4 row
moves), then runs round 5, assesses kept records that can bear on E5 or PES, runs the seeds rounds 2 to 4 had not run,
and retries NBER's reports: 754 review sources after its result review, 331 of them part 5's (`additions_part5.json`:
every source part 5 added or edited, with the rule that decided it, step 1's moves, what part 5's additions move, the Q6
record, and `result_review_p5_changes`). Its result review (2026-12-11, two lanes) edited 63 entries, every change post hoc: an index's own past coded market-wide
only, four units failed under R7 and Q5, nine hit rates left unmapped under Q2, one record restored to FT-HORIZON, and the
title-level decisions P5-S coded by keyword rules without reading the title re-coded as not screened and counted in the
coverage limit. The Overtoad ruled on its readings at 2026-12-11T22:32:51Z (R1, R2 and R4 as candidate B, R3 as candidate
A, A1 to A5 as recommended; the pre-registration's v1.4 carries them), and the catalog was re-edited to those rulings on
2026-12-12 (`util/ad-hoc/2026-12-12_lmu_reeval_l1_rulings_edits.py`; every change post hoc), in every part each ruling
reaches, like entries coded alike: 221 entries changed, an index's, a fund's or a portfolio's own past coded own-ticker and
market-wide (the review's 56 part-5 effects, 54 of them own-ticker again; 94 like effects in parts 2 to 5), Babiak et al.'s and Almeida et
al.'s S2 PASS again with six like units regraded, nine more hit rates left unmapped whose p0 is not the training data's
constant, and every effect coded "individual US large-capitalization stocks" re-read under R4 (89 re-coded as individual
stocks of any universe, Kwiatkowski and Chudziak's among them; 27 kept as a large-capitalization index's full membership
over time or the broad universe's large-capitalization segment). `additions_part5.json` records every change
(`rulings_s8_changes`, with the editor's report).
`determinability.json` gives v1.4's counts first, on the catalog re-edited to the rulings of 2026-12-11T22:32:51Z (PES
determinable in 24 of 24 cells, every one at class 2), the counts four ways beside (`rulings_s8_counts_four_ways`: as part 5
delivered the catalog, 24; as its result review edited it, 20; the rulings at part 5's scope, 24; the rulings with like
entries in every part, 24, with what each group of like-entry changes moves), part 5's review's counts carried verbatim, a label
added (`review5_counts_both_ways`), with the values a median would take listed per cell (never their median), what part 5's
additions move (`part5_moves`), step 1's moves (`step1_moves_part5`), and part 4's counts as its result review edited them
and part 3's carried verbatim as records;
`prisma.json` carries the stopping rule as v1.4 words it (ruling A1: the ten keyword-filtered sets whose count of all citers a later metadata query took count toward completeness within their filters, each count an approximation), NOT MET, its accounting unchanged by the re-edit, with the coverage stated as a limit
(`coverage_limit_part5`: per round the records kept and never sought, the records coded at title level without being
read, the kept records retrieved and not assessed, the reports not retrieved, the seeds not run and the citers outside
the keyword filters, each seed work counted once), part 4's accounting beside. `regrade_part3.json` and `additions_part4.json` are earlier parts'
records and are no longer rewritten. No part computes a plausible effect size or an E5 verdict; L5's pre-registration
proceeds with this coverage as its limit. The result reviews (two lanes each) are in `validation/l1-review/` (part 1),
`validation/l1-review-p2/` (part 2), `validation/l1-review-p3/` (part 3), `validation/l1-review-p4/` (part 4) and
`validation/l1-review-p5/` (part 5: each lane's findings, text fixes and report, with a `SHA256SUMS`). The catalog's re-edit
to the rulings of 2026-12-11T22:32:51Z has its editor's report and scenarios (`editor-E8/`) and its one-lane check
(`lane-K8/`: findings, fixes and the sampled decisions) in `validation/l1-reedit-s8/`, with a `SHA256SUMS`.

## `l2/` -- line L2, best practices and gap analysis (part A)

The evidence of
[`notes/JUNIPER_2026-12-04_JUNIPER-RECURRENCE_LMU-EQUITIES-BEST-PRACTICES-GAP-ANALYSIS.md`](../../notes/JUNIPER_2026-12-04_JUNIPER-RECURRENCE_LMU-EQUITIES-BEST-PRACTICES-GAP-ANALYSIS.md),
whose part A rules the metrics and tests L5's pre-registration waits for (its Part D4), each size-checked on synthetic
data only (no study data was read): the decision rules DR-1 to DR-10, written before any size result existed (DR-10 while runs A and B ran)
(`d4_decision_rules.md`); every ruling as a record, with its sources, evidence strength and size-check pointer
(`d4_rulings.json`); the size checks' tables (`size_tables.md`, generated from `sims/size_summary.json` and
`d4_rulings.json`); and `sims/`, the simulation summaries (the fixed-b critical-value table, the calibration run's
centers, return runs A and B, the volatility-truth run, the two U3 runs, the two model-confidence-set runs and the two
U1 probes), with `size_summary.json`, their pooling under the decision rules. The return and U3 runs' summaries
name their raw per-repetition files with each file's sha256; those files stay under `tmp/reeval/l2/sim/`, not
committed, and the other summaries name none.
`sources_catalog.json` holds the line's 16 sources (13 fetched raw; every DOI resolved against Crossref's record, every
excerpt found in its source's extraction) and the 9 line-L1 claims it cites by key, and `sources_verify_report.txt` is
the verification's report (no failure). `crosscheck_env.json` and `crosscheck_venv.json` recompute the machinery by
independent implementations (41 checks in the pinned environment and 45 against statsmodels and arch in an isolated
one, none failed), and `repro_check.json` runs the scripts against the stored runs (eight recomputations, all
identical). `SHA256SUMS` and `outputs_manifest.json` give every output's sha256; every output that records the
pre-registration's sha256 records v1.0's, as computed. The scripts are the nine `util/ad-hoc/2026-12-04_lmu_reeval_l2_*.py`
(the note's Part D4.10 gives each one's role and sha256; four of them held v1.1's sha256 from the pull request that
landed it, v1.2's from the pull request that landed v1.2, v1.3's from the pull request that landed v1.3 and v1.4's from the pull request that landed v1.4, and hold v1.5's from the pull request that lands v1.5). The result review (lanes S and R, then one lane checking the editor's pass) is in `validation/l2a-review/`:
each lane's findings, fixes and report, the check's findings and fixes, the editor's record and the line's
decision-rule freeze lines.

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
