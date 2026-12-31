# LMU Skill-Study Reevaluation -- Line L5's Pre-registration, Review Round 2 (the Second Look) Record

**Reviewed**: line L5's pre-registration draft v0.5 and its VALUES_SPEC v0.5, archived as
`reports/2026-12-03_lmu-skill-reevaluation/validation/frozen/l5_prereg_v0_5.md` (sha256
`2c3967668dec557a048324149218e7e649ff2c2c0477adf0c83a3f1e28812b1c`) and `l5_values_spec_v0_5.txt` beside it
(`67ce1b65ca6748310d6df5cf3de78a2969a1cb7ee3123d84ab024424a9637f05`)
**Result**: v1.0, the pushed version, `l5/preregistration.md` (sha256
`403fa815d67affb9e38749e834ba893d07551281f7636b8dd5cd490132446a97`) and `l5/VALUES_SPEC.txt`
(`8f02c36aba348ee62f99f9d69f4fe1040f9f02699ecc11a8fb0fc07251d348d6`)
**Date**: the second look, its check and this record 2026-12-30 (UTC); the ruling 2026-12-31T10:49:48Z; v1.0 2026-12-31
**Form**: finding, verdict, what changed (the plan's Part 4.5,
`notes/JUNIPER_2026-12-03_JUNIPER-RECURRENCE_LMU-SKILL-STUDY-REEVALUATION-PLAN.md`, v0.11), as in
`validation/prereg_round2_record.md`, the Phase-1 file's. Round 1's record is `validation/l5_prereg_round1_record.md`.

Paths that begin with `validation/` or `l5/` are under `reports/2026-12-03_lmu-skill-reevaluation/`, as the push installs
them; a path that begins with `tmp/` names a scratch file that stays in the worktree. "The file" is line L5's
pre-registration, and L5-x.y its rules. "The Phase-1 file" is `preregistration_phase1.md`, v1.5, and PR-x.y its rules.
**This record holds no value of the study's results**: counts, names, times, sha256, and rates from synthetic simulations
only. The file itself, its frozen drafts and `l5/values.json` do hold values.

---

## 1. The second look

The plan's Part 4.5 aims round 2 "at what round 1's corrections changed". Two lanes read the frozen v0.5 pair on
2026-12-30, each blind to the other, starting from a word diff against v0.4. No frozen file's sha256 moved.

| Lane | Lens | Findings | BLOCKER | MAJOR | MINOR | NIT | Lane verdict on the push |
| --- | --- | --- | --- | --- | --- | --- | --- |
| L5R2S | the rules round 1 changed or added, the three rulings L5R-Q1 to L5R-Q3 as entered, the texts marked proposed | 13 | 0 | 4 | 8 | 1 | yes-with-fixes, once its two drafted questions are answered |
| L5R2F | fidelity: round 1's 66 corrections, the ruled texts, the replay, staleness, the push's file list | 7 | 0 | 1 | 5 | 1 | yes-with-fixes |
| All | | 20 | 0 | 5 | 13 | 2 | |

The counts are the severity labels in each lane's findings file, recounted for this record. They equal each lane's own
summary and lane L5R2C's dispositions.

**Dispositions**, after the check of section 2:

| Disposition | L5R2S | L5R2F | All |
| --- | --- | --- | --- |
| CORRECTION | 2 | 5 | 7 |
| SETTLED | 7 | 1 | 8 |
| LIMIT | 3 | 1 | 4 |
| QUESTION | 1 | 0 | 1 |
| All | 13 | 7 | 20 |

What the lanes found sound:

- **Round 1's 66 findings** (lane L5R2F): 63 correct in v0.5, 3 incomplete (T-7, B-2, B-9), none missing. Section 8 closes the three.
- **The rulings as entered** (lane L5R2S): L5R-Q2 and L5R-Q3 do what their questions said and nothing more; L5R-Q1 does too on the
  floor, and left one point unstated (L5R2S-1). The three post hoc statuses are right.
- **The six texts round 1 marked proposed** (lane L5R2S): R1-S6 and R1-S14 accepted; R1-S4, R1-S5, R1-S9 and R1-D8 accepted with
  the additions of section 7.
