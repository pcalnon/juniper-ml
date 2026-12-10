# Line L4, comparisons C1 to C4 and C6 -- decision rules (written before any comparison ran)

Written 2026-12-07 (UTC) by line L4's comparisons agent ("L4C"), after reading the references' code and before any
comparison ran. They fix, where the plan leaves a choice, how each comparison of Part 9 of
`notes/JUNIPER_2026-12-03_JUNIPER-RECURRENCE_LMU-SKILL-STUDY-REEVALUATION-PLAN.md` (v0.7, "the plan") is run and read.
Binding rules: `reports/2026-12-03_lmu-skill-reevaluation/preregistration_phase1.md` v1.1, sha256
`705b5d9e6f39e8851c62e477bc611dd331ff22108c1301ffb6090b83b13bcf2d` ("the pre-registration"): PR-6.3 (N3's gates),
PR-6.4 (E1's presence, which reads C1 to C3), PR-8.2 (the pinned environment). No PR-0.7 departure concerns C1 to C6,
so the plan's Part 9 governs them. C5 is not run here: it runs under line L5's pre-registration (Phase 2). Nothing here
changes a gate. Anything decided after a result has been read is labeled POST HOC where it is used.

## 0. Common to every comparison

- **Gates** (PR-6.3, N3): a relative error <= 1e-12 is FAITHFUL, <= 1e-6 ADEQUATE, > 1e-6 DEFECT. "Within N3's gates"
  means FAITHFUL or ADEQUATE; "beyond N3's gates" means DEFECT. No tolerance is taken from an error N3 or any check
  measured.
- **N3's quantity** for a pair of step matrices (line L0-N's `tmp/reeval/l0n/DECISION_RULES.md`, "N3"): Frobenius norm;
  the graded value is max(rel(Abar), rel(Bbar)), rel(X) = ||X - X_ref||_F / ||X_ref||_F; where ||Abar_ref||_F < 2^-53
  ||Bbar_ref||_F (Abar underflows) the step's action ||[dAbar dBbar]||_F / ||[Abar Bbar]||_F is graded instead.
- **The model** is juniper-recurrence-model 0.6.0 as pinned, imported only after `activate()` of
  `util/ad-hoc/2026-12-03_lmu_reeval_pinned_env.py` (one BLAS thread), in
  `/opt/miniforge3/envs/JuniperCascor1/bin/python -B`. Its memory is `VariableStepLMUMemory` (the eigen route:
  `step_matrices`, `rollout_batch`). Equation (2) is also written independently in the comparison code (integer
  arithmetic) and must equal `lmu_matrices(d)` exactly before it is used (N1 again, a precondition only).
- **References** run in their own recorded virtual environments (`reports/2026-12-03_lmu-skill-reevaluation/l4/environments.json`),
  each in a subprocess with `-I -B`, one thread for every library (BLAS, OpenMP, TensorFlow intra- and inter-op), no
  GPU (`CUDA_VISIBLE_DEVICES=-1`), `TF_ENABLE_ONEDNN_OPTS=0`, HOME and TMPDIR in a sandbox under
  `tmp/reeval/l4/compare/`. Arrays are exchanged through `.npz` files under `tmp/reeval/l4/compare/`. Each subprocess
  reports its interpreter and package versions, which must equal the record. Nothing is installed anywhere.
- **K1 as its authors intend it** (keras-lmu 0.9.0, `keras_lmu/layers.py` docstrings): `LMUCell(memory_d=F, order=d,
  theta=theta in steps, hidden_cell=None, kernel_initializer=None, dtype="float64")` (the default discretizer "zoh";
  `kernel_initializer=None` is the documented "no weights", identity read-in; `hidden_cell=None` makes the cell's output
  its memory), wrapped in `keras.layers.RNN(cell, return_sequences=True, dtype="float64")`. K1 discretizes at a unit step,
  so a gap dt at window theta is K1's theta = theta / dt.
- **K4**: `scipy.signal.cont2discrete` (method "zoh") and `scipy.linalg.expm` of the augmented system [[A, B], [0, 0]] r,
  r = dt / theta, with A and B from equation (2) written independently, in JuniperCascor1's scipy (1.17.1).
- **K5** (line L4's paper-alone reference, written by another agent): used only after
  `reports/2026-12-03_lmu-skill-reevaluation/l4/k5/SHA256SUMS` exists and every sum in it checks; through K5's own entry
  points as its statement (`k5_statement.md` or `.txt`) documents them; its files are never edited and its author is
  never contacted. Before K5's first use, an addendum to this file records how its entry points map onto the legs below
  (written before any K5 output is compared, so it is not post hoc unless a K5 result has been read).
- **Two independent paths** (plan Part 4.4) for every headline number, named per comparison below.
- **Operating points the study ran** (PR-6.4's "there"): the (d, theta, dt) of the study's cells as line L0-N recorded
  them: N3's 276 points of kind "study" in `reports/2026-12-03_lmu-skill-reevaluation/l0/n3_step_matrices.json`
  (sha256 `640bde58507d54f34aa6a71a2e004d3c2850c95b4a26c48742a2fbe5bf1fcde9`, checked before use); the study's d are
  1, 2, 3, 4, 6, 8, 12, 16, 24 and 32, its gaps 1 to 4 calendar days.

## C6 -- the operational table (reading only)

- Implementations: the model (the pinned 0.6.0 source and the installed juniper-recurrence 0.8.1 app files the study's
  harness imported), K0 (`abr/keras-lmu` branch `paper` at `16ff3d40`, and `9e28b7f6` for the Mackey-Glass fix; the
  psMNIST notebook from line L0-P's copy, `tmp/reeval/l0p/ext/k0/experiments_psMNIST-standard.ipynb`), K1 (the installed
  keras-lmu 0.9.0), K2 (`state-spaces/s4` at `e757cef5`, the two fetched files), K3 (the installed nengolib 0.5.2), K4
  (scipy's `cont2discrete`), K5 (pending until it lands).
- Rows: the plan's ten (what trains; input and state normalization; theta's units; initialization; optimizer and
  epochs; regularization; typical d and theta; drive timing; layers; readout timing).
- Every cell cites the implementation's code or documentation by file and line (a notebook by cell and source line)
  with a short quotation; the script verifies that each quotation occurs at its locator and records each cited file's
  sha256. A cell the fetched sources do not decide says "not stated in the sources read" and names what was read.
  K1's and K0's code is cited, never copied beyond a short locator quotation.
- Pass (the plan): every cell cites its source. The table's outcome is PASS when every locator verifies.

## C2 -- Abar and Bbar at fixed steps against K1 (float64) and K4

- Points: all 661 (d, dt, theta) of N3's file: 385 grid points (d 1 to 32, 48, 64, 100; r = dt / theta = 10^(-4 + k/2),
  k = 0..10, theta 1) and the 276 study points. Only the (kind, d, dt, theta) of each point is read from that file.
- Legs: the model's `VariableStepLMUMemory(d, theta).step_matrices(dt)`; K1: `cell.A` and `cell.B` of a built
  `LMUCell(memory_d=1, order=d, theta=theta/dt, ...)` (transposed back to column form), read after one call of the RNN
  on a zero input, with a second read path from the cell's own response to a unit impulse (m_0 = Bbar, m_1 = Abar Bbar),
  which must equal the first within 1e-15 relative; K4a: `cont2discrete`; K4b: `expm` of the augmented system.
- Graded: model against K1, model against K4a, by N3's quantity and gates. Reference agreement: K1 against K4a, and K4a
  against K4b, same quantity. K4's own accuracy against the extended-precision reference is cited from N3's file
  (`scipy_graded_error` per point). A model grade is flagged reference_limited where the two references' disagreement
  exceeds one tenth of the gate just above the model's measured value (as line L0-N's rule).
- **Pass**: at every one of the 276 study points, the model's grade against K1 AND against K4a is FAITHFUL or ADEQUATE.
  A study point graded DEFECT against either reference is a disagreement beyond N3's gates at an operating point the
  study ran (PR-6.4). Grid points are reported and graded, and do not enter the pass.
- Two paths for the headline numbers (the worst model error per study d): K1 and K4a, independent implementations of the
  exponential; both are reported, and the headline is stated only to the digits on which they agree.

## C4 -- the capacity task (Figure 3) with K1 and with the model, under both drives

- **Setup as K0 sets it up** (`experiments/capacity.ipynb` at `16ff3d40`, cells 2 and 4): theta = 1 s, dt = 1/T, 200
  sequences of 2.5 T steps from `nengo.processes.WhiteSignal(period=2.5 T dt, high=10, y0=0)` (rms default 0.5), drawn
  in order with `numpy.random.RandomState(0)`, each divided by its own max |x|; the first 100 are the training half
  (unused: epochs 0) and the last 100 the test half; delays s = linspace(0, T, 5, dtype=int); target y_k[t] =
  x[t - s_k]; MSE per delay over the test half from step T onward. The data are generated by nengo 2.8.0 in K3's
  environment (`tmp/reeval/venvs/l4-k3`), the version range nengolib 0.5.2 requires and K0 imports; their sha256 is
  recorded.
- **Decoder** (untrained, equation (3)): w_ik = P~_i(rho_k), rho_k = s_k / T, P~_i the shifted Legendre polynomial of
  equation (3), evaluated exactly in rational arithmetic; second path `scipy.special.eval_legendre(i, 2 rho - 1)` (what
  K0's `Legendre` initializer evaluates through `scipy.special.legendre`); the two must agree within 1e-13 absolute.
  The same decoder is applied to every implementation's memory.
- **Implementations**: K1 (the memory trajectory of the configuration above, memory_d 1; the decoder applied in numpy
  in K1's process); K4 (Abar, Bbar from `scipy.linalg.expm` at a unit step and a float64 recurrence in numpy, in
  JuniperCascor1: the independent second path for every K1 number); the model (`rollout_batch`, dt = 1 per step, theta
  in steps).
- **Drives**: equation (4) as K0 and K1 implement it (u_t enters m_t; u_0 included); the model's drive (u_{t-1} enters
  m_t: K1 and K4 are fed the input delayed one step behind a leading 0; the model natural); equation (4) as the study
  harness's `alignment: current` implements it (`aligned_input` of `util/ad-hoc/2026-12-01_lmu_equities_harness.py`,
  pinned: u_0 drops out), compared like for like with K1 and K4 fed u with u_0 := 0.
