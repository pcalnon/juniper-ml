# juniper-recurrence: The LMU Against Voelker, Kajic and Eliasmith (2019) -- Implementation Audit (Reevaluation Line L0)

**Project**: juniper-ml (LMU skill-study reevaluation arc, line L0: implementation audit against the seminal paper)
**Author**: Paul Calnon
**Created**: 2026-12-03 (UTC)
**Status**: v0.3, reviewed: the clause ledger (rows P1 to P14, J1 to J11, X1 to X4; line L0-P) with every verdict and grade decided, the numeric checks N1 to N8 (line L0-N), E1's presence (PR-6.4) and the annotations' disposition, with the result review's accepted fixes applied (three lanes, HIGH rigor: section 13). v0.2 was the assembled draft the review read.
**Specification**: Part 5 of `notes/JUNIPER_2026-12-03_JUNIPER-RECURRENCE_LMU-SKILL-STUDY-REEVALUATION-PLAN.md` (v0.6, sha256 `b6e5b82e013da865b6f6adafd684a60597e7a497ce64fd320336baf66f154d3f`), cited as "the plan".
**Pre-registration**: `reports/2026-12-03_lmu-skill-reevaluation/preregistration_phase1.md` v1.0, sha256 `8f1612320afbaa089b0b53ef1fe1ab3e5683ddc86a1236b2d9f50483c57e44ba`, cited as "the pre-registration": its PR-6.1 (verdicts), PR-6.2 (grades), PR-6.3 (gates), PR-6.4 (E1's presence), PR-6.5 (N8's statement-change rule) and PR-0.7 bind this line.
**Study under reevaluation**: `notes/JUNIPER_2026-12-01_JUNIPER-RECURRENCE_LMU-EQUITIES-SKILL-STUDY.md`, cited as "the study" (its sections A.2 to I.3).
**Scripts and evidence** (every script checks the pre-registration's sha256 and the pins through `activate()` of `util/ad-hoc/2026-12-03_lmu_reeval_pinned_env.py` before it runs):

- Line L0-P: `util/ad-hoc/2026-12-03_lmu_reeval_l0p_ledger.py` (sha256 `e0c958fc5554a08be3451dec41c4abcd4ac5a27db5df13cf9658f1e6458b8be7`) holds the ledger's rows, verifies every quoted locator against its file, computes two derivations, hash-verifies line L0-N's outputs and asserts every fact a decision rests on, and writes `reports/2026-12-03_lmu-skill-reevaluation/l0/ledger.md` (sha256 `c46031383003f5c8196adc641676eb070921a3797de0a067cb99aed0d2e34124`), `reports/2026-12-03_lmu-skill-reevaluation/l0/ledger.json` (sha256 `15da8ce6f4f8f62deab67362be2c84c122af29cc4fe33afacb1069813bb46170`) and `reports/2026-12-03_lmu-skill-reevaluation/l0/annotations/disposition.md` (sha256 `a16b2ca8ae4c45db2c6d6b4d3b156db4d13da5f8212a6701667f1f630b30c04d`). `util/ad-hoc/2026-12-03_lmu_reeval_l0p_annotations.py` (sha256 `ef1c594f0448fa88d739483e7c473c567b51a123fdec22b3d2050c8bb6936820`) writes `reports/2026-12-03_lmu-skill-reevaluation/l0/annotations/annotations.json` (sha256 `60732ce618d3963b473c2399e895e8231ba034dfae04ace1fb5fcedc23007665`) and the renders.
- Line L0-N: `util/ad-hoc/2026-12-03_lmu_reeval_l0_checks.py` (sha256 `375805ba5b201c2b20499b20950a9fdb751f7afd5aacd38984cb542c89249eaf`) and `util/ad-hoc/2026-12-03_lmu_reeval_l0_n8_recompute.py` (sha256 `63eb05ff8435585ba06f92aef80e312d9c75e8f519214ad98994bec590e9ee52`) write N1 to N8 under `reports/2026-12-03_lmu-skill-reevaluation/l0/`, summarised in `reports/2026-12-03_lmu-skill-reevaluation/l0/checks_summary.md` (sha256 `e1ccfdccb821d7578a24dcd612ff4a4d4fda3fd5a34a990e546b41792523092d`), which lists every output's sha256. Its decision rules, written before any result: `tmp/reeval/l0n/DECISION_RULES.md` (sha256 `9f043451efd2eddb69c60eeb823e983e80de024c6a6ec21816ba77b485879e07`).
- Issues: `tmp/reeval/l0p/ISSUES_TO_FILE.md` (seven entries consolidated from seven drafts, revised by the result review; section 8).

---

## 1. Question

Does juniper-recurrence's LMU implement the LMU of Voelker, Kajic and Eliasmith (2019, NeurIPS), clause by clause?
Where it differs, which verdict applies (FAITHFUL, EXTENSION, DELIBERATE-OMISSION, UNDOCUMENTED-DEVIATION, DEFECT,
DOC-DEFECT: the pre-registration's PR-6.1), and how relevant is the difference to skill (HIGH, MEDIUM, LOW, NONE: its
PR-6.2)? Is the memory numerically what its mathematics says (the checks N1 to N8)? The answer feeds explanation E1
(implementation defect: presence by PR-6.4), and routes deliberate omissions and deviations to E2 (architectural
capacity) and E3 (representation and information set).

**Answer, in short.** The memory's mathematics is the paper's (equations (1), (2), (3) and the zero-order hold), but
its numerics are not: the eigendecomposition route is a DEFECT from d 20, and at the study's d 24 and d 32 (and, per
column, at 89 of its d 16 cells) the memory differs from the mathematics beyond the pre-registered gate; recomputing
those cells changes two stated study comparisons (three under this line's reading of F.2's AAPL mean) and 13 group
means, but no A.6 outcome and no sign of cv_r2 (J2).
The readout's documented null-model abstention is not what the code does (J6, the study's own C.3). The drive is one
step late against equation (4), a documented convention rather than a defect (P4). The paper's nonlinear layer, its
encoders, its training through time and its stacking are omitted, mostly by design (P7, P8, P11, P13; P14 without a
design-record citation). E1's presence is SUPPORTED (section 7).

## 2. Sources