- **The printed values** (lane L5R2F): none changed from v0.4, by the arc's check and by the lane's own comparison.

---

## 2. The check lane, and what it changed

Lane L5R2C checked both lanes, merged their fixes and made the push's file list (`validation/l5-prereg-r2/lane-L5R2C_findings.txt`,
`lane-L5R2C_DISPOSITIONS_R2.txt` there). It accepted 20 of 20 findings and changed no severity. It changed:

- **one disposition**: L5R2S-2, from a stated limit to a question for the Overtoad, L5R-Q6 (section 5);
- **two drafted questions**: L5R-Q4 and L5R-Q5, both settled from the documents and not asked (section 3);
- **five fixes**: those of L5R2S-2, L5R2S-4, L5R2S-6, L5R2S-11 and L5R2F-2;
- **the push-state edits**, so that they tell of the second look and of the ruling made after it.

It added ten findings of its own: 2 MAJOR, 7 MINOR and 1 NIT.

| Id | Severity | Finding | Closed by |
| --- | --- | --- | --- |
| L5R2C-1 | MAJOR | On L5R2S-2: E3's presence is supported by a union of unadjusted tests, and how their number is controlled is a choice, not a limit | Question L5R-Q6; the merged text states the fact and the reporting rule |
| L5R2C-2 | MAJOR | On L5R2S-1: the finding is true, but the drafted question L5R-Q4 offers to repeal half of a ratified row | Settled; entry L5R2S-1-settled |
| L5R2C-3 | MINOR | On L5R2S-3: a proposed parameter is this look's to correct, not a question | Settled; entry L5R2S-3-settled |
| L5R2C-4 | MINOR | The fix of L5R2S-11 brought in the MLP readout's default cap of 200 epochs, where K1's protocol has 500 | The cap is 500, and a fit that ends at it is reported beside; marked proposed |
| L5R2C-5 | MINOR | Three simulated ranges printed in the fixes of L5R2S-2, -4 and -6 were too narrow or too broad in scope | Widened to hold both lanes' simulations; "at the long horizons" became "at h 42 and 63" |
| L5R2C-6 | MINOR | L5R2S-2 says that ruling L5R-Q1 removed a guard against chance; the earlier floor condition held units back and never controlled their number | The merged sentence says so |
| L5R2C-7 | MINOR | Lane L5F11's push-state edits had no place for a ruling made after the second look, nor for the marks it added | The merged push-state files |
| L5R2C-8 | MINOR | The fix of L5R2F-2 mapped round 1's paths and not the second look's | One sentence more in L5-0.3 (c), and rows in the file list |
| L5R2C-9 | MINOR | The file list named no record of L5R-Q6, no checksums for the archived print, no separate sets of fixes and no simulations | The final file list, 160 files |
| L5R2C-10 | NIT | L5R2S-13 and L5R2F-3 say one thing in two sentences | One merged entry, NPV5-1 |

**The decision** (`validation/l5-prereg-r2/DECISIONS.txt`): the dispositions and settlements as lane L5R2C left them.

---

## 3. Two points settled from the documents

Lane L5R2S drafted both as questions. Neither was asked.

**L5R-Q4** (finding L5R2S-1; `validation/l5-prereg-r2/lane-L5R2C_SETTLEMENT_L5R-Q4.txt`). **This settlement reads a text the
Overtoad ruled on, ruling L5R-Q1's, and he was not asked about it. He is told here.** E3's presence is supported by a change
that "moves an A.6 outcome (PR-3.9) or the statistic beyond its margin". The ruled text then says that a target is above the
floor where the change is detected on it "beyond its margin". Does a change that moves an A.6 outcome, but whose size lies within
the margin, still support?

- **Settled: yes, on any target**, its interval excluding 0. Such a change is then no change "within its margin" for REFUTED.
- **Grounds**: the plan's E3 row joins the two ways by "or"; PR-3.8 ratifies that row "as written"; L5-0.4 keeps this file from
  changing a Phase-1 rule; the question he answered quoted the row whole, moved the floor only, and gave the direction as toward
  SUPPORTED, never the reverse, which the other reading would break; and the ruled sentence itself says "as this item asks".
