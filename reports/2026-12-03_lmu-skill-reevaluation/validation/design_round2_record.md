# LMU Skill-Study Reevaluation -- Design Review Round 2 Record

**Plan reviewed**: `notes/JUNIPER_2026-12-03_JUNIPER-RECURRENCE_LMU-SKILL-STUDY-REEVALUATION-PLAN.md`
**Versions**: v0.2 (reviewed; frozen as the worktree scratch file `tmp/reeval-design-r2/plan_v0_2_frozen.md`, 896 lines,
sha256 `4dbcdc4d7364523f9b24fecebd0417b4f8d0f3478f1724599e0677cc96309268`) and v0.3 (round-2 corrections and the orchestrator's ten corrections applied, 946
lines, sha256 `a98eb0c79e537f2a7b19fedbe5b15eca2856568ac574d9cf9649d4d50c240140`, frozen for round 3 as `tmp/reeval-design-r3/plan_v0_3_frozen.md`; before the orchestrator's corrections 944 lines, sha256 `590ab4266dc8c72c67632c4dc5e95cdf04ac5ce9aded65a749996fb2c056856c`)
**Date**: 2026-12-03 (UTC)
**Inputs** (worktree scratch under `tmp/`, not committed): each lane's `findings.txt` and `fixes.json` under
`tmp/reeval-design-r2/lane-X/`, `lane-Y/` and `lane-Z/`; the two hand merges, `tmp/reeval-design-r2/merge_fixes.json`; the orchestrator's ten corrections, `tmp/reeval-design-r2/orchestrator_fixes.json`;
the orchestrator's running log, `tmp/reeval/RUNNING_LOG.md`; the round-1 record as the lanes read it,
`tmp/reeval-design-r2/design_round1_record_frozen.md`.

Part and row references below ("1.2 E0", "5 N3", "10 T1.2") are to v0.3 of
`notes/JUNIPER_2026-12-03_JUNIPER-RECURRENCE_LMU-SKILL-STUDY-REEVALUATION-PLAN.md`. "The study" is
`notes/JUNIPER_2026-12-01_JUNIPER-RECURRENCE_LMU-EQUITIES-SKILL-STUDY.md`; "the round-1 record" is
`reports/2026-12-03_lmu-skill-reevaluation/validation/design_round1_record.md`.

---

## 1. Summary

| Lane | Lens | Findings | BLOCKER | MAJOR | MINOR | NIT | Lane verdict |
| --- | --- | --- | --- | --- | --- | --- | --- |
| R2-X | correction fidelity, amputation and internal consistency (80 of round 1's 87 findings correctly addressed; 7 addressed defectively: DA-1, DA-4, DA-12, DD-5, DB-3, DB-8, DC-1; none missing) | 14 | 0 | 3 | 5 | 6 | yes-with-fixes |
| R2-Y | factual re-probe of every new or changed statement (212 statements: 181 confirmed, 23 wrong, 8 unverifiable) | 17 | 1 | 2 | 4 | 10 | yes-with-fixes |
| R2-Z | technical soundness and executability of the rewritten designs (refute by default) | 29 | 1 | 11 | 15 | 2 | yes-with-fixes |
| All | | 60 | 2 | 16 | 24 | 18 | |

The counts are the per-finding severity labels in each lane's `findings.txt`; each lane's own summary line and the
table of plan Part 14.2 give the same numbers, and R2-Y's statement table recounts to 212 rows (181 CONFIRMED, 23 WRONG,
8 UNVERIFIABLE). The three lanes reviewed v0.2 each blind to the others, aimed at what round 1's corrections changed.

**Decision** (plan Part 14.2): all 60 findings accepted, none rejected. "ACCEPTED, covered by" in the tables below means
accepted, with the named finding's fix standing for its own.

**Application** (plan Part 14.2; `tmp/reeval/RUNNING_LOG.md`, 06:38:29Z). The fixes were targeted, so they were applied
mechanically with `util/ad-hoc/2026-12-03_lmu_reeval_apply_fixes.py` to the frozen v0.2, in lane order X, Y, Z: 87 fix
entries (X 20, Y 26, Z 41), of which 83 applied with no overlap. Y-16 and Z-14 were skipped as covered by X-4 and Y-5.
Y-17's entry and the second of Z-9's two entries (Part 4.2's Phase 2 line) no longer found their text, which X-8 and
X-7 had rewritten, and were merged into it by hand (`tmp/reeval-design-r2/merge_fixes.json`, entries Y-17m and Z-9m).
v0.3 is that result plus four editorial changes (the status line, Q7 in Part 13, which puts Z-27's question to the
Overtoad, and Parts 14.2 and 14.3) and then the orchestrator's ten corrections, O-1 to O-10 in
`tmp/reeval-design-r2/orchestrator_fixes.json`: two table-pipe escapes in 5 N3; 4.8's cost wording (O-3, O-4); R4's
status in 3.3 and 4.3 (O-5, O-6, completing Y-13); D-D's lens in 14.1 (O-7, X-14 (a)); the crossing-check script's
path in 14.2 (O-8); the frozen copies' archive paths in 14.1 and 14.2 (O-9, O-10). The recorder re-ran the application from the frozen v0.2 (scratch under
`tmp/reeval-design-r2/recorder/`): 83 APPLIED, 2 SKIPPED, 2 NOT-FOUND (Y-17 and Z-9's second entry), 0 OVERLAP; with
the two hand merges the result equals `tmp/reeval-design-r2/plan_v0_3_candidate2.md` byte for byte, and its diff to
v0.3 before the orchestrator's corrections is exactly those four editorial changes (round 3's lane F re-applied O-1 to
O-10 to that file and obtained the frozen v0.3 byte for byte).

**Re-derived by the orchestrator before acceptance** (plan Part 14.2; `tmp/reeval/RUNNING_LOG.md`, 06:28:50Z and
06:37:41Z):

- Y-1 and Y-2: the juniper-data `v0.17.1` tag's `generator.py` has no `actions_present`; `market_cap` is set at line
  922, the zero fill is at 925 and `yf.download` at 1003, and absent action columns are set to 0.0 at lines 793 to 799
  (LD3 cites 793 to 798, the comment and the loop that add an absent column; line 799 also fills missing values with
  0.0, by the recorder's reading of the 0.17.1 wheel).
- Y-3: `readouts.py` line 391 caps the RFF width at the fold's rows (`d_out = min(self.n_features_out, n)`).
- Z-29: on the model's own `rollout_batch` against a `scipy.linalg.expm` reference, the normwise memory error is 4e-9
  at d 16, 3e-8 at d 17 and 1e-6 at d 20 (`tmp/reeval/checks/crossing_d_model_route.py`, landed as `util/ad-hoc/2026-12-03_lmu_reeval_crossing_d_check.py`).

**Actions taken** (plan Part 14.2; `tmp/reeval/RUNNING_LOG.md`, 06:37:41Z and 06:38:29Z):

- Z-29's figures were added to juniper-recurrence#248 as a comment.
- The adjacent R1-R5 session was told that R1's constant-column threshold fails from d 17, not d 24. It recorded the
  correction in the handoff that carries R1 to R4 to a fresh session,
  `HANDOFF_2026-12-03_lmu-followups-r5-round2-land-fix-present-uutils-report-then-r2-r1-r3-r4.md` (in its worktree,
  `.claude/worktrees/enchanted-jingling-mccarthy`); R5 is not merged, and the no-stacks hold stands.
- Q7 was added to plan Part 13 (default until ruled: yes, on Q1's terms).
- The round-1 record was corrected for R2-X's X-14 (section 5).

**Rule slips** (none changed a tracked file):

- R2-X: no file written. Its probe, its fix builder and one interpreter query ran with `-I -B` and without
  `PYTHONDONTWRITEBYTECODE=1`; its first `python3 -I -c` reads set the variable, which `-I` makes inert, and imported
  only the standard library; its own `find` showed no new `.pyc`. The harness refused two compound commands before they
  ran (`tmp/reeval-design-r2/lane-X/findings.txt`, "RULE COMPLIANCE").
- R2-Y: its first probe runs used `python -I`, which ignores `PYTHONDONTWRITEBYTECODE=1`, and wrote
  `lane-Y/scripts/__pycache__/probe_n2_exact.cpython-314.pyc` into its own output directory (removed; every later run
  used `-I -B`). The harness refused four compound commands before they ran (`tmp/reeval-design-r2/lane-Y/findings.txt`,
  "RULE SLIPS"). Hence Y-17, and `-B` in plan Part 4.4.
- R2-Z: none reported (`tmp/reeval-design-r2/lane-Z/findings.txt`, "RULE SLIPS"). It ran every process with `-I` and the
  variable, the combination Y-17 shows to be inert; when this record was written no `.pyc` newer than v0.2's freeze
  (05:50Z) existed in `JuniperCascor1`'s `lib/python3.14`, the primary juniper-recurrence checkout or this worktree.

---

## 2. Lane R2-X -- correction fidelity, amputation and internal consistency (`tmp/reeval-design-r2/lane-X/findings.txt`)

| Id | Severity | Finding | Verdict | Where v0.3 changed |
| --- | --- | --- | --- | --- |
| X-1 | MAJOR | Gate G1 could never open: N5 required the gather "exact" against `rollout` reads, which differ from the `rollout_batch` path the model uses (round 2's probe: about 1e-15 at d 4 to 2.6e-2 at d 32) | ACCEPTED | 5 N5 |
| X-2 | MAJOR | Gate G2 did not cover T1.2's runs on the study's datasets, whose raw-input and representation arms could read a data defect (E0) as E3; Part 12 said G2 covered every measurement | ACCEPTED | 4.2 gate G2; 12 (data-defect row) |
| X-3 | MAJOR | Part 3.3 called Figure 3's error a half-step misalignment; lane D-A measured a one-step misalignment | ACCEPTED | 3.3 (Figure 3 row) |
| X-4 | MINOR | T1.2's design-review observation credited D-B's raw-input results to "the raw-input carried rows"; one of the two configurations probed is not a carried row, and rows (c) and (d) were not probed | ACCEPTED | 10 T1.2 (the design-review observation) |
| X-5 | MINOR | T1.2's "20 to 40 CPU hours" was D-B's estimate for a smaller design, and the per-cross-validation times quoted beside it cannot produce it | ACCEPTED | 10 T1.2 (cost); 4.8 (CPU) |
| X-6 | MINOR | N3's DEFECT grade was narrowed to the cells the study ran, leaving d 48 to 100 ungraded; the docstring's "Practical range ~4..64" reached no ledger row | ACCEPTED | 5 N3, J11 |
| X-7 | MINOR | Part 4.2's diagram drew L0 feeding L2, and no longer L0 feeding L4, after LD was inserted | ACCEPTED | 4.2 (diagram: Phase 1's order; the gate labels of Phases 2 and 3) |
| X-8 | MINOR | The rule-slip record omitted a third bytecode file, `util/__pycache__/open_signed_pr.cpython-314.pyc`, which D-B reported as not its own | ACCEPTED | 14.1 Rule slips; 4.4 (bytecode bullet, as merged with Y-17); the round-1 record (section 5) |
| X-9 | NIT | Names v0.2 introduced collide: goals G1 and G2 with gates G1 and G2, the confirmation sets C1 and C2 with L4's comparisons | ACCEPTED | 4.2 gate G1; 10 (the pooled design) |
| X-10 | NIT | Part 5's Risks cited Part 3.3 for d 28, which Part 3.3 does not contain, and stated round 1's leads as fact | ACCEPTED | 5 Risks |
| X-11 | NIT | v0.1's permission for L2 to start with L1 was dropped with no decision recorded | ACCEPTED | 4.2 (first bullet) |
| X-12 | NIT | The pre-registration's integrity check compared against a hash nothing recorded before the run | ACCEPTED | 10 Pre-registration |
| X-13 | NIT | Part 4.8's agent count left out editor runs | ACCEPTED | 4.8 (agents) |
| X-14 | NIT | The round-1 record: D-D's lens not kept verbatim; DC-7's D3 pointer belongs to DB-14 (c); two editor choices unrecorded; editorial resolution 5 is X-1's origin, and X-8's file belongs in its slips | ACCEPTED | 14.1 (D-D's lens, by the orchestrator's O-7); the round-1 record (section 5) |

Rule slip: none; no file written (section 1).

---

## 3. Lane R2-Y -- factual re-probe of new and changed statements (`tmp/reeval-design-r2/lane-Y/findings.txt`)

| Id | Severity | Finding | Verdict | Where v0.3 changed |
| --- | --- | --- | --- | --- |
| Y-1 | BLOCKER | LD3 described juniper-data's `main`, not the 0.17.1 wheel that minted the study's datasets: there is no `actions_present` flag at 0.17.1, an absent action column is zero-filled with no record, and the dataset metas are not in the archive | ACCEPTED | 5A LD3, Sources |
| Y-2 | MAJOR | Part 3.3's juniper-data#562 line numbers were `main`'s, not the minting version's that LD is told to read, and the zero fill is in 44 of 44 registry entries, not 36 of 36 | ACCEPTED | 3.3 (#562 row); 5A Sources |
| Y-3 | MAJOR | The RFF readout caps its features at the fold's training rows (`readouts.py` line 391), so RQ7's "256 features, 189 training windows" and E6's and V6's 256 were false where n < 256 | ACCEPTED | 1.2 E6; 6 RQ7; 8 V6 |
| Y-4 | MINOR | "Abar is a contraction" fails in the 2-norm from d 3, not d 4, and two of the four maxima were misrounded | ACCEPTED | 3.3 (contraction row) |
| Y-5 | MINOR | N2's gate for `decode_weights(0.0)`, "matches 1 to second order", was far weaker than the exact fact, 1 + O(s^d) for every d | ACCEPTED | 5 N2 |
| Y-6 | MINOR | The registries do not all point under `~/.local/state/juniper-experiments/`: the 12 development datasets point into juniper-harcot's reports | ACCEPTED | 4.4 (datasets bullet) |
| Y-7 | NIT | The market-cap scale was understated: 3.1e12 on the development datasets and 5.0e12 on C3's megacap5, not 2.5e12 | ACCEPTED | 5 N4, N7 |
| Y-8 | NIT | K0's fix-branch commit `9e28b7f6` is not the branch head (`40df9279`, which only adds trained models) | ACCEPTED | 9 K0 |
| Y-9 | NIT | K2's float32, bilinear and ZOH facts are in `transition.py`, not the cited `hippo.py` | ACCEPTED | 9 K2 |
| Y-10 | NIT | Keras `expand_nested` also expands nested Sequential models (the LMU layer stays one node) | ACCEPTED | 8 Survey criteria |
| Y-11 | NIT | `describe_topology()` carries three edges and more meta than the plan listed | ACCEPTED | 8 V1 |
| Y-12 | NIT | O2's test locator: the `rollout` comparison spans lines 33 to 42 (d 12, rtol 1e-6), not 33 to 37 | ACCEPTED | 3.2 O2 |
| Y-13 | NIT | Adjacent-arc status: no R1 change cites #248 yet (R1 is to be re-checked against it), R4's citation of #562 is recorded intent, and juniper-ml#2752 is an issue whose fix has not landed | ACCEPTED | 3.3 (#248 row; the #562 row's R4 status by the orchestrator's O-5); 4.3 (no-stacks and findings bullets; R4's status by O-6); 14.1 Actions taken |
| Y-14 | NIT | `model.py` cites D-WS4-1 to D-WS4-3 on lines 8 to 18, not 8 to 14 | ACCEPTED | 3.1 (WS4 build-plan row) |
| Y-15 | NIT | N6: the docstring states no omega (2 rad/s is the cited script's), and D-A's d 28 factor is 6.3x to 7.5x | ACCEPTED | 5 N6 |
| Y-16 | NIT | T1.2's "raw-input carried rows": one of D-B's two raw configurations, linear ridge 1e4, is not a carried row | ACCEPTED, covered by X-4 | 10 T1.2 (X-4's text) |
| Y-17 | MINOR | The bytecode rule did not stop writes under `-I`, which ignores `PYTHONDONTWRITEBYTECODE`; `-B` is needed as well | ACCEPTED | 4.4 (bytecode bullet; merged by hand into X-8's text, entry Y-17m) |

Rule slip: one cache file in its own output directory, removed (section 1).

---

## 4. Lane R2-Z -- technical soundness and executability (`tmp/reeval-design-r2/lane-Z/findings.txt`)

| Id | Severity | Finding | Verdict | Where v0.3 changed |
| --- | --- | --- | --- | --- |
| Z-1 | BLOCKER | A share verdict read REFUTED whenever a corrected run still tied the constant predictor, which a test with no power to see the cause must do (E0, E1, E3 and E7 on returns): the design confirmed its priors by construction | ACCEPTED | 1.2 (the verdicts paragraph: SUPPORTED, REFUTED, NOT MEASURABLE) |
| Z-2 | MAJOR | E4's presence was decided by E5's (both took their yardstick from L1, and a null literature makes every floor exceed it), and E5 read an absence of eligible sources as support | ACCEPTED | 1.2 E5; 1.2 (the paragraph after the table: the SESOI) |
| Z-3 | MAJOR | Shares of interacting causes were credited one at a time from the study's baseline, and the O3 contrast could be credited to both E1 and E3 | ACCEPTED | 11 Method |
| Z-4 | MINOR | E6's "far above, close to" and E7's "differ beyond chance" had no threshold or test | ACCEPTED | 1.2 E6, E7 (presence) |
| Z-5 | MINOR | E0's share counted explained anomalies, not missing skill | ACCEPTED | 1.2 E0 (share) |
| Z-6 | MINOR | E3's presence rested on T1.2 arms that pass by construction (a window-end signal is invisible under `previous`) | ACCEPTED | 1.2 E3 (presence) |
| Z-7 | MAJOR | T3.4's own-ticker feature set cannot test E3's information set, and a winning learner was credited to three explanations at once | ACCEPTED | 10 T3.4 |
| Z-8 | MAJOR | The margins, tests and rules that turn Phase 1's evidence (LD, N8, L1) into E0, E1 and E5 verdicts would be fixed after that evidence is read; N8 had no rule, no bit-exact first reproduction and no handling of blown-up cells | ACCEPTED | 10 Pre-registration (the Phase-1 pre-registration); 11 Method; 5 N8 |
| Z-9 | MAJOR | L2's test rulings must precede L5's pre-registration and T1.2's floor; the plan ran them in parallel | ACCEPTED | 4.2 gate G2 bullet; 4.2 (diagram, Phase 2; merged by hand into X-7's text, entry Z-9m) |
| Z-10 | MINOR | T1.2's in-span signal direction was undefined in scale and, in raw coordinates, lies along the market-cap column juniper-data#562 corrupts | ACCEPTED | 10 T1.2 (signal structures); 10 (the pooled design: T1.2's phase split, in Z-22's text) |
| Z-11 | MINOR | Gate G2's rulings (usable, corrected, excluded) had no criteria fixed before the recomputations, and LD2, LD7 and LD8 cannot fail | ACCEPTED | 5A Recomputations, rulings and issues |
| Z-12 | MINOR | Four `split_ratio` events in the archive are spin-offs, which a share-count split correction would corrupt; the 1.5 threshold misses a 3-for-2 split | ACCEPTED | 5A LD1 |
| Z-13 | NIT | LD4's target, recomputed from the same cache, checks the generator's arithmetic, not the vendor's prices | ACCEPTED | 5A LD4 |
| Z-14 | MINOR | N2's theta' = 0 decoder statement was wrong and, as a criterion, tests only decoder weights 0 to 2 | ACCEPTED, covered by Y-5 | 5 N2 (Y-5's text) |
| Z-15 | MINOR | N3's `np.longdouble` reference is not realisable (numpy and scipy refuse it, and no scaling and squaring in it reaches 1e-12 at dt/theta 10); mpmath is, at small cost | ACCEPTED | 5 N3 |
| Z-16 | MINOR | N4's signal-relative error must be per memory column, and is undefined for numerically constant columns | ACCEPTED | 5 N4 |
| Z-17 | MAJOR | C5's ablation ladder changed several things at its first step, never reached the paper's LMU, and counted backpropagation through time and a trainable theta as omissions | ACCEPTED | 9 C5 |
| Z-18 | MINOR | Part 4.8 deferred the Keras budget, which probably exceeds "the largest item" (about 15 CPU hours before any configuration search) | ACCEPTED | 4.8 (CPU) |
| Z-19 | MAJOR | Gate G1's memory rule covered tier 1 only, while T2.1 and T2.2 match d 40 and d 468, where the eigen route is a DEFECT | ACCEPTED | 4.2 gate G1 |
| Z-20 | MAJOR | T2.1 was not specified for a paired, like-for-like comparison with the authors' numbers (K1's mapping, the protocol, common targets, the extra step under `previous`, seeds, tolerances) | ACCEPTED | 10 T2.1 |
| Z-21 | MAJOR | T1.4 could not execute as written: the bench builds its datasets through the editable primary juniper-data checkout (generators at 3.0.0), not June's, and "June's recorded values" named two different sets | ACCEPTED | 10 T1.4 |
| Z-22 | MAJOR | How far the pooled design's floor falls depends on the injected signal's cross-sectional structure (idiosyncratic or common), which was unspecified, as were its benchmark, inputs and test statistic | ACCEPTED | 10 (the pooled design) |
| Z-23 | MAJOR | T3.2's HAR contrast for O3 (dropping the 1-day term) keeps day t's information and can carry the opposite sign | ACCEPTED | 10 T3.2 |
| Z-24 | MINOR | T1.3's mean of per-series R2 ratios is unstable (the oracle's own R2 falls near or below 0 in some series) | ACCEPTED | 10 T1.3 |
| Z-25 | MINOR | The null-arm and negative-control expectations ("about" the nominal size) were wrong for fitted models, and a permutation control is blind to serial dependence | ACCEPTED | 10 Pre-registration (negative control); 10 T1.2 (null arm) |
| Z-26 | MINOR | T3.5's overlapping targets need a Newey-West lag of at least the horizon and a floor injected with the same overlap; the sign target needs its own metric | ACCEPTED | 10 T3.5 |
| Z-27 | MINOR | L5's baselines need packages `JuniperCascor1` lacks, and Q1's ruling covers L4's environments only | ACCEPTED | 4.4 (in-process bullet); 13 Q7 (the orchestrator's addition) |
| Z-28 | NIT | T3.1's "historical mean" against "the fold train mean" is the same forecast | ACCEPTED | 10 T3.1 |
| Z-29 | MINOR | R1's 1e-8 constant-column threshold fails from d 17, not d 24, and N3's ADEQUATE gate passes d 17 to 19 | ACCEPTED | 3.3 (#248 row); 5 N7 |

Rule slip: none reported (section 1).

---

## 5. Corrections to the round-1 record (R2-X's X-14)

X-14 found the round-1 record right on its counts, its re-derivations and nearly every pointer, and named four items,
applied to `reports/2026-12-03_lmu-skill-reevaluation/validation/design_round1_record.md` after this round (nothing else
in that file changed):

- (a) Editorial resolution 9 said Part 14.1's lens column keeps the v0.1 briefs verbatim; D-D's lost "in this
  document". The resolution now names the exception and quotes D-D's v0.1 brief. The orchestrator's O-7 restored the
  words in v0.3's Part 14.1.
- (b) DC-7's pointer no longer lists D3; DB-14's lists "7 D3; 10 T3.1 (rolling window)", the change its part (c) made
  (D-B's fix text routed non-stationarity, its E8, to "L2 (D3)").
- (c) Two editor choices are recorded as editorial resolutions 11 and 12: N3's DEFECT gate scoped to the study's cells
  (since corrected by X-6), and T1.2's null-arm size criterion (DB-6's 0.05 against v0.2's about 0.025; since replaced
  by Z-25).
- (d) Editorial resolution 5 notes that it is X-1's origin, and section 1's rule slips carry X-8's line: D-D reported
  none, and a third bytecode file is unattributed.
