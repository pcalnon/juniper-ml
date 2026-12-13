# juniper-recurrence: The LMU Against Known-Good Implementations -- Comparisons C1 to C4 and C6 (Reevaluation Line L4)

**Project**: juniper-ml (LMU skill-study reevaluation arc, line L4: comparison against known-good implementations)
**Author**: Paul Calnon
**Created**: 2026-12-07 (UTC)
**Status**: v0.2, after the result review (HIGH rigor, three lanes, 2026-12-08: plan Part 9; the Validation record
below), its fixes applied. C1 to C4 and C6 run, with the K5 legs of C1 and C3 and K5's column of C6 run after K5 landed
(its final files at 2026-12-08T00:05Z); C3 graded per memory column under the decision rules' addendum 3, and C3, the
K5 legs and C6 re-run on 2026-12-08; C5 is line L5's.
**Specification**: Part 9 of `notes/JUNIPER_2026-12-03_JUNIPER-RECURRENCE_LMU-SKILL-STUDY-REEVALUATION-PLAN.md` (v0.7),
cited as "the plan".
**Binding rules**: `reports/2026-12-03_lmu-skill-reevaluation/preregistration_phase1.md` v1.1, sha256
`705b5d9e6f39e8851c62e477bc611dd331ff22108c1301ffb6090b83b13bcf2d`, cited as "the pre-registration": PR-6.3 (N3's
gates), PR-6.4 (E1's presence, which reads C1 to C3), PR-8.1 and PR-8.2. No PR-0.7 departure concerns C1 to C6.
v1.2, which changes none of these rules, replaces v1.1 at that path in the pull request that lands v1.2 (v1.1 is
frozen as `reports/2026-12-03_lmu-skill-reevaluation/validation/frozen/prereg_v1_1.md`); v1.3, which changes none of them either,
replaces v1.2 there in the pull request that lands v1.3 (v1.2 is frozen as
`reports/2026-12-03_lmu-skill-reevaluation/validation/frozen/prereg_v1_2.md`); v1.4, which changes none of them
either, replaces v1.3 there in the pull request that lands v1.4 (v1.3 is frozen as
`reports/2026-12-03_lmu-skill-reevaluation/validation/frozen/prereg_v1_3.md`); v1.5, which changes none of them
either, replaces v1.4 there in the pull request that lands v1.5 (v1.4 is frozen as
`reports/2026-12-03_lmu-skill-reevaluation/validation/frozen/prereg_v1_4.md`).
**Decision rules**: `reports/2026-12-03_lmu-skill-reevaluation/l4/comparisons/decision_rules.md`, written before any
comparison ran (sha256 `5ca3cbee5c2415acdcc17f00cb9cf9dcc445eced0d8b3161d6015e8315eab3a5` at 2026-12-07T23:21:41Z;
C2, C4 and C1 ran under it, as C6 first did), its addendum 1, appended before C3 ran (sha256 after it
`eca24ca96674c8f27c5a916e0a1c2a6c936c761f448d02b7ce0a39aed514f8d0`), its addendum 2, K5's mapping, appended after K5
landed and before any K5 output was compared (sha256 after it
`5a50b97832e452e8613c2986f7038aecd639bab03607a1c8f1b50b291e741bd1`), and its addendum 3, POST HOC, appended after the
result review and before the re-runs (C3 graded per memory column, and PR-6.4 read at the study's operating points
only; sha256 after it `75d44c6032e4c4b230708f8b3c2aa6008a7ba004ddcec6d49afb2948f6b7d2a5` at 2026-12-08T01:16:26Z; the
re-runs of C3, the K5 legs and C6 ran under it).
**Inputs from earlier lines**: line L0's audit,
`notes/JUNIPER_2026-12-03_JUNIPER-RECURRENCE_LMU-VS-VOELKER-2019-IMPLEMENTATION-AUDIT.md` (the ledger compared; N3's
points and gates), and line LD's audit, `notes/JUNIPER_2026-12-03_JUNIPER-RECURRENCE_LMU-EQUITIES-DATASET-AUDIT.md`
(its rulings decide which equities window C3 may use, gate G2). Both name the pre-registration's v1.0; v1.1 binds here.

---

## 1. Question

Do the model's memory and model (juniper-recurrence-model 0.6.0, pinned) agree with known-good implementations, and how
do its operational choices differ from theirs (the plan's Part 9)? The answer is evidence for explanation E1
(implementation defect) through PR-6.4, which counts a disagreement of C1, C2 or C3 beyond N3's gates at an operating
point the study ran, and for U4 (the pre-registration's PR-1.3 row reading "L4's C1 to C6"). This line reports the
evidence; it does not decide E1.

**Answer, in short.**

- **The matrices are the LMU's** (C1, PASS): the model's A and B equal K5's paper-alone transcription of equation (2)
  exactly (N1 again) and HiPPO-LegT's (K2) under the plan's exact transform to 2.2e-16, for every d from 1 to 64, and
  with the theta' = theta decoder they realize the same transfer function as nengolib's independent `PadeDelay` (K3) to
  7.7e-16 per coefficient (d 2 to 64).
- **The discretization and the memory are right up to d 12, right at d 16 normwise but not per memory column, and
  wrong at the study's d 24 and d 32** (C2 and C3, FAIL): normwise (the step matrices and C3's trajectories), against
  keras-lmu 0.9.0 (K1), scipy (K4) and K5 alike, within N3's FAITHFUL gate up to d 8, within ADEQUATE at d 12 and 16,
  and DEFECT at d 24 (2.4e-4 step matrices; 2.0e-4 trajectories at the study's theta 91, 2.1e-4 over C3's whole grid)
  and d 32 (0.11; 0.13), at constant and at real calendar gaps, under both drive conventions. Per memory column
  (PR-6.3's signal-relative error, which C3 grades since the decision rules' addendum 3 on every training window of its
  equities dataset), against K4 and K5 alike, d 16 is DEFECT at the study's theta 5 and 21 (3.1e-6 and 1.1e-6, both
  in `total_shares`) and ADEQUATE at theta 91 (4.0e-8), as line L0's G1 grades that dataset's d 16 cells; d 8 and
  d 12 are ADEQUATE there (1.3e-10 and 1.5e-10 at the study's points). This is J2 (juniper-recurrence#248), now
  confirmed by three references written independently of line L0's (K1 on TensorFlow's exponential; K4 and K5 on
  the scipy and mpmath exponentials L0's N3 also used).
- **The drive timing is the one documented**: at constant gaps the model's trajectory is K1's equation-(4) trajectory
  one step later; at the real gaps no shift aligns the two conventions; their DC group delays differ by exactly one
  step (C3).
- **Figure 3 is reproduced to 2e-5 and its rising error is the paper code's read misalignment** (C4, calibration
  PASS): with theta = T + 0.5, which aligns equation (4)'s decoder at delay T only, the error at delay T falls 196- to
  357-fold; Figure 3's MSE follows the read's offset squared (0.5 + 0.5 s/T steps from the target sample's center, one
  step at delay T). At d 100 the model's eigen route cannot compute the memory (71% off K1), a J2 finding.
- **Operationally the model differs from every reference** in what trains, the input scale, theta's units, the drive
  timing and the readout (C6, PASS: 70 cells, 157 verified locators).

## 2. The references as installed

Environments: `reports/2026-12-03_lmu-skill-reevaluation/l4/environments.json` (with `freeze_l4-k1.txt`,
`freeze_l4-k2.txt`, `freeze_l4-k3.txt`), built and verified by `util/ad-hoc/2026-12-04_lmu_reeval_l4_envs.py`
(`--verify --smoke` passed at 2026-12-07T23:04Z, before any comparison; 0 mismatches). Every installed
reference (K1, K2, K3) ran in its own interpreter (`-I -B`, one thread for every library, no GPU,
`TF_ENABLE_ONEDNN_OPTS=0`), and each run checked its interpreter's package versions against that record; K4 ran in
the model's own process (JuniperCascor1's scipy 1.17.1, recorded by `activate()`, not checked against a pin), and K5
in a JuniperCascor1 process of its own.