| Source | What | sha256 |
| --- | --- | --- |
| The paper | `papers/NeurIPS-2019-legendre-memory-units-continuous-time-representation-in-recurrent-neural-networks-Paper.pdf` | `13e1a811ac82a8fcadf2dc1d9c43e9b9d9d5aa694869c11fea521b4b6b2ff848` |
| The paper's text | `tmp/reeval/papers/lmu2019.txt` (extracted; every paper quote in the ledger is checked against it) | `ab1d02d6b2fdf643982dca99a0454217e13813aa31e10358ae5425d850573cc7` |
| The annotated copy | `papers/NeurIPS-2019-legendre-memory-units-continuous-time-representation-in-recurrent-neural-networks-Paper_annotated.pdf` | `523dd0a0bb95b25f492aeac5f5accef7931aa60d9c057bdd01ab9645fb6cfa62` |
| K0, the code of record: `lmu/lmu.py` | branch `paper` of `abr/keras-lmu` at `16ff3d403afda4e857f99136a4a2b832d61eff87` (2020-05-22), read through the GitHub API, kept at `tmp/reeval/l0p/ext/k0/` | `144c49c9ee02bd3aaf2c38b08a3bea5732f7994759eb1a22324f8f631246865b` |
| K0: `experiments/capacity.ipynb` | the same commit | `8277d6e810fb86cea5dfe8e2d937139558a1a3a49b1bef0bb1d43fe89c501866` |
| K0: `experiments/psMNIST-standard.ipynb` | the same commit (the Mackey-Glass notebook's fetch timed out; the paper's text states that task's settings) | `15b251693e4d7a65b2c838845c5abc8e4b51a34441f5aa69a0dbe3422c4ee802` |
| HiPPO (Gu, Dao, Ermon, Rudra and Re 2020) | arXiv 2008.07669, kept at `tmp/reeval/l0p/ext/hippo/` (the model's docstring cites it) | `c207f881aa09c2b81e32bd7d882185b75b6e0cb206f45e2d10a15813aabd1827` |
| The design record | `notes/JUNIPER_2026-06-14_JUNIPER-RECURRENCE_MODEL-DETAILED-DESIGN.md`; D-WS4-1 to D-WS4-3 of `notes/JUNIPER_2026-06-15_JUNIPER-RECURRENCE_WS4-MODEL-BUILD-PLAN.md`; the prior claim of section 6 of `notes/JUNIPER_2026-06-24_JUNIPER-RECURRENCE_FULL-AUDIT.md` | in `ledger.json` (`inputs.cited_documents`) |
| The pinned model | juniper-recurrence-model 0.6.0 (the study's version), `tmp/reeval/pins/model/juniper_recurrence_model/`, verified by `activate()` against `reports/2026-12-03_lmu-skill-reevaluation/infra/pins_manifest.json` (sha256 `4e6838b873c09198832c838cdd9dd15d9c396cade30f4166d02d93693ab9eb8f`) | `units/lmu_varstep.py` `fe834236d4168e1b059f7f60c817025803fca002d6142518b29cc7f526bc92ce`; `model.py` `148e4125ae3a35f7e47042658acdbb6a26b56d4b3e360cab0eb8a974ac5c5ce5`; `readouts.py` `25628d4724bb9bf9eee9a8ce13c2983b00109ca58a2eef2d2519ac52c6dcd595`; `_readout_mlp.py` `4bb99f82f841d3c3cb6716c9ef5d641cfe30691ad4e66271b9e6adbdfad5ab72`; `data.py` `31f14876eb24d54757aa1eea57d7ecbe7aece497f82424667f40949a54ca1b7b` |
| The app files the study's harness imported | juniper-recurrence 0.8.1 wheel, installed in JuniperCascor1 (same manifest) | `_folds.py` `f3914da03f1b6d2fbcb0a5175d2620c88f69f070b0683e7111fb0bf88c95b948`; `routers/crossval.py` `76188a38d2f42c25437932d9b56398e57b20fd9abe3cc7a20156053d755cfc44`; `_readout.py` `222faa07bbd5a25167011b2e64ad63e58fab38e4d41e6d7f448f5ac53c5e2d90` |

## 3. Method

- **The clause ledger** (the plan's Method 1): one row per paper clause (P1 to P14) and Juniper item (J1 to J11)
  exactly as the plan's Part 5 lists them, each with the paper's locator, the code's locator (file and line at the
  pin), K0's or HiPPO's where the text is silent or cited, the design-record citation, the verdict (PR-6.1), the
  evidence, the skill-relevance grade (PR-6.2) with its reasoning and the PR-6.2 clause it rests on, and the study's
  section where the study measured it. Rows X1 to X4 record documentation findings outside the code. A row with
  several claims carries sub-items with their own verdicts.
- **Every locator is verified** when the ledger is written (244 locators, four of them added by the result review; a
  miss stops the run).
- **Re-derived, not cited**: nothing rests on the plan's Part 3.2 or 3.3 without a re-derivation (section 10). Two
  items no check of line L0-N covers are derived in the ledger script from equation (2) written independently:
  `derivations.contraction` (row J11b; the abscissa's sign in float64 and in exact rational arithmetic; L0-N's
  N3-contraction is a third path and agrees) and `derivations.regime` (row P12's operating-regime lead).
- **Rules before results**: every verdict or grade that needed line L0-N's numbers was first written as "pending" with
  the rule that would decide it, before any of those numbers was read. At assembly the ledger script hash-verified
  L0-N's ten outputs against its `checks_summary.md`, asserted the ten facts the decisions rest on, and each row keeps
  its rule verbatim beside the result and the decision. One decision goes beyond a rule and is labelled POST HOC: P6
  (its rule stated no outcome for one failed condition). P3 is decided strictly by its rule, with L0-N's post hoc
  reading reported and not used; the result review keeps the rule's DEFECT, LOW, lane L dissenting (section 13).
- **The annotations**: every `/Ink` stroke located with pypdf, grouped by proximity, rendered with poppler and read by
  viewing each group's crop (section 9).

## 4. The ledger

The full rows (locators with their quotes, evidence, the rule, result and decision of every check-dependent row,
sub-items) are in `reports/2026-12-03_lmu-skill-reevaluation/l0/ledger.md`; `ledger.json` beside it adds every source's
sha256 and the asserted facts. "Code at the pin" names a row's first two locators, relative to
`juniper_recurrence_model/` unless prefixed.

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

Documentation findings outside the code:

| Row | Clause | Paper | Code at the pin | Verdict | Grade | Routes to | L0-N checks |
| --- | --- | --- | --- | --- | --- | --- | --- |
| X1 | The design record's reading of the paper's error bounds | section 5, Neural Precision, page 7 | notes/JUNIPER_2026-06-14_JUNIPER-RECURRENCE_MODEL-DETAILED-DESIGN.md:201 | DOC-DEFECT | NONE | - | - |
| X2 | The design record's 'Abar is a contraction' | silent | notes/JUNIPER_2026-06-14_JUNIPER-RECURRENCE_MODEL-DETAILED-DESIGN.md:357 | DOC-DEFECT | NONE | - | - |
| X3 | The design record's trained read-in (section 3.4), superseded by D-WS4-1 | silent | notes/JUNIPER_2026-06-14_JUNIPER-RECURRENCE_MODEL-DETAILED-DESIGN.md:297 | DOC-DEFECT | NONE | - | - |
| X4 | The prior audit's 'The LMU math is exactly correct' (its section 6) | silent | units/lmu_varstep.py:112, units/lmu_varstep.py:116 | DOC-DEFECT | NONE | - | N3, N4 |

Counts over P1 to J11: FAITHFUL 9, EXTENSION 4, DELIBERATE-OMISSION 4, UNDOCUMENTED-DEVIATION 3, DEFECT 4, DOC-DEFECT 1
(after the result review, which made J7 a DEFECT and J10 an UNDOCUMENTED-DEVIATION; v0.2 counted EXTENSION 5,
UNDOCUMENTED-DEVIATION 2, DEFECT 3 and DOC-DEFECT 2). P1, P5 and J9 are FAITHFUL in their mathematics: their numerics
fail N3's and N4's gates at the study's d 24 and d 32 (J9 also per column in 89 d 16 cells), a failure counted once,
in J2 (result review, lane A).

**How the grades read.** PR-6.2's HIGH has three clauses: a difference that changes the memory, the readout's inputs or
outputs or the drive timing beyond N3's ADEQUATE gate at the study's operating points (clause 1); N8's rule (clause 2);
an omission whose cost L4 or L5 must measure for E2 or E3 (clause 3). Every structural difference active at the study's
operating points meets clause 1, so HIGH says "relevant enough to measure", not "measured to matter"; section 5 orders
the rows by what has been measured.

**The non-FAITHFUL rows** (the evidence is in the ledger):

- **J2** (DEFECT, HIGH, to E1): the eigen route's numerics. N3: DEFECT from d 20; at the study's points d 24 (2.4e-4)
  and d 32 (0.11). G1: 137 of the study's 1,004 cells DEFECT. N8: two stated comparisons (three under L0-N's reading
  of F.2's AAPL mean) and 13 group means change (12 worse on the reference memory, one better); no A.6 outcome, no
  sign of cv_r2. Its documented range "~4..64" (J11c) is false from d 20 and counted here.
- **J6** (DEFECT, HIGH, to E1): when GCV's intercept-only value beats every grid point the code returns the ceiling-
  lambda fit (`readouts.py` lines 193 to 205), where its documentation says the readout "abstains as the null model"
  (`model.py` line 82; `readouts.py` lines 142 and 166); the study's C.3 measured -3.9e13 against -0.00017 for the
  intercept-only fit. The ground is J6b, by PR-6.1's first clause: the code implements W5.9's ratified "the grid
  ceiling is to be reported, not raised" (`notes/JUNIPER_2026-10-03_JUNIPER-RECURRENCE_EQUITIES-END-TO-END-AUDIT-AND-DEVELOPMENT-PLAN.md`
  line 268), but that record and the docstrings present the returned fit as the abstention, which out of support it
  is not, so what the code returns, and not only a sentence, differs from its documentation (result review, lane A).
  The app repeats the claim and makes GCV the linear readout's default (`juniper_recurrence/settings.py` lines 208
  to 213). The defect is generic, not one fold's: on study-shaped synthetic designs (15 channels, d 16, 189 and 1,000
  training windows, a pure-noise target) all 12 linear GCV fits report `null_model` at lambda 1e3 yet score train r2
  0.063 to 0.207 and out-of-sample R2 -0.015 to -2.17, where an abstention scores about 0, while the RFF readout's
  null-model fits do abstain (train r2 at most 7e-4) (result review, lane L). Its mechanism, J6c, is an EXTENSION,
  not a DEFECT (result review, lane A): the documented train-fold standardisation replaces a std only when it is
  exactly 0, so a column constant up to rounding is standardised by its rounding noise (`readouts.py` lines 128 and
  131). No factor of PR-6.6 measures J6's share (section 7 (b)).
- **P3** (DEFECT, LOW): the model's float `decode_weights(0.0)` is not exactly the theta' = 0 decoder from d 5 (numpy's
  Legendre evaluation rounds), so N2 did not pass and the pre-stated rule gives DEFECT, LOW (no study prediction uses
  the decoder). L0-N's post hoc reading (at most 2.3e-14 per weight), under which the row would stay FAITHFUL, is
  reported and not used: it grades weights, while PR-6.3's float alternative grades the transfer function's
  coefficients, which fail it too (orders 1 to d - 1 come out 2.6e-19 where they are exactly 0; order d's relative
  error passes 1e-12 at d 9 and reaches 2.0e-10 at d 12 and 289 at d 32: N2's post hoc fields, re-derived in exact
  arithmetic by the result review), so the pre-stated rules give DEFECT under both of N2's criteria. The result review
  keeps DEFECT, LOW (lanes A and R). Lane L dissents (L0R-L-1): the per-weight deviation is at most 8e-15 to d 32, the
  exactness the rule demands of this float decoder is stricter than float64 permits for it, and the relevance is LOW
  either way.
- **J7** (DEFECT, LOW, by the result review): every app-built model declares `time_unit` "steps" (J7c) while `dt` and
  theta are calendar days. The value is emitted by code (`describe_topology()`'s meta, the serializer's meta) because
  the app never passes the unit, against the model's docstring (`model.py` line 87) and the design record (section
  6.1), so PR-6.1's DOC-DEFECT condition (the code is not wrong) fails. Metadata only: nothing the memory, readout or
  drive uses changes.
