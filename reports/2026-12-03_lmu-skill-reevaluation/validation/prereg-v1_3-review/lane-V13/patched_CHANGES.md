# Pre-registration v1.3 DRAFT -- every change from v1.2

Written 2026-12-11 by the v1.3 drafter, lane D3 (brief `tmp/reeval/briefs/PREREG_V1_3_DRAFT.md`). v1.2 is
`reports/2026-12-03_lmu-skill-reevaluation/preregistration_phase1.md`, sha256 `0058f7707d827d9c2897017e100d0f00a71f18707eb19877bc15fc1926800fb7` (frozen copy:
`tmp/reeval/v1_3/frozen/prereg_v1_2.md`). The draft is `tmp/reeval/v1_3/preregistration_phase1_v1_3_DRAFT.md`; its
exact byte diff from v1.2 is `tmp/reeval/v1_3/v1_2_to_v1_3_DRAFT.diff`.

**How the draft was made, and what proves it.** `tmp/reeval/v1_3/build_draft.py` holds every change below as data (old
text, new text, ruling, post hoc label, notes), requires each old text to occur exactly once, applies them in order,
then undoes them in reverse order and requires the result to equal v1.2 byte for byte: no byte outside the listed
spans moved, so v1.2's British spellings outside them are untouched (`build_report.json`: `inversion_gives_v1_2`).
It derives each ruling's words from the frozen files themselves (`RULINGS_NEEDED.txt`, sha256 `db50143d09a4a875...`;
`proposed_prereg_note_part4.txt`, `38b85429dddbb080...`; the log, `25dd7f5ab1b43fe3...`), applies only the
adaptations listed below, and requires each in the draft, attributed, and absent from v1.2 (`fidelity_self_check`:
16 rulings, 19 fragments, all found). It requires every number of every old span to survive in its
new span (`numbers_check`). The plan's changes are applied to the frozen plan v0.8 the same way (`plan_v0_9.md`).
The American-spelling check on `new_text.txt` (`spelling_check.txt`, with a control that finds four British forms) reports or undecided..

