# LMU Skill-Study Reevaluation -- Design Review Round 3 Record

**Plan reviewed**: `notes/JUNIPER_2026-12-03_JUNIPER-RECURRENCE_LMU-SKILL-STUDY-REEVALUATION-PLAN.md`
**Versions**: v0.3 (reviewed; frozen as the worktree scratch file `tmp/reeval-design-r3/plan_v0_3_frozen.md`, archived
as `reports/2026-12-03_lmu-skill-reevaluation/validation/frozen/plan_v0_3.md`, 946 lines, sha256
`a98eb0c79e537f2a7b19fedbe5b15eca2856568ac574d9cf9649d4d50c240140`) and v0.4 (round-3 corrections applied, 967 lines,
sha256 `5147a2a164ac4723bd486b098ebc10e77317757d5e6f9d52c34369e53ab5b87a` when this record was written)
**Date**: 2026-12-03 (UTC)
**Inputs** (worktree scratch under `tmp/`, not committed; the lanes' files are copied to
`reports/2026-12-03_lmu-skill-reevaluation/validation/design-r3/`): each lane's `findings.txt` and `fixes.json` under
`tmp/reeval-design-r3/lane-F/` and `lane-T/`, and lane F's `record_fixes.json`; the mechanically applied candidate,
`tmp/reeval-design-r3/plan_v0_4_candidate.md`; the orchestrator's running log, `tmp/reeval/RUNNING_LOG.md`; the
round-1 and round-2 records as the lanes read them, `tmp/reeval-design-r3/design_round1_record_frozen.md` and
`tmp/reeval-design-r3/design_round2_record_frozen.md`.

Part and row references below ("1.2 E0", "5 N3", "10 T1.2") are to v0.4 of
`notes/JUNIPER_2026-12-03_JUNIPER-RECURRENCE_LMU-SKILL-STUDY-REEVALUATION-PLAN.md`. "The round-1 record" and "the
round-2 record" are `reports/2026-12-03_lmu-skill-reevaluation/validation/design_round1_record.md` and
`reports/2026-12-03_lmu-skill-reevaluation/validation/design_round2_record.md`. A fix id with "#n" names that id's
n-th entry in its lane's `fixes.json`, in order.

---

## 1. Summary

| Lane | Lens | Findings | BLOCKER | MAJOR | MINOR | NIT | Lane verdict |
| --- | --- | --- | --- | --- | --- | --- | --- |
| R3-F | fidelity, damage and consistency of the v0.2 to v0.3 diff and the records (44 of round 2's 60 findings addressed as their lane intended; 16 present but defective, incomplete or undone by another lane's fix; none missing) | 19 | 0 | 9 | 8 | 2 | yes-with-fixes |
| R3-T | technical soundness and factual re-probe of the new and changed text (118 statements: 102 confirmed, 14 wrong, 2 unverifiable) | 17 | 0 | 10 | 3 | 4 | yes-with-fixes |
| All | | 36 | 0 | 19 | 11 | 6 | |

The counts are the per-finding severity labels in each lane's `findings.txt`, recounted for this record; each lane's
own summary line and the table of plan Part 14.3 give the same numbers, and R3-T's statement table recounts to 118
rows (102 CONFIRMED, 14 WRONG, 2 UNVERIFIABLE). The two lanes reviewed v0.3 each blind to the other (neither's record
cites the other), aimed at what round 2's corrections changed; R3-F also reviewed the round-1 and round-2 records.

**Decision** (plan Part 14.3): all 36 findings accepted, none rejected.

**Application** (plan Part 14.3):