- **Against**: near its boundary an A.6 outcome can flip by noise (PR-3.3). That is a reason to control the number of tests, which
  is question L5R-Q6, and not to delete a ratified branch.
- **What it does**: one sentence beside the ruled text in L5-9.3 (a). The ruled text is unchanged. No rule and no printed value
  changes. The settlement was made after v0.4 printed the values and before any run of line L5, and the text says so.
- Round 1's record (its section 3) left open whether ruling L5R-Q1 moves the verdict toward SUPPORTED only. Under this
  settlement it does.

**L5R-Q5** (finding L5R2S-3; `validation/l5-prereg-r2/lane-L5R2C_SETTLEMENT_L5R-Q5.txt`). T2.1's ridge grid began at 10^-2, a grid
made for returns, which are nearly all noise. T2.1's series has none.

- **Settled: the grid starts at 10^-6**, and a choice at either end of it is reported beside E2's presence (L5-6.1 (c)).
- **Grounds**: the grid is a parameter marked proposed, which the file leaves to the review to correct; the plan's E2 row compares K1
  with "the model's best readout"; the pinned model's own ridge selection starts at 10^-6; the new grid contains the old.
- **Status**: not post hoc, since no T2.1 run exists. It can only remove an advantage of K1.

---

## 4. The judgment ruling L5D-Q12 left to the review round (NPV5-1)

The text of ruling L5D-Q12 has K1 train in float64 and leaves to the review round whether that departs from the plan. Round 1 did
not make the judgment; lane L5F11 recorded it as NPV5-1. Both lanes of the second look derived it, each without the other.

**Judgment: no departure.** K1's float64 training departs from the notebook's published regime and not from the plan. The plan's
Part 9 defines the reference K1 as built with float64 and names Keras's float32 default only to set it aside; its T2.1 row lists the
protocol's elements and names no precision; its Part 4.8 prices those very runs in float64.

Against it: the protocol's published numbers come from float32. So the entry in L5-0.6 (4) stays, the ruling governs however the
plan is read, and L5-6.2 carries the difference. No rule, run or verdict moves. The text is one sentence in L5-0.6 (4) (findings
L5R2S-13 and L5R2F-3, merged).

---

## 5. The question to the Overtoad, L5R-Q6

**The point.** E3's presence is SUPPORTED when one listed change is detected beyond its margin, on any dataset, configuration or
statistic it is read on. On volatility that is at least 66 one-sided 5% tests at one horizon. No rule said how their number is
controlled, or that it is not.

**Why it was asked.** The plan's Part 10 asks this file for "the multiplicity control across the primary comparisons (Holm)" and does
not say whether a presence is one of them. With no change anywhere, on synthetic contrasts, at least one of the 66 supports in
about 7 to 10 draws in 10 where the margin is at most 1.6 standard errors, and in about 2 to 5 in 10 where it is 2.5. The real ratio
and the real dependence are not known. The question of L5R-Q1 had not told him that the branch is such a union.

**The candidates.** A (recommended): Holm decides, over the units of the supported branch, one family per target kind and horizon,
the unadjusted verdict beside. B: the union decides, the verdict under Holm beside. C: the union decides, its rate of support by
chance a stated limit. The text ruled on, the question and its form as checked, and the
answer verbatim are in `validation/l5-prereg-r2-rulings/`. The orchestrator put it to him on 2026-12-30 as two thread messages, in its
own wording of the checked form, with the same three options in the same order; `ANSWERS.txt` there holds both as shown. Lane L5R2C's
consequential text said that the form had been shown unchanged. The orchestrator corrected that sentence of the header when the push was
assembled, so `consequential_L5R-Q6_A_draft.json` there differs from lane L5R2C's file in that entry alone.

**The ruling** (recorded 2026-12-31T10:49:48Z). The Overtoad chose candidate A, the recommended one. The units of the supported branch form one Holm family per target kind and horizon, a unit's p-value twice its one-sided bootstrap p-value, and a unit supports only where Holm rejects it at 5%, its margin still asked. REFUTED is unchanged, and the unadjusted verdict is reported beside, deciding nothing (L5-9.3 (a), L5-8.8). The ruling can move E3's presence from SUPPORTED toward INCONCLUSIVE only.

