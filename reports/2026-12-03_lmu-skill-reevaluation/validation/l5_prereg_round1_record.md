# LMU Skill-Study Reevaluation -- Line L5's Pre-registration, Review Round 1 Record

**Reviewed**: line L5's pre-registration draft v0.4 and its VALUES_SPEC v0.4, archived as
`reports/2026-12-03_lmu-skill-reevaluation/validation/frozen/l5_prereg_v0_4.md` (sha256
`15d988e5bece9ef592a1a6266433c9c40e23c3b45c6a1494a575e56b0bda23a5`) and `l5_values_spec_v0_4.txt` beside it
(`c304b885c30809d9b3d9ed022e93b1b8a0b7b3a8683c0cc3fe20f2856426d0fe`)
**Result**: draft v0.5 and its VALUES_SPEC v0.5 (`tmp/reeval/s15/l5_preregistration_DRAFT_v0_5.md` and
`tmp/reeval/s15/VALUES_SPEC_v0_5.txt` in the worktree), archived as `validation/frozen/l5_prereg_v0_5.md`
(`2c3967668dec557a048324149218e7e649ff2c2c0477adf0c83a3f1e28812b1c`) and `l5_values_spec_v0_5.txt`
(`67ce1b65ca6748310d6df5cf3de78a2969a1cb7ee3123d84ab024424a9637f05`)
**Date**: the round 2026-12-29 (UTC); the rulings, the editor's pass and this record 2026-12-30
**Form**: finding, verdict, what changed (the plan's Part 4.5,
`notes/JUNIPER_2026-12-03_JUNIPER-RECURRENCE_LMU-SKILL-STUDY-REEVALUATION-PLAN.md`, v0.11), as in
`validation/prereg_round1_record.md`, the Phase-1 file's. The files listed in section 12 carry the detail.

Paths that begin with `validation/` or `l5/` are under `reports/2026-12-03_lmu-skill-reevaluation/`, as the push installs
them; a path that begins with `tmp/` names a scratch file that stays in the worktree. "The file" is line L5's
pre-registration, and L5-x.y its rules, in v0.5's numbering, which is v0.4's. "The Phase-1 file" is `preregistration_phase1.md`,
v1.5, and PR-x.y its rules. **This record holds no value of the study's results**: counts, names, signs where a point turns
on one, times and sha256 only. v0.4, v0.5 and some of the archived findings do hold values.

---

## 1. The round

Six lanes read the frozen pair on 2026-12-29, each blind to the others. No frozen file's sha256 moved.

| Lane | Lens | Findings | BLOCKER | MAJOR | MINOR | NIT | Lane verdict on the push |
| --- | --- | --- | --- | --- | --- | --- | --- |
| S | statistics: tests, routes, sizes, intervals, multiplicity | 14 | 0 | 6 | 7 | 1 | yes-with-fixes, S-10 better answered before the push |
| D | design and inference: does each benchmark discriminate | 12 | 0 | 4 | 7 | 1 | yes-with-fixes, D-1 and D-3 put to the Overtoad first |
| F | fidelity to the sources | 10 | 0 | 1 | 2 | 7 | yes-with-fixes |
| V | the values as printed | 5 | 0 | 0 | 1 | 4 | yes-with-fixes |
| T | traceability and the rulings | 11 | 0 | 3 | 8 | 0 | yes-with-fixes; no, unless the five edited ruled texts are dealt with on record |
| B | budget, feasibility, the arc's hazards and the push | 14 | 0 | 4 | 8 | 2 | yes-with-fixes |
| All | | 66 | 0 | 18 | 33 | 15 | |

The counts are the severity labels in each lane's findings file, recounted for this record; they equal each lane's own
summary, the triages' headings and `COVERAGE.txt`. No lane found a printed value that differs from the values of record: lane V
compared 286 printed tokens and 37 relations, and all hold. No fix of the round changes a printed value.

**Dispositions**, after the check of section 2:

| Disposition | S | D | F | V | T | B | All |
| --- | --- | --- | --- | --- | --- | --- | --- |
| CORRECTION | 4 | 2 | 9 | 4 | 3 | 8 | 30 |
| SETTLED | 3 | 0 | 0 | 0 | 2 | 3 | 8 |
| RULED-TEXT | 2 | 2 | 0 | 1 | 5 | 0 | 10 |
| LIMIT | 4 | 5 | 0 | 0 | 0 | 3 | 12 |
| QUESTION | 1 | 1 | 0 | 0 | 0 | 0 | 2 |
| DUPLICATE | 0 | 2 | 1 | 0 | 1 | 0 | 4 |
| All | 14 | 12 | 10 | 5 | 11 | 14 | 66 |

S-10 is counted once, under SETTLED; part of it became a question. So three questions stand on four findings: S-11 with its
duplicate D-3, D-1, and part of S-10. No finding was rejected. The lanes had classed 11 findings QUESTION (S-10, S-11, S-12,
D-1, D-3, D-7, D-8, T-7, T-8, T-10, B-13), and lane S called the rule behind a twelfth, S-6, a question. The eight that are not
among those four were closed from the documents, by a stated limit or by an archive, and section 7 says how.

---

## 2. Triage, check and decision

- **Two triages** disposed of the 66 findings, each by its own re-derivation: lane L5RT1 took 43 (lanes S, D, F and V, with
  T-1 and T-10; `validation/l5-prereg-r1/triage-1_DISPOSITIONS.txt`), lane L5RT2 took 23 (the rest of lane T, and lane B;
  `triage-2_DISPOSITIONS.txt` there).
- **Lane L5RC checked both** (`triage_check_findings.txt` and `COVERAGE.txt` there): 66 of 66 covered, none missing, none
  doubled; **one disposition overturned, in part (S-10)**; 11 findings of its own, 3 MAJOR, 5 MINOR and 3 NIT.
- **The decision** (`DECISIONS.txt` there): the dispositions as lane L5RC left them.

Lane L5RC's findings and how each was closed:

