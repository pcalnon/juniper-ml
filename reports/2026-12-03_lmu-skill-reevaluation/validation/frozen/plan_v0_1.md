# juniper-recurrence: LMU Equities Skill Study -- Reevaluation Arc, Design and Plan

**Project**: juniper-ml (a reevaluation of juniper-recurrence's LMU regressor and of the approach taken by the 2026-12-01 skill study)
**Author**: Paul Calnon
**Created**: 2026-12-03 (UTC)
**Status**: DRAFT v0.1 -- the arc design and the six line designs, written before any of them ran. Under adversarial
review (Part 14). Nothing in Parts 5 to 11 has been executed.
**Predecessor**: `notes/JUNIPER_2026-12-01_JUNIPER-RECURRENCE_LMU-EQUITIES-SKILL-STUDY.md` (juniper-ml#2751, merged
2026-12-02), cited below as "the study"; its handoffs
`prompts/thread-handoff_automated-prompts/HANDOFF_2026-12-02_lmu-equities-skill-study-round1-corrections-and-landing.md`
and `prompts/thread-handoff_automated-prompts/HANDOFF_2026-12-02_lmu-followups-r1-r5-r5-port-race-root-cause-uutils-mkdir-fix-next.md`.
**Adjacent arc (running concurrently)**: the study's follow-ups R1 to R5, driven from the second handoff above
(session `89d7dff2`, worktree `.claude/worktrees/enchanted-jingling-mccarthy`, on R5 as of 2026-12-03 04:28Z). Part 4.3
fences it off.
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
- **The protocol detects a large effect**: the absolute next-day return (a volatility proxy) shows skill on 12 of 12
  development, 8 of 8 confirmation and 9 of 12 held-out datasets (its F.1, G.2, G.4), but the LMU is
  indistinguishable there from a rolling mean of |r| (its F.2), and a per-ticker mean alone passes the criterion on
  every development pool (its I.3 item 8).
- **Power is limited**: an oracle reaches 80% detection only at R2 of about 0.006 to 0.025 on one ticker and 0.0013 to
  0.006 on a five-ticker pool, and a fitted model needs more (its I.1, I.3 item 2).

### 1.2 What the study could not separate

The Overtoad's assessment (Appendix A): the demonstrated skill is missing, or much lower than required. The study's
measurements are consistent with five explanations, which are not mutually exclusive. Each line of inquiry (Part 4.1)
exists to move at least one of them from "consistent with" to "supported" or "refuted".

| # | Explanation | What would support it | What would refute it | Lines |
| --- | --- | --- | --- | --- |
| E1 | **Implementation defect**: the memory's mathematics, discretisation, numerics or drive timing are wrong | a clause of the paper the code gets wrong; a numeric disagreement with a known-good implementation beyond tolerance | every paper clause FAITHFUL or a documented EXTENSION; agreement within tolerance | L0, L4 |
| E2 | **Architectural capacity**: Juniper's deliberate departures from the paper's LMU (fixed memory, identity per-feature drive, no hidden nonlinear state, no backpropagation through time, a readout at one step) cost skill | a paper-faithful LMU trained end to end beats Juniper's model on a known task, or on the study's datasets, by more than noise | parity on known tasks and on the study's datasets | L4, L5 |
| E3 | **Representation**: raw price levels, their scale, the time units or the exclusion of the window's last observation hide what signal exists | a known-structure benchmark the model fails only because of the representation (for example a volatility benchmark whose strongest term is the excluded last day) | the same benchmark passed under the study's representation | L0, L2, L5 |
| E4 | **Evaluation power and protocol**: the criterion, the tests or the sample sizes cannot detect effects of the size the literature makes plausible | the minimal R2 the actual model detects through the actual protocol exceeds the plausible effect size; a best practice (for example a test for nested models) that changes a verdict | detection floor below the plausible effect size; no practice changes a verdict | L1, L2, L5 |
| E5 | **Target**: next-day single-stock returns of large capitalisation stocks are (near-)unpredictable at this horizon and universe size | the literature's out-of-sample R2 for this setting lies below the protocol's detection floor; the historical mean is the expected winner | published, replicated skill in this setting that the model fails to reach | L1, L5 |

### 1.3 Alternative perspectives this arc must keep open

The Overtoad asked to "take a step back ... considering similar and/or alternate perspectives on this problem space".
The study's own conclusions (its I.3) already point at four reframings, which this arc treats as hypotheses to
evaluate against the literature (L1, L2) and the benchmarks (L5), not as settled:

- change the task, not the knobs: cross-sectionally demeaned returns, longer horizons, larger universes (its I.3 item 3);
- study the LMU where signal exists, on volatility, against standard volatility models (its I.3 item 4);
- fix the representation at the source (its H.2 R4, now in the adjacent arc);
- the LMU as one model class among several: other approaches to the same problem space (state-space models, reservoir
  computing, irregular-sampling models, standard econometric baselines) are in scope for L1 and, as baselines, for L5.

---

## 2. Goals, non-goals and success

**Goals.**

- G1. Establish whether juniper-recurrence's LMU is the LMU of Voelker, Kajić and Eliasmith (2019), clause by clause,
  and classify every difference (L0).
- G2. Place the model and the study in the literature, and extract the documented best practices that apply (L1, L2).
- G3. Make the model's topology and internal behaviour inspectable (L3).
- G4. Compare the model with known-good implementations numerically and operationally (L4).
- G5. Measure the model on datasets whose outcome is known, so that its behaviour on equities can be read against a
  calibrated scale (L5).
- G6. Assign each of E1 to E5 a verdict with evidence, and recommend the next experiment and the next code changes (S).

**Non-goals.**

- No change to a published package inside this arc. A defect found here becomes an issue in its repository and, if it
  touches R1 to R4, a message to the adjacent arc first (Part 4.3). Fixes are separate reviewed changes.
- No new service sweep on equities. The adjacent arc owns the experiment interface until R5 lands; this arc's
  measurements run in process (Part 4.4).
- No re-run of the study. Its evidence (`reports/2026-12-01_lmu-equities-skill-study/`) is an input, read, not
  regenerated, except where a line needs a number recomputed under a different test (L2, L5).

**Success.** Every line delivers its document, validated by its rounds (Part 4.5); the synthesis (Part 11) gives each
of E1 to E5 a verdict of supported, refuted or undetermined with citations to the line documents; every defect found
has an issue; and the next study's design follows from the verdicts rather than from the knobs left unswept.

---

## 3. What is already known (do not redo)

### 3.1 The prior record this arc builds on

| Document | What it settles |
| --- | --- |
| `notes/JUNIPER_2026-06-14_JUNIPER-RECURRENCE_MODEL-DETAILED-DESIGN.md` | the model's design of record: the binding constraints C1 to C5 (its 0.5; C1 is "first-principles implementation"), what the model is NOT (its 1.3), the ZOH discretisation and the eigendecomposition (its 3.2, 3.3), what is learned and what is fixed (its 3.4) |
| `notes/JUNIPER_2026-06-05_JUNIPER-RECURRENCE_RECURSE-DELTA-T-HANDLING.md` | why the per-step gap is the discretisation step (Approach C) |
| `notes/JUNIPER_2026-06-18_JUNIPER-RECURRENCE_EVALUATION-DESIGN.md`, `notes/JUNIPER_2026-06-18_JUNIPER-RECURRENCE_EVALUATION-FINDINGS.md` | the Δt-proof evaluation on synthetic tracks with acceptance bands ratified 2026-06-18 (OQ-14); the first equities re-bench (its 3.2: the -50 catastrophe was an unregularised readout); the nonlinear-readout capacity instrument (its 3.3, 3.4) |
| `notes/JUNIPER_2026-06-20_JUNIPER-RECURRENCE_DP3-READOUT-SPECTRUM-DESIGN.md` | why the readouts are linear, RFF and MLP, and why exact kernel ridge was rejected |
| `notes/JUNIPER_2026-06-24_JUNIPER-RECURRENCE_FULL-AUDIT.md` | the repository audit of 2026-06-24 (code quality, tests, documentation), not an audit against the paper |
| `notes/JUNIPER_2026-10-04_JUNIPER-RECURRENCE_EQUITIES-CV-BLOWUP-INVESTIGATION.md` | the crossval blow-up on equities |
| the study, Parts C to I | the knob trends, the readout defects R1 and R2, the alignment prototype, the scale-free inputs, the positive control and its power |
| `util/ad-hoc/verify_delta_t_reference_code.py` | the reference numerics the model's docstring cites (`lmu_varstep.py` lines 26 to 31) |

### 3.2 First-read observations (this session's reading; inputs to L0, not findings)

Read on 2026-12-03 from juniper-recurrence `main` at `f8536a1f` (equal to `origin/main` at that time). L0 must
re-derive each before it is a finding.

- O1. `lmu_matrices` (`juniper-recurrence-model/juniper_recurrence_model/units/lmu_varstep.py` lines 52 to 75) builds
  `A` and `B` by the formula of the paper's equation (2).
- O2. `step_matrices` (lines 119 to 127) and `rollout_batch` (lines 220 to 233) discretise by zero-order hold through
  a one-time eigendecomposition of `A`. The docstring (lines 58 to 59) says the eigenvector matrix "becomes
  ill-conditioned for large d"; nothing measures how ill-conditioned at the study's `d` (2 to 64).
- O3. The drive at step `k` is `u[k-1]` (lines 161 and 232; the docstring's zero-order-hold convention, lines 132 to
  134). The paper's discrete update, equation (4), is `m_t = Ā m_{t-1} + B̄ u_t`. This is the study's "the memory read
  excludes the window's last observation" (its A.2, H2, R3).
- O4. There is no hidden state `h`, no encoders `e_x`, `e_h`, `e_m` and no kernels `W_x`, `W_h`, `W_m` (the paper's
  equations (6) and (7)); each feature drives its own memory through an identity read-in (lines 170 to 172) and only
  the readout is trained, in closed form. The design of record calls this deliberate (MODEL-DETAILED-DESIGN 3.4). The
  closest configuration in the paper is its LMU-0 (section 3.1: kernels and the `e_h`, `e_m` encoders disabled,
  `e_x = 1`, identity activation).
- O5. The module docstring (lines 22 to 24) says the read-in is trained; `rollout_batch`'s docstring (lines 170 to
  172) calls it an identity. One of them is wrong, or a trained read-in exists elsewhere.