- Mechanical. The 77 plan fix entries (F 51, T 26) were applied with `util/ad-hoc/2026-12-03_lmu_reeval_apply_fixes.py`
  to the frozen v0.3, in lane order F, T: 69 applied with no overlap and 8 were NOT-FOUND (T-2#1, T-14#1, T-1a#1,
  T-5b#1, T-5c#1, T-9b#1, T-1b#1, T-7b#1), each because a lane-F fix had rewritten its text. The result is
  `tmp/reeval-design-r3/plan_v0_4_candidate.md` (946 lines, sha256 `2d9195665162478e...`). The editor re-ran the
  application from the frozen v0.3 (scratch under `tmp/reeval-design-r3/editor/`): 69 APPLIED, 0 SKIPPED,
  8 NOT-FOUND, 0 MULTIPLE, 0 OVERLAP, equal to the candidate byte for byte.
- By hand. Each of the eight was merged into the text lane F produced, by intent; where the two said the same thing,
  one statement was kept, the shorter true one (`tmp/reeval-design-r3/editor/merge_fixes.json`, entries M-T2 to
  M-T7b):
  1. T-2#1 into F-15's text (1.2, the verdicts paragraph). F-15's floor ("T1.2's R2 at 80% power, as "floor" means
     throughout", "measured", "or unmeasured") kept; T-2's four values (INCONCLUSIVE added), its margin set on the
     measured statistic below T1.2's response to an injected SESOI-sized effect, its signal-structure clause and its
     reading of each row's refuted branch added. T-2's "raw carried row (a)'s 0.0000 up to an injected 0.1" was
     dropped, since the next sentence's floor for row (a) says it, and its INCONCLUSIVE clause was put before the NOT
     MEASURABLE clause, so that the next sentence's "that" still names NOT MEASURABLE. The medians kept (0.0137 at an
     injected R2 of 0.02, 0.0008 at 0) are those of `tmp/reeval-design-r1/lane-DB/probes/fitted_power_probe_retmin.out`.
  2. T-14#1 into F-10's text (1.2, the same paragraph). F-10's "above 0.1 for carried row (a) on raw inputs, the only
     carried row probed there" kept; T-14's correction of "near R2 0.02" to "between R2 0.02 and 0.05" applied (that
     probe's P(skill): 0.70 and 0.50 at 0.02, 0.97 and 0.83 at 0.05). T-14's P(skill) values and its ridge-1e4 linear
     readout were dropped as already stated in 10 T1.2's design-review observation, and its "80%-power" as already
     the meaning of "floor" (merge 1).
  3. T-1a#1 into F-1a's and F-3e's text (1.2, the paragraph after the table). F-1a's timing kept (the rule fixed in
     the Phase-1 pre-registration before any L1 result is read; the values recorded in L5's pre-registration before
     any T1.2 result is read), with T-1a's "computed by that rule from L1's catalogue"; T-1a's content of the rule (the
     setting-distance order, each metric's mapping to daily single-stock R2, and the statistic taken over the screened
     effects, not their maximum) replaced "the largest effect an RQ9-screened source reports"; F-3e's one SESOI per
     signal kind kept; T-1a's exact increment, R2 (1 + S^2) / (1 - R2), replaced R2 / (1 - R2), without its "about
     R2 / (1 - R2)" clause. T-1a's economic fallback (its amount stated in the Phase-1 file, Q6's ruling, at S,
     reported beside it) was not taken: F-1b's Q6 row, applied, asks for the increment before L5's pre-registration is
     frozen, which meets T-1's point (b) (the fallback must not wait for S), and the two mechanisms contradict each
     other.
  4. T-5b#1 (5 N3; F-13a's text). No change: F-13a's grid, every d from 1 to 32 with the crossings named, contains
     T-5b's d 17 to 23 and says what its parenthetical says.
  5. T-5c#1 into F-6c's text (5 Risks). T-5c's text (the ADEQUATE gate crossed from d 20 to 21, citing Part 3.3 and
     N7; "the crossing between") with F-6c's "normwise" kept, as "By the normwise leads"; "round 1's" stays where T-5c
     moved it, on N6's d 28, since the d 20 to 21 crossing is a design-review probe's, not round 1's.
  6. T-9b#1 into F-11a's text (9 C5, pass column). F-11a's attribution of rungs (1) to (3) kept; T-9b's "(3') the
     regularisation regime's" and "each trained under (3')'s regime" added.
  7. T-1b#1 (10 Pre-registration; F-2a's text). No change: F-2a's text fixes "the rule that derives Part 1.2's SESOI"
     in the Phase-1 file, and L5's file, pushed before the first L5 run, "records the SESOI values that rule yields":
     T-1b's point.
  8. T-7b#1 into F-5a's text (10, the pooled design). F-5a's text kept (both study-dataset runs after G2; E3's share
     read only from LD's ruled columns, T-7b's "the arms E3's share reads"); T-7b's "is read for E4 and E6 as the study
     ran" added to the as-run floor's parenthetical. T-7b's timing (the as-run arms in Phase 2 before G2) was not
     taken: F-5a runs both after G2, which T-7a's gate G2 text (applied) permits and the diagram's "G2 for T1.2's study
     data" states.