- **Grid**: T in {100, 1000}; d in {100} and {1, 2, 3, 4, 6, 8, 12, 16}; theta in {T - 0.5 (the notebook's), T + 0.5}
  under each drive. Aligned theta: T + 0.5 for equation (4)'s drive, T - 0.5 for the model's.
- **Calibration factor (first)**: K1 under equation (4)'s drive at theta = T - 0.5, d = 100, T in {100, 1000}: its
  four MSEs at delays T/4, T/2, 3T/4 and T against Figure 3's LMU-0 values for the same T. Figure 3 is read from the
  paper's vector graphics (`papers/NeurIPS-2019-legendre-memory-units-continuous-time-representation-in-recurrent-neural-networks-Paper.pdf`,
  page 4, `mutool draw -F trace`), by two paths that must agree within 1e-4 decades: the markers' centers and the
  polyline vertices, each mapped through the axes' major ticks. **PASS iff all eight ratios K1 / Figure 3 lie within
  [1/1.25, 1.25].** Delay 0 has no point on the figure's log axis and is reported, not calibrated. Every calibration
  number is duplicated by K4 (equation (4)'s drive, the same theta); K1 and K4 must agree within 1e-6 relative in MSE.
  If the calibration fails, the drive comparison below is still run and reported as resting on an uncalibrated setup.
- **Then the drives are compared at aligned theta** (descriptive; the plan states no pass rule beyond the calibration):
  per (T, d, delay), the MSE under each drive at its aligned theta and their ratio, and both drives at the notebook's
  theta. Four predictions, stated here before the run and reported true or false: (P1) at d 100 and the notebook's
  theta, equation (4)'s MSE rises with delay over T/4..T; (P2) at d 100, moving equation (4)'s theta from T - 0.5 to T +
  0.5 lowers its MSE at delay T at least tenfold; (P3) the model's drive's MSE at delay 0 is at least ten times equation
  (4)'s at every (T, d, theta) (O3's cost; the plan's round-1 lead is 2e-2 at T 100); (P4) at d 100 and aligned theta
  the two drives' MSEs at delays T/4..T agree within a factor of 1.25.
- **The model against the references** under the same drive and theta: the decoded outputs' normwise relative
  difference over the test half (all steps), graded by N3's gates. At d 100 it is a J2 finding (the eigen route), not a
  comparison (the plan).

## C1 -- A and B, d 1 to 64

- **K2 (`'legt'`)**: the model's `lmu_matrices(d)` transformed as the plan's K2 row states, A_t = 1/2 S A S^-1, B_t =
  1/2 S B, S = diag((-1)^i / sqrt(2i + 1)), in float64 (path 1), against K2's `transition('legt', d)`; the error is
  max(||A_t - A_legt||_F / ||A_legt||_F, ||B_t - B_legt||_F / ||B_legt||_F). Path 2: the same transform of the model's
  integer matrices in mpmath at 40 digits against K2's float64 matrices. **Pass: path 1's error <= 1e-15 at every d
  from 1 to 64** (the plan's gate; path 2 reported beside, and also expected <= 1e-15).
- **K3 (`PadeDelay`)**: `PadeDelay(theta=1, order=d)` for d 2 to 64 (with its default p = order - 1, nengolib refuses
  order 1, so d 1 is not covered by K3 and is reported so). Its transfer function, computed in exact rational
  arithmetic from its float64 (A, B, C, D), against the transfer function of the model's (A, B) at theta 1 with the
  theta' = theta decoder of equation (3), C = 1^T (exact), both with a monic denominator; the error is the largest
  per-coefficient relative difference over the numerator's d and the denominator's d non-leading coefficients. **The
  plan's 1e-15 gate is stated for matrices; for this transfer-function leg the gate is PR-6.3's N2 float gate, a
  per-coefficient relative error <= 1e-12** (K3's realization is built from float64-rounded coefficients, so its own
  rounding lies near 1e-16 per entry); the 1e-15 figure is reported beside it. Path 2: H(s) of each realization at s in
  {0.25, 1, 4, 1j, 4j} by linear solves in mpmath at 60 digits; the largest relative difference is reported. A check of
  the exact machinery itself: the model's exact transfer function must equal the closed-form [d-1/d] Pade approximant
  of exp(-s) exactly, or the leg is void.
- **Transcription checks only** (N1 already makes them; reported, not counted as independent agreement): K1's
  `_base_A` and `_base_B` of a built cell (transposed), K2's `transition('lmu', d)` and K3's `LegendreDelay(theta=1,
  order=d)`, each against the model's A and B: exact equality.
- **K5** (when available): its A and B for d 1 to 64 against the model's, in the basis K5's statement gives (the
  identity transform when it uses equation (2)'s basis): normwise relative error <= 1e-15 per matrix; exact equality is
  reported.
- Comparisons are of matrices (and, for K3, of transfer-function coefficients), never of spectra.

## C3 -- memory trajectories on identical inputs

- **Window length** L = 64 steps (the look-back of the equities window below).
- **Inputs**: (a) band-limited noise: 3 channels, `numpy.random.default_rng(20261207)` standard normal, low-passed by
  keeping the rfft bins below 0.1 cycles per step, each channel scaled to unit RMS; (b) steps: a unit step from k = 0 and
  one from k = 16; (c) impulses: unit impulses at k = 0, 31, 62 and 63; (d) **one real equities window per feature**:
  the 15 features of the first training window (`X_train[0]`) of `sector5_2015-2022_lb64`, a development dataset on
  which line LD rules every column USABLE (`reports/2026-12-03_lmu-skill-reevaluation/ld/rulings_and_corrections.json`;
  gate G2), read from the sha256-verified archive extraction (`archive_paths()`); float32 values taken as float64. No
  value of it is written to `reports/` or `notes/`: only its sha256, shape, ticker and date range.
- **Gap patterns**: G0 constant gaps of 1 (dt[0] unused); G1 that window's own `dt_train[0]`; G2 the gaps of the
  lowest-index training window of the same dataset whose gaps include each of 1, 2, 3 and 4 calendar days.
- **Grid**: d in {1, 2, 3, 4, 6, 8, 12, 16, 24, 32} (the study's); theta in {5, 21, 91} (steps at G0; calendar days at
  G1 and G2: the study pinned 5 and 21, and 91 is lb64's data-driven theta, near 91 days).
- **Conventions**: "prev", the model's (u[k-1] over (t[k-1], t[k]] with gap dt[k]); "curr", equation (4) as the
  harness's `alignment: current` implements it (u[k] over the same interval; u[0] drops out; the model runs it through
  the pinned harness's `aligned_input`).
- **Legs**: at G0, K1 under three feeds: K1-prev (input delayed one step behind a leading 0), K1-curr (u[0] := 0), and
  K1-eq4 (the input as is: equation (4) proper, u_0 included). At G0, G1 and G2, K4 (Abar, Bbar per distinct gap from
  `expm`, float64 recurrence) under prev and curr. K5 under its stated conventions at G1 and G2 (and G0), when
  available.
- **Metrics**, per channel with a non-zero reference: the trajectory's normwise relative error ||M - M_ref||_F /
  ||M_ref||_F over the L x d trajectory, and the readout state's ||m_(L-1) - m_ref,(L-1)||_2 / ||m_ref,(L-1)||_2 (a
  readout state that is exactly 0 in the reference must be exactly 0 in the model); a leg's value is the largest over
  channels and the two metrics. Graded by N3's gates.
- **Pass**: at G0, the model under prev equals K1-prev and under curr equals K1-curr, and (the plan's statement) the
  model's prev trajectory at step k equals K1-eq4's at step k - 1, each within N3's gates; at G1 and G2 the model equals
  K4 (and K5) under the same convention within N3's gates. Every C3 point lies at the study's operating points (its d,
  pinned theta 5 and 21 and lb64's data-driven theta, gaps 1 to 4), so a DEFECT there is a disagreement beyond N3's
  gates that PR-6.4 reads. K1 against K4 at G0 is the reference agreement (reference_limited flag as in C2).
- **Between the conventions** (reported, the plan's "difference between conventions"): (i) the DC group delay of the
  theta' = theta decoder at G0 from the impulse response y_k = 1^T m_k over 100 theta steps, d in {4, 8, 16}, theta in
  {5, 21}, from K1, K4 and the model under each convention, against the prediction theta + 0.5 (prev) and theta - 0.5
  (equation (4) proper), with the closed form C (I - Abar)^-2 Bbar / C (I - Abar)^-1 Bbar (and that minus 1) from K4's
  matrices as the second path, agreement within 1e-9 steps; (ii) "no shift aligns them": for inputs with u_0 := 0,
  K4-prev at step k against K4-curr at step k - 1, normwise over k >= 2: about 1e-16 at G0, reported at G1 and G2;
  (iii) the change in the readout state between prev and curr, ||m_prev - m_curr|| / ||m_curr|| at k = L - 1, per input
  channel, at G1 and G2.

## What PR-6.4 reads, and what it does not

- PR-6.4 counts "one of L4's comparisons (C1 to C3) disagrees beyond N3's gates there" toward E1's presence. Each of
  C1, C2 and C3 reports the list of study operating points at which it found a DEFECT grade (C1: the matrices, d 1 to
  64, all the study's d included). C4 and C6 are reported for U4 (PR-1.3's U4 row reads "L4's C1 to C6") and for the
  plan's Part 3.3 lead on Figure 3; they are not read for E1. This line does not decide E1: it reports the evidence.

## CPU budget (plan Part 4.8), stated before running

At most 3 cores in total at any time (one thread per process; at most 3 processes at once; another agent's CPU-bound
work runs beside this line). Estimated: C6 under 1 CPU-minute; C2 about 3 (661 K1 cell builds, the model and K4
in-process); C4 about 15 (108 K1 runs, T 1000 dominating; the same for K4 and the model; the data generation); C1
about 10 (exact rational transfer functions up to d 64); C3 about 5. Ceiling: 2 CPU-hours for the whole line; a
comparison that would exceed its share is stopped and reported, not shortened silently.

## Addendum 1 (written after C6, C2, C4 and C1 ran and before C3 ran; no C3 result had been read)

The decision rules above, as frozen at 2026-12-07T23:21:41Z, have sha256
`5ca3cbee5c2415acdcc17f00cb9cf9dcc445eced0d8b3161d6015e8315eab3a5` (a copy is kept at
`tmp/reeval/l4/compare/decision_rules_FROZEN_20261207T232141Z.md`); C6, C2, C4 and C1 ran under them. This addendum
concerns C3 only.

- **C3's second path at the real gaps.** The plan names K4 and K5 as the only references at the real gaps, and K5 had
  not landed. So that every C3 headline number at G1 and G2 is computed twice by independent paths (plan Part 4.4),
  C3 adds a leg K4mp: Abar and Bbar per distinct gap from `mpmath.expm` of the augmented system at 40 digits, rounded
  to float64, with the same float64 recurrence as K4. K4mp is reported beside K4 (model against K4mp; K4 against
  K4mp); the pass rule still grades the model against K4, and K5 joins as the plan's second reference when it lands.
- **C3's DC group delay, implementation detail**: the impulse sits at k = 1 (so that equation (4) as the harness
  implements it, which drops u_0, still sees it) and the delay is counted from k = 1; the closed form is unchanged.

## Addendum 2 (written after K5 landed and before any K5 output was compared with anything)

K5 landed at about 2026-12-08T00:04Z: `reports/2026-12-03_lmu-skill-reevaluation/l4/k5/SHA256SUMS` exists and both its
sums check (`k5_statement.md`, `selftest.json`). The module, `util/ad-hoc/2026-12-07_lmu_reeval_l4_k5_reference.py`, is
not in those sums; its sha256 must equal the one `k5_statement.md` records
(`f8c5c4a36a8833848e101e87579d50074436d93d1e0195c8e7052ab957120314`), or the K5 legs do not run. Only K5's statement and
its module's interface were read to write this addendum; no K5 output (its golden values and self-test results
included) was read against the model or any other reference.

- **Where K5 runs**: K5 has no virtual environment of its own (numpy and mpmath only, by its statement), so it runs in
  JuniperCascor1's interpreter in a separate process (`-I -B`, one thread), loaded by path, without `activate()`: K5
  imports nothing named juniper, and the pinned model never shares its process. Arrays are exchanged through `.npz` files.
- **C1's K5 leg**: K5's `lmu_matrices(d)` (float64) and `lmu_matrices_int(d)` (integers), d 1 to 64, against the
  model's `lmu_matrices(d)`, in equation (2)'s basis (K5 writes eq. (2) literally, so the transform is the identity):
  normwise relative error <= 1e-15 per matrix, and exact equality reported.
- **C3's K5 leg**, on C3's own inputs, gap patterns G0 to G2, d and theta grid (the C3 script's functions build them):
  K5's `memory_trajectory(d, theta, gaps, inputs, convention, u_before)` per channel, with `gaps = dt[1:]` and
  `inputs = u[1:]`, the zero initial state prepended as step 0. K5's convention "a" ("end": u_k over the gap ending at
  t_k) is C3's "curr" (equation (4) as the harness implements it, u_0 dropping out); its convention "b" ("start": u_(k-1)
  held over that gap), with `u_before = u[0]`, is C3's "prev" (the model's). Graded as C3's other legs: the model against
  K5 under the same convention, by N3's gates, the largest over channels of the trajectory and readout-state relative
  errors; K4 against K5 reported as the references' agreement. At G1 and G2, K5 is the plan's second reference beside K4:
  C3's pass rule at the real gaps now reads "the model equals K4 and K5 under the same convention within N3's gates".
- **C3's group delay, a further path**: K5's `dc_group_delay(d, theta, 1, theta, convention)` at d 4, 8, 16 and theta
  5, 21 against C3's closed form (agreement within 1e-9 steps).
- **C6's K5 column**: the ten rows from K5's statement and module, each cell citing a verified locator, as the other
  columns.
- Outputs: `c1_k5.json` and `c3_k5.json` beside the others (C1's and C3's earlier files stand as written), and C6
  rerun with the K5 column. The script is `util/ad-hoc/2026-12-07_lmu_reeval_l4_k5_legs.py`.

## Addendum 3 (written 2026-12-08 by the line's editor, after every C3 result and the result review had been read: POST HOC)

Written after C3's and the K5 legs' results and the result review's findings R2-1 and R2-2 (lane R2,
`tmp/reeval-l4c-review/lane-R2/findings.txt`) had been read, so every choice below is POST HOC. The rules it applies are
not: PR-6.3's N4 (the normwise and per-column signal-relative errors against N3's gates, a cell's grade the worst of the
two) and PR-6.4 (a disagreement counts only at "an operating point the study ran", "a (d, theta, dt) of its cells") were
pre-registered in v1.1. The text above (sha256 `5a50b97832e452e8613c2986f7038aecd639bab03607a1c8f1b50b291e741bd1`
through addendum 2) is not edited; this addendum adds to it and corrects one sentence of it.

- **C3 per memory column.** C3 is graded by PR-6.3's gates per memory column as well as normwise. N4's per-column error
  is signal-relative across windows (the cross-window standard deviation of the error over that of the reference state,
  per feature and memory column), which C3's one window per feature cannot give. C3 therefore adds a window-set leg:
  every training window of C3's dataset (`X_train` of `sector5_2015-2022_lb64`, the archive file C3's window comes from,
  its sha256 checked: 6,730 windows of 64 steps from five tickers, the 15 features line LD rules USABLE), each window at
  its own gaps (`dt_train`, 1 to 4 calendar days), at each of C3's 30 (d, theta) and under both conventions (prev, the
  model's `rollout_batch`; curr, through the pinned harness's `aligned_input`, in chunks of 500 windows). At the readout
  step (each window's last, k = 63):
  - the per-column error, per (feature, order): the standard deviation over windows of (m_model - m_ref) over that of
    m_ref (population standard deviations);
  - a column is numerically constant, reported and not graded, when its reference's cross-window standard deviation is
    below 1e-8 of its feature's mean absolute input over the window set's steps, or is exactly 0; a feature whose input
    is 0 in every window must then give exactly 0 in the model;
  - the normwise error: per (window, feature), ||m_model - m_ref||_2 / ||m_ref||_2 over the d-vector, windows whose
    reference is exactly 0 skipped (the model must be exactly 0 there), the largest over windows and features (line
    L0-N's N4 quantity);
  - the leg's grade is the worst of its per-column grade (its worst graded column) and its normwise grade, by N3's gates;
    C3's grade at a (d, theta) is the worst of that and of its trajectory entries above.
  The references are C3's at the real gaps: the model is graded against K4 (scipy pairs per distinct gap, the float64
  recurrence of `rollout_reference` vectorized over windows), K4mp is the second path, and in the K5 leg (`c3_k5.json`)
  the model is graded against K5 (its `memory_trajectory` per window and feature, under "b" and "a" as addendum 2 maps
  them), with K4 against K5 reported. A grade is reference_limited where the references' own disagreement in the same
  quantity (K4 against K4mp; K4 against K5) exceeds one tenth of the gate just above the model's value (as C2). The
  window-set leg runs at the real gaps only, as the study's windows carry them; at constant gaps C3 stays graded
  normwise.
- **Study points (correcting the "Pass" paragraph of C3 above).** "Every C3 point lies at the study's operating points"
  is wrong for 14 of C3's 30 (d, theta) pairs: N3's 276 study points (section 0) carry d 2, 3, 4, 6, 12, 24 and 32 only at
  theta 44 and 91. Every C3 entry, trajectory or window-set, now carries `study_point`, true when every distinct gap it
  uses (G0's unit gap included) is a dt of an N3 study point at its (d, theta). N3's study points carry dt 1, 2, 3 and 4
  at every (d, theta) they list, so C3's study points are d 1, 8 and 16 at theta 5, 21 and 91, and d 2, 3, 4, 6, 12, 24
  and 32 at theta 91. C3's outcome is still read over every entry, as the rule above states; PR-6.4 reads C3's DEFECT
  grades, normwise or per column, at study points only, and the others are reported as off-study.
- **Re-runs.** `util/ad-hoc/2026-12-07_lmu_reeval_l4_c3_trajectories.py` and
  `util/ad-hoc/2026-12-07_lmu_reeval_l4_k5_legs.py` gain these computations, appended after the existing ones, and
  nothing else in how they compute changes. Every value the earlier outputs hold must reproduce bit for bit (times,
  timestamps, hashes and the K5 status excepted), which is checked before any new number is used.
- **CPU budget**, stated before running: the model, K4 and K4mp over the window set, about 10 CPU-minutes; K5's
  window-set leg, 100,950 trajectories per (d, theta, convention) at about 0.4 ms each, about 45 CPU-minutes in two
  processes; at most 2 cores at once; a ceiling of 2 CPU-hours.
