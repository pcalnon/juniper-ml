# juniper-recurrence: LMU Equities Skill Study -- Reevaluation Arc, Design and Plan

**Project**: juniper-ml (a reevaluation of juniper-recurrence's LMU regressor and of the approach taken by the
2026-12-01 skill study)
**Author**: Paul Calnon
**Created**: 2026-12-03 (UTC)
**Status**: v0.12 -- the design of record for Phase 1: v0.4, after three rounds of design review (Part 14), with the Overtoad's rulings on Q6 and Q7 recorded (Part 13; Part 14.4 lists what they changed), the Phase-1 pre-registration v1.0 recorded (Part 14.5), its v1.1, which carries the Overtoad's rulings of 2026-12-04 and 2026-12-05, recorded (Part 14.6), its v1.2, which carries the Overtoad's rulings of 2026-12-08, recorded (Part 14.7), its v1.3, which carries the Overtoad's rulings of 2026-12-10, recorded (Part 14.8), its v1.4, which carries the Overtoad's rulings of 2026-12-11, recorded (Part 14.9), its v1.5, which carries the Overtoad's rulings of 2026-12-12, recorded (Part 14.10), and line L5's own pre-registration, pushed as v1.0 before any run of line L5, recorded (Part 14.11). The statistical decision rules in Parts 1.2, 10 and 11 bind only as ratified by the Phase-1 pre-registration's own review round (Part 10), which precedes reading any LD, L0 or L1 result. Of Parts 5 to 11, these lines have results on main, each indexed in `reports/2026-12-03_lmu-skill-reevaluation/README.md`: L0 (Part 5; juniper-ml#2778), LD (Part 5A; #2775), L1's parts 1 to 5 and its catalog re-edited to the pre-registration's v1.4 (Part 6; #2776, #2909, #2924, #2928, #2936, #2949; part 5, the bounded one, ended with the pre-registration's PR-5.6 NOT MET and the coverage stated as a limit, and the re-edit, which the Overtoad confirmed as applied at 2026-12-12T04:26:35Z (Part 14.10), left that state unchanged; the L1 note v0.14), L2's part A (Part 7; #2912), L3 (Part 8; #2774, figure V4 #2785) and L4's reference environments, its comparisons C1 to C4 and C6 and the paper-alone reference K5 (Part 9; #2787, #2923). Not yet run: LD's re-selection under the pre-registration's PR-4.6, L2's part B, L3's V7, L4's C5, L5 (Part 10; its pre-registration is pushed: Part 14.11) and S (Part 11).
**Predecessor**: `notes/JUNIPER_2026-12-01_JUNIPER-RECURRENCE_LMU-EQUITIES-SKILL-STUDY.md` (juniper-ml#2751, merged
2026-12-02), cited below as "the study"; the study's last handoff,
`prompts/thread-handoff_automated-prompts/HANDOFF_2026-12-02_lmu-equities-skill-study-round1-corrections-and-landing.md`,
and the first handoff of its follow-ups arc,
`prompts/thread-handoff_automated-prompts/HANDOFF_2026-12-02_lmu-followups-r1-r5-r5-port-race-root-cause-uutils-mkdir-fix-next.md`.
**Adjacent arc (running concurrently)**: the study's follow-ups R1 to R5, driven from the second handoff above
(session `89d7dff2`, worktree `.claude/worktrees/enchanted-jingling-mccarthy`, on R5 as of 2026-12-03 04:28Z). Part
4.3 fences it off.
**Merge approval**: granted by the Overtoad for this arc (prompt of 2026-12-03, Appendix A).

---

## 1. Why reevaluate

### 1.1 What the study established

The study (`notes/JUNIPER_2026-12-01_JUNIPER-RECURRENCE_LMU-EQUITIES-SKILL-STUDY.md`) measured juniper-recurrence's
LMU regressor on `equities_seq` with a pre-registered protocol (its Part A), instruments proven bit-exact against the
service (its Part B) and two rounds of adversarial validation (its Part J). Its answer (its I.1):

- **No skill on the next-day log return.** 302 return-target configurations on 12 development datasets (3,624 cells):
  none shows skill by its A.6 criterion and none has cv_r2 > 0. The best configuration ties the constant predictor
  (-0.0036068 against -0.0036011). The carried rows show skill on no confirmation set and no held-out partition.
- **The only improvement is the removal of variance**: from the harcot `rff-ridge1` row's -0.0948 (development mean)
  to -0.0036 at ridge 1e5, which is the constant predictor.
- **The protocol detects a large effect, at the harness's lag**: the absolute next-day return (a volatility proxy)
  shows skill on 12 of 12 development, 8 of 8 confirmation and 9 of 12 held-out datasets at the harness's Newey-West
  lag (7; 4 on the held-out partitions); at lag 15, on 9 of 12 development datasets and, of the confirmation sets,
  only C3's four, which fails A.6's two-of-C1-to-C3 rule (its F.1, G.2, G.4; its round 1 rated the lag dependence a
  BLOCKER, J.1 B1). The LMU is indistinguishable there from a rolling mean of |r| (its F.2), and a per-ticker mean
  alone passes the criterion on every development pool (its I.3 item 8).
- **Power is limited**: an oracle reaches 80% detection only at R2 of about 0.006 to 0.025 on one ticker and 0.0013 to
  0.006 on a five-ticker pool, and a fitted model needs more (its I.1, I.3 item 2).

### 1.2 The explanations the study could not separate

The Overtoad's assessment (Appendix A): the demonstrated skill is missing, or much lower than required. Q6 (Part 13,
RULED 2026-12-03) defines "required": meeting or exceeding a use-case-specific, fit-for-purpose threshold on the
specified datasets across horizons of days, weeks and months (shorter horizons first), for five use cases in a stated
priority order, and maximizing accuracy above that threshold where practicable. The study's measurements are consistent with eight explanations, not mutually exclusive
(round 1 added E0, E6 and E7); each line (Part 4.1) exists to move at least one from "consistent with" to "supported"
or "refuted".

Each explanation gets two verdicts (Part 11): **presence** (is the cause there?) and **explanatory share** (does it
account for the missing skill, judged against the fitted model's detection floor, T1.2, and the equivalence margins
pre-registered for it (Part 10)?). A cause can be present and explain nothing. A share verdict takes one of four values: SUPPORTED, REFUTED, INCONCLUSIVE or NOT MEASURABLE. REFUTED needs an equivalence result (two one-sided tests) on the statistic the share is measured in, whose margin is below the change T1.2 measures in that statistic for an injected effect of the plausible effect size (the SESOI below) on the same configuration and dataset, not below the SESOI itself (a fitted model attenuates an effect: in round 1's probe, at an injected R2 of 0.02, `returns_min`'s median out-of-sample R2 was 0.0137 against 0.0008 at R2 0), and a fitted-model floor (T1.2's R2 at 80% power, as "floor" means throughout, for the signal structure the cause would hide) that is measured and below that size; where the floor is below it and neither test passes, the share is INCONCLUSIVE; where the floor is above it or unmeasured, an unchanged result is NOT MEASURABLE, never REFUTED (each row's refuted branch is read through this rule). On returns that is the expected state for E0, E1, E3 and E7, as E2's row already says for E2 (round 1's probe: fitted floors between R2 0.02 and 0.05 for `returns_min` and above 0.1 for carried row (a) on raw inputs, the only carried row probed there, on one ticker). Where two or more corrections act on the same cells, a share is the cause's main effect in Part 11's factorial, not its effect corrected alone from the study's baseline. The study's results are each row's prior, and
each row states its expected default before any line runs.