- The overlaps the orchestrator named: T-1 with F-1 (merges 3 and 7), T-5 with F-13 (merges 4 and 5; T-5a applied to
  J11), T-7 with F-5 (merge 8; T-7a applied to gate G2), and T-6 against F-6. F-6's estimate of a column magnification
  of about 3e3 is in its finding only; v0.4's N4 carries T-6's measurement (about 50x, with the level-to-spread ratio
  as the bound). F-6's rule, that a cell's grade for G1 and N8 is the worst of its normwise and per-column grades over
  the columns its inputs carry, was kept because it stays true under T-6's filter: a column constant to 1e-8 of its
  feature's scale is reported, not graded, and by T-6's measurement no graded column exceeds the ADEQUATE gate at
  d <= 16 on the rows probed, so the rule does not bar the default d 16 (F-6's inference that it would rested on the
  3e3 figure). It is stated once, in N4 (F-6a); N8 refers to it.
- Editorial. The status line (the orchestrator's text); Part 14.3; and one markup escape: T-11b's new text put
  `||expm(10 A)||` unescaped into N3's table row, which split the row into seven cells, so its pipes were escaped as
  the row's other norms are (round 2's O-1 and O-2 did the same), no word changed.
- v0.4 is the candidate with merges 1, 2, 3, 5, 6 and 8 and those three editorial changes: 967 lines, sha256
  `5147a2a164ac4723bd486b098ebc10e77317757d5e6f9d52c34369e53ab5b87a` (built by
  `tmp/reeval-design-r3/editor/build_v0_4.py`, every edit's text found exactly once).
- Records. Lane F's 10 record fixes (`record_fixes.json`, each naming the frozen copy it was written against) were
  applied in order to the current records, which equalled those copies: F-19a to F-19c to the round-1 record (section
  1: the DC-1 re-derivation, `main`'s line numbers beside the 0.17.1 wheel's and 44 of 44 registry entries; Actions
  taken, R1's, R4's and R5's status), F-9b to F-9h to the round-2 record (the header's v0.3 sha256 and line count, the
  Inputs, the Application paragraph, section 5 (a), and X-14's and Y-13's rows: the orchestrator's O-1 to O-10). Every
  old text occurred exactly once; none was left unapplied. Each result equals lane F's own composition check
  (`tmp/reeval-design-r3/lane-F/work/design_round*_record_frozen_with_F_fixes.md`) byte for byte: the round-1 record
  287 lines, sha256 `7742ca46501f2703...`; the round-2 record 190 lines, sha256 `fad8b34f2535dd59...`.

**Rule slips** (none changed a tracked file):

- R3-F: none (`tmp/reeval-design-r3/lane-F/findings.txt`, "RULE COMPLIANCE"). Every Python process ran with `-B` and
  `PYTHONDONTWRITEBYTECODE=1`, never `-I`, and it found no `__pycache__` in its directory.
- R3-T: one interpreter call ran `python -I -c` without `-B`, on purpose, to show that `-I` disables
  `PYTHONDONTWRITEBYTECODE`; it imported only builtins and `site`, and afterwards no `.pyc` newer than v0.3's freeze
  existed in the primary juniper-recurrence checkout, this worktree or `JuniperCascor1`'s `lib/python3.14`. The
  harness refused one compound command before it ran (`tmp/reeval-design-r3/lane-T/findings.txt`, "RULE COMPLIANCE AND
  SLIPS").
- The editor: one `python3 --version` call ran without `-B` or the variable (it prints the version and runs no code;
  no `.pyc` newer than the candidate exists under `util/`, `notes/`, `reports/2026-12-03_lmu-skill-reevaluation/` or
  the editor's scratch). Every other Python process ran with both. It wrote only the plan, the three records, the
  `design-r3/` copies and scratch under `tmp/reeval-design-r3/editor/`, and ran no git command.

---

## 2. Lane R3-F -- fidelity, damage and consistency of the v0.2 to v0.3 changes and the records (`tmp/reeval-design-r3/lane-F/findings.txt`)

| Id | Severity | Finding | Verdict | Where v0.4 changed |
| --- | --- | --- | --- | --- |
| F-1 | MAJOR | The SESOI could not be fixed where and when the plan said: its value is an L1 result, the Phase-1 file meant to hold it is pushed and hashed before any L1 result is read, and its economic fallback waited for a Q6 ruling the plan schedules for S | ACCEPTED | 1.2 (the paragraph after the table: the rule fixed in Phase 1, the values recorded in L5's pre-registration; merged by hand with T-1a); 13 Q6; 10 Pre-registration (by F-2a) |
| F-2 | MAJOR | The Phase-1 pre-registration had no place in the phase plan, no review round, no hash check and no cost, so Part 12's guard against confirmation bias no longer covered E5; Parts 10 and 11 split the two files' rules differently | ACCEPTED | 10 Pre-registration (E0, E1 and E5 in the Phase-1 file, with its review round and sha256 constant; L5's file for E2, E3, E4, E6 and E7); 4.2 (first bullet); 4.5 (Design review); 4.8 (agents); 12 (confirmation-bias row); 1.2 (the verdicts paragraph: "pre-registered for it") |
| F-3 | MAJOR | Round 2's SESOI was not carried into E5's row, the E4/E5 joint rule or the pooled design, which still used "the literature's effect size", and Part 10's question still judged E4 against the shrunk oracle | ACCEPTED | 1.2 E5 (share; default); 1.2 (the paragraph after the table: one SESOI per signal kind; the joint report); 10 Question; 10 (the pooled design: each floor against the SESOI of its kind) |
| F-4 | MAJOR | Round 2's three-valued rule (Z-1, a BLOCKER) was not carried into the rows' expected defaults or into T3.4's reading, which still read a return null as refuting causes it cannot see | ACCEPTED | 1.2 E0, E1, E3 (expected defaults: on returns NOT MEASURABLE); 10 T3.4 (each arm's floor; the null read by Part 1.2's rules) |
| F-5 | MAJOR | T1.2 on the study's datasets: gate G2 and the pooled design gave opposite instructions, E3 could still be read from defective columns (X-2's intent undone by Z-22 and Z-6), and E3's presence cited F.1 rows that carry those columns | ACCEPTED | 10 (the pooled design: both study-dataset runs after G2, E3's share read only from LD's ruled columns; merged by hand with T-7b); 1.2 E3 (presence: F.1 and F.2 as LD's recomputations restate them) |
| F-6 | MAJOR | N4 graded each memory column against N3's gates, but gate G1 and N8 use one grade per cell and nothing said how the two combine (its inference that d 16 grades DEFECT per column rested on a 3e3 magnification T-6 measured at about 50x: section 1) | ACCEPTED | 5 N4 (a cell's grade: the worst of its normwise and per-column grades); 5 N8; 5 Risks (merged by hand with T-5c); 11 Method ("a memory error (E1)") |
| F-7 | MAJOR | Part 11's 2^k factorial, which defines the shares, had no line, phase, pre-registration or duplication, contradicted Part 1.2's one-at-a-time share criteria, and could not run under gate G1 | ACCEPTED | 11 Method (L5 runs it in Phase 3 after G1 and G2, its design in the Phase-1 pre-registration, its numbers duplicated); 1.2 (the verdicts paragraph: a share is the factorial's main effect); 4.2 gate G1 (its eigen-route level); 10 Deliverable |
| F-8 | MAJOR | An LD3 failure (a silently zero-filled action column, round 2's BLOCKER class) had no ruling and fell to USABLE, and LD3's reference for dividends pointed at checks that cannot supply one | ACCEPTED | 5A (Recomputations, rulings and issues: LD3 in the column rule, its checksum in the dataset rule); 5A LD3 (the reference for absent actions) |
| F-9 | MAJOR | The round-2 record and Part 14.2 misstated how v0.3 was produced: the orchestrator's ten corrections, O-1 to O-10, are in the frozen v0.3 and in neither account | ACCEPTED | 14.2 (Decision: O-1 to O-10); the round-2 record (header, Inputs, Application, section 5 (a), X-14's and Y-13's rows) |
| F-10 | MINOR | Part 1.2 restated as fact what X-4 corrected in T1.2: of the carried rows, only row (a) was probed on raw inputs | ACCEPTED | 1.2 (the verdicts paragraph: round 1's probe; merged by hand with T-14) |
| F-11 | MINOR | O3's attribution was stated three ways (C5's rung (1), E1's share, Part 11), and a DELIBERATE-OMISSION grade would send it to E2 by E1's row and to E3 by Part 11 | ACCEPTED | 9 C5 (pass column: rung (1); merged by hand with T-9b); 1.2 E1 (share); 11 Method (O3) |
| F-12 | MINOR | Part 5A still called the anomaly recomputations E0's explanatory share, which Z-5 removed from Part 1.2 | ACCEPTED | 5A (Recomputations, rulings and issues) |
| F-13 | MINOR | N3's d grid skipped 17 to 23, so L0 could not re-derive the crossings Part 3.3 and N7 state, and N7 stated a probe's result as N3's | ACCEPTED | 5 N3 (every d from 1 to 32); 5 N7 |
| F-14 | MINOR | E6's and E7's new presence tests had no measurement in any line | ACCEPTED | 10 T1.2 (Measured: the shrunk oracle's power); 10 T3.1 (Cochran's Q) |
| F-15 | MINOR | "The floor" in the three-valued rule had no power level, and an unmeasured floor got no verdict | ACCEPTED | 1.2 (the verdicts paragraph; merged by hand with T-2) |
| F-16 | MINOR | T1.4's isolated juniper-data environment was covered by no ruling, and Q7's default contradicted Part 4.4's fallback | ACCEPTED | 4.4 (in-process bullet); 13 Q7 |
| F-17 | MINOR | The new L2-to-pre-registration edge had no source: Part 7 defined no rulings on the tests | ACCEPTED | 7 Deliverable |
| F-18 | NIT | Round 3 was absent from Phase 0 and Part 4.8, which still counted round 2 as "two to four" lanes, and Phase 3's label defined G2 as three things the G2 bullet does not | ACCEPTED | 4.2 (diagram: Phase 0, Phase 3); 4.8 (agents) |
| F-19 | NIT | The round-1 record kept statements v0.3 corrected: R1's citation of #248 at d >= 24, R4's and R5's status, the #562 line numbers and the registry count | ACCEPTED | none in v0.4 (record-only): the round-1 record (section 1: the DC-1 re-derivation; Actions taken) |

Rule slip: none (section 1).

---

## 3. Lane R3-T -- technical soundness and factual accuracy of v0.3's new and changed text (`tmp/reeval-design-r3/lane-T/findings.txt`)

| Id | Severity | Finding | Verdict | Where v0.4 changed |
| --- | --- | --- | --- | --- |
| T-1 | MAJOR | The SESOI could not be fixed when and how the plan fixed it: a value read from L1 in a file hashed before L1, and an economic fallback ruled only at S; taking the largest screened effect biases verdicts toward REFUTED and against E4; the Sharpe-ratio increment was approximate | ACCEPTED | 1.2 (the paragraph after the table: the rule's content, the statistic not the maximum, the exact increment; T-1a merged by hand into F-1a's text); 10 Pre-registration (T-1b: F-2a's text already says it) |
| T-2 | MAJOR | The REFUTED rule compared an equivalence margin with a population effect size the measured statistic never reaches (a fitted model attenuates it), and a fourth outcome, a measured floor below the SESOI with neither test passing, was undefined | ACCEPTED | 1.2 (the verdicts paragraph: four values, the margin on the measured statistic, the floor's signal structure; merged by hand into F-15's text) |
| T-3 | MAJOR | E6's floor ratio was present by construction on two of T1.2's three signal structures (unbounded on the i.i.d. one, which no fitted model can see; carrying E2 on the non-linear one) | ACCEPTED | 1.2 E6 (presence) |
| T-4 | MAJOR | E7's Cochran's Q was unspecified where it matters (on the nested training windows its size is 0.004 and its power 0.11) and could refute E7 at whatever low power was stated | ACCEPTED | 1.2 E7 (presence) |
| T-5 | MAJOR | N3's d grid could not locate the crossing the plan's own data place at d 20, and J11 and the Risks still said d 24 | ACCEPTED | 5 J11 (T-5a); 5 N3 (T-5b: F-13a's text already says it); 5 Risks (T-5c merged by hand into F-6c's text) |
| T-6 | MAJOR | N4's numerically-constant filter, defined on a column's own magnitude, graded rounding noise as a DEFECT (`cost_basis` 47 at theta 21 and d 16), and the stated magnification, about 3e3, was not what a measurement shows (about 50x) | ACCEPTED | 5 N4 |
| T-7 | MAJOR | Which T1.2 run feeds E3's share was unstated, and gate G2 and the pooled design disagreed on whether the as-run arms wait for G2 | ACCEPTED | 4.2 gate G2 (T-7a); 10 (the pooled design: T-7b merged by hand into F-5a's text) |
| T-8 | MAJOR | T3.4's arms (iii) and (iv) changed two things against the LMU (the representation or information set, and day t's return), so day t's signal would be credited to E3 whatever L0 grades O3; E3's presence had the same gap for T3.2's alignment contrast | ACCEPTED | 10 T3.4 (arms (iii) and (iv) from days up to t - 1); 1.2 E3 (presence) |
| T-9 | MAJOR | C5's rung (3) objective was unstated, so a change of regularisation regime entered the ladder unlabelled and could be credited to E2 | ACCEPTED | 9 C5 (rungs (3) and (3'), K1 matched to (3'); pass column: T-9b merged by hand into F-11a's text) |
| T-10 | MAJOR | T1.4's precondition could not be met as written: no released juniper-data version is June's for sections 3 and 3.1, and June recorded no dataset hash to show equality against | ACCEPTED | 10 T1.4 |
| T-11 | MINOR | N3's mpmath cost figure was about 60x low per point at d 100 (feasible nonetheless), and the longdouble bound holds from d 4, not only from d 8 | ACCEPTED | 5 N3 |
| T-12 | MINOR | LD3's and LD4's pass criteria needed a source and a tolerance, and a strict reading of LD's dataset rule would exclude megacap5 2015-2022 over a 1.0e-6 difference | ACCEPTED | 5A LD3 (pass), LD4 |
| T-13 | MINOR | The Newey-West calibration's block length, which decides whether the calibration means anything, was unstated | ACCEPTED | 10 Pre-registration (the calibration series) |
| T-14 | NIT | Part 1.2's probe parenthetical: the `returns_min` floors are 0.02 to 0.05, not near 0.02, and one of the two raw configurations is not a carried row | ACCEPTED | 1.2 (the verdicts paragraph: round 1's probe; merged by hand into F-10's text) |
| T-15 | NIT | T1.2's "200 repetitions cannot tell 0 from 0.025" is false (0.975^200 = 0.0063) | ACCEPTED | 10 T1.2 (known outcome: the null arm) |
| T-16 | NIT | Part 5A: the meta is "beside its NPZ" for 32 of 44 entries only | ACCEPTED | 5A Sources |
| T-17 | NIT | Part 11's "the largest ratios sit on the share and market-cap columns": `total_shares` magnifies most, `market_cap` about as the price columns do | ACCEPTED | 11 Method |

Rule slip: one `python -I -c` call without `-B`, on purpose; no file written (section 1).

## Addendum -- the orchestrator's corrections after the round-3 editor

Six wording corrections in text the editor had flagged but not been asked to change, applied strictly with
`util/ad-hoc/2026-12-03_lmu_reeval_apply_fixes.py` (file `design-r3/orchestrator_fixes_r3.json`):

- O3-1: LD3's `close` against `adj_close` comparison shows dividends only; both columns are split-adjusted.
- O3-2: Part 4.8 states N3's mpmath cost, about a minute per point at d 100 (T-11).
- O3-3, O3-4: T1.4's juniper-data is "June's source", since no version is on record (Part 4.4, Q7).
- O3-5, O3-6: J11 and Part 5's Risks cite T-5 for the d 21 crossing on N(0, 1) drive, which Part 3.3 and N7 do not state.