- O6. A data-driven `theta` is the median per-window elapsed time (`model.py` lines 176 to 183). The paper sets theta
  per task (section 3.1: theta = T steps; section 3.3: theta = 4 steps).
- O7. The docstring's references (lines 30 to 31) name notes by their pre-2026-07-04 names.

---

## 4. Arc design

### 4.1 Lines of inquiry

The Overtoad's six lines, numbered as given (Appendix A), plus the synthesis that answers Part 1.2.

| Line | Question | Primary deliverable | Design depth (Parts 5 to 11) | Review rigor |
| --- | --- | --- | --- | --- |
| L0 | Is the code the paper's LMU, clause by clause? | an audit note, an executable check script, its outputs | full: a clause ledger and seven numeric checks | HIGH |
| L1 | What does the literature say about LMUs, their relatives and this problem space? | a literature review with an annotated bibliography and a search log | full: research questions, a search protocol, a claim discipline | MEDIUM-HIGH |
| L2 | Which documented best practices apply, and does the study follow them? | a best-practice catalogue and a gap analysis | medium: eight practice domains, a verdict scheme | MEDIUM |
| L3 | How can the model's topology and behaviour be visualised, with which tools? | a short survey and a prototype figure script | light: tool criteria and seven figures | LOW |
| L4 | Does the code agree with known-good implementations, numerically and operationally? | a comparison note, comparison scripts in an isolated environment, outputs | full: five candidate references, six comparisons | HIGH |
| L5 | Does the model reach known outcomes where the answer is known? | a pre-registration, a benchmark note, scripts, outputs | full: three tiers, pre-registered expectations | HIGH |
| S | Which of E1 to E5 hold, and what next? | a synthesis note | medium | MEDIUM |

