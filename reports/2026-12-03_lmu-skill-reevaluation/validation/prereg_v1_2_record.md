# Phase-1 pre-registration v1.2 -- fidelity review and landing, record

**Document reviewed**: v1.2's DRAFT, frozen as `validation/frozen/prereg_v1_2_draft.md` (sha256
`8173b22706a495245e9f36ce9dd689f4a7b9c122354d306b8a471cde28265040`, 1008 lines), against v1.1, frozen as
`validation/frozen/prereg_v1_1.md` (sha256 `705b5d9e6f39e8851c62e477bc611dd331ff22108c1301ffb6090b83b13bcf2d`, 929
lines), with the plan's v0.8 change list against the plan's v0.7
(`notes/JUNIPER_2026-12-03_JUNIPER-RECURRENCE_LMU-SKILL-STUDY-REEVALUATION-PLAN.md`, sha256 `d0f17770...`).
**Result**: `preregistration_phase1.md` v1.2 (sha256 `0058f7707d827d9c2897017e100d0f00a71f18707eb19877bc15fc1926800fb7`,
1013 lines; the same value is in `preregistration_phase1.sha256` and in the log's v1.2 row) and the plan's v0.8 (sha256
`ff7c41743253941959476507f27be2aec1dcc202aafc9bd65edc777aefcdfc33`).
**Dates**: drafted and reviewed 2026-12-09; landed 2026-12-10 (UTC).
**Rulings carried**: every row of `preregistration_phase1_log.md` dated 2026-12-08T04:30:09Z, verbatim there; the
candidate texts they adopt are `validation/prereg-v1_2-rulings/RULINGS_NEEDED.txt` (candidate A of R1 to R12).

## 1. How v1.2 was made

1. **The DRAFT** (session 6's drafter, lane D, 2026-12-09): v1.1 amended by every ruling of 2026-12-08T04:30:09Z, each
   in the rule it names and in its candidate A's words, each labeled post hoc (PR-0.5): 19 changes, each a row of
   `prereg-v1_2-review/drafter/CHANGES.md`, applied by `prereg-v1_2-review/drafter/build_draft.py`, whose inversion
   gives v1.1 back byte for byte (`build_report.json`). No number moved. The drafter also wrote the plan's change list
   (`drafter/plan_v0_8.md`), the log row's draft (`drafter/log_row.txt`) and a survey of the scripts holding v1.1's
   sha256 (`drafter/script_constants.txt`).
2. **The fidelity review**: one lane, V12, at high rigor, on 2026-12-09: the DRAFT against v1.1 and the rulings, the
   plan's change list against the plan's v0.7, the log row's draft, and the texts the landing's script editor writes
   (section 2).
3. **The fixes**: all 17 of the lane's fixes (`prereg-v1_2-review/lane-V12/fixes.json`). The 7 on the DRAFT turn it into
   v1.2 byte for byte (applied by the lane's `build_fixes.py` and, independently, by the orchestrator: both give
   `0058f770...`); the 5 on the plan's change list give `lane-V12/patched_plan_v0_8.md`, from which the plan's v0.8 was
   applied; the 4 on the log row's draft give `lane-V12/patched_log_row.txt`; the 1 on `CHANGES.md` lists the landing
   collateral the lane found (V12-7), which the landing edited (section 4). No second review was owed for them; the
   landing pull request as a whole had a one-lane check before its push (section 5).

## 2. The lane

| Lane | Lens | Findings | BLOCKER | MAJOR | MINOR | NIT | Verdict |
| --- | --- | --- | --- | --- | --- | --- | --- |
| V12 | fidelity of v1.2 to v1.1 and to the rulings: every difference mapped, the adaptations and reconciliations, p3-d and p3-h re-derived, PR-0.7 against the plan, the header and Part 9, the plan's change list, the log row, the script texts, the spelling of new text | 12 | 0 | 1 | 4 | 7 | push-with-fixes |

The lane's own diff found 11 hunks, each mapped to a ruling, a reconciliation, a carry item or the version bookkeeping
(`my_hunks.txt`): no stray byte, no spelling conversion of v1.1's text, no number moved. Every one of R1 to R12 appears
once, in its rule, attributed and labeled post hoc. Only the scoped stopping rule departs from the plan (PR-0.7 (21)).
Each of the plan change list's old spans occurs once in v0.7. The texts `tmp/reeval/s6/edit_scripts.py` writes into the
scripts were simulated in memory and found true. Spelling: 0 hits, with a control that finds 5.
`prereg-v1_2-review/lane-V12/SHA256SUMS` is the lane's own; `sha256sum -c --ignore-missing SHA256SUMS` in that directory
verifies every archived file of the lane, and `prereg-v1_2-review/drafter/SHA256SUMS` the drafter's. Each list also
names 26 files that are not archived, which `--ignore-missing` skips: the lane's `analysis/` scripts and outputs,
which `lane-V12/findings.txt` cites as the evidence of V12-1 (`analysis/flag_census.out`,
`analysis/flag_census_rounds12_false.out`) and of its passed checks, its `make_fixes.py` and its scan and spelling
runs, and the drafter's `analysis/`, `frozen/` and working copies; they stay in the arc's scratch
(`tmp/reeval-v1_2-review/`, `tmp/reeval/v1_2/`). V12-1's counts re-derive from `l1/catalogue.json` and
`l1/prisma.json`: `bears_on_e5` marks 3 of round 1's 5 additions, 50 of round 2's 79 and 5 of round 3's 17, and
`bears_on_e5_or_pes` exists on round 3's 17 only, true on all of them.

**p3-d and p3-h** (`RULINGS_NEEDED.txt`'s closing section): the drafter finds, and the lane confirms, re-deriving it from the sources after it had read the drafter's
reading (not blind, as its findings' context disclosure says), that the
scoped rule settles their effect on the stopping rule. A review or survey has no out-of-sample evaluation of its own
(line L1's `l1/protocol_part3.md`, P3-7; PR-5.1's ruling (m): it "bears on E5 or PES only through" the primary sources
it finds), so under PR-5.6 as scoped it never counts toward the rule; and a record coded discovery only at title level
(D-REVIEW) is never kept for full text, so neither item's answer changes a round's completeness or its seeds (P3-8).
v1.2's PR-5.6 states this as a consequence of the rules, not a new rule. The orchestrator confirmed the reading on
2026-12-10. The items' own answers stay open only for the counts reported beside the rule (with and without reviews).

## 3. Findings, one row each

| Id | Severity | Location | Defect (first sentence) | Fixes | Verdict |
| --- | --- | --- | --- | --- | --- |
| V12-1 | MAJOR | PR-5.6, "Bearing on E5 or PES", its last sentence; the log row | The sentence called the definition "the catalog's `bears_on_e5` flag" that line L1's part 3 counted, which is false for round 3: the flag marks 5 of its 17 additions (those with a statistic PR-2.3 maps), while the catalog's second field `bears_on_e5_or_pes` and part 3's own round-3 count mark all 17, so the counts shown with the scoping ruling (3, 50 and 5 bearing) mix two readings. | V12-1a, V12-1b+V12-12 | APPLIED: PR-5.6 says the flag does not follow the definition in round 3 and that every addition is flagged under the definition before its round is counted; the log row discloses the mix; no rule's state moves (every round incomplete) |
| V12-2 | MINOR | PR-0.7 (21), PR-5.6; the change list's P04; the log row | The DRAFT added "complete" from part 3's protocol (P3-8) but not "consecutive", from the same sentence and the rule part 3 reported. | V12-2a to V12-2d | APPLIED: "two consecutive rounds" |
| V12-3 | MINOR | PR-2.3, R3 | R3's adopted candidate is "Yes, labeled computed" and the log's row ends R3 with "labeled computed"; the DRAFT carried the candidate's Text only. | V12-3a, V12-3b | APPLIED |
| V12-4 | MINOR | PR-2.2, R9, with R5 and PR-5.2's R1 | R9 counts the median over a source's registered hypotheses, while R5 (map, then median) and R1 (S2 over every specification a median is taken over) spoke of specifications only. | V12-4 | APPLIED: the registered hypotheses are the specifications that median is taken over |
| V12-5 | NIT | the log row, "Read before it" | The candidate texts gave single-source values as well as counts. | V12-5 | APPLIED: those values named |
| V12-6 | NIT | the change list's P03 (N01's replacement) | Every line it names is true on main, but it left out the paper-alone reference K5. | V12-6 | APPLIED |
| V12-7 | MINOR | the landing collateral | Six present-tense statements on main that v1.2's landing makes false carry no sha256 prefix, so the landing's prefix finders could not see them. | V12-7 | APPLIED: each edited at landing (section 4) |
| V12-8 | NIT | the change list's P05 (Part 14.7) | The Overtoad's choice also ordered line L1's part 4 before L5's pre-registration. | V12-8 | APPLIED |
| V12-9 | NIT | PR-5.6, "Reviews and surveys" | "which count when they are cataloged" read as if every cataloged primary source a review finds counted toward the rule. | V12-9 | APPLIED: "and bear on E5 or PES themselves" |
| V12-10 | NIT | PR-5.2, S2: R6 and R2's reconciliation | The reconciliation of R2 with ruling (i) did not say that it reaches a lexicon re-issued inside the evaluation period, which R6 makes a pretrained model. | V12-10 | APPLIED |
| V12-11 | NIT | the change list's P05, the summaries of R2 and R8 | R2's summary dropped "or re-issued"; R8's used its question's title, narrower than its rule. | V12-11a, V12-11b | APPLIED |
| V12-12 | NIT | the log row, "Read before it" | The row inherited v1.1's "only study cells computed" without saying what line L4's C3 computed. | in V12-1b+V12-12 | APPLIED |

The drafter's other flags, judged by the lane and left as they are: "unit", "same standing" and "admitted route" are
carried as the rulings word them (line L1's part 4 is to state in its protocol how its build reads "the same standing");
the header's "Plan of record (v0.5)" is right, since PR-0.7 quotes the plan before its alignment.

## 4. The landing (2026-12-09 and 2026-12-10)

- **The pre-registration.** v1.1 frozen as `validation/frozen/prereg_v1_1.md` (equal to main's `705b5d9e...`), the
  DRAFT the lane read as `validation/frozen/prereg_v1_2_draft.md`, v1.2 written to `preregistration_phase1.md`, and its
  sha256 to `preregistration_phase1.sha256` (`tmp/reeval/s6/install_v12.py`, archived as
  `prereg-v1_2-review/landing/install_v12.py`).
- **The log.** One row, `2026-12-10 (push)`, from the lane's patched draft with its fill-ins, and its sentence on the
  scripts' texts corrected to what the script editor changed (`landing/log_row.py`).
- **The scripts.** The 14 scripts that held v1.1's sha256 (re-grepped over `util/` and `tests/` before and after: no
  other holder) hold v1.2's (`landing/edit_scripts.py`): 14 sha256 constants and 11 version constants; 12 header and
  comment lines that name the version; two refusal texts (v1.1's pre-push finding P-5, `validation/prereg-v1_1-review/prepush/findings.txt`) and six docstrings that said the
  script "was written against" the pre-registration now say it "checks" it; three refusal texts that named v1.1 name
  v1.2, one through the version constant. Each script's own check accepts v1.2 and refuses the frozen v1.1, but
  `2026-12-04_lmu_reeval_l3_v4_output_checks.py`, which records the pre-registration without enforcing it, records the
  mismatch (`landing/prove_checks.json`; `landing/prove_checks.py`: 14 of 14). The outputs they wrote before keep the
  sha256 they recorded, as computed (PR-8.1).

  | script (`util/ad-hoc/`) | sha256 with v1.1's constants (main) | sha256 with v1.2's (this pull request) |
  | --- | --- | --- |
  | `2026-12-03_lmu_reeval_l0_checks.py` | `b8c9a2b3f01ed4e7b343f837145911c7df817f201f4838763b0d17ff89be4b68` | `b99a406ace4ac618448e239cc33574cbc9e5698426084b75e47a015e11230bd5` |
  | `2026-12-03_lmu_reeval_l0_n8_recompute.py` | `2b0627e44ce547bad6e150871b562d7107a39640d4d2eb37ba8626620830b053` | `49014716732f2048906f70b344e15073bd7d91b6444027d2bab7c45c447fc385` |
  | `2026-12-03_lmu_reeval_l0p_annotations.py` | `bf669a69af562ed9cbde6131f21af54e334dfb316a19ef3774b408c48e4d1fbb` | `a5901a271f28477b8454e32b64195d103eb647dcf2b96890d9cc2960198976c6` |
  | `2026-12-03_lmu_reeval_l0p_ledger.py` | `7986e1cdf113de467c140b3d345704d30d399536a0bc6c5bb4ccf45dd5ee4d0c` | `686c361081c6f1f3959cb2878cb325f001697a584930fe562cf71703c13c327c` |
  | `2026-12-03_lmu_reeval_l1_common.py` | `5eb0f3912d20f0fba3980e1bbfa01ef307dd9fbb84f06767dd3e8305b033101b` | `e7bdf05b226f2542c373cb1d5692aa57cfc18c64e55d3dd009ef821d9c5596d5` |
  | `2026-12-03_lmu_reeval_l3_topology_viz.py` | `08c9c04a8c80ad6682abdef8817a087e37f83be8eb679989db8660683be27080` | `3f11fa9b538a038fdcfb41c3402a95fb3c5d63670ca2b701f29f76239bd69146` |
  | `2026-12-03_lmu_reeval_ld_common.py` | `c6ac4b1d4eccccb3f5557e8fbe9919e3a0f5fb438e9aa69118228ac6732a4e8b` | `c70a52d9ab3ee6b99b6d4a761699072ec6366a5b15119e9a4044ebe36f1c9c39` |
  | `2026-12-04_lmu_reeval_l2_claims.py` | `09d2f68434df20156deadd75e53627e411b764a60b8d25057792f05acdb66e55` | `570f2fea3f0988368a6d4f3328a811c6dcafecc11849401656541eaf42330342` |
  | `2026-12-04_lmu_reeval_l2_common.py` | `a8862406ef918bdbd8e0bc679115a1d293dd7c1cc743ac53fbb5c4a3ff474e0b` | `8eb27283ce8fcb22f12a313c8ba0fe0cc6370b40e24976a7c5187b4763a745db` |
  | `2026-12-04_lmu_reeval_l2_ocr.py` | `12b2cd2ce6a1183d27f592d5a264b050c59316714d95045b7ecf3530241c7373` | `4d19e54829ba4a30e7ec25d0c0263845d71388dbea38a6d19daae630f97b0c64` |
  | `2026-12-04_lmu_reeval_l2_repro_check.py` | `d8d5e7a867f5768a117ca1840283dc726dc6115249d81e29677cc6838bc219df` | `6485e4c8ed405082e2206e0fe82438f0ed22dd686a33aef5845d57f958a4a600` |
  | `2026-12-04_lmu_reeval_l3_v4_output_checks.py` | `be7ee457b68a72b0c4ea55195f367c735ff853a0d0601b4886b2646cecb88171` | `4a03387deeff50ca14385bc49c95ab6b116dd39c543f9e9ad79b85aab8d43adf` |
  | `2026-12-04_lmu_reeval_l4_envs.py` | `d10cd5ac66a37c55435221788f130bbd2075724f30fb14098a2c8ffca645e0b4` | `191175d57254269912c8396b4548c319cb4f9be92534eca648025f3f2c80c1f4` |
  | `2026-12-07_lmu_reeval_l4_compare_common.py` | `91939d77a568f90ac4e5815b6097b9c346ea515594e86de83946254ce024ab29` | `72c1c622a134a6a8a4f52f4142547e84733e4ab82753a06c91fff149512fc66e` |

- **The plan.** v0.8 (`landing/apply_plan_v0_8.py`, from `lane-V12/patched_plan_v0_8.md`, fill-ins: the date, v1.2's
  sha256, this record's path): P01 to P05 and nothing else; a word-level comparison with the drafter's own applied copy
  differs by exactly the lane's five fixes to the change list.
- **The pins and the collateral.** The L2 note, `notes/JUNIPER_2026-12-04_JUNIPER-RECURRENCE_LMU-EQUITIES-BEST-PRACTICES-GAP-ANALYSIS.md`,
  becomes v0.4: Part D4.10's four script sha256, its sentence on why they moved, the header's note of where v1.2
  replaces v1.1, and a dated entry (`landing/note_pin_edits.py`). The L3 note,
  `notes/JUNIPER_2026-12-03_JUNIPER-RECURRENCE_LMU-TOPOLOGY-VISUALIZATION-SURVEY.md`, lines 8 and 9: the topology
  script's new sha256 and the versions its `figures` subcommand checks (V12-7). The L1 note,
  `notes/JUNIPER_2026-12-03_JUNIPER-RECURRENCE_LMU-AND-EQUITIES-FORECASTING-LITERATURE-REVIEW.md`, line 66, and the L4
  note, `notes/JUNIPER_2026-12-07_JUNIPER-RECURRENCE_LMU-KNOWN-GOOD-IMPLEMENTATION-COMPARISON.md`, line 117: which
  version the shared module holds (V12-7). The evidence README, `reports/2026-12-03_lmu-skill-reevaluation/README.md`:
  its intro, the pre-registration table (v1.2's row, the sidecar's row with L4's comparisons added, this record, the
  frozen v1.1 and DRAFT, the review's directory), its `l2/` line on the scripts' constants and its `l4/` line on the
  re-recording (`landing/readme_edits.py`; the `l4/` line's date, which that script wrote as 2026-12-09, corrected
  by hand to 2026-12-10, the day of the re-recording, after the pre-push check: P6-1). The LD and L0 notes are
  untouched.
- **Line L4's record.** `l4/environments.json` re-recorded under v1.2, last, after the plan's final edit
  (`--build record`, no rebuild, with the interpreter flags and environment of session 4's re-recording: `-I -B`,
  `PYTHONDONTWRITEBYTECODE=1`): only the pre-registration's sha256 and version, the script's and the plan's sha256, the
  times and the disk count changed (3.232 GiB to 4.414 GiB: the total also counts line L4's scratch directory,
  `tmp/reeval/l4/`, which grew with session 5's comparisons; each environment's own figure is unchanged); the freeze files are byte-identical; `--verify` passes.

## 5. The pre-push check (one lane, the whole pull request)

One lane, P6, on 2026-12-10, on a frozen copy of the pull request (55 files: 25 changed, 30 new; equal to the live
files, which it re-checked at 14:56Z and 15:24Z, and to the base, main at `fff52c24`), against item 1 of session 5's
handoff, the fidelity review's V12-7 and the sources above: 19 findings, 0 BLOCKER, 0 MAJOR, 7 MINOR and 12 NIT;
verdict push-with-fixes. Its files are in `prereg-v1_2-review/prepush/` (`findings.txt`, `fixes.json`, `LOG.md`,
`AGENT_REPORT.txt`).

- **The MINORs.** P6-1: the evidence README dated the v1.2 re-recording of line L4's record 2026-12-09; it ran on
  2026-12-10. P6-2: the log's v1.2 row did not say that line L1's part 4 had started under v1.2 as installed in the
  worktree, before the push. P6-3: that row said the scoped stopping rule was carried in a candidate text's words; no
  candidate text covers it, and "consecutive", completeness and the definitions are readings. P6-4: this record
  called the drafter's and the lane's derivations of p3-d and p3-h independent, though the lane had read the drafter's.
  P6-5: section 6's disclosure to the Overtoad holds once it is made. P6-6: the archive lacks the lane's `analysis/`
  files, V12-1's evidence, and each `SHA256SUMS` names files not archived. P6-7: this section and the lane's files.
- **Applied.** All 21 of its text fixes, each target's own through the arc's applier in strict mode
  (`util/ad-hoc/2026-12-03_lmu_reeval_apply_fixes.py --strict`; `landing/apply_prepush_fixes.py`, with the fixes as
  applied in `landing/prepush_fixes_applied.json`), P6-2's new text reworded once by the orchestrator: 21:43:52Z is
  when v1.2 was installed in the worktree, the reviewed bytes dating from 21:41:17Z. P6-5: the Overtoad was told in
  session 6's report of 2026-12-10, and this pull request's description says it. P6-6: section 2 names what the
  sums list and the archive leaves in the arc's scratch, and how V12-1's counts re-derive from the landed catalog.
  P6-7: this section and `prereg-v1_2-review/prepush/`.
- **What the lane held.** v1.2 is the frozen DRAFT with the fidelity review's 7 fixes, byte for byte; the frozen v1.1
  and the sidecar are right; the log row is the lane's patched row with its fill-ins; the 14 scripts change only the
  lines that name or check the pre-registration's version, every rule claim in them holds, and the archived checks,
  re-run on the final bytes, pass 14 of 14; every recorded sha256 recomputed; line L4's record differs from main's only
  in the allowed fields; the plan's v0.8 is v0.7 with P01 to P05 and their fill-ins; spelling, links, tables, the
  secret scan (with its control), G-TMP, G-PATH, the CodeQL prescreen and the loop-variable check are clean.
- **Not checked by the lane.** Line L4's `--verify` (it writes logs; the orchestrator's run at 14:53Z passed),
  pre-commit (its fixers rewrite files; the orchestrator's run passed, changing nothing), and CodeQL and CI's Sequence
  Safety (the orchestrator's probe found no symbol lost).

## 6. Left open, for L5's pre-registration or a later ruling

- **To be disclosed to the Overtoad with this landing** (V12-1; in the pull request's body and the session's report): the round-by-round counts shown with the scoping ruling of
  2026-12-08T04:30:09Z (3, 50 and 5 additions bearing on E5 or PES) took round 3's from a flag that marks 5 of its 17
  additions, while the catalog's second field and part 3's own count mark all 17. v1.2's definition follows neither;
  line L1's part 4 flags every addition under it. Rounds 1 and 2's counts (3 and 50) come from the same flag, which
  the lane found applied unevenly there too (V12-1's evidence: some additions flagged with statistics PR-2.3 does
  not map, one left out for that reason). No rule's state moves: every round so far is incomplete, and the rule
  is NOT MET.
- p3-d's and p3-h's own answers, for the counts reported beside the stopping rule (section 2).
- Carried for L5's pre-registration in v1.2's Part 9, neither a ruling: which value an own-ticker median takes for a
  cross-sectionally demeaned R2 (line L1's C3-16, `validation/l1-review-p3/lane-C3/findings.txt`), and T1.1's read at each delay's sample center (line L4).
- Still open from v1.1's record (its section 6): whether "evaluated" (P1) means an interval or a test; whether
  "measured size" is line L2's synthetic figure or L5's own; PR-3.1's bootstrap, oversized at the forecast level too.