- **P4** (UNDOCUMENTED-DEVIATION, HIGH, to E3): the model's step k adds u[k-1] (`units/lmu_varstep.py` lines 161 and
  232), where equation (4), and K0's cell (`lmu/lmu.py` lines 193 to 202), add u_t; N5 measured it exactly (an impulse
  at the readout step leaves the state 0; DC group delay theta + 0.5 steps against equation (4)'s theta - 0.5).
  One sentence could ground a DEFECT reading: the module docstring's "The only change needed for irregularly-sampled
  data is to evaluate them at the actual per-step gap" (`units/lmu_varstep.py` lines 14 to 17; the detailed design's
  section 3.2 says the same). Read as claiming equation (4)'s update otherwise, it would make P4 a DEFECT, and PR-7.5
  would then credit the factorial's ALIGNMENT to E1 instead of E3. The ledger reads it as concerning Abar and Bbar,
  with the u[k-1] convention documented as the code's own (`units/lmu_varstep.py` lines 84 and 132 to 134), which
  PR-6.1's last sentence makes decisive, so the verdict stays (result review, lanes L and A); the counter-reading is
  the review's open question for S. The sentence is itself false, the drive's pairing differing too (J11f).
- **P7, P8, P11, P13** (DELIBERATE-OMISSION, HIGH, to E2): no hidden state, kernels or encoders, no training through
  time, d confined to about 64; the design record chose these (D-WS4-1; detailed design sections 2.2, 3.6, 5.2).
- **P14** (UNDOCUMENTED-DEVIATION, HIGH, to E2): one memory stage, no stacking, with no design-record citation.
- **J10** (UNDOCUMENTED-DEVIATION, LOW, to E3, by the result review): an interior zero gap drops the preceding
  observation (N4), a change of the drive that no design record documents (only `rollout_batch`'s docstring states
  the no-op step: J10d); no study dataset has one (N7).
- **J1, J3, J5, J8** (EXTENSION, HIGH): the variable-step zero-order hold, one memory per feature, the `target_dt` and
  bias columns, calendar-day time: documented additions active at every study operating point.
- **J11, X1 to X4** (DOC-DEFECT, NONE): "Abar is a contraction" (J11b, X2); the read-in "is trained" (J11d, X3);
  five stale note paths (J11e); "the only change" from standard LMUs is the per-step gap (J11f: the drive's pairing
  differs too, P4); `rollout_batch` "evolves exactly as rollout would" (J11g: not at an interior zero gap, and not
  beyond rounding at large d, N4); the design record's "O(d/sqrt(m)) delay-approximation error bound" (X1); the
  prior audit's "exactly correct" (X4). J11a, "the HiPPO-LegT operator (Gu et al. 2020)", is true of the paper it
  cites.

## 5. Skill-relevance ranking of the non-FAITHFUL rows

Within a grade, rows the study or a check measured come first, ordered by the size of the measured effect; then rows
whose cost a later line measures. None of the measured rows changes an A.6 outcome on returns.

1. **HIGH, measured**: J6 (the GCV blow-up: 12-dataset means to -6.5e11; its prototype fixes changed variance, not
   return skill: the study's C.3 and Part E); J2 (N8: E.2's d 32 clamp rows to about -317 and its every-d count, 13
   group means move, 12 of them worse, F.2's AAPL d 32 mean -0.0108 to +0.0019 with its statement holding; no A.6
   flip, no cell's cv_r2 or pooled R2 and no 12-dataset mean changes sign (the AAPL four-dataset mean does), no d
   trend's argmax moves); P4 (the study's Part D: no help on returns; F.2: +0.010 to +0.030 cv_r2 on volatility); J3
   in part (feature subsets, Part D).
