# L0 clause ledger: juniper-recurrence's LMU against Voelker, Kajic and Eliasmith (2019)

Generated 2026-12-03T20:17:38Z by `util/ad-hoc/2026-12-03_lmu_reeval_l0p_ledger.py` (sha256 `e0c958fc5554a08be3451dec41c4abcd4ac5a27db5df13cf9658f1e6458b8be7`), from the rows written in it; every locator below was verified against its file when this was written (a miss stops the run). Pre-registration `reports/2026-12-03_lmu-skill-reevaluation/preregistration_phase1.md` v1.0, sha256 `8f1612320afbaa089b0b53ef1fe1ab3e5683ddc86a1236b2d9f50483c57e44ba` (checked by activate(), which also verified every pinned file against `reports/2026-12-03_lmu-skill-reevaluation/infra/pins_manifest.json`). The same content, with every source's sha256, is `ledger.json` beside this file.

- **Code locators** are `file:line` in the pinned juniper-recurrence-model 0.6.0 source (`tmp/reeval/pins/model/juniper_recurrence_model/`) or in the installed juniper-recurrence 0.8.1 wheel's app (`juniper_recurrence/`, under JuniperCascor1's site-packages).
- **K0** is the paper's code of record, branch `paper` of `abr/keras-lmu` at `16ff3d40`, read through the GitHub API; **HiPPO** is Gu, Dao, Ermon, Rudra and Re (2020), arXiv 2008.07669, read from its PDF. Both are kept under `tmp/reeval/l0p/ext/` with their sha256 in `ledger.json`. A notebook locator counts its cell and its line from 0 (capacity.ipynb's cell 2, line 60 is the third cell's 61st line); every other locator counts lines from 1.
- **Verdicts** follow PR-6.1 and **grades** PR-6.2 of the pre-registration; each grade names the PR-6.2 clause it rests on (clause 1: the difference changes the memory, the readout's inputs or outputs, or the drive timing beyond N3's ADEQUATE gate at the study's operating points; clause 2: N8's rule; clause 3: an omission L4 or L5 must measure for E2 or E3). `n/a` marks a FAITHFUL row. Where a verdict or grade needed line L0-N's numbers, the row keeps the rule written before any of those numbers was read, then the result and the decision the rule gives; anything decided beyond a rule is labelled POST HOC. Line L0-N's outputs are hash-verified against its `checks_summary.md` when this file is written, and every fact a decision rests on is asserted (`ledger.json`, `l0n`). The L0 result review's accepted fixes (2026-12-03, three lanes) are applied: each text it changed names the lane ('result review, lane L', 'R' or 'A'), and the review is recorded in section 13 of `notes/JUNIPER_2026-12-03_JUNIPER-RECURRENCE_LMU-VS-VOELKER-2019-IMPLEMENTATION-AUDIT.md`.
- **Nothing here rests on the plan's Part 3.2 or 3.3** without a re-derivation: each row's evidence is the cited code, paper, K0, HiPPO or design-record text, a derivation below, or a check of line L0-N.

## Summary