The design depth follows the line's nature: L0, L4 and L5 make measurements whose errors would propagate into every
later decision, so their methods are specified to the check; L1 and L2 are desk research whose main hazard is a
fabricated or misread source, so their designs specify the claim discipline more than the content; L3 is exploratory
tooling with no inference riding on it.

### 4.2 Dependencies and phases

```text
Phase 0  design (this document) -> review round 1 -> corrections -> round 2 -> land, merge
Phase 1  L0 audit          L1 literature          L3 visualisation          (L4 environment build)
            |                  |
Phase 2  L4 comparisons    L2 practices + gaps    L5 tier 1 (after L0's N1 to N5 pass)
            |                  |                     |
Phase 3  L5 tiers 2 and 3 (after L4 C1 to C4, and L2's metric rulings)
Phase 4  S synthesis -> review -> land, merge
```

- L0, L1 and L3 have no inputs from other lines and start together.
- L2 shares L1's corpus; it may start with L1 but its catalogue cites L1's bibliography entries.
- L4 compares what L0's ledger lists; its isolated environment can be built during Phase 1.
- L5 tier 1 needs only the model and L0's checks of the memory (a benchmark on a wrong memory measures nothing); tiers
  2 and 3 read better after L4 has shown whether the memory agrees with a reference, and after L2 has ruled on the
  tests (for example Diebold-Mariano against a nested-model test).
- Each line lands in its own pull request (document, scripts, evidence) once its result review passes, and merges
  under the arc's approval. A line that finds a defect does not wait for the fix.

### 4.3 Coordination with the adjacent R1 to R5 arc

That arc (Part 0 header) changes the experiment interface (R5), the readouts (R1, R2), the model's input alignment and
the app schema (R3) and juniper-data's feature sets (R4). This arc:

- **edits no file that arc owns**: `util/experiment_stack.bash`, `util/experiments/run_suite.py`,
  `util/experiments/run_experiment.py`, `tests/test_experiment_stack_script.py`, `tests/test_run_suite.py`, any file
  under `juniper-recurrence/` or `juniper-data/`. It creates only new files: this note and the line notes under
  `notes/`, scripts named `util/ad-hoc/2026-12-03_lmu_reeval_*`, evidence under
  `reports/2026-12-03_lmu-skill-reevaluation/`, and handoffs;
- **starts no experiment stack and no suite** while R5 is open, and afterwards none in parallel;
- **audits a pinned source**: the model as published in juniper-recurrence-model 0.6.0 (the study's version; its B.6
  records that the source it ran equals tag `juniper-recurrence-model-v0.6.0` except one comment line), with each
  audited file's sha256 recorded, and the diff to `main` at the audit's start stated. R1 to R3 will move `main` during
  this arc; the audit reports against its pin and lists the later deltas at the end;
- **reports findings that bear on R1 to R4 to that session first** (by its ListAgents name, with the `[ref]` if the
  name is ambiguous), then records them here. Examples: L0's numerics bear on R1's threshold; L0's drive-timing check
  and L5's volatility benchmark bear on R3; L2's representation practices bear on R4.

### 4.4 Evidence, reproducibility and duplication

The study's discipline (its A.7 and Part B) carries over:

- every script lives in `util/ad-hoc/` with the file header `util/ad-hoc/README.md` requires, passes G5 (no
  `/home/pcalnon` literal), G-TMP (`util/tmp_path_literal_check.py`) and the CodeQL prescreen
  (`util/ad-hoc/2026-10-05_codeql_python_prescreen.py`);
- every run writes an environment record (`util/ad-hoc/2026-12-01_lmu_equities_environment.py` or its equivalent for
  an isolated environment) and the sha256 of every output;