2. **HIGH, to be measured by L4 or L5**: P7, P8, P11, P13 (C5's ablation ladder, rungs 4 to 7), P14 (T2.1 with K1 as
   the paper's four-layer model), J1 and J8 (the time representation: E3), J5 (no study arm drops `target_dt`).
3. **LOW**: P3 (a per-weight rounding of at most 2.3e-14 in a decoder no prediction uses), J7 (J7c: the declared
   `time_unit`, metadata only), J10 (J10d: no interior zero gap in the study's data).
4. **NONE** (documentation): J11 (J11b, J11d, J11e, J11f, J11g), X1 to X4.

## 6. Numeric results (N1 to N8)

From `reports/2026-12-03_lmu-skill-reevaluation/l0/checks_summary.md` (line L0-N; gates of PR-6.3: <= 1e-12 FAITHFUL,
<= 1e-6 ADEQUATE, > 1e-6 DEFECT). Each output's sha256 below was re-verified when the ledger was assembled.

| Check | What | Result against the gate | Decides | Output (sha256) |
| --- | --- | --- | --- | --- |
| N1 | A, B against equation (2), d 1 to 64 | PASS: exact, by two implementations | P2 FAITHFUL; P13b | `n1_matrices.json` (`5223dc80777a50462fd7fa9d272b4c22291cc4bded724c611f9e4c9447056eea`) |
| N2 | the transfer function against the [d-1/d] Pade approximant; theta' = 0 against 1 + O(s^d) | the paper's mathematics exact for d 1 to 64; the model's `decode_weights(1.0)` within 6.0e-16; the pre-stated exactness of the model's float `decode_weights(0.0)` FAILS from d 5 (POST HOC, L0-N's: 2.3e-14 per weight; per coefficient it fails PR-6.3's float alternative too: result review) | P3 DEFECT, LOW | `n2_transfer_function.json` (`c63e33de26b13292d750f59b540664347af0f454f76ee27c0ebb1c6bcba6f683`) |
| N3 | `step_matrices` against mpmath `expm` of the augmented system (scipy second leg, 6.9e-13 at dt/theta <= 1) | FAITHFUL to d 8 (2.2e-13), ADEQUATE d 9 to 19 (4.9e-7 at d 19), DEFECT from d 20 (1.3e-6): 2.2e-4 at d 24, 9.5e-2 at d 32, 0.65 at d 64. At the study's 276 points: d 24 2.4e-4 and d 32 0.11 DEFECT; d 16 5.5e-9 and d 12 1.8e-11 ADEQUATE; d <= 8 FAITHFUL. cond(V) 3.4e3 (d 8), 1.1e8 (d 16), 4.0e12 (d 24), 8.5e14 (d 32) | J2 DEFECT; J11c; X4; P1, P5 numerics | `n3_step_matrices.json` (`640bde58507d54f34aa6a71a2e004d3c2850c95b4a26c48742a2fbe5bf1fcde9`) |
| N3-c | "Abar is a contraction" | false in the 2-norm from d 3 (abscissa +0.655 at d 3; largest norm 1.089 to 2.282 from d 3 to 64); every eigenvalue's real part negative | J11b (third path) | `n3_contraction.json` (`1595cedf695934b406ff3859b819a2e34544885c55b6877f587ed74e6403f00a`) |
| N4 | `rollout_batch` against an exact fixed-point reference | normwise DEFECT from d 19 (1.1e-6; 3.2e-4 at d 24, 0.21 at d 32); per column DEFECT from d 8 on the constant channel (1.4e-6 at d 8, 1.5e-3 at d 16; every varying channel ADEQUATE at d 16); an interior zero gap drops the preceding observation exactly | J2; J9; J10 | `n4_rollout.json` (`dec0a2666f74ff813a42eb8bceb1c7fc191afa4a295abf1550247bae1efd6c1a`) |
| N5 | drive timing, gather, DC group delays | PASS: the readout state is exactly 0 for an impulse at the readout step and non-zero for one the step before; the gather is exact; group delay theta + 0.5 steps (model) against theta - 0.5 (equation (4)) | P4 (measured); J4 FAITHFUL | `n5_drive_timing.json` (`1d9a6ac3664e7dc5eb89e6fd2b4b66bb2815995e1e1c779157a211ebbe14d3ac`) |
| N6 | delay reconstruction on band-limited noise | model equals reference within ADEQUATE to d 16, FAITHFUL to d 4 (worst 4.5e-6 at d 20); the reference's error does not fall at one pair beyond 1.5x the sampling floor (theta omega 8, d 8 to 12; 30 more rising pairs lie within 1.5x the floor, exempt by L0-N's decision rules), a single noise realisation's (the exact LMU's expected error falls there, 0.899 to 0.814); the docstring's e_reg 0.035 is its grid's half-sample floor | P6 FAITHFUL (POST HOC on the one pair) | `n6_delay_reconstruction.json` (`1af36b8c91908762af90baa2eedc1a11fac611d2ef00090dc00b6130318a1a9d`) |
| N7 | the study's operating points | 44 datasets; gaps 1, 2, 3 or 4 calendar days; no interior zero gap; 97 (d, theta, look-back) tables; the app-built model declares `time_unit` "steps" | J10 LOW; J7c; P12's lead | `n7_operating_points.json` (`a1c9775396787747184aed6d1ac3e5b7091896e3975511e25d7c90bde6de16b6`) |
| G1 | each study cell's grade on its own inputs | below | J2 HIGH | `cell_grades.json` (`1317b7fc8eff209c341dd409f3a5d410c54b7f5c79c4f351f86f0d1f4d54f4c4`) |
| N8 | every DEFECT cell recomputed with the reference memory | all 674 records reproduced bit for bit, then recomputed; statements change (below) | J2 HIGH (PR-6.2 clause 2) | `n8_recompute.json` (`23f523a554b7888c0022fd1e395278bffe5f289a11cd0f475abeacb91586a40f`) |

**Cell grades (gate G1's input).** 1,004 cells (4,960 records): FAITHFUL 372 (960 records), ADEQUATE 495 (3,326),
DEFECT 137 (674).

| d | 1 | 2 | 3 | 4 | 6 | 8 | 12 | 16 | 24 | 32 |
| --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- |
| FAITHFUL | 96 | 24 | 24 | 24 | 24 | 180 | | | | |
| ADEQUATE | | | | | | 12 | 24 | 459 | | |
| DEFECT | | | | | | | | 89 | 24 | 24 |

The 89 d 16 DEFECT cells are DEFECT per column only (normwise about 6e-9), on raw inputs, 87 at theta below the
window span and two at the data-driven theta (one on fold 0's training rows, one, `aapl_2015-2022_lb256`'s
`cost_basis` column at 1.3e-6, on fold 1's); their worst columns are `total_shares` (50 cells), `cost_basis` (29),
`week52_low` (6) and `week52_high` (4), up to 0.067 of a column's spread.

**N8's statement changes under PR-6.5** (every one of the 674 records reproduced bit for bit first; the ledger script
recounted the flips and crossings from the per-cell records):

- Unchanged: every A.6 outcome (0 flips); every cv_r2 and pooled R2 sign (0 crossings over the 507 cells judged by
  rule (c)); every d trend's argmax (C.2: d 1 best; F.2: the optimum in d 2 to 8); F.2's stated decline past the
  optimum; "dm_t falls from +3.86 at d 1 to +2.67 at d 32" (+2.81 recomputed); "d 16 below the best of d 2 to 8 on 12
  of 12"; C.2's d range; E.2's guard-pair range.
- Changed (rule (b), stated comparisons; two): E.2's "clamp + const_guard + null_abstain ranges from -0.036 (d 24)
  to -40.65 (d 1)": the worst row is now d 32 at -316.7 (on the reference memory two `sector5_2017-2024_lb32` cells
  blow up in folds 3 and 4, where the eigen-route memory the study ran gave -0.25 and -0.09; the two reference legs
  agree to about 3e-12); E.2's "all three together beat the pair on every d row": 9 of 10 (13 of E.2's 20 rows;
  every theta row unchanged).
- Holds under rule (b), changed in value: F.2's "At d 32 AAPL drops to -0.0108 (2 of 4 datasets > 0)": the AAPL
  d 32 mean crosses 0, to +0.0019 recomputed, through one cell's rule-(c) change (`aapl_2017-2024_lb64`, -0.0565 to
  -0.0046); its count (2 of 4) and its drop from d 3 (+0.0499) are unchanged, so by PR-6.5 (b)'s test (count or
  direction) the statement holds. L0-N counted it changed (three statements, as `n8_recompute.json` records) by
  applying rule (c)'s margin to the 4-dataset mean, a test PR-6.5 does not state (result review, lane R).
