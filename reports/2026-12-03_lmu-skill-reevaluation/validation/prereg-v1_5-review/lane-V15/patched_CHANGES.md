# Pre-registration v1.5 DRAFT -- every change from v1.4

Written 2026-12-13 (UTC) by the v1.5 drafter, lane D5's third run (brief `tmp/reeval/briefs/PREREG_V1_5_DRAFT.md`, with
`PREREG_V1_5_DRAFT_RESTART.md` and `PREREG_V1_5_DRAFT_RESTART3.md`). v1.4 is
`reports/2026-12-03_lmu-skill-reevaluation/preregistration_phase1.md`, sha256 `03cfac6505d317ad080b85c3726694509e43f56f7d5bafd4e8f21ff0239414ed` (frozen copy:
`tmp/reeval/v1_5/frozen/prereg_v1_4.md`). The draft is `tmp/reeval/v1_5/preregistration_phase1_v1_5_DRAFT.md`; its
exact byte diff from v1.4 is `tmp/reeval/v1_5/v1_4_to_v1_5_DRAFT.diff`.

**How the draft was made, and what proves it.** `tmp/reeval/v1_5/build_draft.py` holds every change below as data (old
text, new text, ruling, post hoc label, notes), requires each old text to occur exactly once, applies them in order,
then undoes them in reverse order and requires the result to equal v1.4 byte for byte: no byte outside the listed
spans moved, so v1.4's British spellings outside them are untouched (`build_report.json`: `inversion_gives_v1_4`).
It derives each carried ruling's words from the frozen `RULINGS_NEEDED.txt` itself (sha256 `7f08de912a6b972d...`: S2's,
S3's and S4's candidate A), drops only each Text's locator and final period, and requires each in the draft whole with
its attribution and time, and absent from v1.4 (`fidelity_self_check`: 3 rulings, all found). It checks
that the log's two rows of 2026-12-12T04:26:35Z name the candidates carried and say that S1 and S9 need no text
(`choice_check`), that S1's and S9's chosen candidates read "Text: none needed", that PR-2.2's kinds read R1, S3,
the specification sentence, S2, S4 and the floors in that order, and that every number of every old span survives in
its new span (`numbers_check`). The plan's changes are applied to the frozen plan v0.10 the same way (`plan_v0_11.md`).
The American-spelling check on `new_text.txt` (`spelling_check.txt`, with a control that finds four British forms) reports hits: 0 {'convert': 0, 'keep': 0, 'undecided': 0} (gated; files that quote v1.4's British text are listed there, not gated).

**Rulings carried** (verbatim in `reports/2026-12-03_lmu-skill-reevaluation/preregistration_phase1_log.md`, the two rows of 2026-12-12T04:26:35Z; the words
from `reports/2026-12-03_lmu-skill-reevaluation/validation/prereg-v1_5-rulings/RULINGS_NEEDED.txt`): S1 ("Every part (Recommended)"), S2 and S3 ("Both as applied
(Recommended)"), S4 ("Market-wide as well (Recommended)") and S9 with lane K8's K8-4 ("Both class 0 (Recommended)").
Each confirms line L1's re-edit as applied, so the catalog does not change. All post hoc (PR-0.5): asked at 04:21:13Z
(the log's row) after line L1's catalog as re-edited (juniper-ml#2949) and its counts four ways had been read. These
S1 to S4 and S9 are neither the items S1 to S10 of 2026-12-10T22:53:54Z that v1.3 and v1.4 carry (in PR-5.1 and
PR-5.6) nor PR-5.2's grades S1 to S5 (COMMON_RULES_S9.md's naming note); each is cited with its time. v1.5 carries the texts
of S2, S3 and S4 (candidate A of each) in PR-2.2 and nothing else that changes a rule: the header's bookkeeping (C01 to
C03) is what the brief asks for, and C07 is a DERIVED carry item in Part 9 (below).

**Documents cited below by role** (each role names one file):

- "the log": `reports/2026-12-03_lmu-skill-reevaluation/preregistration_phase1_log.md`; "RULINGS_NEEDED.txt": `reports/2026-12-03_lmu-skill-reevaluation/validation/prereg-v1_5-rulings/RULINGS_NEEDED.txt`;
- "the plan": `notes/JUNIPER_2026-12-03_JUNIPER-RECURRENCE_LMU-SKILL-STUDY-REEVALUATION-PLAN.md` (v0.10, sha256 `97bf112b7639b816...`; its changes: `tmp/reeval/v1_5/plan_v0_11.md`);
- "the L1 note": `notes/JUNIPER_2026-12-03_JUNIPER-RECURRENCE_LMU-AND-EQUITIES-FORECASTING-LITERATURE-REVIEW.md` (v0.13);
- "protocol.md" (section 1, the kinds and classes) and "protocol_part5.md" (P5-1): `reports/2026-12-03_lmu-skill-reevaluation/l1/protocol.md`,
  `reports/2026-12-03_lmu-skill-reevaluation/l1/protocol_part5.md`;
- "lane K8" (K8-n): `reports/2026-12-03_lmu-skill-reevaluation/validation/l1-reedit-s8/lane-K8/findings.txt`;
- "lane V14" (V14-n): `reports/2026-12-03_lmu-skill-reevaluation/validation/prereg-v1_4-review/lane-V14/findings.txt`;
- "the catalog": `reports/2026-12-03_lmu-skill-reevaluation/l1/catalogue.json` (read-only: ids, kinds, metrics; no value);
- "the handoff": `prompts/thread-handoff_automated-prompts/HANDOFF_2026-12-12_lmu-reeval-s8-prereg-v1-4-and-catalog-reedit-landed-rulings-confirmed-prereg-v1-5-and-l5-prereg-next.md`.

## Changes by section and ruling

| Section | Changes | Count | What |
| --- | --- | --- | --- |
| Header | C01, C02, C03 | 3 | version bookkeeping (brief item 4) |
| PR-0.7 | none | 0 | unchanged: no ruling departs from the plan v0.10 (brief item 3; the departures table below) |
| PR-2.2 | C04, C05, C06 | 3 | S3 (an index's own past), S2 (a median's kinds), S4 (a pooled statistic's kinds) |
| Part 9 | C07 | 1 | C3-16's question widened to a market-wide median (DERIVED from S4; brief item 5) |
| All | C01 to C07 | 7 | S2, S3 and S4 each carried once; S1 and S9 none (no text: rows N1 and N2); bookkeeping 3; DERIVED 1 |

By ruling: S2 C05; S3 C04; S4 C06 (and C07, DERIVED); S1 and S9 none (N1, N2); bookkeeping C01 to C03.

## The change table

| Id | Section | Old text (v1.4) | New text (v1.5 draft) | Ruling | Post hoc | Adaptation, reconciliation or DERIVED notes |
| --- | --- | --- | --- | --- | --- | --- |
| C01 | Header: version line | **Version**: v1.4 -- the Phase-1 pre-registration of record: v1.3 (v1.2 (v1.1 (v1.0, after review round 1 (three lanes) and a second look (two lanes), pushed 2026-12-03, amended by the Overtoad's rulings of 2026-12-04T01:35:00Z, 07:21:04Z and 2026-12-05T10:01:10Z and checked by a one-lane fidelity review, pushed 2026-12-07) amended by the Overtoad's rulings of 2026-12-08T04:30:09Z (R1 to R12, and PR-5.6's stopping rule scoped) and checked by a one-lane fidelity review, pushed 2026-12-10) amended by the Overtoad's rulings of 2026-12-10T22:53:54Z (items Q1 to Q6 and S1 to S10 of the candidate texts ruled on, and line L1's next step) and checked by a one-lane fidelity review, pushed 2026-12-11) amended by the Overtoad's rulings of 2026-12-11T22:32:51Z (items R1 to R4 and A1 to A5 of the candidate texts ruled on), verbatim in the log (Part 10), and checked by a one-lane fidelity review; it binds from its push (PR-0.3, PR-0.5). | **Version**: v1.5 -- the Phase-1 pre-registration of record: v1.4 (v1.3 (v1.2 (v1.1 (v1.0, after review round 1 (three lanes) and a second look (two lanes), pushed 2026-12-03, amended by the Overtoad's rulings of 2026-12-04T01:35:00Z, 07:21:04Z and 2026-12-05T10:01:10Z and checked by a one-lane fidelity review, pushed 2026-12-07) amended by the Overtoad's rulings of 2026-12-08T04:30:09Z (R1 to R12, and PR-5.6's stopping rule scoped) and checked by a one-lane fidelity review, pushed 2026-12-10) amended by the Overtoad's rulings of 2026-12-10T22:53:54Z (items Q1 to Q6 and S1 to S10 of the candidate texts ruled on, and line L1's next step) and checked by a one-lane fidelity review, pushed 2026-12-11) amended by the Overtoad's rulings of 2026-12-11T22:32:51Z (items R1 to R4 and A1 to A5 of the candidate texts ruled on) and checked by a one-lane fidelity review, pushed 2026-12-12) amended by the Overtoad's rulings of 2026-12-12T04:26:35Z (items S2 to S4 of the candidate texts ruled on, and items S1 and S9 confirmed with no text), verbatim in the log (Part 10), and checked by a one-lane fidelity review; it binds from its push (PR-0.3, PR-0.5). | Brief item 4 (the version line); PR-0.5 (a change after the push is a new version) | no (records the version) | v1.4's own description is nested as v1.4 nested v1.3's (v1.4 pushed 2026-12-12: the log's "2026-12-12 (push)" row; juniper-ml#2946, merged 2026-12-12T03:32:17Z: the session-8 handoff's Done table). "items S2 to S4 of the candidate texts ruled on" follows v1.4's "items R1 to R4 and A1 to A5 of the candidate texts ruled on"; "and items S1 and S9 confirmed with no text" follows v1.3's "and line L1's next step" (a ruling carried with no candidate text) and the brief's words. The time stamp and C03's clause tell these S1 to S4 and S9 from the items S1 to S10 of 2026-12-10T22:53:54Z named in the same line. The rest of the line (PR-1.3 ratified; each post hoc change labeled where made) stays true and is unchanged. One long header line, as v1.4 keeps it. |
| C02 | Header: sha256 line | in the plan's v0.10 and in the arc's running log (`tmp/reeval/RUNNING_LOG.md`). v1.0's sha256 was `8f1612320afbaa089b0b53ef1fe1ab3e5683ddc86a1236b2d9f50483c57e44ba`, v1.1's `705b5d9e6f39e8851c62e477bc611dd331ff22108c1301ffb6090b83b13bcf2d`, v1.2's `0058f7707d827d9c2897017e100d0f00a71f18707eb19877bc15fc1926800fb7`, and v1.3's `05304d7e9b6e471806c21810c4016af0f034219266483d5d8620d4faf69c859b`. | in the plan's v0.11 and in the arc's running log (`tmp/reeval/RUNNING_LOG.md`). v1.0's sha256 was `8f1612320afbaa089b0b53ef1fe1ab3e5683ddc86a1236b2d9f50483c57e44ba`, v1.1's `705b5d9e6f39e8851c62e477bc611dd331ff22108c1301ffb6090b83b13bcf2d`, v1.2's `0058f7707d827d9c2897017e100d0f00a71f18707eb19877bc15fc1926800fb7`, v1.3's `05304d7e9b6e471806c21810c4016af0f034219266483d5d8620d4faf69c859b`, and v1.4's `03cfac6505d317ad080b85c3726694509e43f56f7d5bafd4e8f21ff0239414ed`. | Brief item 4 (v1.5's own sha256 cannot appear in its bytes: where it is recorded, with the plan's v0.11; v1.4's beside v1.3's, v1.2's, v1.1's and v1.0's) | no | "recorded outside them as v1.0's was", the sidecar and "this version's row of the log" kept: still true. The running log must hold v1.5's full sha256 at the push (the pre-push lane P8's P8-3: v1.4's was held only as a prefix until a line was appended). |
| C03 | Header: owner rulings | The rulings of 2026-12-04, 2026-12-05, 2026-12-08, 2026-12-10 and 2026-12-11 that this version carries are verbatim in the log, `preregistration_phase1_log.md` (Part 10), and the candidate texts ruled on at 2026-12-08T04:30:09Z, 2026-12-10T22:53:54Z and 2026-12-11T22:32:51Z, whose words it carries, in `reports/2026-12-03_lmu-skill-reevaluation/validation/prereg-v1_2-rulings/RULINGS_NEEDED.txt`, in `reports/2026-12-03_lmu-skill-reevaluation/validation/prereg-v1_3-rulings/RULINGS_NEEDED.txt` (its items Q1 to Q6 and S1 to S10, labels distinct from the plan's Part 13 questions and from PR-5.2's grades S1 to S5), with part 4's texts for S1 to S10 beside it in `proposed_prereg_note_part4.txt`, and in `reports/2026-12-03_lmu-skill-reevaluation/validation/prereg-v1_4-rulings/RULINGS_NEEDED.txt` (its items R1 to R4 and A1 to A5, labels distinct from the rulings R1 to R12 of 2026-12-08T04:30:09Z). | The rulings of 2026-12-04, 2026-12-05, 2026-12-08, 2026-12-10, 2026-12-11 and 2026-12-12 that this version carries are verbatim in the log, `preregistration_phase1_log.md` (Part 10), and the candidate texts ruled on at 2026-12-08T04:30:09Z, 2026-12-10T22:53:54Z, 2026-12-11T22:32:51Z and 2026-12-12T04:26:35Z, whose words it carries, in `reports/2026-12-03_lmu-skill-reevaluation/validation/prereg-v1_2-rulings/RULINGS_NEEDED.txt`, in `reports/2026-12-03_lmu-skill-reevaluation/validation/prereg-v1_3-rulings/RULINGS_NEEDED.txt` (its items Q1 to Q6 and S1 to S10, labels distinct from the plan's Part 13 questions and from PR-5.2's grades S1 to S5), with part 4's texts for S1 to S10 beside it in `proposed_prereg_note_part4.txt`, in `reports/2026-12-03_lmu-skill-reevaluation/validation/prereg-v1_4-rulings/RULINGS_NEEDED.txt` (its items R1 to R4 and A1 to A5, labels distinct from the rulings R1 to R12 of 2026-12-08T04:30:09Z), and in `reports/2026-12-03_lmu-skill-reevaluation/validation/prereg-v1_5-rulings/RULINGS_NEEDED.txt` (its items S1 to S4 and S9, labels distinct from the items S1 to S10 of 2026-12-10T22:53:54Z and from PR-5.2's grades S1 to S5). | Brief item 4 (the owner-rulings line: 2026-12-12 added; the candidate texts, its items S1 to S4 and S9) | no | ADAPTATION: v1.4's last list member's "and in" becomes "in" and the new member takes ", and in" (list joining only). DERIVED wording from the brief ("labels distinct from the items S1 to S10 of 2026-12-10T22:53:54Z and from PR-5.2's grades S1 to S5"), in v1.4's style (its clauses telling Q1 to Q6 and S1 to S10, and R1 to R4 and A1 to A5, from earlier labels). The S-labels collide twice: v1.4 carries "ruling S1 of 2026-12-10T22:53:54Z" (PR-5.1) and S2 to S10 of that time (PR-5.6), and PR-5.2 grades S1 to S5; every new citation carries its time ("ruling S2 of 2026-12-12T04:26:35Z"), as the brief and COMMON_RULES_S9.md's naming note ask. "whose words it carries" covers the file whose S2, S3 and S4 Texts v1.5 carries; S1 and S9 carry none (the version line, C01). |
| C04 | PR-2.2, the signal kinds (S3, after R1) | well (ruling R1 of 2026-12-11T22:32:51Z, post hoc: PR-0.5); a specification enters every kind | well (ruling R1 of 2026-12-11T22:32:51Z, post hoc: PR-0.5); an index's own past is its own lagged returns or prices, or signals computed from its own prices or volume; a realized variance or volatility used as a risk predictor is not (ruling S3 of 2026-12-12T04:26:35Z, post hoc: PR-0.5); a specification enters every kind | S3 of 2026-12-12T04:26:35Z ("Both as applied (Recommended)"): candidate A's Text | yes (post hoc: PR-0.5) | ADAPTATION: the locator prefix of the Text ("PR-2.2: ": where to place it, not words to carry) dropped; the Text's final period becomes the attribution and the kinds' list's "; "; first letter kept lower case (mid-list). Placed right after R1's attribution, whose "an index's own past" it defines (brief item 1: "S3 defines 'an index's own past'"). The Text's own internal semicolon is kept: its second clause ("a realized variance or volatility used as a risk predictor is not") completes its first ("is not" an index's own past). Lines 428 to 430 of v1.4 (R1's attribution, "a specification enters every kind its predictors belong to" and the floors) are rewrapped as one paragraph with C05 and C06 (three adjacent pieces of v1.4's bytes, none overlapping); v1.4's words in them are unchanged and they hold no British form. No reconciliation: S3 narrows only what counts as an index's own past (R1's own-ticker route for it); a realized variance used as a risk predictor of an index's return keeps v1.4's market-wide kind ("predictors of the market's or an index's return"), so no route v1.4 keeps is removed. v1.4 never said a realized variance is an index's own past. Routes left as they are: R1's own-ticker kind for a stock's and a fund's own past (S3's words name an index only: AMBIGUITY 1), the market-wide kind, the cross-sectional kind, and PR-1.2c's U3 target ("realised variance from daily returns", a target, not a predictor; its British form untouched). |
| C05 | PR-2.2, the signal kinds (S2, after "a specification enters every kind its predictors belong to") | its predictors belong to; | its predictors belong to; a median over a source's specifications enters every kind any of them belongs to (ruling S2 of 2026-12-12T04:26:35Z, post hoc: PR-0.5); | S2 of 2026-12-12T04:26:35Z ("Both as applied (Recommended)"): candidate A's Text | yes (post hoc: PR-0.5) | ADAPTATION: the locator prefix of the Text ("PR-2.2: ": where to place it, not words to carry) dropped; final period replaced by the attribution and "; "; lower case mid-list. Placed beside its sibling, v1.4's "a specification enters every kind its predictors belong to" (brief item 1). No reconciliation, checked against: PR-2.2's "One effect per source per (h, k): the source's headline out-of-sample specification, or the median over its reported specifications if it names no headline" (the median is taken over the source's reported specifications, all of them, and S2 says which kinds it enters: the candidate B it rejected would have restricted it); "A source's median over its reported specifications is taken over the specifications' R2 values, each mapped by PR-2.3 first, with its sign" (ruling R5 of 2026-12-08T04:30:09Z: unchanged); the registered-hypotheses sentence ("its registered hypotheses being the specifications that median is taken over (rulings R1 and R5)": unchanged); and PR-5.2's S2-grade sentence ("Where PR-2.2 counts the median over a source's reported specifications, S2 grades every specification the median is taken over": the grade S2 still reads every specification the median is taken over, whatever kinds it enters). Routes left as they are: a headline specification counts as v1.4 says (S2's text concerns a median only); a specification's own kinds (v1.4's sentence beside it). Label: "ruling S2 of 2026-12-12T04:26:35Z" is neither PR-5.2's grade S2 nor ruling S2 of 2026-12-10T22:53:54Z (PR-5.6's never-stated horizon); the time stamp separates them. |
| C06 | PR-2.2, the signal kinds (S4, before "each kind's floor is") | each kind's floor is T1.2's single-ticker in-span arm, its pooled idiosyncratic arm and its pooled common arm, in that order): | a statistic pooled over individual stocks and index funds, each member's own past its predictor, enters own-ticker and market-wide (ruling S4 of 2026-12-12T04:26:35Z, post hoc: PR-0.5); each kind's floor is T1.2's single-ticker in-span arm, its pooled idiosyncratic arm and its pooled common arm, in that order): | S4 of 2026-12-12T04:26:35Z ("Market-wide as well (Recommended)"): candidate A's Text | yes (post hoc: PR-0.5) | ADAPTATION: the locator prefix of the Text ("PR-2.2: ": where to place it, not words to carry) dropped; final period replaced by the attribution and "; "; lower case mid-list. Placed after S2, with the other statements of which kinds a statistic enters, before the floors. No reconciliation: S4's "enters own-ticker and market-wide" carries no "only" (candidate B's text, rejected, had one), and v1.4's "a specification enters every kind its predictors belong to" stands beside it, so a pooled statistic that ranks its members against one another on a date keeps the cross-sectional kind (v1.4's definition: "characteristics ranking stocks against one another on a date"), as line L1's catalog codes Feng et al.'s three (cross-sectional, own-ticker and market-wide) and the Overtoad confirmed as applied. Checked against ruling Q1 of 2026-12-10T22:53:54Z ("A statistic computed over a cross-section that mixes individual stocks with portfolios, funds or indexes takes the farthest class any of its members would take"): no conflict; Q1 sets the class (the catalog codes Feng et al.'s universe "portfolio": class 2 within a factor 2, class 3 within 4), S4 the kinds. Routes left as they are: the cross-sectional kind (above), Q1's farthest class, R1's kinds, and PR-2.3's mapping of a mean of per-date cross-sectional ICs ("(kind k cross-sectional)", read as naming the target's kind, as v1.4's own-ticker cells already hold such R2s: Part 9's C3-16; AMBIGUITY 3). |
| C07 | Part 9 (C3-16 widened to a market-wide median; DERIVED from S4) | (`notes/JUNIPER_2026-12-07_JUNIPER-RECURRENCE_LMU-KNOWN-GOOD-IMPLEMENTATION-COMPARISON.md`, Parts 6 and 11). --- ## 10. | (`notes/JUNIPER_2026-12-07_JUNIPER-RECURRENCE_LMU-KNOWN-GOOD-IMPLEMENTATION-COMPARISON.md`, Parts 6 and 11). Widened by v1.5, as a carry item and not a ruling: C3-16's question also concerns a market-wide median holding such an effect, Feng et al.'s three mean cross-sectional rank ICs being market-wide (ruling S4 of 2026-12-12T04:26:35Z, post hoc: PR-0.5). --- ## 10. | DERIVED from S4 of 2026-12-12T04:26:35Z (brief item 5: "check its carry items (C3-16 among them) against S2 to S4") | yes (post hoc: PR-0.5) | DERIVED (no candidate text; for the fidelity review). v1.2's carry item C3-16 asks "which value an own-ticker median takes for an effect whose mapped R2 is that of the cross-sectionally demeaned target ... the value as mapped or that value multiplied by the target's idiosyncratic share". S4's text puts Feng et al.'s three mean cross-sectional rank ICs (feng-ta-rankic-5d, -10d and -20d, each such an R2) into the market-wide kind, where line L1's catalog as re-edited holds no other such effect (a read-only check of catalogue.json: of the 35 effects whose mapping carries r2_raw_return_equivalent or whose metric is a hit rate on a demeaned target, 19 are own-ticker and exactly these 3 market-wide). Left as worded, C3-16 would state the question narrower than the coding S4 confirms (lane V14's V14-2 class), and L5's pre-registration would meet it in market-wide cells without a carry item naming it. Fewest words: one sentence after the v1.2 paragraph (the paragraph "Carried by v1.2" keeps v1.2's bytes, as v1.4 kept them), attributed to S4 with its time. It changes no rule, moves no number and decides nothing (multiplying by a positive share moves no cell's state: C3-16's own clause). S2 and S3 add nothing to C3-16 (S2's twelve medians and S3's Guo and Savickas are R2s against the historical mean). If the review prefers Part 9 unchanged, drop C07: the question then stays implicit in PR-2.2's "PES_h,k values" that L5's pre-registration must fix. |
| N1 | none (no text) | none | none | S1 of 2026-12-12T04:26:35Z ("Every part (Recommended)"): candidate A, "Text: none needed (v1.4 as written)" | yes (confirmed; no text) | already v1.4's words: the sentences carrying the rulings of 2026-12-11T22:32:51Z (PR-2.2's R1 and R4, PR-2.3's R3, PR-5.2's R2, PR-5.1's A2, PR-5.6's A1) hold no clause limiting them to the entries the candidate texts named or to part 5's, and a rule reaches every entry it describes (v1.4's log row: R4's "candidate text carries no clause on like entries, a rule reaching every entry it describes"); PR-0.5 labels each such use post hoc. No later part needs a statement: L5's pre-registration reads line L1's catalog as re-edited in every part (way (iv) of l1/determinability.json, rulings_s8_counts_four_ways), which already applies them so. S1's optional clarifying sentence was not chosen as text (the log's row: "No text is needed"). |
| N2 | none (no text) | none | none | S9 of 2026-12-12T04:26:35Z with lane K8's K8-4 ("Both class 0 (Recommended)"): candidate A, "Text: none needed." | yes (confirmed; no text) | already v1.4's words: R4's sentence makes class 0's stocks "a large-capitalization index's full membership over time or the broad universe's large-capitalization segment", with no point-in-time condition (candidate B, rejected, would have added one), and moves only "a chosen subset of them" to class 2: Fons et al.'s universe (all S&P 500 constituents, about 500 a day over 1990 to 2018) is the index's membership over time as the source states it, and Martin and Wagner's option-data coverage gap is a gap in data, not a subset they chose; whether lists were point in time is survivorship, which PR-5.2's S3 grades ("survivorship handled (a universe fixed ex ante, or delistings included)"). No later part needs a statement: PR-5.4 reads classes 0 and 1 from the catalog's coding. protocol_part5.md's P5-1 (Q6 bullet: "S&P 500 constituents point in time, or delistings included") is part 5's coding rule, which yields to the pre-registration by its own line 18. |

## Adaptations (every one; each only what joining needs)

- **Locator prefixes dropped** (C04 to C06): each Text opens with where it goes ("PR-2.2: "); the prefix is placement, not
  words to carry (lane D4 did the same for R1 to R4's texts: `tmp/reeval/v1_4/CHANGES.md`, its Adaptations).
- **Final periods replaced** by each placement's attribution, "(ruling Sn of 2026-12-12T04:26:35Z, post hoc: PR-0.5)", then the kinds'
  list's "; " separator. First letters kept lower case: each text joins the kinds' parenthesis mid-list, as R1's does.
- **S3's internal semicolon kept** (C04): its second clause completes its first inside the list ("... is not").
- **Placement** (C04 to C06): S3 after R1's attribution (it defines R1's "an index's own past"); S2 after v1.4's "a
  specification enters every kind its predictors belong to" (its sibling); S4 after S2 (both say which kinds a statistic
  enters), before the floors. v1.4's lines 428 to 430 are rewrapped as one paragraph (at most 118 columns, no attribution
  broken), cut into three adjacent pieces so that each change's old text is v1.4's own bytes and no two overlap; they
  hold no British form.
- **C03's list join**: v1.4's last member's "and in" becomes "in" and the new member takes ", and in".
- **C07's placement**: a sentence of its own after Part 9's v1.2 paragraph, so that the paragraph "Carried by v1.2" keeps
  its bytes and the widening's provenance (v1.5, after S4) is its own.

## Reconciliations

None was needed: no carried text contradicts a v1.4 sentence, so the texts are verbatim but for the adaptations above.
Each was checked against every v1.4 sentence it touches (brief item 1), and none removes a route v1.4 keeps (lane V14's
V14-1 lesson):

1. **S3** against R1's own-ticker and market-wide sentence: S3 says what "an index's own past" is; it narrows R1's
   own-ticker route for an index to its own lagged returns or prices and signals from its own prices or volume. A
   realized variance used as a risk predictor of an index's return keeps v1.4's market-wide kind ("predictors of the
   market's or an index's return"). v1.4 never said a realized variance is an index's own past. Routes left: the
   market-wide kind, the cross-sectional kind, R1's own-ticker kind for a stock's and a fund's own past.
2. **S2** against PR-2.2's "One effect per source per (h, k): ... the median over its reported specifications if it
   names no headline", "A source's median over its reported specifications is taken over the specifications' R2
   values" (ruling R5 of 2026-12-08T04:30:09Z), the registered-hypotheses sentence and PR-5.2's grade-S2 sentence ("S2 grades
   every specification the median is taken over"): the median is still taken over all of the source's reported
   specifications and graded on each; S2 says which kinds it enters. Routes left: a headline specification's counting,
   a specification's own kinds.
3. **S4** against the cross-sectional kind's definition ("characteristics ranking stocks against one another on a
   date") and ruling Q1 of 2026-12-10T22:53:54Z's farthest-class sentence: S4's "enters own-ticker and market-wide" carries no
   "only" (candidate B's text had one), and v1.4's "a specification enters every kind its predictors belong to" stands
   beside it, so a pooled statistic that ranks its members keeps the cross-sectional kind, as the catalog codes Feng et
   al.'s three (all three kinds); Q1 still gives its class (farthest member: class 2 within a factor 2, 3 within 4).
   Routes left: the cross-sectional kind, Q1's class, R1's kinds.

## DERIVED texts (no candidate text; for the fidelity review)

1. **C07** (Part 9): "Widened by v1.5, as a carry item and not a ruling: C3-16's question also concerns a market-wide median holding such an effect, Feng et al.'s three mean cross-sectional rank ICs being market-wide (ruling S4 of 2026-12-12T04:26:35Z, post hoc: PR-0.5)." (in lane V15's words, its V15-1: the DRAFT's "which holds such effects" read as if one median held all three) The reason and the alternative are in C07's row: S4's
   text puts the only market-wide effects whose mapped R2 is that of the cross-sectionally demeaned target (Feng et
   al.'s three; the catalog, read-only) into market-wide medians, the question C3-16 carries for own-ticker medians.
2. **C03's clause** "labels distinct from the items S1 to S10 of 2026-12-10T22:53:54Z and from PR-5.2's grades S1 to S5" (header only), in the brief's words.

No rule text is DERIVED: S1 and S9 need none (rows N1 and N2; the next section).

## S1 and S9: no text (brief: "check whether v1.4's words already say what each confirms ... Expect none")

- **N1, S1 of 2026-12-12T04:26:35Z ("Every part (Recommended)"): candidate A, "Text: none needed (v1.4 as written)"**: already v1.4's words: the sentences carrying the rulings of 2026-12-11T22:32:51Z (PR-2.2's R1 and R4, PR-2.3's R3, PR-5.2's R2, PR-5.1's A2, PR-5.6's A1) hold no clause limiting them to the entries the candidate texts named or to part 5's, and a rule reaches every entry it describes (v1.4's log row: R4's "candidate text carries no clause on like entries, a rule reaching every entry it describes"); PR-0.5 labels each such use post hoc. No later part needs a statement: L5's pre-registration reads line L1's catalog as re-edited in every part (way (iv) of l1/determinability.json, rulings_s8_counts_four_ways), which already applies them so. S1's optional clarifying sentence was not chosen as text (the log's row: "No text is needed").

- **N2, S9 of 2026-12-12T04:26:35Z with lane K8's K8-4 ("Both class 0 (Recommended)"): candidate A, "Text: none needed."**: already v1.4's words: R4's sentence makes class 0's stocks "a large-capitalization index's full membership over time or the broad universe's large-capitalization segment", with no point-in-time condition (candidate B, rejected, would have added one), and moves only "a chosen subset of them" to class 2: Fons et al.'s universe (all S&P 500 constituents, about 500 a day over 1990 to 2018) is the index's membership over time as the source states it, and Martin and Wagner's option-data coverage gap is a gap in data, not a subset they chose; whether lists were point in time is survivorship, which PR-5.2's S3 grades ("survivorship handled (a universe fixed ex ante, or delistings included)"). No later part needs a statement: PR-5.4 reads classes 0 and 1 from the catalog's coding. protocol_part5.md's P5-1 (Q6 bullet: "S&P 500 constituents point in time, or delistings included") is part 5's coding rule, which yields to the pre-registration by its own line 18.

## Part 9 (brief item 5)

Its carry items checked against S2 to S4. C3-16 ("which value an own-ticker median takes for an effect whose mapped
R2 is that of the cross-sectionally demeaned target, Wong et al.'s and Wolff and Echterling's among them, the value as
mapped or that value multiplied by the target's idiosyncratic share ...; no cell's state moves through it") stays true
(own-ticker cells still hold such values: 19 effects in the catalog carry own-ticker and such a mapping) and is widened
by C07 to a market-wide median holding such an effect, S4 making Feng et al.'s three market-wide. S2's twelve medians and combinations and S3's
Guo and Savickas are R2s against the historical mean (no cross-sectional IC), so neither touches C3-16; S2 and S3 ask
Part 9 for nothing else. Its T1.1 item (line L4) and the v1.1 paragraph (NF_h; J6's arm; P4 both ways) are untouched.
No ruling asks Part 9 for a new item.

## Ambiguities the rulings leave (for the fidelity review)

1. **S3 names an index only** (C04). R1 lists "(a stock, an index, a fund)"; S3's text defines "an index's own past", as its question (an index's realized variance) asked. A fund's or a portfolio's own past, and a stock's own realized variance used as a risk predictor, are not addressed by S3's words. Line L1's catalog as re-edited read a fund's and a portfolio's own past as S3 reads an index's (the L1 note v0.13, Part 5: "an index's, a fund's or a portfolio's own past (its own lagged returns or prices, its own series fed to a model, or technical signals from its own prices or volume ...)"), and the Overtoad confirmed "as applied". Adding "a fund's" or "a portfolio's" would put words in the ruling (lane V14's disposition of the same question for R1); left as the Text has it.
2. **S2's "a median" and combinations** (C05). The item's question names "a median (or a combination) over specifications"; the Text names a median only. A forecast combination over a source's specifications (hollstein-comb-dev-r2hm-21d, pap-conv-sr-d among S2's twelve) is itself a specification whose predictors are those of the specifications it combines, so v1.4's "a specification enters every kind its predictors belong to" already gives it every kind any of them belongs to. No text added.
3. **PR-2.3's "(kind k cross-sectional)" beside S4** (C06, C07). PR-2.3 maps a mean of per-date cross-sectional ICs "as the R2 of the cross-sectionally demeaned target (kind k cross-sectional)"; S4 makes Feng et al.'s three such effects enter own-ticker and market-wide. Read as an exclusive assignment of kind, the parenthetical would contradict S4, and v1.4's own coding too (own-ticker cells already held such R2s, which v1.2's C3-16 carries); read as naming the kind of target the R2 is of, both hold. No reconciliation written (it would change a sentence no ruling touches); C07 names the market-wide case for L5's pre-registration.
4. **C07 is DERIVED** (Part 9). The review may prefer Part 9 unchanged (brief item 5: "change it only where a ruling requires"); then drop C07, and the log row's and the plan's Part 14.10's clauses on it.
5. **Labels** (C03 to C07). v1.5 holds "ruling S2 of 2026-12-10T22:53:54Z" (PR-5.6: a horizon never stated), "ruling S3 of 2026-12-10T22:53:54Z" and "ruling S4 of 2026-12-10T22:53:54Z" (PR-5.6) beside "ruling S2 of 2026-12-12T04:26:35Z", "ruling S3 of 2026-12-12T04:26:35Z" and "ruling S4 of 2026-12-12T04:26:35Z" (PR-2.2, Part 9), and PR-5.2's grade S2 in the sentence on a median's specifications ("S2 grades every specification the median is taken over"), a few lines from PR-2.2's "ruling S2 of 2026-12-12T04:26:35Z" on the same medians. The time stamps separate the rulings; a grade is never written "ruling"; C03's clause names the distinction.
6. **S4's "index funds"** (C06). Feng et al.'s pool is 80 US stocks and 21 ETFs (the item's words), read as index funds. A pool that mixes stocks with funds that track no index, or with portfolios that are neither (RULINGS_NEEDED.txt's limit L9), is not addressed by S4's words; L9 stays a limit ("needed for no count").
7. **protocol_part5.md's class-0 coding** (N2). P5-1's Q6 bullet codes `us_large_cap_stocks` for "S&P 500 constituents point in time, or delistings included", narrower than v1.4's R4 sentence that S9 confirms; it binds part 5 under v1.3 and yields by its line 18 ("where it seems to differ from v1.3, v1.3 governs"). No text; the review may want the L1 note to say so where it cites P5-1.

## Departures from the plan (PR-0.7), checked ruling by ruling against plan v0.10 (brief item 3)

| Ruling | Plan text checked | Departs? |
| --- | --- | --- |
| S1 | Part 6 (eligibility "fixed before searching"; the evidence matrix's setting-distance column); Part 14.9 ("each ruling's text applied to like entries in every part") | no: the plan sets no scope for the pre-registration's rules, and its Part 14.9 already records the re-edit's scope, which S1 confirms. |
| S2 | Part 1.2 ("the statistic taken over the RQ9-screened effects in the nearest setting (not their maximum ...)"; "Its values (on the pooled design, one per signal kind, cross-sectional and market-wide: Part 10)") | no: the plan fixes the statistic across sources; a source's median over its own specifications is PR-2.2's "One effect per source per (h, k)", and the third kind is PR-0.7 (5)'s. S2 says which kinds that median enters. |
| S3 | Part 1.2's E3 row (the study's information set: "only the ticker's own price, volume and filing columns"); Part 6's RQ4 and RQ5; Part 10's T3.2 (HAR and GARCH(1,1) volatility baselines) | no: the plan defines no literature effect's "own past"; the E3 row and T3.2 concern the study's and L5's own inputs. PR-2.2's kinds are the pre-registration's (PR-0.7 (5)). |
| S4 | Part 1.2 ("one per signal kind, cross-sectional and market-wide: Part 10"); Part 10 ("Each floor is compared with the SESOI of its own kind (cross-sectional or market-wide; Part 1.2)"); Part 6 ("no monthly or index-level result reaches the daily single-stock setting unmarked") | no: the kinds are the pre-registration's (PR-0.7 (5)); a pooled statistic keeps its setting class by ruling Q1 of 2026-12-10T22:53:54Z (class 2 or 3), so it is marked; the floor comparison is PR-0.7 (3)'s, and a PES set beside a pooled arm decides nothing (PR-3.8). |
| S9 | Part 1.2's E5 row ("next-day single-stock returns of large capitalization stocks") and "the setting-distance order"; Part 6's screen item "survivorship" | no: v1.4's R4 sentence already holds the stated universe at class 0 and the screen's S3 grades survivorship, as the plan's screen item asks; no class, screen or order changes. |
| All | Part 6's stopping rule (aligned to PR-0.7 (21) and (22)); Part 10 ("L5's own file is written in Phase 2, with those results in hand"); Part 4.2's phases; Part 13; Part 5 (L0), searched for signal kinds and setting classes (it states neither) | no: no ruling changes when L5's pre-registration is written, the stopping rule or the phases, and the plan states the kinds nowhere but Part 1.2's and Part 10's two-kind sentences (S4's row). |

None departs; PR-0.7 keeps (1) to (22), and the plan's Part 6 needs no alignment.

## Numbers (brief item 6)

No ruling moves a number. `build_draft.py` requires every number of each old span to survive in its new span; the only
number an old span loses is C02's plan version (v0.10 to v0.11, bookkeeping). Numbers the new spans add are the ruling
time (2026-12-12T04:26:35Z), rule and item numbers (PR-0.5, S1 to S4, S9), version numbers and v1.4's sha256; the carried texts
hold no digit. None restates or changes a v1.4 value. (`build_report.json`, `numbers_check`.)

## Considered and left unchanged

- Every sentence of v1.4 naming a version (searched: "v1.", "v0.", "this version", "current version", "of record"):
  lines 6, 7 and 13 change (C01 to C03); line 8 ("Plan of record ... (v0.5)") and line 14 ("Review record": round 1)
  stay as v1.1 to v1.4 left them; every other hit names v1.0, v1.1, v1.2 or v0.1 as history (PR-0.3, PR-0.4, PR-1.3's
  v1.0 statistic, Part 9's "Added by v1.1" and "Carried by v1.2"). v1.4 holds no "current version" sentence.
- PR-0.7: no new departure (above). PR-0.3's and PR-8.1's "the sha256 of the version it was written against": untouched.
- PR-2.3 (the cross-sectional IC mapping, "(kind k cross-sectional)"): unchanged (AMBIGUITY 3).
- PR-3.8's arms ("the idiosyncratic arm for cross-sectional effects, the common arm for market-wide ones, each arm's floor
  also reported against the PES_h,k of its kind, which decides nothing"): unchanged; S4 adds effects to the market-wide
  PES, which still decides nothing there.
- PR-5.2 and PR-5.4: unchanged; S9 confirms, with no text, the coding PR-5.4 reads (the catalog keeps Fons et al. and
  Martin and Wagner at class 0).
- PR-1.2c's "realised variance" (a U3 target): untouched, its British form kept; S3's "realized variance" is a predictor.

## Landing collateral (P8-2's lesson: present-tense statements the prefix finders miss)

- The scripts: `tmp/reeval/v1_5/script_constants.txt` (the 14 that hold v1.4's sha256, their PREREG_SHA256 and
  PREREG_VERSION lines and every line naming v1.4 or v1.3 as the version they check; the dated line-L1 scripts and the
  build, each line naming v1.4 classified HISTORICAL or PRESENT).
- The notes and the evidence directory: `tmp/reeval/v1_5/version_mentions.txt` (every line naming v1.4, or "the
  pre-registration's current version", classified PRESENT or HISTORICAL with new text for each PRESENT line, and the
  statements the rulings of 2026-12-12T04:26:35Z make stale, with the L1 note's v0.14 status and its landing entry).

## Per-ruling fidelity records

`build_report.json` holds, per change, the numbers lost (none but C02's v0.10) and added, and, per ruling, its words
with whether they are in the draft, whole with their attribution and time, and absent from v1.4:

| Ruling | In the draft | Whole with attribution and time | Absent from v1.4 |
| --- | --- | --- | --- |
| S2 | yes | yes | yes |
| S3 | yes | yes | yes |
| S4 | yes | yes | yes |

Numbers lost per change: {"C02": {"0.10": 1}}.