- seeds are fixed and recorded; every headline number is computed twice by independent paths (two processes, two
  implementations, or the harness and the model API) and compared exactly or within a stated tolerance;
- in-process work uses `/opt/miniforge3/envs/JuniperCascor1/bin/python` (the study's interpreter); a reference
  implementation that needs other packages gets an isolated virtual environment under the worktree's `tmp/` and never
  changes a conda environment;
- **C1 is respected**: a reference implementation is a comparator in `util/ad-hoc/` scripts, never a dependency of
  juniper-recurrence;
- third-party price data is never committed; the study's archive policy applies (its README).

### 4.5 Validation protocol

The Overtoad's requirement (Appendix A): adversarial evaluation by independent agents of each sub-task design, at the
rigor its nature calls for. The standing SOP (several independent agents, each with a different lens, told to refute
rather than confirm and to re-derive from the source rather than re-read the document) applies to designs and results.

**Design review (this document).** Round 1 runs four lanes at once, each blind to the others:

| Lane | Lens | Covers |
| --- | --- | --- |
| D-A | numerics and faithfulness: would L0's ledger and checks, and L4's comparisons, catch a wrong memory? What would slip through? | L0, L4 |
| D-B | statistics and experimental design: do L5's benchmarks discriminate between E1 to E5? Are the "known outcomes" known? Is the power design sound? | L5, S |
| D-C | coverage and alternatives: is a line, a source class, a practice domain or a perspective missing? Can L1 and L2's claim discipline stop a fabricated citation? Is L3's survey sound? | L1, L2, L3, Part 1 |
| D-D | factual re-probe and feasibility: every path, line number, symbol, number and quoted claim in this document re-derived from source; collisions with the adjacent arc; cost | all |

High-rigor lines (L0, L4, L5) are covered by two lanes; medium (L1, L2) by two; low (L3) by one plus the re-probe.
Round 2 runs on the corrected document, aimed at what round 1's corrections changed (round 2 of earlier arcs found
defects introduced by round 1's fixes). Each lane writes `findings.txt` and `fixes.json` to the worktree's
`tmp/reeval-design-r<N>-<lane>/`; its final message is the record and is logged before anything else.

**Result review (each line).** Each line's deliverable gets its own round before it lands; the lanes are named in its
part. A line's validation record is a part of its own document, in the form of the study's Part J: finding, verdict,
what changed.

### 4.6 Landing

- Never `git commit` (YubiKey signing hangs headless): `util/open_signed_pr.py` opens the branch, signed commit and
  pull request; `util/push_signed_commit.py --expected-head <sha>` adds commits.
- Merge with `python3 -u util/safe_merge.py --pr N --repo pcalnon/juniper-ml --merge-method squash --execute`, reading
  its `MERGED` line.
- Before every push: the CodeQL prescreen on every `.py` the pull request adds, G-TMP, `pre-commit` on the files, and
  the doc-link check with `--exclude tmp`.

### 4.7 Handoff points

The arc spans several sessions. Hand off at each phase boundary (Part 4.2), at the 15-tool-call or 5-edited-file marks
when a phase is mid-flight and the thread is losing sharpness, and whenever the context nears the compaction threshold.
Each handoff is archived under `prompts/thread-handoff_automated-prompts/` and lands with the next pull request.

---

## 5. L0 -- Implementation audit against the seminal paper

**Question.** Does juniper-recurrence's LMU implement the LMU of Voelker, Kajić and Eliasmith (2019, NeurIPS;
`papers/NeurIPS-2019-legendre-memory-units-continuous-time-representation-in-recurrent-neural-networks-Paper.pdf`),
and where it differs, is the difference faithful, a documented extension, a deliberate omission, an undocumented
deviation or a defect, and could it suppress skill on equities?

**Sources.** The paper; the Overtoad's annotated copy
(`papers/NeurIPS-2019-legendre-memory-units-continuous-time-representation-in-recurrent-neural-networks-Paper_annotated.pdf`:
its annotations are read and each is either addressed by a ledger row or recorded as out of scope); the design record
(Part 3.1); the pinned code (Part 4.3): `units/lmu_varstep.py`, `model.py`, `readouts.py`, `_readout_mlp.py`,
`data.py`, and, where they shape what the model sees, the app's `_folds.py` and `routers/crossval.py`.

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
| P10 | initialisation (section 3) |
| P11 | training by backpropagation through time |
| P12 | the choice of d and theta per task (sections 3.1 to 3.3) |
| P13 | section 4's characteristics (linear-nonlinear processing; the d against n trade-off; the perturbation result) |
| P14 | stacking layers (section 3.3) |

Juniper's own items: J1 the variable-step ZOH (Approach C); J2 the eigendecomposition's numerics; J3 one memory per
feature with shared `A`, `B`, theta; J4 the readout at the last valid step (`_readout_index`); J5 the `target_dt` side
channel and bias; J6 the readouts; J7 the theta default and its units; J8 the time units (calendar days, weekend gaps);
J9 the input scale entering the memory (raw levels); J10 the zero initial state, `dt[0]` and the zero-gap padding.

Each row carries: the paper's locator (equation or section), the code's locator (file and line at the pin), the
verdict (FAITHFUL, EXTENSION, DELIBERATE-OMISSION, UNDOCUMENTED-DEVIATION, DEFECT, DOC-DEFECT), the design-record
citation that makes an omission deliberate, the evidence (a check below, or a quoted line), and a skill-relevance
grade (HIGH, MEDIUM, LOW, NONE) with its reasoning and, where the study already measured it, the study's section.