- Changed (rule (c), 12-dataset means beyond max(0.005, 0.1 |mean|)): 13 of the 69 affected means, 12 of them worse
  on the reference memory and one better. At d 32, all four worse: S4's two guard rows (`null_abstain`, alone and
  with `const_guard`: -0.060 to -0.070 each) and S4b's two clamp rows (the clamp alone, -0.095 to -316.8; with
  `const_guard` and `null_abstain`, -0.041 to -316.7). At d 16, eight of nine worse: S1's theta 5 and theta 10 rows
  (-3.3e11 to -1.1e27; -4.2e11 to -4.0e13), `std_guard` at theta 5 and 10 (-1.2e11 to -1.1e27; -4.4e11 to -4.0e13),
  the three multi-theta rows (-1.2e12 to -4.1e23, -6.1e12 to -4.6e24, -1.1e12 to -4.4e23) and clamp-features (-63.6
  to -96.9); the one that improves is E.1's `null_abstain` at theta 5 (-3.3e11 to -0.42). Eleven of the 13 are
  blow-up means (as run, recomputed or both), compared by difference although PR-6.5 judges blow-up cells by A.6
  outcome and fold rank. No second path covered any of them; the one d 16 cell the second path did run differed
  beyond its tolerance, so the nine d 16 recomputed values are reference-limited, while S4b's two rest on reference
  legs that agree to about 3e-12. The correct memory does not remove the C.3 blow-ups at theta 5 and 10: for every
  such row but `null_abstain`'s it enlarges them. The values a second path or the two reference legs confirm are
  F.2's AAPL d 32 mean, E.2's two changes and S4's d 32 rows (result review: R-9, L0R-A-12).
- Cells changed: 42 (23 by rule (c), 19 by the blow-up rule).
- Second path: the d 24 and d 32 cells agree to 2.2e-16 in every fold r2; one d 16 multi-theta RFF cell differs by
  4.2e-5, outside L0-N's pre-stated tolerance (its two reference legs differ by 6.4e-8 of a near-constant column's
  spread, which its out-of-support standardised columns amplify).

## 7. E1's presence (PR-6.4)

**Verdict: SUPPORTED.** Its grounds, each sufficient under PR-6.4's first sentence: J2 is a DEFECT row graded HIGH; N3
and N4 grade DEFECT at operating points the study ran (N3 at the study's d 24 and d 32 points; 137 of its 1,004 cells
on their own inputs); and J6 is a DEFECT row graded HIGH. Two questions about how PR-6.4 reads were raised at assembly;
both are answered below from the pre-registration's text alone, and neither changes the verdict.

**(a) Do the UNDOCUMENTED-DEVIATION rows P4 and P14 bear on E1's presence at all?** PR-6.4 says: "REFUTED when every
paper-clause row (P1 to P14) is FAITHFUL, EXTENSION or DELIBERATE-OMISSION, no DEFECT is graded above LOW, and every
check and comparison passes its gate at every operating point the study ran (the plan's E1 row; DOC-DEFECT rows
exempt: PR-0.7 (6)); otherwise, short of SUPPORTED, UNDETERMINED", and later: "an UNDOCUMENTED-DEVIATION goes to E2
where it omits or changes a component of the paper's architecture and to E3 where it changes the drive, the
representation or the time units ... None of them supports E1's presence."

- Literal reading: they never *support* presence, but they do bear on the REFUTED branch, because REFUTED requires
  every P row to be FAITHFUL, EXTENSION or DELIBERATE-OMISSION and an UNDOCUMENTED-DEVIATION is none of those; while P4
  and P14 stand, E1 short of SUPPORTED could never be REFUTED: it would be "present, low relevance" while a DEFECT
  graded LOW stands (P3, and J7 since the result review; PR-6.4: a DEFECT exists, every DEFECT is MEDIUM or LOW, and
  neither SUPPORTED nor REFUTED holds), and UNDETERMINED only with no DEFECT left. Verdict now: SUPPORTED.
- Purposive reading: routed to E2 and E3, they lie outside E1 altogether, neither supporting presence nor blocking
  REFUTED. Verdict now: SUPPORTED.
- **The text supports the literal reading.** The REFUTED clause enumerates three classes; the routing sentence speaks
  only to support; and the pre-registration states exactly one exemption from REFUTED's condition, for DOC-DEFECT
  rows, recorded as a departure from the plan (PR-0.7 (6)). An exemption for UNDOCUMENTED-DEVIATION rows would have to
  be read in, and the plan's E1 row enumerates the same three classes. The reading that PR-6.4 sends these rows
  "never to E1's presence" holds for support but not for REFUTED, so v0.1's statement that REFUTED is unavailable
  while P4 and P14 stand is kept, now stated as concerning the REFUTED branch only. P3, a DEFECT graded LOW on a P
  row, blocks REFUTED too. The result review concurs with the literal reading (lanes L and A; section 13); it would
  matter only if every ground of SUPPORTED were withdrawn.

**(b) Does J6, a readout DEFECT, count toward E1, whose plan row is titled "the memory's mathematics, discretization,
numerics or drive timing are wrong"?** PR-6.4's test is "a ledger row is a DEFECT graded HIGH"; the plan's E1 presence
column reads "a paper clause or Juniper item (J1 to J11) the code gets wrong, graded HIGH by L0".

- Operative reading: J6 is a ledger row and a Juniper item, a DEFECT graded HIGH, so it supports presence. Verdict:
  SUPPORTED.
