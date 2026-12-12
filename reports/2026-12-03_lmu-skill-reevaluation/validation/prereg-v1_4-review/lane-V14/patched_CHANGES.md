# Pre-registration v1.4 DRAFT -- every change from v1.3

Written 2026-12-12 by the v1.4 drafter, lane D4 (brief `tmp/reeval/briefs/PREREG_V1_4_DRAFT.md`). v1.3 is
`reports/2026-12-03_lmu-skill-reevaluation/preregistration_phase1.md`, sha256 `05304d7e9b6e471806c21810c4016af0f034219266483d5d8620d4faf69c859b` (frozen copy:
`tmp/reeval/v1_4/frozen/prereg_v1_3.md`). The draft is `tmp/reeval/v1_4/preregistration_phase1_v1_4_DRAFT.md`; its
exact byte diff from v1.3 is `tmp/reeval/v1_4/v1_3_to_v1_4_DRAFT.diff`.

**How the draft was made, and what proves it.** `tmp/reeval/v1_4/build_draft.py` holds every change below as data (old
text, new text, ruling, post hoc label, notes), requires each old text to occur exactly once, applies them in order,
then undoes them in reverse order and requires the result to equal v1.3 byte for byte: no byte outside the listed
spans moved, so v1.3's British spellings outside them are untouched (`build_report.json`: `inversion_gives_v1_3`).
It derives each ruling's words from the frozen `RULINGS_NEEDED.txt` itself (sha256 `ddd307fd75fee6df...`: R1's,
R2's and R4's candidate B, R3's, A1's and A2's candidate A), applies only the adaptations and reconciliations listed
below, and requires each in the draft, attributed, and absent from v1.3 (`fidelity_self_check`: 6 rulings, 8 fragments,
all found). It checks that the log's rows of 2026-12-11T22:32:51Z name those candidates (`choice_check`), that A3 to
A5's items carry no text, and that every number of every old span survives in its new span (`numbers_check`). The
plan's changes are applied to the frozen plan v0.9 the same way (`plan_v0_10.md`).
The American-spelling check on `new_text.txt` (`spelling_check.txt`, with a control that finds four British forms) reports hits: 0 {'convert': 0, 'keep': 0, 'undecided': 0} (gated; the files that quote v1.3's British text are listed there, not gated).

**Rulings carried** (verbatim in `reports/2026-12-03_lmu-skill-reevaluation/preregistration_phase1_log.md`, the three rows of 2026-12-11T22:32:51Z; the words
from `reports/2026-12-03_lmu-skill-reevaluation/validation/prereg-v1_4-rulings/RULINGS_NEEDED.txt`): R1 and R2 ("Both B (as delivered)"), R3 and R4 ("R3 A, R4 B") and A1 to A5
("Adopt all recommended (Recommended)"; its option text: "the texts for A1 and A2 go into pre-registration v1.4", the
session-7 handoff's Done table). All post hoc (PR-0.5): asked after line L1's part-5 counts were read. These R1 to R4
are neither v1.2's rulings R1 to R12 nor the adjacent R1 to R5 arc's items (COMMON_RULES_S8.md); each is cited with
its time. Nothing else that changes a rule is in v1.4: the header's bookkeeping (C01 to C03) is what the brief asks for.

**Documents cited below by role** (each role names one file):

- "the log": `reports/2026-12-03_lmu-skill-reevaluation/preregistration_phase1_log.md`; "RULINGS_NEEDED.txt": `reports/2026-12-03_lmu-skill-reevaluation/validation/prereg-v1_4-rulings/RULINGS_NEEDED.txt`; "the part-5 texts":
  `reports/2026-12-03_lmu-skill-reevaluation/validation/prereg-v1_4-rulings/proposed_prereg_note_part5.txt` (p5-a to p5-l and part 5's post hoc corrections);
- "the plan": `notes/JUNIPER_2026-12-03_JUNIPER-RECURRENCE_LMU-SKILL-STUDY-REEVALUATION-PLAN.md` (v0.9, sha256 `c96f244e8146a53c...`; its changes: `tmp/reeval/v1_4/plan_v0_10.md`);
- "the L1 note": `notes/JUNIPER_2026-12-03_JUNIPER-RECURRENCE_LMU-AND-EQUITIES-FORECASTING-LITERATURE-REVIEW.md` (v0.12);
- "protocol.md" (section 1, the kinds and classes) and "protocol_part5.md" (P5-1 to P5-8): `reports/2026-12-03_lmu-skill-reevaluation/l1/protocol.md`,
  `reports/2026-12-03_lmu-skill-reevaluation/l1/protocol_part5.md`;
- "lanes F5 and C5": `reports/2026-12-03_lmu-skill-reevaluation/validation/l1-review-p5/lane-F5/findings.txt` and `.../lane-C5/findings.txt`;
- "lane V13" (V13-n): `reports/2026-12-03_lmu-skill-reevaluation/validation/prereg-v1_3-review/lane-V13/findings.txt`;
- "the handoff": `prompts/thread-handoff_automated-prompts/HANDOFF_2026-12-11_lmu-reeval-s7-prereg-v1-3-and-l1p5-landed-rulings-logged-prereg-v1-4-and-catalog-reedit-next.md`.

## Changes by section and ruling

| Section | Changes | Count | What |
| --- | --- | --- | --- |
| Header | C01, C02, C03 | 3 | version bookkeeping (brief item 4) |
| PR-0.7 | none | 0 | unchanged: no ruling departs from the plan v0.9 (brief item 3; the departures table below) |
| PR-2.2 | C04, C05 | 2 | R1 (the kinds), R4 (class 0) |
| PR-2.3 | C06 | 1 | R3 |
| PR-5.1 | C07 | 1 | A2 |
| PR-5.2 | C08 | 1 | R2 |
| PR-5.6 | C09 | 1 | A1 (joined to S10) |
| Part 9 | none | 0 | unchanged (brief item 5: C3-16 and T1.1's item stay true) |
| All | C01 to C09 | 9 | R1 to R4, A1 and A2 each carried once; A3 to A5 none (no text: below); bookkeeping 3 |

By ruling: R1 C04; R2 C08; R3 C06; R4 C05; A1 C09; A2 C07; A3, A4 and A5 none; bookkeeping C01 to C03.

## The change table

| Id | Section | Old text (v1.3) | New text (v1.4 draft) | Ruling | Post hoc | Adaptation, reconciliation or DERIVED notes |
| --- | --- | --- | --- | --- | --- | --- |
| C01 | Header: version line | **Version**: v1.3 -- the Phase-1 pre-registration of record: v1.2 (v1.1 (v1.0, after review round 1 (three lanes) and a second look (two lanes), pushed 2026-12-03, amended by the Overtoad's rulings of 2026-12-04T01:35:00Z, 07:21:04Z and 2026-12-05T10:01:10Z and checked by a one-lane fidelity review, pushed 2026-12-07) amended by the Overtoad's rulings of 2026-12-08T04:30:09Z (R1 to R12, and PR-5.6's stopping rule scoped) and checked by a one-lane fidelity review, pushed 2026-12-10) amended by the Overtoad's rulings of 2026-12-10T22:53:54Z (items Q1 to Q6 and S1 to S10 of the candidate texts ruled on, and line L1's next step), verbatim in the log (Part 10), and checked by a one-lane fidelity review; it binds from its push (PR-0.3, PR-0.5). | **Version**: v1.4 -- the Phase-1 pre-registration of record: v1.3 (v1.2 (v1.1 (v1.0, after review round 1 (three lanes) and a second look (two lanes), pushed 2026-12-03, amended by the Overtoad's rulings of 2026-12-04T01:35:00Z, 07:21:04Z and 2026-12-05T10:01:10Z and checked by a one-lane fidelity review, pushed 2026-12-07) amended by the Overtoad's rulings of 2026-12-08T04:30:09Z (R1 to R12, and PR-5.6's stopping rule scoped) and checked by a one-lane fidelity review, pushed 2026-12-10) amended by the Overtoad's rulings of 2026-12-10T22:53:54Z (items Q1 to Q6 and S1 to S10 of the candidate texts ruled on, and line L1's next step) and checked by a one-lane fidelity review, pushed 2026-12-11) amended by the Overtoad's rulings of 2026-12-11T22:32:51Z (items R1 to R4 and A1 to A5 of the candidate texts ruled on), verbatim in the log (Part 10), and checked by a one-lane fidelity review; it binds from its push (PR-0.3, PR-0.5). | Brief item 4 (the version line); PR-0.5 (a change after the push is a new version) | no (records the version) | v1.3's own description is nested as v1.3 nested v1.2's (pushed 2026-12-11: the log's "2026-12-11 (push)" row; juniper-ml#2934, merged 2026-12-11T13:32:13Z). "items R1 to R4 and A1 to A5 of the candidate texts ruled on" follows v1.3's "items Q1 to Q6 and S1 to S10 of the candidate texts ruled on"; the time stamp and C03's clause tell these R1 to R4 from v1.2's R1 to R12 named in the same line. The rest of the line (PR-1.3 ratified; each post hoc change labeled where made) stays true and is unchanged. |
| C02 | Header: sha256 line | in the plan's v0.9 and in the arc's running log (`tmp/reeval/RUNNING_LOG.md`). v1.0's sha256 was `8f1612320afbaa089b0b53ef1fe1ab3e5683ddc86a1236b2d9f50483c57e44ba`, v1.1's `705b5d9e6f39e8851c62e477bc611dd331ff22108c1301ffb6090b83b13bcf2d`, and v1.2's `0058f7707d827d9c2897017e100d0f00a71f18707eb19877bc15fc1926800fb7`. | in the plan's v0.10 and in the arc's running log (`tmp/reeval/RUNNING_LOG.md`). v1.0's sha256 was `8f1612320afbaa089b0b53ef1fe1ab3e5683ddc86a1236b2d9f50483c57e44ba`, v1.1's `705b5d9e6f39e8851c62e477bc611dd331ff22108c1301ffb6090b83b13bcf2d`, v1.2's `0058f7707d827d9c2897017e100d0f00a71f18707eb19877bc15fc1926800fb7`, and v1.3's `05304d7e9b6e471806c21810c4016af0f034219266483d5d8620d4faf69c859b`. | Brief item 4 (v1.4's own sha256 cannot appear in its bytes: where it is recorded, with the plan's v0.10; v1.3's beside v1.2's, v1.1's and v1.0's) | no | "recorded outside them as v1.0's was", the sidecar and "this version's row of the log" kept: still true. |
| C03 | Header: owner rulings | The rulings of 2026-12-04, 2026-12-05, 2026-12-08 and 2026-12-10 that this version carries are verbatim in the log, `preregistration_phase1_log.md` (Part 10), and the candidate texts ruled on at 2026-12-08T04:30:09Z and 2026-12-10T22:53:54Z, whose words it carries, in `reports/2026-12-03_lmu-skill-reevaluation/validation/prereg-v1_2-rulings/RULINGS_NEEDED.txt` and in `reports/2026-12-03_lmu-skill-reevaluation/validation/prereg-v1_3-rulings/RULINGS_NEEDED.txt` (its items Q1 to Q6 and S1 to S10, labels distinct from the plan's Part 13 questions and from PR-5.2's grades S1 to S5), with part 4's texts for S1 to S10 beside it in `proposed_prereg_note_part4.txt`. | The rulings of 2026-12-04, 2026-12-05, 2026-12-08, 2026-12-10 and 2026-12-11 that this version carries are verbatim in the log, `preregistration_phase1_log.md` (Part 10), and the candidate texts ruled on at 2026-12-08T04:30:09Z, 2026-12-10T22:53:54Z and 2026-12-11T22:32:51Z, whose words it carries, in `reports/2026-12-03_lmu-skill-reevaluation/validation/prereg-v1_2-rulings/RULINGS_NEEDED.txt`, in `reports/2026-12-03_lmu-skill-reevaluation/validation/prereg-v1_3-rulings/RULINGS_NEEDED.txt` (its items Q1 to Q6 and S1 to S10, labels distinct from the plan's Part 13 questions and from PR-5.2's grades S1 to S5), with part 4's texts for S1 to S10 beside it in `proposed_prereg_note_part4.txt`, and in `reports/2026-12-03_lmu-skill-reevaluation/validation/prereg-v1_4-rulings/RULINGS_NEEDED.txt` (its items R1 to R4 and A1 to A5, labels distinct from the rulings R1 to R12 of 2026-12-08T04:30:09Z). | Brief item 4 (the owner-rulings line, 2026-12-11 added); names where R1 to R4's and A1 and A2's words come from | no | DERIVED (for the fidelity review): the clause "labels distinct from the rulings R1 to R12 of 2026-12-08T04:30:09Z", in v1.3's style (its clause telling Q1 to Q6 and S1 to S10 apart from the plan's Part 13 and PR-5.2's grades). PR-2.2 now holds both "(ruling R4 of 2026-12-08T04:30:09Z, ...)" (the nearest-horizon tie-break) and "(...; ruling R4 of 2026-12-11T22:32:51Z, ...)" (class 0), and PR-5.2 both "ruling R2 of 2026-12-08T04:30:09Z" and "ruling R2 of 2026-12-11T22:32:51Z": the time stamp separates each pair, as COMMON_RULES_S8.md asks ("Cite each with its time"). proposed_prereg_note_part5.txt is not named here: v1.4 carries none of its words (A1's text is RULINGS_NEEDED.txt's candidate A, ending "both times recorded and the outside count labeled an approximation", where p5-a's ends "with both times recorded"), and the A5 readings it records carry no text. |
| C04 | PR-2.2, the signal kinds (R1) | another on a date; market-wide, predictors of the market's or an index's return; a specification enters every kind | another on a date; market-wide, predictors of the market's or an index's return; a ticker's own past predicting its return is own-ticker whatever the instrument (a stock, an index, a fund), and an index's own past is market-wide as well (ruling R1 of 2026-12-11T22:32:51Z, post hoc: PR-0.5); a specification enters every kind | R1 of 2026-12-11T22:32:51Z ("Both B (as delivered)"): candidate B's Text | yes (post hoc: PR-0.5) | ADAPTATION: the locator prefix of the Text (where to place it, not words to carry) dropped ("PR-2.2: "); the Text's final period becomes the attribution; joined into the kinds' parenthesis as a semicolon-separated clause right after the market-wide definition (where v1.3 defines the kinds: brief item 1), before v1.3's "a specification enters every kind its predictors belong to", of which R1's "as well" is an instance; first letter kept lower case (mid-list). Line 426 is rewrapped into three lines; v1.3's words in it are unchanged and it holds no British form. No reconciliation: v1.3's own-ticker definition already says "a ticker's own past predicting its return" (not "a stock's"), the words candidate B reads ("PR-2.2's 'a ticker's own past'"), and its market-wide definition ("predictors of the market's or an index's return") holds an index's own past. protocol.md section 1's narrower "a stock's own past" yields to the pre-registration by its own clause ("where it seems to differ, the pre-registration governs"). Each kind's floor (T1.2's single-ticker in-span arm for own-ticker) is unchanged (AMBIGUITY 2). |
| C05 | PR-2.2, setting distance (R4, after Q6's sentence) | later data is graded by S3 as well (ruling Q6 of 2026-12-10T22:53:54Z, post hoc: PR-0.5). | later data is graded by S3 as well (ruling Q6 of 2026-12-10T22:53:54Z, post hoc: PR-0.5). Class 0's stocks are a large-capitalization index's full membership over time or the broad universe's large-capitalization segment; a chosen subset of them is individual stocks of any universe (class 2; ruling R4 of 2026-12-11T22:32:51Z, post hoc: PR-0.5). | R4 of 2026-12-11T22:32:51Z ("R3 A, R4 B"): candidate B's Text | yes (post hoc: PR-0.5) | RECONCILIATION: the Text's "class 0 is" becomes "Class 0's stocks are": read literally, "class 0 is a large-capitalization index's full membership over time or the broad universe's large-capitalization segment" would be a second definition of class 0 beside v1.3's "class 0, individual US large-capitalisation stocks at a horizon within a factor 2 of h, sample overlapping 2005 to 2026", dropping its US, horizon and sample conditions; saying which stocks are class 0's makes both hold (class 0's stocks are US large caps by v1.3's words, and of those only the two sets R4 names; the horizon and sample conditions stand). ADAPTATIONS: the locator prefix of the Text (where to place it, not words to carry) dropped ("PR-2.2: "); the Text's "(class 2)" and the attribution share one parenthesis, "(class 2; ruling R4 of 2026-12-11T22:32:51Z, post hoc: PR-0.5)", as v1.3 joined "(fitted or population: PR-2.3; ruling Q3 of ...)"; placed after Q6's sentence ("where its Q6 sentence on a chosen subset sits": brief item 1), which gives "the broad universe" its referent (Q6: class 1's "all US stocks" is "the broad universe itself"), on its own lines (the class list's lines, which hold v1.3's British "capitalisation", are not touched). No conflict with Q6's sentence, whose "a chosen subset is individual stocks of any universe (class 2)" R4 extends to class 0, or with Q1's "class 0 or 1 holds only for a cross-section shown to be individual stocks of that class's universe" (class 0's universe is now R4's two sets). NOT CARRIED: "like entries coded alike" (the log row's words, the item's "Either way, code like entries alike"): candidate B's Text does not carry it (brief item 1); a rule reaches every entry it describes, and the coding of like entries is the catalog re-edit's (handoff item 1 (b)). |
| C06 | PR-2.3, a directional hit rate (R3) | times SESOI_U2,1; | times SESOI_U2,1. Where the source shows neither the training data's mean sign nor its majority class, no constant forecast's hit rate is p0 and the hit rate is not mapped (ruling R3 of 2026-12-11T22:32:51Z, post hoc: PR-0.5); | R3 of 2026-12-11T22:32:51Z ("R3 A, R4 B"): candidate A's Text | yes (post hoc: PR-0.5) | ADAPTATION: the locator prefix of the Text (where to place it, not words to carry) dropped ("PR-2.3 (Q2): "); first letter capitalized; a new sentence at the end of the hit-rate item, beside Q2's text (brief item 1): v1.3's "; otherwise it is not mapped: on the study's drifting target ... forty times SESOI_U2,1" ends with a period and the item's ";" moves to the end of the new sentence. Placed after the item's example, not after Q2's attribution: there, v1.3's next words "otherwise it is not mapped" would follow R3's "where ... the hit rate is not mapped" and read as its "otherwise", where they answer the item's "only if". The Text's own words ("no constant forecast's hit rate is p0") keep it to Q2's p0 route, the locator's "(Q2)" (AMBIGUITY 1: a hit rate on a target the source demeaned needs no p0). No reconciliation: v1.3's Q2 text makes p0 the hit rate of "the constant a no-skill model fitted to the training data forecasts" and ends "otherwise it is not mapped" (the item's own reason); R3 says what follows when the source shows neither the training sign nor the majority class. |
| C07 | PR-5.1, eligibility (A2, after S1) | out-of-sample evaluation (ruling S1 of 2026-12-10T22:53:54Z, post hoc: PR-0.5). - **PR-5.2 RQ9's screen.** | out-of-sample evaluation (ruling S1 of 2026-12-10T22:53:54Z, post hoc: PR-0.5). A rule whose parameters the source does not state is not shown fixed before the evaluation data (ruling A2 of 2026-12-11T22:32:51Z, post hoc: PR-0.5). - **PR-5.2 RQ9's screen.** | A2 of 2026-12-11T22:32:51Z ("Adopt all recommended"): candidate A's text | yes (post hoc: PR-0.5) | ADAPTATION: the locator prefix of the Text (where to place it, not words to carry) dropped ("PR-5.1 (S1): "); first letter capitalized; placed after ruling S1's sentence, which it reads (the locator's "(S1)"; v1.3 carries S1 in PR-5.1: brief item 2), on its own lines. No conflict: S1 makes "a rule fixed before the evaluation data, with no parameter estimated or chosen on them" an out-of-sample evaluation; A2 says when that fixing is not shown. "S1" here is ruling S1 of 2026-12-10T22:53:54Z, not PR-5.2's grade S1. |
| C08 | PR-5.2, S2 (R2, after Q5) | (ruling Q5 of 2026-12-10T22:53:54Z, post hoc: PR-0.5). | (ruling Q5 of 2026-12-10T22:53:54Z, post hoc: PR-0.5). The membership of the cross-section a predictor is computed from is not an estimate the input depends on, however chosen (ruling R2 of 2026-12-11T22:32:51Z, post hoc: PR-0.5). | R2 of 2026-12-11T22:32:51Z ("Both B (as delivered)"): candidate B's Text | yes (post hoc: PR-0.5) | ADAPTATION: the locator prefix of the Text (where to place it, not words to carry) dropped ("PR-5.2, S2: "); first letter capitalized; the Text's "is not an estimate under R7 (ii)" becomes "is not an estimate the input depends on", as v1.3 adapted Q5's "under (ii)" (its C11): v1.3's R7 sentence numbers no conditions (protocol_part4.md P4-4 does: (ii), any estimate the input depends on), and "R7" bare would read as R7 of 2026-12-11 or of 2026-12-08; "the input" is the predictor, as S2 calls what it grades, and the words mirror Q5's "an estimate the input depends on". Placed beside Q5's text (brief item 1). RECONCILIATION: ", however chosen" added. Q5 makes "a filter, screen or normalization estimated over the sample" an estimate the input depends on, and protocol_part5.md P5-1 reads that screen as including "a universe screen on a sample-wide statistic" (RULINGS_NEEDED.txt R2's A: the reason it graded Babiak et al. and Almeida et al. UNCLEAR); a membership chosen by such a screen would then be an estimate by Q5 and not one by R2. Candidate B's own reason decides the overlap ("a predictor's cross-section membership is graded nowhere (S3 grades the evaluated universe, an index here)"), so the two words make R2 the specific rule beside Q5's general one, as Q5's affine exception is; Q5 keeps every filter, screen or normalization of an input's values. |
| C09 | PR-5.6, complete within its stated keyword filters (A1, joined to S10) | logged at the time of its query (ruling S10 of 2026-12-10T22:53:54Z, post hoc: PR-0.5); | logged at the time of its query (ruling S10 of 2026-12-10T22:53:54Z, post hoc: PR-0.5), or by a metadata query before its round is called complete, both times recorded and the outside count labeled an approximation (ruling A1 of 2026-12-11T22:32:51Z, post hoc: PR-0.5); | A1 of 2026-12-11T22:32:51Z ("Adopt all recommended"): candidate A's text | yes (post hoc: PR-0.5) | ADAPTATION: the Text begins "PR-5.6 (S10): ... logged at the time of its query,": its ellipsis stands for v1.3's S10 sentence up to those words, which stay, with S10's attribution after them; A1's new words (from ", or by a metadata query") follow S10's attribution and end with A1's own; the sub-bullet's ";" stays at the end. Line 858 is rewrapped into two lines (no British form in it). No conflict with v1.3's "the citers outside the filter left unscreened": they stay unscreened, their count may now be taken by a later metadata query, both times recorded. |

## Adaptations (every one; each only what joining needs)

- **Locator prefixes dropped** (C04 to C08): each Text opens with where it goes ("PR-2.2: ", "PR-2.3 (Q2): ", "PR-5.1 (S1): ",
  "PR-5.2, S2: "); the prefix is placement, not words to carry. Placement keeps each locator's scope: R3 beside Q2's text, A2 after
  ruling S1's sentence, R2 beside Q5's.
- **First letters capitalized** where a text starts a sentence (R2, R3, A2); R1 joins a list mid-sentence and keeps its lower case.
  Final periods replaced by each placement's attribution, "(ruling Rn (or An) of 2026-12-11T22:32:51Z, post hoc: PR-0.5)", then the
  bullet's own punctuation.
- **R1 joined into the kinds' parenthesis** (C04) as a semicolon-separated clause after the market-wide definition.
- **R2's "under R7 (ii)"** (C08) becomes "the input depends on", as v1.3's C11 adapted Q5's "under (ii)" (v1.3's R7 sentence
  numbers no conditions; "R7" bare would be ambiguous between 2026-12-08's and 2026-12-11's labels).
- **R4's "(class 2)" shares the attribution's parenthesis** (C05), "(class 2; ruling R4 of ...)", as V13-2a joined Q3's pointer.
- **A1's ellipsis** (C09): v1.3's S10 sentence up to "logged at the time of its query" stays, with S10's attribution; A1's new
  words follow it.
- **R3's place** (C06): a new sentence after the hit-rate item's example (v1.3's "times SESOI_U2,1;" becomes "... ." and the
  item's ";" moves to the end), so that v1.3's "otherwise it is not mapped" keeps answering its "only if".
- **Placement for byte identity** (C05, C07, C08): R4, A2 and R2 on their own lines after the sentence they follow; C04 and C09
  rewrap one line each (lines 426 and 858 of v1.3), neither holding a British form.

## Reconciliations (each the smallest that makes both texts hold; for the fidelity review)

1. **R4 against v1.3's class 0** (C05): "class 0 is" becomes "Class 0's stocks are". Literally, R4's Text would define class 0
   a second time, without v1.3's "US", "at a horizon within a factor 2 of h" and "sample overlapping 2005 to 2026"; read as
   saying which stocks are class 0's, both hold. R4 against Q6's sentence: no conflict (R4 extends Q6's "a chosen subset is
   individual stocks of any universe (class 2)" to class 0, as RULINGS_NEEDED.txt says of candidate B: "it extends Q6 past its words").
2. **R2 against Q5** (C08): ", however chosen". Q5's "a filter, screen or normalization estimated over the sample is an
   estimate the input depends on", read with protocol_part5.md P5-1's "a universe screen on a sample-wide statistic", would
   make a cross-section chosen by such a screen an estimate, which R2 denies; candidate B's reason ("a predictor's
   cross-section membership is graded nowhere") decides the overlap for R2. Q5 keeps every filter, screen or normalization
   of an input's values. Without the two words, a membership chosen by a sample-wide screen would be graded both ways.
3. **R1 against v1.3's own-ticker definition**: none needed. v1.3 says "a ticker's own past predicting its return" (not "a
   stock's", the brief's conditional); R1's B reads exactly those words. Only protocol.md section 1 says "a stock's own past",
   and it yields to the pre-registration by its own precedence clause.

## DERIVED texts (no candidate text; for the fidelity review)

1. **C03's clause** "labels distinct from the rulings R1 to R12 of 2026-12-08T04:30:09Z" (header only), in v1.3's style (its C03 told Q1 to Q6 and S1 to S10 apart).

No rule text is DERIVED: A3 to A5 need none (next section).

## A3 to A5: no text (brief: "check each against v1.3's words ... Expect none")

- **A3** (F5-11; the item: "No text needed under A"). Not v1.3's words: v1.3 never defines when a horizon is stated; its S2
  sentence (PR-5.6) reaches only "A horizon the source never states". The reading that a single-step model applied recursively
  over a path of stated length states its horizon is protocol_part5.md P5-2's S2 ("A horizon is stated when the source states
  the forecast's step in time ..."; "FT-HORIZON keeps its meaning: a stated horizon outside every grid horizon's factor-4
  tolerance"), which the item cites and the ruling confirms. No later part needs v1.4 to state it: the source bears on E5 or
  PES under neither answer ("Neither bears"), so no PES cell, PR-5.4 row or rule of L5's depends on it; line L1's searching is
  closed (v1.3's PR-0.7 (22); the handoff's Goal); and the catalog keeps it as edited (round 2's eligible additions 279). So no
  text, and not "already v1.3's" (V13-3's lesson).
- **A4** (C5-2; the item: "No ruling is needed"). v1.3's PR-5.6 asks that every candidate "has been screened at title level"
  and, within keyword filters, "every one of them screened at title level"; its only keyword device is a forward set's logged
  query filter, the citers outside it "left unscreened"; nothing in v1.3 counts a title coded by a keyword rule without being
  read as screened. The item reads v1.3 so ("they are not screened at title level (v1.3 PR-5.6)"; C5-2 (b)), and the count in
  the limit is the limit statement's (protocol_part5.md P5-7; `prisma.json`, `coverage_limit_part5`: 2,599). So already v1.3's
  words, as the item and C5-2 read them (v1.3 does not define "screened": the reading rests on the word, flagged below). The
  item's last sentence (a keyword triage in a later part would be a rule change) needs no text: PR-0.5 already makes a rule
  change a new version, and no later part of line L1 is planned.
- **A5** ("confirm as fixed"; the chosen option's text names A1's and A2's texts only). Each reading against v1.3's words:
  p5-c (a cross-section whose members are not stated, coded by what the source states): v1.3's Q1 words ("class 0 or 1 holds
  only for a cross-section shown to be individual stocks of that class's universe"); p5-d (Q5's sample-wide filter: FAIL where
  shown on rows including the evaluation period, UNCLEAR where not shown, the affine exception): v1.3's Q5 and R7 words ("not
  shown is UNCLEAR"; "except an affine rescaling ..."), FAIL as S2 grades an input shown not available (protocol.md section 2);
  p5-f ("the next period" of data of unstated frequency) and p5-j (time steps of unstated unit): v1.3's S2 words (a horizon in
  time never stated); p5-h (an overnight return, H = 0 sessions, FT-HORIZON): v1.3's S4 words (an intraday horizon divided by the
  regular session length; a close-to-open span holds none of it); p5-i (a score that exactly rescales a mean rank correlation,
  left unmapped): v1.3's PR-2.3 ("closed-form identities only", the forms listed; "statistics without one of these forms ...:
  not mapped"); p5-b (Q6's broad universe: CRSP's universe with its share-code, exchange and data-availability filters; a size,
  price, liquidity, history, survival, news or coverage screen, a vendor's or fixed list, or an unstated rule a chosen subset):
  v1.3's Q6 words hold its core ("CRSP's universe"; "a chosen subset is individual stocks of any universe"), its finer list is
  protocol_part5.md P5-1's and the catalog's coding (step 1), which A5 confirms, and no later part needs it stated (L5's
  pre-registration reads the catalog's coding); p5-g (step 1 before the forks' decisions) and p5-l (the forks' readings in their
  SUMMARY.txt files): records of part 5's procedure, no rule; the two post hoc integration corrections: the triage reader's column
  (an implementation fix) and the kind labels outside PR-2.2's kinds (firm ratios on stocks to cross-sectional, other labels on
  index or portfolio targets to market-wide: v1.3's kind definitions; "own-index" to own-ticker and market-wide: R1's text,
  C04, which supersedes it, as A5 says). p5-a's and p5-b's own candidate texts (the part-5 texts) are not carried: A1's text is
  RULINGS_NEEDED.txt's, and A5 adopts no text. Expected none; none found.

## Part 9 (brief item 5)

Unchanged. Its carry item C3-16 ("which value an own-ticker median takes for an effect whose mapped R2 is that of the
cross-sectionally demeaned target, Wong et al.'s and Wolff and Echterling's among them ...; no cell's state moves through it")
stays true after R1 to R4: R1 adds index time-series effects to own-ticker cells (an index's own-past R2 is not a
cross-sectionally demeaned one, so C3-16's question neither widens nor narrows); R4 moves Kwiatkowski and Chudziak's median
rank IC from class 0 to class 2 (it stays in the class-2 pools of the own-ticker and cross-sectional cells at h 1 and 2, still
covered by "among them"); R2 and R3 touch no own-ticker value's reading; multiplying a value by the idiosyncratic share, a
positive factor, still moves no cell's state. Its T1.1 item (line L4) is untouched. No ruling asks Part 9 for an item.

## Ambiguities the rulings leave (for the fidelity review)

1. **R3's scope** (C06): "the hit rate is not mapped" read alone would also reach a hit rate on a target the source demeaned
   whose training sign is not shown, which v1.3's first route ("only if the source demeaned it") maps without p0. The Text's
   locator "(Q2)" and its own "no constant forecast's hit rate is p0" confine it to Q2's p0 route, and the item asks only about
   p0. The review may prefer an explicit scope (for example "Under ruling Q2, where ...").
2. **R1 and the kinds' floors** (C04): R1 feeds index time-series effects into the kind whose floor is T1.2's single-ticker
   in-span arm (candidate B's "Why not first"); v1.3's floor sentence is unchanged and the Overtoad chose B with that reason in
   front of him. Also: R1's "(a stock, an index, a fund)" lists no portfolio; the item's question names "an industry group's",
   and session 8 read "an index's (a portfolio's) return" as reached (COMMON_RULES_S8.md). "whatever the instrument" is read
   to cover a portfolio's own past; the review may want that stated.
3. **R2's reach** (C08): with "however chosen", a predictor's cross-section chosen by a sample-wide screen is not S2's matter;
   the evaluated universe stays S3's. Where a predictor's cross-section is itself the evaluated universe (a cross-sectional
   study), S3 grades its survivorship and R2 keeps it out of S2. The review may prefer R2 verbatim with the overlap left to Q5
   (then Q5's "screen" would grade a sample-wide membership screen UNCLEAR or FAIL, against candidate B's reason).
4. **R4's class 1 branch** (C05): v1.3's class 1 also names "developed-market large capitalisation stocks"; R4 places a chosen
   subset of US large caps in class 2 by its own words ("a chosen subset of them is individual stocks of any universe (class
   2)"), so that branch cannot take it; a chosen subset of non-US developed-market large caps is not addressed by any ruling.
5. **Labels** (C03): "ruling R1 ... R4 of 2026-12-11T22:32:51Z" beside "ruling R1 ... R12 of 2026-12-08T04:30:09Z" in PR-2.2 and PR-5.2 (R4 and R2
   twice each, R1 in both rules); the time stamp separates them, and C03's clause names the distinction. v1.3's bare
   "(rulings R1 and R5)" in PR-2.2 (2026-12-08's, after "ruling R9 of 2026-12-08T04:30:09Z") now shares PR-2.2 with
   "ruling R1 of 2026-12-11T22:32:51Z"; R5 has no namesake of 2026-12-11, so the pair still reads as 2026-12-08's (left as v1.3
   has it: a time stamp there would change a line no ruling touches).
6. **A4's "screened"**: v1.3 never defines title-level screening; "already v1.3's words" rests on the word's meaning (an
   assessment of the title), as the item and C5-2 read it.
7. **R2's departure judgment** (the departures table): if the review reads the plan's "look-ahead" or "survivorship" screen
   item as requiring a predictor's cross-section to be shown point in time, a departure (23) would be needed.

## Departures from the plan (PR-0.7), checked ruling by ruling against plan v0.9 (brief item 3)

| Ruling | Plan text checked | Departs? |
| --- | --- | --- |
| R1 | Part 1.2: PES values "one per signal kind, cross-sectional and market-wide: Part 10"; Part 10: each floor "compared with the SESOI of its own kind (cross-sectional or market-wide; Part 1.2)"; Part 6: "The evidence matrix has a setting-distance column, so no monthly or index-level result reaches the daily single-stock setting unmarked" | no: the own-ticker kind is the pre-registration's own third kind (PR-0.7 (5)) and its pooled-arm reading is PR-0.7 (3)'s; R1 says which effects enter it. An index's effect keeps its setting class (class 2 or 3: PR-2.2), so it is marked, never read as daily single-stock evidence (classes 0 and 1). |
| R2 | Part 6: "a methodological screen (look-ahead, survivorship, tuning on the test period, costs ignored, the number of trials) that each return or volatility effect a source reports passes before it bears on E5 (graded per claim: the pre-registration's PR-5.2 and PR-0.7 (18))"; RQ9's list | no (JUDGMENT for the fidelity review): the plan names the screen's items and leaves their grading to the pre-registration's PR-5.2; R2 reads what PR-5.2's S2 (point-in-time inputs, R7's estimate) counts as an estimate an input depends on, and S3 still grades the evaluated universe's survivorship. A reader who takes the plan's "look-ahead" or "survivorship" to require a predictor's cross-section to be shown point in time would count a difference; then a departure (23) would list it. |
| R3 | Part 1.2: "each metric's mapping to daily single-stock R2"; Part 10, T3.5: "the return's sign, scored by hit rate against the majority class with its own test, not by R2" | no: PR-2.3's mappings are the pre-registration's own (PR-0.7 (5)); T3.5 scores L5's own forecasts, whose majority class it states. |
| R4 | Part 1.2: "the setting-distance order" the pre-registration fixes; its E5 row: "next-day single-stock returns of large capitalization stocks" | no: the classes are the pre-registration's own (PR-0.7 (5)); a chosen subset placed farther keeps "nearer first"; the E5 row names the target setting, not a class. |
| A1 | Part 6: "each round complete or complete within its stated keyword filters (the pre-registration's PR-5.6 and PR-0.7 (21))" | no: when a filtered set counts toward completeness within its filters is PR-5.6's, to which the plan defers. |
| A2 | Part 6: "Eligibility is fixed before searching: the setting ..., the evidence types admitted, and a methodological screen"; Part 1.2's E5 row ("out-of-sample nulls") | no: the plan does not define an out-of-sample evaluation; A2 reads PR-5.1's ruling S1 (no departure in v1.3 either). |
| A3 | Part 6's eligibility ("the setting (asset class, horizon, universe, period)") | no (no text). |
| A4 | Part 6: "The log records each query, engine, date, hits screened and entries kept ..." | no (no text): a title coded unread is not counted as screened, as the plan's "hits screened" reads. |
| A5 | none (no text; part 5's readings stand as fixed in its protocol and catalog) | no. |
| All | Part 4.2's phases; Part 10's "L5's own file is written in Phase 2, with those results in hand"; Part 13; Part 6's stopping rule as aligned to PR-0.7 (21) and (22); Part 5 (L0), searched for signal kinds and setting classes (it states neither) | no: no ruling changes when L5's pre-registration is written or what Part 6's stopping rule says, and the plan states the kinds and classes nowhere but Part 1.2's and Part 10's two-kind sentences (R1's row). |

None departs; PR-0.7 keeps (1) to (22), and the plan's Part 6 needs no alignment.

## Numbers (brief item 6)

No ruling moves a number. `build_draft.py` requires every number of each old span to survive in its new span; the only
number an old span loses is C02's plan version (v0.9 to v0.10, bookkeeping). Numbers the new spans add are dates and
times of rulings, rule and item numbers (PR-0.5, R1 to R4, A1, A2), version numbers, v1.3's sha256 and, in carried
texts, R4's "class 0" and "class 2" (v1.3's own classes) and R3's "p0". None restates or changes a v1.3 value.
(`build_report.json`, `numbers_check`.)

## Considered and left unchanged

- Every sentence of v1.3 naming a version (searched: "v1.", "v0.", "this version", "current version", "of record"): lines 6,
  7 and 13 change (C01 to C03); line 8 ("Plan of record ... (v0.5)") and line 14 ("Review record": round 1) stay as v1.1 to
  v1.3 left them; every other hit names v1.0, v1.1, v1.2 or v0.1 as history (PR-0.3, PR-0.4, PR-1.3's v1.0 statistic, Part 9's
  "Added by v1.1" and "Carried by v1.2").
- PR-0.7: no new departure (above). PR-0.3's and PR-8.1's "the sha256 of the version it was written against": untouched.
- PR-5.4 and PR-5.5: unchanged; R3 and R4 change what PR-5.4 reads (one value at h 1 and 2, by the items' counts) through
  PR-2.2 and PR-2.3, not its text.
- PR-5.6's other sentences (the bearing, S2's never-stated horizon, the rounds, the next step): unchanged; A3 to A5 need no
  text.
- Part 9: unchanged (above).

## Landing collateral (V12-7's and V13-5's lesson: present-tense version statements the prefix finders miss)

- The scripts: `tmp/reeval/v1_4/script_constants.txt` (the 14 that hold v1.3's sha256, their PREREG_SHA256 and
  PREREG_VERSION lines and every line naming v1.3 as the version they check; part 4's and part 5's dated line-L1 scripts and
  the build, each line naming v1.3 classified HISTORICAL or PRESENT).
- The notes and the evidence directory: `tmp/reeval/v1_4/version_mentions.txt` (every line naming v1.3, or "the
  pre-registration's current version", classified PRESENT or HISTORICAL with new text for each PRESENT line, and the
  statements the rulings of 2026-12-11T22:32:51Z make stale).

## Per-ruling fidelity records

`build_report.json` holds, per change, the numbers lost (none but C02's v0.9) and added, and, per ruling, each carried
fragment with whether it is in the draft, attributed, and absent from v1.3 (the reconciling words checked apart):

| Ruling | Fragments | In the draft, attributed, new |
| --- | --- | --- |
| R1 | 1 | yes |
| R2 | 2 | yes |
| R3 | 1 | yes |
| R4 | 2 | yes |
| A1 | 1 | yes |
| A2 | 1 | yes |

Numbers lost per change: {"C02": {"0.9": 1}}.

## Corrections by the fidelity review (lane V14)

- **V14-1 (C06, R3; a reconciliation)**: with its locator "PR-2.3 (Q2): " dropped, R3's text reads alone as reaching
  every hit rate whose source shows neither the training data's mean sign nor its majority class, a hit rate on a
  target the source demeaned included, which v1.3's first route maps without any p0 ("only if the source demeaned
  it"). R3's question asked about p0 only, and its candidate A keeps the catalog "as edited", where the one effect
  mapped through that route (Wolff and Echterling's, on a stock's return relative to the weekly cross-sectional
  median) is PR-5.4's only value at h 3, 5 and 10. The carried text gains "unless the source demeaned the target",
  the last words of protocol_part5.md P5-1's Q2 sentence, which R3's text otherwise follows: it restores the
  locator's scope and adds no rule. Ambiguity 1 above is resolved by it; the log row and the plan's Part 14.9 say so.
- **V14-4 (C08, R2)**: "however chosen" now follows the subject it qualifies ("The membership of the cross-section a
  predictor is computed from, however chosen, is not an estimate the input depends on"), so that it cannot attach to
  "the input"; its words and its reach are unchanged (the log row already places it so).
- **V14-8 (C08's note and the Adaptations list)**: "'R7' bare would read as R7 of 2026-12-11" does not hold, since the
  rulings of 2026-12-11T22:32:51Z hold no R7; the adaptation stands on v1.3's C11 precedent alone (v1.3's R7 sentence
  numbers no conditions).
