# Phase-1 pre-registration -- review round 2 (the second look), record

**Document reviewed**: `reports/2026-12-03_lmu-skill-reevaluation/preregistration_phase1.md` v0.2, frozen as
`validation/frozen/prereg_v0_2.md` (sha256 `53afc9c137a03bb91f923f8cb87fee9d1a15c5bc932806d4d59853a62e5ed6bf`, 774
lines), produced by round 1's editor (`validation/prereg_round1_record.md`).
**Result**: v1.0 (sha256 `8f1612320afbaa089b0b53ef1fe1ab3e5683ddc86a1236b2d9f50483c57e44ba`, 822 lines; the same
value is in `preregistration_phase1.sha256`).
**Date**: 2026-12-03 (UTC).

## 1. Lanes

Two lanes, each blind to the other, aimed at what round 1 rewrote. Neither read any LD, L0, L1 or L3 output or the
study archive's data.

| Lane | Lens | Findings | BLOCKER | MAJOR | MINOR | NIT | Verdict |
| --- | --- | --- | --- | --- | --- | --- | --- |
| S2 | statistics of the rewritten rules: round 1's BLOCKER resolutions and the editor's decisions O-1 to O-14 | 11 | 1 | 7 | 2 | 1 | yes-with-fixes |
| F2 | fidelity of the 86 round-1 corrections (74 correct, 12 defective, 0 missing), damage, PR-0.7's completeness, facts; the round-1 record | 21 | 1 | 4 | 10 | 6 | yes-with-fixes |
| All | | 32 | 2 | 11 | 12 | 7 | |

Lane S2's first two attempts ended on API timeouts before writing anything (the lane directory stayed empty); a fresh
agent with a narrower reading list produced the findings recorded here. Lane S2 rated these resolutions sound: PS-1 to
PS-4, PS-6, PF-1 and the editor's O-1, O-2, O-4, O-6, O-7 and O-9. It rated these unsound and fixed them: PS-5 (through
S2-3), PF-15 (S2-2), O-8 (S2-4), O-10 (S2-3) and O-11 (S2-6). Lane F2 re-derived the illustrative SESOI table and the
U1/U2 crossing (h 1.668) and confirmed that the held-out test partitions end on 2021-12-29.

## 2. The two BLOCKERs

- **S2-1**: U1's power floor was measured with U1's own after-cost test, whose null boundary is the break-even
  SESOI_U1,h itself, so at that effect it passes only at its size (lane S2's simulation: 0.052 and 0.046, flat in
  sample size), and REFUTED or INCONCLUSIVE could never be reached for U1 (nor for U5 from h 2, nor E5's share for U1).
  v1.0 measures that floor on the gross, before-cost block return; the net test stays U1's fit-for-purpose threshold.
- **F2-1**: PR-0.7 did not list U3's margin and floor among the departures from the plan, so under PR-0.6 the plan's
  T1.2, which has no volatility arm, would govern and bring back round 1's PS-5. v1.0 lists it (PR-0.7 (10)), with the
  three further unlisted departures of F2-2.

## 3. How the fixes were applied

All of lane F2's 19 text fixes, then lane S2's 16, applied in that order to the frozen v0.2 with
`util/ad-hoc/2026-12-03_lmu_reeval_apply_fixes.py`: 32 applied, 3 not found (S2-2, S2-6, S2-6b), 0 multiple, 0 overlap.
F2's fixes had rewritten the text those three targeted, so they were merged by hand (`validation/prereg-r2/merge_fixes.json`,
M-1 to M-3), and applied with `--strict`. Lane F2's 7 record fixes were applied to `validation/prereg_round1_record.md`
with `--strict`. The orchestrator then changed only the Version line. Re-applying `lane-F2_fixes.json`,
`lane-S2_fixes.json` and `merge_fixes.json` to the frozen v0.2 in that order, and the Version line, reproduces v1.0.