**Method 2 -- numeric checks** (`util/ad-hoc/2026-12-03_lmu_reeval_l0_checks.py`; outputs under
`reports/2026-12-03_lmu-skill-reevaluation/l0/`). The check code that states the paper's mathematics is written from
the paper, not copied from the model.

| Check | What it tests | Pass |
| --- | --- | --- |
| N1 | `A`, `B` against equation (2) written independently, d = 1 to 64 | exact equality |
| N2 | the transfer function of (A, B) with the decoder of equation (3) at theta' = theta, against the [d-1/d] Padé approximant of exp(-theta s) derived independently (tests P2 and P3 together) | coefficients equal to rounding |
| N3 | `step_matrices` against `scipy.linalg.expm` of the augmented system, d in {1, 2, 4, 8, 16, 32, 64}, dt/theta from 1e-4 to 10; the condition number of the eigenvector matrix | the error and the conditioning tabulated; any element error above 1e-10 at the study's (d, dt/theta) is a finding |
| N4 | `rollout` against `rollout_batch` against step-by-step `expm` on random variable-gap sequences | trajectories within the N3 tolerance |
| N5 | the drive's timing: a unit impulse at the window's last step, then at the step before | memory at the readout zero for the first and non-zero for the second proves O3 |
| N6 | delay reconstruction by equation (3) on band-limited white noise, sweeping theta omega / d | reconstruction error falls with d at fixed theta omega; agrees with the docstring's reference figures (`lmu_varstep.py` lines 26 to 29) |
| N7 | the study's operating point: the distribution of `dt` in the study's datasets, the theta defaults per look-back, `z = lambda dt / theta` per mode, and the modes whose `exp(z)` underflows or whose column is numerically constant | a table per (d, theta, look-back) used by the study; links to the study's C.3 mechanism 1 and R1 |

**Deliverable.** `notes/JUNIPER_<date>_JUNIPER-RECURRENCE_LMU-IMPLEMENTATION-AUDIT-VS-VOELKER-2019.md`: the ledger,
the checks' results, the annotations' disposition, a list of defects (each with an issue), and a skill-relevance
ranking of every non-FAITHFUL row.

**Acceptance.** Every P and J row has both locators and a verdict; every numeric statement cites a check output; every
DEFECT has an issue number; nothing in the ledger rests on the observations of Part 3.2 without a re-derivation.

**Result review (HIGH; three lanes).** (1) an independent ledger: an agent given only the paper and the pinned code,
not the audit, writes its own verdicts, and the two ledgers are diffed; (2) re-probe every locator and re-run N1 to N7
from a clean shell; (3) attack every verdict class and skill-relevance grade, defaulting to "not shown".

**Risks.** The audit inherits the design record's framing (a deliberate omission is still a capacity question, which
L4 and L5 measure); the eigendecomposition may be fine at the defaults and fail elsewhere, so N3 sweeps beyond the
study's operating point.

---

## 6. L1 -- Literature review

**Research questions.**

- RQ1. The LMU family and its descendants: what each trains and what it fixes; where Juniper's configuration (fixed
  memory, identity per-feature drive, closed-form readout at the last step) sits; whether that configuration has been
  evaluated against the trained LMU.
- RQ2. The numerics of Legendre (LegT, LMU) state matrices: conditioning, diagonalisation, discretisation choices.
- RQ3. LMUs, state-space models and recurrent networks on financial time series: tasks, horizons, reported effect sizes.
- RQ4. The predictability of next-day single-stock returns of large capitalisation stocks: achievable out-of-sample
  R2, standard targets (cross-sectional, risk-adjusted, multi-day), and what is expected to win.
- RQ5. Volatility forecasting: standard models and benchmarks, and machine-learning evidence against them.
- RQ6. Irregularly sampled time series: whether Δt-aware models show gains on daily market data with weekend and
  holiday gaps.
- RQ7. Fixed-feature temporal models (reservoir computing, random features) as the class Juniper's design belongs to,
  and their documented strengths and failure modes.

**Seed corpus (candidates; every one is verified by fetching before it is cited).** The Overtoad's `papers/` set (the
LMU paper and its annotated copy; Chilkuri and Eliasmith's parallel LMU, arXiv 2102.11417; Lukoševičius and Jaeger on
reservoir computing; the GRU-D, latent ODE, mTAN, SeFT and neural Hawkes papers; the recurrent cascade-correlation and
cascade-expressivity papers; the time-series introduction); the LMU paper's references; work citing it (HiPPO and the
state-space-model line descend from it). Empirical finance and forecasting sources are found by the search, not
assumed.

**Search protocol.** Engines: arXiv, Semantic Scholar (search and citation graph), the Hugging Face papers index, and
general web search for publisher pages. Backward and forward snowballing from the LMU paper and the parallel-LMU paper.
A search log records each query, engine, date, hits screened and entries kept, with the reason for each exclusion. No
query carries the Overtoad's name, email or project details.