| # | Explanation | Presence: supported if / refuted if | Explanatory share: supported if / refuted if | Prior and expected default | Lines |
| --- | --- | --- | --- | --- | --- |
| E0 | **Data integrity**: the datasets' columns or target are not what they claim (corporate actions, zero-filled fundamentals, vendor gaps, look-ahead), so measurements on them are confounded | a column or the target disagrees with its definition or source (LD's checks) / every audited column and the target consistent with definition and source | correcting or dropping the defect changes an A.6 outcome on the return target / no outcome changes (NOT MEASURABLE where the floor is above the SESOI). Reported beside the share, not as it: the recorded anomalies the defect explains (first: the study's C.3 mechanism 3, and the megacap5 raw-input volatility failures its F.1 left unexplained, R2 -2.20 and -2.56) | present: juniper-data#562 (Part 3.3). Expected share: some raw-input results; on returns NOT MEASURABLE (prior: not the return null, which inputs without the affected columns show too) | LD, L2 (D1) |
| E1 | **Implementation defect**: the memory's mathematics, discretization, numerics or drive timing are wrong | a paper clause or Juniper item (J1 to J11) the code gets wrong, graded HIGH by L0, or a disagreement with a reference beyond N3's gates / every clause FAITHFUL, EXTENSION or DELIBERATE-OMISSION (the last passed to E2), no DEFECT graded above LOW, every comparison within N3's gates | correcting it in process (N8's reference memory; the harness's `alignment: current` for O3, if L0 grades O3 a DEFECT: Part 11) changes an A.6 or known-outcome result by more than its pre-registered margin, at an effect above the fitted model's floor / every correction measured leaves the results unchanged | present: juniper-recurrence#248 at d >= 24 (Part 3.3). The study's defect fixes (its C.3 and E.1: R1, R2) and its alignment prototype (D) changed variance, not skill, on returns: expected share on returns NOT MEASURABLE (prior: none) | L0, L4, L5 (T1.1, T1.4) |
| E2 | **Architectural capacity**: Juniper's deliberate departures from the paper's LMU (identity per-feature drive, no hidden nonlinear state, no backpropagation through time, a readout at one step) cost skill; the fixed memory is not one, since the paper's experiments train neither the memory nor theta (P9) | a paper-faithful LMU (K1) trained end to end beats the model's best readout on a non-linear forecast (T2.1; C5's ablation ladder) by more than a pre-registered margin and its seeds' spread / equivalence within that margin (two one-sided tests) | the same on the study's datasets for a target above both models' floors (volatility) / equivalence there. On returns every model ties the constant predictor, so parity there carries no information | prior: a frozen memory with trained dense layers matches or beats the trained LMU (the parallel-LMU paper, arXiv 2102.11417, Tables 2 and 3: 98.49% against 97.15% on psMNIST, 0.044 against 0.049 on Mackey-Glass). Expected: presence small or absent; share on returns not measurable | L4, L5 |
| E3 | **Representation and information set**: raw price levels, their scale, the time units, the exclusion of the window's last observation, or the information set itself (only the ticker's own price, volume and filing columns: no market, sector, cross-asset or calendar input) hide what signal exists | on the study's data, a representation or information-set change moves an A.6 outcome or cv_r2 beyond its margin on a target above the floor (the study's F.1 and F.2 on volatility, as LD's recomputations restate them where a defective column entered them; T3.2's alignment contrast unless L0 grades O3 a DEFECT, Part 11; T3.4's arms (iii) and (iv)) / no such change at a floor below the SESOI. T1.2's O3 and raw-against-scale-free arms are calibrations, not presence evidence (a signal on the window-end day's return is invisible under `previous` by construction: the memory read at step L-1 holds u[0..L-2]), so they feed the share column | the loss of power occurs at or below the plausible effect size (L1) / only above it | present on volatility: raw levels make linear/gcv fail on \|r\| (its F.1: -0.9341 raw against +0.0772 `ret_range`) and `current` adds +0.010 to +0.030 cv_r2 there (F.2); neither change gave skill on returns (D). Expected share on returns: NOT MEASURABLE (prior: none) | L0, L2, L5 |
| E4 | **Evaluation power and protocol**: the effect exists, but the study's criterion, tests or sample sizes cannot see it | the fitted model's floor through the actual protocol (T1.2) exceeds the plausible effect size (L1) / the floor is already below that size | a higher-power design reachable in process (the pooled 20-ticker design, Part 10, or a pre-registered test L2 selects) detects what the five-ticker design could not / that design, at a floor below the plausible size, detects nothing either (which supports E5) | the study's oracle needs R2 0.006 to 0.025 on one ticker for 80% detection (its I.1); a design-review probe found a fitted model's floor far higher (Part 10, T1.2). Expected: present; the pooled design decides its share | L1, L2, L5 |
| E5 | **Target predictability**: next-day single-stock returns of large capitalization stocks are (near-)unpredictable at this horizon | L1's sources whose effects pass RQ9's screen (graded per claim: the pre-registration's PR-5.2 and PR-0.7 (18)) report well-powered out-of-sample nulls in or near this setting (no eligible source: UNDETERMINED) / they report replicated skill | at a floor below the SESOI (the pooled design, or its oracle's bound), standard predictors (T3.1, T3.3, T3.4) do not beat the train mean / they do, or the model fails to reach published, replicated skill in this setting | none from the study, which tested only the LMU. Expected: not separable from E4 unless the pooled design brings the floor below the SESOI | L1, L5 |
| E6 | **Estimation variance**: the readout's free directions (15 x d memory columns, or min(256, n) RFF features, since the RFF readout caps its feature count at the fold's n training windows: `readouts.py` line 391) against 189 to 1,263 training windows per fold on one ticker and 945 to 6,315 on a five-ticker pool (its C.2) swamp any signal of plausible size | the fitted model's 80%-power R2 at least twice the shrunk oracle's on the same configuration, dataset and in-span linear signal structure (T1.2; on the i.i.d. structure, which no fitted model can see, the ratio is unbounded by construction, and on the non-linear one a linear readout's ratio also carries E2), its bootstrap interval excluding 2 / at most 1.25 times it, the interval excluding 1.25 (between: inconclusive; the ratios fixed in the pre-registration) | a lower-dimensional predictor beats the train mean where the LMU ties it (T3.1, T3.4) / none does | the study's D: every change that reduces the number of free directions moves cv_r2 toward the constant predictor. Expected: present and, with E4, the explanation of the return null | L5 |
| E7 | **Non-stationarity**: a predictive relation whose sign or size drifts is averaged away by the expanding-window folds | a heterogeneity test across folds (Cochran's Q on each fold's HAC-estimated coefficient of a pre-registered predictor, for example `returns_min`'s reversal, estimated on the disjoint eval blocks: on the nested expanding training windows, at the study's one-ticker fold sizes, Q's size falls from 0.059 to 0.004 and its power against a drift of 0.3 in the standardized coefficient from 0.53 to 0.11, a design-review probe) rejects at the pre-registered alpha / it does not, at power at least 0.8 against a pre-registered drift size (below that power, NOT MEASURABLE) | a fixed-length rolling train window on the same eval blocks detects what the expanding one does not (T3.1) / the two agree | the study's reversal sign for `returns_min`: negative in 45 of 60 development folds but 19 of 40 confirmation folds (its D). Expected: undetermined | L2 (D3), L5 |

E4 and E5 share a symptom, a null at the study's power; only the pooled design (Part 10) separates them. "The plausible effect size" in every row is a smallest effect size of interest (SESOI), derived by a rule the Phase-1 pre-registration (Part 10) fixes before any L1 result is read: the setting-distance order, each metric's mapping to daily single-stock R2, and the statistic taken over the RQ9-screened effects in the nearest setting (not their maximum, which carries the winner's curse and biases verdicts toward REFUTED and against E4). Its values (on the pooled design, one per signal kind, cross-sectional and market-wide: Part 10) are computed by that rule from L1's catalog and recorded in L5's pre-registration before any T1.2 result is read. Q6 (RULED) makes the smallest effect of interest a property of each use case: it comes from that use case's fit-for-purpose threshold, per horizon, which the Phase-1 pre-registration fixes (a use case by horizon table of metrics and thresholds, proposed in its v1.0 and ratified by the Overtoad on 2026-12-04, its values changed after a source check: its v1.1's PR-1.3). That replaces v0.4's single economic fallback (the R2 at which a mean-variance investor's squared Sharpe ratio rises by a stated amount; the increment is R2 (1 + S^2) / (1 - R2) for a daily Sharpe ratio S), which remains one candidate mapping for an economic threshold. The pre-registration fixes, before any L1 result is read, how a verdict uses the threshold-derived SESOI and the literature-derived value beside it; every verdict that depends on a SESOI is given per use case. E4's presence is judged against the SESOI, never against a literature value of zero, so E5's verdict cannot decide E4's. E5's presence needs well-powered out-of-sample nulls in or near the setting; an absence of eligible sources leaves it UNDETERMINED, not supported. If no design
reachable in process brings the floor below the SESOI, they are reported jointly as not separable
with this data, and the recommendation is the one right under both (a larger universe, a longer horizon or a
cross-sectional target).

### 1.3 Alternative perspectives this arc must keep open

The Overtoad asked to "take a step back ... considering similar and/or alternate perspectives on this problem space".
The study's conclusions point at the first three reframings below (its I.3 items 3 to 5, item 5 being its H.2 R4); the
others answer that request. All are hypotheses to evaluate against the literature (L1, L2) and the benchmarks (L5),
not settled:

- change the task, not the knobs: cross-sectionally demeaned returns, longer horizons, larger universes (its I.3 item
  3), measured on the study's arrays and the pooled design (T3.5, Part 10);
- study the LMU where signal exists, on volatility, against standard volatility models (its I.3 item 4; T3.2);
- fix the representation at the source (its H.2 R4, now in the adjacent arc);
- the LMU as one model class among several: other approaches (state-space models, reservoir computing,
  irregular-sampling models, standard econometric baselines, general-purpose learners) are in scope for L1 and, as
  baselines, for L5 (T3.2, T3.4);
- judge skill by its use (Part 13, Q6, RULED: five use cases, from human-supervised trading decisions to model
  performance evaluation, each with its own fit-for-purpose threshold): the harcot design
  (`juniper-harcot/notes/JUNIPER_2026-11-10_JUNIPER-HARCOT_FIRST-PASS-EQUITIES-STUDY-RUNNER-DESIGN-AND-PLAN.md`
  section 1) asks for results "actionable to the extent practicable", and economic value can disagree with R2 either
  way (Kelly, Malamud and Zhou 2024 against Nagel 2025; the M6 competition), so L1 and L2 assess both readings and S
  names the one each verdict uses.

---

## 2. Goals, non-goals and success

**Goals.**

- G0. Establish whether the study's datasets are what their columns and target claim (LD).
- G1. Establish whether juniper-recurrence's LMU is the LMU of Voelker, Kajić and Eliasmith (2019), clause by clause,
  classify every difference, and measure its memory's numerical accuracy (L0).
- G2. Place the model and the study in the literature, and extract the documented best practices that apply (L1, L2).
- G3. Make the model's topology and internal behavior inspectable (L3).
- G4. Compare the model with known-good implementations, the paper's own code among them (L4).
- G5. Measure the model where the outcome is known, and its detection floor on the study's data, so that its equities
  results can be read against a calibrated scale (L5).
- G6. Give each of E0 to E7 its two verdicts with evidence, and recommend the next experiment and changes (S).

**Non-goals.**

- No change to a published package inside this arc. A defect found here becomes an issue in its repository (Part 13,
  Q3, ruled) and, if it touches R1 to R4, a message to the adjacent arc first (Part 4.3). Fixes are separate reviewed
  changes.
- No new service sweep on equities. The adjacent arc owns the experiment interface until R5 lands; this arc's
  measurements run in process (Part 4.4).
- No re-run of the study. Its evidence (`reports/2026-12-01_lmu-equities-skill-study/`) is read, not regenerated,
  except where a line recomputes a number under a different test (L2, L5), without a defective column (LD) or with a
  corrected memory (L0's N8).

**Success.** Every line delivers its document, validated by its rounds (Part 4.5); the synthesis (Part 11) gives each
of E0 to E7 both verdicts with citations to the line documents; every defect found has an issue; and the next study's
design follows from the verdicts rather than from the knobs left unswept.

---

## 3. What is already known (do not redo)

### 3.1 The prior record this arc builds on

| Document | What it settles |
| --- | --- |
| `notes/JUNIPER_2026-06-14_JUNIPER-RECURRENCE_MODEL-DETAILED-DESIGN.md` | the model's design of record: the binding constraints C1 to C5 (its 0.5; C1 is "first-principles implementation"), what the model is NOT (its 1.3), the ZOH discretization and the eigendecomposition (its 3.2, 3.3), what is learned and what is fixed (its 3.4, whose read-in row, "Trained (linear projection)", D-WS4-1 superseded on 2026-06-15: next row) |
| `notes/JUNIPER_2026-06-15_JUNIPER-RECURRENCE_WS4-MODEL-BUILD-PLAN.md` | the ratified build decisions D-WS4-1 to D-WS4-3 (its 2; D-WS4-1 at line 59): the per-feature identity read-in with only the readout trained (a trained read-in is the deferred increment 1(b)), `target_dt` as a linear readout feature, the standalone scope; `model.py` lines 8 to 18 cite them. The design-record citation for J3, J5 and O4 |
| `notes/JUNIPER_2026-06-05_JUNIPER-RECURRENCE_RECURSE-DELTA-T-HANDLING.md` | why the per-step gap is the discretization step (Approach C) |
| `notes/JUNIPER_2026-06-18_JUNIPER-RECURRENCE_EVALUATION-DESIGN.md`, `notes/JUNIPER_2026-06-18_JUNIPER-RECURRENCE_EVALUATION-FINDINGS.md` | the Δt-proof evaluation (two execution tracks, the direct library C2 and the app I2, over synthetic datasets and an optional equities row) with acceptance bands ratified 2026-06-18 (OQ-14); the first equities re-bench (its 3.2: the -50 catastrophe was an unregularized readout); the nonlinear-readout capacity instrument (its 3.3, 3.4) |
| `notes/JUNIPER_2026-06-20_JUNIPER-RECURRENCE_DP3-READOUT-SPECTRUM-DESIGN.md` | why the readouts are linear, RFF and MLP, and why exact kernel ridge was rejected |
| `notes/JUNIPER_2026-06-24_JUNIPER-RECURRENCE_FULL-AUDIT.md` | the repository audit of 2026-06-24 (model, app and client source, observability, tests, CI, documentation), grounded against the design corpus, not the paper. Its 6 records the LMU math (ZOH closed form, eigenbasis, `expm1` guard) as re-derived and the batched rollout as matching the single-sequence oracle to about 1e-13, from static reading (its 2: no suite re-executed); N3 and N4 re-measure that claim rather than assume it |
| `notes/JUNIPER_2026-10-04_JUNIPER-RECURRENCE_EQUITIES-CV-BLOWUP-INVESTIGATION.md` | the crossval blow-up on equities |
| the study, Parts C to I | the knob trends, the readout defects R1 and R2, the alignment prototype, the scale-free inputs, the positive control and its power |
| `util/ad-hoc/verify_delta_t_reference_code.py` | the reference numerics the model's docstring cites (`lmu_varstep.py` lines 26 to 31): a copy of the model's own algorithm (the same eigen route and drive), so a regression record, not an independent reference |

### 3.2 First-read observations (inputs to L0, not findings)

Read on 2026-12-03 from juniper-recurrence `main` at `f8536a1f` (equal to `origin/main` then), as corrected by design
review round 1. L0 must re-derive each before it is a finding.

| Id | Observation |
| --- | --- |
| O1 | `lmu_matrices` (`juniper-recurrence-model/juniper_recurrence_model/units/lmu_varstep.py` lines 52 to 75) builds `A` and `B` by the formula of the paper's equation (2). |
| O2 | `step_matrices` (lines 119 to 127) and `rollout_batch` (lines 220 to 233) discretize by zero-order hold through a one-time eigendecomposition of `A` (lines 112 to 117). The docstring (lines 58 to 59) says the eigenvector matrix "becomes ill-conditioned for large d"; the model's tests do not measure it (`tests/test_lmu_model.py` lines 33 to 42 compare `rollout_batch` with `rollout` at d 12, `rtol=1e-6`, and the two share `V` and `Vinv`). The study ran d in {1, 2, 3, 4, 6, 8, 12, 16, 24, 32}; the route fails inside that range (Part 3.3). |
| O3 | The drive at step `k` is `u[k-1]` (lines 161 and 232; the docstring's zero-order-hold convention, lines 132 to 134). The paper's discrete update, equation (4), is `m_t = Ā m_{t-1} + B̄ u_t`. This is the study's "the memory read excludes the window's last observation" (its A.2, H2, R3). |
| O4 | There is no hidden state `h`, no encoders `e_x`, `e_h`, `e_m` and no kernels `W_x`, `W_h`, `W_m` (the paper's equations (6) and (7)); each feature drives its own memory through an identity read-in (lines 170 to 172), and only the readout is trained: in closed form for the linear and RFF readouts the study ran, by Adam for the optional torch MLP (`_readout_mlp.py` lines 139 to 150). D-WS4-1 (`notes/JUNIPER_2026-06-15_JUNIPER-RECURRENCE_WS4-MODEL-BUILD-PLAN.md` section 2) made the identity read-in deliberate, superseding the trained read-in of `notes/JUNIPER_2026-06-14_JUNIPER-RECURRENCE_MODEL-DETAILED-DESIGN.md` 3.4. The paper's closest configuration is LMU-0 (section 3.1: `W_x`, `W_h`, `e_h`, `e_m` disabled, `e_x = 1`, identity activation; `W_m` kept, the 500-parameter readout from the d = 100 memory to n = 5 outputs, set to equation (3)'s decoder and untrained for Figure 3), with one scalar memory: F > 1 identity-driven memories are F parallel LMU-0s, which the paper never ran. |
| O5 | The module docstring (lines 22 to 24) says the read-in is trained; `rollout_batch`'s docstring (lines 170 to 172) calls it an identity, as `model.py` lines 12 to 14 do ("no trained projection", following D-WS4-1). Lead for L0: the module docstring repeats the superseded 3.4 of `notes/JUNIPER_2026-06-14_JUNIPER-RECURRENCE_MODEL-DETAILED-DESIGN.md`, a candidate DOC-DEFECT. |
| O6 | A data-driven `theta` is the median per-window elapsed time (`model.py` lines 176 to 183). The paper sets theta per task (section 3.1: theta = T steps, though its code sets T - 0.5, Part 3.3; section 3.2: theta = 784 steps; section 3.3: theta = 4 steps). |
| O7 | The docstring's references (lines 30 to 31) name notes by their pre-2026-07-04 names, as do `model.py` (lines 9 to 10) and `readouts.py` (line 6). |

### 3.3 Discovered during the design review (observations; each owning line re-derives it)

Round 1's lanes (Part 14) measured or read these while reviewing v0.1. They are design-review observations, not
findings: the line named re-derives each before a line document relies on it.

| Observation (the line that re-derives it) | What round 1 measured or read |
| --- | --- |
| juniper-recurrence#248: the eigen-route ZOH loses accuracy as d grows (L0: N3, N4, N8) | Against `scipy.linalg.expm` of the augmented system (theta 44 and 91, gaps 1 and 3 days, 63 steps of N(0, 1) drive), the window-end memory's relative error is about 1e-13 at d 8, 8e-12 at d 12, 2e-9 at d 16, 6e-5 to 8e-5 at d 24, 3.6% to 5.4% at d 32 and 19% to 36% at d 64, with cond(V) 3.4e3, 6.0e5, 1.1e8, 4.0e12, 8.5e14 and 9.9e15 (lane D-D's probe, re-run by the orchestrator; lane D-A's extended-precision figures, 1.6e-4 at d 24 and 0.10 at d 32 on equities-like windows, are its own). The study's d 24 and d 32 cells (its C.2 and F.2 d sweeps; the S4/S4b grids g04 and g05) ran on that memory, and R1's constant-column threshold (about 1e-8 of a feature's scale) is meaningless at d >= 17 (a design-review probe on a level input, theta 44 and 91: 4e-9 at d 16, 3e-8 at d 17, 4e-7 at d 19, 1e-6 at d 20; the study's grid jumps from 16 to 24). R1 is to be re-checked against #248 (the adjacent arc's handoff of 2026-12-03); L0 extends it. |
| juniper-data#562: split-unadjusted share counts and a zero fill (LD) | juniper-data 0.17.1, the wheel that minted the study's datasets (its B.6; equal to tag `v0.17.1`), joins SEC share counts as-of on their `filed` date with no split adjustment (`generator.py` lines 881 to 889) and sets `market_cap = close * total_shares` (line 922) with `close` split-adjusted (line 1003; `defaults.py` lines 138 to 146); `fundamentals_fill: "zero"`, in 44 of 44 study registry entries (36 in `datasets.json`, 8 in `datasets_confirmation.json`), fills 0.0 (line 925). juniper-data `main`, which the primary checkout holds (later code, still versioned 0.17.1), has the same statements at lines 985 to 993, 1026, 1107 and 1029. In the archived NPZs `total_shares` / `market_cap` step at the first filing after each split: AAPL x3.976 / x3.754 (2020-10-30), NEE x4.002 / x3.963 (2021-02-12), NVDA x4.013 / x4.219 (2021-08-20) and x9.972 / x9.762 (2024-08-28), AMZN x20.026 / x22.101 (2022-07-29), GOOGL x19.852 / x21.372 (2022-07-27); GOOGL's shares are <= 0 on 24 (look-back 256) to 272 (look-back 8) window-end rows of each megacap5 2015-2022 dataset. Lane D-C places the study's unexplained C.3 mechanism 3 (a `total_shares` column at \|z\| 823, fold 2 of AAPL 2017-2024, look-back 64) on AAPL's step inside that fold's eval block; LD settles that link. R4 is to cite #562 (that session's recorded intent) and leaves these columns unchanged. |
| The paper's Mackey-Glass task is a recall in its code (L4: K0, C5; L5: T2.1) | In branch `paper` of `abr/keras-lmu` (`16ff3d40`), `experiments/mackey-glass.ipynb` sets `Y = X[:, :-15]`, `X = X[:, 15:]`: the target precedes the input by 15 steps, and the printed NRMSE are Table 2's. Its authors fixed it on 2020-01-10 (branch `fix-mackey-glass`, commit `9e28b7f683`, "Add bias to LMU and fix Mackey Glass experiment", unmerged); the forward task's printed NRMSE are the parallel-LMU paper's Table 3 (both sets in T2.1). A fixed Legendre memory with a least-squares readout scores NRMSE 0.0002 to 0.0098 on the recall and 0.39 to 0.49 forward (lane D-B). |
| Figure 3 carries a one-step misalignment (L4: C4; L5: T1.1) | The capacity notebook sets theta = T - 0.5 ("nengolib/issues/169"), the text T steps. The theta' = theta decoder's DC group delay is theta - 0.5 steps under equation (4)'s drive and theta + 0.5 under the model's, so at the notebook's theta equation (4)'s decoder reads T - 1 steps back, one step short of the delay T (aligned: theta = T + 0.5), and Figure 3's error rising with delay is that misalignment (lane D-A, T 100: 7.7e-3 to 1.9e-2 at the notebook's theta, 1.1e-4 at the longest delay aligned). |
| An interior zero gap drops an observation (L0: J10, N4) | `rollout_batch` treats dt = 0 as a no-op (lines 186 to 189, 226 to 232), dropping the observation before it; `rollout` refuses one (lines 158 to 159). |
| `time_unit` is "steps" for every app-built model (L0: J7, N7; L3: V1) | `model.py` line 93's default, which nothing under `juniper_recurrence/` overrides, while equities `dt` and theta are calendar days. |
| "Abar is a contraction" (docstring lines 94 to 95) is false in the 2-norm for d >= 3 (L0: J11) | The numerical abscissa of `A` is negative at d 1 and 2 (-1.0 and -0.59; contractions there) and runs from +0.65 at d 3 and +1.6 at d 4 to +130.4 at d 32, and the largest \|\|expm(A h)\|\|_2 over h is 1.09 (d 3), 1.15 (4), 1.35 (8), 1.61 (16), 1.91 (32); every eigenvalue's real part is negative, so stability holds. |

---

## 4. Arc design

### 4.1 Lines of inquiry

The Overtoad's six lines, numbered as given (Appendix A), plus LD, a dataset audit added by design review round 1
because none of the six inspects the data, and the synthesis that answers Part 1.2.

| Line | Question | Primary deliverable | Design depth (Parts 5 to 11) | Review rigor |
| --- | --- | --- | --- | --- |
| LD | Are the study's datasets what their columns and target claim? | an audit note, a check script over the archived NPZs and cache, its outputs; the full audit added to juniper-data#562 and an issue per further defect | full: eight checks and the recomputations they trigger | HIGH |
| L0 | Is the code the paper's LMU, clause by clause, and is its memory numerically accurate? | an audit note, an executable check script, its outputs | full: a clause ledger and eight numeric checks with gates fixed in advance | HIGH |
| L1 | What does the literature say about LMUs, their relatives and this problem space? | a literature review with an annotated bibliography and a search log | full: nine research questions, a search protocol with eligibility and a stopping rule, a raw-capture claim discipline | MEDIUM-HIGH |
| L2 | Which documented best practices apply, and does the study follow them? | a best-practice catalog and a gap analysis | medium: eight practice domains, a verdict scheme, recomputations by re-run | MEDIUM (its recomputations HIGH) |
| L3 | How can the model's topology and behavior be visualized, with which tools? | a short survey and a prototype figure script | light: tool criteria and seven figures | LOW |
| L4 | Does the code agree with known-good implementations, numerically and operationally? | a comparison note, comparison scripts in isolated environments, outputs | full: six references (K0 to K5), six comparisons | HIGH |
| L5 | Does the model reach known outcomes where the answer is known, and what is the smallest effect it detects? | a pre-registration, a benchmark note, scripts, outputs | full: the pre-registration's requirements, three tiers and a pooled design | HIGH |
| S | Which of E0 to E7 hold, and what next? | a synthesis note | medium | MEDIUM |

The design depth follows the line's nature: LD, L0, L4 and L5 make measurements whose errors would propagate into
every later decision, so their methods are specified to the check (L5's to what its pre-registration must fix); L1 and
L2 are desk research whose main hazard is a fabricated or misread source, so their designs specify the claim
discipline (L2's recomputations, as measurements, get a HIGH lane); L3 is exploratory, and its two figures that carry
an inference (V4, V7) are drawn from L0's and L5's outputs.

### 4.2 Dependencies, phases and gates

```text
Phase 0  design (this document) -> review rounds 1 to 3, each with its corrections -> land, merge
Phase 1  L0 audit         L1 literature         LD data audit    L3 visualization    (L4 environment build)
            |                |
Phase 2  L4 comparisons   L2 practices + gaps -> L5 pre-registration (after L2's test rulings) and its review, then tier 1 (gate G1; G2 for T1.2's study data)
            |                |                     |
Phase 3  L5 tiers 2 and 3 and the pooled design (gate G2, LD's rulings, for tier 3 and the pooled design; tiers 2 and 3 also after L4's C1 to C4)
Phase 4  S synthesis -> review -> land, merge
```

- LD, L0, L1 and L3 start together, but no LD, L0 or L1 result is read before the Phase-1 pre-registration (Part 10) has passed its review round and is pushed; L3's V4 and V7 wait for L0's N7 and L5's outputs. L2 shares L1's corpus and may start
  with L1, its catalog citing L1's entries. L4 compares what L0's ledger lists; its environments can be built in Phase 1.
- **Q7's Phase B** (Part 4.4: the juniper-recurrence conda environment) runs in parallel with Phase 1 and finishes
  before Phase 2's L5 baselines need it.
- **Gate G1 (L5 tier 1).** (Gates G1 and G2 are phase gates, not Part 2's goals of the same names.) A benchmark on a wrong memory measures nothing. N1, N2 and N5 pass; N3 and N4 grade every
  (d, theta) against Part 5's gates; every run of the model whose result is read for E2 to E7 (L5's tiers 1 to 3 and L4's C5) uses cells graded ADEQUATE or better, or N3's reference
  memory elsewhere (C3 and C4 may run the eigen route anywhere, as numerics evidence for J2, and Part 11's factorial at its eigen-route level, where the memory is a factor; T2.1's match to the parallel-LMU layer is d 40 and T2.2's d 468, where the eigen route is a DEFECT: a readout fitted there would lose to K1 for a numerics reason, E1, and be read as E2); and L5's pre-registration has passed its own review round and is pushed (Part 10).
- **Gate G2 (measurements that rely on the study's columns).** The parts of L4's C3 and C5 that use the study's data,
  L5's T1.2 arms on the study's datasets that are read for E3 or as corrected floors (its raw-input and representation arms would otherwise read a defective column as
  E3; the as-run arms that read the study's null are read for nothing else: the pooled design), L5's tier 3 and the pooled design run only on datasets and columns LD has ruled on (passed, corrected or excluded, each
  stated). Tiers 2 and 3 also wait for L4's C1 to C4. L2's rulings on the tests (for example Diebold-Mariano
  against a nested-model test, and the Newey-West lag set) come before L5's pre-registration is frozen, not beside it: that file fixes the test, alpha and lag rule of every tier before tier 1 runs, and T1.2's floor is measured under the test tiers 2 and 3 will use (the study's positive control held on 8 of 8 confirmation sets at lag 7 and on 4 at lag 15).
- The Mackey-Glass runs of L4's C5 (i) and L5's T2.1 are one set, made once under L5's pre-registration and cited by
  both.
- Each line lands in its own pull request (document, scripts, evidence) once its result review passes, and merges
  under the arc's approval. A line that finds a defect does not wait for the fix.

### 4.3 Coordination with the adjacent R1 to R5 arc

That arc (this document's header) changes the experiment interface (R5, juniper-ml#2752), the readouts (R1, R2), the
model's input alignment and the app schema (R3) and juniper-data's feature sets (R4). This arc:

- **edits no file that arc owns**: `util/experiment_stack.bash`, `util/experiments/run_suite.py`,
  `util/experiments/run_experiment.py`, `tests/test_experiment_stack_script.py`, `tests/test_run_suite.py`, any file
  under `juniper-recurrence/` or `juniper-data/`. It creates only new files: this note and the line notes under
  `notes/`, scripts named `util/ad-hoc/<creation date>_lmu_reeval_*`, evidence under
  `reports/2026-12-03_lmu-skill-reevaluation/`, and handoffs. The one exception is Q7's Phase B (Part 4.4): its small
  pull request in the juniper-recurrence repository adds the environment spec and updates that repository's
  `AGENTS.md`, after that session has been told;
- **starts no experiment stack and no suite** while R5 is open (the fix for R5's issue, juniper-ml#2752, has not landed, and the no-stacks hold stands until
  that session lifts it), and afterwards none in parallel;
- **audits a pinned source, and runs against it**: the model as published in juniper-recurrence-model 0.6.0 (the
  study's version; its B.6: the source it ran equals tag `juniper-recurrence-model-v0.6.0` but for one comment line),
  each audited file's sha256 recorded and the diff to `main` stated (at `f8536a1f`, 28 commits on, only `data.py`
  differs in the model package, by one line). `JuniperCascor1` imports the model from the primary juniper-recurrence
  checkout (an editable install, `__editable__.juniper_recurrence_model-0.6.0.pth`), so syncing that checkout would
  carry R1 to R3 into this arc's runs. Every in-process run therefore puts a pinned copy of the 0.6.0 source (under
  `tmp/reeval/pins/`) first on `sys.path` and first checks the sha256 of the imported model files, of the app files it
  calls (the installed juniper-recurrence 0.8.1 wheel's `_folds.py`, `routers/crossval.py`, `_readout.py`) and of the
  study harness against the pins, refusing on a mismatch. This arc never syncs, edits or reinstalls the primary
  checkout or any environment; the audit reports against its pin and lists `main`'s later deltas at the end;
- **reports findings that bear on R1 to R4 to that session first** (by its ListAgents name, with the `[ref]` if the
  name is ambiguous), then records them here, as round 1 did for juniper-recurrence#248 (R1 is to be re-checked against it) and
  juniper-data#562 (R4 is to cite it: that session's recorded intent). L0's drive-timing check and L5's volatility benchmark bear on R3; L2's
  representation practices bear on R4.

### 4.4 Evidence, reproducibility and duplication

The study's discipline (its A.7 and Part B) carries over:

- every script lives in `util/ad-hoc/` with the file header `util/ad-hoc/README.md` asks for, and passes G5 (gate
  G-PATH, `util/home_path_literal_check.py`: no `/home/pcalnon` literal), G-TMP (`util/tmp_path_literal_check.py`) and
  the CodeQL prescreen (`util/ad-hoc/2026-10-05_codeql_python_prescreen.py`);
- every Python process runs with `PYTHONDONTWRITEBYTECODE=1` and `-B` (round 1 left three gitignored bytecode files, one
  in the primary juniper-recurrence checkout: Part 14.1; `-I`, which reading fetched files calls for, ignores every
  `PYTHON*` variable, so the variable alone does not stop a write: round 2's lane Y wrote one cache file into its own
  output directory that way);
- every run records its environment (`util/ad-hoc/2026-12-01_lmu_equities_environment.py` or its equivalent), the pin
  check (Part 4.3) and the sha256 of every output;
- seeds are fixed and recorded; every headline number is computed twice by independent paths (two implementations, or
  the harness and the model API; two processes on one seed prove determinism, not correctness) and compared exactly or
  within a stated tolerance; a Monte Carlo number duplicated on other seeds, within its Monte Carlo error (at most 3
  sqrt(2 p (1 - p) / N) for a power p from N repetitions); a number from a network trained with TensorFlow (not
  bit-reproducible on CPU), across at least three seeds;
- the study's datasets are read from a sha256-verified extraction of its binary archive (rehomed with
  `util/ad-hoc/2026-12-01_lmu_equities_rehome.py` as `reports/2026-12-01_lmu-equities-skill-study/README.md`
  describes, every member checked against `binaries_manifest.json`), not through the committed registries, which point
  into unprotected live run directories (32 of the 44 entries under `~/.local/state/juniper-experiments/`, the 12
  development datasets under juniper-harcot's `reports/studies/first-readout-sweep-20261118T010315Z/cells/`); third-party price data is never
  committed (that README's archive policy), and text extracted from fetched sources (L1) stays under `tmp/`;
- in-process work uses `/opt/miniforge3/envs/JuniperCascor1/bin/python` (the study's interpreter) against the pins; a
  reference implementation that needs other packages gets an isolated virtual environment under the worktree's `tmp/`
  (Part 13, Q1) and never changes an existing conda environment. L5's baselines need packages JuniperCascor1 lacks (scikit-learn, LightGBM, XGBoost, arch, statsmodels and pandas are absent: T1.3's and T3.2's GARCH QMLE, T3.4's gradient-boosted trees). Q7 (Part 13, RULED 2026-12-03) gives juniper-recurrence its own conda environment, in three phases:
  - **Phase A (now).** Model work stays on JuniperCascor1, which reproduces the study bit for bit. Where a baseline
    needs a package that environment lacks before the new one exists, an isolated virtual environment under `tmp/` on
    Q1's terms bridges the gap; T1.4's juniper-data at June's source (no version is on record: T1.4) is built the
    same way. No conda environment is changed in this phase.
  - **Phase B (in parallel with Phase 1; needed before Phase 2's L5 baselines).** The environment's spec is written in
    the juniper-recurrence repository as a small pull request, mirroring `juniper-harcot/conf/conda_environment.yaml`
    (name `JuniperHarcot`, `python=3.14`; `JuniperRecurrence` is the suggested name, the Overtoad's to change). It
    carries the model's and the app's dependencies plus scikit-learn, statsmodels, arch, LightGBM and whatever else
    the arc needs (pandas, mpmath); both juniper-recurrence packages require Python >= 3.12, and conda-forge's builds of
    LightGBM and arch for the chosen Python are checked on the day. The same pull request updates
    `juniper-recurrence/AGENTS.md`, whose line 155 says no dedicated on-host conda environment carries the app's
    dependencies. The adjacent arc is told first (Part 4.3). The environment is then created on the host and its
    package versions recorded. The parent `Juniper/AGENTS.md` conda table is unversioned and the Overtoad's to edit:
    the Overtoad is told, and it is not edited here.
  - **Phase C.** The arc's runs move to the new environment only after its numerics reproduce the study's stored
    values as the study's own parity checks did (its B.1 and B.5): bit-exact, or with every difference documented (a
    different numpy or BLAS can change digits).
- **C1 is respected**: a reference implementation is a comparator in `util/ad-hoc/` scripts, never a dependency of
  juniper-recurrence, and none of its code is copied into the repository.

### 4.5 Validation protocol

The Overtoad's requirement (Appendix A): adversarial evaluation by independent agents of each sub-task design, at the
rigor its nature calls for. The standing SOP (several independent agents, each with a different lens, told to refute
rather than confirm and to re-derive from the source rather than re-read the document) applies to designs and results.

**Design review (this document).** Each round runs several lanes at once, each blind to the others and each with its
own lens; round 1's four lanes and their lenses are tabulated in Part 14.1. In round 1 every line got one substantive
lane plus the factual re-probe: L0 and L4 shared D-A, L5 and S D-B, L1, L2 and L3 D-C (D-C's finding DC-1 created LD).
Rigor differs in the result reviews: HIGH three lanes, MEDIUM-HIGH and MEDIUM two (L2 adds a HIGH lane for its
recomputations), LOW one. Round 2 runs on the corrected document, aimed at what round 1's corrections changed, LD
included (round 2 of earlier arcs found defects introduced by round 1's fixes); the Phase-1 pre-registration gets a round of
its own before any LD, L0 or L1 result is read, and L5's before any L5 run. Each lane writes `findings.txt` and `fixes.json` to the worktree's
`tmp/reeval-design-r<N>/lane-<id>/`; its final message is the record and is logged before anything else.

**Result review (each line).** Each line's deliverable gets its own round before it lands; the lanes are named in its
part. A line's validation record is a part of its own document, in the form of the study's Part J: finding, verdict,
what changed.

### 4.6 Landing

- Never `git commit` (YubiKey signing hangs headless): `util/open_signed_pr.py` opens the branch, signed commit and
  pull request; `util/push_signed_commit.py --expected-head <sha>` adds commits.
- Merge with `python3 -u util/safe_merge.py --pr N --repo juniper-ml --merge-method squash --execute`, reading its
  `MERGED` line. `--repo` takes the bare name (the tool prefixes `--owner`, default `pcalnon`): `--repo
  pcalnon/juniper-ml` would address `pcalnon/pcalnon/juniper-ml` and exit without merging.
- Before every push: the CodeQL prescreen on every `.py` the pull request adds, G-TMP, `pre-commit` on the files, and
  the doc-link check with `--exclude tmp`.

### 4.7 Handoff points

The arc spans several sessions. Hand off at each phase boundary (Part 4.2), at the 15-tool-call or 5-edited-file marks
when a phase is mid-flight and the thread is losing sharpness, and whenever the context nears the compaction
threshold. Each handoff is archived under `prompts/thread-handoff_automated-prompts/` and lands with the next pull
request.

### 4.8 Cost (stated before any run)

- Agents: design review rounds 1 (four lanes, done), 2 (three, done) and 3 (two); the two pre-registrations' rounds (two or more lanes each);
  result reviews LD 3, L0 3, L1 2, L2 3, L3 1, L4 3, L5 3, S 2; K5's author; second rounds where a first finds a
  MAJOR: about 30 to 45 agent runs, plus an editor run wherever an agent applies a round's fixes (round 1 used one).
- Pull requests: 9 (this plan, LD, L0 to L5, the synthesis), each through CI (juniper-ml's budget in
  `util/safe_merge.py` is 2,800 s) and the CodeQL prescreen. Sessions: one or more per phase (Part 4.2), so at least
  5.
- CPU: N1, N2, N4 to N7 and L3 take minutes (round 1's probes each ran in under a minute); N3's mpmath sweep takes about a minute per point at d 100 (round 3's T-11); N8's and LD's recomputations re-run
  study cells through the harness (0.7 to 8 s per cross-validation on its sweep path); T1.2 is the largest Monte Carlo item, above
  the 20 to 40 CPU hours lane D-B estimated for a smaller design, recomputed in its pre-registration (Part 10); C5's and T2.1's Keras training gets a budget before running (the
  `fix-mackey-glass` notebook ran at 5.35 to 6.01 s per epoch on CPU; the paper trains up to 500 epochs). At that rate one 500-epoch Mackey-Glass run takes 45 to 50 minutes (unmeasured for TensorFlow 2.19 in float64, likely slower), so the shared T2.1 / C5 (i) set (two K1 configurations and C5's rungs (4) to (7), three seeds each) is of the order of 15 CPU hours before any configuration search, and C5 (ii) adds its own: possibly larger than T1.2, so one epoch of each configuration is timed and the budget written down before Phase 2 is scheduled; T2.2 is
  hours and gated (Part 13, Q2).

---

## 5. L0 -- Implementation audit against the seminal paper

**Question.** Does juniper-recurrence's LMU implement the LMU of Voelker, Kajić and Eliasmith (2019, NeurIPS;
`papers/NeurIPS-2019-legendre-memory-units-continuous-time-representation-in-recurrent-neural-networks-Paper.pdf`);
where it differs, is the difference faithful, a documented extension, a deliberate omission, an undocumented deviation
or a defect, and could it suppress skill on equities? Is its memory numerically what its mathematics says?

**Sources.** The paper; its code of record (Part 9, K0) where the text is silent or the code departs from it; the
Overtoad's annotated copy
(`papers/NeurIPS-2019-legendre-memory-units-continuous-time-representation-in-recurrent-neural-networks-Paper_annotated.pdf`),
whose annotations are 141 freehand `/Ink` strokes on 9 of its 10 pages (65 on page 3) with no text: each annotated
page is rendered and its handwriting read, each annotation is addressed by a ledger row or recorded as out of scope,
and the renders are kept; the design record (`notes/JUNIPER_2026-06-14_JUNIPER-RECURRENCE_MODEL-DETAILED-DESIGN.md`,
with D-WS4-1 to D-WS4-3 of `notes/JUNIPER_2026-06-15_JUNIPER-RECURRENCE_WS4-MODEL-BUILD-PLAN.md`) and section 6 of
`notes/JUNIPER_2026-06-24_JUNIPER-RECURRENCE_FULL-AUDIT.md`, a prior claim to re-measure; the pinned code (Part 4.3):
`units/lmu_varstep.py`, `model.py`, `readouts.py`, `_readout_mlp.py`, `data.py`, and the app files that shape what the
model sees or is, `_folds.py`, `routers/crossval.py` and `_readout.py` (`build_lmu_regressor`, `readout_diagnostics`),
from the juniper-recurrence 0.8.1 wheel the study's harness imported (its B.6).

**Method 1 -- the clause ledger.** One row per clause:

| Paper clause | Content |
| --- | --- |
| P1 | equation (1): `theta m'(t) = A m(t) + B u(t)`, scalar `u`, `m` in R^d |
| P2 | equation (2): the entries of `A` and `B`, indices 0 to d-1 |
| P3 | equation (3): decoding `u(t - theta')` through the shifted Legendre polynomials |
| P4 | equation (4): `m_t = Ā m_{t-1} + B̄ u_t`, the drive's timing |
| P5 | equation (5) and its text: Euler, ZOH, and the step relative to theta |
| P6 | the approximation error, O(theta omega / d) |
| P7 | equation (6): the hidden state |
| P8 | equation (7): the encoders |
| P9 | which parameters train (Ā, B̄ and theta not trained in the paper's experiments) |
| P10 | initialization (section 3) |
| P11 | training by backpropagation through time |
| P12 | the choice of d and theta per task (sections 3.1 to 3.3) |
| P13 | section 4's characteristics (linear-nonlinear processing; the d against n trade-off; optimality, uniqueness and the perturbation result; scalability to d = 10,240) |
| P14 | stacking layers (section 3.3) |

Juniper's own items: J1 the variable-step ZOH (Approach C); J2 the eigendecomposition's numerics
(juniper-recurrence#248); J3 one memory per feature with shared `A`, `B`, theta and an identity read-in (D-WS4-1); J4
the readout at the last valid step (`_readout_index`) and the gather in `_memory_block`; J5 the `target_dt` side
channel and bias; J6 the readouts (linear and RFF in closed form, the optional torch MLP by Adam); J7 the theta
default, its units and the declared `time_unit`; J8 the time units (calendar days, weekend gaps); J9 the input scale
entering the memory (raw levels); J10 the zero initial state, `dt[0]`, the zero-gap padding and an interior zero gap;
J11 the docstrings' claims: "HiPPO-LegT" (`lmu_varstep.py` lines 10 to 11 and 53; true only up to a diagonal change of
basis and a factor 2 in theta, Part 9, K2), "Abar is a contraction" (Part 3.3), "Practical range ~4..64" for d (line 58; the eigen route exceeds N3's ADEQUATE gate from d 20 on a level input, Part 3.3 and N7, and from d 21 on N(0, 1) drive, round 3's T-5) and the trained read-in (O5).

Each row carries: the paper's locator (equation or section), the code's locator (file and line at the pin), the
verdict (FAITHFUL, EXTENSION, DELIBERATE-OMISSION, UNDOCUMENTED-DEVIATION, DEFECT, DOC-DEFECT), the design-record
citation that makes an omission deliberate, the evidence (a check below, or a quoted line), and a skill-relevance
grade (HIGH, MEDIUM, LOW, NONE) with its reasoning and, where the study already measured it, the study's section.

**Method 2 -- numeric checks** (`util/ad-hoc/<creation date>_lmu_reeval_l0_checks.py`; outputs under
`reports/2026-12-03_lmu-skill-reevaluation/l0/`). The check code that states the paper's mathematics is written from
the paper, not copied from the model. The gates are fixed here, before any run, and no tolerance is taken from the
errors of the system under test.

| Check | What it tests | Pass |
| --- | --- | --- |
| N1 | `A`, `B` against equation (2) written independently, d = 1 to 64 | exact equality |
| N2 | the transfer function of (A, B) with the decoder at theta' = theta against the [d-1/d] Padé approximant of exp(-theta s) derived independently (tests P2 and P3 together), with an independently written decoder and with the model's `decode_weights(1.0)`; the transfer function with `decode_weights(0.0)` against 1; K3's `PadeDelay` as a second leg if K3 installs | equal in exact rational arithmetic for d = 1 to 64 (the Taylor moments `1^T A^-(k+1) B = -(-1)^k / k!` for k < 2d suffice; round 1 verified them in about 30 s of pure Python), or per-coefficient relative error <= 1e-12 in float64 (an absolute tolerance passes the high-order coefficients, 6.6e-127 at d 64, vacuously); the theta' = 0 decoder equals 1 + O(s^d) for every d: its Taylor coefficients of orders 0 to d - 1 match 1 exactly and that of order d does not (-1/60 at d 3, -1/840 at d 4), so all d orders are checked, not only the second |
| N3 | `step_matrices` against an extended-precision reference (`mpmath.expm` of the augmented system (mpmath 1.3.0 is in JuniperCascor1; python backend: one `mpmath.expm` of the augmented system at dt/theta = 10 took 0.1 s at d 8 and 1.8 s at d 32, and at d 100 it runs 53 products of 101 x 101 at 309 bits, about 1.2 s each, so about a minute at dt/theta = 10 there and minutes per d over the sweep), its precision set per (d, dt/theta) to at least 20 digits beyond \|log10 \|\|expm(A dt/theta)\|\| \| (that norm is 6.5e-20 at d 8 and 1.2e-54 at d 100 for dt/theta = 10); not `np.longdouble`, which numpy.linalg and scipy.linalg.expm refuse and in which no scaling and squaring reaches 1e-12 relative accuracy at dt/theta = 10 for d >= 4 (eps / \|\|expm(10 A)\|\| is 2e-6 at d 4); `scipy.linalg.expm` as a second leg, which loses relative accuracy at dt/theta = 10. Where Ā underflows, the gate grades the step's action, \|\|[ΔĀ ΔB̄]\|\| / \|\|[Ā B̄]\|\|, not Ā's own relative error), at every d from 1 to 32 (the study's d among them; Part 3.3's crossings, R1's threshold at d 17 and the ADEQUATE gate near d 20, lie between its 16 and 24) plus 48, 64 and 100 (the paper's d for section 3.1), dt/theta from 1e-4 to 10; the condition number of the eigenvector matrix; the imaginary residue that `.real` discards (lines 127 and 233) | the normwise relative error graded against gates fixed here: <= 1e-12 FAITHFUL numerics, <= 1e-6 ADEQUATE, above 1e-6 a DEFECT, whose skill relevance N8 measures at a (d, dt/theta) the study ran; beyond those cells the grade also tests the docstring's "Practical range ~4..64" (J11). Part 3.3's leads are its first reproduction, and its results extend juniper-recurrence#248 |
| N4 | `rollout_batch` (the path the model uses) against a step-by-step reference with Ā, B̄ from N3's reference per distinct gap, and against `rollout` (a consistency leg only: both share `V` and `Vinv`); several sequences with different gap patterns, F > 1 channels with distinct drives, float32-rounded inputs at the study's scales (levels near 150, a constant 28.69, market caps up to 3.1e12 on the development datasets and 5.0e12 on C3's megacap5), zero gaps inside and after the valid steps | the normwise relative error of the state and, per feature and per memory column (the readouts standardize each column), its signal-relative error (cross-window std of the error over cross-window std of the reference state), each against N3's gates (a normwise error can be magnified in a column by up to its level-to-spread ratio, about 3e3 for AAPL's `total_shares` within a pre-split fold; a design-review probe on fold 2's training rows at theta 21 and d 16 measured about 50x, 2.2e-7 against a normwise 4.3e-9); a column whose reference cross-window std is below 1e-8 of its feature's scale (the input's mean absolute level, as R1's threshold is defined, not the column's own magnitude: the higher-order columns of a constant input are themselves near 0, and graded against their own magnitude `cost_basis`'s columns score 47 at theta 21 and d 16 and 120 at theta 5 and d 8, while against the feature's scale no column of AAPL 2017-2024 look-back 64 exceeds 1e-6 at d <= 16 at theta 5, 21 and 91 on its fold-0 and fold-2 training rows) (for example `week52_low` over AAPL 2017-2024's fold 0 at theta 5 to 21, the study's C.3 mechanism 1) is reported as numerically constant (N7), not graded by a ratio of rounding noise to rounding noise; an interior zero gap's handling recorded (`rollout_batch` drops the preceding observation, `rollout` refuses it); a cell's grade (a (d, theta) on a dataset and input set), for gate G1 and N8, is the worst of its normwise grade and its per-column grades over the columns its inputs carry |
| N5 | the drive's timing through the readout path (`LMURegressor._memory_block` and `_readout_index`): a unit impulse at the readout step, then at the step before, with `seq_lengths` absent and shorter than L (zero-gap padding), with a `readout_mask`, and dt > 0 at the readout step; the gather and reshape against an independent per-window, per-feature indexing of the same `rollout_batch` trajectory (per-feature `rollout` reads are N4's consistency leg, not a reference for the gather: `rollout` takes `.real` of its step matrices at every step and `rollout_batch` once per output, so the two differ, from about 1e-15 at d 4 to 2.6e-2 at d 32 in round 2's probe); the DC group delay of the theta' = theta decoder at constant gaps under the model's drive and under equation (4)'s | the state at the readout exactly zero for the first impulse and non-zero for the second (the code half of O3; the paper half rests on equation (4) and on K0 and K1, which update m with u_t before the hidden state reads it); the gather exact; the group delays tabulated (round 1: theta + 0.5 steps under the model's drive, theta - 0.5 under equation (4)'s) |
| N6 | delay reconstruction by equation (3) on band-limited white noise, omega in cycles per unit time (the paper's theta omega = 10 is 10 Hz over theta = 1 s; the docstring's figures use omega = 2 rad/s, the cited script's (`util/ad-hoc/verify_delta_t_reference_code.py` line 170)), sweeping theta omega / d at dt/theta <= 1e-3 so that the sampling floor (about omega dt / (2 sqrt 2), omega in radians) lies below the memory's error; truth = the delayed sample under the drive in use; the model's memory and the same mathematics through N3's reference | the reference's error falls with d at fixed theta omega; the model's equals it within N3's gates up to a reported d (round 1: to 3 digits up to d 24, 6x to 8x worse at d 28, 14x to 37x at d 32). The docstring's figures (`lmu_varstep.py` lines 26 to 29) come from a delayed sinusoid run through a copy of the same algorithm and equal their grid's sampling floor (0.035 for every d from 4 to 24); that case is re-run only to confirm this |
| N7 | the study's operating point: the distribution of `dt` in the study's datasets; the theta of every cell (the data-driven default per look-back and the pinned 5 to 365 days); the study's d values; each feature's input scale (raw levels, up to a market cap of 3.1e12 on the development datasets and 5.0e12 on C3's megacap5); `z = lambda dt / theta` per mode; N4's error at each; the columns that are numerically constant or numerically corrupted; the declared `time_unit` (Part 3.3) | a table per (d, theta, look-back) the study used; links to the study's C.3 mechanism 1 and R1 (whose constant-column threshold assumes a rounding floor near 1e-8 of a feature's scale, which the eigen route exceeds from d 17 by a design-review probe (Part 3.3), while N3's ADEQUATE gate would pass d 17 to 19; the adjacent session's R1 is told). Modes whose `exp(z)` underflows are harmless (decayed within a step) |
| N8 | the impact of a numerics DEFECT: every study cell whose (d, theta) N3 or N4 grades DEFECT (round 1's normwise leads: every d 24 and d 32 cell; N4's per-column grades may add others) recomputed with the reference memory, through the harness, with the same folds, readouts and seeds | first each cell reproduced bit for bit through the eigen route (as LD and L2 do), then recomputed with the reference memory: the change in cv_r2, pooled R2 and `dm_t` per cell, and whether any study statement changes (for example the C.2 and F.2 d trends, which end at d 32), judged by a rule the Phase-1 pre-registration fixes before any N8 number is read (an A.6 outcome flips; a d trend's sign or argmax moves; a cell's cv_r2 moves by more than a stated margin); cells with a C.3 blow-up (a fold r2 below -1) are compared by A.6 outcome and fold rank, not by cv_r2 difference |

**Deliverable.** `notes/JUNIPER_<date>_JUNIPER-RECURRENCE_LMU-VS-VOELKER-2019-IMPLEMENTATION-AUDIT.md`: the ledger,
the checks' results, the annotations' disposition (with the renders), a list of defects (each with an issue; J2's
extends juniper-recurrence#248), and a skill-relevance ranking of every non-FAITHFUL row.

**Acceptance.** Every P and J row has both locators and a verdict; every numeric statement cites a check output; every
DEFECT has an issue number; nothing in the ledger rests on Part 3.2 or 3.3 without a re-derivation.

**Result review (HIGH; three lanes).** (1) an independent ledger: an agent given only the paper and the pinned code,
not the audit, writes its own verdicts, and the two ledgers are diffed; (2) re-probe every locator and re-run N1 to N8
from a clean shell; (3) attack every verdict class and skill-relevance grade, defaulting to "not shown".

**Risks.** The audit inherits the framing of the design record
(`notes/JUNIPER_2026-06-14_JUNIPER-RECURRENCE_MODEL-DETAILED-DESIGN.md` with D-WS4-1 to D-WS4-3): a deliberate
omission is still a capacity question, for L4 and L5. By the normwise leads the eigen route is adequate at the default d 16 and above N3's
ADEQUATE gate from d 20 to 21 (Part 3.3 and N7 for d 20, round 3's T-5 for d 21; N6's reconstruction departs from d 28 by round 1's leads), so N3 covers every d the study ran, the crossing between, and
beyond.

---

## 5A. LD -- Dataset audit

**Question.** Are the study's datasets what their columns and target claim, and which of the study's conclusions does
any defect touch?

**Why.** Every measurement of the study, and parts of L4 and L5, ran or will run on these datasets, and none of the
Overtoad's six lines inspects them. Round 1 found split-unadjusted share counts and a zero fill in them (Part 3.3,
juniper-data#562), possibly behind the study's unexplained C.3 mechanism 3.

**Sources.** The study's binary archive (outside git;
`reports/2026-12-01_lmu-equities-skill-study/binaries_manifest.json` pins each member's sha256), read in memory or
from the rehomed extraction (Part 4.4), with its equities cache CSVs; each dataset's meta (`<source_run>/data/<dataset_id>.meta.json`, in the run directory its registry
entry names (beside the NPZ for the 32 entries under `~/.local/state/`; the 12 development datasets' NPZs are not in `<source_run>/data/`), and not in the archive: LD copies the 44 into its evidence with their sha256 before relying on them) and the
registries (`datasets.json`, `datasets_confirmation.json`, same directory); juniper-data's generator at the minting
version (the 0.17.1 wheel in `JuniperData`, equal to tag `v0.17.1`, the study's B.6; not the primary checkout, which is
`main`, later code still versioned 0.17.1), read, never changed; and line 195 of
`notes/JUNIPER_2026-10-04_JUNIPER-RECURRENCE_EQUITIES-CV-BLOWUP-INVESTIGATION.md`, which recorded AAPL's
`total_shares` coefficient of variation, 0.62, without a cause.

**Checks** (`util/ad-hoc/<creation date>_lmu_reeval_ld_checks.py`; outputs under
`reports/2026-12-03_lmu-skill-reevaluation/ld/`), per archived dataset:

| Check | What it tests | Pass |
| --- | --- | --- |
| LD1 | prices against fundamentals at every `split_ratio` != 0 date, each classified first as a split or a distribution (the archived caches record spin-offs as fractional splits: HON 2016-10-03 1.00533, 2018-10-01 1.011, 2018-10-29 1.032; MRK 2021-06-03 1.048; a share count is never scaled by a distribution's ratio, since price and share adjustment factors differ there), and at every row-to-row change of a fundamental by a factor of 1.2 or more (a 3-for-2 split is exactly 1.5) | no step that a corporate action explains |
| LD2 | zero, placeholder or forward-filled fundamentals, per ticker and date range | none, or each listed with its rows |
| LD3 | each dataset's meta against the registry: its `checksum` and its `data_quality`. At the minting version, 0.17.1, `data_quality` records share-count problems only and is null when there are none; there is no `actions_present` flag, and an absent `dividend` or `split_ratio` column is set to 0.0 without any record (0.17.1 `generator.py` lines 793 to 798). The record-rather-than-refuse guard (`generator.py` lines 879 to 890 on juniper-data `main`) came after 0.17.1, so an absent corporate action shows only against the actions known for each ticker from other evidence (LD1's share-count steps for splits; LD4's `close` against `adj_close` returns for dividends; both columns are split-adjusted). Round 2 read all 44 metas: every `data_quality` null, every `checksum` equal to the registry's | every meta present, its checksum equal to the registry's; every known split and dividend present in the action columns (dividends known from the cache's `close` / `adj_close` steps, splits from the SEC share-count steps LD1 reads) |
| LD4 | the target recomputed from the cache CSVs (the log next-day close ratio: a price return, since `close` is not dividend-adjusted), its alignment with the window end, the ex-dividend days; since a recomputation from the same cache checks the generator's arithmetic and not the vendor's prices, the close return also cross-checked against the cache's `adj_close` return (both are split-adjusted, so they may differ only on ex-dividend rows, beyond a tolerance stated with the check: the archive's one other difference, 1.0e-6 on NVDA 2015-06-17, sits in megacap5 and the pooled design, which a strict reading of LD's dataset rule would exclude) and OHLC consistency (high >= max(open, close), low <= min(open, close), positive prices and volume) | equal to rounding; the price-return choice stated |
| LD5 | the calendar: missing or duplicated sessions, the `dt` and `target_dt` distributions, holidays | every gap explained |
| LD6 | point-in-time: `days_since_report` >= 0, the 52-week columns' warm-up (rolling `min_periods=1`), constant columns (`cost_basis`) | no future information in any row |
| LD7 | levels that encode later corporate actions (a retroactively adjusted close, compared across the tickers of a pool) | listed, with the columns they reach |
| LD8 | the universe's construction: how the tickers were chosen, and with what hindsight | stated |

**Recomputations, rulings and issues.** For each defect, LD recomputes the study rows it touches without the defective
columns (or with them corrected), through the harness, after reproducing each cell's stored fold r2 bit for bit; first
C.3 mechanism 3 (is fold 2's |z| 823 column AAPL's step?) and the megacap5 raw-input volatility rows. Their effect on an A.6 outcome on
the return target is E0's explanatory share (Part 1.2); the anomalies they explain are reported beside it. LD then rules each dataset and column usable, corrected or excluded, by rules written into the LD note before any recomputation is read (a column is EXCLUDED where an LD1, LD2, LD3 or LD6 defect touches a train or eval block and no exact in-process correction exists, CORRECTED where one exists and passes its own check, USABLE otherwise; a dataset is EXCLUDED where LD3's checksum, LD4 or LD5 fails; LD7's and LD8's items cannot fail and go to S as caveats), opening gate G2
(Part 4.2). LD owns juniper-data#562, adding the full audit there as a comment and settling the mechanism-3 link; any
further defect becomes its own juniper-data issue, reported to the adjacent arc first (R4 owns juniper-data's feature
sets; Part 4.3).

**Deliverable.** `notes/JUNIPER_<date>_JUNIPER-RECURRENCE_LMU-EQUITIES-DATASET-AUDIT.md`: each check's result per
dataset, each defect with its issue, the recomputations, the rulings, and the study conclusions each defect touches
(at least C.3 mechanism 3, H3 and every raw-input row).

**Result review (HIGH; three lanes).** (1) an independent implementation of LD1 to LD6 from the archive alone, diffed
against the audit's; (2) attack every "no defect" verdict, defaulting to "not shown"; (3) re-run every recomputation
from the archive in a clean shell, checking the bit-exact reproduction first.

---

## 6. L1 -- Literature review

**Research questions.**

- RQ1. The LMU family and its descendants: what each trains and what it fixes; where Juniper's configuration (fixed
  memory, identity per-feature drive, closed-form readout at the last step) sits; whether that configuration has been
  evaluated against the trained LMU.
- RQ2. The numerics of Legendre (LegT, LMU) state matrices: conditioning, diagonalization, discretization choices (S4,
  arXiv 2111.00396, on conditioning such matrices for stable diagonalization; juniper-recurrence#248).
- RQ3. LMUs, state-space models and recurrent networks on financial time series: tasks, horizons, reported effect
  sizes.
- RQ4. The predictability of next-day single-stock returns of large capitalization stocks: achievable out-of-sample
  R2, standard targets (cross-sectional, risk-adjusted, multi-day), and what is expected to win.
- RQ5. Volatility forecasting: standard models and benchmarks, and machine-learning evidence against them.
- RQ6. Irregularly sampled time series: whether Δt-aware models show gains on daily market data with weekend and
  holiday gaps; and the finance literature's clock (French and Roll 1986: return variance accrues mainly while
  exchanges are open), which bears on J8.
- RQ7. Fixed-feature temporal models (reservoir computing, random features), Juniper's class, and their documented
  strengths and failure modes; for the readout, random-feature ridge return prediction (Kelly, Malamud and Zhou 2024)
  and Nagel's 2025 account of what it computes when features approach or outnumber training rows. In the study's fold 0
  (189 training windows: its A.2) the RFF readout's 256 requested features are capped at the fold's rows (`readouts.py`
  line 391, `d_out = min(n_features_out, n)`; the harness's prototype keeps the cap), so P equals T there and never
  exceeds it, while the linear readout at d 16 has 242 design columns (240 memory columns, `target_dt` and the bias)
  against 189 rows.
- RQ8. Approaches beyond sequence models: penalized linear models and tree ensembles on standard predictor sets (Gu,
  Kelly and Xiu 2020), linear baselines against complex forecasters (Zeng et al. 2023), time-series foundation models
  (Chronos, TimesFM) and forecasting-competition evidence (M6): results, settings and pitfalls.
- RQ9. How much published return predictability survives: out-of-sample and post-publication decay (McLean and Pontiff
  2016), multiple-testing thresholds (Harvey, Liu and Zhu 2016), and the defects common in machine-learning
  stock-prediction papers (look-ahead, survivorship, tuning on the test period, costs ignored): the screen each effect a
  source reports passes before it bears on E5 (graded per claim: the pre-registration's PR-5.2).

**Seed corpus (candidates, verified before citing).** All 14 PDFs in `papers/`, each with a disposition (in scope or
out, and why): the LMU paper and its annotated copy; Chilkuri and Eliasmith's parallel LMU (arXiv 2102.11417);
Lukoševičius and Jaeger on reservoir computing; the GRU-D, latent ODE, mTAN, SeFT and neural Hawkes papers; the
recurrent cascade-correlation and cascade-expressivity papers; the time-series introduction; Stanley and
Miikkulainen's NEAT; McGowan's iBrief on computerized high-frequency trading, the set's only finance document. Then
the LMU paper's references and citing work (HiPPO, arXiv 2008.07669, derives the LMU from first principles; the
state-space-model line descends from it).

**Search protocol.** Discovery engines: arXiv, Semantic Scholar (search and citation graph), the Hugging Face papers
index, general web search for publisher pages, and the finance and econometrics indexes (NBER, SSRN,
RePEc/EconPapers), with Crossref or OpenAlex for metadata. Backward and forward snowballing by Wohlin's procedure
(10.1145/2601248.2601268) from the LMU paper, the parallel-LMU paper and verified finance entry points, which are
roots for snowballing, not assumed conclusions, each re-verified under the claim discipline before it is cited: Welch
and Goyal and its 2022 update; Campbell and Thompson; Rapach, Strauss and Zhou; Gu, Kelly and Xiu; Kelly, Malamud and
Zhou; Nagel; McLean and Pontiff; Harvey, Liu and Zhu; Hansen and Lunde; Corsi; Patton; Clark and West; French and
Roll; Jegadeesh; Lehmann; the M6 competition; Zeng et al.; Chronos; TimesFM (their identifiers, as round 1's lane D-C
reported them, are listed in `reports/2026-12-03_lmu-skill-reevaluation/validation/design_round1_record.md`).

Eligibility is fixed before searching: the setting (asset class, horizon, universe, period), the evidence types
admitted, and a methodological screen (look-ahead, survivorship, tuning on the test period, costs ignored, the number
of trials) that each return or volatility effect a source reports passes before it bears on E5 (graded per claim: the
pre-registration's PR-5.2 and PR-0.7 (18)). Snowballing stops when two
consecutive rounds add no eligible source bearing on E5 or PES, each round complete or complete within its stated
keyword filters (the pre-registration's PR-5.6 and PR-0.7 (21)); line L1 runs one more budgeted part after its part 4
(about 4 hours: round 5's seeds and the kept records that can bear on E5 or PES first), and L5's pre-registration then
proceeds whatever the rule's state, with the coverage reported as a limit (the pre-registration's PR-5.6 and
PR-0.7 (22)). The evidence matrix has a setting-distance column, so no monthly or index-level result
reaches the daily single-stock setting unmarked. The log records each query, engine, date, hits screened and entries
kept (with each exclusion's reason) and PRISMA 2020 counts (10.1136/bmj.n71). No query carries the Overtoad's name,
email or project details.

**Claim discipline (the line's main hazard is a fabricated or misread source).**

- A source enters the bibliography only after it has been fetched raw: its bytes through curl or an API (arXiv,
  Crossref, the publisher), never through a tool that returns a model's answer about the page (WebFetch, a search
  engine's summary), which serves discovery only. The bytes' sha256 and a text extraction stay under `tmp/` (not
  committed); every claim carries a verbatim excerpt of at most 50 words with its section, table or page.
- A script resolves every arXiv id and DOI exactly through the arXiv and Crossref APIs and fails on any mismatch of
  title, first author or year (a title search's top hit is not enough: Crossref's for the PRISMA 2020 statement was a
  conference abstract), and fails when an excerpt does not occur, whitespace-normalized, in its source's extraction.
- A numeric claim (an R2, an accuracy, an NRMSE) carries its setting (data, horizon, metric); a claim with no
  verifiable excerpt is UNVERIFIED and cannot enter the synthesis. Surveys find primary sources; they are not the
  source of a primary result.
- Each entry is graded by evidence quality (peer-reviewed and replicated, peer-reviewed, preprint, documentation,
  blog) and, for each effect bearing on E5, by the methodological screen above.

**Deliverable.** `notes/JUNIPER_<date>_JUNIPER-RECURRENCE_LMU-AND-EQUITIES-FORECASTING-LITERATURE-REVIEW.md`: the
search log with its PRISMA counts (or a pointer to it under `reports/.../l1/`), an annotated bibliography, a synthesis
per RQ, an evidence matrix (method, task, horizon, metric, reported result, setting distance, locator, excerpt) and
the implications for L2, L4, L5 and S.

**Result review (MEDIUM-HIGH; two lanes).** (1) re-fetch raw, from the identifier alone and without the author's
stored text, every source behind a numeric claim or a claim that S or L5 relies on, and a random third of the rest,
and compare the excerpts; (2) attack coverage and selection: missing source classes, counter-evidence omitted,
conclusions resting on one paper.

---

## 7. L2 -- Best practices and gap analysis

**Question.** Which documented practices apply to this problem, and which did the study (and the model's defaults)
follow?

**Practice domains.**

| Domain | Scope |
| --- | --- |
| D1 Data and representation | stationarity, returns against levels, per-asset scaling, corporate actions and the consistency of prices with fundamentals across them, price against total return, look-ahead and point-in-time data, survivorship, the clock (trading against calendar time), the predictor set |
| D2 Targets | horizon, cross-sectional demeaning, risk adjustment, volatility proxies, the noise floor |
| D3 Validation design | walk-forward, purging and embargo, nested tuning, holdout discipline, temporal disjointness of confirmation data, expanding against rolling train windows |
| D4 Metrics and tests | out-of-sample R2 against the historical mean, tests for nested models, Diebold-Mariano with its lag choice, model confidence sets, loss functions robust to an imperfect volatility proxy (Patton 2011), economic metrics (contested as a verdict on return forecasts: Kelly, Malamud and Zhou 2024 against Nagel 2025) |
| D5 Multiple testing, selection and power | counting trials, data-snooping corrections, the probability of backtest overfitting, power and the minimum detectable effect, publication bias and the post-publication decay of published predictors |
| D6 Baselines | random walk, historical mean, autoregressions, standard volatility models, a linear model and a non-linear learner (gradient-boosted trees) on the same features, rolling means, forecast combination and shrinkage toward the prevailing mean |
| D7 LMU and state-space practice | theta against the data's time scales, d against theta omega, input normalization, encoders, training regime, discretization, stacking, initialization |
| D8 Reproducibility and reporting | pre-registration, environment capture, reporting of all trials |

**Method.** Each practice: a statement, its sources (L1 entries or documentation, under L1's claim discipline), its
evidence strength (textbook consensus, several independent groups, one author group, one study, opinion; round 1 named
the probability of backtest overfitting, and purging and embargo, as candidates for "one author group") and its
applicability here. Then the gap analysis against the study
(`notes/JUNIPER_2026-12-01_JUNIPER-RECURRENCE_LMU-EQUITIES-SKILL-STUDY.md`) and the model's defaults: FOLLOWED,
PARTIAL, NOT FOLLOWED or NOT APPLICABLE, with the section or code line as evidence, the consequence (could it change a
verdict, a number, or nothing?) and a recommended action with its owner.

A practice that could change a study verdict is recomputed. The study stored no per-row predictions and no per-date
losses (its records hold fold r2 and pooled summaries; the harness computes predictions in memory), so a recomputation
(a nested-model test such as Clark and West's, a model confidence set, the probability of backtest overfitting, an
economic metric) re-runs the harness on the archived datasets (Part 4.4), first reproducing the stored fold r2 of
every cell it touches bit for bit. It is a measurement, duplicated per Part 4.4.

**Deliverable.** `notes/JUNIPER_<date>_JUNIPER-RECURRENCE_LMU-EQUITIES-BEST-PRACTICES-GAP-ANALYSIS.md`. Its D4 rulings for L5 (the test for each comparison, nested or not, and the Newey-West lag set) are issued first, with their own lane of its result review, because L5's pre-registration waits for them (Part 4.2).

**Result review (MEDIUM, three lanes; the third at HIGH rigor).** (1) re-derive each gap verdict from the study note
and the code independently; (2) attack each practice's standing (established, or one group's preference?) and its
applicability to daily large-capitalization data; (3) re-run every recomputation from the archive in a clean shell,
check the bit-exact reproduction of the stored fold r2 first, and compare the recomputed statistic.

---

## 8. L3 -- Topology visualization

**Question.** Which visualizations make the model's topology and internal behavior inspectable, and which tools fit a
model whose memory is numpy, whose readouts are numpy or (optionally) torch, and whose topology `describe_topology()`
(`model.py` line 256) describes only coarsely?

**Survey criteria.** Fidelity (does the tool trace the real objects, or is it drawn by hand?), coverage, maintenance
(latest release and date, from the package index), dependency weight, headless output, and license. Coverage binds:
graph tracers (torchview, torchviz, torchinfo, TensorBoard's graph view) see only the optional torch MLP readout,
which no study grid used; Keras `plot_model` draws keras-lmu's LMU layer as one node (`expand_nested` expands only
nested models, Functional or Sequential, and the LMU is a layer); Netron opens the serializer's `.npz` (`model.py` lines 292 to 296) as arrays. Candidates,
not conclusions: those, Graphviz or Mermaid generated from the model's objects, nengo-gui (for K3 only), and
matplotlib for dynamics. Round 1 read the package index on 2026-12-03 (for L3 to re-read): netron 9.3.8 (2026-11-27),
torchview 0.2.7 (2025-04-22), torchviz 0.0.3 (2024-12-02), torchinfo 1.8.0 (2023-05-14), nengo-gui 0.6.0 (2025-05-29,
GPL), tensorboard 2.22.0 (2026-12-03), pydot 4.0.1, graphviz 0.21; license fields: keras-lmu "Proprietary", nengolib
"Free for non-commercial use".

**Prototype** (`util/ad-hoc/<creation date>_lmu_reeval_l3_topology_viz.py`; figures under `reports/.../l3/`):

| Figure | Shows |
| --- | --- |
| V1 | the architecture: F features, F parallel memories of order d, the concatenation, the side channel, the readout, built from an instrumented forward pass that records each array's shape, and checked against `describe_topology()` (`model.py` lines 256 to 281: three nodes and three edges, one of them the memory's recurrent self-edge, and a meta of `n_units` 0, `task_type`, `theta`, `d`, `time_unit`, `n_features` and the readout kind only) |
| V2 | the shifted Legendre basis of equation (3) (the paper's Figure 1, d = 12, shows only this basis, so matching it checks the plot), and the model's own impulse response from its discretized (A, B), decoded through equation (3) at several theta' and compared numerically with the ideal delay (shared with N6) |
| V3 | each mode's impulse response at the study's theta values, for gaps of 1 and 3 days |
| V4 | the eigenvalues of `A` and `\|exp(z)\|` per mode at the study's operating points (the dead-mode map), drawn from N7's table |
| V5 | memory trajectories over one real equities window, per feature |
| V6 | for linear readouts, the weights as a feature by Legendre-order heatmap; for RFF readouts (carried rows (a) to (c): `readouts.py` lines 335 to 407 fit the weights on min(256, n) random features, n being the fold's training windows (line 391), not on memory columns), the mean absolute gradient of the prediction with respect to each standardized memory column over the eval rows |
| V7 | for a linear readout, the equivalent finite impulse response over the window, per feature, drawn from L5's T3.2 fits |

**Deliverable.** `notes/JUNIPER_<date>_JUNIPER-RECURRENCE_LMU-TOPOLOGY-VISUALIZATION-SURVEY.md` (short), the script
and the figures. An explanatory page (an Artifact) is offered to the Overtoad, not published unasked.

**Result review (LOW; one lane).** Re-run the script; check V2 against the ideal delay and N6, and V7 against a direct
computation; check every tool claim (version, date, maintenance, license) against the package index.

---

## 9. L4 -- Comparison against known-good implementations

**Question.** Do the model's memory and model agree with known-good implementations, and how do its operational
choices differ from theirs?

**Candidate references** (availability, version and commit are verified and recorded before use; a candidate that
cannot be installed or located is dropped with the reason):

| Ref | Candidate | Role and constraints |
| --- | --- | --- |
| K0 | the paper's own code: branch `paper` of `abr/keras-lmu` (`16ff3d40`, 2020-05-22; the paper's footnote URL `github.com/abr/neurips2019` now resolves to `abr/keras-lmu`): `lmu/lmu.py`, `experiments/capacity.ipynb`, `experiments/mackey-glass.ipynb`; and the unmerged branch `fix-mackey-glass` (head `40df9279`, 2020-01-10, which only adds three trained `.hdf5` models; the notebook and `lmu.py` fix is its parent `9e28b7f6`, the same day) | the code of record for the paper's numbers, read, not run: it needs Keras 2, nengolib and nengo < 3, and the fix branch's `lmu.py` parses `... + self.bias if self.include_bias else 0` as `(... + bias) if include_bias else 0`, zeroing the pre-activation without a bias. It departs from the text where C4, C5 and T2.1 depend on it (Part 3.3) |
| K1 | keras-lmu 0.9.0 (PyPI, 2025-11-21; repository `abr/keras-lmu`, to which `nengo/keras-lmu` redirects) | `LMUCell`: equation (2), ZOH by `tf.linalg.expm` at a fixed unit step, the drive `m_t = Ā m_{t-1} + B̄ u_t`; `LMUFeedforward`, the parallel variant (FFT or raw convolution; `raw` truncates the impulse response at `truncate_ir = 1e-4` by default); `memory_d` = F with `kernel_initializer=None` reproduces the model's identity per-feature read-in. Built with `dtype="float64"` (Keras defaults to float32). Declared compatible with TensorFlow 2.8 to 2.19. License: the ABR Open License (non-commercial research or small entities; it covers patent rights): an installed comparator only |
| K2 | the HiPPO and S4 authors' code (`state-spaces/s4` at `e757cef5`, `src/models/hippo/hippo.py` `transition()`) | its `'lmu'` measure is equation (2) retyped (a transcription check only); its `'legt'` measure is HiPPO's own derivation and equals the LMU's under an exact transform, `A_legt = 1/2 S A S^-1`, `B_legt = 1/2 S B`, `S = diag((-1)^i / sqrt(2i+1))` (theta = 2 in its step units; round 1: d = 1 to 64 to 4e-16). Matrices only: its transition classes (`src/models/hippo/transition.py`) are float32 torch with bilinear but no ZOH (`AdaptiveTransition.zoh` raises `NotImplementedError`, lines 146 to 147), and `hippo.py` imports torch and einops |
| K3 | nengolib 0.5.2 (2019-09-10; requires nengo < 3.0; classifiers Python 2.7 and 3.4 to 3.6): `LegendreDelay` and `PadeDelay`. nengo core 4.1.0 has no Legendre delay, and its `LinearFilter` discretizes with a vendored copy of scipy's `cont2discrete`, which is K4 | expected to be dropped (no supported Python); if it installs in an old-Python virtual environment, `PadeDelay`'s realization (`_proper_delay`) is an independent second leg for N2 (`LegendreDelay` is equation (2) again, by the same author); otherwise its source is read |
| K4 | `scipy.signal.cont2discrete` (ZOH) and `scipy.linalg.expm` | a discretization reference independent of any LMU code; adequate over the study's range (round 1: <= 1.1e-12 for dt/theta <= 1 at d <= 64), losing relative accuracy only at dt/theta = 10, where N3's extended precision takes over |
| K5 | an implementation written from the paper alone, plus a short first-principles statement of the two drive conventions on variable gaps (the paper has none), by an agent that has read neither the model nor its docstrings | a tie-breaker when the others disagree, and with K4 the only reference at the real gaps |

**Environment.** K1 needs TensorFlow 2.19 or older (keras-lmu 0.9.0's declared range), whose wheels stop at Python
3.12 (TensorFlow 2.22.0, of 2026-11-30, has Python 3.14 wheels but lies outside that range): an isolated virtual
environment under the worktree's `tmp/` with Python 3.12, built with `uv` (Part 13, Q1), its `uv pip freeze` recorded
with uv's managed-Python and cache locations (outside `tmp/` unless redirected); K2 and, if attempted, K3 likewise; no
conda environment changes.

**Comparisons.**

| Id | What | Pass |
| --- | --- | --- |
| C1 | `A`, `B` against K2's `'legt'` through the exact transform in K2's row, K3's `PadeDelay` through its transfer function (if K3 installs), and K5, d = 1 to 64. K1's `_gen_AB`, K2's `'lmu'` and K3's `LegendreDelay` transcribe equation (2), so agreement with them is a transcription check only, which N1 already makes | equal to 1e-15 relative after the stated transform; matrices compared, not spectra (round 1: the same operator's eigenvalues differ by 9e-8 at d 16 when computed from the two bases) |
| C2 | Ā, B̄ at fixed steps against K1's discretization (float64) and K4 | within N3's gates (not a tolerance taken from the errors N3 measures) |
| C3 | memory trajectories on identical inputs (band-limited noise, steps, impulses, one real equities window per feature): at constant gaps against K1 (float64, `memory_d` = F, no input kernel, no hidden cell); at the real gaps against K4 and K5 only, since no K1, K2 or K3 path takes a per-step gap; each reference under both drive conventions (the model's, and equation (4)'s as the study harness's `alignment: current` implements it, `util/ad-hoc/2026-12-01_lmu_equities_harness.py` lines 26 to 29 and 435 to 440) | at constant gaps the model equals the equation-(4) trajectory shifted exactly one step; at the real gaps no shift aligns them (each sample is attached to a different gap; round 1 measured a relative difference of 1.0 on 1- and 3-day gaps), so each is compared with the reference of its own convention, and the difference between conventions is reported as the DC group delay (theta + 0.5 against theta - 0.5 steps) and as the change in the state at the readout |
| C4 | the paper's capacity task as K0's `capacity.ipynb` sets it up (theta = 1, dt = 1/T, 10 Hz white noise normalized to max abs 1, 2.5 T steps, delays `linspace(0, T, 5)`, the equation-(3) decoder untrained, MSE from step T onward on the test half), T in {100, 1000}, with K1 and with the model, under both drives, at the notebook's theta = T - 0.5 and at the aligned theta (T + 0.5 for equation (4)'s drive, T - 0.5 for the model's), at d = 100 (the paper's) and d <= 16 | first, as a calibration of the setup, K1 under equation (4)'s drive at theta = T - 0.5 reproduces Figure 3 within a stated factor (Part 3.3); then the drives are compared at aligned theta. The model's delay-0 error is O3's cost (round 1: 2e-2 at T 100 for any theta). At d 100 the model's eigen route cannot compute the memory (round 1: 39% to 73% normwise error): a J2 finding, not a comparison |
| C5 | the cost of the deliberate omissions (E2), as an ablation ladder on identical inputs (raw and scale-free) and identical folds: (0) the model; (1) the model under the harness's `alignment: current` (drive only); (2) (1) on a unit step with theta in steps (step convention only); (3) (2)'s memory block with its head trained by Adam on the same train-fold standardization and the same ridge objective, to a stated convergence tolerance (solver only: it must equal (2) within that tolerance); (3') the same head under the paper's training regime (Adam on unpenalized MSE, the best-validation checkpoint: regularization only, which on the study's data decides cv_r2, its D); then K1 configured as (3') (`memory_d` = F, `kernel_initializer=None`, no hidden cell, a linear head on standardized memory, float64), which must match (3')'s predictions within a stated tolerance (an identity check, not a rung); then the paper's components one at a time: (4) a trained input encoder (`memory_d` = F); (5) a tanh hidden cell reading the memory, with `input_to_hidden` (W_x, W_h, W_m); (6) `hidden_to_memory` (e_h); (7) `memory_to_memory` (e_m), which is the paper's LMU. Backpropagation through time is not a rung (every trained parameter upstream of the memory already trains through it), and a trainable theta is an extension beyond the paper (P9), reported apart; `LMUFeedforward`, labeled as what it is (no hidden-to-memory or memory-to-memory connection). Tasks: (i) Mackey-Glass forward prediction as T2.1 pins it, re-cast as windows because the model is many-to-one (`model.py` lines 167 to 168); (ii) one study development dataset under the study's folds (`build_folds`, as the harness calls it) | each rung's change measures one difference, conditional on the rungs below it (the order is fixed in the pre-registration and reported); rung (1) is O3's cost, credited as Part 11 says, rungs (2) and (3) E3's and the solver's, (3') the regularization regime's, (4) to (7) E2's, each trained under (3')'s regime. A CPU budget is stated before running (Part 4.8) |
| C6 | an operational table: what trains; input and state normalization; theta's units; initialization; optimizer and epochs; regularization; typical d and theta; drive timing; layers; readout timing | each cell cites the implementation's code or documentation |

**Deliverable.** `notes/JUNIPER_<date>_JUNIPER-RECURRENCE_LMU-KNOWN-GOOD-IMPLEMENTATION-COMPARISON.md`, scripts
`util/ad-hoc/<creation date>_lmu_reeval_l4_*.py`, outputs under `reports/.../l4/`.

**Result review (HIGH; three lanes).** (1) rebuild the environments from their records and re-run every comparison;
(2) attack each equivalence claim (tolerances, scaling and timing conventions, the version compared, whether the
reference was configured as its authors intend); (3) K5's independence: confirm its author had read neither the model
nor its docstrings.

---

## 10. L5 -- Performance on datasets with known outcomes

**Question.** Where the right answer is known, does the model reach it, and what is the smallest effect it detects
through the study's protocol? A pass or a fail on a large-effect benchmark (T1.1, T1.3, T1.4, tier 2) shows a property
of the model and bears on the equities null only through T1.2's floor: the null bears on E0 to E3 only for effects
above the fitted model's floor, and that floor is the measurement for E4 (set against the SESOI, Part 1.2) and, set against the shrunk oracle's, for E6.

**Pre-registration.** Before any run, `reports/2026-12-03_lmu-skill-reevaluation/l5/preregistration.md` fixes the
parameters this plan leaves to it and states, per benchmark: the dataset and its generator; the configurations, fixed
in advance or chosen on a named validation split, never on the benchmark's test data; the metric; the expected outcome
with its tolerance and its source (a derivation or a published table); the test, its alpha and its Newey-West lag rule
(several lags with the verdict at the most conservative, or a stationary block bootstrap: the study's J.1 B1 and I.3
item 9; for U2's verdicts, the routes the Phase-1 pre-registration's PR-1.3 fixes: its PR-0.7 (20)); the multiplicity control across the primary comparisons (Holm), with overlapping development datasets
analyzed jointly rather than tallied as k of 12 (the study's A.4: "D is far from 12 independent samples"); an
equivalence margin for every parity claim; each comparison's minimum detectable difference and a negative control
carried through the full pipeline (for example the target replaced by a stationary block bootstrap of itself within folds; a permutation across dates destroys the serial dependence the Newey-West correction exists for), whose pass rate is at most the test's size, not about it: a fitted model under the null scores below the train mean in expectation, so its pass rate falls well below nominal (round 1's probe: P(skill) 0.00 at R2 0; a design-review probe: 0.002 for a two-parameter fit), and the Newey-West machinery is calibrated separately on a mean-zero, dependence-preserving series (each configuration's centered, block-bootstrapped loss differential, its mean block length at least the loss differential's dependence length, h for an h-day overlapping target, so that the calibration series is not less dependent than the real one), whose rejection rate must lie within Monte Carlo error of nominal; Monte Carlo repetitions, seeds and a stopping rule (no level, repetition or configuration
added after a result is read, except as a logged deviation); the duplication rule for Monte Carlo and trained-network
numbers (Part 4.4); the decision rule that maps L5's outcomes to the two verdicts of E2, E3, E4, E6 and E7 (Part 1.2), including
what is inconclusive (the rules, margins and tests of E0, E1 and E5, whichever line delivers their evidence, and the rule that derives Part 1.2's SESOI are fixed earlier, in `reports/2026-12-03_lmu-skill-reevaluation/preregistration_phase1.md`, which passes its own review round (Part 4.5) and is pushed before any LD, L0 or L1 result is read, its sha256 a constant the LD, L0 and L1 scripts check and their outputs record; it also carries, from Q6, the use case by horizon table of metrics and thresholds, which the Overtoad ratified on 2026-12-04 (its v1.1), and fixes the horizon grid; L5's own file is written in Phase 2 (its v1.0: Part 14.11), with those results in hand, and records the SESOI values that rule yields, per use case and horizon); and a commitment to report every run, with a deviation log. It passes its own review round (Part
4.5), is pushed as a signed commit before the first L5 run, its sha256 recorded then (in the L5 note and as a constant the
L5 scripts check); every L5 output records it, and the scripts refuse to run when the file's sha256 differs from it.

**Tier 1 -- synthetic, with a closed-form or simulated answer.**

| Id | Benchmark | Known outcome | New against the study | Bears on |
| --- | --- | --- | --- | --- |
| T1.1 | delay reconstruction (the paper's capacity task, section 3.1) with a fitted linear readout, out of sample on fresh noise: N6's setup and C4's calibration, adding only the fitted readout | the analytic decoder's MSE derived from equation (3)'s transfer function for the input's spectrum (the paper reports this task only as Figure 3), under the model's drive (whose delay-0 error is O3's cost), at the (d, theta) gate G1 opens; the fitted readout's out-of-sample MSE within a pre-registered factor of the analytic one (in sample an unregularized fit cannot do worse, by construction) | the fitted readout against the analytic decoder; N6 and C4 measure the memory | E1 |
| T1.2 | a signal of known R2 injected into the study's returns, on its datasets and folds and on the pooled design. The pre-registration fixes the values of: levels from R2 0 to at least 0.2, extended until each configuration's power exceeds 0.9 (or the floor reported as above the top level); R2 scaled per ticker (each ticker's eval-row variance), the pooled value reported too; noise, the study's real returns (power conditional on the realized path, reported per dataset; the one-ticker datasets are all AAPL) plus a null arm whose returns are a stationary block bootstrap of themselves, for the size (with real returns as the noise every R2 = 0 repetition is the same run); signal structures, each with its autocorrelation stated: i.i.d. (the study's oracle, outside the memory's span), in the span (a random direction of the configuration's own memory columns, standardized over the whole series and drawn only over columns LD has not found defective -- in raw coordinates the direction is the market-cap column's, which carries juniper-data#562's steps --, lag-1 autocorrelation about 0.85 on AAPL), then a non-linear function of the same columns; an O3 arm (a signal on the window-end day's return, `previous` against `current` alignment) and raw against scale-free inputs; configurations (the study's carried rows, `returns_min` at linear ridge 1,000, the volatility control's readout); 200 repetitions per level (Monte Carlo SE at most 0.035), a probit in sqrt(R2) (the oracle's `dm_t` grows as sqrt(T R2)) giving the R2 at 50% and 80% power with a bootstrap interval. Cost: the memory does not depend on the target, so the harness's cached blocks make a repetition one readout fit per fold (0.014 to 0.16 s per cross-validation at one BLAS thread in lane D-B's probe). Lane D-B's estimate, of the order of 20 to 40 CPU hours, counted 12 datasets x 12 levels x 200 repetitions x 5 configurations x 2 signal structures plus the null arm (about 300,000 cross-validations, RFF on pools at about 0.6 s each); the non-linear structure, the O3 and representation arms and the pooled design add to it, so the pre-registration recomputes the budget before the first run | known: the fitted model's power is at most the shrunk oracle's (the study's `s06`; the full-scale oracle is no bound: a ridge-shrunk fit beat it in lane D-B's probe, 0.70 against 0.57 at R2 0.02); the null arm's rejection rate at most the criterion's nominal size (about 0.025 for one-sided t > 2) plus three Monte Carlo standard errors, a one-sided check (a fitted model is conservative under the null: round 1's probe rejected in none of its R2-0 repetitions); the oracle arm reproduces `reports/2026-12-01_lmu-equities-skill-study/validation/validation-laneB/s04_power.json` on its seed. Measured: the R2 at 50% and 80% power per configuration, universe size and signal structure, and the shrunk oracle's on the same configurations and datasets (E6's ratio). A design-review observation, not a finding (lane D-B's probe, which T1.2 re-derives): in the configuration's own memory span on AAPL 2015-2022 look-back 64, the two raw-input configurations probed, carried row (a) (RFF, ridge 1e5) and a linear readout at ridge 1e4 that is not a carried row, detected R2 0.02 and 0.05 0 times in 20 and 0.10 only 2 (row (a)) or 3 times in 20 (carried rows (c) and (d) were not probed on raw inputs), while `returns_min` inputs at linear ridge 1,000 and gcv detected R2 0.02 at 0.70 and 0.50 | the fitted model's power curve (the study measured the oracle's: its I.3 item 2) | E4, E6; E3 through its O3 and representation arms |
| T1.3 | GARCH(1,1) returns, the absolute return as target: parameters from QMLE fits to each study ticker's train partition plus a grid, Student-t innovations, at least 200 series per setting at the study's sizes and folds, the model and the oracle scored on the same series; input and readout cells enumerated with their expected outcomes | the optimal forecast's out-of-sample R2 against the fold train mean on the same series: a distribution, not a number (lane D-B: means 0.075 to 0.128 and sds 0.03 to 0.085 across plausible parameters; population values 0.07 to 0.21); the outcome is the ratio of the model's mean R2 to the oracle's over the same series, with a paired (series-resampling) bootstrap interval, and the paired difference beside it; never a mean of per-series ratios (a design-review probe found the oracle's own out-of-sample R2 below 0.01 in 0.3% to 4.5% of series, and at or below 0 in up to 0.7%). Negative control: signed returns with a linear readout, R2 at most 0 by symmetry | a volatility target with a known optimum; the study's control used real data | E2, E3 |
| T1.4 | the June Δt-proof evaluation (`notes/JUNIPER_2026-06-18_JUNIPER-RECURRENCE_EVALUATION-DESIGN.md` sections 2 and 3) on the pinned model, run from a copy of juniper-recurrence's `bench/` with `--results-dir` under `reports/2026-12-03_lmu-skill-reevaluation/l5/` (the default overwrites the committed `bench/results/` in the fenced checkout), bytecode writes off, the networked `equities_seq` row skipped, I2 through TestClient only, on June's datasets regenerated by the nearest recorded generators: juniper-data at tag `v0.7.0` for its sections 3 and 3.1 and `>=0.8.0` for 3.2 (the findings note's section 6 records `>=0.8.0` for 3.2 and only "before 0.7.1 from a source install" for 3.1; section 3's results, juniper-recurrence `d527ca36` of 2026-06-19T00:09Z, predate the `v0.7.0` tag's commit, 03:50Z, and its PyPI upload, 08:12Z, so no exact version is on record) in an isolated environment under `tmp/`, never the primary juniper-data checkout that JuniperCascor1 imports editable (`__editable__.juniper_data-0.14.0.pth`, now 0.17.1 with generators at 3.0.0, R4's to change, and outside Part 4.3's pin check); June recorded no dataset hash, so the regenerated datasets are matched to June's only by each dataset's `n_windows` and `theta` in `bench/results/*.json` at `d527ca36` and `c5b8527a`, before any comparison (a mismatch drops the row; a match is not proof of equality); the bench's `lmu_var_d32` rows on N3's reference memory or dropped (Gate G1) | June's recorded values (`notes/JUNIPER_2026-06-18_JUNIPER-RECURRENCE_EVALUATION-FINDINGS.md` section 3) within a tolerance stated before the run; the committed `bench/results/` is a later set (file dates: its JSON 2026-08-08, its REPORT.md 2026-11-19, which carries DP-3 rows June lacked), compared separately if at all; the ratified bands (OQ-14) alone cannot catch a regression (June passed the 25% Δt band at 57%) | a regression check of the pinned model | E1 (regression) |

**Tier 2 -- published benchmarks.**

| Id | Benchmark | Known outcome | New against the study | Bears on |
| --- | --- | --- | --- | --- |
| T2.1 | Mackey-Glass, time constant 17, 15 steps ahead, the forward task as K0's `fix-mackey-glass` branch generates it (Part 3.3; juniper-data's `mackey_glass` generator is a different series), accepted by its identity-baseline fingerprint; the same runs as L4's C5 (i). K1 in the paper's 4-layer configuration, mapped explicitly (four LMU layers of 49 tanh units, `memory_d` 1, `order` 4, `theta` 4, `hidden_to_memory`, `memory_to_memory` and `input_to_hidden` on, a bias, a linear output; keras-lmu's defaults switch those connections off) and trained by the notebook's protocol (64 training sequences of 5,000 steps, `validation_split` 0.5, batch 32, 500 epochs, Adam defaults, the best-validation checkpoint, data seed 0), and in the parallel-LMU paper's frozen-memory single layer (d 40, theta 50, 140 output units, an 80-unit dense layer), against the model's linear, RFF and MLP readouts (the MLP matched in trainable parameters), the model under both `alignment: previous` (as served: 16 steps past its last input) and `current` (E2 is read from `current`; their difference is O3's), at d 40 on N3's reference memory (Gate G1), configurations chosen on a validation split, at least three seeds each; every model scored on the same targets (each test sequence's steps from the model's window length on, K1's predictions at those steps), NRMSE over the flattened targets normalized by their root mean square | forward: NRMSE LSTM 0.0587, LMU 0.0487, hybrid 0.0447 and identity 1.624 (the fix branch's outputs; the parallel-LMU paper's Table 3 reports the first three as 0.059, 0.049 and 0.045, and its frozen-memory layer at 0.044); the zero predictor 1 by NRMSE's definition; the outcome is the paired K1-against-model difference, set against the seeds' spread, with as many seeds as a two-one-sided-tests power calculation needs for the pre-registered margin (three is the floor); reproduction tolerances stated before the run (the generator accepted when its identity NRMSE equals 1.62400 to five digits; K1's forward LMU within a stated factor of 0.0487, a single unseeded run of K0's code, not K1's). Recall (the `paper` branch's task): Table 2's LMU 0.054, LSTM 0.079, hybrid 0.050 and section 3.3's identity 1.623, reproduced with K1 only as a memory check that K1 runs as its authors intended | a known non-linear task; the study ran none | E2 (non-linear capacity at a high signal-to-noise ratio, not the equities null) |
| T2.2 | permuted sequential MNIST, labels regressed one-hot by the model's readouts; run only as ruled (Part 13, Q2), if T1 and T2.1 leave E2 undetermined by T2.1's pre-registered margin | linear readout: at most about the paper's feed-forward baseline, 92.65% (its Table 1: a linear map of all 784 pixels, while the memory is a linear compression of them); MLP readout: the parallel LMU's 98.49% (a frozen memory with trained dense layers; the parallel-LMU paper's Table 2) and the trained LMU's 97.15% (section 3.2) | as T2.1 | E2 |

**Tier 3 -- financial outcomes on the study's datasets, in process (after gate G2).**

| Id | Benchmark | Known outcome | New against the study | Bears on |
| --- | --- | --- | --- | --- |
| T3.1 | standard return predictors (the historical mean updated recursively through each eval date, which differs from the fold's fixed train mean, and per ticker on pools; AR(1) on own returns; short-term reversal; a linear model on returns) against the fold train mean, on the study's datasets and on the pooled design, with the test and lag rule L2 selects and each predictor's floor stated; each also with a fixed-length rolling train window on the same eval blocks (E7's share), and Cochran's Q across folds on the pre-registered predictor's HAC-estimated coefficients (E7's presence). The LMU's own recomputation under a nested-model test stays with L2, both tests reported (a nested-model test asks whether the population coefficients are non-zero, A.6 whether the fitted forecast beats the mean) | the sign and size the L1 sources report for the matching universe, horizon and metric (after RQ9's screen), or "none detectable" | non-LMU predictors on the study's folds; the study tested only the LMU | E5, E4, E6, E7 |
| T3.2 | volatility, a 2 x 2 on the same folds: heterogeneous-autoregressive averages of \|r\| (1, 5 and 22 days) built from days up to t (HAR full) and from days up to t - 1 (HAR lagged: day t removed from every average, as `previous` removes it from the memory), against the LMU with `previous` and `current` alignment at d 4, 8 and 16; GARCH(1,1) and the per-ticker mean (the study's I.3 item 8) as baselines; losses chosen under Patton's result on imperfect volatility proxies (L2, D4) | the standard models are strong baselines (L1, RQ5). O3's cost is HAR(full) minus HAR(lagged), compared with LMU(current) minus LMU(previous) (the study's prior: +0.010 to +0.030 cv_r2, its F.2), as a difference of differences with paired intervals. HAR without its 1-day term is not the `previous` analog: day t stays in its 5- and 22-day averages, so HAR(full) minus it measures the daily coefficient, not day t's information (a design-review probe on GARCH(1,1)-t(5) series at the study's size found it at -0.0024 to -0.0032 out-of-sample R2 while HAR(full) minus HAR(lagged) was +0.0034 to +0.0091: opposite signs). HAR(lagged) minus LMU(previous) is the basis's resolution at equal information: under `previous` the LMU's kernel is zero at lag 1 by construction, and under `current` the best HAR kernel in its span has a relative error of 0.36 at d 4 and 0.06 at d 16 (lane D-B) | HAR and GARCH; the study compared the LMU only with a rolling mean of \|r\| and a per-ticker mean | E3, E2 |
| T3.3 | short-term reversal: each ticker's lag-1 return autocorrelation, and the cross-sectional reversal on the pooled design and the five-ticker pools (a single ticker has no cross-section), each with its power, units and standard error stated in its own metric (five stocks give a mean daily rank IC a standard error of about 0.014 over about 1,265 dates) | the published sign; the published size comes from monthly or weekly decile portfolios over the whole market (Jegadeesh 1990; Lehmann 1990), so it is a setting-mismatched bound. Prior: a time-series reversal sign, IC negative in 45 of 60 development folds, never skill (the study's D, g10) | the cross-section and the per-ticker autocorrelation | E5, E4 |
| T3.4 | a model-agnostic ceiling on the study's folds and criterion, return target: arms that each change one thing against the LMU: (i) a ridge autoregression on the LMU's own inputs, with and without the window's last day (same information, linear, few parameters: E6, and O3); (ii) gradient-boosted trees on the LMU's own memory block (same representation, non-linear: E2); (iii) a linear model and gradient-boosted trees on a standard engineered own-ticker set built from days up to t - 1, as `previous` sees them (lagged returns 2 to 21, realized high-low range, volume change, distance to the 52-week high, day of week: E3's representation; with day t's return in it, the arm would also carry O3, whose credit Part 11 assigns by L0's grade); (iv) the same plus market and sector inputs built in process from the pooled design's other tickers on the same dates (equal-weighted 20-stock and pool returns, their lags 2 to 6: E3's information set); their day-t variants are read only against arm (i)'s with-last-day contrast; every hyperparameter tuned inside the training folds only, and each arm's floor stated | no published value for this setting (L1, RQ8); read relatively, arm by arm: an arm that beats the train mean where the LMU ties it credits the one explanation it changes, by its margin; if no arm does, the null is read by Part 1.2's rules (NOT MEASURABLE where an arm's floor is above the SESOI, and no evidence on E2, since parity on returns carries none), and E3 can lose only for the information arm (iv) covers (inputs outside it stay untested) | a model-agnostic ceiling; the study had none | E2, E3, E5, E6 |
| T3.5 | the reframed targets from the existing arrays: per-date cross-sectionally demeaned returns on the five-ticker pools and the pooled design; forward returns over Q6's horizon grid of days, weeks and months, shorter horizons first (the grid, which includes the 5- and 22-day horizons, is fixed in the Phase-1 pre-registration; summed daily targets, folds embargoed by the horizon), tested with Newey-West lags of at least the horizon or on non-overlapping samples (the overlap makes the loss differential MA(h - 1); at h 22 a design-review probe found the study's lag 7 rejecting a no-skill fit 4.5 times as often as lag 22, 0.018 against 0.004), each against a floor injected with the same overlap; the return's sign, scored by hit rate against the majority class with its own test, not by R2 | each against T1.2's detection floor at its own sample size, so that a null is read against what it could have detected | the study's I.3 item 3, measured | E5, E4 |

**The pooled design.** The study's 2015-2022 NPZs of megacap5, sector5 and its confirmation sets C1 and C2 (not L4's comparisons) pool into 20 distinct tickers, four
times a five-ticker pool's rows. How far the floor falls depends on the injected signal's cross-sectional structure, so T1.2 runs two arms there: an idiosyncratic signal (independent across tickers) and a common one (identical across tickers). The 20 tickers' daily returns have a mean pairwise correlation of 0.44 in 2015-2022 (0.60 within megacap5); with them as noise, a design-review probe found an oracle's per-date-summed detection rate at R2 0.002 rising from 0.32 (five tickers) to 0.89 (twenty) for an idiosyncratic signal and only from 0.12 to 0.19 for a common one. Each floor is compared with the SESOI of its own kind (cross-sectional or market-wide; Part 1.2). The pooled design's benchmark is the per-ticker fold train mean beside the pooled one (the study's I.3 item 8), its inputs are scale-free (raw levels differ across the 20 tickers by orders of magnitude), and its `dm_t` sums the loss differential per date, as the harness does. T1.2's pooled arms run in Phase 3; its arms on the study's datasets run in Phase 2, both after G2 (Part 4.2): once on the columns the study ran (that floor reads the study's null, defects included, and is read for E4 and E6 as the study ran, never for E3) and once on LD's ruled columns, the only run E3's share is read from. Assembled once LD has ruled on its columns (gate G2), it is the design that separates E4 from
E5 (Part 1.2): T1.2 measures its floor, and T3.1, T3.3 and T3.5 run on it.

**Method.** Q6 names continuous equities data with inconsistent sampling rates as the primary condition, so every
equities benchmark keeps the real trading calendar (weekend and holiday gaps) and none regularizes it; the model's Δt
handling (L0's J1 and J8, L1's RQ6) is central, not a side issue. In process only (Part 4.3), against the pins, on the
rehomed extraction (Part 4.4), through the study harness's building blocks for the study's datasets (bit-exact against the service: the study's B.1) and the model API
for synthetic data. Synthetic NPZs, if a path needs files, live under `tmp/` and pass the 3-D sequence contract that
`juniper_data_client.contract.validate_npz_contract` checks before use (a `dt` or `t` channel with `dt[:, 0] == 0`;
the six flat keys alone drop `dt`, and the model then falls back to a unit grid). Every headline number is duplicated
(Part 4.4). BLAS threads are capped, and heavy runs go one at a time, announced to the adjacent session, whose tests
and harness sweeps share the CPU.

**Deliverable.** The pre-registration; `notes/JUNIPER_<date>_JUNIPER-RECURRENCE_LMU-KNOWN-OUTCOME-BENCHMARKS.md`, with Part 11's factorial, which L5 runs in Phase 3;
scripts `util/ad-hoc/<creation date>_lmu_reeval_l5_*.py`; outputs under `reports/.../l5/`.

**Result review (HIGH; three lanes, after the pre-registration's own round).** (1) re-derive every known outcome (each
theoretical R2, each published number, from its source); (2) re-run and duplicate every headline number; (3) attack
the inference: does a pass or a fail actually discriminate between the explanations, or is it explained some other
way?

---

## 11. S -- Synthesis

**Method.** An explanation ledger: E0 to E7, each with its presence and explanatory-share verdicts (Part 1.2) and the
line documents' sections behind them. The pre-registered decision rules (Phase 1's for E0, E1 and E5; L5's for the rest) map the results to both; conflicting results
are reported, not averaged; each verdict is read against Part 1.2's stated default, names its reading, statistical
or economic, and, where it depends on a SESOI, is given per use case of Q6 (Part 13), in Q6's priority order:
human-supervised trading decisions, rigorously validated research claims, risk forecasts for equity positions, model
architecture and operation validation, model performance evaluation. Causes that act on the same cells are not credited one at a time from the study's baseline: once a readout standardizes a column, a memory error (E1) is magnified by that column's level-to-spread ratio, which raw levels make large (E3; AAPL's `total_shares` within a pre-split fold: train std about 1.7e6 against a level near 5e9, the study's C.3 mechanism 3), and among the columns that are not constant the largest ratio sits on `total_shares`, which juniper-data#562 corrupts (E0; `market_cap` magnifies a memory error about as the price columns do, a design-review probe). Where two or more corrections apply to a cell (data corrected or not, reference memory or eigen route, raw or scale-free inputs, `previous` or `current` alignment), they are crossed in a 2^k factorial on those cells (k <= 4, in process), which L5 runs in Phase 3 after gates G1 and G2, its factors, outcome, test and cell-selection rule fixed in the Phase-1 pre-registration and its numbers duplicated (Part 4.4); each share is the cause's main effect averaged over the other factors, and the interactions are reported as joint shares. O3 is credited to E1 if L0 grades it a DEFECT and to E3 otherwise, a DELIBERATE-OMISSION included (E1's row passes other omissions to E2), never to both. The readout's correction for L0's J6 (the intercept-only fit where GCV prefers it) is a one-change arm, not a factor, its result reported beside E1's share and not counted in it (the pre-registration's Part 9 and PR-0.7 (19); post hoc). Then the recommendations, ordered by Q6's use cases and, within one, by horizon, shortest first, each with its expected effect, cost and owner:

- code changes (issues, with the line that found them) and data changes (juniper-data issues from LD);
- the next study's design (target, data, protocol, criterion), following from E4 to E7, or from E4 and E5 jointly
  where they could not be separated (Part 1.2);
- architecture changes worth prototyping (for example the drive timing, a trained read-in, a hidden nonlinear state,
  stacking), following from E2 and E3, with the size of effect L4 and L5 measured;
- questions for the Overtoad, including any of Q6's thresholds still unratified and any the results suggest
  revisiting.

**Deliverable.** `notes/JUNIPER_<date>_JUNIPER-RECURRENCE_LMU-SKILL-STUDY-REEVALUATION-SYNTHESIS.md`. An Artifact page
summarizing it is offered (Part 13, Q4).

**Result review (MEDIUM; two lanes).** (1) traceability: every verdict re-derived from the cited sections; (2) the
conclusions attacked, granting the premises.

---

## 12. Risks

| Risk | Guard |
| --- | --- |
| A fabricated or misread citation in L1 or L2 | raw fetch-before-cite with sha256 and verbatim excerpts; a script that resolves every identifier exactly and finds every excerpt in its source; the UNVERIFIED mark; an independent raw re-fetch lane for every claim S or L5 relies on |
| Confirmation bias toward "returns are unpredictable" | the two pre-registrations (Phase 1's, which holds E5's rules, and L5's), each with its own review round; two verdicts per explanation, with the expected defaults stated in advance (Part 1.2); E0 to E3 tested before E5 is concluded; a conclusions lane in every result review |
| A data defect read as a property of the model | LD, and gate G2 on every measurement that relies on the study's columns (Part 4.2: L4's C3 and C5, T1.2 on the study's datasets, tier 3, the pooled design); N8's and L2's recomputations reproduce the study's cells as run, and LD's rulings state which of their numbers a defect touches |
| A numerics defect read as a property of the LMU | N3's and N4's gates fixed in advance; gate G1; N8 measures the study's affected cells |
| Heavy or unavailable reference dependencies (K1 needs Python 3.12 or older for TensorFlow 2.19; K3 has no supported Python) | isolated virtual environments under `tmp/` (Part 13, Q1); a K-candidate dropped with its reason rather than forced |
| Collision with the adjacent arc | the file fence, the no-stack rule and the runtime pin check (Part 4.3); findings sent to that session first |
| CPU contention with the adjacent arc's tests and its in-process harness sweeps | capped thread counts; heavy runs one at a time, announced to that session |
| Scope creep (eight lines, several sessions) | per-line acceptance criteria; T2.2 gated (Part 13, Q2); the cost stated in advance (Part 4.8); handoffs at phase boundaries |
| Audit framing inherited from the design record (`notes/JUNIPER_2026-06-14_JUNIPER-RECURRENCE_MODEL-DETAILED-DESIGN.md`, `notes/JUNIPER_2026-06-15_JUNIPER-RECURRENCE_WS4-MODEL-BUILD-PLAN.md`) | the independent-ledger lane (L0) and K5 (L4) |
| Third-party price data in git | the archive policy of `reports/2026-12-01_lmu-equities-skill-study/README.md`; scripts read the rehomed extraction, never copy raw data into `reports/` |
| Secrets or the Overtoad's identity reaching an external service through an agent | every agent brief forbids printing environment variables or credentials and forbids sending the Overtoad's email or any credential anywhere |

---

## 13. Open questions for the Overtoad (rulings and defaults)

The Overtoad ruled Q1 to Q3 on 2026-12-03 ("defaults approved, continue", in reply to a message listing their
defaults). Q4 and Q5 proceed on their defaults as written. Q6 was added by design review round 1 and Q7 by round 2;
the Overtoad ruled both on 2026-12-03, after v0.4 landed (juniper-ml#2758). The rulings are verbatim in the handoff that
carried them (juniper-ml#2759),
`prompts/thread-handoff_automated-prompts/HANDOFF_2026-12-03_lmu-skill-reevaluation-design-landed-phase1-preregistration-next.md`,
section "Owner rulings on Q6 and Q7".

| # | Question | Ruling, or default until ruled |
| --- | --- | --- |
| Q1 | May L4 build isolated virtual environments under `tmp/`, with an older Python and TensorFlow if K1 needs them? | RULED 2026-12-03: yes; no conda environment is touched |
| Q2 | Is permuted sequential MNIST (T2.2, hours of CPU) worth running? | RULED 2026-12-03: only if T1 and T2.1 leave E2 undetermined |
| Q3 | Defects found by L0 or L4 in juniper-recurrence: fix inside this arc, or file? | RULED 2026-12-03: file an issue; fix in a separate change after coordinating with the adjacent arc. Filed under it: juniper-recurrence#248 and juniper-data#562; LD's juniper-data defects follow the same rule |
| Q4 | Publish the synthesis (and L3's explainer) as private Artifact pages? | default stands: offer at the end |
| Q5 | May the synthesis recommend changing the study's skill criterion (its A.6)? | default stands: recommend only; the Overtoad rules |
| Q6 | What is the "required" skill of the Overtoad's prompt: which target, horizon, metric (statistical or economic) and threshold, for which use (a research claim, a risk forecast, a trading decision)? | RULED 2026-12-03: skill means meeting or exceeding a use-case-specific, fit-for-purpose threshold for specified datasets across horizons of single-digit days, weeks and months (higher priority to shorter ones), measured primarily on continuous equities data with inconsistent sampling rates, and maximizing accuracy above the threshold to the extent practicable. Use cases in decreasing priority: human-supervised trading decisions; rigorously validated research claims; risk forecasts for equity positions; model architecture and operation validation; model performance evaluation. The Phase-1 pre-registration proposes the concrete metric and threshold per use case and horizon for the Overtoad to ratify; each is fixed before any result is read against it (Parts 1.2, 10, 11). Ratified 2026-12-04T01:35:00Z; c and U2's Sharpe ratios changed at 07:21:04Z after a source check, and U1's metric and U2's and U3's thresholds amended at 2026-12-05T10:01:10Z (the pre-registration's v1.1, PR-1.3, and its log) |
| Q7 | May L5 build isolated virtual environments under `tmp/` on Q1's terms for the baselines JuniperCascor1 lacks (scikit-learn, LightGBM or XGBoost, arch, statsmodels, pandas: Part 4.4), and for T1.4's juniper-data at June's source (no version is on record: Part 10, T1.4)? | RULED 2026-12-03: juniper-recurrence gets its own conda environment, as juniper-harcot has, carrying scikit-learn, statsmodels, arch, LightGBM and any other required packages; temporary workarounds are allowed, in phases (Part 4.4: A, JuniperCascor1 bridged by isolated virtual environments under `tmp/` on Q1's terms; B, the spec in juniper-recurrence and the environment on the host; C, the move after a numerics parity check). T1.4's juniper-data at June's source keeps an isolated environment on Q1's terms |

---

## 14. Validation record

### 14.1 Design review round 1 (2026-12-03)

Four lanes reviewed v0.1 (frozen as `tmp/reeval-design-r1/plan_v0_1_frozen.md`, archived as
`reports/2026-12-03_lmu-skill-reevaluation/validation/frozen/plan_v0_1.md`, sha256
`a9efc7e58cd81f212dd00b132fa394ac6043a7436bbfffe9ebf62d1c27ca0fc4`), each blind to the others. The full record, one
row per finding with its verdict and where v0.2 changed, is
`reports/2026-12-03_lmu-skill-reevaluation/validation/design_round1_record.md`.

| Lane | Lens | Findings | BLOCKER | MAJOR | MINOR | NIT |
| --- | --- | --- | --- | --- | --- | --- |
| D-A | numerics and faithfulness: would L0's ledger and checks, and L4's comparisons, catch a wrong memory? What would slip through? (L0, L4) | 16 | 1 | 7 | 7 | 1 |
| D-B | statistics and experimental design: do L5's benchmarks discriminate between E1 to E5? Are the "known outcomes" known? Is the power design sound? (L5, S) | 21 | 4 | 11 | 5 | 1 |
| D-C | coverage and alternatives: is a line, a source class, a practice domain or a perspective missing? Can L1 and L2's claim discipline stop a fabricated citation? Is L3's survey sound? (L1, L2, L3, Part 1) | 17 | 1 | 6 | 8 | 2 |
| D-D | factual re-probe and feasibility: every path, line number, symbol, number and quoted claim in this document re-derived from source; collisions with the adjacent arc; cost (all; 152 statements: 121 confirmed, 29 wrong, 2 unverifiable) | 33 | 3 | 3 | 18 | 9 |
| All | | 87 | 9 | 27 | 38 | 13 |

D-B's summary line counts 12 MAJOR and 4 MINOR; its per-finding labels, used here, give 11 and 5. Every lane's verdict
was yes-with-fixes.

**Decision: all 87 findings accepted, none rejected**, and applied as one revision rather than as patches (a
mechanical dry run of three lanes' fixes left 14 not found and 2 overlapping).

**Re-derived by the orchestrator before acceptance**: DD-1, DD-2, DD-3; DD-4 with DA-1 (the probe re-run gave Part
3.3's figures; D-A's extended-precision figures remain D-A's until N3); DC-1 with DB-14 (a) (the generator's lines and
the archive scan; the mechanism-3 link is D-C's, for LD); DA-3 with DB-4 (both notebook branches and their printed
numbers); DC-13 (the parallel-LMU paper's Table 3 and its single-layer model). The record file gives each
re-derivation.

**Actions taken.** The Overtoad ruled Q1 to Q3 (Part 13). juniper-data#562 and juniper-recurrence#248 were filed under
Q3, and the adjacent R1-R5 session was given both numbers: R1 is to be re-checked against #248; R4 is to cite #562 and does not change those two
columns (that session's handoff of 2026-12-03); the fix for R5's issue, juniper-ml#2752, has not landed, and the no-stacks
hold stands.

**Rule slips** (none changed a tracked file): D-A's and D-B's imports regenerated gitignored bytecode
(`juniper_recurrence_model/__pycache__/data.cpython-314.pyc` in the primary juniper-recurrence checkout;
`util/ad-hoc/__pycache__/2026-12-01_lmu_equities_harness.cpython-314.pyc` in this worktree), hence
`PYTHONDONTWRITEBYTECODE=1` (Part 4.4); D-C ran two read-only git commands against the juniper-data checkout; D-D reported
none (the harness refused one compound command that would have read juniper-recurrence's `.git`). A third gitignored
file, `util/__pycache__/open_signed_pr.cpython-314.pyc` in this worktree (created 04:45:26Z), which D-B reported as not
its own, is unattributed: `util/push_signed_commit.py` imports `open_signed_pr` (its line 100), and D-D ran that tool's
`--help` (its statement 95).

### 14.2 Design review round 2 (2026-12-03)

Three lanes reviewed v0.2 (frozen as `tmp/reeval-design-r2/plan_v0_2_frozen.md`, archived as
`reports/2026-12-03_lmu-skill-reevaluation/validation/frozen/plan_v0_2.md`, sha256
`4dbcdc4d7364523f9b24fecebd0417b4f8d0f3478f1724599e0677cc96309268`), each blind to the others, aimed at what round 1's
corrections changed. The full record is `reports/2026-12-03_lmu-skill-reevaluation/validation/design_round2_record.md`.

| Lane | Lens | Findings | BLOCKER | MAJOR | MINOR | NIT |
| --- | --- | --- | --- | --- | --- | --- |
| R2-X | correction fidelity, amputation and internal consistency (80 of round 1's 87 findings verified as correctly addressed; 7 addressed defectively, none missing) | 14 | 0 | 3 | 5 | 6 |
| R2-Y | factual re-probe of every new or changed statement (212 statements: 181 confirmed, 23 wrong, 8 unverifiable) | 17 | 1 | 2 | 4 | 10 |
| R2-Z | technical soundness and executability of the rewritten designs | 29 | 1 | 11 | 15 | 2 |
| All | | 60 | 2 | 16 | 24 | 18 |

**Decision: all 60 findings accepted, none rejected.** Round 2's fixes were targeted, so they were applied mechanically
in lane order X, Y, Z (`util/ad-hoc/2026-12-03_lmu_reeval_apply_fixes.py`): 83 of 87 applied with no overlap; Y-16 and
Z-14 were skipped as already covered by X-4 and Y-5; Y-17 and Z-9 were merged by hand into the text X-8 and X-7 had
rewritten. The orchestrator then made ten editorial corrections (`tmp/reeval-design-r2/orchestrator_fixes.json`, O-1 to O-10): two table-pipe escapes in N3, Part 4.8's cost wording, R4's status in Parts 3.3 and 4.3, D-D's lens in Part 14.1 (X-14 (a)), the crossing-check script's path and the frozen copies' archive paths. The two BLOCKERs: Y-1 (LD3 described juniper-data's `main`, not the 0.17.1 wheel that minted the study's
datasets, which zero-fills absent action columns without a record) and Z-1 (a share verdict could read REFUTED from a
test with no power to see the cause; shares now take SUPPORTED, REFUTED or NOT MEASURABLE, REFUTED needing an
equivalence result).

**Re-derived by the orchestrator before acceptance**: Y-1 and Y-2 (the `v0.17.1` tag's `generator.py`: no
`actions_present`; `market_cap` at line 922, the zero fill at 925, `yf.download` at 1003, absent action columns set to
0.0 at lines 793 to 799); Y-3 (`readouts.py` line 391 caps the RFF width at the fold's rows); Z-29 (on the model's own
`rollout_batch` against a `scipy.linalg.expm` reference, the normwise memory error is 4e-9 at d 16, 3e-8 at d 17 and
1e-6 at d 20: `util/ad-hoc/2026-12-03_lmu_reeval_crossing_d_check.py`).

**Actions taken.** Z-29's figures were added to juniper-recurrence#248 as a comment, and the adjacent session was told
that R1's threshold fails from d 17, not d 24; it recorded the correction in the handoff that carries R1 to R4 to a fresh
session. Q7 was added (Part 13).

**Rule slips** (none changed a tracked file): R2-Y's first Python runs used `-I`, which ignores
`PYTHONDONTWRITEBYTECODE`, and wrote one cache file into its own output directory (removed; hence `-B` in Part 4.4);
R2-X ran with `-I -B` instead of the variable (no file written); R2-Z reported none.

### 14.3 Design review round 3 (2026-12-03)

Two lanes reviewed v0.3 (frozen as `tmp/reeval-design-r3/plan_v0_3_frozen.md`, archived as
`reports/2026-12-03_lmu-skill-reevaluation/validation/frozen/plan_v0_3.md`, sha256
`a98eb0c79e537f2a7b19fedbe5b15eca2856568ac574d9cf9649d4d50c240140`), each blind to the other, aimed at what round 2's
corrections changed (the diff from v0.2 to v0.3). The full record is
`reports/2026-12-03_lmu-skill-reevaluation/validation/design_round3_record.md`.

| Lane | Lens | Findings | BLOCKER | MAJOR | MINOR | NIT |
| --- | --- | --- | --- | --- | --- | --- |
| R3-F | fidelity, damage and consistency of the v0.2 to v0.3 diff and the records | 19 | 0 | 9 | 8 | 2 |
| R3-T | technical soundness and factual re-probe of the new and changed text (118 statements: 102 confirmed, 14 wrong, 2 unverifiable) | 17 | 0 | 10 | 3 | 4 |
| All | | 36 | 0 | 19 | 11 | 6 |

**Decision: all 36 findings accepted, none rejected.** Round 3's fixes were targeted, so they were applied mechanically
in lane order F, T (`util/ad-hoc/2026-12-03_lmu_reeval_apply_fixes.py`): 69 of 77 applied with no overlap; the other
eight, all lane T's, no longer found their text, which lane F had rewritten, and were merged into it by hand (two of
them, T-5b and T-1b, were already said there). Beyond them v0.4 changes only the status line, this Part and one markup
escape (the table pipes T-11b's text put in N3's row). Lane F's 10 record fixes were applied to the round-1 and round-2
records.

**Rule slips** (none changed a tracked file): R3-F reported none; R3-T ran one `python -I -c` call without `-B`, on
purpose, to show that `-I` disables `PYTHONDONTWRITEBYTECODE` (no file written).

After the round-3 editor, the orchestrator made six wording corrections the editor flagged in text it had not been
asked to change (`reports/2026-12-03_lmu-skill-reevaluation/validation/design-r3/orchestrator_fixes_r3.json`): LD3's
`adj_close` comparison shows dividends only, both columns being split-adjusted; Part 4.8 states N3's mpmath cost (T-11);
T1.4's juniper-data is "June's source", since no version is on record (Part 4.4, Q7); and J11 and Part 5's Risks cite
round 3's T-5 for the d 21 crossing on N(0, 1) drive, which Part 3.3 and N7 do not state.

Design review closes after round 3: 183 findings over three rounds (87, 60, 36), the last with no BLOCKER. The residual risk sits in the new statistical machinery, which each round reshaped; it is carried by the Phase-1 pre-registration's review round, which ratifies those rules before they bind (Part 10), and by every line's result review.

### 14.4 Owner rulings recorded after design review (v0.5, 2026-12-03)

v0.5 records the Overtoad's rulings on Q6 and Q7 (Part 13) and carries their consequences, without a design review
round of its own: the source of the smallest effect of interest and per-use-case verdicts (Parts 1.2, 1.3 and 11), the
horizon grid and the real trading calendar (Part 10), the use-case order (Part 11) and Q7's phases (Parts 4.2, 4.3 and
4.4). The Phase-1 pre-registration's review round, which ratifies Parts 1.2, 10 and 11 before they bind, reviews these
changes with it.

### 14.5 The Phase-1 pre-registration (v0.6, 2026-12-03)

`reports/2026-12-03_lmu-skill-reevaluation/preregistration_phase1.md` v1.0, sha256
`8f1612320afbaa089b0b53ef1fe1ab3e5683ddc86a1236b2d9f50483c57e44ba`, after review round 1 (three lanes, 86 findings,
`reports/2026-12-03_lmu-skill-reevaluation/validation/prereg_round1_record.md`) and a second look (two lanes, 32
findings, `reports/2026-12-03_lmu-skill-reevaluation/validation/prereg_round2_record.md`). It ratifies the decision
rules of Parts 1.2, 10 and 11 and governs where its PR-0.7 lists a departure from this plan's text (seventeen, among
them: E4's presence is judged against SESOI_u,h, not "the plausible effect size (L1)"; an A.6 change decides no share
by itself; U3's margin and floor come from its own bootstrap, T1.2 having no volatility arm). Among the rules it adds
where this plan said nothing: U1's SESOI is the cost break-even (c / (2 m_h))^2, and share contrasts on return targets
take theta+ = max(theta, 0), so variance removed below the train mean is never a share. Its ratification and deviation
log is
`reports/2026-12-03_lmu-skill-reevaluation/preregistration_phase1_log.md`. Its use case by horizon table (Q6) awaits
the Overtoad's ratification; nothing is read against it until then.

### 14.6 The Phase-1 pre-registration v1.1 (v0.7, 2026-12-07)

`reports/2026-12-03_lmu-skill-reevaluation/preregistration_phase1.md` v1.1, sha256 `705b5d9e6f39e8851c62e477bc611dd331ff22108c1301ffb6090b83b13bcf2d`, after a one-lane
fidelity review (`reports/2026-12-03_lmu-skill-reevaluation/validation/prereg_v1_1_record.md`), replaces v1.0 (sha256
`8f1612320afbaa089b0b53ef1fe1ab3e5683ddc86a1236b2d9f50483c57e44ba`, Part 14.5). It carries, in one version, the
Overtoad's rulings logged in `reports/2026-12-03_lmu-skill-reevaluation/preregistration_phase1_log.md`: PR-1.3's use
case by horizon table ratified (2026-12-04T01:35:00Z), so Part 14.5's "awaits the Overtoad's ratification" no longer
holds, with c = 5 bp per round trip and U2's annualized market Sharpe ratio 0.40 rising to 0.45 (Delta S^2 = 0.0425 a
year) after a source check (07:21:04Z), and the numbers they move; SESOI_U3 on the QLIKE ratio after the volatility
proxy's measured noise floor is removed; signed mappings and unmapped information ratios (PR-2.3); one-sided bounds in
E5's presence rule (PR-5.4); RQ9's screen graded per claim (PR-5.2); and L0's J6 as a one-change arm in L5's design,
with P4 reported both ways (its Part 9). The rulings of 2026-12-05T10:01:10Z add L1's eligibility items (a headline
widened only when chosen after the results were seen; an R2 computed exactly from reported losses; a pretrained
model's training data graded under S2; S2 per specification, S3 and S4 per source; an R2 against a zero forecast as
a lower bound only), five conventions (authors by ORCID or full name; reviews coded discovery only; the conditional
squared Sharpe ratio; U3's threshold, theta and q on the noise-corrected scale; the J6 arm reported beside E1's
share), U1's statistic demeaned by the later blocks' mean with each fold's last block left out of the score, v1.0's
statistic with its measured size and the ratio of their standard errors displayed beside, and U2 read at the forecast level with the method-level test beside. Each is labeled post
hoc where its PR-0.5 requires. It adds three departures from this plan, twenty in all (its PR-0.7 (18) to (20)):
RQ9's screen grades each effect, where Part 6 and Part 1.2's E5 row had a source pass it (both now say so); the J6
correction is a one-change arm, where Part 11 crosses the corrections that act on the same cells (Part 11 now says
so); and U2's verdicts take one route per horizon, where Part 10 asks L5 for a lag rule of several lags or a
bootstrap (Part 10 now says so). Its PR-0.7 (1) to (17) stay aligned by reference only, as Part 14.5 records (this
plan's body still holds the text they depart from); (18) to (20) are aligned in the body. The scripts that held v1.0's
sha256 hold v1.1's from the same pull request.

### 14.7 The Phase-1 pre-registration v1.2 (v0.8, 2026-12-10)

`reports/2026-12-03_lmu-skill-reevaluation/preregistration_phase1.md` v1.2, sha256 `0058f7707d827d9c2897017e100d0f00a71f18707eb19877bc15fc1926800fb7`, after a one-lane
fidelity review (`reports/2026-12-03_lmu-skill-reevaluation/validation/prereg_v1_2_record.md`), replaces v1.1 (sha256
`705b5d9e6f39e8851c62e477bc611dd331ff22108c1301ffb6090b83b13bcf2d`, Part 14.6), frozen as
`reports/2026-12-03_lmu-skill-reevaluation/validation/frozen/prereg_v1_1.md`. It carries the Overtoad's rulings of
2026-12-08T04:30:09Z logged in `reports/2026-12-03_lmu-skill-reevaluation/preregistration_phase1_log.md`, asked after
line L1's part 3 with the candidate texts whose words it carries
(`reports/2026-12-03_lmu-skill-reevaluation/validation/prereg-v1_2-rulings/RULINGS_NEEDED.txt`): before any PES value,
S2 graded over every specification a source's median is taken over (R1), a pretrained model re-trained or re-issued
inside the evaluation period read per forecast, with S1 grading how a specification's architecture and settings were chosen (R2),
an R2 against the historical mean computed from R2 values against a common benchmark (R3), the nearest-horizon
tie-break among a source's effects (R4), the median taken over mapped values (R5) and a sentiment lexicon graded as a
pretrained model (R6); line L1's part-3 regrades confirmed (an input shown available at forecast time only by its time
stamp and its estimation window, R7; individual stocks named without a stated ex-ante selection rule as survivors, R8; the median over a source's
registered hypotheses, R9), with reposted copies admitted and their provenance recorded (R10); before any E5 verdict,
a headline that is the best of the reported specifications widened unless shown fixed before its test (R11) and an
(O1) bound only on the rows of the counted effect (R12); and PR-5.6's stopping rule scoped to additions that bear on
E5 or PES, a round complete within its stated keyword filters counting toward it, with line L1's part 4 snowballing
under it before L5's pre-registration is written. Each is labeled post hoc where its
PR-0.5 requires; none moves a number. It adds one departure from this plan, twenty-one in all (its PR-0.7 (21)): the
stopping rule, where Part 6 had snowballing stop when two rounds add no eligible source (Part 6 now says so). Its
PR-0.7 (1) to (17) stay aligned by reference only, as Part 14.6 records; (18) to (21) are aligned in the body. Its
Part 9 also carries two items for L5's pre-registration, neither a ruling: which value an own-ticker median takes for
a cross-sectionally demeaned R2 (line L1's C3-16) and T1.1's read at each delay's sample center (line L4). The scripts
that held v1.1's sha256 hold v1.2's from the same pull request.

### 14.8 The Phase-1 pre-registration v1.3 (v0.9, 2026-12-11)

`reports/2026-12-03_lmu-skill-reevaluation/preregistration_phase1.md` v1.3, sha256 `05304d7e9b6e471806c21810c4016af0f034219266483d5d8620d4faf69c859b`, after a one-lane
fidelity review (`reports/2026-12-03_lmu-skill-reevaluation/validation/prereg_v1_3_record.md`), replaces v1.2 (sha256
`0058f7707d827d9c2897017e100d0f00a71f18707eb19877bc15fc1926800fb7`, Part 14.7), frozen as
`reports/2026-12-03_lmu-skill-reevaluation/validation/frozen/prereg_v1_2.md`. It carries the Overtoad's rulings of
2026-12-10T22:53:54Z logged in `reports/2026-12-03_lmu-skill-reevaluation/preregistration_phase1_log.md`, asked after
line L1's part 4 and its result review with the candidate texts whose words it carries
(`reports/2026-12-03_lmu-skill-reevaluation/validation/prereg-v1_3-rulings/RULINGS_NEEDED.txt`, its items Q1 to Q6 and
S1 to S10, with part 4's texts for S1 to S10 beside it in `proposed_prereg_note_part4.txt`): before any PES value, a
statistic over a cross-section that mixes individual stocks with portfolios, funds or indexes placed in the farthest
class any of its members would take (Q1) and a hit rate's p0 taken from the constant a no-skill model fitted to the
training data forecasts (Q2); line L1's part-4 review readings confirmed (a source's headline specification its
headline at every horizon it reports, with R4's same standing stated, Q3; R5 needing each specification's value only
for an even-count median of a statistic not mapped to itself, Q4; revised values and sample-wide filters under R7, Q5;
class 1's "all US stocks" the broad universe itself, Q6); the stopping rule's accounting (S1 to S10: a rule fixed
before the evaluation data an out-of-sample evaluation; a horizon never stated not shown within a factor 4; a future
price a return target; an intraday horizon in sessions; a record's round, a round's seeds and an addition's round;
assets not named not shown to bear; a record resolved in full text as a cataloged report assessed; a keyword-filtered
set's count of all its citers logged; S7's reading and two of the build's corrections carry no text, the ruling giving them none); and
line L1's next step, one more budgeted part, after which L5's pre-registration proceeds whatever the stopping rule's
state, with the coverage reported as a limit (it amends the ruling of 2026-12-08T04:30:09Z that L5's pre-registration
waits for the scoped snowballing, whose sequencing Part 14.7 records). Each is labeled post hoc where its PR-0.5
requires; none moves a number. It adds one departure from this plan, twenty-two in all (its PR-0.7 (22)): line L1's
next step, where Part 6 had snowballing stop when its stopping rule is met (Part 6 now says so). Its PR-0.7 (1) to
(17) stay aligned by reference only, as Part 14.6 records; (18) to (22) are aligned in the body. Its Part 9 is
unchanged. The scripts that held v1.2's sha256 hold v1.3's from the same pull request.

### 14.9 The Phase-1 pre-registration v1.4 (v0.10, 2026-12-12)

`reports/2026-12-03_lmu-skill-reevaluation/preregistration_phase1.md` v1.4, sha256 `03cfac6505d317ad080b85c3726694509e43f56f7d5bafd4e8f21ff0239414ed`, after a one-lane
fidelity review (`reports/2026-12-03_lmu-skill-reevaluation/validation/prereg_v1_4_record.md`), replaces v1.3 (sha256
`05304d7e9b6e471806c21810c4016af0f034219266483d5d8620d4faf69c859b`, Part 14.8), frozen as
`reports/2026-12-03_lmu-skill-reevaluation/validation/frozen/prereg_v1_3.md`. It carries the Overtoad's rulings of
2026-12-11T22:32:51Z logged in `reports/2026-12-03_lmu-skill-reevaluation/preregistration_phase1_log.md`, asked after
line L1's part 5 and its result review with the candidate texts whose words it carries
(`reports/2026-12-03_lmu-skill-reevaluation/validation/prereg-v1_4-rulings/RULINGS_NEEDED.txt`, its items R1 to R4 and
A1 to A5, not the pre-registration's rulings R1 to R12 of 2026-12-08T04:30:09Z): before any PES value, a ticker's own
past predicting its return own-ticker whatever the instrument, an index's own past market-wide as well (R1), and the
membership of the cross-section a predictor is computed from, however chosen, no estimate the input depends on (R2);
before any E5 verdict too, a hit rate not mapped where the source shows neither the training data's mean sign nor its
majority class unless the source demeaned the target (R3), and class 0's stocks a large-capitalization index's full
membership over time or the broad universe's large-capitalization segment, a chosen subset of them individual stocks of
any universe (R4); and the stopping rule's
accounting (A1, a keyword-filtered set's count of all its citers taken by a later metadata query, both times recorded
and the outside count an approximation; A2, a rule whose parameters the source does not state not shown fixed before
the evaluation data; A3 to A5 carry no text, the ruling giving them none). R1, R2 and R4 differ from line L1's part-5
result review's edits, so line L1's catalog is re-edited to the rulings under v1.4 (C5-1 with F5-14 and F5-5 undone, R4
applied where F5-2 kept class 0, and each ruling's text applied to like entries in every part). Each is labeled post hoc
where its PR-0.5 requires; none moves a number. It adds no departure from this plan (twenty-two in all, as Part 14.8
records). Its Part 9 is unchanged. The scripts that held v1.3's sha256 hold v1.4's from the same pull request.

### 14.10 The Phase-1 pre-registration v1.5 (v0.11, 2026-12-13)

`reports/2026-12-03_lmu-skill-reevaluation/preregistration_phase1.md` v1.5, sha256 `837bb5de74b4d6a62e00809aaa329cbabd8370cb85501483f16d86ebbc05b645`, after a one-lane
fidelity review (`reports/2026-12-03_lmu-skill-reevaluation/validation/prereg_v1_5_record.md`), replaces v1.4 (sha256
`03cfac6505d317ad080b85c3726694509e43f56f7d5bafd4e8f21ff0239414ed`, Part 14.9), frozen as
`reports/2026-12-03_lmu-skill-reevaluation/validation/frozen/prereg_v1_4.md`. It carries the Overtoad's rulings of
2026-12-12T04:26:35Z logged in `reports/2026-12-03_lmu-skill-reevaluation/preregistration_phase1_log.md`, asked after
line L1's catalog had been re-edited to the rulings of 2026-12-11T22:32:51Z and checked by one lane (landed
afterwards by juniper-ml#2949), with the candidate texts whose words it carries
(`reports/2026-12-03_lmu-skill-reevaluation/validation/prereg-v1_5-rulings/RULINGS_NEEDED.txt`, its items S1 to S4 and
S9, not the pre-registration's rulings S1 to S10 of 2026-12-10T22:53:54Z nor PR-5.2's grades S1 to S5), each
confirming the re-edit as applied: before any PES value, the sentences carrying the rulings of 2026-12-11T22:32:51Z
reaching every catalog entry they describe, whatever part of line L1 cataloged it (S1), a median over a source's
specifications entering every kind any of them belongs to (S2), an index's own past its own lagged returns or prices,
or signals computed from its own prices or volume, a realized variance or volatility used as a risk predictor not
(S3), and a statistic pooled over individual stocks and index funds, each member's own past its predictor, entering
own-ticker and market-wide (S4); before any E5 verdict, Fons et al.'s and Martin and Wagner's universes a
large-capitalization index's full membership over time, class 0 (S9). S2, S3 and S4 carry their candidate texts in its
PR-2.2; S1 and S9 carry no text, its earlier words already saying what each confirms. Line L1's catalog does not
change, the rulings having confirmed the re-edit as applied, and no count moves. Each is labeled post hoc where its
PR-0.5 requires; none moves a number. It adds no departure from this plan (twenty-two in all, as Part 14.8 records).
Its Part 9 widens the carry item C3-16 to a market-wide median holding an effect whose mapped R2 is that of the
cross-sectionally demeaned target, Feng et al.'s three mean cross-sectional rank ICs being market-wide by S4. The
scripts that held v1.4's sha256 hold v1.5's from the same pull request.

### 14.11 Line L5's pre-registration v1.0 (v0.12, 2026-12-31)

`reports/2026-12-03_lmu-skill-reevaluation/l5/preregistration.md` v1.0, sha256
`403fa815d67affb9e38749e834ba893d07551281f7636b8dd5cd490132446a97` (also in `preregistration.sha256` beside it), is the file
Part 10 asks for before the first L5 run. It is pushed as a signed commit and binds from that push; no run of line L5 exists.
It had the review round of Part 4.5: round 1 on its v0.4 (six lanes, 66 findings,
`reports/2026-12-03_lmu-skill-reevaluation/validation/l5_prereg_round1_record.md`) and a second look on its v0.5 (two
lanes, 20 findings, and one lane checking both,
`reports/2026-12-03_lmu-skill-reevaluation/validation/l5_prereg_round2_record.md`). It cites this plan as v0.11, the
version it was reviewed against.

- **Rulings.** It carries 65 rulings of the Overtoad's on line L5's questions: 22 of 2026-12-13 (L5D), 21 of 2026-12-14 and
  2026-12-19 (L5P), 18 of 2026-12-20 to 2026-12-29 (L5V), and the review round's four (L5R-Q1, L5R-Q2 and L5R-Q3 of 2026-12-30,
  and L5R-Q6 of 2026-12-31T10:49:48Z). Eight were made after a value of line L5's was computed and read, and are labeled post hoc; its L5-12.3 (l) names them. On L5R-Q6:
  candidate A, one Holm family over the units of the supported branch of E3's presence, the unadjusted verdict beside it.
- **Values.** It prints the values Part 10 has it record (the SESOI per use case and horizon among them), computed by a
  separate values lane before the review. They are in `values.json` beside it, with their code and its inputs; `SHA256SUMS` there
  (sha256 `3747ad5c2d39fdd76ea401b33c39cacb5b252f25cce4f6a891e0d7f4e6717d45`) lists every file.
- **Departures from this plan**, five, its L5-0.6: (1) heavy runs are not announced to the adjacent session, whose arc has closed;
  (2) gate G1's first condition is read as met although N2 did not pass, since no L5 run uses the decoder N2 failed on; (3) the timing
  probes run after the push; (4) K1 trains in float64 throughout, listed although the review round judged it no departure; (5) under
  its cap of CPU hours, blocks of T1.2 and T3.5 are cut in a fixed order. The Phase-1 pre-registration's twenty-two stand.
- **Gate G1** (Part 4.2) asks that this file has passed its review round and is pushed: met. Its other conditions are read as that
  file's Part 10 states them.
- **Log.** Deviations and later versions are logged in `preregistration_log.md` beside it.

The Phase-1 pre-registration stays at v1.5 and governs wherever both speak. This version changes no rule, gate or benchmark of
this plan: its Status line, one pointer in Part 10 and this Part are all that is new.

---

## Appendix A -- The Overtoad's prompt (verbatim, 2026-12-03)

```text
# LMU Recurrence Model Equities Skill Study Reevaluation

## Current Study Issue

The demonstrated skill in the LMU Recurrence Model Equities Skill Study, to date, has been missing and/or much lower than required.

## Reevaluation Approach

At this point, it seems reasonable to take a step back and evaluate our approach as well as considering similar and/or alternate perspectives on this problem space.

### Additional Lines of Inquiry and Validation

Let's continue work by pursuing the following lines of inquiry.

0. Implementation Audit Against Seminal Paper
    - `juniper-ml/papers/NeurIPS-2019-legendre-memory-units-continuous-time-representation-in-recurrent-neural-networks-Paper.pdf`
1. Full Literature Review of LMUs and Other Approaches to this Problem Space
2. Investigate and Identify Relevant, Documented Best Practices
3. Investigating LMU Model Topology Visualization Approaches and Toolsets
4. Architectural and Operational Comparisons Against Known-Good Implementations
5. Performance Comparisons and Result Audits Against Datasets with Known Outcomes

### Requirements and Constraints

#### Designs and Documentation

This overall work arc's approach itself should be designed and documented to an appropriate level.
Each sub-task's work arc should also be designed and documented at a level appropriate for the nature of that specific sub-task.

#### Evaluation and Validation

Adverserial evaluation by independent agents should be performed for each sub-task design at a level of rigor appropriate for that sub-tasks.

#### Working Directives

1. These sub-tasks outlined above can be pursued in any combination of serial completion, prioritized task order, dependent vs orthagonal tasks, and/or parallel investigation.
2. A concurrent session is currently performing tasks from on a work arc adjacent to this one. The conncurrent session is working from the most recent handoff document.
3. Merge approval granted for this work arc.

## Resources and Documentation

### Handoff Documents

The two most recent handoff documents for the LMU Equities Skill Studies Round 1 & Round 2:

- `juniper-ml/prompts/thread-handoff_automated-prompts/HANDOFF_2026-12-02_lmu-equities-skill-study-round1-corrections-and-landing.md`
- `juniper-ml/prompts/thread-handoff_automated-prompts/HANDOFF_2026-12-02_lmu-followups-r1-r5-r5-port-race-root-cause-uutils-mkdir-fix-next.md`

### Notes Documents

Current version of Experimental Design, Verification, and Results Dcument for the LMU Equities Skill Studies round 1 and round 2:

- `juniper-ml/notes/JUNIPER_2026-12-01_JUNIPER-RECURRENCE_LMU-EQUITIES-SKILL-STUDY.md`
```