| Row | Clause | Paper | Code at the pin | Verdict | Grade | Routes to | L0-N checks |
| --- | --- | --- | --- | --- | --- | --- | --- |
| P1 | Equation (1): theta m'(t) = A m(t) + B u(t), a scalar input u and a state m in R^d | section 2, equation (1), page 2 | units/lmu_varstep.py:8, units/lmu_varstep.py:89 | FAITHFUL | n/a | - | N3 |
| P2 | Equation (2): the entries of A and B, indices 0 to d-1 | section 2, equation (2), page 2 | units/lmu_varstep.py:72, units/lmu_varstep.py:74 | FAITHFUL | n/a | - | N1 |
| P3 | Equation (3): decoding u(t - theta') through the shifted Legendre polynomials | section 2, equation (3), page 2 | units/lmu_varstep.py:239, units/lmu_varstep.py:240 | DEFECT | LOW | E1 | N2 |
| P4 | Equation (4): m_t = Abar m_{t-1} + Bbar u_t, the drive's timing | section 2, equation (4), page 2 | units/lmu_varstep.py:161, units/lmu_varstep.py:232 | UNDOCUMENTED-DEVIATION | HIGH | E3 | N5 |
| P5 | Equation (5) and its text: Euler, zero-order hold, and the step relative to theta | section 2, equation (5), page 2 | units/lmu_varstep.py:89, units/lmu_varstep.py:122 | FAITHFUL | n/a | - | N3 |
| P6 | The approximation error, O(theta omega / d) | section 2, Approximation Error, page 3 | units/lmu_varstep.py:26, units/lmu_varstep.py:28 | FAITHFUL | n/a | - | N6 |
| P7 | Equation (6): the hidden state h_t = f(W_x x_t + W_h h_{t-1} + W_m m_t) | section 2, equation (6), page 3 | model.py:14, model.py:150 | DELIBERATE-OMISSION | HIGH | E2 | - |
| P8 | Equation (7): the encoders u_t = e_x^T x_t + e_h^T h_{t-1} + e_m^T m_{t-1} | section 2, equation (7), page 3 | units/lmu_varstep.py:171, units/lmu_varstep.py:232 | DELIBERATE-OMISSION | HIGH | E2 | - |
| P9 | Which parameters train (Abar, Bbar and theta are not trained in the paper's experiments) | section 2, page 3 | units/lmu_varstep.py:65, units/lmu_varstep.py:176 | FAITHFUL | n/a | - | - |
| P10 | Initialisation (section 3) | section 3, page 3 | units/lmu_varstep.py:111, readouts.py:279 | FAITHFUL | n/a | - | - |
| P11 | Training by backpropagation through time | section 3, page 3 | units/lmu_varstep.py:176, readouts.py:279 | DELIBERATE-OMISSION | HIGH | E2 | - |
| P12 | The choice of d and theta per task (sections 3.1 to 3.3) | section 3, page 3 | model.py:93, model.py:180 | FAITHFUL | n/a | - | N6, N7 |
| P13 | Section 4's characteristics: linear-nonlinear processing; the d against n trade-off; optimality, uniqueness and the perturbation result; scalability to d = 10,240 | section 4, page 6 | model.py:271, units/lmu_varstep.py:58 | DELIBERATE-OMISSION | HIGH | E2 | N1, N2, N3 |
| P14 | Stacking layers (section 3.3) | section 3.3, page 6 | model.py:150, model.py:268 | UNDOCUMENTED-DEVIATION | HIGH | E2 | - |
| J1 | The variable-step zero-order hold (Approach C) | section 2, page 2 | units/lmu_varstep.py:14, units/lmu_varstep.py:16 | EXTENSION | HIGH | - | N3, N4, N7 |
| J2 | The eigendecomposition's numerics (juniper-recurrence#248) | section 3, page 3 | units/lmu_varstep.py:112, units/lmu_varstep.py:116 | DEFECT | HIGH | E1 | N3, N4, N6, N7, N8 |
| J3 | One memory per feature with shared A, B, theta and an identity read-in (D-WS4-1) | section 6, page 8 | units/lmu_varstep.py:168, units/lmu_varstep.py:171 | EXTENSION | HIGH | - | - |
| J4 | The readout at the last valid step (_readout_index) and the gather in _memory_block | section 3.2, page 5 | model.py:128, model.py:130 | FAITHFUL | n/a | - | N5 |
| J5 | The target_dt side channel and the bias (D-WS4-2) | section 2, page 3 | model.py:15, model.py:159 | EXTENSION | HIGH | - | - |
| J6 | The readouts: linear and RFF in closed form, the optional torch MLP by Adam | section 3, page 3 | readouts.py:205, model.py:82 | DEFECT | HIGH | E1 | - |
| J7 | The theta default, its units and the declared time_unit | section 3, page 3 | model.py:93, juniper_recurrence/_readout.py:112 | DEFECT | LOW | E1 | N7 |
| J8 | The time units: calendar days, with weekend and holiday gaps | section 3.2, page 5 | data.py:15, units/lmu_varstep.py:102 | EXTENSION | HIGH | - | N7 |
| J9 | The input scale entering the memory (raw levels) | section 3.1, page 4 | model.py:150, units/lmu_varstep.py:232 | FAITHFUL | n/a | - | N4, N7 |
| J10 | The zero initial state, dt[0], the zero-gap padding and an interior zero gap | silent | units/lmu_varstep.py:155, units/lmu_varstep.py:223 | UNDOCUMENTED-DEVIATION | LOW | E3 | N4, N7 |
| J11 | The docstrings' claims: 'HiPPO-LegT', 'Abar is a contraction', 'Practical range ~4..64', the trained read-in, and the notes they cite | HiPPO; silent | units/lmu_varstep.py:95, units/lmu_varstep.py:23 | DOC-DEFECT | NONE | - | N3, N4 |

Documentation findings outside the code (the design record and the prior audit):

| Row | Clause | Paper | Code at the pin | Verdict | Grade | Routes to | L0-N checks |
| --- | --- | --- | --- | --- | --- | --- | --- |
| X1 | The design record's reading of the paper's error bounds | section 5, Neural Precision, page 7 | notes/JUNIPER_2026-06-14_JUNIPER-RECURRENCE_MODEL-DETAILED-DESIGN.md:201 | DOC-DEFECT | NONE | - | - |
| X2 | The design record's 'Abar is a contraction' | silent | notes/JUNIPER_2026-06-14_JUNIPER-RECURRENCE_MODEL-DETAILED-DESIGN.md:357 | DOC-DEFECT | NONE | - | - |
| X3 | The design record's trained read-in (section 3.4), superseded by D-WS4-1 | silent | notes/JUNIPER_2026-06-14_JUNIPER-RECURRENCE_MODEL-DETAILED-DESIGN.md:297 | DOC-DEFECT | NONE | - | - |
| X4 | The prior audit's 'The LMU math is exactly correct' (its section 6) | silent | units/lmu_varstep.py:112, units/lmu_varstep.py:116 | DOC-DEFECT | NONE | - | N3, N4 |

## E1's presence (PR-6.4)

**Verdict: SUPPORTED**, supported by J2 (a DEFECT row graded HIGH); J6 (a DEFECT row graded HIGH); N3 and N4 grading DEFECT at operating points the study ran (N3 at d 24, 32; 137 of the study's 1004 cells DEFECT on their own inputs). It holds under every reading of the two questions below.

- DEFECT rows: P3 (LOW); J2 (HIGH); J6 (HIGH, sub-items J6b); J7 (LOW, sub-items J7c).
- P rows that are not FAITHFUL, EXTENSION or DELIBERATE-OMISSION: P3, P4, P14 (UNDOCUMENTED-DEVIATION: P4, P14).
- To E2 (deliberate omissions, and deviations that omit or change the architecture): P7, P8, P11, P13, P14. To E3 (deviations of the drive, representation or time units): P4, J10; the ALIGNMENT factor is E3's (PR-7.5), since O3 is not graded a DEFECT.
- Still pending: none.

**(a) Do the UNDOCUMENTED-DEVIATION rows P4 and P14 bear on E1's presence at all?** The text: `REFUTED when every paper-clause row (P1 to P14) is FAITHFUL, EXTENSION or DELIBERATE-OMISSION, no DEFECT is graded above LOW, and every check and comparison passes its gate at every operating point the study ran (the plan's E1 row; DOC-DEFECT rows exempt: PR-0.7 (6)); otherwise, short of SUPPORTED, UNDETERMINED.` / `DELIBERATE-OMISSION rows go to E2 (the plan's E1 row); an UNDOCUMENTED-DEVIATION goes to E2 where it omits or changes a component of the paper's architecture and to E3 where it changes the drive, the representation or the time units; O3 is credited as PR-7.5 says. None of them supports E1's presence.` / `PR-0.7 (6) DOC-DEFECT rows do not block E1's REFUTED (PR-6.4), and E1 can be reported "present, low relevance", a value the plan's E1 row does not have;`

- Literal reading: They never support E1's presence (the routing sentence: 'None of them supports E1's presence'), but they do bear on the REFUTED branch: REFUTED requires every P row to be FAITHFUL, EXTENSION or DELIBERATE-OMISSION, and an UNDOCUMENTED-DEVIATION is none of those. While P4 and P14 stand, REFUTED is unavailable, and E1 short of SUPPORTED would be 'present, low relevance' while a DEFECT graded LOW stands (P3, and J7 since the result review; PR-6.4: a DEFECT exists, every DEFECT MEDIUM or LOW, neither SUPPORTED nor REFUTED), and UNDETERMINED only with no DEFECT left. Verdict: SUPPORTED.
- Purposive reading: Being routed to E2 and E3, they lie outside E1 altogether: they neither support presence nor block REFUTED, which would then turn on the DEFECT grades and the checks alone. Verdict: SUPPORTED.
- The text supports the literal reading. The REFUTED clause enumerates three classes, the routing sentence speaks only to support, and the pre-registration states one exemption from REFUTED's condition, for DOC-DEFECT rows (PR-0.7 (6), recorded as a departure from the plan): an exemption for UNDOCUMENTED-DEVIATION rows would have to be read in. The plan's E1 row has the same enumeration. So the ledger's earlier statement (REFUTED unavailable while P4 and P14 are UNDOCUMENTED-DEVIATIONs) stands; it concerns only the REFUTED branch, not support. E1's presence is SUPPORTED on grounds neither reading touches (the HIGH DEFECT rows and the checks at study operating points), so the readings differ only if those were withdrawn by the result review. The result review concurs with the literal reading (lanes L and A); moot for presence, which J2 alone makes SUPPORTED.

**(b) Does J6, a DEFECT of the readout, count toward E1, whose plan row is titled for the memory?** The text: `SUPPORTED when a ledger row is a DEFECT graded HIGH, or a numeric check grades DEFECT at an operating point the study ran (N3 or N4 at a (d, theta, dt) of its cells), or one of L4's comparisons (C1 to C3) disagrees beyond N3's gates there, or one of L5's regression checks (T1.1, T1.4) fails its pre-registered tolerance` / `the plan's E1 row, title: Implementation defect: the memory's mathematics, discretization, numerics or drive timing are wrong` / `the plan's E1 row, presence: a paper clause or Juniper item (J1 to J11) the code gets wrong, graded HIGH by L0, or a disagreement with a reference beyond N3's gates / every clause FAITHFUL, EXTENSION or DELIBERATE-OMISSION (the last passed to E2), no DEFECT graded above LOW, every comparison within N3's gates`

- Operative reading: Yes: PR-6.4's test is 'a ledger row is a DEFECT graded HIGH', and the plan's presence column says 'a paper clause or Juniper item (J1 to J11) the code gets wrong, graded HIGH by L0'; J6 is a Juniper item and a ledger row, a DEFECT graded HIGH. Verdict: SUPPORTED.
- Title reading: No: E1 is 'the memory's mathematics, discretization, numerics or drive timing', and the readout is not the memory; J6 would then be recorded as a DEFECT outside E1 (with its fixes R1 and R2) and support no explanation's presence. Verdict: SUPPORTED.
- The text supports the operative reading: the pre-registration's own test names any ledger row, and the plan's presence column names any Juniper item; the title describes the explanation but states no criterion. The plan's E1 prior also lists the study's C.3 and E.1 fixes (R1, R2), which repair this very readout, under E1. Against it: E1's share (PR-6.6) is the factorial's MEMORY main effect (and ALIGNMENT's where credited), so no factor measures a readout defect's share; under the operative reading J6 supports presence while its share has no estimand. The result review concurs with the operative reading (lanes L and A) and adds the consequence for S: E1's share, as PR-6.6 measures it, covers J2's correction (MEMORY) only, so J6's share is NOT MEASURED unless a logged amendment adds the readout's correction (the intercept-only fit when GCV prefers it) as a factor or an arm, an amendment candidate for L5's pre-registration (post hoc; the pre-registration is not edited). Moot for presence, which J2 alone makes SUPPORTED. J2, a DEFECT of the memory's numerics graded HIGH, and the checks at the study's operating points support presence under either reading.

## The rows

### P1 -- Equation (1): theta m'(t) = A m(t) + B u(t), a scalar input u and a state m in R^d

- **Verdict**: FAITHFUL. **Grade**: n/a. FAITHFUL: no difference to grade (the numerics are graded in J2).
- **Paper**:
  - paper, section 2, equation (1), page 2 (extracted text, line 76): `θṁ(t) = Am(t) + Bu(t)`
  - paper, section 2, page 2 (extracted text, line 77): `where m(t) ∈ Rd is a state-vector with d dimensions`
- **Code**:
  - juniper_recurrence_model/units/lmu_varstep.py:8: `theta * m'(t) = A @ m(t) + B * u(t)`
  - juniper_recurrence_model/units/lmu_varstep.py:89: `z_i      = lambda_i * dt / theta`
  - juniper_recurrence_model/units/lmu_varstep.py:121: `z = self.lam * (dt / self.theta)`
  - juniper_recurrence_model/units/lmu_varstep.py:126: `Bbar = (self.V * fac) @ self.VinvB`
  - juniper_recurrence_model/units/lmu_varstep.py:171: `this is the per-feature identity`
- **Design record**:
  - notes/JUNIPER_2026-06-14_JUNIPER-RECURRENCE_MODEL-DETAILED-DESIGN.md:263: `` obeys `θ·ṁ = A·m + B·u` ``
- **Evidence**: The system integrated is equation (1) with A and B divided by theta: every step evaluates exp(A dt/theta) and A^-1 (exp(A dt/theta) - I) B through the eigenvalues (lines 89 to 91, 121 to 126), the exact zero-order hold of theta m' = A m + B u (theta cancels in Bbar: the design record's section 3.2). Each memory channel has one scalar drive (line 171; the read-in is P8's). How accurately the eigen route computes this is J2's: within N3's gates only to d 19 (the study's d 24 and d 32 fail), a failure counted once, in J2, as J11c's is, so this row's FAITHFUL is of the mathematics.
- **Line L0-N's checks**: N3.

### P2 -- Equation (2): the entries of A and B, indices 0 to d-1

- **Verdict**: FAITHFUL. **Grade**: n/a. FAITHFUL (N1).
- **Paper**:
  - paper, section 2, equation (2), page 2 (extracted text, line 81): `aij = (2i + 1)`
  - paper, section 2, equation (2), page 2 (extracted text, line 83): `bi = (2i + 1)(−1)i , i, j ∈ [0, d − 1]`
- **Code**:
  - juniper_recurrence_model/units/lmu_varstep.py:72: `B[i, 0] = (2 * i + 1) * ((-1) ** i)`
  - juniper_recurrence_model/units/lmu_varstep.py:74: `A[i, j] = (2 * i + 1) * (-1.0 if i < j else (-1.0) ** (i - j + 1))`
- **Design record**:
  - notes/JUNIPER_2026-06-14_JUNIPER-RECURRENCE_MODEL-DETAILED-DESIGN.md:188: `equivalently the HiPPO-LegT operator, Gu et al. 2020`
- **Evidence**: Line 74 is equation (2)'s a_ij case for case (-1 for i < j, (-1)^(i-j+1) for i >= j, times 2i + 1) and line 72 its b_i, for i and j from 0 to d - 1 (lines 71 and 73). N1 checks exact equality for d 1 to 64 against an independent transcription.
- **Line L0-N's checks**: N1.
- **Rule fixed before N1's result**: FAITHFUL stands if N1 passes (exact equality); otherwise DEFECT, graded HIGH (the matrices enter every operating point: PR-6.2 clause 1).
  - **Result**: N1 PASS: every entry of A and B equals equation (2) exactly for d 1 to 64, by two independent implementations (n1_matrices.json).
  - **Decision**: FAITHFUL stands.

### P3 -- Equation (3): decoding u(t - theta') through the shifted Legendre polynomials

- **Verdict**: DEFECT. **Grade**: LOW. By the rule fixed before N2's result: a difference in what the code computes that enters no study cell's prediction (PR-6.2's LOW).
- **Paper**:
  - paper, section 2, equation (3), page 2 (extracted text, line 88): `0 ≤ θ0 ≤ θ, Pi (r) = (−1)i`
  - paper, section 2, page 2 (extracted text, line 92): `shifted Legendre polynomial [32]`
- **Code**:
  - juniper_recurrence_model/units/lmu_varstep.py:239: ``` ``w[i] = P_i(2*rho - 1)`` ```
  - juniper_recurrence_model/units/lmu_varstep.py:240: `(0 = now, 1 = the full window ago)`
  - juniper_recurrence_model/units/lmu_varstep.py:242: `x = 2.0 * float(rho) - 1.0`
  - juniper_recurrence_model/units/lmu_varstep.py:243: `Legendre.basis(i)(x)`
- **Evidence**: decode_weights(rho) evaluates the standard Legendre P_i at 2 rho - 1, which is equation (3)'s shifted polynomial at r = rho = theta'/theta (the shifted Legendre polynomial of degree i is P_i(2r - 1)); rho = 0 reads the present (weights (-1)^i) and rho = 1 the full window. N2 checks the transfer function with decode_weights(1.0) against the [d-1/d] Pade approximant and with decode_weights(0.0) against 1 + O(s^d). The formula is the paper's, and the paper's mathematics passes N2 exactly; what fails is the float evaluation at rho = 0, which numpy's Legendre series rounds (the exact weights (-1)^i are not returned from d 5). The decoder is not on the regressor's prediction path: the readout is fitted (J6), so equation (3) shapes no study prediction.
- **Line L0-N's checks**: N2.
- **Rule fixed before N2's result**: FAITHFUL stands if N2 passes; otherwise DEFECT, graded LOW (decode_weights enters no study cell's prediction: PR-6.2's LOW, 'any other difference in what the code computes').
  - **Result**: N2 (n2_transfer_function.json): the paper's mathematics passes exactly for d 1 to 64; the model's decode_weights(1.0) passes the float gate (at most 6.0e-16 per coefficient); the pre-stated exactness of the model's float decode_weights(0.0) fails from d 5, so N2's pass is false. POST HOC (L0-N's): per weight that error is at most 2.3e-14.
  - **Decision**: By the rule: N2 did not pass, so DEFECT, graded LOW. The post hoc per-weight reading, under which the row would stay FAITHFUL (it grades weights; PR-6.3's float alternative grades the transfer function's coefficients, and on them the float decoder fails too: orders 1 to d - 1 come out 2.6e-19 where they are exactly 0, and order d's relative error is 2.0e-10 at d 12 and 289 at d 32, N2's post hoc fields, so DEFECT follows under both of N2's criteria), is reported and not used; flagged for the result review. Result review: DEFECT, LOW stands (lanes A and R: the pre-stated rules give DEFECT under both of N2's criteria, and PR-6.3's per-coefficient gate on the transfer function fails too, order d's relative error exceeding 1e-12 from d 9). Recorded dissent (lane L, L0R-L-1): FAITHFUL, because the per-weight deviation is at most 8.0e-15 (to d 32), PR-6.3 states its float64 alternative for N2 as a whole, and the exactness the rule demands of the theta' = 0 float decoder is stricter than float64 permits for it; the relevance is LOW either way.
- **Routes to**: E1 (PR-6.4: a DEFECT graded LOW; the HIGH DEFECTs J2 and J6 decide E1's presence).
- **Issue**: the merged docstring issue, ISSUES_TO_FILE.md item 5 (tmp/reeval/l0p/).

### P4 -- Equation (4): m_t = Abar m_{t-1} + Bbar u_t, the drive's timing

- **Verdict**: UNDOCUMENTED-DEVIATION. **Grade**: HIGH. PR-6.2 clause 1: the drive timing differs by one whole step at every operating point (an impulse at the readout step leaves the state exactly zero), far beyond any numeric gate; not clause 3, which concerns omissions: its cost is the ALIGNMENT factor L5 measures for E3 (PR-7.5), and L4's C3, C4 and C5 rung 1 compare the two drives.
- **Paper**:
  - paper, section 2, equation (4), page 2 (extracted text, line 101): `mt = Āmt−1 + B̄ut`
- **K0 (abr/keras-lmu, branch `paper`, 16ff3d40)**:
  - K0 lmu/lmu.py:193: `u = (K.dot(inputs, self.input_encoders) +`
  - K0 lmu/lmu.py:197: `m = m + K.dot(m, self.AT) + K.dot(u, self.BT)`
  - K0 lmu/lmu.py:199: `h = self.hidden_activation(`
  - K0 lmu/lmu.py:202: `K.dot(m, self.memory_kernel))`
- **Code**:
  - juniper_recurrence_model/units/lmu_varstep.py:161: `m = Abar @ m + Bbar * u[k - 1]`
  - juniper_recurrence_model/units/lmu_varstep.py:232: `gain[:, :, None] * u[:, k - 1, :][:, None, :]`
  - juniper_recurrence_model/units/lmu_varstep.py:132: ``` Zero-order-hold convention: ``u[k-1]`` is held constant across the interval ```
  - juniper_recurrence_model/units/lmu_varstep.py:84: `m_{k+1} = Abar(dt) @ m_k + Bbar(dt) * u_k`
  - juniper_recurrence_model/model.py:130: `np.asarray(seq_lengths, dtype=int) - 1`
  - juniper_recurrence_model/model.py:137: `return np.full(n, n_steps - 1, dtype=int)`
- **Design record**:
  - notes/JUNIPER_2026-06-14_JUNIPER-RECURRENCE_MODEL-DETAILED-DESIGN.md:270: `m_{k+1} = Ā(Δt) · m_k + B̄(Δt) · u_k`
  - notes/JUNIPER_2026-06-14_JUNIPER-RECURRENCE_MODEL-DETAILED-DESIGN.md:340: `u[k-1] held across (t[k-1], t[k]] of length dt[k]`
  - notes/JUNIPER_2026-06-15_JUNIPER-RECURRENCE_WS4-MODEL-BUILD-PLAN.md:110: `(VinvB ⊙ u[:, k-1, :])`
- **Evidence**: Equation (4) adds u_t to the state that step t produces, and K0's cell does the same: it forms u from the current input, updates m, and only then lets the hidden state read the updated m (lmu.py lines 193 to 202). The model's step k adds u[k-1] (lines 161 and 232), so on a constant grid its state at step k is equation (4)'s state at step k - 1, and the state read at the last valid step (model.py lines 130 and 137) holds u[0..L-2]: the window's last observation never reaches the readout. On variable gaps the model holds u[k-1] over (t[k-1], t[k]] (units/lmu_varstep.py line 132), where equation (4)'s natural generalisation holds u[k] over that interval. The code's documentation states this as its own convention (units/lmu_varstep.py lines 84 and 132 to 134), and the design record states the same update (detailed design sections 3.2 and 3.5; WS4 plan section 4) without referring to equation (4) or to the difference, so no citation makes the difference deliberate: by PR-6.1's last sentence an UNDOCUMENTED-DEVIATION, not a DEFECT. Two statements could be read as claiming the standard LMU's timing: the module docstring (units/lmu_varstep.py lines 14 to 17: 'The only change needed for irregularly-sampled data is to evaluate them at the actual per-step gap') and the detailed design's section 3.2 (line 275, quoted for J1). Read so, they are the one basis for a DEFECT reading, under which PR-7.5 would credit the ALIGNMENT factor to E1 instead of E3. Both speak of Abar and Bbar ('them') and of what irregular sampling needs, not of which sample drives a step, and the documentation states the u[k-1] convention as the code's own (units/lmu_varstep.py lines 84 and 132 to 134), which PR-6.1's last sentence makes decisive: the verdict stands (result review, lanes L and A), and the counter-reading is recorded as the review's open question for S. The sentence is itself false, since the drive's pairing differs too (J11f). It changes the drive, not the architecture: E3 by PR-6.4, with the ALIGNMENT factor credited to E3 (PR-7.5).
- **Line L0-N's checks**: N5.
- **Rule fixed before N5's result**: the measured state at the readout for an impulse at the readout step (exactly zero) and the step before (non-zero), and the DC group delays, are reported from N5; the verdict and grade do not depend on them.
  - **Result**: N5 PASS (n5_drive_timing.json): an impulse at the readout step leaves the readout state exactly 0 and one at the step before does not, in every case (no seq_lengths; seq_lengths with zero-gap padding; a readout mask); the DC group delay of the theta' = theta decoder is theta + 0.5 steps under the model's drive and theta - 0.5 under equation (4)'s (within 0.16 steps at theta 5 and 0.012 at theta 91; closed form and direct summation agree within 1e-9).
  - **Decision**: UNDOCUMENTED-DEVIATION and HIGH stand; N5 measures the code half of O3 exactly.
- **Where the study measured it**: A.2 (found); A.5 H2; Part D (returns: alignment current changes no outcome; rff/1.0 -0.0948 to -0.1033); F.2 (volatility: +0.010 to +0.030 cv_r2; dm_t lower on 12 of 12 datasets for ret_range and absret).
- **Routes to**: E3 (PR-6.4; ALIGNMENT credited to E3 by PR-7.5, since O3 is not graded a DEFECT).
- **Issue**: juniper-recurrence#247 (R3: an opt-in alignment; the adjacent arc's).

### P5 -- Equation (5) and its text: Euler, zero-order hold, and the step relative to theta

- **Verdict**: FAITHFUL. **Grade**: n/a. FAITHFUL: no difference to grade (the numerics are graded in J2).
- **Paper**:
  - paper, section 2, equation (5), page 2 (extracted text, line 107): `Ā = (∆t/θ) A + I, B̄ = (∆t/θ) B.`
  - paper, section 2, page 2 (extracted text, line 109): `zero-order hold (ZOH) as well as those that can`
  - paper, section 3, page 3 (extracted text, line 166): `Equation 2 and ZOH are used to initialize the weights of the memory cell (Ā, B̄)`
- **K0 (abr/keras-lmu, branch `paper`, 16ff3d40)**:
  - K0 lmu/lmu.py:56: `method='zoh',`
  - K0 lmu/lmu.py:110: `self._realizer_result.realization, dt=1., method=method)`
- **Code**:
  - juniper_recurrence_model/units/lmu_varstep.py:89: `z_i      = lambda_i * dt / theta`
  - juniper_recurrence_model/units/lmu_varstep.py:122: `Abar = (self.V * np.exp(z)) @ self.Vinv`
  - juniper_recurrence_model/units/lmu_varstep.py:126: `Bbar = (self.V * fac) @ self.VinvB`
  - juniper_recurrence_model/units/lmu_varstep.py:226: `z = lam * (dt[:, k][:, None] / self.theta)`
- **Design record**:
  - notes/JUNIPER_2026-06-14_JUNIPER-RECURRENCE_MODEL-DETAILED-DESIGN.md:267: `(zero-order hold), the **exact** discrete update is:`
- **Evidence**: The paper's experiments discretise by zero-order hold (section 3; K0 calls cont2discrete(..., dt=1., method='zoh'), lmu.py lines 56 and 110), with the step entering as dt/theta (equation (5)); Euler is the text's example, not what the experiments use. The model's step matrices are the zero-order hold of equation (1) at dt/theta (lines 89 to 91 and 122 to 126), computed through the eigendecomposition rather than an augmented-matrix exponential: the mathematics is the paper's, the numerics are J2's (within N3's gates only to d 19; the study's d 24 and d 32 fail, counted once, in J2), so this row's FAITHFUL is of the mathematics.
- **Line L0-N's checks**: N3.

### P6 -- The approximation error, O(theta omega / d)

- **Verdict**: FAITHFUL. **Grade**: n/a. FAITHFUL (a property of the faithful matrices; the numerics are J2's).
- **Paper**:
  - paper, section 2, Approximation Error, page 3 (extracted text, line 117): `approximation error in equation 3 scales as`
  - paper, section 2, Approximation Error, page 3 (extracted text, line 118): `where ω is the frequency of the input u that is to be committed to memory [38]`
- **Code**:
  - juniper_recurrence_model/units/lmu_varstep.py:26: ``` Verified reference: the numerics here match ``util/ad-hoc/verify_delta_t_reference_code.py`` ```
  - juniper_recurrence_model/units/lmu_varstep.py:28: ``` delayed-sinusoid reconstruction ``e_reg`` ≈ 0.035 and grid-invariant ```
  - juniper_recurrence_model/units/lmu_varstep.py:236: `def decode_weights(self, rho: float) -> np.ndarray:`
- **Design record**:
  - notes/JUNIPER_2026-06-14_JUNIPER-RECURRENCE_MODEL-DETAILED-DESIGN.md:372: `` `e_reg` is ZOH-floor-limited (not order-limited) ``
- **Evidence**: No code enforces or changes the bound: it is a property of the matrices (P2) and the decoder (P3), which the model reproduces. The docstring's verification figures (lines 26 to 29) come from a delayed sinusoid on one sampling grid, which the design record itself calls ZOH-floor-limited (detailed design section 3.7): they measure the sampling, not the O(theta omega/d) error, and they come from a copy of the same algorithm. N6 sweeps theta omega/d at dt/theta <= 1e-3 and compares the model's reconstruction with the reference's. The design record's statement that the paper reports 'an O(d/sqrt(m)) delay-approximation error bound' is a different quantity (row X1).
- **Line L0-N's checks**: N6.
- **Rule fixed before N6's result**: FAITHFUL stands if the reference's error falls with d at fixed theta omega and the model's equals it within N3's gates for every d the study ran (d <= 32); a departure inside that range is J2's DEFECT (numerics), not P6's.
  - **Result**: N6 (n6_delay_reconstruction.json): the model's reconstruction equals the reference's within ADEQUATE up to d 16 and FAITHFUL up to d 4 (worst 4.5e-6 at d 20; 0.7% to 25% at d 28 and 1.6% to 88% at d 32); the reference's error falls with d except at one pair (theta omega 8, theta' = theta, d 8 to 12: 0.799 to 0.823, where the memory resolves the signal at neither d); the docstring's e_reg 0.035 equals its grid's half-sample floor at every d from 4 to 24.
  - **Decision**: The model's departure from d 20 lies inside the study's range and is, by the rule, J2's DEFECT, not P6's. The rule's first condition fails at one pair; it concerns one noise realisation of the reference, not the paper's mathematics: the exact LMU's expected error on the same flat band falls with d there (0.899 at d 8, 0.863 at d 10, 0.814 at d 12, by two paths in the L0 result review, lane A), and the code equals the reference at both d within ADEQUATE, so nothing in PR-6.1 makes the code other than FAITHFUL. The rule stated no outcome for that case: keeping FAITHFUL is decided after the result (POST HOC) and flagged for the result review. Result review: FAITHFUL stands, still POST HOC (lane L agrees; lane A re-grounds it as above).

### P7 -- Equation (6): the hidden state h_t = f(W_x x_t + W_h h_{t-1} + W_m m_t)

- **Verdict**: DELIBERATE-OMISSION. **Grade**: HIGH. PR-6.2 clause 3: an omission whose cost L4 must measure for E2 (C5 rung 5: a tanh hidden cell with W_x, W_h, W_m; L5's T2.1). Not measured by the study: no study cell has a hidden state, and the MLP readout appears in no study grid.
- **Paper**:
  - paper, section 2, equation (6), page 3 (extracted text, line 132): `ht = f (Wx xt + Wh ht−1 + Wm mt ) (6)`
  - paper, section 3.1, Figure 3, page 4 (extracted text, line 197): `LMU-0 (T=100)`
  - paper, section 3.1, page 4 (extracted text, line 201): `encoders eh and em , set ex = 1, and set the`
- **Code**:
  - juniper_recurrence_model/model.py:14: `Only the readout is trained.`
  - juniper_recurrence_model/model.py:150: `trajectory = self._memory.rollout_batch(X, dt)`
  - juniper_recurrence_model/model.py:152: `return trajectory[np.arange(n), idx].reshape(n, n_features * self.d)`
  - juniper_recurrence_model/model.py:271: `"n_units": 0,`
  - juniper_recurrence_model/readouts.py:394: `phi = np.sqrt(2.0 / d_out) * np.cos(mz @ self._W + self._b)`
  - juniper_recurrence_model/_readout_mlp.py:51: `r = self.act(self.fc2(self.act(self.fc1(z_m))))`
- **Design record**:
  - notes/JUNIPER_2026-06-14_JUNIPER-RECURRENCE_MODEL-DETAILED-DESIGN.md:201: `The full LMU cell couples this linear memory to a (small) nonlinear hidden state; for the Δt-native regression model the trained parts are the **read-in**`
  - notes/JUNIPER_2026-06-15_JUNIPER-RECURRENCE_WS4-MODEL-BUILD-PLAN.md:61: `**Only the readout is trained.**`
- **Evidence**: There is no hidden state h, no kernels W_x, W_h, W_m and no recurrence through a nonlinearity: the memory feeds the readout directly (model.py lines 150 to 152) and the topology has no hidden node (n_units 0, line 271). The RFF and MLP readouts are static nonlinear maps of the readout-step memory (readouts.py line 394; _readout_mlp.py line 51), not equation (6)'s recurrent h_t. The nearest paper configuration is section 3.1's LMU-0 (W_x, W_h, e_h, e_m disabled, e_x = 1, f the identity), of which the linear readout is a one-step reading, once per feature (J3). The design record names the paper's hidden state and keeps only a trained read-in and readout (detailed design section 2.2), and D-WS4-1 trains the readout alone.
- **Routes to**: E2 (PR-6.4).

### P8 -- Equation (7): the encoders u_t = e_x^T x_t + e_h^T h_{t-1} + e_m^T m_{t-1}

- **Verdict**: DELIBERATE-OMISSION. **Grade**: HIGH. PR-6.2 clause 3: C5 rungs 4 (a trained input encoder), 6 (e_h) and 7 (e_m) measure its cost for E2. Not measured by the study: its prototypes changed the inputs, not a trained read-in (Part D).
- **Paper**:
  - paper, section 2, equation (7), page 3 (extracted text, line 146): `ut = ex T xt + eh T ht−1 + em T mt−1`
  - paper, section 2, page 3 (extracted text, line 147): `where ex , eh , em are learned encoding vectors`
- **Code**:
  - juniper_recurrence_model/units/lmu_varstep.py:171: `this is the per-feature identity`
  - juniper_recurrence_model/units/lmu_varstep.py:232: `gain[:, :, None] * u[:, k - 1, :][:, None, :]`
  - juniper_recurrence_model/model.py:12: `D-WS4-1 — per-feature identity read-in.`
- **Design record**:
  - notes/JUNIPER_2026-06-15_JUNIPER-RECURRENCE_WS4-MODEL-BUILD-PLAN.md:59: `**D-WS4-1 — Per-feature identity read-in.**`
  - notes/JUNIPER_2026-06-15_JUNIPER-RECURRENCE_WS4-MODEL-BUILD-PLAN.md:60: `No trained read-in projection`
  - notes/JUNIPER_2026-06-15_JUNIPER-RECURRENCE_WS4-MODEL-BUILD-PLAN.md:93: `- **Read-in**: identity (feature = its own scalar drive). No parameters.`
- **Evidence**: Each feature is its own memory's drive (u = x_f, lines 171 and 232), so e_x is a fixed one-hot per memory and e_h and e_m do not exist (no h, no memory feedback). D-WS4-1 makes this deliberate and supersedes the trained read-in of the detailed design's section 3.4 (line 297; row X3). With e_x = 1 per feature this is section 3.1's LMU-0 read-in, once per feature. The module docstring still says the read-in is trained (row J11d).
- **Routes to**: E2 (PR-6.4).

### P9 -- Which parameters train (Abar, Bbar and theta are not trained in the paper's experiments)

- **Verdict**: FAITHFUL. **Grade**: n/a. FAITHFUL: no difference to grade.
- **Paper**:
  - paper, section 2, page 3 (extracted text, line 149): `may be trained to adapt their time-scales`
  - paper, section 2, page 3 (extracted text, line 150): `although we do not require this in our experiments`
  - paper, section 3, page 3 (extracted text, line 167): `We find that Ā, B̄, θ do not require`
- **K0 (abr/keras-lmu, branch `paper`, 16ff3d40)**:
  - K0 lmu/lmu.py:65: `trainable_A=False,`
  - K0 lmu/lmu.py:66: `trainable_B=False,`
- **Code**:
  - juniper_recurrence_model/units/lmu_varstep.py:65: ``` on ``d`` — they are not learned and not data-dependent. ```
  - juniper_recurrence_model/units/lmu_varstep.py:176: `The memory matrices are never differentiated (C1-clean)`
  - juniper_recurrence_model/model.py:181: `self.theta = theta if theta > 0 else float(n_steps)`
- **Design record**:
  - notes/JUNIPER_2026-06-14_JUNIPER-RECURRENCE_MODEL-DETAILED-DESIGN.md:293: `` | `A`, `B` (memory matrices) | **Fixed.** Depend only on order `d`. Not learned, not data-dependent. | ``
- **Evidence**: Abar, Bbar and theta are fixed when the model is fitted (theta resolved once from the training fold's dt, or pinned) and never trained, as in the paper's experiments (section 3: they 'do not require training'; K0's trainable_A and trainable_B are False, lmu.py lines 65 and 66). What the paper trains and the model omits is P7's and P8's.

### P10 -- Initialisation (section 3)

- **Verdict**: FAITHFUL. **Grade**: n/a. FAITHFUL for the components the model has; the differences are graded in P7, P8, J6 and J7.
- **Paper**:
  - paper, section 3, page 3 (extracted text, line 166): `Equation 2 and ZOH are used to initialize the weights of the memory cell (Ā, B̄)`
  - paper, section 3, page 3 (extracted text, line 168): `We recommend equation 3 as`
  - paper, section 3, page 3 (extracted text, line 170): `initialized to em = 0 to ensure stability`
- **K0 (abr/keras-lmu, branch `paper`, 16ff3d40)**:
  - K0 lmu/lmu.py:69: `memory_encoders_initializer=Constant(0),`
- **Code**:
  - juniper_recurrence_model/units/lmu_varstep.py:111: `A, B = lmu_matrices(self.d)`
  - juniper_recurrence_model/readouts.py:279: `self._coef, *_ = np.linalg.lstsq(self._design(M, extra), y, rcond=None)`
  - juniper_recurrence_model/_readout_mlp.py:103: `torch.manual_seed(0 if random_seed is None else int(random_seed))`
- **Evidence**: Abar and Bbar come from equation (2) and the zero-order hold (P2, P5), as section 3 initialises them. The readout is solved in closed form (readouts.py lines 262 to 279; the RFF readout, lines 396 to 405), so the paper's optional equation-(3) initialisation of W_m does not arise; the MLP readout (in no study grid) starts from PyTorch's default initialisation, seeded (_readout_mlp.py line 103). The remaining initialisers (e_m = 0, Xavier-normal W_x and W_h, LeCun-uniform e_x and e_h) belong to components the model omits (P7, P8); theta's choice is J7's.

### P11 -- Training by backpropagation through time

- **Verdict**: DELIBERATE-OMISSION. **Grade**: HIGH. PR-6.2 clause 3: L4's C5 ladder measures it for E2 through rungs 4 to 7, which train through the memory (the plan's C5: backpropagation through time is not a rung); rungs 3 and 3' measure the solver and the paper's training regime, which the plan credits to the solver and the regularisation regime, not to E2 (on the study's data the regularisation regime decides cv_r2, its D). The study measured the readout's regularisation (C.1, C.2, D, E), not training through time.
- **Paper**:
  - paper, section 3, page 3 (extracted text, line 173): `We use the Adam optimizer [20] with default hyperparameters, monitor`
  - paper, section 4, page 6 (extracted text, line 360): `using backpropagation to learn their coupling`
  - paper, abstract, page 1 (extracted text, line 25): `Backpropagation through the ODE solver allows each`
- **Code**:
  - juniper_recurrence_model/units/lmu_varstep.py:176: `The memory matrices are never differentiated (C1-clean)`
  - juniper_recurrence_model/readouts.py:279: `self._coef, *_ = np.linalg.lstsq(self._design(M, extra), y, rcond=None)`
  - juniper_recurrence_model/_readout_mlp.py:139: `opt = torch.optim.Adam(net.parameters(), lr=self.lr, weight_decay=self.weight_decay)`
- **Design record**:
  - notes/JUNIPER_2026-06-14_JUNIPER-RECURRENCE_MODEL-DETAILED-DESIGN.md:423: `` no BPTT through the memory at all, since `A`/`B` are fixed. ``
  - notes/JUNIPER_2026-06-15_JUNIPER-RECURRENCE_WS4-MODEL-BUILD-PLAN.md:96: `- **Readout**: closed-form least squares (optionally L2-regularized ridge) from`
- **Evidence**: Nothing is trained through time: no trained parameter sits upstream of the memory (P8, P9), the readout sees only the readout-step state, and it is solved in closed form (minimum-norm least squares, or ridge or GCV on the train-fold-standardised block; the RFF readout likewise). Only the optional MLP readout uses Adam (with weight decay and validation early stopping), on that one step. The paper trains end to end with Adam on unpenalised loss and keeps the best-validation model (section 3). The design record omits backpropagation through time deliberately (detailed design section 5.2) and makes the closed-form readout the single trained surface (WS4 plan section 3).
- **Where the study measured it**: C.1; C.2; Part D; Part E (the readout's regularisation, not BPTT).
- **Routes to**: E2 (PR-6.4).

### P12 -- The choice of d and theta per task (sections 3.1 to 3.3)

- **Verdict**: FAITHFUL. **Grade**: n/a. FAITHFUL: the code leaves d and theta to the caller per task, as the paper does.
- **Paper**:
  - paper, section 3, page 3 (extracted text, line 167): `time-scale θ is initialized based on prior knowledge of the task`
  - paper, section 3.1, page 4 (extracted text, line 207): `100 dimensions for the memory.`
  - paper, section 3.1, page 4 (extracted text, line 232): `The LMU solves this task near-perfectly, since θω = 10`
  - paper, section 3.2, page 5 (extracted text, line 273): `We set θ = 784 s with ∆t = 1 s`
  - paper, section 3.3, page 6 (extracted text, line 334): `We set θ = 4 time-steps, and`
  - paper, section 3.3, page 6 (extracted text, line 335): `did not try any other values of θ or d`
- **K0 (abr/keras-lmu, branch `paper`, 16ff3d40)**:
  - K0 experiments/capacity.ipynb cell 2 line 60: `theta=sequence_length / self.data_length_factor - 0.5,  # nengolib/issues/169`
  - K0 experiments/psMNIST-standard.ipynb cell 6 line 5: `order=256,`
  - K0 experiments/psMNIST-standard.ipynb cell 6 line 6: `theta=n_pixels,`
- **Code**:
  - juniper_recurrence_model/model.py:93: `d: int = 16`
  - juniper_recurrence_model/model.py:180: `theta = float(np.median(np.sum(np.asarray(window_dt, dtype=float), axis=1)))`
  - juniper_recurrence/routers/crossval.py:100: `d = req.d if req.d is not None else settings.default_d`
  - juniper_recurrence/routers/crossval.py:101: `theta = req.theta if req.theta is not None else settings.default_theta`
- **Design record**:
  - notes/JUNIPER_2026-06-14_JUNIPER-RECURRENCE_MODEL-DETAILED-DESIGN.md:296: `` `d ≈ 4…64` ``
- **Evidence**: d and theta are per-model hyperparameters the caller sets per task, as the paper sets them per task; the model's defaults are d 16 and theta the median window span (J7). The paper sets theta to the sequence its task summarises (section 3.1: T steps, which K0's notebook sets to T - 0.5 for the drive's alignment; section 3.2: 784, the pixel count; section 3.3: 4 steps, untuned) and chooses d against theta omega (section 3.1: theta omega = 10, much less than d = 100). The study ran d 1 to 32, and theta data-driven (44 calendar days at look-back 32, 91 at look-back 64: its F.2) or pinned from 3 to 365 days (C.2, F.2). What that operating point means against the paper's theta omega/d is the lead in derivations.regime (not a code difference).
- **Line L0-N's checks**: N6, N7.
- **Rule fixed before N6, N7's result**: the operating-regime lead (derivations.regime) is an order-of-magnitude reading of the paper's O(theta omega/d); N6 measures the reconstruction error against theta omega/d and N7 tabulates each study cell's theta and d. It decides no verdict here; it is passed to L2 and E3.
  - **Result**: N7 (n7_operating_points.json): 44 datasets, gaps of 1, 2, 3 or 4 calendar days, 97 (d, theta, look-back) tables and 276 distinct (d, dt, theta) points. N6: at theta omega 8 the memory resolves the signal at neither d 8 nor d 12 (reconstruction error about 0.8).
  - **Decision**: FAITHFUL stands; the lead passes to L2 and E3 with N7's tables.
- **Where the study measured it**: C.2 (theta 5 to 365 and d 1 to 32 at RFF ridge 1.0: no trend); F.2 (volatility: d optimum in 2 to 8; theta plateau 10 to 63 days).

### P13 -- Section 4's characteristics: linear-nonlinear processing; the d against n trade-off; optimality, uniqueness and the perturbation result; scalability to d = 10,240

- **Verdict**: DELIBERATE-OMISSION. **Grade**: HIGH. PR-6.2 clause 3 (P13a): the coupling's cost is what L4's C5 rungs 5 to 7 measure for E2. P13d is outside the study's operating points (d <= 32).
- **Paper**:
  - paper, section 4, page 6 (extracted text, line 357): `Linear units maximize the information capacity of dynamical sys`
  - paper, section 4, page 6 (extracted text, line 365): `d and n can be set independently to trade storage for parameters`
  - paper, section 4, page 6 (extracted text, line 374): `we reran the psMNIST benchmark with the diagonals of Ā perturbed by`
  - paper, section 4, page 7 (extracted text, line 398): `Equations 1 and 2 have been scaled to d = 10,240 to accurately maintain information`
- **Code**:
  - juniper_recurrence_model/model.py:271: `"n_units": 0,`
  - juniper_recurrence_model/units/lmu_varstep.py:58: `Practical range ~4..64;`
  - juniper_recurrence_model/units/lmu_varstep.py:112: `lam, V = np.linalg.eig(A)`
- **Design record**:
  - notes/JUNIPER_2026-06-14_JUNIPER-RECURRENCE_MODEL-DETAILED-DESIGN.md:201: `The full LMU cell couples this linear memory to a (small) nonlinear hidden state`
  - notes/JUNIPER_2026-06-14_JUNIPER-RECURRENCE_MODEL-DETAILED-DESIGN.md:356: `` **Keep `d ≲ 64`.** ``
  - notes/JUNIPER_2026-06-14_JUNIPER-RECURRENCE_MODEL-DETAILED-DESIGN.md:531: `` | Eigenvector conditioning at large `d` | Low | `d ≲ 64`; Padé scaling-squaring fallback (§3.6) | ``
- **Evidence**: Section 4's linear-nonlinear coupling and its d against n trade-off presuppose n nonlinear hidden units trained by backpropagation; the model has none (n_units 0), by the design record's choice (P7, P11). Optimality and uniqueness are properties of (A, B) and the shifted Legendre basis, which the model inherits (P2, P3). The perturbation result has no code counterpart, but it bears on J2: the paper's own LMU degraded when Abar's diagonal was perturbed by 1e-3 and fell to chance at 1e-2 (psMNIST, theta 784 steps), and the eigen route's rounding error is such a perturbation. Scalability: the paper reaches d = 10,240 with an O(d) realisation that exploits (A, B)'s structure (its Figure 6); the eigen route is confined to d up to about 64 by the design record (sections 3.6 and 7.2), which names a scaling-and-squaring fallback for larger d that the code does not implement (the code also does not refuse d > 64: J11c).
- **Line L0-N's checks**: N1, N2, N3.
- **Routes to**: E2 (PR-6.4).

| Sub-item | What | Verdict | Note |
| --- | --- | --- | --- |
| P13a | linear-nonlinear processing; the d against n trade-off | DELIBERATE-OMISSION | no hidden units (n = 0): P7, P11; detailed design section 2.2; D-WS4-1 |
| P13b | optimality and uniqueness | FAITHFUL | inherited from P2 and P3: N1 passes and N2 passes the paper's mathematics exactly |
| P13c | the perturbation result | n/a (no code counterpart) | the model does not perturb Abar. Context for J2: the eigen route's step-matrix error at the study's d 32 is 0.11 normwise (N3), against the paper's additive 1e-3 (sub-optimal) and 1e-2 (chance) on Abar's diagonal; the measures differ, so this is context, not a measurement |
| P13d | scalability to d = 10,240 | DELIBERATE-OMISSION | d limited to about 64 by the design record (sections 3.6, 7.2); the O(d) realisation is not implemented, and neither is the fallback section 3.6 names for larger d (Pade scaling-and-squaring of M dt, with a documented error bound): the record planned large-d support there rather than omitting it, so that gap is the code against the design record, outside the study's d (at most LOW; result review, lane A) |

### P14 -- Stacking layers (section 3.3)

- **Verdict**: UNDOCUMENTED-DEVIATION. **Grade**: HIGH. PR-6.2 clause 3: an omission whose cost L5 must measure for E2: T2.1 runs K1 in the paper's four-layer Mackey-Glass configuration against the model's readouts (the plan's Part 10); L4's C5 has no stacking rung. Not measured by the study.
- **Paper**:
  - paper, section 3.3, page 6 (extracted text, line 332): `Each model stacks 4 layers and contains`
  - paper, section 2, page 3 (extracted text, line 123): `Each layer maintains its own hidden state and`
- **Code**:
  - juniper_recurrence_model/model.py:150: `trajectory = self._memory.rollout_batch(X, dt)`
  - juniper_recurrence_model/model.py:268: `{"src": "memory", "dst": "output", "recurrent": False},`
- **Design record**:
  - notes/JUNIPER_2026-06-14_JUNIPER-RECURRENCE_MODEL-DETAILED-DESIGN.md:201: `` Memory order `d` is the single principled capacity knob ``
  - notes/JUNIPER_2026-06-15_JUNIPER-RECURRENCE_WS4-MODEL-BUILD-PLAN.md:67: `**D-WS4-3 — Standalone scope.**`
- **Evidence**: One memory stage feeds the readout; there is no second LMU layer and no way to configure one. The paper stacks four layers only in its Mackey-Glass model (section 3.3), its one forecasting task; its capacity and psMNIST models are single layers. No design-record citation addresses stacking LMU layers: the nearest, 'Memory order d is the single principled capacity knob' (detailed design section 2.2), concerns how capacity grows, not depth, and D-WS4-3 defers a grown-cascade form, a different construction. So no citation makes the omission deliberate (PR-6.1); it omits a component of the paper's architecture for that task: E2 by PR-6.4.
- **Routes to**: E2 (PR-6.4).

### J1 -- The variable-step zero-order hold (Approach C)

- **Verdict**: EXTENSION. **Grade**: HIGH. PR-6.2 clause 1: at the study's operating points the gap varies (1, 3 and 4 calendar days and more: N7's dt distribution), and a 3-day step's Abar and Bbar differ from the unit step's by an O(1) factor, so the memory differs from a one-step-per-session discretisation at every weekend and holiday step. Its effect on skill was not isolated by the study (no fixed-step arm); the time unit itself is J8's.
- **Paper**:
  - paper, section 2, page 2 (extracted text, line 110): `adapt their internal time-steps [9].`
  - paper, section 3.2, page 5 (extracted text, line 273): `We set θ = 784 s with ∆t = 1 s`
- **Code**:
  - juniper_recurrence_model/units/lmu_varstep.py:14: `Approach C — the irregular-Δt win.`
  - juniper_recurrence_model/units/lmu_varstep.py:16: ``` evaluate them at the *actual* per-step gap ``dt_k`` ```
  - juniper_recurrence_model/units/lmu_varstep.py:121: `z = self.lam * (dt / self.theta)`
  - juniper_recurrence_model/units/lmu_varstep.py:226: `z = lam * (dt[:, k][:, None] / self.theta)`
- **Design record**:
  - notes/JUNIPER_2026-06-14_JUNIPER-RECURRENCE_MODEL-DETAILED-DESIGN.md:275: `` the only change for irregular sampling is to evaluate them at the actual gap `Δt_k` ``
  - notes/JUNIPER_2026-06-15_JUNIPER-RECURRENCE_WS4-MODEL-BUILD-PLAN.md:145: `the per-step ZOH gap`
- **Evidence**: Each step's Abar and Bbar are the zero-order hold of equation (1) over that step's real gap (lines 121 and 226); at a constant gap this is the paper's fixed-step zero-order hold (P5), so nothing the paper defines changes, and the design record documents it (detailed design sections 2.4 and 3.2; WS4 plan sections 4 and 6). The paper's steps are uniform per task (section 3.2: dt = 1 s); its 'adapt their internal time-steps [9]' refers to learned steps, not irregular sampling.
- **Line L0-N's checks**: N3, N4, N7.

### J2 -- The eigendecomposition's numerics (juniper-recurrence#248)

- **Verdict**: DEFECT. **Grade**: HIGH. PR-6.2 clause 1: the memory differs beyond the ADEQUATE gate at the study's d 24 and d 32 cells and, per column, at 89 of its d 16 cells (G1); clause 2: N8's statement-change rule (PR-6.5) finds study statements changed (E.2 and 13 group means; F.2's AAPL mean by this line's reading), though no A.6 outcome, no sign of cv_r2 and no d trend's argmax changes.
- **Paper**:
  - paper, section 3, page 3 (extracted text, line 166): `Equation 2 and ZOH are used to initialize the weights of the memory cell (Ā, B̄)`
- **Code**:
  - juniper_recurrence_model/units/lmu_varstep.py:112: `lam, V = np.linalg.eig(A)`
  - juniper_recurrence_model/units/lmu_varstep.py:116: `self.Vinv = np.linalg.inv(V)`
  - juniper_recurrence_model/units/lmu_varstep.py:127: `return Abar.real, Bbar.real`
  - juniper_recurrence_model/units/lmu_varstep.py:223: `dtype=np.complex128`
  - juniper_recurrence_model/units/lmu_varstep.py:233: `.real.transpose(0, 2, 1)`
  - juniper_recurrence_model/units/lmu_varstep.py:58: `Practical range ~4..64;`
  - juniper_recurrence_model/units/lmu_varstep.py:59: ``` the eigenvector matrix of ``A`` becomes ill-conditioned for large ``d``. ```
- **Design record**:
  - notes/JUNIPER_2026-06-14_JUNIPER-RECURRENCE_MODEL-DETAILED-DESIGN.md:356: `` **Keep `d ≲ 64`.** ``
  - notes/JUNIPER_2026-06-14_JUNIPER-RECURRENCE_MODEL-DETAILED-DESIGN.md:531: `` | Eigenvector conditioning at large `d` | Low | `d ≲ 64`; Padé scaling-squaring fallback (§3.6) | ``
  - notes/JUNIPER_2026-06-24_JUNIPER-RECURRENCE_FULL-AUDIT.md:225: `batched rollout matches the single-sequence oracle to ~1e-13.`
- **Evidence**: The step matrices and the rollout are formed through one eigendecomposition of the non-normal A (np.linalg.eig, then inv(V): lines 112 to 117), whose eigenvector matrix's conditioning grows with d (cond(V) 3.4e3 at d 8, 1.1e8 at d 16, 4.0e12 at d 24, 8.5e14 at d 32: N3); .real discards whatever imaginary residue rounding leaves (lines 127 and 233). The design record knows the risk (R-Delta-t-5: 'Keep d <~ 64') and grades it Low; the docstring calls d 4 to 64 practical. The full audit's 'batched rollout matches the single-sequence oracle to ~1e-13' compares two paths that share V and V^-1: a consistency check, not a correctness check (row X4). N3 graded the step matrices against an extended-precision reference, N4 the rollout (normwise and per column), G1 every study cell on its own inputs, and N8 recomputed every DEFECT cell with the reference memory.
- **Line L0-N's checks**: N3, N4, N6, N7, N8.
- **Rule fixed before N3, N4, N8's result**: Verdict: DEFECT if N3 or N4 grades DEFECT (a normwise relative error above 1e-6, or a graded column's signal-relative error above 1e-6) at any d the code documents as practical (4 to 64, lmu_varstep.py line 58) or at any (d, theta, dt) of a study cell (N7, cell_grades.json); otherwise FAITHFUL (within the gates). Grade (PR-6.2): HIGH if DEFECT at a (d, theta, dt) of a study cell, or if N8's PR-6.5 rule finds a study statement changed; MEDIUM if above 1e-12 but within 1e-6 at a study cell, or DEFECT only outside the study's cells but at d <= 64; LOW if above 1e-12 only outside the study's cells and within 1e-6 at every d <= 64; a DEFECT at d 100 alone (outside the documented range) is LOW.
  - **Result**: N3 (n3_step_matrices.json): FAITHFUL to d 8, ADEQUATE d 9 to 19, DEFECT from d 20 (1.3e-6), 2.2e-4 at d 24, 9.5e-2 at d 32, 0.65 at d 64; at the study's 276 (d, dt, theta) points d 24 2.4e-4 and d 32 0.11 (DEFECT), d 16 5.5e-9 and d 12 1.8e-11 (ADEQUATE), d <= 8 FAITHFUL. N4 (n4_rollout.json): normwise DEFECT from d 19 (3.2e-4 at d 24, 0.21 at d 32), per column from d 8 (the constant 28.69 channel: 1.4e-6 at d 8, 1.5e-3 at d 16). G1 (cell_grades.json): 137 of the study's 1,004 cells DEFECT (674 of 4,960 records): every d 24 and d 32 cell, and 89 d 16 cells on near-constant columns (total_shares, cost_basis, week52_low, week52_high). N8 (n8_recompute.json): all 674 records reproduced bit for bit, then recomputed with the reference memory; PR-6.5 finds study statements changed (F.2's AAPL d 32 mean -0.0108 to +0.0019 (changed by this line's reading only: under PR-6.5 (b)'s count-or-direction test it holds); E.2's clamp-trio worst row becomes d 32 at -316.7 (the clamp readout's blow-up on the reference memory), so 'beat the pair on every d' holds on 9 of 10 d rows (13 of E.2's 20 rows; every theta row unchanged); 13 of the affected 12-dataset means move beyond the margin (12 worse on the reference memory, one better: E.1's null_abstain at theta 5); 42 cells change, 23 by rule (c) and 19 by the blow-up rule); no A.6 outcome flips and no cv_r2 or pooled R2 crosses 0.
  - **Decision**: Verdict DEFECT (N3 and N4 grade DEFECT inside d 4 to 64 and at study cells). Grade HIGH, on two clauses: DEFECT at the (d, theta, dt) of study cells (clause 1), and N8's rule finds study statements changed (clause 2).
- **Where the study measured it**: C.2 and F.2 (the d sweeps, to d 32); Part E (the S4/S4b grids g04, g05); C.3 (mechanism 1's constant-column rounding level: J6c).
- **Routes to**: E1 (PR-6.4: a DEFECT graded HIGH, or N3 or N4 DEFECT at a study cell, makes E1's presence SUPPORTED).
- **Issue**: juniper-recurrence#248, with the extension in tmp/reeval/l0p/ISSUES_TO_FILE.md item 1 (from line L0-N's draft) and the near-constant-column finding as item 2 (a comment on #245).

### J3 -- One memory per feature with shared A, B, theta and an identity read-in (D-WS4-1)

- **Verdict**: EXTENSION. **Grade**: HIGH. PR-6.2 clause 1: the readout's inputs are F separate memories, not one memory of a learned drive, at every operating point. Measured in part by the study: fewer raw inputs (Part D: under linear/gcv, close only -0.0274 against all 15 -0.2162) and d (C.2, F.2); the plan's E6 sets the dimension F d against the fold sizes.
- **Paper**:
  - paper, section 6, page 8 (extracted text, line 497): `proposed a single memory cell per layer, but in theory one can have multiple independent memory`
  - paper, section 3.1, page 4 (extracted text, line 201): `encoders eh and em , set ex = 1, and set the`
- **Code**:
  - juniper_recurrence_model/units/lmu_varstep.py:168: ``` Rolls ``F`` independent input channels through this *same* fixed LMU memory ```
  - juniper_recurrence_model/units/lmu_varstep.py:171: `this is the per-feature identity`
  - juniper_recurrence_model/model.py:152: `reshape(n, n_features * self.d)`
- **Design record**:
  - notes/JUNIPER_2026-06-15_JUNIPER-RECURRENCE_WS4-MODEL-BUILD-PLAN.md:59: `**D-WS4-1 — Per-feature identity read-in.**`
  - notes/JUNIPER_2026-06-15_JUNIPER-RECURRENCE_WS4-MODEL-BUILD-PLAN.md:94: `` - **Memory**: `F` parallel order-`d` memories sharing one fixed eigendecomposition ``
- **Evidence**: F memories, one per input feature, share A, B and one theta, and the readout sees their concatenation, F d columns (240 at the default d 16 on the study's 15 inputs). The paper has one memory per layer, driven by a learned projection, and sketches several independent memories on different time-scales only as future work (section 6). Each memory alone is section 3.1's LMU-0 read-in (e_x = 1); the missing trained read-in is P8's, and one shared theta is a narrower form of section 6's sketch. Documented by D-WS4-1.
- **Where the study measured it**: Part D (feature_subset); C.2, F.2 (d).

### J4 -- The readout at the last valid step (_readout_index) and the gather in _memory_block

- **Verdict**: FAITHFUL. **Grade**: n/a. FAITHFUL (N5).
- **Paper**:
  - paper, section 3.2, page 5 (extracted text, line 270): `The hidden state is projected to`
- **Code**:
  - juniper_recurrence_model/model.py:128: `Per-sample index of the readout step (the last valid step, many-to-one).`
  - juniper_recurrence_model/model.py:130: `np.asarray(seq_lengths, dtype=int) - 1`
  - juniper_recurrence_model/model.py:137: `return np.full(n, n_steps - 1, dtype=int)`
  - juniper_recurrence_model/model.py:152: `return trajectory[np.arange(n), idx].reshape(n, n_features * self.d)`
- **Design record**:
  - notes/JUNIPER_2026-06-15_JUNIPER-RECURRENCE_WS4-MODEL-BUILD-PLAN.md:147: `equities_seq is many-to-one (final valid step)`
- **Evidence**: The readout reads the state at each window's last valid step (seq_lengths - 1, clipped; else the last true readout_mask step; else T - 1) and flattens it feature-major to F d columns. A many-to-one read at the end of the sequence is the paper's psMNIST pattern (the final hidden state is projected to the softmax). What the state at that step holds is P4's deviation. N5 checks the gather exactly against an independent per-window, per-feature indexing of the same trajectory.
- **Line L0-N's checks**: N5.
- **Rule fixed before N5's result**: FAITHFUL stands if the gather equals the independent indexing exactly; any mismatch is a DEFECT graded HIGH (it would misassign memory columns at every operating point: PR-6.2 clause 1).
  - **Result**: N5 (n5_drive_timing.json): the gather equals an independent per-window, per-feature indexing of the same trajectory exactly.
  - **Decision**: FAITHFUL stands.

### J5 -- The target_dt side channel and the bias (D-WS4-2)

- **Verdict**: EXTENSION. **Grade**: HIGH. PR-6.2 clause 1: an extra readout input at every operating point, beyond any numeric gate. Not isolated by the study (no arm without target_dt).
- **Paper**:
  - paper, section 2, page 3 (extracted text, line 152): `and bias terms may also be considered for more challenging`
- **Code**:
  - juniper_recurrence_model/model.py:15: ``` D-WS4-2 — ``target_dt`` as a readout feature. ```
  - juniper_recurrence_model/model.py:159: `return horizon[:, None]`
  - juniper_recurrence_model/readouts.py:116: `np.concatenate([block, extra, np.ones((n, 1))], axis=1)`
  - juniper_recurrence_model/readouts.py:123: `never regularise the bias column`
  - util/ad-hoc/2026-12-01_lmu_equities_harness.py:717: `uses_target_dt = "target_dt" in aux`
- **Design record**:
  - notes/JUNIPER_2026-06-15_JUNIPER-RECURRENCE_WS4-MODEL-BUILD-PLAN.md:64: `` **D-WS4-2 — `target_dt` as a readout feature.** ``
  - notes/JUNIPER_2026-06-15_JUNIPER-RECURRENCE_WS4-MODEL-BUILD-PLAN.md:87: `Φ = [ M | target_dt | 1 ]`
- **Evidence**: The readout's design matrix is [transform(M) | target_dt | 1]: a linear column for the forecast horizon (calendar days from the window's end to the target) and an unpenalised bias, both after any nonlinearity. The paper has neither a horizon input nor a bias (section 2 lists bias terms as a possible variant; K0's cell at 16ff3d40 has none). The study's equities datasets carry target_dt, so every study cell had the column (its A.2; the study harness, line 717). Documented by D-WS4-2 and the WS4 plan's section 3.
- **Where the study measured it**: A.2.

### J6 -- The readouts: linear and RFF in closed form, the optional torch MLP by Adam

- **Verdict**: DEFECT. **Grade**: HIGH. PR-6.2 clause 1 (J6b, J6c): at study operating points the returned fit's predictions differ from the documented null model's by orders of magnitude (C.3: -3.9e13 against -0.00017); measured by the study (C.3; Part E's null_abstain and const_guard prototypes). J6a's regularisation regime also decides cv_r2 on the study's data (C.1, C.2, D, E: clause 1), and L4's C5 rungs 3 and 3' measure it.
- **Paper**:
  - paper, section 3, page 3 (extracted text, line 173): `We use the Adam optimizer [20] with default hyperparameters, monitor`
  - paper, section 3.1, page 4 (extracted text, line 234): `In fact, the LMU does not even need to be trained for this task`
- **Code**:
  - juniper_recurrence_model/readouts.py:205: `return _GCVSelection(coef=coef, ridge=best_lam`
  - juniper_recurrence_model/model.py:82: `abstains as the null model`
  - juniper_recurrence_model/readouts.py:142: `is an abstention.`
  - juniper_recurrence_model/readouts.py:166: `abstains (train r² ≈ 0);`
  - juniper_recurrence_model/readouts.py:200: `null_model = bool(gcv_null < best_gcv)`
  - juniper_recurrence_model/readouts.py:128: `Zero-variance columns get std=1 (no NaN).`
  - juniper_recurrence_model/readouts.py:131: `std = np.where(std > 0.0, std, 1.0)`
  - juniper_recurrence_model/readouts.py:279: `self._coef, *_ = np.linalg.lstsq(self._design(M, extra), y, rcond=None)`
  - juniper_recurrence_model/readouts.py:268: `_standardize_fit(M)  # W5.8 (B): train-fold statistics`
  - juniper_recurrence_model/readouts.py:391: `d_out = min(self.n_features_out, n)`
  - juniper_recurrence_model/_readout_mlp.py:139: `opt = torch.optim.Adam(net.parameters(), lr=self.lr, weight_decay=self.weight_decay)`
  - juniper_recurrence/settings.py:210: `abstains instead (-0.195, lambda at the grid ceiling,`
  - juniper_recurrence/settings.py:213: `default_ridge: float | Literal["gcv"] = "gcv"`
- **Design record**:
  - notes/JUNIPER_2026-06-15_JUNIPER-RECURRENCE_WS4-MODEL-BUILD-PLAN.md:96: `- **Readout**: closed-form least squares (optionally L2-regularized ridge) from`
  - notes/JUNIPER_2026-06-14_JUNIPER-RECURRENCE_MODEL-DETAILED-DESIGN.md:298: `` | readout (memory `m` → output) | **Trained** (linear; optionally a small nonlinear hidden layer). | ``
- **Evidence**: The readout forms are documented additions (J6a). J6b is a DEFECT by PR-6.1's first clause (the code implements W5.9's ratified 'the grid ceiling is to be reported, not raised', notes/JUNIPER_2026-10-03_JUNIPER-RECURRENCE_EQUITIES-END-TO-END-AUDIT-AND-DEVELOPMENT-PLAN.md, accepted 2026-10-18; but that record, which reads a null-model selection as train r2 ~ 0, and the docstrings present the returned fit as the abstention, which out of support it is not, so what the code returns, not only a sentence, is other than its documentation states; the competing DOC-DEFECT reading needs the code not wrong): when GCV's intercept-only value beats every grid point, the code returns the fit at the grid's ceiling (readouts.py lines 193 to 205), while its documentation says that fit 'is an abstention' (line 142) and 'abstains (train r2 ~ 0)' (line 166), and that the readout 'abstains as the null model' (model.py line 82). The study measured the difference: in fold 0 at theta 21 (AAPL 2017-2024, look-back 64) the returned fit scored r2 -3.9e13 with null_model true, against -0.00017 for the intercept-only model (its C.3). J6c is the mechanism that drove the eval rows there out of support. Part of the study's measurement of R2's prototype (Part E, null_abstain) ran on a memory the eigen route corrupted: N8 moves E.1's null_abstain row at d 16, theta 5 from -3.3e11 as run to -0.42 with the reference memory (J2), the only one of the nine moved d 16 means that improves: S1's theta 5 row without the prototype goes from -3.3e11 to -1.1e27 (result review). The defect lies in the readout, not the memory; PR-6.4's letter counts it toward E1's presence (a DEFECT row graded HIGH), as the plan's E1 row does (a Juniper item the code gets wrong, graded HIGH; its prior names the study's C.3 fixes): the result review (lane L) confirms that reading. The app repeats the claim and makes GCV the linear readout's default (settings.py lines 208 to 213). The defect is generic, not confined to C.3's fold: on study-shaped synthetic designs (15 channels, d 16, 189 and 1,000 training windows, a pure-noise target) all 12 linear GCV fits report null_model true at lambda 1e3 yet score train r2 0.063 to 0.207 and out-of-sample R2 -0.015 to -2.17 against the train mean, where an abstention scores about 0, while the RFF readout's null-model fits do abstain (train r2 at most 7e-4) (result review, lane L: its GCV check, whose outputs are archived as reports/2026-12-03_lmu-skill-reevaluation/validation/l0-review/lane-L_l0r_lane_l_gcv.json and lane-L_l0r_lane_l_gcv_summary.json).
- **Where the study measured it**: C.1; C.2; C.3 (the GCV blow-up, mechanisms 1 to 3); Part D; Part E (S4/S4b: clamp, const_guard, null_abstain).
- **Routes to**: E1 (PR-6.4: a DEFECT row graded HIGH makes E1's presence SUPPORTED; no factor of PR-6.6, which measures the MEMORY and ALIGNMENT main effects, measures its share: adding the readout's correction, the intercept-only fit when GCV prefers it, as a factor or an arm is an amendment candidate for L5's pre-registration, post hoc, by the result review; the pre-registration is not edited).
- **Issue**: juniper-recurrence#246 (R2) and #245 (R1), the adjacent arc's.

| Sub-item | What | Verdict | Note |
| --- | --- | --- | --- |
| J6a | the readout forms: minimum-norm least squares; ridge and GCV on the train-fold-standardised block; RFF with D = min(256, n); the optional MLP by Adam with weight decay and validation early stopping | EXTENSION | documented: WS4 plan section 3; detailed design section 3.4; DP-3 for RFF and MLP (JUNIPER_2026-06-20_JUNIPER-RECURRENCE_DP3-READOUT-SPECTRUM-DESIGN.md). The linear readout's form is section 3.1's linear output layer (LMU-0's W_m), fitted in closed form instead of by Adam (P11). |
| J6b | the null-model abstention: the code returns the ceiling-lambda fit where its documentation says the readout abstains as the null model | DEFECT | readouts.py lines 142, 166, 193 to 205; model.py line 82; measured by the study's C.3 (-3.9e13 against -0.00017) and Part E (null_abstain at theta 21: -6.5e11 to -0.35); juniper-recurrence#246 (R2) |
| J6c | the documented treatment of a constant column ('Zero-variance columns get std=1') is applied only when the standard deviation is exactly 0, so a memory column constant up to rounding is standardised by its rounding noise | EXTENSION | not a DEFECT by PR-6.1: the code does what its docstring states (a std is replaced only when exactly 0, as 'Zero-variance columns get std=1 (no NaN)' says, the guard's stated purpose being 0/0), no document claims more and the paper has no standardisation; it is the documented train-fold standardisation (DP-3; W5.8 (B)) acting on a near-constant column, and the mechanism of J6b's measured blow-up. readouts.py lines 128 and 131 (with J6b): eval rows land 4e9 to 2e10 sigma out of support where the feature moves (the study's C.3 mechanism 1); the rounding level is J2's (N7's constant-column table); juniper-recurrence#245 (R1) |

### J7 -- The theta default, its units and the declared time_unit

- **Verdict**: DEFECT. **Grade**: LOW. J7c is a DEFECT by the result review (lane L): the false declaration is emitted by code (describe_topology()'s meta, model.py line 275; the serializer's meta) because the app never passes the unit, against the model's docstring (model.py line 87) and the design record (detailed design section 6.1), so PR-6.1's DOC-DEFECT condition (the code is not wrong) fails. LOW: computed metadata, no number the memory, readout or drive uses changes (PR-6.2's LOW). J7a and J7b are FAITHFUL.
- **Paper**:
  - paper, section 3, page 3 (extracted text, line 167): `time-scale θ is initialized based on prior knowledge of the task`
  - paper, section 3.2, page 5 (extracted text, line 273): `We set θ = 784 s with ∆t = 1 s`
- **Code**:
  - juniper_recurrence_model/model.py:93: `time_unit: str = "steps"`
  - juniper_recurrence/_readout.py:112: `return LMURegressor(d=d, theta=theta, ridge=resolved_ridge)`
  - juniper_recurrence/_readout.py:120: `return LMURegressor(d=d, theta=theta, readout=spec)`
  - juniper_recurrence/_readout.py:136: `return LMURegressor(d=d, theta=theta, readout=spec_mlp)`
  - juniper_recurrence_model/model.py:87: ``` Declared real-time unit of ``dt`` / ``theta`` (carried in the topology meta). ```
  - juniper_recurrence_model/model.py:275: `"time_unit": self.time_unit,`
  - juniper_recurrence_model/units/lmu_varstep.py:102: ``` Memory window length, in the *same real-time units* as ``dt`` ```
  - juniper_recurrence_model/model.py:68: ``` ``None`` (default) resolves it data-drivenly at ``fit``: the median per-window total ```
  - juniper_recurrence_model/model.py:180: `theta = float(np.median(np.sum(np.asarray(window_dt, dtype=float), axis=1)))`
- **Design record**:
  - notes/JUNIPER_2026-06-14_JUNIPER-RECURRENCE_MODEL-DETAILED-DESIGN.md:198: `` θ sets the memory window in real-time units (the same unit as `dt`). ``
  - notes/JUNIPER_2026-06-14_JUNIPER-RECURRENCE_MODEL-DETAILED-DESIGN.md:445: `` `time_unit` declared once in `meta.json` (e.g. `"calendar_days"`) ``
  - notes/releases/RELEASE_NOTES_juniper-recurrence-model_v0.1.0.md:69: `` data-driven `theta` default (median per-window elapsed time) ``
- **Evidence**: J7a: theta is in the same units as dt (units/lmu_varstep.py line 102), as equation (5)'s dt/theta requires and as the paper states both (section 3.2: theta 784 s, dt 1 s). J7b: with theta unset, fit sets it to the median per-window elapsed time, the sum of each window's gaps (model.py line 180), which is the span the memory integrates (dt[0] is 0 and unused); the paper sets theta to the sequence its task summarises (sections 3.1 and 3.2), which this default reproduces in calendar time. The default is documented by the docstring and the model's 0.1.0 release notes, not by the design record. J7c: every app-built model declares time_unit 'steps', the constructor's default (model.py line 93), because the 0.8.1 app never passes it (_readout.py lines 112, 120 and 136; time_unit occurs nowhere in juniper_recurrence/), while its dt and theta are calendar days, as the design record says the unit should be declared (detailed design section 6.1). Metadata only: the memory uses dt/theta, so nothing it computes changes.
- **Line L0-N's checks**: N7.
- **Where the study measured it**: C.2 (theta); F.2 (theta).
- **Routes to**: E1 (PR-6.4: a DEFECT graded LOW; the HIGH DEFECTs J2 and J6 decide E1's presence).
- **Issue**: merged with line L3's describe_topology draft: tmp/reeval/l0p/ISSUES_TO_FILE.md item 6.

| Sub-item | What | Verdict | Note |
| --- | --- | --- | --- |
| J7a | theta's units: the same as dt's | FAITHFUL | lmu_varstep.py line 102; detailed design section 2.2 line 198 |
| J7b | the data-driven default: theta = the median per-window elapsed time | FAITHFUL | model.py lines 68 to 70 and 178 to 181; the paper's theta = the sequence the task summarises (sections 3.1, 3.2). With dt absent the fallback theta = T exceeds the unit-spaced span T - 1 by one step (model.py lines 149, 180), outside every study cell. The study measured theta: C.2 (no trend on returns), F.2 (volatility: plateau 10 to 63 days; the default 44 at look-back 32 inside it, 91 at look-back 64 past it) |
| J7c | the declared time_unit is 'steps' for every app-built model, while dt and theta are calendar days | DEFECT | model.py lines 87, 93, 275; _readout.py lines 112, 120, 136; confirmed by N7 (the app's factory builds the model with time_unit 'steps'; no app file mentions it) and by line L3's instrumented fit |

### J8 -- The time units: calendar days, with weekend and holiday gaps

- **Verdict**: EXTENSION. **Grade**: HIGH. PR-6.2 clause 1: against a session clock (one step per trading session) the memory differs at every weekend and holiday step; the plan's E3 names the time units. Not isolated by the study (no session-clock arm).
- **Paper**:
  - paper, section 3.2, page 5 (extracted text, line 273): `We set θ = 784 s with ∆t = 1 s`
- **Code**:
  - juniper_recurrence_model/data.py:15: ``` ``dt_{split}`` is ``(W, L)`` with ``dt[:, 0] == 0`` ```
  - juniper_recurrence_model/units/lmu_varstep.py:102: ``` Memory window length, in the *same real-time units* as ``dt`` ```
  - juniper_recurrence_model/units/lmu_varstep.py:121: `z = self.lam * (dt / self.theta)`
- **Design record**:
  - notes/JUNIPER_2026-06-14_JUNIPER-RECURRENCE_MODEL-DETAILED-DESIGN.md:450: `` For equities, `dt` = per-step elapsed calendar days (Fri→Mon = 3, holiday = 4). ``
- **Evidence**: Time is calendar time: a Friday-to-Monday step advances the memory three days and a holiday weekend four, so the memory decays over non-trading days, where the paper's steps are uniform, one observation per step. The design record chose it (OQ-7's irregular-dt requirement; detailed design sections 2.1 and 6.1).
- **Line L0-N's checks**: N7.

### J9 -- The input scale entering the memory (raw levels)

- **Verdict**: FAITHFUL. **Grade**: n/a. FAITHFUL: no difference from the paper's mathematics; the numerics pass to J2 (N4's per-column grades fail the gate in 89 of the study's d 16 cells, counted once, in J2) and the representation to E3.
- **Paper**:
  - paper, section 3.1, page 4 (extracted text, line 190): `band-limited to ω = 10 Hz`
- **K0 (abr/keras-lmu, branch `paper`, 16ff3d40)**:
  - K0 experiments/capacity.ipynb cell 2 line 29: `x[...] /= np.max(np.abs(x))`
- **Code**:
  - juniper_recurrence_model/model.py:150: `trajectory = self._memory.rollout_batch(X, dt)`
  - juniper_recurrence_model/units/lmu_varstep.py:232: `gain[:, :, None] * u[:, k - 1, :][:, None, :]`
- **Evidence**: The memory is driven by the inputs as given (model.py line 150), raw levels on the study's datasets (its A.2: 15 raw levels; market caps to 3.1e12 on the development datasets). Equation (1) is linear in u, so an input's scale scales its memory by the same factor, and the paper prescribes no input scale (its tasks' inputs are of order 1: K0's capacity input is normalised to max |x| = 1). Two consequences belong to other rows and lines: the numerics at large scale (the eigen route's error, magnified per column up to a feature's level-to-spread ratio) are J2's, graded per column by N4 (DEFECT from d 8 on a constant channel; every varying channel ADEQUATE at d 16) and in the study's cells by G1 (89 d 16 cells DEFECT per column on total_shares, cost_basis and the 52-week extremes); the representation (raw levels against scale-free inputs) is E3's, which the study measured (Part D: scale-free inputs reduce variance and never give return skill; F.1: raw inputs make linear/gcv fail on |r|, -0.9341 against +0.0772 for ret_range).
- **Line L0-N's checks**: N4, N7.
- **Where the study measured it**: A.2; Part D (scale-free inputs); F.1 (raw inputs on |r|).

### J10 -- The zero initial state, dt[0], the zero-gap padding and an interior zero gap

- **Verdict**: UNDOCUMENTED-DEVIATION. **Grade**: LOW. By the rule: the interior zero gap's handling is a difference in what the code computes that lies outside the study's operating points (PR-6.2's LOW).
- **K0 (abr/keras-lmu, branch `paper`, 16ff3d40)**:
  - K0 lmu/lmu.py:132: `self.state_size = (self.units, self.order)`
- **Code**:
  - juniper_recurrence_model/units/lmu_varstep.py:155: `m = np.zeros((self.d, 1))`
  - juniper_recurrence_model/units/lmu_varstep.py:223: `p = np.zeros((n, self.d, n_channels), dtype=np.complex128)`
  - juniper_recurrence_model/units/lmu_varstep.py:133: ``` ``dt[0]`` is unused (empty window); ```
  - juniper_recurrence_model/units/lmu_varstep.py:186: ``` ``dt == 0`` is a *no-op* step (the ```
  - juniper_recurrence_model/units/lmu_varstep.py:187: `memory is held and the step's drive is ignored), so padded tails past`
  - juniper_recurrence_model/units/lmu_varstep.py:158: `if dt[k] <= 0:`
  - juniper_recurrence_model/data.py:277: `if n_windows and np.any(dt[:, 0] != 0):`
- **Design record**:
  - notes/JUNIPER_2026-06-15_JUNIPER-RECURRENCE_WS4-MODEL-BUILD-PLAN.md:118: `` No `dt[:,0]` use (empty initial window); padded steps beyond `seq_lengths` contribute nothing ``
- **Paper**: silent on this item (a Juniper item).
- **Evidence**: Every window's memory starts at zero (lines 155 and 223); the paper is silent, and K0's cell defines no initial state, so Keras starts it at zero (each of the paper's sequences starts empty). dt[0] is unused and 0 by contract (data.py line 277). A zero gap is a no-op step (units/lmu_varstep.py lines 186 to 187), which is the exact zero-order hold of a zero-length interval (Abar(0) = I, Bbar(0) = 0), so padded tails past seq_lengths change nothing at the readout; at an interior zero gap the step's drive is u[k-1] (P4), so rollout_batch drops the earlier of two same-time observations, where rollout refuses the same input (units/lmu_varstep.py line 158). Each docstring states its behaviour; the padding is documented by the WS4 plan (section 4), the interior zero gap by no design record, so J10d, and with it the row, is an UNDOCUMENTED-DEVIATION (result review, lane A).
- **Line L0-N's checks**: N4, N7.
- **Rule fixed before N7's result**: LOW if no study cell's windows contain an interior zero gap (the difference lies outside the operating points; padding past the readout step changes nothing at the readout); HIGH if any does (PR-6.2 clause 1: an observation dropped at an operating point). N4 records the interior zero gap's handling.
  - **Result**: N7 (n7_operating_points.json): no interior zero gap in any split of the study's 44 datasets (gaps of 1, 2, 3 or 4 calendar days). N4: at an interior zero gap rollout_batch drops the preceding observation exactly (perturbing it by 1000 leaves the output unchanged); rollout refuses it.
  - **Decision**: LOW.
- **Routes to**: E3 (PR-6.4: at an interior zero gap it drops an observation, a change of the drive; none occurs in the study's data).

| Sub-item | What | Verdict | Note |
| --- | --- | --- | --- |
| J10a | the zero initial state | FAITHFUL | the paper is silent; K0 (a Keras RNN cell with no initial-state override) starts at zero |
| J10b | dt[0] unused, 0 by contract | EXTENSION | lmu_varstep.py line 133; data.py line 277; WS4 plan section 4 |
| J10c | zero-gap padding past seq_lengths | EXTENSION | a no-op step after the readout step; WS4 plan sections 4 and 6 |
| J10d | an interior zero gap drops the earlier of two same-time observations (rollout refuses it) | UNDOCUMENTED-DEVIATION | no design-record citation: the detailed design and the WS4 plan never mention an interior zero gap (WS4 section 4 covers dt[:,0] and padding only); only rollout_batch's docstring (lines 186 to 188) states the no-op step, and PR-6.1's EXTENSION needs the design record. The exact zero-order hold of a zero-length interval; no study cell holds one (N7), so LOW |

### J11 -- The docstrings' claims: 'HiPPO-LegT', 'Abar is a contraction', 'Practical range ~4..64', the trained read-in, and the notes they cite

- **Verdict**: DOC-DEFECT. **Grade**: NONE. Documentation only (PR-6.2's NONE) for J11b, J11d, J11e, J11f and J11g; J11a is FAITHFUL; J11c's false range is counted in J2 (DEFECT, HIGH).
- **HiPPO (Gu et al. 2020)**:
  - HiPPO, section 2.3, Theorem 1 (LegT), page 4 (extracted text, line 248): `Equation (1) proves the LMU update [71, equation (1)].`
  - HiPPO, Appendix D.1, the second scaling (extracted text, line 1720): `This is exactly the LMU update equation.`
  - HiPPO, Appendix C.3, 'Normalized dynamics' (extracted text, line 1470): `the LMU [71] used a different scaling. Appendix D.1 will recover the LMU by choosing`
- **Code**:
  - juniper_recurrence_model/units/lmu_varstep.py:95: ``` ``Abar`` is a contraction ```
  - juniper_recurrence_model/units/lmu_varstep.py:23: ``` only the read-in (features -> drive ``u``) and the readout ```
  - juniper_recurrence_model/units/lmu_varstep.py:24: `(memory -> output) are trained`
  - juniper_recurrence_model/units/lmu_varstep.py:94: ``` Stability is automatic for ``dt > 0`` because every eigenvalue has negative real ```
  - juniper_recurrence_model/units/lmu_varstep.py:11: `HiPPO-LegT operator (Gu et al. 2020)`
  - juniper_recurrence_model/units/lmu_varstep.py:53: `Legendre (HiPPO-LegT) state matrices`
  - juniper_recurrence_model/units/lmu_varstep.py:58: `Practical range ~4..64;`
  - juniper_recurrence_model/model.py:65: `Practical range ~4..64.`
  - juniper_recurrence_model/units/lmu_varstep.py:30: ``` ``notes/JUNIPER_RECURSE_DELTA_T_HANDLING_2026-06-05.md`` ```
  - juniper_recurrence_model/units/lmu_varstep.py:31: ``` ``notes/JUNIPER_RECURRENCE_MODEL_DETAILED_DESIGN_2026-06-14.md`` ```
  - juniper_recurrence_model/model.py:9: ``` ``notes/JUNIPER_RECURRENCE_WS4_MODEL_BUILD_PLAN_2026-06-15.md`` ```
  - juniper_recurrence_model/model.py:10: ``` ``notes/JUNIPER_RECURRENCE_DP3_READOUT_SPECTRUM_DESIGN_2026-06-20.md`` ```
  - juniper_recurrence_model/readouts.py:6: ``` ``notes/JUNIPER_RECURRENCE_DP3_READOUT_SPECTRUM_DESIGN_2026-06-20.md`` ```
  - juniper_recurrence_model/_readout_mlp.py:8: ``` ``notes/JUNIPER_RECURRENCE_DP3_READOUT_SPECTRUM_DESIGN_2026-06-20.md`` ```
  - juniper_recurrence_model/_readout_mlp.py:9: ``` ``notes/JUNIPER_DECISIONS_RATIFIED_2026-06-23.md`` ```
  - juniper_recurrence_model/units/lmu_varstep.py:15: `The only change needed for`
  - juniper_recurrence_model/units/lmu_varstep.py:170: `` evolves exactly as :meth:`rollout` ``
- **Design record**:
  - notes/JUNIPER_2026-06-14_JUNIPER-RECURRENCE_MODEL-DETAILED-DESIGN.md:188: `equivalently the HiPPO-LegT operator, Gu et al. 2020`
  - notes/JUNIPER_2026-06-14_JUNIPER-RECURRENCE_MODEL-DETAILED-DESIGN.md:357: `` `Ā` is a contraction; no blow-up. ``
  - notes/JUNIPER_2026-06-15_JUNIPER-RECURRENCE_WS4-MODEL-BUILD-PLAN.md:60: `No trained read-in projection`
- **Paper**: silent on this item (a Juniper item).
- **Evidence**: J11a: Gu et al. (2020) state HiPPO-LegT as dc/dt = -A c + B f with A_nk = (1/theta)(2n+1)(-1)^(n-k) for n >= k and (1/theta)(2n+1) for n <= k, and B_n = (1/theta)(2n+1)(-1)^n (Theorem 1, equation (1)): the paper's (A/theta, B/theta) with the sign of A absorbed, and their Appendix D.1 derives it with the scaling lambda_n = (2n+1)^(1/2)(-1)^n and says 'This is exactly the LMU update equation.' The docstring's claim is true of the paper it cites. The plan's lead (true only up to a diagonal change of basis and a factor 2 in theta) describes the S4 repository's code, transition('legt'), which uses HiPPO's orthonormal scaling (lambda_n = 1) and halves A and B: another normalisation of the same operator, not the statement cited. J11b: 'Abar is a contraction' is false in the Euclidean norm for every d >= 3 (derivations.contraction: the numerical abscissa of A is positive, so ||expm(A h)||_2 > 1 for small h > 0), and true only in the eigenvector-weighted norm ||V^-1 x||_2; stability (every eigenvalue's real part negative, so bounded states) holds and is what the sentence means to establish. J11c: the 'Practical range ~4..64' is false (N3 grades DEFECT from d 20, N4 from d 19): the code fails a gate inside its documented range, so the claim is counted in J2's DEFECT. J11d: the module docstring says the read-in is trained, but it is an untrained identity (rollout_batch's docstring, line 172; model.py lines 12 to 14; D-WS4-1). J11e: the five notes the docstrings cite by their pre-2026-07-04 names do not exist under those names (renamed by the notes naming convention; the targets are listed in the issue draft). J11f (result review, lane L): 'The only change needed for irregularly-sampled data is to evaluate them at the actual per-step gap' (lines 14 to 17; detailed design section 3.2, line 275) is false: the drive's pairing differs from equation (4)'s too (P4). J11g (result review, lane L): rollout_batch's 'Channel f of sequence i evolves exactly as rollout would' (lines 170 to 171) is false at an interior zero gap, which rollout refuses (line 158) and rollout_batch skips (lines 186 to 189), and beyond rounding at large d (N4: up to 3.8e-8 at d 16 and 1.06 at d 32; row X4).
- **Line L0-N's checks**: N3, N4.
- **Issue**: the merged docstring issue, tmp/reeval/l0p/ISSUES_TO_FILE.md item 5.

| Sub-item | What | Verdict | Note |
| --- | --- | --- | --- |
| J11a | 'the HiPPO-LegT operator (Gu et al. 2020)' | FAITHFUL | true of the cited paper (Theorem 1, equation (1); Appendix D.1); the plan's lead concerns the S4 code's normalisation; lead not confirmed |
| J11b | 'Abar is a contraction' | DOC-DEFECT | false in the 2-norm for d >= 3 (derivations.contraction, float64 and exact; a third path, L0-N's N3-contraction, agrees: numerical abscissa +0.655 at d 3, the largest 2-norm of expm(A h) 1.089 to 2.282 from d 3 to 64, every eigenvalue's real part negative); also the detailed design's section 3.6 (row X2) |
| J11c | 'Practical range ~4..64' for d | J2's DEFECT | rule fixed before the result: FAITHFUL if N3 and N4 grade every d <= 64 within the gates; otherwise the statement is false and the code fails a gate inside its documented range, which is J2's DEFECT (its fix carries the docstring: juniper-recurrence#248). Result: N3 grades DEFECT at every tested d from 20 to 64 (20 to 32, 48 and 64; N4 from d 19 normwise). Decision: the statement is false, and its failure is counted in J2, not again here |
| J11d | 'only the read-in (features -> drive u) and the readout (memory -> output) are trained' | DOC-DEFECT | the read-in is an untrained identity (D-WS4-1); the detailed design's superseded section 3.4 (row X3) |
| J11e | five note references by pre-2026-07-04 names | DOC-DEFECT | lmu_varstep.py lines 30, 31; model.py lines 9, 10; readouts.py line 6; _readout_mlp.py lines 8, 9 |
| J11f | 'The only change needed ... is to evaluate them at the actual per-step gap' | DOC-DEFECT | lmu_varstep.py lines 14 to 17; detailed design section 3.2 line 275; the drive pairing differs from equation (4) too (P4); result review, lane L |
| J11g | rollout_batch: 'evolves exactly as rollout would' | DOC-DEFECT | lmu_varstep.py lines 170 to 171; false at an interior zero gap (rollout refuses it, line 158) and beyond rounding at large d (N4, row X4); result review, lane L |

## Documentation findings outside the code

### X1 -- The design record's reading of the paper's error bounds

- **Verdict**: DOC-DEFECT. **Grade**: NONE. Documentation only.
- **Paper**:
  - paper, section 5, Neural Precision, page 7 (extracted text, line 423): `error scales as O(d/ m), as validated in Figure 5`
  - paper, section 2, Approximation Error, page 3 (extracted text, line 117): `approximation error in equation 3 scales as`
- **Design record**:
  - notes/JUNIPER_2026-06-14_JUNIPER-RECURRENCE_MODEL-DETAILED-DESIGN.md:201: `` the paper reports an `O(d/√m)` delay-approximation error bound for the spiking implementation ``
- **Evidence**: Section 5's O(d/sqrt(m)) is the RMSE with which m = p d Poisson neurons represent the d state variables (Neural Precision); it grows with d at a fixed m. The memory's delay-approximation error is O(theta omega/d) (section 2; P6). The design record calls the first 'an O(d/sqrt(m)) delay-approximation error bound' and cites it beside 'Memory order d is the single principled capacity knob'. No code depends on it. The annotated copy highlights this passage (p07-g02).
- **Issue**: tmp/reeval/l0p/ISSUES_TO_FILE.md item 7 (a juniper-ml issue).

### X2 -- The design record's 'Abar is a contraction'

- **Verdict**: DOC-DEFECT. **Grade**: NONE. Documentation only.
- **Design record**:
  - notes/JUNIPER_2026-06-14_JUNIPER-RECURRENCE_MODEL-DETAILED-DESIGN.md:357: `` `Ā` is a contraction; no blow-up. ``
- **Evidence**: As J11b: false in the Euclidean norm for d >= 3 (derivations.contraction); the conclusion it supports, no blow-up, holds.
- **Issue**: tmp/reeval/l0p/ISSUES_TO_FILE.md item 7 (a juniper-ml issue).

### X3 -- The design record's trained read-in (section 3.4), superseded by D-WS4-1

- **Verdict**: DOC-DEFECT. **Grade**: NONE. Documentation only.
- **Design record**:
  - notes/JUNIPER_2026-06-14_JUNIPER-RECURRENCE_MODEL-DETAILED-DESIGN.md:297: `` | read-in (features → drive `u`) | **Trained** (linear projection). | ``
  - notes/JUNIPER_2026-06-15_JUNIPER-RECURRENCE_WS4-MODEL-BUILD-PLAN.md:60: `No trained read-in projection`
- **Evidence**: The detailed design (2026-06-14) makes the read-in a trained linear projection; D-WS4-1 (2026-06-15) made it an untrained identity, and the detailed design was not marked superseded on that point. The module docstring repeats the superseded statement (J11d).
- **Issue**: tmp/reeval/l0p/ISSUES_TO_FILE.md item 7 (a juniper-ml issue).

### X4 -- The prior audit's 'The LMU math is exactly correct' (its section 6)

- **Verdict**: DOC-DEFECT. **Grade**: NONE. A statement in a prior audit: documentation only.
- **Code**:
  - juniper_recurrence_model/units/lmu_varstep.py:112: `lam, V = np.linalg.eig(A)`
  - juniper_recurrence_model/units/lmu_varstep.py:116: `self.Vinv = np.linalg.inv(V)`
- **Design record**:
  - notes/JUNIPER_2026-06-24_JUNIPER-RECURRENCE_FULL-AUDIT.md:223: `**The LMU math is exactly correct and independently reproducible**`
  - notes/JUNIPER_2026-06-24_JUNIPER-RECURRENCE_FULL-AUDIT.md:225: `batched rollout matches the single-sequence oracle to ~1e-13.`
- **Evidence**: The evidence the audit cites, rollout_batch against rollout, compares two paths built on the same V and V^-1 (lines 112 to 117), so their agreement is consistency, not correctness, and the d it was measured at is not stated. Re-measured by N3 and N4 against independent references: the step matrices are DEFECT from d 20 and the rollout from d 19 (normwise), so 'exactly correct' is false there; N4 also finds rollout and rollout_batch differing by up to 3.8e-8 at d 16 and 1.06 at d 32 (7.6e-9 and 0.19 at theta 44 on irregular gaps; result review, lane R).
- **Line L0-N's checks**: N3, N4.
- **Rule fixed before N3, N4's result**: DOC-DEFECT if N3 or N4 grades DEFECT at any d <= 64; otherwise the claim stands.
  - **Result**: N3 DEFECT from d 20, N4 from d 19 (normwise).
  - **Decision**: DOC-DEFECT (a statement of the prior audit; NONE).

## Derivations (not N1 to N8)

### derivations.contraction (row J11b)

Is Abar = expm(A dt/theta) a contraction in the Euclidean norm? A from equation (2) written here. The numerical abscissa omega(A) = lambda_max((A + A^T)/2) is the initial growth rate of ||expm(A h)||_2 at h = 0+, so omega(A) > 0 means ||Abar||_2 > 1 for small dt/theta. Computed with numpy.linalg.eigvalsh (a symmetric matrix: well conditioned) and scipy.linalg.expm with the 2-norm (float64).

| d | numerical abscissa of A |
| --- | --- |
| 1 | -1.0000 |
| 2 | -0.5858 |
| 3 | +0.6549 |
| 4 | +1.6179 |
| 6 | +4.2079 |
| 8 | +7.7944 |
| 12 | +18.0176 |
| 16 | +32.3223 |
| 24 | +73.1875 |
| 32 | +130.3969 |
| 48 | +293.8510 |
| 64 | +522.6863 |

All 64 values are in `ledger.json`; the abscissa is positive for every d from 3 to 64: True. Second path: independent second path in exact rational arithmetic (fractions.Fraction) on S = (A + A^T)/2 from equation (2): a positive sign is proven by a witness x (the float eigenvector of the largest eigenvalue, converted exactly to rationals) with x^T S x > 0; a negative sign by Sylvester's criterion (every leading principal minor of -S positive). Agrees with the float path for every d from 1 to 64. Exact signs: 2 negative (d 1, 2), 62 positive, 0 undecided.

| d | max over h of the 2-norm of expm(A h) | at h = dt/theta | 2-norm at h = 10 |
| --- | --- | --- | --- |
| 1 | 0.9999 | 0.0001 | 4.540e-05 |
| 2 | 0.9999 | 0.0001 | 4.976e-09 |
| 3 | 1.0889 | 0.209 | 6.973e-12 |
| 4 | 1.1536 | 0.1569 | 5.322e-14 |
| 8 | 1.3515 | 0.3249 | 6.497e-20 |
| 12 | 1.4948 | 0.3781 | 8.474e-24 |
| 16 | 1.6073 | 0.4079 | 5.993e-27 |
| 24 | 1.7806 | 0.4352 | 8.231e-32 |
| 32 | 1.9149 | 0.4506 | 1.287e-35 |

At the study's default theta (2-norm of Abar):

| Operating point | 2-norm of Abar |
| --- | --- |
| d 4, theta 44 (look-back 32), dt 1 | 1.036926 |
| d 4, theta 44 (look-back 32), dt 3 | 1.102578 |
| d 4, theta 44 (look-back 32), dt 4 | 1.126412 |
| d 4, theta 91 (look-back 64), dt 1 | 1.017879 |
| d 4, theta 91 (look-back 64), dt 3 | 1.053165 |
| d 4, theta 91 (look-back 64), dt 4 | 1.069867 |
| d 8, theta 44 (look-back 32), dt 1 | 1.155995 |
| d 8, theta 44 (look-back 32), dt 3 | 1.205215 |
| d 8, theta 44 (look-back 32), dt 4 | 1.239393 |
| d 8, theta 91 (look-back 64), dt 1 | 1.084949 |
| d 8, theta 91 (look-back 64), dt 3 | 1.188895 |
| d 8, theta 91 (look-back 64), dt 4 | 1.198389 |
| d 16, theta 44 (look-back 32), dt 1 | 1.260466 |
| d 16, theta 44 (look-back 32), dt 3 | 1.405087 |
| d 16, theta 44 (look-back 32), dt 4 | 1.448374 |
| d 16, theta 91 (look-back 64), dt 1 | 1.205838 |
| d 16, theta 91 (look-back 64), dt 3 | 1.331632 |
| d 16, theta 91 (look-back 64), dt 4 | 1.348812 |
| d 32, theta 44 (look-back 32), dt 1 | 1.465248 |
| d 32, theta 44 (look-back 32), dt 3 | 1.629144 |
| d 32, theta 44 (look-back 32), dt 4 | 1.685978 |
| d 32, theta 91 (look-back 64), dt 1 | 1.355700 |
| d 32, theta 91 (look-back 64), dt 3 | 1.520806 |
| d 32, theta 91 (look-back 64), dt 4 | 1.554434 |

The abscissa is negative at d 1 and 2 and positive from d 3 to 64, so Abar is not a 2-norm contraction for small dt/theta at any d >= 3; the norm stays bounded and decays (norm_at_h_10), so the stability the docstring argues for holds. It is a contraction in the eigenvector-weighted norm ||V^-1 x||_2, where its factor is max |exp(z_i)| < 1.

### derivations.regime (row P12's operating-regime lead)

The paper's approximation error scales as O(theta omega / d) (section 2). Taking theta omega / d = 1 as the order of the frequency above which the memory no longer represents its input, this tabulates, at the study's data-driven theta (44 and 91 calendar days: its F.2) and its d values, that frequency, its period, and theta omega / d for a weekly (7-day), monthly (30-day) and quarterly (91-day) period. An order-of-magnitude reading of an O() scaling, not a bound; N6 measures the reconstruction error against theta omega / d and N7 tabulates each cell's theta and d.

| theta (days) | d | omega at theta omega/d = 1 (rad/day) | its period (days) | theta omega/d, 7-day period | 30-day | 91-day |
| --- | --- | --- | --- | --- | --- | --- |
| 44 (look-back 32) | 1 | 0.0227 | 276.5 | 39.49 | 9.22 | 3.04 |
| 44 (look-back 32) | 2 | 0.0455 | 138.2 | 19.75 | 4.61 | 1.52 |
| 44 (look-back 32) | 3 | 0.0682 | 92.2 | 13.16 | 3.07 | 1.01 |
| 44 (look-back 32) | 4 | 0.0909 | 69.1 | 9.87 | 2.3 | 0.76 |
| 44 (look-back 32) | 6 | 0.1364 | 46.1 | 6.58 | 1.54 | 0.51 |
| 44 (look-back 32) | 8 | 0.1818 | 34.6 | 4.94 | 1.15 | 0.38 |
| 44 (look-back 32) | 12 | 0.2727 | 23.0 | 3.29 | 0.77 | 0.25 |
| 44 (look-back 32) | 16 | 0.3636 | 17.3 | 2.47 | 0.58 | 0.19 |
| 44 (look-back 32) | 24 | 0.5455 | 11.5 | 1.65 | 0.38 | 0.13 |
| 44 (look-back 32) | 32 | 0.7273 | 8.6 | 1.23 | 0.29 | 0.09 |
| 91 (look-back 64) | 1 | 0.011 | 571.8 | 81.68 | 19.06 | 6.28 |
| 91 (look-back 64) | 2 | 0.022 | 285.9 | 40.84 | 9.53 | 3.14 |
| 91 (look-back 64) | 3 | 0.033 | 190.6 | 27.23 | 6.35 | 2.09 |
| 91 (look-back 64) | 4 | 0.044 | 142.9 | 20.42 | 4.76 | 1.57 |
| 91 (look-back 64) | 6 | 0.0659 | 95.3 | 13.61 | 3.18 | 1.05 |
| 91 (look-back 64) | 8 | 0.0879 | 71.5 | 10.21 | 2.38 | 0.79 |
| 91 (look-back 64) | 12 | 0.1319 | 47.6 | 6.81 | 1.59 | 0.52 |
| 91 (look-back 64) | 16 | 0.1758 | 35.7 | 5.11 | 1.19 | 0.39 |
| 91 (look-back 64) | 24 | 0.2637 | 23.8 | 3.4 | 0.79 | 0.26 |
| 91 (look-back 64) | 32 | 0.3516 | 17.9 | 2.55 | 0.6 | 0.2 |

At the default d 16 the memory represents periods longer than about 17 calendar days at theta 44 and about 36 at theta 91; a weekly cycle sits at theta omega / d of about 2.5 and 5.1. The study's d (1 to 32) and theta therefore summarise the window's slow movement, not its day-to-day changes, and the readout never sees the window's last observation (P4). A lead for L2 and E3 (representation), not a finding of L0.