**Claim discipline (the line's main hazard is a fabricated or misread source).**

- A source enters the bibliography only after it has been fetched; the entry records its locator (arXiv id or DOI) and
  the section, table or page each claim comes from.
- A numeric claim (an R2, an accuracy, an NRMSE) is quoted with its table or page and its setting (data, horizon,
  metric); a number that cannot be located in a fetched source is marked UNVERIFIED and kept out of the synthesis.
- Surveys are used for finding primary sources, not as the source of a primary result.
- Each entry is graded by evidence quality (peer-reviewed and replicated, peer-reviewed, preprint, documentation, blog).

**Deliverable.** `notes/JUNIPER_<date>_JUNIPER-RECURRENCE_LMU-AND-EQUITIES-FORECASTING-LITERATURE-REVIEW.md`: the
search log (or a pointer to it under `reports/.../l1/`), an annotated bibliography, a synthesis per RQ, an evidence
matrix (method, task, horizon, metric, reported result, locator) and the implications for L2, L4, L5 and S.

**Result review (MEDIUM-HIGH; two lanes).** (1) re-fetch every source carrying a numeric claim and a random third of
the rest, and check each claim against the page; (2) attack coverage and selection: missing source classes,
counter-evidence omitted, conclusions resting on one paper.

---

## 7. L2 -- Best practices and gap analysis

**Question.** Which documented practices apply to this problem, and which did the study (and the model's defaults)
follow?

**Practice domains.**

| Domain | Scope |
| --- | --- |
| D1 Data and representation | stationarity, returns against levels, per-asset scaling, corporate actions, look-ahead and point-in-time data, survivorship |
| D2 Targets | horizon, cross-sectional demeaning, risk adjustment, volatility proxies, the noise floor |
| D3 Validation design | walk-forward, purging and embargo, nested tuning, holdout discipline, temporal disjointness of confirmation data |
| D4 Metrics and tests | out-of-sample R2 against the historical mean, tests for nested models, Diebold-Mariano with its lag choice, model confidence sets, economic metrics |
| D5 Multiple testing and selection | counting trials, data-snooping corrections, the probability of backtest overfitting |
| D6 Baselines | random walk, historical mean, autoregressions, standard volatility models, a linear model on the same features, rolling means |
| D7 LMU and state-space practice | theta against the data's time scales, d against theta omega, input normalisation, encoders, training regime, discretisation, stacking, initialisation |
| D8 Reproducibility and reporting | pre-registration, environment capture, reporting of all trials |

**Method.** Each practice: a statement, its sources (L1 entries or documentation, fetched), the strength of the
evidence (textbook consensus, several studies, one study, opinion) and its applicability here. Then the gap analysis
against the study (`notes/JUNIPER_2026-12-01_JUNIPER-RECURRENCE_LMU-EQUITIES-SKILL-STUDY.md`) and the model's defaults:
FOLLOWED, PARTIAL, NOT FOLLOWED or NOT APPLICABLE, with the note's section or the code's line as evidence, the
consequence for the study's conclusions (does it change a verdict, a number, or nothing?), and a recommended action
with the line or arc that owns it. A practice that would change a study verdict is recomputed from the study's
evidence where the evidence allows (for example a nested-model test on the stored predictions), and that recomputation
is a measurement, duplicated per Part 4.4.

**Deliverable.** `notes/JUNIPER_<date>_JUNIPER-RECURRENCE_LMU-EQUITIES-BEST-PRACTICES-GAP-ANALYSIS.md`.

**Result review (MEDIUM; two lanes).** (1) re-derive each gap verdict from the study note and the code independently;
(2) attack each practice's standing (established, or one author's preference?) and its applicability to daily
large-capitalisation data.

---

## 8. L3 -- Topology visualisation

**Question.** Which visualisations make the model's topology and internal behaviour inspectable, and which tools fit a
model whose memory is numpy, whose readouts are numpy or (optionally) torch, and whose topology is described by
`describe_topology()` (`model.py` line 256)?

**Survey criteria.** Fidelity (does the tool trace the real objects, or is it drawn by hand?), coverage (graph-tracing
tools see only the torch readout), maintenance (latest release and date, read from the package index), dependency
weight, headless output for CI and notes, and licence. Candidates to assess, not conclusions: Netron, torchview,
torchviz, torchinfo, TensorBoard's graph view, Keras `plot_model` (for L4's comparator), Graphviz or Mermaid generated
from `describe_topology()`, nengo-gui, and plain matplotlib for dynamics.

**Prototype** (`util/ad-hoc/2026-12-03_lmu_reeval_l3_topology_viz.py`; figures under `reports/.../l3/`):

| Figure | Shows |
| --- | --- |
| V1 | the architecture: F features, F parallel memories of order d, the concatenation, the side channel, the readout, generated from `describe_topology()` |
| V2 | the shifted Legendre basis and the delay-decoding kernels; for d = 12 it must reproduce the paper's Figure 1 |
| V3 | each mode's impulse response at the study's theta values, for gaps of 1 and 3 days |
| V4 | the eigenvalues of `A` and `|exp(z)|` per mode at the study's operating points (the dead-mode map; shared with N7) |
| V5 | memory trajectories over one real equities window, per feature |
| V6 | the readout's weights as a feature by Legendre-order heatmap for the study's selected configurations |
| V7 | for a linear readout, the equivalent finite impulse response over the window, per feature |