It is post hoc (PR-0.5): made after v0.4 printed the values and before any run of line L5. It changes no printed value, no values
code and no Phase-1 rule.

---

## 6. How the fixes were applied and proved

Every step used `util/ad-hoc/2026-12-03_lmu_reeval_apply_fixes.py --strict`, each with exit 0 and no NOT-FOUND, MULTIPLE or
OVERLAP. The steps start from the frozen v0.5 pair, in this order.

| Step | Fix files | Entries, the file | Entries, VALUES_SPEC | Result, sha256 |
| --- | --- | --- | --- | --- |
| 1 | `validation/l5-prereg-r2/merged_fixes_r2_draft.json` and `merged_fixes_r2_values_spec.json` there | 16 | 0 | the file `b7bd0aa38fa3567df41d42f99787670a02a69f1bdcbd5d698566753739fbc9f7`; VALUES_SPEC as v0.5's |
| 2 | the candidate ruled and its consequential edits, in `validation/l5-prereg-r2-rulings/`, one pass, their time marker filled | 3 + 12 = 15 | 1 | not kept |
| 3 | `validation/l5-prereg-r2/merged_push_state_draft.json` and `merged_push_state_values_spec.json` there | 30 | 7 | v1.0, the two sha256 of this record's head |

- **Step 1's 16 entries**: 9 from lane L5R2S's fixes, 3 from lane L5R2F's, NPV5-1 from both, the two settlements, and lane L5R2C's
  list of what was settled (L5-12.5). Two entries carry two findings each (L5R2S-2 with -9, L5R2S-7 with -6), and L5R2S-5 and L5R2F-2 have
  two entries each.
- **Step 3's 30 entries**: lane L5F11's 28, one of them replaced by L5R2F-5's, and L5R2F-4's two. They turn what was true of the
  draft into what is true of the pushed file.
- **Lane L5R2C proved all three candidates**, not only the one ruled. On the merged result and on v1.0's text under each candidate:
  the check of the printed values, RESULT PASS, with v0.5's counts (253 map entries, 170 numbers, 22 table rows, 0 markers left); the
  ruled texts, none lost or changed; the markdown structure screen, 0 problems; every rule cited, defined.