Checks on v1.0: every PR-x.y it cites is defined (PR-1.2 and PR-1.3 are cited as sections), every PR-0.7 item cited,
(2) to (17), exists, and every table keeps its column count.

## 4. Disclosures made before the push

Recorded in `preregistration_phase1_log.md` (the file's ratification and deviation log, PR-0.3):

- round 1's lane PT read the study archive's `close` and `adj_close` returns while reviewing v0.1, and LD3's 1e-5
  dividend threshold was set from that reading (F2-5; LD3's text states it);
- the orchestrator read line L3's figure V6 diagnostic (one linear/gcv cell's fold 2: r2 -0.81, a `total_shares`
  column at |z| up to 158) before v1.0 was pushed. No rule was changed in response. L3's own review later found that
  attribution unsupported (two columns carry 0.49 and 0.48 of the prediction's variance: its L3R-2).

## 5. Findings, one row each

| Id | Severity | Location (v0.2) | Defect (first sentence) | Verdict |
| --- | --- | --- | --- | --- |
| S2-1 | BLOCKER | PR-2.4 (line 357-360: "for a use case's absence  | For U1, F is the 80%-power level of U1's own test, whose null (net-of-cost mean <= 0) has its boundary AT SESOI_U1: | APPLIED |
| S2-2 | MAJOR | PR-2.4, E4's presence (line 362-365: "the lowest | The rule makes E4 easier to REFUTE, in two ways. | MERGED by hand (M-1): F2 had rewritten its text |
| S2-3 | MAJOR | PR-2.1, U3 bullet (line 302-304: "z the one-side | (a) Holm's level for a share is alpha / (k - j + 1), j the rank of the share's own p-value among the family's: | APPLIED |
| S2-4 | MAJOR | PR-5.4, E5's presence SUPPORTED (line 581: "belo | "The smallest over T1.2's configurations" includes configurations that do not respond to an effect of SESOI size (m_u's Monte Carlo interval reaching 0: | APPLIED |
| S2-5 | MAJOR | PR-5.5, E5's share REFUTED branch (lines 596-598 | "Fails to reach" has no test, statistic, interval or margin. | APPLIED |
| S2-6 | MAJOR | PR-3.8, Part 10's calibration (line 451-453: "me | The ratified floor equates the dependence length with h. | MERGED by hand (M-2; S2-6b as M-3, PR-0.7 (17)): F2 had rewritten its text |
| S2-7 | MAJOR | PR-2.1, U1 bullet (lines 281-291: "rho = c / (2  | SESOI_U1 is meant to be "the smallest effect that matters for" U1, yet U1's own threshold (a net-of-cost test on the forecasts as made, with their real turnover) is passe | APPLIED |
| S2-8 | MAJOR | PR-3.3 REFUTED (line 425: "two one-sided tests r | Multiplicity is controlled for one verdict and not the other. | APPLIED |
| S2-9 | MINOR | PR-2.4, E4's floor "under ... the study's protoc | PR-3.9's outcome needs skill at the harness lag AND lag 15, a stricter and less powerful rule than the study ran (the harness lag alone, which PR-3.9 says "reproduces the | APPLIED |
| S2-10 | MINOR | PR-3.2 (lines 405-406: "For a Delta averaged ove | A floor above T1.2's top level is censored (PR-3.6), and a mean containing a censored value is not a number, so the averaged F is uncomputable whenever one cell's floor i | APPLIED |
| S2-11 | NIT | PR-7.2 (lines 701-702: "on raw R2 one fold of th | Stale reason. | APPLIED |
| F2-1 | BLOCKER | PR-0.7 (V2 l.62-80) with PR-0.6 (l.59-61); PR-2. | U3's share rule (D7, PS-5) departs from the plan and PR-0.7 does not list it, so under V2's own PR-0.6 ("An unlisted difference is an error: | APPLIED |
| F2-2 | MAJOR | PR-0.7; PR-7.1 and PR-4.7 (placebo arm); PR-6.5  | Three more round-1 MAJOR fixes depart from the plan's text and are unlisted, so PR-0.6 reverts each to the defect it fixed: | APPLIED (carried by F2-1 fix: PR-0.7 (9), (11), (12)) |
| F2-3 | MINOR | PR-0.7; PR-2.4 E4 floor (l.356-357); PR-3.9; PR- | Smaller unlisted departures, each reverted by PR-0.6 as written: | APPLIED |
| F2-4 | MAJOR | PR-3.8, fourth bullet (l.463-464: "each pooled-d | A term used two ways. | APPLIED |
| F2-5 | MAJOR | PR-4.2 LD3 (l.503-507) and LD4 (l.509-512); PR-1 | Undisclosed provenance of a data-derived threshold. | APPLIED |
| F2-6 | MAJOR | PR-3.8 first bullet (l.450-451) against PR-3.1 ( | (i) E3's share has two decisive rules. | APPLIED |
| F2-7 | MINOR | PR-2.4, E4's presence (l.361-365) | PF-15's fix ("the lowest floor among T1.2's configurations on the dataset decides, the others reported") closes "which configuration" and "which structure" but not "which | APPLIED |
| F2-8 | MINOR | PR-6.4 (l.646-652) | E1's presence values overlap. | APPLIED |
| F2-9 | MINOR | PR-3.3 SUPPORTED (l.423-424) | "(the study's row (a) passed A.6 on 9 of 12 D datasets at R2 +0.0001: | APPLIED |
| F2-10 | MINOR | PR-3.8, Newey-West calibration (l.455-458); RECO | The calibration's mean block length is bounded below only ("at least its dependence length, h ...: | APPLIED |
| F2-11 | MINOR | PR-4.2 LD4 (l.512-514) | The 5e-6 tolerance is fixed, its derivation deferred to "with the check before it runs", and nothing says what happens if the derivation (the cache's stored precision at  | APPLIED |
| F2-12 | NIT | PR-1.2e (l.125-126) | "0.09 (h 21) to 0.11 (h 63) at 1,080 dates" sits beside PR-1.2a's 1,265 to 1,295 with no note that 1,080 is v0.1's wrong count, at which PS-10 simulated (RECORD section 8 | APPLIED |
| F2-13 | NIT | PR-1.3 U1 and U3 thresholds; PR-2.4 ("its Holm l | The Holm families are fixed at "all eight horizons" while PR-0.4 and PR-1.2a leave the grid's upper end to the Overtoad and let added horizons "run after the grid under t | APPLIED |
| F2-14 | NIT | PR-0.1(e) (l.31) | "(e) Part 11's factorial" is the plan's Part 11 (this file has none) but is unqualified, against PF-27's convention, which V2 follows everywhere else. | APPLIED |
| F2-15 | NIT | PR-1.3 U2 threshold (l.161-162) | "(the dates after their pools, ending 2021-12-29)" carries no source. | APPLIED |
| F2-16 | MINOR | PR-0.6 (l.59-61) against PR-0.1(a) (l.23-25) | PR-0.1(a): | APPLIED |
| F2-17 | MINOR | PR-6.6 (l.679-681), PR-3.1 (l.384), PR-7.5 (l.72 | "E1's share follows Part 3 on one Delta ...: | APPLIED |
| F2-18 | MINOR | RECORD section 2 ("The 146 entries"); section 3, | "APPLIED 69 (the entry's text stands, rewrapped or renumbered at most)" is not true of every entry it counts: | APPLIED to the record |
| F2-19 | NIT | RECORD section 2 ("Files written ... the eight ` | Stale: | APPLIED to the record |
| F2-20 | MINOR | RECORD section 8, first bullet (l.275-277) | The provenance item is incomplete: | APPLIED to the record |
| F2-21 | NIT | RECORD O-4 (l.239-240), O-7 (l.248) | O-4 calls m_U2 "the smaller" margin than PS-19's "T1.2's mean fitted R2 at an injected SESOI_U2,h"; | APPLIED to the record |