**Deliverable.** `notes/JUNIPER_<date>_JUNIPER-RECURRENCE_LMU-TOPOLOGY-VISUALIZATION-SURVEY.md` (short), the script and
the figures. An explanatory page (an Artifact) is offered to the Overtoad, not published unasked.

**Result review (LOW; one lane).** Re-run the script; check V2 against the paper's Figure 1 and V7 against a direct
computation; check every tool claim (version, date, maintenance) against the package index.

---

## 9. L4 -- Comparison against known-good implementations

**Question.** Do the model's memory and model agree with known-good implementations, and how do its operational
choices differ from theirs?

**Candidate references** (availability, version and commit are verified and recorded before use; a candidate that
cannot be installed or located is dropped with the reason):

| Ref | Candidate | Why |
| --- | --- | --- |
| K1 | the paper authors' Keras implementation (`keras-lmu` on PyPI, repository `nengo/keras-lmu`) | the maintained reference by the paper's group; reported to include a parallel (feedforward) variant |
| K2 | the HiPPO and S4 authors' code (repository `state-spaces/s4`, its HiPPO transition matrices) | an independent group's implementation of the LegT/LMU operator |
| K3 | nengo or nengolib's Legendre delay network | the delay network the LMU is built on |
| K4 | `scipy.signal.cont2discrete` (ZOH) and `scipy.linalg.expm` | a discretisation reference independent of any LMU code |
| K5 | an implementation written from the paper alone by an agent that has not read the model | a tie-breaker when the others disagree |

**Environment.** K1 may need TensorFlow, which may not support Python 3.14: an isolated virtual environment under the
worktree's `tmp/` with a supported Python (built with `uv`), its `pip freeze` recorded; no conda environment changes.

**Comparisons.**

| Id | What | Pass |
| --- | --- | --- |
| C1 | `A`, `B` against K1, K2 (allowing for each one's documented scaling), K3, K5, d = 1 to 64 | equal after the documented rescaling |
| C2 | Ā, B̄ at fixed steps against K1's discretisation and K4 | within the tolerance N3 established |
| C3 | memory trajectories on identical inputs (band-limited noise, steps, impulses, one real equities window per feature) at constant and at the real gaps | equal after aligning the drive timing; the one-step offset of O3 quantified |
| C4 | the paper's capacity task (section 3.1, LMU-0) with K1 and with the model | delay-reconstruction error within tolerance of each other and in line with the paper's Figure 3 |
| C5 | model level: the model's readouts against K1's trained LMU (and its parallel variant) on (i) Mackey-Glass in the paper's setup (section 3.3) and (ii) one study development dataset under the study's folds (`build_folds`, as the harness calls it) | measures E2: the cost of the deliberate omissions, with a CPU budget stated before running |
| C6 | an operational table: what trains; input and state normalisation; theta's units; initialisation; optimiser and epochs; regularisation; typical d and theta; drive timing; layers; readout timing | each cell cites the implementation's code or documentation |

**Deliverable.** `notes/JUNIPER_<date>_JUNIPER-RECURRENCE_LMU-KNOWN-GOOD-IMPLEMENTATION-COMPARISON.md`, scripts
`util/ad-hoc/2026-12-03_lmu_reeval_l4_*.py`, outputs under `reports/.../l4/`.

**Result review (HIGH; three lanes).** (1) rebuild the environment from its record and re-run every comparison;
(2) attack each equivalence claim (tolerances, scaling and timing conventions, the version compared, whether the
reference was configured as its authors intend); (3) K5's independence: confirm its author had not read the model.

---

## 10. L5 -- Performance on datasets with known outcomes

**Question.** Where the right answer is known, does the model reach it? If it does, the equities null is about the
task or the protocol (E4, E5); if it does not, about the model or its inputs (E1 to E3).

**Pre-registration.** Before any run, `reports/2026-12-03_lmu-skill-reevaluation/l5/preregistration.md` states, per
benchmark: the dataset and its generator, the configurations, the metric, the expected outcome with its tolerance and
its source (a derivation or a published table), and which of E1 to E5 a pass or a fail bears on. Its sha256 is
recorded in this document before the first run.

**Tier 1 -- synthetic, with a closed-form answer.**

| Id | Benchmark | Known outcome | Bears on |
| --- | --- | --- | --- |
| T1.1 | delay reconstruction (the paper's capacity task), fitted linear readout against the analytic decoder of equation (3) | near-perfect when theta omega is well below d (paper section 3.1); the fitted readout at least as good as the analytic one in sample | E1 |
| T1.2 | a panel with an injected signal of known population R2 (0.0005 to 0.02), at the study's sample sizes and folds; the signal linear in the window (in the memory's span), then non-linear | the detection-power curve of the actual model through the actual criterion: the study's I.3 item 2 | E4, E2 |
| T1.3 | GARCH(1,1) returns with realistic parameters; target the absolute return | the optimal forecast's R2, computed by simulation at large N | E2, E3 |
| T1.4 | the June Δt-proof tracks and datasets (`notes/JUNIPER_2026-06-18_JUNIPER-RECURRENCE_EVALUATION-DESIGN.md` sections 2 and 3) on the pinned model | the ratified acceptance bands (OQ-14) | E1 (regression) |

**Tier 2 -- published benchmarks.**

| Id | Benchmark | Known outcome | Bears on |
| --- | --- | --- | --- |
| T2.1 | Mackey-Glass in the paper's setup (section 3.3: time constant 17, 15 steps ahead) | NRMSE: LMU 0.054, LSTM 0.079, hybrid 0.050; the identity predictor about 1.623 and the zero predictor 1 (the paper's Table 2) | E2 |
| T2.2 | permuted sequential MNIST (stretch; only if T1 and T2.1 leave the capacity question open) | the paper's 97.15% for the trained LMU (section 3.2) | E2 |