| Ref | What | Version as installed | Role here |
| --- | --- | --- | --- |
| model | juniper-recurrence-model 0.6.0, pinned (`tmp/reeval/pins/`), with the juniper-recurrence 0.8.1 app files | JuniperCascor1: CPython 3.14.7, numpy 2.5.3, scipy 1.17.1, mpmath 1.3.0; `activate()` of `util/ad-hoc/2026-12-03_lmu_reeval_pinned_env.py`, one BLAS thread | the system compared |
| K0 | the paper's code, `abr/keras-lmu` branch `paper` at `16ff3d40` (and `9e28b7f6`, the Mackey-Glass fix) | read, never run | C4's setup; C6 |
| K1 | keras-lmu 0.9.0 (`LMUCell`) | CPython 3.12.13, TensorFlow 2.19.1, keras 3.16.0, numpy 2.1.3, scipy 1.18.1 | C1 (transcription), C2, C3 (constant gaps), C4 |
| K2 | `state-spaces/s4` at `e757cef5`, `src/models/hippo/hippo.py` | CPython 3.12.13, torch 2.15.0+cpu, einops 0.8.2, numpy 2.5.5 | C1 |
| K3 | nengolib 0.5.2 (`PadeDelay`, `LegendreDelay`) with nengo 2.8.0 | CPython 3.8.20, numpy 1.24.4, scipy 1.10.1 | C1; C4's data generator (nengo's `WhiteSignal`) |
| K4 | `scipy.signal.cont2discrete` (ZOH), `scipy.linalg.expm` | JuniperCascor1's scipy 1.17.1 | C2, C3, C4 (the second path) |
| K5 | the paper-alone reference (another agent): `util/ad-hoc/2026-12-07_lmu_reeval_l4_k5_reference.py`, sha256 `f8c5c4a3...` (the value its `k5_statement.md` records) | numpy and mpmath only; run in JuniperCascor1's interpreter in a process of its own, without `activate()` (it imports nothing named juniper) | C1, C3 (and its group-delay formula), C6 |