- Title reading: the readout is not the memory, so J6 is a DEFECT outside E1 and supports no explanation's presence.
  Verdict: SUPPORTED (J2 and the checks at the study's operating points remain).
- **The text supports the operative reading**: both the pre-registration's test and the plan's presence column name
  any ledger row or Juniper item, and the title states no criterion; the plan's E1 prior lists the study's C.3 and E.1
  fixes (R1, R2), which repair this very readout, under E1. Against it, E1's share (PR-6.6) is the factorial's MEMORY
  main effect (and ALIGNMENT's where credited), so a readout defect supports presence with no estimand for its share.
  The result review concurs with the operative reading (lanes L and A) and adds the consequence for S: E1's share, as
  PR-6.6 measures it, covers J2's correction (MEMORY) only, so a REFUTED share cannot be read as covering J6; J6's
  share is NOT MEASURED unless a logged amendment adds the readout's correction (the intercept-only fit when GCV
  prefers it) as a factor or an arm. That amendment is a candidate for L5's pre-registration, post hoc; the
  pre-registration is not edited here.

DELIBERATE-OMISSION rows go to E2 (P7, P8, P11, P13), as does P14; P4 goes to E3, whose ALIGNMENT factor it is
(PR-7.5), since O3 is not graded a DEFECT, and so does J10 (a change of the drive at an interior zero gap, none in
the study's data). Whether the docstring's "the only change" sentence makes P4 a DEFECT, which would credit
ALIGNMENT to E1 (PR-7.5), is the result review's open question for S (section 4). E1's share is not L0's to decide:
it is the factorial's MEMORY main effect (PR-6.6), with N8's recomputations reported beside it.

## 8. Defects, documentation defects and their issues

Every draft of line L0 (and line L3's overlapping one) is consolidated in `tmp/reeval/l0p/ISSUES_TO_FILE.md`, with
each entry's target, final text and bearing on the adjacent arc:

| Item | Target | Rows | Bears on R1 to R4 |
| --- | --- | --- | --- |
| 1 | comment on juniper-recurrence#248 (L0-N's extension) | J2, J11c, X4 | R1, through item 2 |
| 2 | comment on #245 (R1): the rounding floor its threshold assumes | J2, J6c | R1 |
| 3 | comment on #246 (R2): the L0 classification, and a confound in the study's measurement of the prototype | J6, J2 | R2 |
| 4 | comment on #247 (R3): the drive timing, measured and classified, and the interior zero gap | P4, J10d | R3 |
| 5 | new juniper-recurrence issue: docstrings (merging L0-N's and L0-P's drafts) and `decode_weights(0.0)` | J11b, J11c, J11d, J11e, J11f, J11g, the readouts' docstrings (J6), P3 | no |
| 6 | new juniper-recurrence issue: `describe_topology()` and `time_unit` (merging L3's and L0-P's drafts) | J7c | R3 |
| 7 | new juniper-ml issue: the design record and the prior audit | X1 to X4 | no |

Every DEFECT has an issue: J2 (#248, item 1), J6 (#246 and #245, items 3 and 2), P3 (item 5), J7 (item 6).

## 9. The annotations' disposition

The annotated copy carries 141 `/Ink` strokes on 9 of its 10 pages (65 on page 3), in 28 groups. None is handwriting:
123 are highlighter swipes over printed text, 15 are stylus taps (the 4 out-of-scope taps over no text, 11 inside
highlighted passages), and 3 are other marks (a scribble over a citation and two short marks); no stroke is taller
than 31.7 pt, and nothing was illegible. A reading is therefore the printed text a group highlights, cross-checked against the words each stroke passes over (poppler's `pdftotext
-bbox`). All 28 groups are dispositioned (`reports/2026-12-03_lmu-skill-reevaluation/l0/annotations/disposition.md`,
with each group's page, box, colour, reading and ledger rows; the grayscale crops `pNN-gMM.png` and overviews
`pageNN_overview.png` beside it): 24 to ledger rows and 4 out of scope (taps with no content).

The highlights fall on the paper's layer (equations (6) and (7), the hidden state, the kernels and encoders: page 3,
rows P7 and P8), its training and optional variants (P9, P11), its experiments' headings and its one forecasting task
(P12, P14), section 4's characteristics (P13), several memories per layer (J3), the spiking-precision passage the
design record misreads (X1), and the memory's source, reference [38] (P1, P2, P6). No annotation marks the
discretisation (equations (4) and (5)), where the drive-timing deviation lies (P4).

## 10. The plan's leads, re-derived

| Lead (the plan's Part 3.2 or 3.3) | Re-derived by | Outcome |
| --- | --- | --- |
| O1: `lmu_matrices` builds equation (2) | reading `units/lmu_varstep.py` lines 71 to 74; N1 (P2) | confirmed: exact for d 1 to 64 |
| O2: zero-order hold through a one-time eigendecomposition; the model's tests compare `rollout_batch` with `rollout`, which share V and V^-1 | reading lines 112 to 127 and 220 to 233; N3, N4, N8 (J2, X4) | confirmed, and graded: a DEFECT from d 20 (N3), at the study's d 24 and 32 |
| O3: the drive at step k is u[k-1] | lines 161 and 232 against equation (4) and K0's `lmu/lmu.py` lines 193 to 202; N5 (P4) | confirmed exactly; an UNDOCUMENTED-DEVIATION |
| O4: no hidden state, encoders or kernels; only the readout trained; D-WS4-1 deliberate | reading `model.py` and D-WS4-1 (P7, P8, P11) | confirmed; DELIBERATE-OMISSION |
| O5: the module docstring says the read-in is trained | `units/lmu_varstep.py` lines 22 to 24 against lines 170 to 172 and D-WS4-1 (J11d) | confirmed; DOC-DEFECT |
| O6: a data-driven theta; the paper sets theta per task, its code T - 0.5 | `model.py` line 180; K0's `experiments/capacity.ipynb` cell 2 (counted from 0), line 61 (index 60; J7b, P12) | confirmed; the default reproduces the paper's theta = the sequence summarised |
| O7: docstrings cite notes by pre-2026-07-04 names | the five paths checked against `notes/` (J11e) | confirmed |
| Part 3.3: juniper-recurrence#248 (about 2e-9 at d 16, 6e-5 to 8e-5 at d 24, 3.6% to 5.4% at d 32) | N3 against an extended-precision reference (J2) | confirmed in kind: 5.0e-9 at d 16, 2.2e-4 at d 24, 9.5e-2 at d 32 |
| Part 3.3: R1's threshold crossed from d 17 (4e-9 at d 16, 3e-8 at d 17, 1e-6 at d 20) | N3 | confirmed: 5.0e-9, 3.7e-8 and 1.3e-6; per column, near-constant columns fail from d 8 (N4) |
| Part 3.3: an interior zero gap drops an observation | reading `units/lmu_varstep.py` lines 186 to 189 and 226 to 232; N4; N7 (J10) | confirmed exactly; none in the study's data |
| Part 3.3: `time_unit` is "steps" for every app-built model | `model.py` line 93; `_readout.py` lines 112, 120, 136; N7 (J7c) | confirmed |
| Part 3.3: "Abar is a contraction" is false in the 2-norm for d >= 3 | `derivations.contraction` (float64 and exact) and N3-contraction (J11b) | confirmed by three paths |
| J11's lead: "HiPPO-LegT" true only up to a change of basis and a factor 2 in theta (the plan's Part 9, K2) | Gu et al. (2020), Theorem 1 and Appendix D.1 (J11a) | not confirmed: the claim is true of the cited paper; the lead describes the S4 repository's normalised code |
| Part 3.3: the capacity notebook sets theta = T - 0.5 | K0's `experiments/capacity.ipynb` cell 2 (counted from 0), line 61 (index 60; P12) | confirmed; Figure 3's misalignment itself is L4's and L5's |
| Part 3.3: the Mackey-Glass task is a recall in K0's code | not re-derived here (K0's notebook fetch timed out) | L4's and L5's (T2.1) |
| Part 3.3: juniper-data#562 | not L0's | LD's |

## 11. Findings bearing on the adjacent R1 to R5 arc

To be reported to that session first (the plan's Part 4.3); the texts are items 2 to 4 and 6 of
`tmp/reeval/l0p/ISSUES_TO_FILE.md`.

- **R1** (#245): the rounding floor R1's 1e-8 threshold assumes is passed normwise at d 17, and per column near-constant
  columns just above the threshold carry noise above 1e-6 of their spread from d 8 and in 89 of the study's d 16 cells.
  N8 also shows R1's own prototype rows (`const_guard`, alone and with `null_abstain`) unchanged by the reference
  memory at every theta of the guard grid, while the unguarded rows blow up on it too (theta 5: -3.3e11 as run,
  -1.1e27 recomputed): fixing #248 does not remove what R1 guards against.
- **R2** (#246): the L0 ledger grades the null-model abstention a DEFECT, HIGH; part of the study's measurement of the
  `null_abstain` prototype ran on a corrupted memory (E.1's theta 5 row: -3.3e11 as run, -0.42 recomputed, the only
  one of the nine moved d 16 means that improves; S1's theta 5 row without the prototype grows from -3.3e11 to
  -1.1e27).
- **R3** (#247): the drive timing is confirmed exactly and classified as an UNDOCUMENTED-DEVIATION (not a DEFECT;
  whether the docstring's "the only change" makes it one is the result review's open question for S); an opt-in
  alignment would change which of two same-time observations an interior zero gap drops (J10; none in the study's
  data); the `time_unit` and topology issue (J7, a DEFECT graded LOW) touches the app schema R3 changes.
- **R4**: nothing from L0.

## 12. `main`'s later deltas to the model package

Read-only comparison of tag `juniper-recurrence-model-v0.6.0` (`2c5a419c`) with juniper-recurrence `main` (head
`f8536a1f`, 2026-11-30, unchanged since the plan read it): 28 commits ahead, 55 files changed; within the model
package's source, only `juniper_recurrence_model/data.py` differs, by one comment line (line 48: "pending the owner's
re-ruling" became "pending the Overtoad's re-ruling"). The package's `CHANGELOG.md`, `README.md` and tests changed too.
No ledger row changes on `main`. The issues the adjacent arc filed (#245 to #248) had not landed.

## 13. Validation record

### Result review, 2026-12-03 (HIGH rigor, three lanes)

Three blind lanes (the plan's Part 5) re-derived the evidence from the paper, the pinned code and L0-N's outputs rather
than from this note. Their findings and fixes are archived in
`reports/2026-12-03_lmu-skill-reevaluation/validation/l0-review/`: `lane-L_findings.txt`, `lane-R_findings.txt`,
`lane-A_findings.txt`, the matching `lane-*_fixes.json`, lane L's independent ledger `lane-L_ledger_lane_L.md` with its
freeze record `lane-L_FREEZE.txt` (which holds the sha256 of every lane-L script and output), and the two outputs of
lane L's GCV check that row J6 cites (`lane-L_l0r_lane_l_gcv.json`, `lane-L_l0r_lane_l_gcv_summary.json`). The editor's
skips, merges and own fixes are `editor_fixes.json` there, the applier's reports `editor_apply_log.txt` and the output
check `editor_output_verification.json`. The lanes' scripts stay in `tmp/reeval-l0-review/` (gitignored). None was
copied, because none passes every gate of the arc's common rules: none carries the file header or the
pre-registration constant, and lane L's GCV check imports the pinned model by path without `activate()`.

- **Lane L: the independent ledger.** It wrote a ledger from the paper, the pinned code (all 9 model and 4 app files
  sha256-verified against the pins manifest) and the three design notes alone, froze it at 19:39:22Z (sha256
  `3808fa4e…`) before opening the line's ledger, note, outputs, scripts or issue texts, then diffed it row by row. 21 of
  the 25 rows agree in verdict and grade class. Of the four that differ, the review keeps the line's J9 (raw levels
  are the study's input choice, E3) and J10 computation, and takes lane L's J7 (L0R-L-2); P3 is decided against
  lane L (below). Its checks, at one BLAS thread on synthetic inputs, matched what decides J2 and E1: the paper's
  mathematics passes exactly (2d Pade moments for d 1 to 24 and 32), and its joint-action metric and window-end check
  both grade the study's d 24 and d 32 points DEFECT. At d 20 the joint-action metric is ADEQUATE (5.6e-7) where N3's
  per-matrix maximum is DEFECT: two admissible metrics over different dt/theta ranges. Beyond the line it showed J6's
  failure is generic (L0R-L-5).
- **Lane R: re-probe and re-run.** In a clean shell (`env -i`, `activate()` first, one BLAS thread, at most four
  workers) it ran the committed scripts byte for byte into its own directory. All matched:
  - 240 of 240 locators (file sha256, line, quote) and 112 prose line references, read in their intended file;
  - N1 to N6, N3-contraction, N3 and N4 bit-identical (38,049 compared values);
  - N7 identical in every field for 554 of the 1,004 cells (every cell at d other than 16, every d 16 DEFECT and nine
    near the gate; the other 450 d 16 cells, all below 3.3e-7 of the gate, were not re-run, for the CPU cap);
  - G1's counts from the stored values, with no grade mismatch;
  - N8: 65 sampled records reproduce the stored fold r2 bit for bit and then the line's recomputation exactly, and its
    own PR-6.5 evaluator over all 674 records finds the same 42 cells and 13 of 69 means, no A.6 flip and no crossing.

  Second paths: N3's reference by an mpmath eigendecomposition at 100 digits, and the four decisive d 16 boundary
  cells re-graded in extended precision (ratios to 7 or 8 digits). 1.37 CPU-hours.
- **Lane A: attack every verdict class and grade, defaulting to "not shown".** Re-derived and matched:
  - N3 at nine of the study's own points against an mpmath `expm` at 60 digits (d 24 5.6e-5 to 2.4e-4 and d 32 0.023
    to 0.105, DEFECT; d 16 ADEQUATE), so SUPPORTED stands on its numeric ground whatever the row verdicts;
  - N8's recounts (0 A.6 differences, 0 crossings, 42 cells split 23 and 19);
  - P3's transfer-function coefficients in exact rational arithmetic, equal to L0-N's post hoc fields to the last digit;
  - the annotations (141 strokes; twelve groups rendered and read, every reading matching).

  New evidence: N6's expected error by two paths (L0R-A-7).
- **Findings**: 0 BLOCKER, 2 MAJOR, 28 MINOR, 10 NIT (lane L 0, 6 and 2; lane R 0, 10 and 5; lane A 2, 12 and 3).
  Every finding is accepted except L0R-L-1, decided against (P3, below). Of the 95 fixes, 59 applied as written, 30
  were merged by hand where they met another lane's text or a decision, and 6, L0R-L-1's own, were rejected; the P3
  halves of L0R-L-1c to L0R-L-1h were dropped in their merges. Beyond the fixes files the editor corrected
  `checks_summary.md`'s body where lane R's findings say "likewise", applied L0R-A-17 (no fixes entry), carried J7's
  and J10's new classes into every count and list, routed J7 to E1 as every DEFECT is, and wrote the review's answers
  into the ledger's text.

| ID | Severity | Finding | Verdict |
| --- | --- | --- | --- |
| L0R-L-1 | MINOR | P3's rule demanded exactness of the float theta' = 0 decoder; PR-6.3 grants N2 a float64 alternative | REJECTED: P3 stays DEFECT, LOW; recorded as a dissent (below; ledger row P3; section 4) |
| L0R-L-2 | MINOR | J7's false "steps" is emitted by code, so it cannot be a DOC-DEFECT | APPLIED: DEFECT, LOW, routed to E1; counts and sections 4, 5, 8 follow |
| L0R-L-3 | MINOR | P4's "no document claims equation (4)'s timing" overlooks the docstring's "the only change" | MERGED with L0R-A-4: the one basis for a DEFECT reading, its PR-7.5 consequence, an open question for S |
| L0R-L-4 | MINOR | `rollout_batch`'s "evolves exactly as rollout would" is false and unrecorded | APPLIED: sub-item J11g and issue item 5 point 7, N4's figures corrected per R-6 |
| L0R-L-5 | MINOR | J6 has no check of its own; the app's `settings.py` repeats the claim | APPLIED: the generic check, `settings.py` lines 208 to 213, issue item 3; outputs archived, named in J6's evidence |
| L0R-L-6 | NIT | Three readout docstring statements are unrecorded | APPLIED: issue item 5 point 8 and title; P3 keeps its "Code, minor" heading |
| L0R-L-7 | NIT | J11's evidence still called J11c "(pending)" | APPLIED |
| L0R-L-8 | MINOR | Question (b)'s consequence for S was not stated | APPLIED: section 7 (b) and J6's routing, with the amendment candidate |
| R-1 | MINOR | F.2's AAPL d 32 statement holds under PR-6.5's count-or-direction test: two comparisons change, not three | APPLIED: Answer, sections 4 to 6, ledger J2, `checks_summary.md`, item 1 |
| R-2 | MINOR | Item 5's ranges contradict N4 (d 19 DEFECT; d 8 per column) | MERGED with L0R-A-13 |
| R-3 | MINOR | The suggested d >= 20 guard admits d 19 and leaves the 89 d 16 cells | APPLIED |
| R-4 | MINOR | The plan's sha256 matched no version | APPLIED: `b6e5b82e…`, equal to the plan on `origin/main` |
| R-5 | MINOR | N6's "2.7e-6 at d 20" and "18% to 87%" are single cases | APPLIED: note, ledger P6, `checks_summary.md`, item 1 |
| R-6 | MINOR | Rollout against `rollout_batch` "7.6e-9 and 0.19" is one case; the maxima are 3.8e-8 and 1.06 | APPLIED: items 1 and 5, `checks_summary.md`, ledger X4 and J11g |
| R-7 | MINOR | N7's procedure reproduces the exact grade, but its ratio to two digits, not four | APPLIED (`checks_summary.md`) |
| R-8 | MINOR | Two of the 89 d 16 DEFECT cells are at the data-driven theta, one on neither stated condition | APPLIED: note, items 1 and 2, `checks_summary.md` |
| R-9 | MINOR | The nine changed d 16 means were described through the one that improves; eight grow | MERGED with L0R-A-12 and L0R-A-1: every changed mean with its direction |
| R-10 | MINOR | The post hoc per-weight reading is not PR-6.3's per-coefficient gate, which fails too | MERGED into the P3 text |
| R-11 | NIT | 11 bare line references follow another file's name | APPLIED |
| R-12 | NIT | Notebook line numbers are 0-based, unstated | APPLIED, reworded: cell and line both count from 0; stated once in `ledger.md` |
| R-13 | NIT | N6's "(1 pair)": 31 rising pairs, 30 exempt by the rules; the code words the exemption differently | APPLIED in the text; the code's alignment is deferred to any re-run |
| R-14 | NIT | E.2's statement was 14 of 20 rows; recomputed, 13 | APPLIED: note, ledger J2, `checks_summary.md` |
| R-15 | NIT | N3 tested d 20 to 32, 48 and 64 only | APPLIED: item 1, ledger J11c, `checks_summary.md` |
| L0R-A-1 | MAJOR | Item 2 omits that R1's `const_guard` rows are unchanged on the reference memory while unguarded rows blow up there too | APPLIED: item 2 and section 11 |
| L0R-A-2 | MAJOR | Item 1 places E.2's clamp blow-up on the eigen-route memory; it happened on the reference memory | APPLIED; section 6 and ledger J2 say so too |
| L0R-A-3 | MINOR | J6c shows none of PR-6.1's DEFECT clauses | APPLIED: EXTENSION; J6's DEFECT rests on J6b |
| L0R-A-4 | MINOR | P4's ground must weigh the "only change" statements, since PR-7.5 depends on it | MERGED with L0R-L-3 |
| L0R-A-5 | MINOR | With a LOW DEFECT, PR-6.4's fallback is "present, low relevance", which `pr64()` could not emit | APPLIED; J7 named beside P3 |
| L0R-A-6 | MINOR | The post hoc reading set a per-weight figure against a per-coefficient gate | MERGED with R-10 |
| L0R-A-7 | MINOR | P6's post hoc ground misdescribed the failed pair: one noise realisation, not the mathematics | APPLIED, with R-13's count |
| L0R-A-8 | MINOR | P1's, P5's and J9's FAITHFUL must say their numerics are counted in J2 | APPLIED: ledger; a sentence after section 4's counts |
| L0R-A-9 | MINOR | J10d has no design-record citation: UNDOCUMENTED-DEVIATION, LOW, to E3 | APPLIED; J10 follows (counts; sections 4, 5, 7, 8) |
| L0R-A-10 | MINOR | P4, P11 and P14 cite the wrong PR-6.2 clause or rungs | APPLIED; section 5's rung range likewise |
| L0R-A-11 | MINOR | J6b's DEFECT must cite W5.9 and rule out the DOC-DEFECT reading | APPLIED: ledger J6, section 4 |
| L0R-A-12 | MINOR | The 13 changed means were not flagged as blow-up means with no second path | MERGED with R-9 |
| L0R-A-13 | MINOR | Item 5's per-column range is d <= 6 | MERGED with R-2: d <= 6 on every gap pattern, d <= 12 without interior zero gaps |
| L0R-A-14 | MINOR | Item 4 omits the interior zero gap's interaction with R3's alignment | APPLIED; section 11 too |
| L0R-A-15 | NIT | "No sign change" stood beside a sign change | MERGED with R-1 |
| L0R-A-16 | NIT | 11 of the 15 taps overlap printed words | APPLIED |
| L0R-A-17 | NIT | P13d omits that section 3.6 names a large-d fallback | APPLIED by the editor (no fixes entry): P13d's note |

- **P3, decided against lane L.** Lanes A and R re-derived both of N2's criteria: under the pre-stated rules P3 is a
  DEFECT either way, and PR-6.3's per-coefficient gate on the transfer function fails too (orders 1 to d - 1 at
  2.6e-19 where they are exactly 0; order d's relative error above 1e-12 from d 9, 289 at d 32). P3 stays DEFECT,
  graded LOW. **Lane L dissents (L0R-L-1)**: the per-weight deviation of `decode_weights(0.0)` is at most 8e-15 (to
  d 32), the exactness the rule demands is stricter than float64 permits for this decoder, and the relevance is LOW
  either way. The dissent is recorded in ledger row P3 and section 4. It changes no routing and nothing E1's verdict
  rests on.
- **The review's other decisions.**
  - J7 becomes a DEFECT graded LOW, since code emits the false unit (L0R-L-2).
  - P4 stays an UNDOCUMENTED-DEVIATION.
  - J6 stays a DEFECT graded HIGH, on J6b and W5.9 (L0R-A-11), with lane L's generic check; J6c is an EXTENSION.
  - Two stated comparisons change under PR-6.5, not three (R-1).
  - The issue texts carry N4's grades and the two MAJOR findings, and none cites only the improving mean.
- **The questions v0.2 left open.** P3's rule against L0-N's post hoc reading: above. P6's post hoc FAITHFUL: it
  stands, still POST HOC (lane L agrees; lane A re-grounds it, L0R-A-7). PR-6.4's two readings (section 7) are both
  moot for presence, which J2 alone makes SUPPORTED:
  - (a) Do the UNDOCUMENTED-DEVIATION rows bear on E1? Lane L: yes, they block REFUTED and never support presence (the
    literal reading; PR-0.7 (6) exempts DOC-DEFECT rows only). Lane A: the literal reading is the text's and the
    verdict does not change, but the fallback with a DEFECT graded LOW is "present, low relevance", not UNDETERMINED
    (L0R-A-5). Lane R: outside its lens; its re-runs confirm the ground that makes the question moot (N3, N4, G1).
  - (b) Does J6, a readout DEFECT, count for E1? Lane L: yes for presence (the operative reading), but no PR-6.6
    factor carries J6's correction, so its share is NOT MEASURED without an amendment (L0R-L-8). Lane A: yes, the
    operative reading is the text's (neither PR-6.4 nor the plan's presence column carries a memory-only qualifier),
    and the verdict is the same under either reading. Lane R: outside its lens.
- **Open questions for S.**
  - P4: whether the docstring's "the only change" sentence makes P4 a DEFECT. If it does, PR-7.5 credits ALIGNMENT to
    E1 instead of E3.
  - J6's share: PR-6.6 measures only MEMORY and ALIGNMENT, so no factor measures a readout defect. Adding the
    readout's correction as a factor or an arm is an amendment candidate for L5's pre-registration (post hoc). The
    pre-registration is not edited here.
- **Outputs.**
  - The ledger script changed, so it was re-run under the pins (`activate()` first, one BLAS thread). It hash-verified
    L0-N's outputs again and rewrote `ledger.md`, `ledger.json`, `annotations/disposition.md` (its generation time
    only) and the table fragment that section 4 copies. The counts are those of section 4, 244 locators are verified
    (four added), and E1 is SUPPORTED on the same grounds.
  - `checks_summary.md` was regenerated by the checks script's `summary` command after its body
    (`tmp/reeval/l0n/checks_summary_body.md`, gitignored) was corrected. Before the correction the command
    reproduced the v0.2 file byte for byte.
  - Nothing that computes a check changed: the checks and N8 scripts are as they were, and every L0-N output still
    has the sha256 `checks_summary.md` lists (`editor_output_verification.json`). No PNG under `annotations/` was
    touched.
- **Left unchanged, on purpose.**
  - The header and table of `checks_summary.md`: the checks script generates them, and changing the script would
    change the sha256 every output records. The body's opening paragraph corrects three of their cells (R-10, R-13,
    R-15) and dates the status line instead.
  - `n8_recompute.json`, which still counts three changed statements under L0-N's reading (R-1).
  - The alignment of the checks script's N6 exemption test with its rule (R-13), deferred to any re-run.
- **Gates.**
  - The ledger script, the one L0 script that changed, passes G-TMP, G-PATH, the CodeQL prescreen (0 predicted
    alerts) and pre-commit, which changed nothing. It and the other three L0 scripts pass the module-level
    loop-variable check (0 found).
  - The note passes pre-commit. It is outside G-TMP's and G-PATH's scope, and holds no system-temp or
    home-directory literal.
  - The configuration excludes `reports/`, so the archived files were checked directly: every JSON file parses,
    and none holds a system-temp or home-directory literal (the apply log's paths are repo-relative).
  - `editor_output_verification.json` records the output checks, all matching: the 10 L0-N outputs
    `checks_summary.md` lists, the regenerated files against `ledger.json`'s provenance, and the 37 annotation
    renders against `annotations.json`.
- **Verdict**: no lane found a BLOCKER; the note stands with the fixes above, as v0.3.