**Tier 3 -- financial outcomes the literature calibrates (on the study's datasets, in process).**

| Id | Benchmark | Known outcome | Bears on |
| --- | --- | --- | --- |
| T3.1 | returns against the historical mean, with the nested-model test L2 rules on | the expected sign and size from L1's RQ4 sources | E5, E4 |
| T3.2 | volatility: heterogeneous-autoregressive-style averages of \|r\| (1, 5 and 22 days) and GARCH(1,1) against the LMU, same folds | the standard models are strong baselines (L1, RQ5). The LMU's linear readout spans HAR-like kernels over its window, except the last day, which O3 excludes; a shortfall concentrated in the most recent lag is evidence for E3 | E3, E2 |
| T3.3 | short-term reversal in the cross-section of the study's universes | the published sign and size, set against T1.2's detection floor | E5, E4 |

**Method.** In process only (Part 4.3), through the study harness's building blocks where a benchmark uses the study's
datasets (the harness is bit-exact against the service: the study's B.1) and through the model API for synthetic
data. Synthetic datasets, if a path needs NPZ files, follow the data contract (six keys, float32) and live under
`tmp/`. Every headline number is duplicated (Part 4.4). Thread counts are capped (BLAS threads) so the runs do not
crowd the adjacent arc's tests.

**Deliverable.** The pre-registration; `notes/JUNIPER_<date>_JUNIPER-RECURRENCE_LMU-KNOWN-OUTCOME-BENCHMARKS.md`;
scripts `util/ad-hoc/2026-12-03_lmu_reeval_l5_*.py`; outputs under `reports/.../l5/`.

**Result review (HIGH; three lanes).** (1) re-derive every known outcome (each theoretical R2, each published number,
from its source); (2) re-run and duplicate every headline number; (3) attack the inference: does a pass or a fail
actually discriminate between E1 to E5, or is it explained some other way?

---

## 11. S -- Synthesis

**Method.** An explanation ledger: E1 to E5, each with its verdict (supported, refuted, undetermined) and the line
documents' sections behind it. Then the recommendations, each with its expected effect, cost and owner:

- code changes (issues, with the line that found them);
- the next study's design (target, data, protocol, criterion), following from E4 and E5;
- architecture changes worth prototyping (for example the drive timing, a trained read-in, a hidden nonlinear state,
  stacking), following from E2 and E3, with the size of effect L4 and L5 measured;
- questions for the Overtoad.

**Deliverable.** `notes/JUNIPER_<date>_JUNIPER-RECURRENCE_LMU-SKILL-STUDY-REEVALUATION-SYNTHESIS.md`. An Artifact
page summarising it is offered.

**Result review (MEDIUM; two lanes).** (1) traceability: every verdict re-derived from the cited sections; (2) the
conclusions attacked, granting the premises.

---

## 12. Risks

| Risk | Guard |
| --- | --- |
| A fabricated or misread citation in L1 or L2 | fetch-before-cite; the UNVERIFIED mark; a re-fetch lane |
| Confirmation bias toward "returns are unpredictable" | pre-registration (L5); E1 to E3 tested before E5 is concluded; a conclusions lane in every result review |
| Heavy or unavailable reference dependencies (K1 on Python 3.14) | an isolated environment with a supported Python; a K-candidate dropped with its reason rather than forced |
| Collision with the adjacent arc | the file fence and the no-stack rule (Part 4.3); findings sent to that session first |
| CPU contention with the adjacent arc's tests | capped thread counts; heavy runs one at a time |
| Scope creep (seven lines, several sessions) | per-line acceptance criteria; T2.2 gated; handoffs at phase boundaries |
| Audit framing inherited from the design record | the independent-ledger lane (L0) and K5 (L4) |
| Third-party price data in git | the study's archive policy; scripts read the registry, never copy raw data into `reports/` |
| Secrets or the Overtoad's identity reaching an external service through an agent | every agent brief forbids printing environment variables or credentials and forbids sending the Overtoad's email or any credential anywhere |

---

## 13. Open questions for the Overtoad (and the defaults this arc proceeds on)

| # | Question | Default until ruled |
| --- | --- | --- |
| Q1 | May L4 build isolated virtual environments under `tmp/`, with an older Python and TensorFlow if K1 needs them? | yes; no conda environment is touched |
| Q2 | Is permuted sequential MNIST (T2.2, hours of CPU) worth running? | only if T1 and T2.1 leave E2 undetermined |
| Q3 | Defects found by L0 or L4 in juniper-recurrence: fix inside this arc, or file? | file an issue; fix in a separate change after coordinating with the adjacent arc |
| Q4 | Publish the synthesis (and L3's explainer) as private Artifact pages? | offer at the end |
| Q5 | May the synthesis recommend changing the study's skill criterion (its A.6)? | recommend only; the Overtoad rules |

---

## 14. Validation record

### 14.1 Design review round 1

Pending.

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