Each reference was configured as its authors intend, from its own code or documentation: K1 as
`LMUCell(memory_d=F, order=d, theta=theta in steps, hidden_cell=None, kernel_initializer=None, dtype="float64")` in
`keras.layers.RNN(return_sequences=True)`, the documented "no weights" identity read-in, with its default discretizer
"zoh" (`tf.linalg.expm` of the augmented system at a unit step, so a gap dt at window theta is K1's theta / dt); K2's
`transition()` as published; K3's delays with their default `p = order - 1`. K1's and K0's code (the ABR license) is
cited, never copied. K3's `PadeDelay` refuses order 1 ("p (0) must be integer >= 1"), so C1's K3 leg covers d 2 to 64.

## 3. Method

- **Rules before results**: `decision_rules.md` fixed every choice the plan leaves (C2's and C3's tolerances, which are
  N3's gates; the (d, theta, dt) points; C4's calibration factor; the LD-ruled window and features for C3; the K3
  leg's gate) and the CPU budget (at most 3 cores, a 2-hour ceiling) before the first run; its sha256 and the UTC are in
  `tmp/reeval/l4/compare/LOG.md`. Addendum 1 (before C3 ran) added C3's second path at the real gaps (below). Before
  the rules, at 2026-12-07T23:12Z, page 4's vector trace had been extracted and its marks and ticks listed to locate
  Figure 3's axes (`tmp/reeval/l4/compare/fig3/`; no line in `LOG.md`), so C4's calibration factor was fixed with Figure
  3's marks in view but before any reference ran (the first K1 run started at 23:30:35Z).
- **Addendum 3** (POST HOC: written on 2026-12-08 after the result review, before the re-runs; the rules it applies,
  PR-6.3's N4 and PR-6.4, were pre-registered): C3 is also graded per memory column, on a window set (every training
  window of C3's equities dataset, 6,730 windows from five tickers, each at its own calendar gaps), by PR-6.3's
  signal-relative error (the cross-window standard deviation of the readout state's error over the reference's, per
  feature and order; a numerically constant column is reported, not graded) beside the normwise one; every C3 entry
  carries a study-point flag (N3's study points), and PR-6.4 reads C3's DEFECT grades at study points only.
- **Gates and quantity** (PR-6.3, as line L0-N operationalized N3 in `tmp/reeval/l0n/DECISION_RULES.md`): a relative
  error <= 1e-12 is FAITHFUL, <= 1e-6 ADEQUATE, above it DEFECT ("beyond N3's gates"); for step matrices the Frobenius
  max(rel(Abar), rel(Bbar)), or the step's action where Abar underflows. A grade is flagged reference_limited where the
  references' own disagreement exceeds one tenth of the gate just above the measured value.
- **Two independent paths** for every headline number (plan Part 4.4): K1 and K4 (C2; C3 at constant gaps; C4); K4 and
  K5, with K4mp, an mpmath exponential at 40 digits, beside them (C3 at the real gaps); float64 and mpmath (C1, K2 leg); exact
  rational coefficients and mpmath transfer-function values (C1, K3 leg); Figure 3's marker centers and polyline
  vertices (C4); summed impulse responses and the closed form (C3's group delays); K4 and K4mp, with K5 in its own
  leg, on the window set (C3 per memory column, addendum 3).
- **Scripts** (each takes the pre-registration's sha256 from the shared module, v1.1's when the comparisons ran,
  v1.2's from the pull request that landed v1.2, v1.3's from the pull request that landed v1.3, v1.4's from the pull request that landed v1.4 and v1.5's since the pull request that lands v1.5, refuses on a mismatch, checks the pins through `activate()`, and records
  in its output the pre-registration's path, version and sha256, the decision rules' sha256, `activate()`'s record and
  each reference's versions): `util/ad-hoc/2026-12-07_lmu_reeval_l4_compare_common.py` (shared),
  `util/ad-hoc/2026-12-07_lmu_reeval_l4_c6_operational.py`, `util/ad-hoc/2026-12-07_lmu_reeval_l4_c2_discretization.py`,
  `util/ad-hoc/2026-12-07_lmu_reeval_l4_c4_capacity.py`, `util/ad-hoc/2026-12-07_lmu_reeval_l4_c1_matrices.py`,
  `util/ad-hoc/2026-12-07_lmu_reeval_l4_c3_trajectories.py`, `util/ad-hoc/2026-12-07_lmu_reeval_l4_k5_legs.py` (the K5
  legs).
- **Outputs**, under `reports/2026-12-03_lmu-skill-reevaluation/l4/comparisons/`: `decision_rules.md`,
  `c6_operational.json` and `c6_operational.md`, `c2_discretization.json`, `c4_capacity.json`, `c1_matrices.json`,
  `c3_trajectories.json`, `c1_k5.json`, `c3_k5.json`, and `SHA256SUMS` over the directory. Large arrays stay under
  `tmp/reeval/l4/compare/xfer/` (the editor's re-runs' under `tmp/reeval/l4/editor/rerun/xfer/`).

## 4. C6 -- the operational table

**Outcome: PASS** (`c6_operational.json`; the table itself is `c6_operational.md`): 70 cells (ten rows by the model
and K0 to K5), 157 citations, each quotation verified at its locator and each cited file's sha256 recorded. K5 is a
memory alone, offering both drive conventions by choice. The differences that matter for the study:

| Row | The model | The paper's code (K0) and keras-lmu (K1) |
| --- | --- | --- |
| What trains | only the readout; A, B and theta fixed; an identity read-in per feature | K0: encoders and kernels by default (A, B fixed); its capacity task trains nothing (epochs 0). K1: the input kernel, hidden cell and optionally theta |
| Normalization | raw levels drive the memory; the readout standardizes the memory block on the training fold | K0's capacity task scales each sequence to max abs 1; K1 adds none |
| Theta's units | calendar days, while the declared `time_unit` defaults to "steps" | time steps (K0, K1); seconds (K3) |
| Optimizer, epochs | closed form (least squares, ridge, GCV); the optional MLP by Adam, up to 200 epochs | Adam: 0 epochs (capacity), 500 (Mackey-Glass), 10 (psMNIST) |
| Regularization | ridge, GCV over 60 values from 1e-6 to 1e3 | K0: none, a best-validation checkpoint; K1: all off by default |
| Typical d, theta | d 16; theta the median window span | d 100, theta T - 0.5 (capacity); d 256, theta 784 (psMNIST); d 4, theta 4, four layers (Mackey-Glass) |
| Drive timing | u[k-1] drives the step into t[k] | equation (4): u_t enters m_t (K0, K1; K3 within one step call) |
| Layers | one memory per feature, one readout | one cell (capacity, psMNIST) or four stacked layers (Mackey-Glass) |
| Readout timing | the last valid step of each window | every step (capacity), the last step (psMNIST); K1 the caller's |

Two facts about the references themselves: K0's `LMUCell` docstring says "By default the window lengths are trained via
backpropagation," while its code uses theta only at construction (`lmu/lmu.py` lines 36 and 107 to 108); and K2's
transition classes discretize by the bilinear rule, their ZOH raising `NotImplementedError`
(`src/models/hippo/transition.py` lines 129 and 146 to 147), so K2 enters only as matrices (C1).

## 5. C2 -- Abar and Bbar at fixed steps

**Outcome: FAIL** at the study's d 24 and d 32 (`c2_discretization.json`). Points: N3's 661 (d, dt, theta), 276 of
them the study's own and 385 a grid (d 1 to 32, 48, 64, 100; dt/theta 1e-4 to 10). Each was graded against K1 and
against K4 separately.

| Study d | Points | Worst against K1 | Worst against K4 | Grade (both) | K1 against K4 |
| --- | --- | --- | --- | --- | --- |
| 1 | 28 | 2.2e-16 | 2.5e-16 | FAITHFUL | 4.3e-16 |
| 2, 3, 4, 6 | 8 each | 2.8e-16 to 6.1e-15 | 4.1e-16 to 6.1e-15 | FAITHFUL | <= 5.6e-16 |
| 8 | 88 | 2.28e-13 | 2.30e-13 | FAITHFUL | 1.0e-13 |
| 12 | 8 | 1.789e-11 | 1.789e-11 | ADEQUATE | 1.2e-15 |
| 16 | 104 | 5.4938e-9 | 5.4938e-9 | ADEQUATE | 4.8e-13 |
| 24 | 8 | 2.4346e-4 | 2.4346e-4 | DEFECT | 2.7e-15 |
| 32 | 8 | 0.10607 | 0.10607 | DEFECT | 4.3e-15 |

- The two references never disagree on a grade (661 of 661 points), and give the d 24 and d 32 headline errors to 11
  and 15 significant digits alike. On the grid the first DEFECT d is 20 (1.29e-6), as line L0's N3 found against an
  extended-precision reference; at d 48, 64 and 100 the model's errors are 33, 0.65 and 1.3.
- The references' own agreement: at most 4.8e-13 at the study's points; on the grid at most 4.0e-7 (d 100, dt/theta
  3.16, where N3 measured K4's own error at 3.0e-7). Three grades are reference_limited: two FAITHFUL ones (the grid's
  d 2 at dt/theta 10; a d 8 study point at dt/theta 1.8, 1.4e-13 against a reference disagreement of 1.0e-13) and the
  grid's d 100 at dt/theta 3.16, a DEFECT of 0.81 that stands although the references' 4.0e-7 cannot certify below
  1e-6. K1's second read path (its impulse response) matched the matrices read from the
  cell to 5.9e-16, within the 1e-15 the rule required.

## 6. C4 -- the capacity task (Figure 3)

**Outcome: PASS** (the calibration, the plan's pass condition; `c4_capacity.json`). The setup is K0's capacity notebook
(cells 2 and 4): 200 sequences of nengo's `WhiteSignal` at 10 Hz from `RandomState(0)`, each scaled to max abs 1, 2.5 T
steps, delays `linspace(0, T, 5)`, the equation-(3) decoder untrained, MSE over the 100 test sequences from step T on.
The data were generated by nengo 2.8.0 in K3's environment (sha256 of each file in the output).

- **Calibration**: Figure 3's LMU-0 values were read from the paper's vector graphics (page 4 of
  `papers/NeurIPS-2019-legendre-memory-units-continuous-time-representation-in-recurrent-neural-networks-Paper.pdf`,
  `mutool draw -F trace`, mutool 1.27.0); the marker centers and the polyline vertices agree to 2.4e-6 decades. K1 under
  equation (4)'s drive at theta = T - 0.5, d 100, reproduces all eight values (T 100 and 1000, delays T/4 to T) to
  ratios between 0.99999 and 1.00002, against the rule's factor of 1.25; K4 duplicates every one (outputs within 1.6e-13
  of K1's over all 108 configurations). The notebook's data are therefore reproduced as well. At delay 0, which the log
  axis cannot show, K1's MSE is 2.5e-4 (T 100) and 3.1e-6 (T 1000).
- **The misalignment**: at the notebook's theta the error rises with delay (P1 holds: 7.2e-3, 1.04e-2, 1.40e-2, 1.81e-2
  at T 100). With theta = T + 0.5, which aligns equation (4)'s decoder at delay T only, the error at delay T falls
  357-fold at T 100 and 196-fold at T 1000 (P2 holds); at delays s below T the read stays 0.5 (1 - s/T) steps off the
  center of the target sample's hold interval, so its falling profile (2.6e-3, 1.2e-3, 3.0e-4, 5.1e-5 at T 100) is
  that residual offset, not the memory's own. Figure 3's rising error is the misalignment the plan's Part 3.3 named,
  growing with delay: at the notebook's theta the read lies 0.5 + 0.5 s/T steps from that center (one step at delay
  T), and the MSE follows that offset squared. Read at the center at every delay (rho = (s + 0.5)/theta), the memory's
  own error is 8e-6 to 9e-6 at T/4 to 3T/4 and 5.1e-5 at T (T 100), 8e-10 to 9e-10 and 1.0e-6 (T 1000): flat, and
  higher at delay T, where theta = T + 0.5 puts the read at the window's far end (4x to 6x the interior once a
  start-of-sequence transient in the first T/2 outputs is excluded), two to five orders of magnitude below Figure 3
  (result review, lane R2). The notebook's comment cites nengolib issue 169 for the "- 0.5"; nengolib's step function
  multiplies a system without passthrough by z "to make our system behave like it does in Nengo", so the correction
  may fit Nengo's simulator, whose timing was not read; that issue was not read.
- **The drives at aligned theta** (equation (4) at T + 0.5, the model's drive at T - 0.5), d 100: within 1% of each
  other at delays T/4 to T, except at T 100 and delay T, where the model's drive is lower (3.6e-5 against 5.1e-5, ratio
  0.70), so the stated prediction P4 (agreement within a factor 1.25 at every such delay) fails at that one point.
- **O3's cost** (the model's drive cannot see u_t): at d 100 the delay-0 MSE is 78 to 173 times equation (4)'s (1.95e-2
  at T 100, the plan's round-1 lead of 2e-2). The stated prediction P3, "at least ten times at every (T, d, theta)",
  fails: at d 1 to 16 the 10 Hz signal (theta omega near 63 radians) exceeds the memory's capacity, every delay's error
  is 0.05 to 0.14 under either drive, and the ratio is 0.71 to 1.9.
- **The model against the references** under the same drive and theta (decoded outputs over the test half): at most
  6.4e-13 up to d 8, at most 5.8e-11 at d 12 and 4.0e-9 at d 16 (ADEQUATE); at d 100, 0.71 (71%). The last is a J2
  finding, not a comparison (the plan): the paper's capacity d lies far beyond the eigen route's range.

## 7. C1 -- A and B, d 1 to 64

**Outcome: PASS** for every leg (`c1_matrices.json`; the K5 leg in `c1_k5.json`).

- **K5**: its `lmu_matrices(d)` and `lmu_matrices_int(d)` equal the model's A and B exactly at every d from 1 to 64.
  K5 writes equation (2) literally (addendum 2), so this leg is an independent transcription, N1 again, like the
  transcription checks below; C1's independent legs are K2 and K3.

- **K2 (`'legt'`)**: A_t = 1/2 S A S^-1, B_t = 1/2 S B, S = diag((-1)^i / sqrt(2i + 1)), against `transition('legt', d)`:
  worst 2.2e-16 over d 1 to 64 in float64 (path 1; the gate is 1e-15), 1.2e-16 in mpmath at 40 digits (path 2).
- **K3 (`PadeDelay(1, d)`)**, d 2 to 64: the transfer functions computed in exact rational arithmetic, the model's
  (A, B) with C = 1^T against K3's float64 realization, agree to 7.7e-16 per coefficient (worst at d 59; the rule's gate
  is N2's 1e-12, and every d also meets the plan's 1e-15); mpmath values of H(s) at five points agree to 2.3e-15. The
  exact machinery was itself checked: the model's transfer function equals the closed-form [d-1/d] Pade approximant of
  exp(-s) exactly at every d.
- **Transcription checks** (N1 again, not independent agreement): K1's `_gen_AB`, K2's `'lmu'` and K3's
  `LegendreDelay` equal the model's A and B exactly at every d.

## 8. C3 -- memory trajectories on identical inputs

**Outcome: FAIL** at d 24 and d 32, and per memory column at d 16 (theta 5 and 21; addendum 3)
(`c3_trajectories.json`). Inputs, 64 steps and 24 channels: band-limited noise (3), steps (2), impulses at k 0, 31, 62
and 63 (4), and one real equities window per feature (15): the first training window of `sector5_2015-2022_lb64` (CAT,
2015-01-02 to 2015-04-06), a development dataset on which line LD rules all 15 columns USABLE
(`reports/2026-12-03_lmu-skill-reevaluation/ld/rulings_and_corrections.json`). Gaps: G0 constant 1;
G1 that window's own (1, 3 and 4 days); G2 the first training window whose gaps include 2 days as well (index 165).
d 1 to 32 (the study's ten) and theta 5, 21 and 91. Of these 30 (d, theta) pairs, 14 are not operating points the
study ran (N3's study points: d 2, 3, 4, 6, 12, 24 and 32 ran only at theta 44 and 91), contrary to the decision
rules' "every C3 point lies at the study's operating points"; they are reported, and PR-6.4 reads the other 16 (at
d 24, theta 91: 1.8e-4 to 2.0e-4; the grid's 2.1e-4 is theta 21). The decision rules' addendum 3 corrects that
sentence, and every C3 entry now carries a `study_point` flag: true when its (d, theta) and every gap it uses are an N3
study point (d 1, 8 and 16 at theta 5, 21 and 91; d 2, 3, 4, 6, 12, 24 and 32 at theta 91).

| d | G0, against K1 | the one-step-shift identity | G1 and G2, against K4 | against K4mp | Grade (normwise) |
| --- | --- | --- | --- | --- | --- |
| 1 to 4 | <= 1.2e-13 | <= 1.2e-13 | <= 1.7e-13 | <= 1.6e-13 | FAITHFUL |
| 6, 8 | <= 4.2e-13 | <= 4.2e-13 | <= 8.1e-13 | <= 7.5e-13 | FAITHFUL (11 entries reference_limited) |
| 12 | 2.5e-11 | 2.5e-11 | 3.4e-11 | 3.4e-11 | ADEQUATE |
| 16 | 5.1e-9 | 5.1e-9 | 5.4e-9 | 5.4e-9 | ADEQUATE |
| 24 | 1.8e-4 | 1.8e-4 | 2.1e-4 | 2.1e-4 | DEFECT |
| 32 | 0.13 | 0.13 | 0.12 | 0.12 | DEFECT |

- Under both conventions, the model's own ("prev") and equation (4) as the harness's `alignment: current` implements it
  ("curr"), the model equals K1 fed the same convention at constant gaps and K4 at the real gaps, with the grades above.
  The references agree with each other to at most 3.3e-11 (K1 against K4) and 9.2e-11 (K4 against K4mp).
- **K5** (`c3_k5.json`): K5's convention "b" (a hold of the last observed value) is the model's, and its "a" (u_k over
  the gap ending at t_k) is equation (4)'s as the harness implements it. Against K5, the model's grades are the same as
  against K4 at every d (worst 5.4e-9 at d 16, 2.1e-4 at d 24, 0.13 at d 32; 11 FAITHFUL entries at d 6 and 8
  reference_limited), and K4 and K5 agree to 8.7e-11 or better.
  On the window set (addendum 3), against K5 the model's per-column grades, and C3's grades, equal those against K4
  at every (d, theta) and convention (at d 16, 3.1e-6 at theta 5, 1.1e-6 at theta 21 and 4.0e-8 at theta 91),
  and K4 and K5 agree there to 7.3e-12 or better at the study's points (8.3e-9 anywhere; reference_limited only at
  d 2, theta 5, FAITHFUL and off-study).
- **The plan's identity at constant gaps**: the model's trajectory at step k equals K1's equation-(4) trajectory
  (u_0 included) at step k - 1, within the same grades (the table's third column). K1's prev feed is that input delayed
  one step behind a leading 0, so K1-prev at step k equals K1's equation-(4) trajectory at step k - 1 bit for bit (30
  of 30 configurations): the third column repeats the first by construction and is not a second check.
- **No shift aligns the conventions at the real gaps**: with u_0 set to 0, K4's "prev" at step k against its "curr" at
  step k - 1 is exactly 0 at G0 and 9.6e-3 to 2.9 (relative, per channel, every d and theta) at G1 and G2, because each
  sample is paired with a different gap.
- **The DC group delay** (impulse response of the theta' = theta decoder, theta 5 and 21, d 4, 8, 16): the two
  conventions differ by exactly 1.000 step in K1, K4 and the model; each lies within 0.016 to 0.16 steps of theta + 0.5
  and theta - 0.5 (the zero-order hold at a few steps per window). K1's and K4's summed responses match the closed form
  to 1.4e-14 steps; the model's match it to 2.5e-12 at d 4 and 8 and deviate by 2.0e-9 and 5.5e-8 at d 16, its ADEQUATE
  numerics accumulated over 500 and 2,100 steps. K5's own group-delay formula (`dc_group_delay`) gives the same values
  to 7.1e-15 steps under both conventions.
- **The readout state's change between conventions** at the real gaps (median over channels, d 1 to 16): 0.08% to 3% on
  the equities features, 2% to 55% on the noise, 100% or more on the impulses.

**Per memory column** (the decision rules' addendum 3, POST HOC; `c3_trajectories.json`, `window_set` and `grades`).
PR-6.3 grades a memory trajectory normwise and per memory column, signal-relative across windows, which C3's one
window per feature cannot give. C3 therefore also runs every training window of `sector5_2015-2022_lb64` (6,730
windows of 64 steps from five tickers, each at its own gaps of 1 to 4 days) at each (d, theta) and convention, and
grades the readout state (the last step) of the model against K4, K4mp beside it: per (feature, order), the
standard deviation over windows of the error over that of K4's state, and normwise, per window and feature. A column
whose reference spread is below 1e-8 of its feature's mean absolute input is numerically constant, reported and not
graded (between 1 and 63 columns per entry: `split_ratio`, 0 in every window, and higher orders of near-constant
features).

| d | The study's theta | Per column, worst at the study's points | Normwise (window set) | Grade at the study's points | The off-study theta (5, 21) |
| --- | --- | --- | --- | --- | --- |
| 1 | 5, 21, 91 | 3.6e-15 | 3.8e-15 | FAITHFUL | none |
| 2, 3, 4, 6 | 91 | <= 3.8e-13 | <= 2.7e-14 | FAITHFUL | FAITHFUL or ADEQUATE per column (<= 5.3e-8) |
| 8 | 5, 21, 91 | 1.3e-10 | 1.0e-12 (8.8e-13 against K5) | ADEQUATE | none |
| 12 | 91 | 1.5e-10 | 3.2e-11 | ADEQUATE | ADEQUATE (<= 2.4e-8) |
| 16 | 5, 21, 91 | 3.1e-6 (theta 5), 1.1e-6 (theta 21), 4.0e-8 (theta 91) | 6.5e-9 | DEFECT at theta 5 and 21, per column | none |
| 24 | 91 | 2.2e-3 | 2.3e-4 | DEFECT | DEFECT (per column up to 0.48) |
| 32 | 91 | 0.65 | 0.16 | DEFECT | DEFECT (per column up to 231) |

- At d 16 the DEFECT columns are all `total_shares` (four at theta 5 under the model's drive and three under
  equation (4)'s, the worst at order 7; one at theta 21 under each, order 5), whose columns spread little across windows
  beside the level near 1e9 that the error scales with; the normwise error stays at 6.5e-9 or less. Line L0's G1
  grades this dataset's d 16 cells per column likewise (DEFECT at theta 5 and 21, ADEQUATE at theta 91).
- K4mp gives the same per-column grade, and the same grade for the leg, as K4 at every entry, and the two references
  agree to 6.0e-12 or better at every study point, so no grade there is reference_limited (one FAITHFUL grade off the
  study's points is: d 2, theta 5). The one grading the references split is the window-set normwise one at d 8 and
  theta 5 under the model's drive: 1.0e-12 against K4 (ADEQUATE), 8.6e-13 against K4mp and 8.8e-13 against K5
  (FAITHFUL), the references differing by 2.2e-13 to 2.5e-13 there; the per-column grade, ADEQUATE against all
  three, decides that point.

## 9. C5 -- not this line's

C5 (the ablation ladder from the model to the paper's LMU) runs under line L5's pre-registration in Phase 2, with
T2.1's Mackey-Glass runs (the plan's Part 4.2). Nothing of it was run here.

## 10. What PR-6.4 reads

PR-6.4 counts toward E1's presence "one of L4's comparisons (C1 to C3) disagrees beyond N3's gates there", at an
operating point the study ran.

| Comparison | Beyond N3's gates at the study's operating points? | Where |
| --- | --- | --- |
| C1 | no (K2 and K3 legs; K5's leg is a transcription of equation (2), N1 again) | every d from 1 to 64 within its gate |
| C2 | **yes** | all 8 study points at d 24 and all 8 at d 32 (16 of 276), against K1 and K4 alike |
| C3 | **yes** | per memory column, d 16 at theta 5 and 21 (both conventions, the real gaps, against K4 and K5 alike; addendum 3); normwise and per column, d 24 and d 32 at theta 91, the only C3 theta the study ran at those d, at constant and real gaps, both conventions, against K1, K4 and K5 alike (theta 5 and 21 there are off-study grid points, DEFECT too, not read) |

These are the eigen route's numerics, the J2 row (juniper-recurrence#248), which line L0's N3 and N4 already grade
DEFECT at the same points (per column, L0's G1 grades 89 study cells at d 16 DEFECT, this dataset's among them at theta
5, 10, 21, 42 and 63 and its data-driven multi-theta cells). This line confirms them with three references written
independently of line L0's and of each other in code: K1 on TensorFlow's exponential, K4 on scipy's and K5 on
mpmath's, the two exponentials L0's N3 also used (K5 calls the same `mpmath.expm` on the same augmented matrix as
line L0's N3 reference and K4mp; its self-test T03 checks those values against Taylor stepping and an
eigendecomposition, neither of which uses `mpmath.expm`). Up to d 12 every comparison is within N3's gates, and at
d 16 normwise; per memory column C3 grades d 16 DEFECT at the study's theta 5 and 21. C4 and C6 are not read for E1
(U4 and the plan's Part 3.3 read them).

## 11. Findings and defects

1. **J2 confirmed independently** (C2, C3; C4 at d 100): no new defect; per memory column it reaches d 16 at the
   study's theta 5 and 21 (C3, addendum 3), as line L0's G1 found. Proposed comment on juniper-recurrence#248: item 1
   of `tmp/reeval/l4/compare/PROPOSED_ISSUE_COMMENTS.txt`, whose text the result review corrected (the replacement is
   in `tmp/reeval/l4/editor/PROPOSED_ISSUE_COMMENTS_corrections.txt`; not filed, the orchestrator posts it).
2. **The model's A and B are the LMU's** exactly (equal to K5's paper-alone transcription of equation (2), N1 again),
   HiPPO-LegT's under the stated transform, and realize the Pade delay that nengolib realizes independently (C1).
3. **The drive timing is the documented one** (P4 of line L0's ledger, an UNDOCUMENTED-DEVIATION there): confirmed at
   constant gaps as an exact one-step shift of equation (4), and at the real gaps as a different pairing of samples and
   gaps (C3). Its cost on a task with an accurate memory is the delay-0 error (C4: 78 to 173 times equation (4)'s).
4. **Figure 3's rising error is the paper's code's misalignment** (its MSE follows the read's offset squared, 0.5 +
   0.5 s/T steps; theta = T + 0.5 aligns delay T only; the memory's own error, two to five orders of magnitude smaller,
   is flat at T/4 to 3T/4 and higher at the window's far end) (C4); recorded for the arc and for line L5's T1.1 (item 2
   of the same proposed-text file, information only, whose text the result review corrected: the replacement is in
   `tmp/reeval/l4/editor/PROPOSED_ISSUE_COMMENTS_corrections.txt`).
5. **Operational differences** (C6): the reference implementations train their encoders, kernels and hidden layers by
   Adam on standardized or scaled inputs measured in steps, with the drive of equation (4); the model trains a
   closed-form readout on raw-level memories in calendar days, with the drive one step late. PR-6.4 routes such
   differences to E2 and E3 (O3's drive as PR-7.5 says); measuring their cost is C5's and line L5's.

## 12. Not run, and why

- C5: line L5's (Phase 2).
- Nothing of K5's was pending at the end: its `SHA256SUMS` was first written at about 2026-12-08T00:04:43Z, and the
  check logged at 00:04:57Z (`tmp/reeval/l4/compare/LOG.md`) saw a `k5_statement.md` (sha256 `871d05de...`) that K5's
  author replaced at 00:05:01Z (file times; sha256 `554ab039...`, `SHA256SUMS` rewritten; K5's own log,
  `tmp/reeval/l4/k5/LOG.md`, records it at 00:05:20Z and the author done at 00:05:36Z). Addendum 2 was therefore
  written while K5 was being finished. The K5 legs re-checked the sums at 00:07:07Z and ran on the final files (their
  first outputs recorded `554ab039...`), as did C6's K5 column (checked at 00:09:11Z). After the result review
  corrected the statement's independence record (R3-1 to R3-3, sha256 now `34e5bf62...`), the K5 legs and C6 were
  re-run on 2026-12-08 and record the new value (the Validation record).
  Two observations about K5 for the result review's lane 3 and the orchestrator (K5's files were not edited and its
  author was not contacted): pre-commit's doc-link hook failed on
  `reports/2026-12-03_lmu-skill-reevaluation/l4/k5/k5_statement.md` lines 365 to 367, where its independence record
  quotes three lines of the memory index with their links (fixed after the result review, R3-1: the quotations are
  now code spans); and that record discloses that the index's line "ZOH wrong from d17 (#248)" was in its author's
  context from the start.
- K0 was read, never run (the plan).
- Process notes: C6's first run failed one locator (a quotation on line 27, cited as 26) and was rerun after the
  citation was fixed; its K3 drive-timing cell was narrowed to the code's facts; C4's first run stopped on an axis-tick
  count (the spines share the ticks' width) before any comparison; C3 was rerun once to add two items its frozen rule
  names (the reference_limited flags, the group delay per leg), changing no grade. Each is in
  `tmp/reeval/l4/compare/LOG.md` except C4's stopped first run, which has no line there (the script was last edited
  at 23:39:03Z, just before the run that wrote `c4_capacity.json`). The first outputs of C6 (23:28Z) and C3 (23:57Z)
  were overwritten by their reruns, so only `LOG.md`'s counts record them.

## 13. Cost

About 15 CPU-minutes in all (the environment check 22 s, C6 under 2 s over four runs, C2 27 s, C4 214 s, C1 375 s, C3
146 s over two runs, the K5 legs 86 s, a timing probe 15 s), never more than 2 cores at once, against the stated
ceiling of 2 CPU-hours.

The editor's re-runs after the result review (2026-12-08): C3 785 CPU-seconds (its window-set leg most of it), the
K5 legs 2,968 (K5's window-set leg, 100,950 trajectories per (d, theta) and convention in two processes, most of it)
and C6 0.5, with a smoke test and probes about one CPU-minute more: about 64 CPU-minutes, never more than 2 cores at
once, inside addendum 3's ceiling of 2 CPU-hours (its estimate was about 55 CPU-minutes).

## Validation record

### Result review, 2026-12-08 (HIGH, three lanes)

The plan's Part 9 result review ran blind on 2026-12-08, from 00:12Z to 01:03Z, in three lanes under one common brief
(`tmp/reeval/briefs/L4C_REVIEW_COMMON.md`). Each lane re-derived from the code, the references and the paper, not from
this note, and wrote only in its own directory. Their findings and text fixes are archived in
`reports/2026-12-03_lmu-skill-reevaluation/validation/l4c-review/` (`lane-R1/`, `lane-R2/` and `lane-R3/`, with lane
R3's extract of K5's author's transcript, `k5_tool_calls.json`, and its audit, `k5_access_audit.txt`; and a
`SHA256SUMS`). Each archived file is the lane's own byte for byte, except that line 55 of `lane-R3/findings.txt` puts its
quotation of the memory-index link R3-1 is about in a code span, as R3-1 does for K5's statement: the doc-link checker
reads `.txt` files too, and failed on it (the lane's file has sha256 `1322f481...`, the archived copy `638ee9db...`). The
pinned secret scanner finds nothing in the archive, with a positive control. The lanes' probes stay in
`tmp/reeval-l4c-review/`.

| Lane | Lens | What it re-derived | Verdict and counts |
| --- | --- | --- | --- |
| R1 | reproduction | Rebuilt K1, K2 and K3 in its own directory from `environments.json` (`--rebuild`; `--verify --smoke`: 0 mismatches; the freezes and every installed file byte-identical but for shebang and install-path lines). Re-ran C1, C2, C3, C4, C6 and the K5 legs from copies of the scripts pointed at its directory: 31,775 of 31,804 numeric leaves bit-identical, the other 29 CPU or wall times; `c6_operational.md` and the 16 exchanged arrays byte-identical. Re-ran K5's self-test (10 of 10 tests, 625 of 625 criteria). Checked the decision rules' timeline by file times, recomputed every headline number from the per-point records, and ran an independent mpmath path for C1's K2 leg, C2, C3 at G0, C3's group delays, C4's calibration and K5's golden pair: every value agreed within the references' own precision | yes-with-fixes: 0 BLOCKER, 0 MAJOR, 2 MINOR, 4 NIT |
| R2 | the equivalence claims | C1 (K2's transform exact in rational arithmetic; K3's `PadeDelay` to 7.68e-16 at d 59; the model's transfer function equal to the closed-form Pade approximant), C2 (a 50-digit mpmath reference at d 12, 16, 24 and 32), C3 normwise against a long-double mpmath reference, the K5 legs' mapping (the swapped mapping fails, at 1.58), C4's data regenerated bit-identical and Figure 3 reproduced, C6's counts and locators; then PR-6.3's per-column gate on C3's dataset (R2-1), the study points C3 used (R2-2) and the mechanism of C4's misalignment (R2-3) | yes-with-fixes: 0 BLOCKER, 3 MAJOR, 3 MINOR, 3 NIT |
| R3 | K5's independence | K5's author's transcript (`agent-a12c7ae0c9b2eb70e.jsonl`): 102 tool calls, every file opened within its brief's allow-list, no web, MCP, git or `juniper*` call; the context the harness preloaded (of it, only the memory-index fragment "ZOH wrong from d17 (#248)" concerns the discretization, and it is first echoed in K5's own disclosure); K5's module loads no scipy or juniper module; its golden values reproduce, and the lane's own Pade-route mpmath pair equals K5's float64 pair bit for bit | yes-with-fixes: 0 BLOCKER, 1 MAJOR, 0 MINOR, 4 NIT |

K5's independence (the plan's Part 9, check 3) is confirmed from its author's transcript: 102 tool calls, every file
opened within its brief's allow-list, and no web, MCP, git or `juniper*` call. The harness preloaded the memory index's
line "ZOH wrong from d17 (#248)", which K5's statement discloses in its independence record; no action before that
disclosure refers to it. 58 of the transcript's 66 thinking blocks carry no text, so the check covers the actions and
the visible text only (R3-5).

The 20 findings and their 28 text fixes (lane R1 6, lane R2 16, lane R3 6) were applied by the line's editor with
`util/ad-hoc/2026-12-03_lmu_reeval_apply_fixes.py`, one target per call, on copies: 26 applied as written, R1-1 skipped
as the duplicate of R2-5, and R2-1c, whose span R3-4 had changed first, merged with it by hand. Five texts were then
changed by hand to state the re-runs' results (R2-1a, R2-1b, R2-1d, R2-2a and R1-2b's last sentence), and the hand
merge of R2-1c with R3-4 likewise. By finding: 13 applied, 5 applied with a change, 2 rejected.

| Id | Severity | Finding, in short | Disposition | What changed |
| --- | --- | --- | --- | --- |
| R1-1 | MINOR | section 1 gave C6's counts before K5's column (60 cells, 141 locators) | applied, as R2-5 (the same defect; R1-1's entry skipped) | section 1: 70 cells, 157 locators |
| R1-2 | MINOR | the line's "K5 landed" check saw a statement K5's author replaced seconds later | applied with a change: R1-2a and R1-2b applied and re-wrapped; R1-2b's last sentence now says that the first outputs recorded `554ab039...` and the re-runs record `34e5bf62...`; recorded as a fact below | the header; section 12 |
| R1-3 | NIT | the environment check passed at 23:04Z, not 23:03Z | applied | section 2 |
| R1-4 | NIT | Figure 3's trace exploration and C4's stopped first run are missing from the line's log | applied (re-wrapped); recorded as a fact below | sections 3 and 12 |
| R1-5 | NIT | each output copies the environment's path from the record, not from the live interpreter | rejected for this line's files, as the lane proposed: changing the common module would orphan the sha256 every output records; carried for later scripts | none |
| R1-6 | NIT | the environment record pins versions, not wheel hashes | rejected for this line: the lane addressed it to the orchestrator for later records, and the environment record is outside this editor's files; carried | none |
| R2-1 | MAJOR | C3 graded normwise only; PR-6.3 grades a trajectory per memory column too, and per column d 16 fails | applied with a change: R2-1a, R2-1b and R2-1d applied and R2-1c merged by hand with R3-4; then C3 was graded per memory column itself (addendum 3, re-run), and the texts now state C3's own per-column grades (d 16 DEFECT at theta 5 and 21) in place of "C3 graded normwise only" and the lane's figures | sections 1, 3, 8, 10 and 11; `decision_rules.md` (addendum 3); `c3_trajectories.json`, `c3_k5.json` |
| R2-2 | MAJOR | 14 of C3's 30 (d, theta) pairs are not operating points the study ran | applied with a change: R2-2a applied; addendum 3 corrects the rule's sentence and flags every C3 entry by study point, and the PR-6.4 row is restated from the re-runs' own reading | sections 8 and 10; addendum 3 |
| R2-3 | MAJOR | theta = T + 0.5 aligns delay T only; Figure 3's MSE follows the read's offset squared | applied with a change: R2-3a to R2-3c applied, and section 1's "one-step misalignment" made "read misalignment" (the offset is one step only at delay T); the corrected text for item 2 of the line's proposed issue text is in `tmp/reeval/l4/editor/PROPOSED_ISSUE_COMMENTS_corrections.txt` (the line's file is read-only to the editor) | sections 1, 6 and 11 |
| R2-4 | MINOR | K5's C1 leg is a transcription of equation (2), counted as independent agreement | applied (R2-4a to R2-4d) | sections 1, 7, 10 and 11 |
| R2-5 | MINOR | the same as R1-1 | applied | section 1 |
| R2-6 | MINOR | "two" against "three" references, and their independence overstated | applied, inside R2-1b and the hand merge of R2-1c with R3-4 | sections 1 and 10 |
| R2-7 | NIT | C3's one-step-shift column repeats its first column by construction | applied | section 8 |
| R2-8 | NIT | one sentence assigned explanations instead of citing PR-6.4's routing | applied | section 11 |
| R2-9 | NIT | K4 ran in the model's process, with an unpinned scipy | applied | section 2 |
| R3-1 | MAJOR | `k5_statement.md`'s quoted memory-index links fail the doc-link check | applied (R3-1a to R3-1c); `l4/k5/SHA256SUMS` regenerated (only that line changed); the lane's option (b): the K5 legs and C6 re-run to record the new sha256, and the comparisons' `SHA256SUMS` regenerated | `l4/k5/k5_statement.md` (sha256 `554ab039...` to `34e5bf62...`), `l4/k5/SHA256SUMS`; `c1_k5.json`, `c3_k5.json`, `c6_operational.json`, `c6_operational.md` |
| R3-2 | NIT | one quotation in K5's independence record is a condensation | applied | `l4/k5/k5_statement.md`, section 7 |
| R3-3 | NIT | "no numeric result of another implementation" against the quoted "d17" fragment | applied | `l4/k5/k5_statement.md`, section 7 |
| R3-4 | NIT | K5, L0's N3 and K4mp share `mpmath.expm`; say where K5's independence comes from | applied with a change: merged by hand with R2-1c, which rewrote the same sentence | section 10 |
| R3-5 | NIT | the independence check covers actions and visible text only (empty thinking blocks) | applied, in this record | this section |

**Facts of the record, from lane R1** (the line's `tmp/reeval/l4/compare/LOG.md` is not rewritten):

- R1-2: K5's statement was replaced while the line was starting to use K5. The line's check logged at 00:04:57Z hashed
  `k5_statement.md` as `871d05de...`; K5's author rewrote it and `SHA256SUMS` at 00:05:01Z (`554ab039...`) and was done
  at 00:05:36Z. Addendum 2 was written meanwhile (drafted by 00:05:47Z); which version its author read is not recorded.
  No output was affected: the K5 legs re-checked the sums at 00:07:07Z and C6 at 00:09:11Z, and their first outputs
  recorded `554ab039...`.
- R1-3: the environment check ran from 23:03:39Z to 23:04:18Z.
- R1-4: page 4's vector trace was extracted and Figure 3's marks listed at 23:12Z, before the rules (23:21:41Z), with
  no line in the line's log; C4's first, stopped run has no line there either; the first outputs of C6 and C3 were
  overwritten by their reruns.

**The editor's changes and re-runs** (2026-12-08; the editor's log is `tmp/reeval/l4/editor/LOG.md`):

- **Text.** The lanes' fixes, as above, with the edits they called for elsewhere in this note (the header, section 3's
  addendum-3 bullet, section 8's per-column paragraph and table, section 12's doc-link sentence, section 13's cost).
  `reports/2026-12-03_lmu-skill-reevaluation/l4/k5/k5_statement.md` took lane R3's five (418 lines before and after;
  sha256 `554ab039...` to `34e5bf6221d82ffa...`), and `reports/2026-12-03_lmu-skill-reevaluation/l4/k5/SHA256SUMS` was
  regenerated, only that line changing.
- **Addendum 3** to `decision_rules.md` (C3 per memory column and at the study's operating points; POST HOC), appended
  at 2026-12-08T01:16:26Z, before any re-run (sha256 after it
  `75d44c6032e4c4b230708f8b3c2aa6008a7ba004ddcec6d49afb2948f6b7d2a5`).
- **Scripts.** `util/ad-hoc/2026-12-07_lmu_reeval_l4_c3_trajectories.py` and
  `util/ad-hoc/2026-12-07_lmu_reeval_l4_k5_legs.py` gained addendum 3's computations: functions and constants added,
  their calls appended after the existing computations, nothing removed or renamed. No other script changed.
- **Re-runs**, of the scripts in `util/ad-hoc/` as they stand, through a driver (`tmp/reeval/l4/editor/rerun.py`) that
  points their scratch (step lines, exchanged arrays, the reference sandbox) at `tmp/reeval/l4/editor/rerun/` instead of
  the line's `tmp/reeval/l4/compare/`: C3 (01:20Z to 01:34Z, 785 CPU-seconds), the K5 legs (01:34Z to 02:05Z, 2,968
  CPU-seconds; K5's window-set leg in two processes of 1,155 s each) and C6 (02:07Z, 0.5 CPU-seconds). Every value the
  earlier outputs held reproduced bit for bit: every number but a CPU or wall time is identical (`c3_trajectories.json`
  7,205 of 7,205, `c3_k5.json` 2,757 of 2,757, `c1_k5.json` 142 of 142, `c6_operational.json` 191 of 191),
  `c6_operational.md` is byte-identical, and so are the arrays exchanged with K1 and K5. The other differences are
  timestamps, hashes (the scripts', the decision rules' and K5's statement's), K5's status, and the texts that follow
  K5's status and addendum 3 (`what`, `legs`, `outcome_scope`, `pr_6_4`). `comparisons/SHA256SUMS` was regenerated by
  the common module's `sums` command; every output's recorded script and common-module sha256 equals its file's.
- **Numbers.** Every number in this note was checked against the outputs as they now stand: C3's, the K5 legs' and C6's
  from the re-runs; C1's, C2's and C4's from the outputs lane R1 reproduced bit for bit (lane R1's recompute script, run
  again on the current outputs, prints the same 75 lines as on the line's); the numbers lane R2 measured itself and this
  note quotes (C4's centered reads and offsets) against lane R2's outputs (`tmp/reeval-l4c-review/lane-R2/out/`); and
  line L0's per-column counts against `reports/2026-12-03_lmu-skill-reevaluation/l0/cell_grades.json` (89 DEFECT cells
  at d 16; on this dataset, theta 5, 10, 21, 42 and 63 and four data-driven cells DEFECT, theta 91 ADEQUATE). No
  difference was found.