| Id | Severity | Finding | Closed by |
| --- | --- | --- | --- |
| L5RC-1 | MAJOR | S-10's settlement hid a choice: which contrast and which family size give U5's F_U3 on a volatility target | Question L5R-Q3; the merged fix R1-S10 keeps only the two settled operands |
| L5RC-2 | MINOR | L5R-Q1's draft missed a ground (the plan's E2 row uses the same phrase), and its candidate A did not report the reading it replaces | The question and candidate A corrected before the asking |
| L5RC-3 | MINOR | Candidate C of L5R-Q2 contradicted the fact sentence of fix R1-D1 | Candidate C corrected; it was not chosen |
| L5RC-4 | MAJOR | The text names `garch_outputs.json` and `har_outputs.json` as beside `values.json`; the push does not install them | Way (i), the orchestrator's choice: they stay out, and L5-0.3 (c) says where "beside" is (fix RT2-B8a+B2) |
| L5RC-5 | MAJOR | The push list archived nothing of this round's own questions | Done by juniper-ml#3234 (section 3) |
| L5RC-6 | MINOR | No candidate file carries the entries a ruling needs in the file's lists | Lane L5F11's edits, among them D07, D12, D18, D22, D45 and D47 |
| L5RC-7 | MINOR | R1-S9 sets how the null arm is resampled from inside another rule | L5F11-D29: a pointer in L5-4.5 |
| L5RC-8 | NIT | Two different lanes bear its name | This record says "the check lane of v0.3 rev2" for the earlier one (section 5) |
| L5RC-9 | NIT | R1-F9 replaced one unverified merge time by another | The merged fix says "committed"; L5F11-D08 prints the forge's figure |
| L5RC-10 | NIT | The archive's path rule does not cover the traceability table | A parenthesis in RT2-B8a+B2 |
| L5RC-11 | MINOR | Rows of the push list name no source | Its checked list gives them (`tmp/reeval-l5-prereg-r1/triage-check/PUSH_MANIFEST_checked.txt`, in the worktree) |

---

## 3. The three questions and the rulings

Three points no document settles went to the Overtoad on 2026-12-29, as one thread message listing each form's three
options. His answer, sent 2026-12-30T20:43:21Z: "Option 1 on all three: L5R-Q1, L5R-Q2 and L5R-Q3." **Recording time of all
three: 2026-12-30T20:50:01Z.** Option 1 of each was candidate A, the recommended one.

| Question | Findings | Ruled: candidate A | Post hoc status, as the forms stated it |
| --- | --- | --- | --- |
| L5R-Q1 | S-11, D-3 | In E3's presence (L5-9.3 (a)), the floor in "a target above the floor" is read by the refuted branch alone; the verdict under the earlier reading is reported beside, deciding nothing (seven texts) | Post hoc: chosen after the volatility margins were printed; it can move the verdict toward SUPPORTED only |
| L5R-Q2 | D-1 | A T1.2 cell whose injected signal holds no random draw is run once per distinct signal; its floor is a step, with no interval (L5-4.10; one text) | Not post hoc for any result: no T1.2 result exists |
| L5R-Q3 | S-10, in part | U5's floor on a volatility target: the configuration's theta less the stronger baseline's, at the Holm level of its family of horizons (L5-2.4 (b); one text) | Labeled post hoc: the margins it is compared with are printed; no floor exists |

None changes a printed value, the values code or the Phase-1 file. The questions as asked, the forms as shown, the answer
verbatim, the three candidate files, whose texts are the ruled texts, and what they replay on (`REPLAY_BASE.txt`) are in
`validation/l5-prereg-r1-rulings/`, on main since juniper-ml#3234 (merged 2026-12-30T22:14:14Z, squash `4a385f0073af`).

The second look disputes one statement of the table: its lane L5R2S reads the ruled text of L5R-Q1 as also able, in one
case, to take support away (its finding L5R2S-1). That point is round 2's; its check was not done when this was written.

---

## 4. How the fixes were applied, and the checks

Every step used `util/ad-hoc/2026-12-03_lmu_reeval_apply_fixes.py --strict`, each with exit 0 and no SKIPPED, NOT-FOUND,
MULTIPLE or OVERLAP. Lane L5REC1 replayed the chain for this record; it gives v0.5 byte for byte.

| Step | Fix file | Entries | Result, sha256 |
| --- | --- | --- | --- |
| 1, the draft | `validation/l5-prereg-r1/merged_fixes_r1_draft.json` | 53 | `602c805cc06153f306d3abbb54e6a41b725763b034cdf7b767d581f4d09fbfaf` |
| 1, VALUES_SPEC | `validation/l5-prereg-r1/merged_fixes_r1_values_spec.json` | 6 | `ad99e3aed098416221c9d44f4f4bdcf3633039500f5116cb18a435fdc7489fcd` |
| 2, the draft | the three candidate files in `validation/l5-prereg-r1-rulings/`, their time marker replaced by the recording time | 7 + 1 + 1 = 9 | `dea60a3ff66ab784b8ea26df41ff72b74c4ad5e10b09ef8ef0f0a87efac4e4c0` |
| 3, the draft: v0.5 | `validation/l5-prereg-r1/fixes_v0_5_draft.json` | 47 | `2c3967668dec557a048324149218e7e649ff2c2c0477adf0c83a3f1e28812b1c` |
| 3, VALUES_SPEC v0.5 | `validation/l5-prereg-r1/fixes_v0_5_values_spec.json` | 7 | `67ce1b65ca6748310d6df5cf3de78a2969a1cb7ee3123d84ab024424a9637f05` |

- **Step 1** starts from the frozen v0.4 pair. It is lane L5RC's merge of the triages' files: 35 and 4 entries of lane
  L5RT1, 18 and 2 of lane L5RT2. Three carry that lane's changes (R1-S10, R1-F9, RT2-B8a+B2). The triages' files give
  the same bytes in either order. No ruling has a text for VALUES_SPEC, so step 2 leaves it as step 1 made it.
- **Step 3** is lane L5F11's: the version, the lists of rulings, and the sentences the fixes or the rulings made stale, each
  with its source (`tmp/reeval/l5/v0_5_edit/CHANGES_v0_5.md`, in the worktree). It changes no rule.