- **The assembly** (lane L5REC2's script `tmp/reeval-l5-prereg-r2/record/2026-12-30_l5_push_assemble.py`) applied the three steps again
  with the placeholders filled. It refuses to finish unless the result equals lane L5R2C's proved text, filled the same way.

---

## 7. The findings

One row each. The severity is the lane's; the disposition is as lane L5R2C left it. An entry named in the last column is one of
`merged_fixes_r2_draft.json`, unless it is said to be a push-state edit. No finding was rejected.

### Lane L5R2S: the rules

Source: `validation/l5-prereg-r2/lane-L5R2S_findings.txt`.

| Id | Severity | Defect | Disposition | What changed, and where |
| --- | --- | --- | --- | --- |
| L5R2S-1 | MAJOR | Ruling L5R-Q1's text leaves unstated whether a listed change that moves an A.6 outcome within its margin still supports E3's presence | SETTLED (drafted as L5R-Q4) | Entry L5R2S-1-settled (L5-9.3 (a)): it does, beside the ruled text (section 3) |
| L5R2S-2 | MAJOR | E3's SUPPORTED is a union of unadjusted one-sided tests, chance alone can often support it, and nothing says so | QUESTION L5R-Q6 | Entry L5R2S-2+9 (L5-9.3 (a)): how the two branches count, the simulated rates, and what each SUPPORTED is reported with; the ruling (section 5) |
| L5R2S-3 | MINOR | T2.1's ridge grid is one made for returns; a lower end that binds leans E2's presence toward SUPPORTED | SETTLED (drafted as L5R-Q5) | Entry L5R2S-3-settled (L5-6.1 (c)): from 10^-6, a choice at an end reported (section 3) |
| L5R2S-4 | MAJOR | The calibration of a route fails more often than not at the longest horizons even where the route is exact, and L5-1.8 then abandons the route | LIMIT | Entry L5R2S-4 (L5-1.7): the limit stated for h 42 and 63, the direction of a failure recorded; PR-3.8's criterion stands |
| L5R2S-5 | MINOR | F_U3 is set against a margin in theta's units while a listed change is read on other statistics too, and which standard error it uses is unsaid | SETTLED | Entries L5R2S-5a and L5R2S-5b (L5-2.4 (b)): taken on theta (PR-2.1), at the larger of the standard errors at b and 2b (PR-3.1) |
| L5R2S-6 | MAJOR | U3's bound is read at the Holm level, and the size displayed beside it is measured at 0.05, where the distortion is several times smaller | LIMIT | Entry L5R2S-7+6 (L5-1.5 (c)): the limit stated, the calibration's rate at alpha / k recorded beside, deciding nothing |
| L5R2S-7 | MINOR | With two baselines, the order of combining p-values over baselines and over confirmation sets changes the outcome | SETTLED | Entry L5R2S-7+6 (L5-1.5 (c)): one p-value per set, the larger of its two baselines' (L5-8.1, L5-8.2) |
| L5R2S-8 | MINOR | Dates are drawn once for all tickers, and nothing says what a ticker with no row at a drawn date gets | SETTLED | Entry L5R2S-8 (L5-1.9): its row is left out of that repetition, as in PR-3.1 |
| L5R2S-9 | MINOR | On return targets E3's presence can never be REFUTED, unstated | LIMIT | Entry L5R2S-2+9, its last sentence (L5-9.3 (a)) |
| L5R2S-10 | MINOR | The step floor does not say whether level 0 counts, nor what a cell that detects under one sign of two gives | SETTLED | Entry L5R2S-10 (L5-4.8): read over the levels above 0; such a cell is censored (PR-3.6) |
| L5R2S-11 | MINOR | The MLP readout is to match K1's parameter count exactly, which need not be possible, and its other settings are named nowhere | CORRECTION | Entry L5R2S-11 (L5-6.1 (c)): the nearest count, the pinned defaults, the cap of 500 epochs (L5R2C-4); marked proposed |
| L5R2S-12 | NIT | L5-7.9 (e) drops the condition "and the share is not SUPPORTED" that L5-9.4 (b) has | CORRECTION | Entry L5R2S-12 (L5-7.9 (e)) |
| L5R2S-13 | MINOR | The judgment on K1's precision is printed nowhere, and its strongest ground is missing | SETTLED | Entry NPV5-1 (L5-0.6 (4)), one sentence with L5R2F-3 (section 4) |

### Lane L5R2F: fidelity

Source: `validation/l5-prereg-r2/lane-L5R2F_findings.txt`; its row for each of round 1's 66, `lane-L5R2F_FINDINGS_R1_CHECK.txt` there.

| Id | Severity | Defect | Disposition | What changed, and where |
| --- | --- | --- | --- | --- |
| L5R2F-1 | MAJOR | Sixteen rulings of 2026-12-13 chose a text "as printed" in draft v0.1, and that print was in no commit and not in the push's file list | CORRECTION | Entry L5R2F-1 (the header); v0.1 and lane L5Q's 24 draft fixes archived in `validation/l5-prereg-rulings/print/` |
| L5R2F-2 | MINOR | L5-0.3 (c) says that the settlements the file cites are archived; most were not, and round 1's paths had no installed name | CORRECTION | Entries L5R2F-2a and L5R2F-2b (L5-0.3 (c)): the five archived are named, the paths of both rounds mapped, the rest said to stay in the worktree |
| L5R2F-3 | MINOR | Ruling L5D-Q12's text hands the review round a judgment, and nothing in the file says it was made | SETTLED | Entry NPV5-1, with L5R2S-13 (section 4) |
| L5R2F-4 | MINOR | Two sentences that begin "This draft" would be false of the pushed file, and the list of push-state edits missed both | CORRECTION | Push-state edits L5R2F-4a (L5-0.7 (1)) and L5R2F-4b (Part 2's lead) |
| L5R2F-5 | MINOR | One push-state edit had the pinned bytes state their own pull request and push date as done | CORRECTION | Push-state edit L5R2F-5, in place of PD18 (L5-0.7 (5)): the log's first row records the number and the merge time |
| L5R2F-6 | MINOR | One row of the file list stood for several sets of fixes that replay only one after the other | CORRECTION | The file list: each set under its own name, in order. No text |
| L5R2F-7 | NIT | Triage 2's list of the marked changes in "as printed" texts is incomplete | LIMIT | No text. Round 1's record has the full list, in its section 5 |

---

## 8. Round 1's three incomplete findings, closed

- **T-7** (the texts of rulings archived nowhere): by L5R2F-1. The thirteen JSON files of the later rulings, and the unchecked file of
  L5V-Q18, go to `validation/l5-values-rulings/ruled-texts/`, and the print of the sixteen earlier ones to `validation/l5-prereg-rulings/print/`.
- **B-2** (rules that read scratch files): by L5R2F-2. What the file's rules read is archived, and what is not archived is said not to be.
- **B-9** (statements true of the draft only): by L5R2F-4, L5R2F-5 and the merged push-state edits.

---

## 9. The limits the second look stated

Four findings closed as LIMIT: L5R2S-4 (a calibration's failure at h 42 and 63 is no evidence by itself against its route), L5R2S-6
(the size displayed beside a U3 verdict understates the distortion at the Holm levels), L5R2S-9 (E3's presence on a return target is
never REFUTED) and L5R2F-7, which concerns the record only. The first two could be removed only by a new version of the Phase-1
file: PR-3.8 asks a two-sided band of that calibration, and ruling L5D-Q8 kept PR-3.1's bootstrap with its measured size.

On E3's presence after the ruling: chance no longer supports it through the number of its tests, as far as the bootstrap's own level holds; at the long horizons that level is loose far in the tail (L5-1.5 (c)), so Holm holds there only approximately. The family costs power: a real but modest change on one dataset may read INCONCLUSIVE.

---

## 10. For the Overtoad to see beside the push

None of these is a question.

- **The settlement of L5R-Q4** reads the text of his ruling L5R-Q1 and was made without him (section 3). It takes the "or" of the
  plan's row as it stands.
- **L5R-Q1's question** did not tell him that the supported branch is a union of unadjusted tests. L5R-Q6 did (section 5).
- **L5R2S-4 and L5R2S-6** are limits only because this file may not change a Phase-1 rule (section 9). Under the first, a
  route this file chose will often be left for its fallback at h 42 and 63 though its level is exact, each time as a logged deviation.
- **Sixteen of his rulings of 2026-12-13** could not have been checked from the repository before this push (L5R2F-1).

---

## 11. Where the sources differ

- **L5R2S-2**: the lane says that ruling L5R-Q1 "removed the only guard the supported branch had against chance"; lane L5R2C found that
  the union was unadjusted in v0.1 to v0.4 too (L5R2C-6). The file follows the check.
- **The simulated rates**: the two lanes' ranges differ in width. The file prints ranges that hold both.
- **The 20 findings by class**: the lanes' own classes give QUESTION 2, LIMIT 5, SETTLED 6 and CORRECTION 7. Section 1 counts them as the
  check left them.
- **The checksums of `l5/`**: the file list describes `l5/SHA256SUMS` as covering every other file there. It leaves out
  `l5/preregistration_log.md`, whose first row records the sha256 of `l5/SHA256SUMS` (L5-0.3 (c)): neither could hold the other's.

---

## 12. Not verified

- The real dependence and standard errors of E3's contrasts, and so how often chance would support it on the study's data.
- Whether the old lower end of T2.1's ridge grid, or the MLP readout's cap, would bind.
- The simulations use normal contrasts or t(5) returns, never L5 data. Lane L5R2C's check of the bootstrap's tail used 400 series and is
  rough. The fallback routes' own pass rates were not simulated.
- Some counts of round 1 that lane L5R2F read from triage 1's output and did not recompute; its file marks each.
- CodeQL, the secret scanner's commit scan and the pull request's pre-commit run: they need a commit. In directory mode the scanner
  reports one line of `l5/values.json`, the artifact round 1 recorded (B-11).
- This record was built from the second look's files. It re-derived no finding and ran no simulation again.

---

## 13. Files

| Installed path, under `reports/2026-12-03_lmu-skill-reevaluation/` | sha256 |
| --- | --- |
| `l5/preregistration.md` | `403fa815d67affb9e38749e834ba893d07551281f7636b8dd5cd490132446a97` |
| `l5/VALUES_SPEC.txt` | `8f02c36aba348ee62f99f9d69f4fe1040f9f02699ecc11a8fb0fc07251d348d6` |
| `l5/SHA256SUMS` | `3747ad5c2d39fdd76ea401b33c39cacb5b252f25cce4f6a891e0d7f4e6717d45` |
| `validation/frozen/l5_prereg_v0_5.md` | `2c3967668dec557a048324149218e7e649ff2c2c0477adf0c83a3f1e28812b1c` |
| `validation/frozen/l5_values_spec_v0_5.txt` | `67ce1b65ca6748310d6df5cf3de78a2969a1cb7ee3123d84ab024424a9637f05` |
| `validation/l5-prereg-r2/lane-L5R2C_2026-12-30_l5r2c_sims.py` | `ace2fc1b599eb8c5e407b8d12195185471ea2afef140e3c8ebd254be2fe04482` |
| `validation/l5-prereg-r2/lane-L5R2C_DISPOSITIONS_R2.txt` | `a509be1c36d0ade57e71162c2648eaaa41b04b6b92a5e1406d1dee5dbcacc818` |
| `validation/l5-prereg-r2/lane-L5R2C_SETTLEMENT_L5R-Q4.txt` | `c136f1ef111a4bb78b0ba5da1487f549ab6a7b69f3bce621d73e86e90474c1d8` |
| `validation/l5-prereg-r2/lane-L5R2C_SETTLEMENT_L5R-Q5.txt` | `9a46faecebb63b5eb9f78bfe892aecb1a1c2a8669884916c049f39982276a5a8` |
| `validation/l5-prereg-r2/lane-L5R2C_findings.txt` | `7fee69b13817b94e6c43997121b7264c93ec86af78c1647244d12316139869bd` |
| `validation/l5-prereg-r2/lane-L5R2C_sims.out` | `a3e66961bf1ba05a5167d4e21a6ded5296420ec5466cb85403610b07b33f2971` |
| `validation/l5-prereg-r2/lane-L5R2F_FINDINGS_R1_CHECK.txt` | `45147443aeb7b89b2af8961d69832cb8fa136d071a41dda48a31758cd8e0aec6` |
| `validation/l5-prereg-r2/lane-L5R2F_findings.txt` | `1ec76bfce7670cc66320f6a34a1a0bdcd63bc586dca5129efdbdcc9c6fae16c9` |
| `validation/l5-prereg-r2/lane-L5R2F_fixes_draft.json` | `4999520a9d722ff359f24790fb54755a922671dba195da2a77b5f56dd8d8e871` |
| `validation/l5-prereg-r2/lane-L5R2F_fixes_push_state.json` | `ddaa75bbd674840a91e2b56b95000164ee3195375b9b8dee237edc896f13dd97` |
| `validation/l5-prereg-r2/lane-L5R2F_fixes_values_spec.json` | `37517e5f3dc66819f61f5a7bb8ace1921282415f10551d2defa5c3eb0985b570` |
| `validation/l5-prereg-r2/lane-L5R2S_2026-12-30_l5r2s_sims.py` | `6354e40217bf74400e7d9629990d9eb1c29bac380eaa06ae8e0e63c45573399f` |
| `validation/l5-prereg-r2/lane-L5R2S_2026-12-30_l5r2s_sims2.py` | `befb9568d96c393d3fab5571c3d3899ed35c7a511eb5fd99fe7109396abd3b6e` |
| `validation/l5-prereg-r2/lane-L5R2S_2026-12-30_l5r2s_sims3.py` | `c7625dc19ce04edd18a4320d615d076f6c268d94e40a6cb9dece6104a77e848c` |
| `validation/l5-prereg-r2/lane-L5R2S_candidate_fixes_L5R-Q4_A_draft.json` | `4f63de7676ca8f4804d12aae21400e43559baa39c76f14c63520aa22d6e67c37` |
| `validation/l5-prereg-r2/lane-L5R2S_candidate_fixes_L5R-Q4_B_draft.json` | `f92ea1ad11169fe2d62877c7a516b3e99d4558bb0426a3741be4e00ddb05e3b9` |
| `validation/l5-prereg-r2/lane-L5R2S_candidate_fixes_L5R-Q5_A_draft.json` | `2ebd0251afab9995d7099cdd984a5a9915ac91dcc38f4bc3a027580a96cef772` |
| `validation/l5-prereg-r2/lane-L5R2S_candidate_fixes_L5R-Q5_B_draft.json` | `ac87fe0841689c5b6fd1896b6dbd9d2e3f5a5482382676cfb11ae0c331b543c3` |
| `validation/l5-prereg-r2/lane-L5R2S_findings.txt` | `5642194b8ed49e8f9ca3fa3778d70260003bfe2e636af2017c9171260410b04d` |
| `validation/l5-prereg-r2/lane-L5R2S_fixes_draft.json` | `901ed976aca38c7e2289320a02762614e10bb2e0ef2a85dfc0b18d29fb719c09` |
| `validation/l5-prereg-r2/lane-L5R2S_fixes_values_spec.json` | `37517e5f3dc66819f61f5a7bb8ace1921282415f10551d2defa5c3eb0985b570` |
| `validation/l5-prereg-r2/lane-L5R2S_sim_ridge.out` | `870c10648bcdbf342e6f64c82ec15b10fb35510bfa8e851336f774e851fdab18` |
| `validation/l5-prereg-r2/lane-L5R2S_sims.out` | `fd78aa4556eac19cdf353a7c43dff487372f24349bb71f8f3bfb454b5102749c` |
| `validation/l5-prereg-r2/lane-L5R2S_sims2.out` | `c75c6d5af8155d2a8bd3d66a0dc70e25d4eb680969323a4519916425de08771e` |
| `validation/l5-prereg-r2/lane-L5R2S_sims3.out` | `aa20657760f447048b20fc87c13c36ac7cc23aba22f9731a4e7eee5e7d136556` |
| `validation/l5-prereg-r2/merged_fixes_r2_draft.json` | `76cb524684eb3fc1141587e2de6c085f78834813a4fc1462826923a91d969987` |
| `validation/l5-prereg-r2/merged_fixes_r2_values_spec.json` | `37517e5f3dc66819f61f5a7bb8ace1921282415f10551d2defa5c3eb0985b570` |
| `validation/l5-prereg-r2-rulings/DIALOG_L5R2.txt` | `e6d5a163d7c03487d635cc9f18fc72820fa32cba3bdcae74fd79de3b6ff658ad` |
| `validation/l5-prereg-r2-rulings/QUESTIONS_L5R2.txt` | `b3180fbb6375db2802e122eb3215737045d20a4aca19504e5661c649a86215f0` |
| `validation/l5-prereg-rulings/print/draft_fixes.json` | `9a8468f3c80da26ea7441a8efe547a583220e2bfe8df2a619ee89c08601a0622` |
| `validation/l5-prereg-rulings/print/l5_preregistration_DRAFT_v0_1.md` | `0c130b250e01c850ca1baded6ff40347b95874a484f19cc46b298f4913a6a262` |
| `validation/l5_prereg_round1_record.md` | `55ff155001885cde2a10ed74c08a17771e9d99f9045528109e3c12c09608fa84` |

**Made when the push was assembled**, each under the `SHA256SUMS` of its directory: `validation/l5-prereg-r2/DECISIONS.txt`, and
`merged_push_state_draft.json` and `merged_push_state_values_spec.json` there, as filled; in `validation/l5-prereg-r2-rulings/`,
`ANSWERS.txt`, `REPLAY_BASE.txt` and the candidate ruled, `candidate_fixes_L5R-Q6_A_draft.json`, with `consequential_L5R-Q6_A_draft.json` and `consequential_L5R-Q6_A_values_spec.json`.

**Kept in the worktree only** (`tmp/reeval-l5-prereg-r2/`): the lanes' logs, reports, diffs and checking scripts, and lane L5R2S's
`2026-12-30_l5r2s_sim_ridge.py`, whose output is installed; lane L5R2C's other two candidates, its proofs and
its file list (`check/MANIFEST_FINAL.txt`); and this record's sources (`record/`).