**Rulings carried** (verbatim in `reports/2026-12-03_lmu-skill-reevaluation/preregistration_phase1_log.md`, the four rows of 2026-12-10T22:53:54Z; the words of
Q1 to Q6, S2, S9's C4-5 and S10 from `reports/2026-12-03_lmu-skill-reevaluation/validation/prereg-v1_3-rulings/RULINGS_NEEDED.txt`, those of S1, S3 to S6, S8 and S9's P4-5 (g)
from `reports/2026-12-03_lmu-skill-reevaluation/validation/prereg-v1_3-rulings/proposed_prereg_note_part4.txt`): Q1 and Q2 ("Adopt both A"), Q3 to Q6 ("Confirm all four"), S1 to S10 ("Adopt
all recommended") and line L1's next step ("Bounded part 5, then L5"). All post hoc (PR-0.5): asked after line L1's
part-4 counts were read. Nothing else that changes a rule is in v1.3: the header's bookkeeping (C01 to C03) and the
departure the next step makes (C04) are what the brief asks for.

**Documents cited below by role** (each role names one file):

- "the log": `reports/2026-12-03_lmu-skill-reevaluation/preregistration_phase1_log.md`; "RULINGS_NEEDED.txt": `reports/2026-12-03_lmu-skill-reevaluation/validation/prereg-v1_3-rulings/RULINGS_NEEDED.txt`; "the part-4 texts":
  `reports/2026-12-03_lmu-skill-reevaluation/validation/prereg-v1_3-rulings/proposed_prereg_note_part4.txt` (p4-a to p4-j and the build's post hoc corrections);
- "the plan": `notes/JUNIPER_2026-12-03_JUNIPER-RECURRENCE_LMU-SKILL-STUDY-REEVALUATION-PLAN.md` (v0.8, sha256 `ff7c417432539419...`; its changes: `tmp/reeval/v1_3/plan_v0_9.md`);
- "the L1 note": `notes/JUNIPER_2026-12-03_JUNIPER-RECURRENCE_LMU-AND-EQUITIES-FORECASTING-LITERATURE-REVIEW.md` (v0.10);
- "protocol_part3.md" (P3-1 to P3-9) and "protocol_part4.md" (P4-1 to P4-8): `reports/2026-12-03_lmu-skill-reevaluation/l1/protocol_part3.md`,
  `reports/2026-12-03_lmu-skill-reevaluation/l1/protocol_part4.md`;
- "lanes F4 and C4": `reports/2026-12-03_lmu-skill-reevaluation/validation/l1-review-p4/lane-F4/findings.txt` and `.../lane-C4/findings.txt`;
- "lane V12" (V12-n): `reports/2026-12-03_lmu-skill-reevaluation/validation/prereg-v1_2-review/lane-V12/findings.txt`;
- "the handoff": `prompts/thread-handoff_automated-prompts/HANDOFF_2026-12-10_lmu-reeval-s6-prereg-v1-2-and-l1p4-landed-rulings-logged-prereg-v1-3-next.md`.

## Changes by section and ruling

| Section | Changes | Count | What |
| --- | --- | --- | --- |
| Header | C01, C02, C03 | 3 | version bookkeeping (brief item 5) |
| PR-0.7 | C04 | 1 | departure (22), line L1's next step (brief item 4) |
| PR-2.2 | C05, C06, C07, C08 | 4 | Q4, Q3, Q1, Q6 |
| PR-2.3 | C09 | 1 | Q2 |
| PR-5.1 | C10 | 1 | S1 |
| PR-5.2 | C11 | 1 | Q5 (R7's clarification) |
| PR-5.6 | C12, C13, C14, C15, C16, C17, C18, C19 | 8 | S3, S4 and S8 (one span), S2, S6, S5, S9 (P4-5 (g)), S9 (C4-5), S10, line L1's next step |
| Part 9 | none | 0 | unchanged (brief item 6: C3-16 stays true) |
| All | C01 to C19 | 19 | Q1 to Q6 each carried once; S1 to S6, S8 and S10 once each, S9 twice (P4-5 (g), C4-5), S7 none (already v1.2's); the next step once (and its departure) |

By ruling: Q1 C07; Q2 C09; Q3 C06; Q4 C05; Q5 C11; Q6 C08; S1 C10; S2 C13; S3, S4 and S8 C12; S5 C15; S6 C14; S7 none;
S9 C16 and C17; S10 C18; line L1's next step C19 and C04; bookkeeping C01 to C03.

## The change table

| Id | Section | Old text (v1.2) | New text (v1.3 draft) | Ruling | Post hoc | Adaptation, reconciliation or DERIVED notes |
| --- | --- | --- | --- | --- | --- | --- |
| C01 | Header: version line | **Version**: v1.2 -- the Phase-1 pre-registration of record: v1.1 (v1.0, after review round 1 (three lanes) and a second look (two lanes), pushed 2026-12-03, amended by the Overtoad's rulings of 2026-12-04T01:35:00Z, 07:21:04Z and 2026-12-05T10:01:10Z and checked by a one-lane fidelity review, pushed 2026-12-07) amended by the Overtoad's rulings of 2026-12-08T04:30:09Z (R1 to R12, and PR-5.6's stopping rule scoped), verbatim in the log (Part 10), and checked by a one-lane fidelity review; it binds from its push (PR-0.3, PR-0.5). | **Version**: v1.3 -- the Phase-1 pre-registration of record: v1.2 (v1.1 (v1.0, after review round 1 (three lanes) and a second look (two lanes), pushed 2026-12-03, amended by the Overtoad's rulings of 2026-12-04T01:35:00Z, 07:21:04Z and 2026-12-05T10:01:10Z and checked by a one-lane fidelity review, pushed 2026-12-07) amended by the Overtoad's rulings of 2026-12-08T04:30:09Z (R1 to R12, and PR-5.6's stopping rule scoped) and checked by a one-lane fidelity review, pushed 2026-12-10) amended by the Overtoad's rulings of 2026-12-10T22:53:54Z (items Q1 to Q6 and S1 to S10 of the candidate texts ruled on, and line L1's next step), verbatim in the log (Part 10), and checked by a one-lane fidelity review; it binds from its push (PR-0.3, PR-0.5). | Brief item 5 (the version line); PR-0.5 (a change after the push is a new version) | no (records the version) | v1.2's own description is nested as v1.2 nested v1.1's (pushed 2026-12-10: the log's "2026-12-10 (push)" row; juniper-ml#2927). "items ... of the candidate texts ruled on" names the labels apart from the plan's Part 13 questions (C03). The rest of the line (PR-1.3 ratified; each post hoc change labeled where made) stays true and is unchanged. |
| C02 | Header: sha256 line | in the plan's v0.8 and in the arc's running log (`tmp/reeval/RUNNING_LOG.md`). v1.0's sha256 was `8f1612320afbaa089b0b53ef1fe1ab3e5683ddc86a1236b2d9f50483c57e44ba`, and v1.1's `705b5d9e6f39e8851c62e477bc611dd331ff22108c1301ffb6090b83b13bcf2d`. | in the plan's v0.9 and in the arc's running log (`tmp/reeval/RUNNING_LOG.md`). v1.0's sha256 was `8f1612320afbaa089b0b53ef1fe1ab3e5683ddc86a1236b2d9f50483c57e44ba`, v1.1's `705b5d9e6f39e8851c62e477bc611dd331ff22108c1301ffb6090b83b13bcf2d`, and v1.2's `0058f7707d827d9c2897017e100d0f00a71f18707eb19877bc15fc1926800fb7`. | Brief item 5 (v1.3's own sha256 cannot appear in its bytes: where it is recorded, with the plan's v0.9; v1.2's beside v1.1's and v1.0's) | no | "recorded outside them as v1.0's was", the sidecar and "this version's row of the log" kept: still true. |
| C03 | Header: owner rulings | The rulings of 2026-12-04, 2026-12-05 and 2026-12-08 that this version carries are verbatim in the log, `preregistration_phase1_log.md` (Part 10), and the candidate texts ruled on at 2026-12-08T04:30:09Z, whose words it carries, in `reports/2026-12-03_lmu-skill-reevaluation/validation/prereg-v1_2-rulings/RULINGS_NEEDED.txt`. | The rulings of 2026-12-04, 2026-12-05, 2026-12-08 and 2026-12-10 that this version carries are verbatim in the log, `preregistration_phase1_log.md` (Part 10), and the candidate texts ruled on at 2026-12-08T04:30:09Z and 2026-12-10T22:53:54Z, whose words it carries, in `reports/2026-12-03_lmu-skill-reevaluation/validation/prereg-v1_2-rulings/RULINGS_NEEDED.txt` and in `reports/2026-12-03_lmu-skill-reevaluation/validation/prereg-v1_3-rulings/RULINGS_NEEDED.txt` (its items Q1 to Q6 and S1 to S10, labels distinct from the plan's Part 13 questions and from PR-5.2's grades S1 to S5), with part 4's texts for S1 to S10 beside it in `proposed_prereg_note_part4.txt`. | Brief item 5 (the owner-rulings line, 2026-12-10 added); names where Q1 to Q6's and S1 to S10's words come from | no | DERIVED (for the fidelity review): the clause "labels distinct from the plan's Part 13 questions and from PR-5.2's grades S1 to S5". "Q6" names the use-case ruling throughout this file (PR-1.3's table) and S1 to S5 are PR-5.2's grades; every carried text below is attributed "ruling Qn (or Sn) of 2026-12-10T22:53:54Z", as v1.2 attributed "ruling R2 of 2026-12-08T04:30:09Z" beside the R2 statistic. |
| C04 | PR-0.7 (new departure (22)) | "when two rounds add no eligible source"; post hoc (the Overtoad's ruling of 2026-12-08T04:30:09Z). | "when two rounds add no eligible source"; post hoc (the Overtoad's ruling of 2026-12-08T04:30:09Z); - (22) line L1 runs one more budgeted part after its part 4 (about 4 hours: round 5's seeds and the kept records that can bear on E5 or PES first), and L5's pre-registration then proceeds whatever the stopping rule's state, with the coverage reported as a limit (PR-5.6), where the plan's Part 6 has snowballing stop when that rule is met; post hoc (the Overtoad's ruling of 2026-12-10T22:53:54Z). | Line L1's next step (2026-12-10T22:53:54Z, "Bounded part 5, then L5"): departs from the plan's Part 6 (brief item 4) | yes (post hoc: PR-0.5) | DERIVED (no candidate text exists for this ruling): the departure in (21)'s style, its words the log row's ("one more budgeted part (about 4 hours: round 5's seeds and the kept records that can bear on E5 or PES first); then L5's pre-registration proceeds whatever the rule's state, with the coverage reported as a limit"); "line L1 runs ... after its part 4" from the row's title and its "after part 4 reported PR-5.6 NOT MET"; "the stopping rule's" names the row's "the rule". The plan's text is described, not quoted, so (22) holds against the plan of record (v0.5, "Snowballing stops when two rounds add no eligible source") and against v0.8's Part 6, aligned to (21) (V12-6: PR-0.7 quotes the plan before its alignment). (21)'s closing period becomes a semicolon. Every other ruling was checked against the plan (CHANGES.md, "Departures"): none departs. |
| C05 | PR-2.2, eligible effects (Q4, after R5) | PR-2.3 first, with its sign (ruling R5 of 2026-12-08T04:30:09Z, post hoc: PR-0.5). | PR-2.3 first, with its sign (ruling R5 of 2026-12-08T04:30:09Z, post hoc: PR-0.5). For an odd number of specifications, or a statistic PR-2.3 maps to itself, the median's value is the same in either order; an even-count median of another statistic needs each specification's value (ruling Q4 of 2026-12-10T22:53:54Z, post hoc: PR-0.5). | Q4 (2026-12-10T22:53:54Z, "Confirm all four"): candidate A | yes (post hoc: PR-0.5) | ADAPTATION: the locator prefix of the Text (where to place it, not words to carry) dropped ("PR-2.2 (R5): "); first letter capitalized; placed after R5's sentence, whose scope it states. |
| C06 | PR-2.2, eligible effects (Q3, after R4) | (ruling R4 of 2026-12-08T04:30:09Z, post hoc: PR-0.5). | (ruling R4 of 2026-12-08T04:30:09Z, post hoc: PR-0.5). A source's headline specification is its headline at every horizon it reports; the same standing compares a value with a value, an (O1) bound with a bound, and a headline with a headline, whatever their kind (ruling Q3 of 2026-12-10T22:53:54Z, post hoc: PR-0.5). | Q3 (2026-12-10T22:53:54Z, "Confirm all four"): candidate A (p4-f with F4-4) | yes (post hoc: PR-0.5) | ADAPTATION: the locator prefix of the Text (where to place it, not words to carry) dropped ("PR-2.2 (R4): "); first letter capitalized; placed after R4's sentence, whose "same standing" it states. AMBIGUITY (for the fidelity review): "whatever their kind" means PR-2.3's population or fitted kind (the item: "Kind separates nothing either way (every mapped value is of fitted kind)"; p4-f), while PR-2.2 also says "kind" for the signal kind of "(h, kind)"; carried as ruled. |
| C07 | PR-2.2, setting distance (Q1) | within a factor 4 (beyond it an effect is catalogued, not used). Other asset classes never enter. | within a factor 4 (beyond it an effect is catalogued, not used). Other asset classes never enter. A statistic computed over a cross-section that mixes individual stocks with portfolios, funds or indexes takes the farthest class any of its members would take (class 2 within a factor 2, class 3 within a factor 4); class 0 or 1 holds only for a cross-section shown to be individual stocks of that class's universe (ruling Q1 of 2026-12-10T22:53:54Z, post hoc: PR-0.5). | Q1 (2026-12-10T22:53:54Z, "Adopt both A"): candidate A (F4-3, C4-3) | yes (post hoc: PR-0.5) | ADAPTATION: the locator prefix of the Text (where to place it, not words to carry) dropped ("PR-2.2: "); first letter capitalized; placed after the class list it applies to. No conflict with the classes: funds and indexes are class 2 within a factor 2 and class 3 within a factor 4 by v1.2's own list, so the farthest member decides as the Text says. |
| C08 | PR-2.2, setting distance (Q6) | (ruling Q1 of 2026-12-10T22:53:54Z, post hoc: PR-0.5). | (ruling Q1 of 2026-12-10T22:53:54Z, post hoc: PR-0.5). Class 1's "all US stocks" is the broad universe itself (all listed stocks, CRSP's universe, or a broad index's full membership over time); a chosen subset is individual stocks of any universe (class 2), and a subset chosen on later data is graded by S3 as well (ruling Q6 of 2026-12-10T22:53:54Z, post hoc: PR-0.5). | Q6 (2026-12-10T22:53:54Z, "Confirm all four"): candidate A (C4-3) | yes (post hoc: PR-0.5) | ADAPTATION: the locator prefix of the Text (where to place it, not words to carry) dropped ("PR-2.2: "); first letter capitalized; the Text's inner quotation marks ('all US stocks', single because the whole Text is quoted in RULINGS_NEEDED.txt) become double, as this file quotes terms. AMBIGUITY (for the fidelity review): read alone, "a chosen subset is individual stocks of any universe (class 2)" would also cover a chosen subset shown to be US large-capitalization stocks, which v1.2's class 0 (or class 1's developed-market large-capitalization branch) places nearer; read in its place it concerns sets coded as class 1's "all US stocks", which is what the item asks ("Is universe type 'all US stocks' (class 1) kept for the broad universe itself, never a chosen subset?") and C4-3 proposed; not reconciled. |
| C09 | PR-2.3, a directional hit rate (Q2) | (then p - p0 + 1/2 is mapped, an approximation stated with the value); otherwise it is not mapped: on the study's | (then p - p0 + 1/2 is mapped, an approximation stated with the value), the constant being the one a no-skill model fitted to the training data forecasts (the training mean's sign; for a direction target, its majority class); a printed share of the evaluation rows in that class is its hit rate (ruling Q2 of 2026-12-10T22:53:54Z, post hoc: PR-0.5); otherwise it is not mapped: on the study's | Q2 (2026-12-10T22:53:54Z, "Adopt both A"): candidate A (F4-1, C4-11) | yes (post hoc: PR-0.5) | ADAPTATION: the Text's "PR-2.3: ... or reports its constant forecast's hit rate p0 on the same rows" elides v1.2's sentence up to those words, which stay; its new words (from ", the constant being") follow v1.2's parenthesis "(then p - p0 + 1/2 is mapped, an approximation stated with the value)", which keeps completing the condition it belongs to; the Text's final period becomes the attribution, and v1.2's "; otherwise it is not mapped" continues the sentence. v1.2's words after the span are unchanged. |
| C10 | PR-5.1, eligibility (S1) | never for E5 or PES. - **PR-5.2 RQ9's screen.** | never for E5 or PES. A rule fixed before the evaluation data, with no parameter estimated or chosen on them, evaluated on them, is an out-of-sample evaluation (ruling S1 of 2026-12-10T22:53:54Z, post hoc: PR-0.5). - **PR-5.2 RQ9's screen.** | S1 (2026-12-10T22:53:54Z, "Adopt all recommended"): p4-i's candidate text (the item's "Texts: proposed_prereg_note.txt, p4-i") | yes (post hoc: PR-0.5) | ADAPTATION: first letter capitalized; placed at the end of PR-5.1, whose "Only sources with an out-of-sample evaluation bear on E5 or PES" it reads (p4-i: "PR-5.1 and P4-5 (a) 4"), on its own line so that v1.2's lines stay byte-identical (the line holding that sentence also holds v1.2's British "catalogued", which a split would re-emit). The item's other text (its negation, candidate B) was not adopted. |
| C11 | PR-5.2, S2 (Q5, after R7) | one-period lag alone shows neither; not shown is UNCLEAR (ruling R7 of 2026-12-08T04:30:09Z, post hoc: PR-0.5). | one-period lag alone shows neither; not shown is UNCLEAR (ruling R7 of 2026-12-08T04:30:09Z, post hoc: PR-0.5). A revised (current-vintage) value of an input is not shown available at forecast time unless the source shows the vintage used; a filter, screen or normalization estimated over the sample is an estimate the input depends on, except an affine rescaling that a regression with an intercept leaves without effect on its forecasts (ruling Q5 of 2026-12-10T22:53:54Z, post hoc: PR-0.5). | Q5 (2026-12-10T22:53:54Z, "Confirm all four"): candidate A's Text (R7's clarification); the regrades themselves are applications of v1.2's words | yes (post hoc: PR-0.5) | ADAPTATION: the locator prefix of the Text (where to place it, not words to carry) dropped ("PR-5.2, S2 (R7): "); first letter capitalized; the Text's "is an estimate under (ii)" becomes "is an estimate the input depends on": v1.2's R7 sentence does not number its two conditions (protocol_part4.md P4-4's R7 does: (i) the time stamp, (ii) any estimate the input depends on), and in PR-5.2 "(i)" already names ruling (i) of 2026-12-05T10:01:10Z, so "(ii)" would point nowhere or at a ruling; "an estimate the input depends on" names R7's second condition in v1.2's own words ("any estimate it depends on"). Nothing else in Q5 needs text (CHANGES.md, "Q5's other parts"). |
| C12 | PR-5.6, bearing (S3, S4, S8) | reports its own out-of-sample evaluation of forecasts of an equity return target (a stock's, a portfolio's or an index's return, or its direction) at a horizon within a factor 4 of a grid horizon (PR-2.2), whether or not PR-2.3 | reports its own out-of-sample evaluation of forecasts of an equity return target shown by the source (a stock's, a portfolio's or an index's return, its direction, or its price at a future date; rulings S3 and S8 of 2026-12-10T22:53:54Z, post hoc: PR-0.5) at a horizon within a factor 4 of a grid horizon (PR-2.2; H in sessions, an intraday horizon divided by the market's regular session length: ruling S4 of 2026-12-10T22:53:54Z, post hoc: PR-0.5), whether or not PR-2.3 | S3 (p4-a), S4 (p4-b) and S8 (p4-h) (2026-12-10T22:53:54Z, "Adopt all recommended"): their candidate texts | yes (post hoc: PR-0.5) | ADAPTATION: S8's "an equity return target shown by the source" and S3's "an equity return target (a stock's, a portfolio's or an index's return, its direction, or its price at a future date)" both replace v1.2's "an equity return target (a stock's, a portfolio's or an index's return, or its direction)" and are merged into one phrase; one attribution ("rulings S3 and S8") inside S3's parenthesis; S4's "H in sessions, an intraday horizon divided by the market's regular session length" joins v1.2's "(PR-2.2)" after a semicolon, with its attribution after a colon. The two lines are rewrapped; v1.2's other words in them unchanged. AMBIGUITY: S3's Text says "its price at a future date"; p4-a's description also names "a high or a low over a window" (wang2024lmu); whether a window's high or low is "its price at a future date" is a reading for part 5's protocol. S4 is placed in PR-5.6 only (the item is "for the stopping rule's accounting only"); PR-2.2's classes take H in sessions (PR-1.2a) without stating the intraday conversion. |
| C13 | PR-5.6, bearing (S2) | statistics PR-2.3 does not map, so every addition is flagged under this definition before its round is counted; | statistics PR-2.3 does not map, so every addition is flagged under this definition before its round is counted. A horizon the source never states is not shown within a factor 4 of a grid horizon; the source is cataloged with its claims and does not bear on E5 or PES (ruling S2 of 2026-12-10T22:53:54Z, post hoc: PR-0.5); | S2 (2026-12-10T22:53:54Z, "Adopt all recommended"): candidate A's Text (p4-j with C4-7) | yes (post hoc: PR-0.5) | ADAPTATION: the locator prefix of the Text (where to place it, not words to carry) dropped ("PR-5.6: "); first letter capitalized; placed at the end of the bearing sub-bullet (after the first sentence, it would change the referent of v1.2's next "It is line L1's protocol's rule"); v1.2's "counted;" ends with a period and the sub-bullet's ";" moves to the end. |
| C14 | PR-5.6, complete: a round's seeds (S6) | budget-coded (E-PRIORITY or E-BUDGET) or kept and never sought (P3-8); | budget-coded (E-PRIORITY or E-BUDGET) or kept and never sought (P3-8). Round n + 1 snowballs from every source cataloged from round n's records, a review or survey backward only (ruling S6 of 2026-12-10T22:53:54Z, post hoc: PR-0.5); | S6 (2026-12-10T22:53:54Z, "Adopt all recommended"): p4-d's candidate text for P3-8 | yes (post hoc: PR-0.5) | ADAPTATION: first letter capitalized; placed where v1.2 carried P3-8's reading of a round's seeds (the "Complete" sub-bullet: "the round's seeds as line L1's part-3 protocol defines them ... P3-8"); v1.2's "(P3-8);" ends with a period and the sub-bullet's ";" moves to the end of the chain (C14 to C17). DERIVED: "a review or survey backward only", from the item itself (its question: "Is every eligible addition of round n a seed of round n + 1 in both directions (a review backward only)?"; p4-d: "in both directions (a review or survey backward only, P3-7)"), which the candidate text omits; part 4's counts of seeds not run (50, 109 and 17) read it so (the L1 note's Part 1.3), and v1.2's "each reference and each citer" would otherwise ask a review seed's citers too. "In both directions" is v1.2's already ("each reference and each citer"). |
| C15 | PR-5.6, complete: a record's round (S5) | (ruling S6 of 2026-12-10T22:53:54Z, post hoc: PR-0.5); | (ruling S6 of 2026-12-10T22:53:54Z, post hoc: PR-0.5). A record belongs to the round of the earliest round query that returned it (ruling S5 of 2026-12-10T22:53:54Z, post hoc: PR-0.5); | S5 (2026-12-10T22:53:54Z, "Adopt all recommended"): p4-c's candidate text for P3-8 | yes (post hoc: PR-0.5) | ADAPTATION: the candidate text is a noun phrase replacing P3-8's "the round of the query that first found it"; v1.2 does not carry P3-8's sentence, so its own opening words, "A record belongs to", join the phrase. |
| C16 | PR-5.6, complete: an addition's round (S9, P4-5 (g)) | (ruling S5 of 2026-12-10T22:53:54Z, post hoc: PR-0.5); | (ruling S5 of 2026-12-10T22:53:54Z, post hoc: PR-0.5). An addition belongs to the round of the earliest round query that returned the record it was cataloged from (ruling S9 of 2026-12-10T22:53:54Z, post hoc: PR-0.5); | S9 (2026-12-10T22:53:54Z, "Adopt all recommended"): the build's first post hoc correction after the forks, P4-5 (g)'s candidate text for P3-8 (proposed_prereg_note_part4.txt's second post hoc paragraph) | yes (post hoc: PR-0.5) | ADAPTATION: first letter capitalized. |
| C17 | PR-5.6, complete: a record resolved as a cataloged report (S9, C4-5) | (ruling S9 of 2026-12-10T22:53:54Z, post hoc: PR-0.5); | (ruling S9 of 2026-12-10T22:53:54Z, post hoc: PR-0.5). A record kept at title level is assessed when a full-text decision resolves it as the same report as a cataloged source, with or without a file of its own (ruling S9 of 2026-12-10T22:53:54Z, post hoc: PR-0.5); | S9 (2026-12-10T22:53:54Z, "Adopt all recommended"): "Text for C4-5 (A)" | yes (post hoc: PR-0.5) | ADAPTATION: the locator prefix of the Text (where to place it, not words to carry) dropped ("PR-5.6 (P4-5 (c)): "); first letter capitalized. S9's other corrections (twelve key pairs of one report read as one; screened citers as distinct ids; a logged query with no hit not unscreened) carry no text: v1.2's words already hold them (CHANGES.md, "Already v1.2's"). |
| C18 | PR-5.6, complete within its stated keyword filters (S10) | unscreened (P3-8; line L1's note, Part 1.3); | unscreened (P3-8; line L1's note, Part 1.3). A keyword-filtered forward set counts toward completeness within its filters only with the count of all its citers logged at the time of its query (ruling S10 of 2026-12-10T22:53:54Z, post hoc: PR-0.5); | S10 (2026-12-10T22:53:54Z, "Adopt all recommended"): candidate A's Text (C4-6) | yes (post hoc: PR-0.5) | ADAPTATION: the locator prefix of the Text (where to place it, not words to carry) dropped ("PR-5.6: "); first letter capitalized; v1.2's "Part 1.3);" ends with a period and the sub-bullet's ";" moves to the end. No conflict with v1.2's "the citers outside the filter left unscreened": they stay unscreened, and their count is logged. |
| C19 | PR-5.6, line L1's next step (new sub-bullet) | its round's completeness unchanged. | its round's completeness unchanged; - Line L1's next step, after its part 4: one more budgeted part (about 4 hours: round 5's seeds and the kept records that can bear on E5 or PES first); then L5's pre-registration proceeds whatever the rule's state, with the coverage reported as a limit (the Overtoad's ruling of 2026-12-10T22:53:54Z, which amends the ruling of 2026-12-08T04:30:09Z that L5's pre-registration waits for the scoped snowballing; post hoc: PR-0.5; PR-0.7 (22)). | Line L1's next step (2026-12-10T22:53:54Z, "Bounded part 5, then L5"; it amends the ruling of 2026-12-08T04:30:09Z that L5's pre-registration waits for the scoped snowballing) | yes (post hoc: PR-0.5) | DERIVED (no candidate text exists): the ruling's words are the log row's, verbatim ("one more budgeted part (about 4 hours: round 5's seeds and the kept records that can bear on E5 or PES first); then L5's pre-registration proceeds whatever the rule's state, with the coverage reported as a limit"); the label "Line L1's next step, after its part 4" is the row's title and its "after part 4 reported PR-5.6 NOT MET"; "which amends the ruling of 2026-12-08T04:30:09Z that L5's pre-registration waits for the scoped snowballing" is the row's own parenthesis. No sentence of v1.2 makes L5's pre-registration wait for PR-5.6's rule or for the snowballing (searched: "wait", "snowball", "stopping rule", "L5's pre-registration", "in hand"; lane V12's V12-8: v1.2 carried the scoping ruling's scope, not its sequencing), so nothing is amended and the ruling is stated where the rule is (PR-5.6), as the orchestrator's running log reads it ("a post hoc PR-5.6 amendment"). v1.2's last sub-bullet ends with ";" instead of ".", the new one being last. |

## Adaptations (every one; each only what joining needs)

- **Locator prefixes dropped** (C05, C06, C07, C08, C11, C13, C17, C18): each Text opens with where it goes ("PR-2.2: ",
  "PR-2.2 (R4): ", "PR-2.2 (R5): ", "PR-5.2, S2 (R7): ", "PR-5.6: ", "PR-5.6 (P4-5 (c)): "); the prefix is placement, not
  words to carry.
- **First letters capitalized** where a text starts a sentence (Q1, Q3 to Q6, S1, S2, S6, S9's two, S10); final periods
  replaced by each placement's attribution, "(ruling Qn of 2026-12-10T22:53:54Z, post hoc: PR-0.5)" (Sn likewise), then the
  bullet's own punctuation.
- **Q2's elision** (C09): the Text's "..." stands for v1.2's sentence up to "or reports its constant forecast's hit rate p0
  on the same rows", which stays; the new words follow v1.2's parenthesis "(then p - p0 + 1/2 is mapped, an approximation
  stated with the value)", which keeps completing its condition, and v1.2's "; otherwise it is not mapped" continues.
- **Q5's "(ii)"** (C11): "is an estimate under (ii)" becomes "is an estimate the input depends on" (v1.2's R7 sentence has
  no (i) and (ii); in PR-5.2 "(i)" names ruling (i) of 2026-12-05T10:01:10Z; the words are R7's own, "any estimate it depends
  on").
- **Q6's quotation marks** (C08): 'all US stocks' becomes "all US stocks" (single only because the Text was itself quoted).
- **S3 and S8 merged** (C12): both candidate texts replace v1.2's "an equity return target (a stock's, a portfolio's or an
  index's return, or its direction)"; together, "an equity return target shown by the source (a stock's, a portfolio's or
  an index's return, its direction, or its price at a future date; ...)", one attribution naming both. S4 joins "(PR-2.2)".
- **S5's joining words** (C15): "A record belongs to", P3-8's own opening of the sentence p4-c amends.
- **Placement for byte identity** (C10, C13): S1 at the end of PR-5.1 and S2 at the end of the bearing sub-bullet, on their
  own lines (C10: the line holding "Only sources with an out-of-sample evaluation bear on E5 or PES" also holds v1.2's British
  "catalogued"; C13: after the first sentence, S2 would change the referent of v1.2's "It is line L1's protocol's rule").
- **Bullet punctuation** (C04, C13, C14 to C19): where a carried sentence follows a bullet or item that ended with ";" (or
  "." for a last item), that mark became "." (or ";") and the item's own closing mark moved to the end of the added text.

## DERIVED texts (no candidate text; for the fidelity review)

1. **C19, line L1's next step** (PR-5.6, new last sub-bullet): "Line L1's next step, after its part 4: one more budgeted part (about 4 hours: round 5's seeds and the kept records that can bear on E5 or PES first); then L5's pre-registration proceeds whatever the rule's state, with the coverage reported as a limit (the Overtoad's ruling of 2026-12-10T22:53:54Z, which amends the ruling of 2026-12-08T04:30:09Z that L5's pre-registration waits for the scoped snowballing; post hoc: PR-0.5; PR-0.7 (22))." Its ruling words are the log row's,
   verbatim; the label is the row's title ("Line L1's next step ruled") with "after its part 4" from the row ("after part 4
   reported PR-5.6 NOT MET"); the amending clause is the row's own parenthesis ("it amends" read as "which amends").
2. **C04, departure (22)**: "(22) line L1 runs one more budgeted part after its part 4 (about 4 hours: round 5's seeds and the kept records that can bear on E5 or PES first), and L5's pre-registration then proceeds whatever the stopping rule's state, with the coverage reported as a limit (PR-5.6), where the plan's Part 6 has snowballing stop when that rule is met; post hoc (the Overtoad's ruling of 2026-12-10T22:53:54Z)." The row's words, in (21)'s form; "the stopping rule's" for the row's "the rule's".
3. **C14, S6's "a review or survey backward only"**: from the item's question ("in both directions (a review backward only)") and p4-d's
   own description ("in both directions (a review or survey backward only, P3-7)"), which its candidate text omits. Part 5
   needs it to count seeds as part 4 did (50, 109 and 17 not run: the L1 note's Part 1.3, "a review backward only"). With it,
   v1.2's "every candidate of each of its seeds (each reference and each citer ...)" reads as the general rule and S6's clause
   as the specific one for a review seed (AMBIGUITY 6 below).
4. **C03's clause** "labels distinct from the plan's Part 13 questions and from PR-5.2's grades S1 to S5" (header only).

## Already v1.2's (no change; each decided from v1.2's words)

- **S7 (p4-e)**, a forward set's screened citers counted as distinct OpenAlex ids over its pages: v1.2's "Complete within its
  stated keyword filters" takes a filtered set's candidates to be "the citers that match the filter its logged query states,
  every one of them screened at title level". A citer is one work, one OpenAlex id; counting distinct ids is how "every one of
  them" is checked when pages overlap. The first trial build's merged-record count was an implementation error against those
  words, which S9's candidate A calls the build's corrections making "the count follow protocol_part4.md's text, which did
  not change" (protocol_part4.md P4-5 (c): "every citer its query reports"; P4-5 (h): "the set's pages deduplicated").
- **S9's key aliases**, twelve key pairs of one report read as one: v1.2's completeness counts records ("every record kept at
  title level has been assessed ...", "no record being left ... kept and never sought"), and S5's text (C15) puts each
  record in one round; one report kept under two keys is one record kept twice, so the aliases make the count follow those
  words. A report kept twice whose one key a full-text decision resolved is C4-5's case (C17).
- **S9's no-hit query**, a logged forward query that returned no citer not counted unscreened: v1.2's "every candidate of
  each of its seeds ... has been screened"; a query with no citer leaves no candidate unscreened.

## Reconciliations

None was needed. Each carried text was read against v1.2's text beside it: Q1's farthest class agrees with v1.2's class list
(funds and indexes class 2 within a factor 2, class 3 within a factor 4); Q2 says which constant v1.2's "its constant
forecast" is; Q3 states R4's "same standing" and agrees with "One effect per source per (h, k): the source's headline
out-of-sample specification"; Q4 states when R5's order matters; Q5 extends R7's two conditions; Q6 narrows class 1's "all
US stocks" (AMBIGUITY 2); S1 reads PR-5.1's "out-of-sample evaluation"; S2, S3, S4 and S8 refine the bearing definition;
S5, S6 and S9 say where records, additions and seeds belong (S6's DERIVED clause: AMBIGUITY 6); C4-5's "assessed" agrees with
v1.2's "assessed in full text (cataloged, or excluded with a full-text code)" (FT-DUP and FT-SUPERSEDED are full-text codes);
S10 keeps "the citers outside the filter left unscreened" and adds their logged count; the next step leaves PR-5.6's rule as
it is and says only that L5's pre-registration does not wait for it (no v1.2 sentence said it did).

## The next-step ruling against v1.2 (brief item 3)

No sentence of v1.2 makes L5's pre-registration wait for PR-5.6's rule or for the snowballing. Searched in the frozen v1.2:
"wait" (no hit), "snowball" (PR-0.7 (21) and PR-5.6's rule only: when snowballing stops, not what waits for it), "stopping
rule" (Part 9's Monte Carlo "stopping rule" only), every "L5's pre-registration" (PR-0.2, PR-0.7 (20), PR-1.3, PR-2.1, PR-3.1,
PR-3.2, Part 9) and "in hand" (PR-0.2's "written with LD, L0, L1 and L2 in hand", which line L1's results after its part 5
satisfy, the coverage reported as a limit). Lane V12's V12-8 found the same on v1.2's draft: v1.2 and plan v0.8 carried the
2026-12-08 ruling's scope, not its sequencing, which only the log row and the handoff carried (and plan v0.8's Part 14.7:
"with line L1's part 4 snowballing under it before L5's pre-registration is written", a record that stays true). So C19
states the ruling where the rule is, and nothing is amended.

## Q5's other parts (brief item 1)

Q5's candidate A confirms the regrades as applications of v1.2's words, and only R7's clarification carries text (C11):
Liu's, Scholz's and Cakmakli and van Dijk's S2 UNCLEAR rest on R7's "a stated one-period lag alone shows neither; not shown
is UNCLEAR" (Cakmakli and van Dijk's whole-sample outlier screen and revised panel on the clarification itself); Stockformer's
S1 FAIL on PR-5.2's S1, "the evaluation period follows the estimation and model-selection period ..., with no tuning on it",
and "S1 grades how a specification's architecture and settings were chosen" (its input factors screened on a period it calls
its test set); its S2 UNCLEAR on R7's "any estimate it depends on ... uses data before the forecast date" (a correlation
matrix whose window is not stated); Fons et al.'s and Lin et al.'s own-past models in the own-ticker kind on PR-2.2's "a
specification enters every kind its predictors belong to". None needs words v1.2 lacks.

## Part 9 (brief item 6)

Unchanged. Its carry item C3-16 ("which value an own-ticker median takes for an effect whose mapped R2 is that of the
cross-sectionally demeaned target, Wong et al.'s and Wolff and Echterling's among them ...; no cell's state moves through
it") stays true after RULINGS_NEEDED.txt's last paragraph ("C3-16, unchanged") and Q5's kinds: the own-ticker cells now hold
such values from Fons et al.'s hit rate on an above-median target, STRATA's and Lin et al.'s rank ICs, Wong et al.'s IC and
Wolff and Echterling's accuracy, and "among them" lists examples, not all; multiplying a value by the idiosyncratic share
(a positive factor) changes no cell's state, which counts effects and groups; its citation (the L1 note's Part 5) still
holds the passage (line 2391 of v0.10). "Carried by v1.2" is history, as "Added by v1.1" is. The next step's "coverage
reported as a limit" is not added to Part 9 (AMBIGUITY 5).

## Ambiguities the rulings leave (for the fidelity review)

1. **Q3's "whatever their kind"** (C06): the item means PR-2.3's population or fitted kind ("Kind separates nothing either
   way (every mapped value is of fitted kind)"; p4-f), while PR-2.2 also says "kind" for the signal kind ("(h, kind)",
   "each signal kind k"). Carried verbatim; the fidelity review may add "(PR-2.3)".
2. **Q6's "a chosen subset"** (C08): read alone it would also place a chosen subset shown to be US large-capitalization
   stocks in class 2, where v1.2's class 0 (or class 1's developed-market large-capitalization branch) is nearer; read in
   its place it concerns sets coded as class 1's "all US stocks", as the item and C4-3 ask. Not reconciled.
3. **Labels** (C03): "ruling Q1 ... Q6 of 2026-12-10T22:53:54Z" beside the plan's Part 13 Q1 to Q7 ("Q6" is the use-case ruling
   PR-1.3 carries), and "ruling S1 ... S10 of 2026-12-10T22:53:54Z" beside PR-5.2's grades S1 to S5 and the synthesis S. The time
   stamp separates them, as it separated v1.2's "ruling R2 of 2026-12-08T04:30:09Z" from the R2 statistic; C03 names the
   labels apart.
4. **S3's "its price at a future date"** (C12): p4-a's description also names "a high or a low over a window"
   (wang2024lmu's target: the next 20 days' high and low prices); whether that is "its price at a future date" is a reading
   for part 5's protocol. **S4** is placed in PR-5.6 only ("for the stopping rule's accounting only"); PR-2.2's classes take
   H in sessions (PR-1.2a) without stating the intraday conversion.
5. **The next step's "with the coverage reported as a limit"** (C19): who reports it (line L1's note, L5's pre-registration,
   S) the ruling does not say; Part 9 is not changed (brief item 6), so L5's pre-registration lists it only if the review
   reads the ruling as requiring it there.
6. **S6's DERIVED "a review or survey backward only"** (C14) beside v1.2's "each reference and each citer" of every seed: the
   specific clause is read as limiting the general one for a review seed; the review may prefer a reconciling clause in
   v1.2's sentence instead.
7. **Departure (22)** (C04): a judgment ("Departures" below); if the review reads a budget stop as no difference from the
   plan, (22), the plan's P05 and Part 14.8's departure sentence drop together.
8. **PR-5.6's "marks 5 of the round's 17 additions"** (v1.2, unchanged): it describes part 3's `bears_on_e5` flag on part 3's
   17 round-3 additions; after part 4 round 3 holds 104 eligible additions (`prisma.json`, `stopping_rule.rounds`), and part
   3's flag, kept as a record, still marks 5 of those 17 (the L1 note's Part 1.3). No ruling touches it; no number moved.

## Departures from the plan (PR-0.7), checked ruling by ruling against plan v0.8

| Ruling | Plan text checked | Departs? |
| --- | --- | --- |
| Q1 | Part 1.2: "the setting-distance order" the pre-registration fixes (PR-0.7 (5): setting classes are the pre-registration's own) | no |
| Q2 | Part 10, T3.5: "the return's sign, scored by hit rate against the majority class with its own test, not by R2"; Part 1.2: "each metric's mapping to daily single-stock R2" | no: T3.5 scores L5's own forecasts, and its "majority class" agrees; PR-2.3's mappings are the pre-registration's own (PR-0.7 (5)) |
| Q3 | none (PES and its counted effect are the pre-registration's own: PR-0.7 (3), (5)) | no |
| Q4 | none (as Q3) | no |
| Q5 | Part 6's screen items ("look-ahead, survivorship, tuning on the test period, costs ignored, the number of trials") | no: revised values and sample-wide filters are look-ahead |
| Q6 | Part 1.2's setting-distance order (as Q1) | no |
| S1 | Part 6: "Eligibility is fixed before searching: the setting ..., the evidence types admitted, and a methodological screen"; Part 1.2's E5 row ("out-of-sample nulls") | no: the plan does not define an out-of-sample evaluation; S1 reads PR-5.1's words (post hoc, as v1.1's (m) and v1.2's bearing were, with no departure) |
| S2 | Part 6's eligibility ("the setting (asset class, horizon, universe, period)") | no: a horizon never stated is not shown within the setting |
| S3 | Part 6's RQ4 and Part 1.2's E5 row (returns) | no: a future price of an equity whose current price is known is a return target |
| S4 | PR-1.2a's sessions; Part 10's T3.5 (a month of 22 days: PR-0.7 (1) already) | no |
| S5, S6, S9 | Part 6: "Backward and forward snowballing by Wohlin's procedure"; its stopping rule as v0.8 aligned it to (21) | no: they say which round a record, an addition and a seed belong to, which the plan leaves to the pre-registration |
| S7 | none (no text) | no |
| S8 | as S3 | no |
| S10 | Part 6: "each round complete or complete within its stated keyword filters" (as aligned to (21)) | no: it states when a filtered set counts toward "complete within its filters", which the plan leaves to PR-5.6 |
| Line L1's next step | Part 6: "Snowballing stops when two consecutive rounds add no eligible source bearing on E5 or PES, each round complete or complete within its stated keyword filters (the pre-registration's PR-5.6 and PR-0.7 (21))" (v0.5: "Snowballing stops when two rounds add no eligible source."); Part 4.2's phases (L1 in Phase 1; L2, then L5's pre-registration, in Phase 2); Part 10: "L5's own file is written in Phase 2, with those results in hand" | YES against Part 6: line L1 ends its search after one budgeted part whatever the rule's state, where Part 6 stops snowballing when the rule is met: PR-0.7 (22) (C04) and Part 6 aligned in v0.9 (plan_v0_9.md, P05). Part 4.2 and Part 10 are not contradicted: L5's pre-registration still follows line L1 (after its part 5) and L2, with L1's results in hand. JUDGMENT for the fidelity review: the plan never makes L5's pre-registration wait for the rule (V12-8), so a reader may count a budget stop as no difference; then (22), P05 and Part 14.8's departure sentence drop together. |

## Numbers (brief item 7)

No ruling moves a number. `build_draft.py` requires every number of each old span to survive in its new span; the only
number an old span loses is C02's plan version (v0.8 to v0.9, bookkeeping). Numbers the new spans add are dates and times
of rulings, rule, item and departure numbers (PR-0.5, PR-2.2, PR-2.3, PR-5.6, Q1 to Q6, S1 to S10, (22)), v1.2's sha256,
and, in carried texts, the ruled texts' own numbers: Q1's classes and factors (class 2 within a factor 2, class 3 within a
factor 4: v1.2's own tolerances), Q6's class 1 and class 2, S2's "factor 4" (PR-2.2's), and the next step's "about 4 hours"
and "round 5" (the row's). None restates or changes a v1.2 value. v1.2's PR-5.6 quotes no per-round count of the rule's
state; its "5 of the round's 17 additions" lies outside every changed span (AMBIGUITY 8). (`build_report.json`,
`numbers_check`.)

## Considered and left unchanged

- The header's "Plan of record ... (v0.5)": left as v1.1 and v1.2 left it (V12-6: PR-0.7 quotes the plan before its
  alignment; (22) describes the plan's Part 6 in words true of v0.5 and of v0.8).
- The header's **Review record** line (round 1 only), as v1.1's and v1.2's reviews left it.
- PR-0.2's "written with LD, L0, L1 and L2 in hand": true after line L1's part 5 (the next step).
- PR-0.3's and PR-8.1's "the sha256 of the version it was written against": no ruling touches them.
- PR-5.4 and PR-5.5: unchanged; Q1 to Q4 and Q6 change what PR-5.4 reads through PR-2.2 and PR-2.3, not its text.
- Part 9's "Added by v1.1" and "Carried by v1.2" paragraphs: history, kept (Part 9 above).
- PR-5.6's rule sentence and (21): unchanged; the next step leaves the rule as it is.

## Landing collateral (V12-7's lesson: present-tense version statements the prefix finders miss)

- The scripts: `tmp/reeval/v1_3/script_constants.txt` (the 14 that hold v1.2's sha256, their PREREG_SHA256 and
  PREREG_VERSION lines and every line naming v1.2 or v1.1 as the version they check; part 4's five 2026-12-10 scripts and
  the build, each line naming v1.2 classified HISTORICAL or PRESENT).
- The notes and the evidence directory: `tmp/reeval/v1_3/version_mentions.txt` (every line naming v1.2, or "the
  pre-registration's current version", classified PRESENT or HISTORICAL with new text for each PRESENT line).

## Per-ruling fidelity records

`build_report.json` holds, per change, the numbers lost (none but C02's v0.8) and added, and, per ruling, each carried
fragment with whether it is in the draft, attributed, and absent from v1.2:

| Ruling | Fragments | In the draft, attributed, new |
| --- | --- | --- |
| Q1 | 1 | yes |
| Q2 | 1 | yes |
| Q3 | 1 | yes |
| Q4 | 1 | yes |
| Q5 | 2 | yes |
| Q6 | 1 | yes |
| S2 | 1 | yes |
| S10 | 1 | yes |
| S3 | 1 | yes |
| S4 | 1 | yes |
| S5 | 1 | yes |
| S6 | 1 | yes |
| S8 | 1 | yes |
| S1 | 1 | yes |
| S9 | 2 | yes |
| NEXT | 2 | yes |

Numbers lost per change: {"C02": {"0.8": 1}}.

## Corrections by the fidelity review (lane V13)

- **V13-1 (C12, S3)**: the item's question and p4-a's reading, both adopted, name a high or a low over a window
  (wang2024lmu's target, which candidate A keeps bearing); p4-a's candidate text, "its price at a future date",
  does not plainly cover it, so the carried text gains "or its high or low over a window" (the item's own words).
- **V13-2 (C06, Q3)**: "whatever their kind" is PR-2.3's kind, fitted or population (the item: "Kind separates
  nothing either way (every mapped value is of fitted kind)"; p4-f); R4 already compares effects at one signal
  kind, so the attribution names PR-2.3's.
- **V13-3 ("Already v1.2's", S9's key aliases; C17's note)**: v1.2 does not say that keys under which one report
  was kept are one record (no deduplication or alias appears in v1.2, `protocol.md` or `protocol_part3.md`; only
  `protocol_part4.md` P4-5 (g) says "after the build's duplicate detection and key aliases"). The aliases carry no
  text because the ruling gives them none, S9's recommended answer reading each correction as the count following
  the unchanged protocol, not because v1.2's words hold them. S7's reading and the no-hit query are v1.2's words.