- **Checks on v0.5** (lane L5F11's `checks.out`, in the worktree): the check of the printed values, RESULT PASS, with v0.4's
  counts (253 map entries, 170 numbers, 22 table rows, 0 markers left); the absolute check of the ruled texts, none lost,
  the nine new ones present once; the markdown structure screen, 0 problems; the spelling sweep, clean.
- **Six texts the round added are marked proposed**: R1-S4, R1-S5, R1-S6, R1-S9, R1-S14 and R1-D8. Lane L5RC read them and found
  them sound; the second look reads them again.

---

## 5. The ruled texts

Lane T compared the 61 ruled texts of v0.4 with what was ruled: 54 verbatim, 2 amended under a marked later ruling, 5 not
verbatim (T-2 to T-6). All five edits date from 2026-12-13 to 2026-12-21, before any value of record. By the
triage's account, which lane L5RC upheld, neither the edits nor their repair changes what a rule gives.

| Finding | Ruling, place | The edit, and who made it | What was done |
| --- | --- | --- | --- |
| T-2 | L5D-Q21, L5-10.5 | The clause "a cut never removes a cell whose floor or margin a verdict reads" replaced: it was false of block G, which the same sentence cuts first. Lane L5E, 2026-12-13 | **Amendment kept and marked**; not asked again (section 6) |
| T-3 | L5P-Q19 A, L5-10.5 | Two insertions limiting T3.2's fits to those beyond the values lane's. The check lane of v0.3 rev2, 2026-12-20 (its fixes 3a and 3b) | **Restored**, both segments; the point stated beside; the cap's count is the same |
| T-4 | L5D-Q1 A, L5-0.6 (2) | A clause added on T1.4's bench copy (lane L5PQ); a wrong reference corrected from L5-3.1 to L5-3.3 (lane L5E, 2026-12-13) | The clause **moved out**; the corrected reference **kept and marked** |
| T-5 | L5P-Q16 C, L5-10.5 | The closing period turned into a colon and a clause. Lane L5F2, 2026-12-19 | **Restored**; the clause is a sentence of the file's own |
| T-6 | L5V-Q3 A, L5-7.2 | A gloss inserted (lane L5R4C, 2026-12-21) and the closing period turned into a semicolon (lane L5NQ, 2026-12-20) | **Restored** in both places; both points stated beside |

Five more findings touch a ruled text and leave it as printed, with a fact or a limit beside it where one is due: S-13, S-14,
D-5, D-10 and V-2.

**The check that replaces the relative one** (T-11): every ruled text is present once, with its time, in the file to be
pushed; a ruled text whose candidate reads "as printed" is compared with the print word by word; a segment that ends a
sentence in its candidate ends one in the file; the relative check stays for each edit step.

**The marked changes in "as printed" texts.** Triage 2 wrote that such a text may differ from the print by a later ruling's
marked text or by the changes of T-2 and T-4, "and no other". That list is incomplete (finding L5R2F-7 of the second look):
changes settled under an open point stand there too, each citing the point. The full list, with the ruling where there is one:

| Rule | Open point | Ruling |
| --- | --- | --- |
| L5-1.5 (e) | P25 | L5P-Q11 |
| L5-1.8 | P27 | |
| L5-4.2 (e) | P13 | L5P-Q14 |
| L5-4.7, block G | P6 | L5P-Q2 |
| L5-4.8 | P24 | |
| L5-6.3 and L5-6.6 | P23 | |
| L5-7.9 (d) | P30 | L5P-Q13 |
| L5-8.2 | P12 | |
| L5-10.5 | P29 | L5P-Q16, L5P-Q17 |
| L5-10.5, the amended sentence | none: T-2 | marked in the text |
| L5-0.6 (2), the reference | none: T-4 | marked in the text |

---

## 6. For the Overtoad to see beside the push

None of these is a question; each was closed without one, and the round asks that he be told.

- **T-2.** One clause of the print he chose with L5D-Q21 did not hold for block G. The option he was shown did not carry the
  clause, and three options he chose later state the cut of block G (L5P-Q2, L5P-Q12, L5P-Q19). The cut order is the one he ruled.
- **S-1, with F-1, D-2 and T-1.** Ruling L5V-Q19's text cites L5-2.4 (b) for the unit where q is above 1. The outcome it cites
  stands; the reason printed for it was false and is corrected.
- **S-13, with S-2.** L5V-Q19's text records, for the 12 units with q below 0, that the baseline's mean QLIKE lies between
  NF_h's interval ends. The same holds in 52 other units; with them, at every unit at h 1. The ruling applies the rules whatever the count.
- **T-10.** NPV4-3 (two cells whose p_h is 0) was settled from PR-2.1, PR-3.2 and PR-3.3 without him, where its twin, NPV4-1,
  became L5V-Q19.
- **T-8.** Candidate A of L5V-Q18 named the unchecked file on its "Text:" line. The text entered is the checked one, two phrases
  longer, with no rule added.
- **B-3.** At the rates on record the runs counted within the 763 CPU hours come to about 805. So block G is cut whole unless
  the probes come in about 5% lower, and the verdicts at h above 1 lose the floors it measures.

---

## 7. The 66 findings

One row each. The severity is the lane's; the disposition is as lane L5RC left it. R1-... and RT2-... are entries of the
merged fix files of section 4; L5F11-D... is an entry of `fixes_v0_5_draft.json`. The rule after a fix id is where it stands.

### Lane S: statistics: tests, routes, sizes, intervals, multiplicity

Source: `validation/l5-prereg-r1/lane-S_findings.txt`.

| Id | Severity | Defect | Disposition | What changed, and where |
| --- | --- | --- | --- | --- |
| S-1 | MAJOR | Of the one unit where q is above 1 the draft says "no verdict reads it"; U5's measurability (L5-9.10) and E3's presence (L5-9.3 (a)) read delta_3 q there | CORRECTION | R1-S1a (L5-2.4), R1-S1b (L5-12.5): "no share reads it", the two conditions named, the correction dated after the values were printed; no rule changed |
| S-2 | MAJOR | The fact that the stronger baseline's mean QLIKE lies between NF_h's interval ends is stated for the 12 units with q below 0 only; it holds in 52 more | LIMIT | R1-S2 (L5-2.4): the wider count, 64 of the 138 units with no withheld interval, all 22 units at h 1 among them; no verdict reads an interval (ruling L5V-Q8) |
| S-3 | MINOR | In 27 of the 940 printed intervals NF_h's point lies below its own interval's lower end, unstated | LIMIT | R1-V3-S3 (L5-2.4): the count, and that an interval is the refits' spread, not a bound on the point |
| S-4 | MAJOR | U3's threshold sits in a Holm family of sixteen but prints B = 2,000 and a flat 95% bound, against PR-3.1; its p-value is not defined | CORRECTION | R1-S4 (L5-1.5 (c)): B = 10,000 and the Holm level from PR-3.1 and PR-3.4; the p-value stated, marked proposed |
| S-5 | MINOR | The unit of the block length b is unstated for a series with one element per h sessions; read as elements, the calibration must fail at long h | SETTLED | R1-S5 (L5-1.7): b counts sessions (PR-3.1); such a series is resampled at b / h elements, at least two; mechanics marked proposed |
| S-6 | MAJOR | The seed count is set from the first three seeds' own standard deviation, and the same seeds enter the t tests, whose size rises above nominal | LIMIT | R1-S6 (L5-1.10 (c)): the limit stated; the two-stage form that holds its level reported beside, deciding nothing, marked proposed. The rule stands |
| S-7 | MINOR | SUPPORTED and NOT MEASURABLE can both hold: L5-9.4 (b) drops PR-3.3's last clause | CORRECTION | R1-S7 (L5-9.4 (b)): "and the share is not SUPPORTED" restored from PR-3.3 |
| S-8 | NIT | A ratio at a threshold whose interval holds the threshold gets no state from "INCONCLUSIVE between" | CORRECTION | R1-S8 (L5-9.6 (a)): "INCONCLUSIVE otherwise", as PR-3.6 has it |
| S-9 | MINOR | Neither the negative control nor the null arm says whether a dataset's tickers are resampled on common dates | SETTLED | R1-S9 (L5-1.9): the dates are drawn once for all tickers, T1.2's null arm likewise, marked proposed; L5F11-D29 adds the pointer in L5-4.5 (finding L5RC-7) |
| S-10 | MAJOR | F_U3 is read in three places outside a U3 share with no Delta and no family size named | SETTLED in part; QUESTION L5R-Q3 in part | R1-S10 (L5-2.4 (b)): the operands for E3's presence and E2's share settled from the documents; U5's, on a volatility target, by ruling L5R-Q3 A in the same rule |
| S-11 | MAJOR | The gloss that "a target above the floor" means a floor below the SESOI, asked of SUPPORTED too, is the draft's own, unmarked and unruled | QUESTION L5R-Q1 | Ruling L5R-Q1 A, seven texts (L5-9.3 (a), L5-2.4 (b), L5-6.5): the refuted branch alone reads the floor; the earlier reading's verdict reported beside |
| S-12 | MINOR | The calibration's pass band counts the resampling error and not the draw of the one sample it is measured on | LIMIT | R1-S12 (L5-1.7): the limit stated; PR-3.8's criterion stands as written |
| S-13 | MINOR | Ruling L5V-Q19's text records S-2's fact for the 12 units only | RULED-TEXT | No text in the ruled text (L5-6.5); the wider count stands in L5-2.4 (R1-S2) and is disclosed here (section 6) |
| S-14 | MINOR | Ruling L5P-Q10's coverage check visits the one-sided 95% bound; E4's presence reads the bound widened over K = 3 | RULED-TEXT | R1-S14 (L5-4.8, after the ruling's citation): the limit, and the coverage at the widened bound recorded beside, deciding nothing, marked proposed |

### Lane D: design and inference: does each benchmark discriminate

Source: `validation/l5-prereg-r1/lane-D_findings.txt`.

| Id | Severity | Defect | Disposition | What changed, and where |
| --- | --- | --- | --- | --- |
| D-1 | MAJOR | For five of E5's thirteen predictors T1.2 has no Monte Carlo: the injected signal holds no random draw, or a sign alone, so the floor and m_u have no stated reading | QUESTION L5R-Q2 | Ruling L5R-Q2 A (L5-4.10): one run per distinct signal, a step floor, no interval. R1-D1 (L5-7.7) states the fact; L5F11-D23, -D30, -D31 and -D33 align L5-1.10 (a), L5-4.8, L5-4.11 and L5-7.7 |
| D-2 | MAJOR | The settlement of NPV4-2 does not hold as written: two rules read the unit where q is above 1 | DUPLICATE of S-1 | S-1's fixes |
| D-3 | MAJOR | The parenthesis after "a target above the floor" is the draft's own reading, unmarked, and gates E3's presence | DUPLICATE of S-11 | S-11's ruling, L5R-Q1 A |
| D-4 | MINOR | He2(u) has no linear projection on u only when u is symmetric; the draft says so without the condition | LIMIT | R1-D4 (L5-4.11): the R2 of the structure's linear projection on the memory columns is reported |
| D-5 | MINOR | A random direction in raw coordinates (ruling L5V-Q4 A) lies mostly on the columns of the input of largest scale | RULED-TEXT | Ruled text (L5-4.4 (b)) unchanged; R1-D4 (L5-4.11) reports the share of the signal's variance each input's columns carry |
| D-6 | MINOR | Two calibration arms have a null with another explanation: the representation arm's signal place, and the O3 arm's bound by the memory's resolution of the last step | LIMIT | Part (1) made visible by R1-D4's variance share (L5-4.11); part (2): no text, L5-3.3 already calls the delay-0 error "O3's cost" |
| D-7 | MAJOR | A model better than K1 by more than the margin reads INCONCLUSIVE and meets T2.2's condition | LIMIT | R1-D7 (L5-6.3): the case and its direction reported; the row is the plan's as PR-3.8 ratifies it, which only a new Phase-1 version could change |
| D-8 | MINOR | T2.1's grid leaves its third factor, the readouts' own grids, unnamed, against L5-1.14 | CORRECTION | R1-D8 (L5-6.1 (c)): the grids named from the draft's own (L5-7.4 (c), L5-4.2), marked proposed, before any T2.1 run |
| D-9 | MINOR | Three things done between the two values runs (the settlements of NPR7-1 and NPR8F-1, and a change in how the values code assembles q's loss) carry no date | CORRECTION | R1-D9a (L5-2.4 (b)), R1-D9b (L5-1.11), R1-D9c (L5-0.7 (2)), R1-D9v (VALUES_SPEC, V10's note): each named and dated |
| D-10 | MINOR | E2's share has one unit, where delta_3 q is below 0, so it is SUPPORTED or NOT MEASURABLE only | RULED-TEXT | No text: ruling L5V-Q19's text (L5-6.5) and L5-2.4 say so |
| D-11 | NIT | The negative control's threshold lies far above the rate expected under the null, so a pass is weak evidence at 200 repetitions | LIMIT | R1-D11 (L5-1.9): the limit stated; the control's rate is what is read |
| D-12 | MINOR | The printed SESOIs and the plan's oracle rates together forecast that the pooled design does not separate E4 from E5 at h 1; unstated | LIMIT | R1-D12 (L5-7.9 (e)): stated as a forecast from the record, no result and no rule |

### Lane F: fidelity to the sources

Source: `validation/l5-prereg-r1/lane-F_findings.txt`.

| Id | Severity | Defect | Disposition | What changed, and where |
| --- | --- | --- | --- | --- |
| F-1 | MAJOR | The draft says no verdict reads m_U3 at the unit where q is above 1; two rules read delta_3 q there | DUPLICATE of S-1 | S-1's fixes; the lane's wish to put the unit to the Overtoad not taken (PR-2.1 bounds no q) |
| F-2 | MINOR | The block counts of the L2 note's D4.2 are said to hold for every pool; they hold for the 2015-2022 pools | CORRECTION | R1-F-2a (L5-1.4), R1-F2b (VALUES_SPEC, G5): the scope and the other pools' counts |
| F-3 | MINOR | The statement that d 16 cells are DEFECT only at look-back 256 holds only for cells with no other theta multiplier | CORRECTION | R1-F-3a (L5-4.2), R1-F-3b (L5-10.1 (c)): the scope named |
| F-4 | NIT | D4's rulings are said to be in the L2 note "since its v0.6"; they are there since v0.2 | CORRECTION | R1-F-4 (L5-10.2) |
| F-5 | NIT | A quotation of PR-2.1 drops a parenthesis with no ellipsis | CORRECTION | R1-F-5 (L5-2.2 (a)) |
| F-6 | NIT | VALUES_SPEC quotes PR-2.1's sentence on m_h without its closing ": PR-1.3" | CORRECTION | R1-F6 (VALUES_SPEC, V2) |
| F-7 | NIT | The review round's lens file is named without its amendment for v0.4 | CORRECTION | R1-F-7 (L5-0.7 (4)) |
| F-8 | NIT | A field path in `n3_step_matrices.json` is given without its first level | CORRECTION | R1-F-8 (L5-3.6): `result.points[].seconds` |
| F-9 | NIT | The merge time printed for juniper-ml#3157 is the running log's entry, later than the squash commit | CORRECTION | R1-F9 (the header) printed the commit's time; L5F11-D08 restores "merged" with the forge's figure, 2026-12-27T02:11:58Z (finding L5RC-9) |
| F-10 | NIT | Two markers hand the review round a task and would not say what became of it | CORRECTION | R1-F10a (L5-3.3): checked against the L4 note, not re-derived for N6's setup; R1-F10b (L5-6.6): the split's size agrees with the paper, the choice of images stays the file's |

### Lane V: the values as printed

Source: `validation/l5-prereg-r1/lane-V_findings.txt`.

| Id | Severity | Defect | Disposition | What changed, and where |
| --- | --- | --- | --- | --- |
| V-1 | MINOR | Both estimates of a weakly identified fit are said to be in `values.json`; they are in `garch_outputs.json` | CORRECTION | R1-V1 (L5-2.4): the file named; RT2-B8a+B2 (L5-0.3 (c)) says that file is not installed (finding L5RC-4) |
| V-2 | NIT | Ruling L5P-Q1's sentence says 200 draws; the O3 arm's 96 units record one | RULED-TEXT | Ruled text (L5-2.2 (a)) unchanged; R1-V2 (VALUES_SPEC, V3's cell list) records the count, R1-D1 (L5-7.7) the fact |
| V-3 | NIT | NF_h's printed range does not say that it runs over the pooled design's tickers too | CORRECTION | R1-V3-S3 (L5-2.4): 124 units, the 20 study datasets' and the pooled design's |
| V-4 | NIT | The value map takes SESOI_U5,h's range over more units than the row names; the endpoints are equal | CORRECTION | No round-1 fix (the map is not a frozen file); L5F11-D26 (Part 2's lead) names the corrected map, whose 16 entries of that row take the cells alone |
| V-5 | NIT | The one NF_h point of 124 taken at the higher of its two fits' maxima is not recorded in the text | CORRECTION | R1-V5 (L5-2.4): the unit named; it is no printed endpoint |

### Lane T: traceability and the rulings

Source: `validation/l5-prereg-r1/lane-T_findings.txt`.

| Id | Severity | Defect | Disposition | What changed, and where |
| --- | --- | --- | --- | --- |
| T-1 | MINOR | "No verdict reads it", of the unit where q is above 1, contradicts L5-9.10 | DUPLICATE of S-1 | S-1's fixes |
| T-2 | MAJOR | L5-10.5's sentence on what a cut never removes is not the print ruling L5D-Q21 chose, and nothing marks the change | RULED-TEXT | RT2-T5+T2 (L5-10.5): the amended sentence KEPT AND MARKED with its history (section 5) |
| T-3 | MAJOR | Two segments of ruling L5P-Q19 A's text carry insertions made the day after the ruling | RULED-TEXT | RT2-T3a, RT2-T3b (L5-10.5): RESTORED as ruled; RT2-T3c+B3+B13 states the point beside |
| T-4 | MINOR | L5-0.6 (2), ruled "as printed" (L5D-Q1 A), carries a changed reference and an added clause | RULED-TEXT | RT2-T4a (L5-0.6 (2)): the clause MOVED OUT; RT2-T4b: the clause and the corrected reference stated beside, the reference kept and marked |
| T-5 | MINOR | The period that ends a segment of ruling L5P-Q16 C's text is a colon, and a clause follows | RULED-TEXT | RT2-T5+T2 (L5-10.5): RESTORED; the clause a sentence of the file's own |
| T-6 | MINOR | A gloss stands inside ruling L5V-Q3 A's text; lane L5RT2 found its closing period changed too | RULED-TEXT | RT2-T6 (L5-7.2): RESTORED in both places; both points stated beside |
| T-7 | MAJOR | The texts of rulings L5V-Q13 and L5V-Q15 to L5V-Q19 exist only in 13 JSON files under the ignored `tmp/` | CORRECTION | RT2-T7+T8 (the header), RT2-B8a+B2 (L5-0.3 (c)): the push archives them in `validation/l5-values-rulings/ruled-texts/`. INCOMPLETE, carried to round 2 (section 8) |
| T-8 | MINOR | Question L5V-Q18 names two files for candidate A's text | SETTLED | RT2-T7+T8 (the header): the checked file is the record; the unchecked one, two phrases apart, archived beside it |
| T-9 | MINOR | No traceability table has a row for the 12 newest sources, and the one named as current has stale cells | CORRECTION | RT2-T9 (Part 12's opening): one table brought to v0.4, `TRACEABILITY_v0_4_r1.md`, archived in `validation/l5-prereg-sources/`; RT2-B8a+B2 gives its place |
| T-10 | MINOR | NPV4-3 was settled without the Overtoad, where its twin NPV4-1 was put to him | SETTLED | R1-T10 (after L5-2.2's table): the settlement, PR-2.1, PR-3.2 and PR-3.3 as written, dated; disclosed here (section 6) |
| T-11 | MINOR | The arc's check of ruled texts is relative: it cannot see a text reworded before the step it checks | CORRECTION | No text: a correction of the check. The absolute check replaces it as the gate (section 5) |

### Lane B: budget, feasibility, the arc's hazards and the push

Source: `validation/l5-prereg-r1/lane-B_findings.txt`.

| Id | Severity | Defect | Disposition | What changed, and where |
| --- | --- | --- | --- | --- |
| B-1 | MAJOR | The values code of record and its pinned inputs exist only in the worktree's ignored scratch | CORRECTION | RT2-B1 (L5-0.3 (d)), RT2-B1-VS (VALUES_SPEC, OUTPUT): archived with the push, bytes unchanged, in `l5/values_code/` |
| B-2 | MAJOR | The file binds through 164 distinct `tmp/reeval/` paths, some of which its rules read | CORRECTION | RT2-B8a+B2 (L5-0.3 (c)): the documents the rules read are archived in `validation/l5-prereg-sources/`. INCOMPLETE, carried to round 2 (section 8) |
| B-3 | MAJOR | The cap's addends are printed and never their sum: at the rates on record about 805 CPU hours against 763, so block G is cut whole unless the probes come in lower | LIMIT | RT2-T3c+B3+B13 (L5-10.5): the arithmetic and its consequence, beside the ruled texts |
| B-4 | MINOR | L5-4.7's order of blocks cites L5-10.4, which has another order | CORRECTION | RT2-B4 (L5-4.7): order of priority and order of running told apart, in a sentence after the ruled one (the lane's own fix would have edited the ruling's anchor) |
| B-5 | MAJOR | The process cap binds neither TensorFlow's nor LightGBM's threads, and the CPU-hour cap's unit is undefined for those runs | SETTLED | RT2-B5+B6 (L5-1.2): one thread in every pool; the cap counts CPU seconds |
| B-6 | MINOR | L5-1.2 omits two hazards that can end L5's own runs: the orphan reaper, and temporary files in the system directory | CORRECTION | RT2-B5+B6 (L5-1.2): pid files in a run directory; temporary files under the worktree's `tmp/` |
| B-7 | MINOR | Two of L5-11.3's landing checks are scratch files, and the list omits hazards on record | CORRECTION | RT2-B7 (L5-11.3): the hazards added; the two helpers land with the first L5 script |
| B-8 | MINOR | The text names an installed path for four of the files the push installs and a scratch path for the rest | CORRECTION | RT2-B8a+B2 (L5-0.3 (c)), RT2-B8b (Part 2's lead), RT2-B8c (L5-11.1), RT2-B8-VS (VALUES_SPEC, OUTPUT): installed paths and one SHA256SUMS |
| B-9 | MINOR | Statements true of the draft are false of the pushed bytes | CORRECTION | No text now: the push-state edits, one listed pass at assembly (lane L5F11's 28 and 7). INCOMPLETE, carried to round 2 (section 8) |
| B-10 | NIT | markdownlint does not read `reports/`; a direct run of its `--fix` would change pinned bytes | LIMIT | No text: a rule of the push's procedure (no fixing tool on the installed files; sha256 checked last) |
| B-11 | MINOR | The pinned secret scanner reports one line of `values.json` in directory mode, an artifact of that mode | LIMIT | No text: a rule of the push's procedure (read the scan on the pull request; never rename the field) |
| B-12 | MINOR | Two input sha256 that `values.json` records do not, or will not, match the files on main | CORRECTION | RT2-B12 (L5-2.1): which two, and why |
| B-13 | MINOR | The cap's arithmetic does not fix what a probe's projection is, nor whether overruns and repeated runs count | SETTLED | RT2-T3c+B3+B13 (L5-10.5): CPU counts as spent, a repeated run's included, from ruling L5P-Q17's question as asked, which contradicts the lane's reading of one part; a projection is the probe scaled by its count |
| B-14 | NIT | L5-4.9 (c)'s blocking reproduction belongs to no block, and nothing says a cut cannot reach it | SETTLED | RT2-B14 (L5-4.9 (c)): it is no block's, no cut removes it, and it runs before any floor is read |

---

## 8. Three findings incomplete, carried to round 2

Lane L5R2F of the second look checked all 66 against v0.5: 63 correct, 3 incomplete, none missing
(`tmp/reeval-l5-prereg-r2/lane-L5R2F/FINDINGS_R1_CHECK.txt`, in the worktree; the push archives the second look in
`validation/l5-prereg-r2/`).

- **T-7.** The same defect stands for the 16 L5D rulings whose candidate is "as printed": the print, draft v0.1 with lane L5Q's
  fixes, is in no commit and not in the push list (L5R2F-1, MAJOR).
- **B-2.** L5-0.3 (c) says that the settlements the file cites for a reading are archived; most are not in the push list, and no
  sentence maps the paths under `tmp/reeval-l5-prereg-r1/` to their installed names (L5R2F-2).
- **B-9.** The list of push-state edits misses two sentences, and one of its edits has the file state its own push as done
  (L5R2F-4 and L5R2F-5).

The orchestrator accepted these findings and handed them to round 2, whose record says what became of them, and of what lane
L5R2S found in the rules this round added. One judgment that ruling L5D-Q12 leaves to the review round, whether K1's float64
training departs from the plan, was not made in round 1 (lane L5F11's NPV5-1); it too is round 2's.

---

## 9. The limits the round stated

Twelve findings closed as LIMIT: nothing is wrong against a source, or no rule can change, and the reader is told.

- **In the text**: the sign of q at h 1 against NF_h's intervals (S-2) and those intervals' meaning (S-3); T2.1's seed count
  (S-6); the calibration's pass band (S-12); the injected structures (D-4, D-6); a model better than K1 (D-7); the negative
  control (D-11); the pooled design at h 1 (D-12); the cap (B-3).
- **In the push's procedure, with no text**: no fixing tool on the installed files (B-10); the secret scan read on the pull
  request (B-11).

S-14, a ruled-text finding, adds one more beside ruling L5P-Q10's text.

---

## 10. Where the sources differ

- **The merge time of juniper-ml#3157**: 02:12:27Z in v0.4 (the running log's entry), 02:11:57Z as the squash commit's
  time, 02:11:58Z as the forge's merge time, all of 2026-12-27. v0.5 prints the last, as the orchestrator read it.
- **"QUESTION 3" in `COVERAGE.txt`** counts questions. By findings the class holds 2 whole (S-11, D-1), 1 duplicate (D-3) and
  part of S-10. Both are right; section 1 counts findings.
- **Class QUESTION not taken**: the triage and `COVERAGE.txt` say so of S-6, D-7, D-8, T-7, T-8, T-10 and B-13, and neither says it of
  S-12, which lane S classed QUESTION too ("optional additions", in its own list). S-12 was closed as a limit.
- **T-6 has two halves.** Lane T reported the gloss; lane L5RT2 found the period.
- **B-13.** Lane B read the cap as bounding projections only; the question of ruling L5P-Q17 as asked says that CPU counts as
  spent. The fix follows the question.
- **"(proposed" stands 31 times in v0.4, lane D counts 36 marks**: that lane counts marks in any wording, not the string.
- **`editor_fixes_draft.json` and `editor_fixes_values_spec.json`**, one row each in the push list of the round, cannot hold
  v0.5's edits: later sets edit text the earlier ones wrote. This record names each set by its own file (finding L5R2F-6).

---

## 11. Not verified

- The secret scanner's commit scan, CodeQL and the pull request's pre-commit run: they need a commit. Lane L5RT2 ran the scanner
  in directory mode and the other gates on copies; lane L5RC read those outputs and did not repeat them.
- Lane L5RT1's simulations and recounts (S-2, S-3, S-5, S-6, S-12): read by lane L5RC, not run again.
- `TRACEABILITY_v0_4_r1.md`: its 203 older requirement rows were kept, not re-derived; lane T rebuilt 122 on its own.
- D-5's statement on which input carries the signal, on the data: the archive was closed to the lane.
- F-10's re-derivation for N6's setup: a new computation the round's rules allow no lane; L5-3.3 leaves it to the run.
- The forge's times (juniper-ml#3157, #3234) are the orchestrator's readings; this record had no network.
- This record was built from the round's files. It re-derived no finding, and the second look's own findings are cited as that
  lane left them, before their check.

---

## 12. Files

`(*)` marks a file that the round's push list does not name, or names without a path; lane L5RC's checked list or lane L5R2F's
findings ask for it, and it is named here by its own file name. The push's `SHA256SUMS` in each directory is the last word on
what was installed.

| Installed path, under `reports/2026-12-03_lmu-skill-reevaluation/` | sha256 |
| --- | --- |
| `validation/frozen/l5_prereg_v0_4.md` | `15d988e5bece9ef592a1a6266433c9c40e23c3b45c6a1494a575e56b0bda23a5` |
| `validation/frozen/l5_values_spec_v0_4.txt` | `c304b885c30809d9b3d9ed022e93b1b8a0b7b3a8683c0cc3fe20f2856426d0fe` |
| `validation/frozen/l5_prereg_v0_5.md` | `2c3967668dec557a048324149218e7e649ff2c2c0477adf0c83a3f1e28812b1c` |
| `validation/frozen/l5_values_spec_v0_5.txt` | `67ce1b65ca6748310d6df5cf3de78a2969a1cb7ee3123d84ab024424a9637f05` |
| `validation/l5-prereg-r1/lane-S_findings.txt` | `ff36e02a3f024385e0d4efc87fe6148f9f2eab3b9122954d184a3415f4f463ee` |
| `validation/l5-prereg-r1/lane-S_fixes_draft.json` | `355240a24ae1ec01d74fd7afabe7e364eea7225a6ac4106ddf6c46f5b71d7d65` |
| `validation/l5-prereg-r1/lane-S_fixes_values_spec.json` | `37517e5f3dc66819f61f5a7bb8ace1921282415f10551d2defa5c3eb0985b570` |
| `validation/l5-prereg-r1/lane-D_findings.txt` | `cfc623d6594973471787736e68f3b370041f02c1cc28748ee54aeed3ba6e8275` |
| `validation/l5-prereg-r1/lane-D_fixes_draft.json` | `4a57e5cbedbc9e3bdeab8ee86ffaf88493cae1f7111d6ecad523a651def4a6a1` |
| `validation/l5-prereg-r1/lane-D_fixes_values_spec.json` | `b791c8da9e35fe2736b89a1e0115e517a4d6b48f01b067a8a84bd9fb215185d6` |
| `validation/l5-prereg-r1/lane-F_findings.txt` | `3b84a59445adb3009a195ec88ab60bcf43b6ddc3ff36a68c44e05e5670550bcb` |
| `validation/l5-prereg-r1/lane-F_fixes_draft.json` | `bb008b1ce284d6253b38fb28c4e00390cb20fbfc8f0bafbfdea2cba726f48788` |
| `validation/l5-prereg-r1/lane-F_fixes_values_spec.json` | `11ce7c38ac5634795236d723c3fc1ea37e73f3eae0d93b3ae19a2b82db82e59c` |
| `validation/l5-prereg-r1/lane-V_findings.txt` | `ef8d488999dd43ad4a3b60f85d73a219d5cfc31ae2d52c0f73bbb53e0a4d3857` |
| `validation/l5-prereg-r1/lane-V_fixes_draft.json` | `f5158a5f22e523dc4b97fdf08a8d12c41279bd9bcc86a2dcfb6cc90edfc279bc` |
| `validation/l5-prereg-r1/lane-V_fixes_values_spec.json` | `9a3ea157414d00f012e23aa566e28465c468ed125a5ea9120fd5fba67e39e073` |
| `validation/l5-prereg-r1/lane-T_findings.txt` | `199d292d55f8cb77bfbcfc22c8acd49b9aa843a243eece4a7125d201dd463547` |
| `validation/l5-prereg-r1/lane-T_fixes_draft.json` | `8838983d1cf033ade50571b461e0f9b8155305b8d28a4e757ba01044b376550e` |
| `validation/l5-prereg-r1/lane-T_fixes_values_spec.json` | `37517e5f3dc66819f61f5a7bb8ace1921282415f10551d2defa5c3eb0985b570` |
| `validation/l5-prereg-r1/lane-B_findings.txt` | `b95e5b5e0045614cc1f5558a4bd1d694e70d61194d5c1fb7bcdad8a4f25b41be` |
| `validation/l5-prereg-r1/lane-B_fixes_draft.json` | `1404d5c07958c58c6315d4a882881ea3364d32792a712755a96ba917c4d8bcf7` |
| `validation/l5-prereg-r1/lane-B_fixes_values_spec.json` | `eb7aa300e32528cb48ac69a2ffbd61200aa43789961391882ff3970f76ad6794` |
| `validation/l5-prereg-r1/lane-D_PROPOSED_TEXTS.txt` (*) | `f9fc03088149a51e0e8e11b16660373d0ebaf7530f68af8c3720d719666abd2c` |
| `validation/l5-prereg-r1/triage-1_DISPOSITIONS.txt` | `3b82a1624372ef78263618f8e41089fab3417d56aa9a0d03bd97ea5d4774da75` |
| `validation/l5-prereg-r1/triage-1_fixes_r1_draft.json` | `4d2aa2bc540b81c81dff25f7e9181c5f527a4f3df603f2087ba1e9d822a923b3` |
| `validation/l5-prereg-r1/triage-1_fixes_r1_values_spec.json` | `0d10000922642a821f2cceadb442c21d1d9b6eb3b246a5163ae7bee3238c7c42` |
| `validation/l5-prereg-r1/triage-2_DISPOSITIONS.txt` | `ec31acb4a29e44318625a3773f1adcdbf589c62904789fc93204b88feec6941c` |
| `validation/l5-prereg-r1/triage-2_fixes_r1_draft.json` | `2a5331090b575b38145f0f4c98fb75f000f889b6d0e42d3dfdbdcff635e42846` |
| `validation/l5-prereg-r1/triage-2_fixes_r1_values_spec.json` | `3722eb8698c3cbcd081dcd783a8ad2aeabaefd5b863bb7eea55da9a8e3f0cffc` |
| `validation/l5-prereg-r1/triage_check_findings.txt` | `9e201feb1256c74412151cbf4996c049e44052423fffb6f858648bb8ede761f4` |
| `validation/l5-prereg-r1/COVERAGE.txt` (*) | `30c4f0e29a45e50c84b9ee1d5177eb6d327d41ffd27d13d417801a9c6105460e` |
| `validation/l5-prereg-r1/merged_fixes_r1_draft.json` (*) | `207678de3c3def1e02c5696b0844e5bdf03128c52867bef8423fa43145be7621` |
| `validation/l5-prereg-r1/merged_fixes_r1_values_spec.json` (*) | `111859df44610a711fad0ed237eda43b6ebda7ab84dd51abccfd474d875d7571` |
| `validation/l5-prereg-r1/fixes_v0_5_draft.json` (*) | `66304d977948df13a5f60c962ceabbb04487db9eba0a85bdd6ebd4a3611ff89d` |
| `validation/l5-prereg-r1/fixes_v0_5_values_spec.json` (*) | `37523a3c7485b309b181cec252a024c5bea1e0268118359934ea62a00e539b94` |
| `validation/l5-prereg-r1/DECISIONS.txt` | `91d3e0fe4e53b28a3209e2a477352ca9cc96aaed3d562bda2ab52416cf6da25c` |
| `validation/l5-prereg-r1-rulings/ANSWERS.txt` (on main) | `76c8c4af28ddc67760aa41148491df334e9876066998bfb7d3a5544d07c6d44d` |
| `validation/l5-prereg-r1-rulings/QUESTIONS_L5R.txt` (on main) | `989bf3fdc603c8f1e128b70abc828590d9285a53f9a756199aafc73e56a3dd2c` |
| `validation/l5-prereg-r1-rulings/DIALOG_L5R.txt` (on main) | `92edb777626cb9328e35eddb89eaa36d367b5187834fb4004174e5e80cdeeb03` |
| `validation/l5-prereg-r1-rulings/REPLAY_BASE.txt` (on main) | `079010ce3bb031c2e85cca2894fc98600ecda781778126349565bfb0574fe6e4` |
| `validation/l5-prereg-r1-rulings/candidate_fixes_L5R-Q1_A_draft.json` (on main) | `0c0c6d3a1e702cdaafbe5624bd59039246035b4dc0c86b5b6d9e2abd6f8f37f3` |
| `validation/l5-prereg-r1-rulings/candidate_fixes_L5R-Q2_A_draft.json` (on main) | `0f25bce9cbc8e8a9f491806395051fc47bc56a2ad1de8ddbaa8ed7fb655e20bd` |
| `validation/l5-prereg-r1-rulings/candidate_fixes_L5R-Q3_A_draft.json` (on main) | `6feb2117659533d83a318fd693b3bf57e624cbf65fb8a635f4987e7c40c22837` |

**Installed by the push and named above without a sha256**: `l5/values.json`, `l5/values_code/`,
`validation/l5-values-rulings/ruled-texts/`, `validation/l5-prereg-sources/` (the traceability table among them) and
`validation/l5-prereg-r2/`.

**Kept in the worktree only**: the lanes' scripts and outputs, reports and logs, and lane T's `RULINGS_TABLE.txt`; the triages'
drafts of the questions; both push lists (`tmp/reeval-l5-prereg-r1/triage-2/PUSH_MANIFEST.txt` and
`tmp/reeval-l5-prereg-r1/triage-check/PUSH_MANIFEST_checked.txt`); the merged results of step 1, which the fix files
reproduce; lane L5F11's change list, checks and push-state edits (`tmp/reeval/l5/v0_5_edit/`); the briefs of the round; and the
values run's `garch_outputs.json` and `har_outputs.json` (`tmp/reeval/l5/values_run2/out/`).
