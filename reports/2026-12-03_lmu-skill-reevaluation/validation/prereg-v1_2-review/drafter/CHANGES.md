# Pre-registration v1.2 DRAFT -- every change from v1.1

Written 2026-12-09 by the v1.2 drafter, lane D (brief `tmp/reeval/briefs/PREREG_V1_2_DRAFT.md`). v1.1 is
`reports/2026-12-03_lmu-skill-reevaluation/preregistration_phase1.md`, sha256 `705b5d9e6f39e8851c62e477bc611dd331ff22108c1301ffb6090b83b13bcf2d` (frozen copy:
`tmp/reeval/v1_2/frozen/preregistration_phase1_v1_1.md`). The draft is `tmp/reeval/v1_2/preregistration_phase1_v1_2_DRAFT.md`;
its exact byte diff from v1.1 is `tmp/reeval/v1_2/v1_1_to_v1_2_DRAFT.diff`.

**How the draft was made, and what proves it.** `tmp/reeval/v1_2/build_draft.py` holds every change below as data (old
text, new text, ruling, post hoc label, notes), requires each old text to occur exactly once, applies them in order,
then undoes them in reverse order and requires the result to equal v1.1 byte for byte: no byte outside the listed
spans moved, so v1.1's British spellings outside them are untouched (`build_report.json`: `inversion_gives_v1_1`).
It parses each item's candidate-A "Text:" from the frozen `RULINGS_NEEDED.txt` (sha256 `7c92da9b0a423412...`) and
requires its words in the draft, with only the adaptations listed below, each with its attribution, and none of them
already in v1.1 (`fidelity_self_check`: R1 to R12, 15 fragments, all found). It requires every number of every old
span to survive in its new span (`numbers_check`). The plan's changes are applied to the frozen plan v0.7 the same
way (`plan_v0_8.md`). The American-spelling check on `new_text.txt` (`spelling_check.txt`, with a control that finds four British forms) reports hits: 0 {'convert': 0, 'keep': 0, 'undecided': 0}.

**Rulings carried** (verbatim in `reports/2026-12-03_lmu-skill-reevaluation/preregistration_phase1_log.md`, the four rows of 2026-12-08T04:30:09Z; the words
of R1 to R12 from `reports/2026-12-03_lmu-skill-reevaluation/validation/prereg-v1_2-rulings/RULINGS_NEEDED.txt`): R1 to R6 ("Adopt all six A"),
R7 to R10 ("Confirm all four"), R11 and R12 ("A for both"), and PR-5.6's stopping rule scoped ("Scope rule, part 4
first"). All post hoc (PR-0.5): asked after line L1's part-3 counts were read. Nothing else that changes a rule is in
v1.2: the header's bookkeeping (C01 to C03), the departure the scoped rule makes (C04) and Part 9's two carry items
(C19), which the brief asks for and which are not rules.

**Documents cited below by role** (each role names one file):

- "the log": `reports/2026-12-03_lmu-skill-reevaluation/preregistration_phase1_log.md`; "RULINGS_NEEDED.txt": `reports/2026-12-03_lmu-skill-reevaluation/validation/prereg-v1_2-rulings/RULINGS_NEEDED.txt`;
- "the plan": `notes/JUNIPER_2026-12-03_JUNIPER-RECURRENCE_LMU-SKILL-STUDY-REEVALUATION-PLAN.md` (v0.7; its changes: `tmp/reeval/v1_2/plan_v0_8.md`);
- "the L1 note": `notes/JUNIPER_2026-12-03_JUNIPER-RECURRENCE_LMU-AND-EQUITIES-FORECASTING-LITERATURE-REVIEW.md` (v0.8); "the L4 note": `notes/JUNIPER_2026-12-07_JUNIPER-RECURRENCE_LMU-KNOWN-GOOD-IMPLEMENTATION-COMPARISON.md` (v0.2);
- "protocol.md" and "protocol_part3.md" (P3-1 to P3-9): `reports/2026-12-03_lmu-skill-reevaluation/l1/protocol.md` and `reports/2026-12-03_lmu-skill-reevaluation/l1/protocol_part3.md`;
- "prisma.json": `reports/2026-12-03_lmu-skill-reevaluation/l1/prisma.json`; "the catalog": `reports/2026-12-03_lmu-skill-reevaluation/l1/catalogue.json`;
- "the handoff": `prompts/thread-handoff_automated-prompts/HANDOFF_2026-12-08_lmu-reeval-s5-l4-l1p3-landed-rulings-logged-prereg-v1-2-next.md`;
- "the proposed note" (p3-a to p3-h): `tmp/reeval/l1/proposed_prereg_note.txt`, its part-3 section;
- "the v1.1 record" (V11-n, N01): `reports/2026-12-03_lmu-skill-reevaluation/validation/prereg_v1_1_record.md`; P-5: `reports/2026-12-03_lmu-skill-reevaluation/validation/prereg-v1_1-review/prepush/findings.txt`.

## Changes by section and ruling

| Section | Changes | Count | What |
| --- | --- | --- | --- |
| Header | C01, C02, C03 | 3 | version bookkeeping (brief item 5) |
| PR-0.7 | C04 | 1 | departure (21), the scoped stopping rule (brief item 4) |
| PR-2.2 | C05, C06, C07, C08 | 4 | R9, R5, R4, R11 |
| PR-2.3 | C09, C10 | 2 | R3 (with ruling (h)), R12 (with (O1)) |
| PR-5.2 | C11, C12, C13, C14, C15, C16 | 6 | R2 (S1), R7, R1, R6, R2 (S2, with ruling (i)), R8 |
| PR-5.6 | C17, C18 | 2 | R10 (claim discipline), the stopping rule scoped (with its definitions) |
| Part 9 | C19 | 1 | two carry items for L5 (not rulings: brief item 6) |
| All | C01 to C19 | 19 | R1 to R12 each carried once (R2's two sentences in S1 and S2), the scoped rule once with its definitions |

## The change table

| Id | Section | Old text (v1.1) | New text (v1.2 draft) | Ruling | Post hoc | Adaptation or reconciliation notes |
| --- | --- | --- | --- | --- | --- | --- |
| C01 | Header: version line | **Version**: v1.1 -- the Phase-1 pre-registration of record: v1.0 (after review round 1 (three lanes) and a second look (two lanes), pushed 2026-12-03) amended by the Overtoad's rulings of 2026-12-04T01:35:00Z, 07:21:04Z and 2026-12-05T10:01:10Z, verbatim in the log (Part 10), and checked by a one-lane fidelity review; it binds from its push (PR-0.3, PR-0.5). | **Version**: v1.2 -- the Phase-1 pre-registration of record: v1.1 (v1.0, after review round 1 (three lanes) and a second look (two lanes), pushed 2026-12-03, amended by the Overtoad's rulings of 2026-12-04T01:35:00Z, 07:21:04Z and 2026-12-05T10:01:10Z and checked by a one-lane fidelity review, pushed 2026-12-07) amended by the Overtoad's rulings of 2026-12-08T04:30:09Z (R1 to R12, and PR-5.6's stopping rule scoped), verbatim in the log (Part 10), and checked by a one-lane fidelity review; it binds from its push (PR-0.3, PR-0.5). | Brief item 5 (the version line); PR-0.5 (a change after the push is a new version) | no (records the version) | The rest of the line (PR-1.3 ratified; each post hoc change labeled where made) stays true and is unchanged. |
| C02 | Header: sha256 line | in the plan's v0.7 and in the arc's running log (`tmp/reeval/RUNNING_LOG.md`). v1.0's sha256 was `8f1612320afbaa089b0b53ef1fe1ab3e5683ddc86a1236b2d9f50483c57e44ba`. | in the plan's v0.8 and in the arc's running log (`tmp/reeval/RUNNING_LOG.md`). v1.0's sha256 was `8f1612320afbaa089b0b53ef1fe1ab3e5683ddc86a1236b2d9f50483c57e44ba`, and v1.1's `705b5d9e6f39e8851c62e477bc611dd331ff22108c1301ffb6090b83b13bcf2d`. | Brief item 5 (v1.2's own sha256 cannot appear in its bytes: where it is recorded, with the plan's v0.8; v1.1's beside v1.0's) | no | "recorded outside them as v1.0's was" kept: still true, and the brief asks only for v1.1's value beside v1.0's. |
| C03 | Header: owner rulings | The rulings of 2026-12-04 and 2026-12-05 that this version carries are verbatim in the log, `preregistration_phase1_log.md` (Part 10). | The rulings of 2026-12-04, 2026-12-05 and 2026-12-08 that this version carries are verbatim in the log, `preregistration_phase1_log.md` (Part 10), and the candidate texts ruled on at 2026-12-08T04:30:09Z, whose words it carries, in `reports/2026-12-03_lmu-skill-reevaluation/validation/prereg-v1_2-rulings/RULINGS_NEEDED.txt`. | Brief item 5 (the owner-rulings line, 2026-12-08 added); names where R1 to R12's words come from | no | R1 to R12 are named only by that file and the log; the header now points at both. |
| C04 | PR-0.7 (new departure (21)) | most conservative, or a stationary block bootstrap"; post hoc (the Overtoad's ruling of 2026-12-05T10:01:10Z). | most conservative, or a stationary block bootstrap"; post hoc (the Overtoad's ruling of 2026-12-05T10:01:10Z); - (21) snowballing stops after two rounds that add no eligible source bearing on E5 or PES, each round complete or complete within its stated keyword filters (PR-5.6), where the plan's Part 6 has snowballing stop "when two rounds add no eligible source"; post hoc (the Overtoad's ruling of 2026-12-08T04:30:09Z). | Brief item 4; the scoped stopping rule (2026-12-08T04:30:09Z) departs from the plan's Part 6 ("Snowballing stops when two rounds add no eligible source.") | yes | (20)'s closing period becomes a semicolon. Every other ruling was checked against the plan (CHANGES.md, "Departures"): none departs. |
| C05 | PR-2.2, eligible effects (R9) | specification, or the median over its reported specifications if it names no headline. A headline chosen among | specification, or the median over its reported specifications if it names no headline. A source that registers several primary hypotheses and names none as its headline counts the median over them; a hypothesis it later reports as replicated is not thereby its headline (ruling R9 of 2026-12-08T04:30:09Z, post hoc: PR-0.5). A headline chosen among | R9 (2026-12-08T04:30:09Z, "Confirm all four"): candidate A | yes (post hoc: PR-0.5) | ADAPTATION: the locator prefix of the Text (where to place it, not words to carry) dropped ("PR-2.2: "); first letter capitalized to start a sentence; placed after the sentence it specifies (the median where a source names no headline). Each R sentence starts its own line, so v1.1's "A headline chosen among" moves to the next line (no word changes). AMBIGUITY (for the fidelity review): "the median over them" (the registered hypotheses) beside v1.1's "the median over its reported specifications": they coincide in the case ruled (Upadhyay's daily hypotheses H9 and H11 are its daily specifications); R9 is read as the special case. |
| C06 | PR-2.2, eligible effects (R5) | (ruling R9 of 2026-12-08T04:30:09Z, post hoc: PR-0.5). A headline chosen among | (ruling R9 of 2026-12-08T04:30:09Z, post hoc: PR-0.5). A source's median over its reported specifications is taken over the specifications' R2 values, each mapped by PR-2.3 first, with its sign (ruling R5 of 2026-12-08T04:30:09Z, post hoc: PR-0.5). A headline chosen among | R5 (2026-12-08T04:30:09Z, "Adopt all six A"): candidate A | yes (post hoc: PR-0.5) | ADAPTATION: the locator prefix of the Text (where to place it, not words to carry) dropped ("PR-2.2: "); first letter capitalized. No conflict with PR-2.3's "(mean IC)^2 ..., never the mean of IC^2", which averages one specification's ICs over dates, not specifications. |
| C07 | PR-2.2, eligible effects (R4) | (ruling R5 of 2026-12-08T04:30:09Z, post hoc: PR-0.5). A headline chosen among | (ruling R5 of 2026-12-08T04:30:09Z, post hoc: PR-0.5). Among a source's effects at (h, kind) of the same standing and class, the one whose own horizon H is nearest h (the smallest max(H/h, h/H)) counts; a remaining tie goes to the effect the catalog lists first (ruling R4 of 2026-12-08T04:30:09Z, post hoc: PR-0.5). A headline chosen among | R4 (2026-12-08T04:30:09Z, "Adopt all six A"): candidate A | yes (post hoc: PR-0.5) | ADAPTATION: the locator prefix of the Text (where to place it, not words to carry) dropped ("PR-2.2: "); first letter capitalized. Carried verbatim: "(h, kind)" beside v1.1's "(h, k)". AMBIGUITY: "of the same standing" is not a v1.1 term (protocol_part3.md P3-1's order: a value mapped by PR-2.3, then an (O1) bound, then the headline, then the nearest class, then catalog order); left as ruled. |
| C08 | PR-2.2, eligible effects (R11; reconciled with ruling (g)) | winner's curse that PES's median avoids across sources. | winner's curse that PES's median avoids across sources. A headline that is the best of the reported specifications on the evaluation results is widened unless the source shows it fixed before its test (ruling R11 of 2026-12-08T04:30:09Z, post hoc: PR-0.5), so that, without that showing, it is read as a headline chosen after the results were seen. | R11 (2026-12-08T04:30:09Z, "A for both"): candidate A | yes (post hoc: PR-0.5) | ADAPTATION: the locator prefix of the Text (where to place it, not words to carry) dropped ("PR-2.2: "); first letter capitalized. RECONCILIATION with ruling (g) of 2026-12-05T10:01:10Z, which the log words "PR-2.2 widens only a headline the source chose after seeing its evaluation results": the clause "so that, without that showing, it is read as a headline chosen after the results were seen" makes R11's best-of headline (not shown fixed before its test) a case of (g)'s "chosen after the results were seen", so both hold; it is protocol_part3.md P3-2's own reading ("the headline is the maximum over its reported specifications ..."; "Neither shown: widened when the headline is also the best"). |
| C09 | PR-2.3, R2 against the historical mean (R3, with ruling (h)) | historical mean on the same rows, R2 = 1 - MSE_model / MSE_mean (the Overtoad's ruling of 2026-12-05T10:01:10Z; post hoc: PR-0.5); | historical mean on the same rows, R2 = 1 - MSE_model / MSE_mean (the Overtoad's ruling of 2026-12-05T10:01:10Z; post hoc: PR-0.5), or computed from the R2 values against a common benchmark that the source reports for the model and for the historical mean on the same rows, from which the ratio of mean squared errors follows exactly (ruling R3 of 2026-12-08T04:30:09Z, post hoc: PR-0.5); | R3 (2026-12-08T04:30:09Z, "Adopt all six A"): candidate A | yes (post hoc: PR-0.5) | ADAPTATION: the Text's "PR-2.3, ruling (h): ..." elides v1.1's (h) clause, which stays; the carried words follow it after a comma (v1.1's ";" moves to the end). AMBIGUITY: candidate A's answer and the log say "labeled computed"; the Text does not; v1.2 carries the Text (the clause's own word "computed" marks the value), and the fidelity review may add the label. |
| C10 | PR-2.3, R2 against a zero forecast (R12, with ruling (O1)) | on the same rows: a lower bound on the R2 against the historical mean (the mean's larger squared error makes that | on the rows of the counted effect (a statement about another sample, or a reason given for using a zero benchmark, does not cover them; ruling R12 of 2026-12-08T04:30:09Z, post hoc: PR-0.5): a lower bound on the R2 against the historical mean (the mean's larger squared error makes that | R12 (2026-12-08T04:30:09Z, "A for both"): candidate A | yes (post hoc: PR-0.5) | ADAPTATION: the Text replaces (O1)'s "on the same rows" with "on the rows of the counted effect" (its "..." elides the clause's start, which stays); its "; a statement ... does not cover them" is set in parentheses with the attribution so that it joins before the colon that introduces the bound. v1.1's following words are rewrapped inside the span, unchanged. |
| C11 | PR-5.2, S1 (R2, second sentence) | tuning on it; | tuning on it. S1 grades how a specification's architecture and settings were chosen; a later release date alone is not a failure (ruling R2 of 2026-12-08T04:30:09Z, post hoc: PR-0.5); | R2 (2026-12-08T04:30:09Z, "Adopt all six A"): candidate A, its second sentence (S1) | yes (post hoc: PR-0.5) | ADAPTATION: R2's Text holds an S2 sentence and an S1 sentence; each is placed in the grade it names (the S2 sentence at C15). v1.1's "tuning on it;" ends with a period so that the carried sentence starts a new one; the bullet's ";" moves to the end. |
| C12 | PR-5.2, S2 (R7) | the cut-off is undisclosed: the Overtoad's ruling of 2026-12-05T10:01:10Z, post hoc, PR-0.5); | the cut-off is undisclosed: the Overtoad's ruling of 2026-12-05T10:01:10Z, post hoc, PR-0.5). An input is shown available at forecast time only if its time stamp precedes the forecast time and any estimate it depends on (a principal component, a fitted conditional variance) uses data before the forecast date; a stated one-period lag alone shows neither; not shown is UNCLEAR (ruling R7 of 2026-12-08T04:30:09Z, post hoc: PR-0.5); | R7 (2026-12-08T04:30:09Z, "Confirm all four"): candidate A | yes (post hoc: PR-0.5) | ADAPTATION: the locator prefix of the Text (where to place it, not words to carry) dropped ("PR-5.2, S2: "); first letter capitalized; v1.1's S2 parenthesis now ends a sentence (").") and the bullet's ";" moves to the end of the S2 chain (C12 to C15). |
| C13 | PR-5.2, S2 (R1) | (ruling R7 of 2026-12-08T04:30:09Z, post hoc: PR-0.5); | (ruling R7 of 2026-12-08T04:30:09Z, post hoc: PR-0.5). Where PR-2.2 counts the median over a source's reported specifications, S2 grades every specification the median is taken over, and the worst grade (FAIL over UNCLEAR over PASS) is the unit's (ruling R1 of 2026-12-08T04:30:09Z, post hoc: PR-0.5); | R1 (2026-12-08T04:30:09Z, "Adopt all six A"): candidate A | yes (post hoc: PR-0.5) | ADAPTATION: the locator prefix of the Text (where to place it, not words to carry) dropped ("PR-5.2, S2: "); first letter capitalized. AMBIGUITY: "the unit's" names protocol_part3.md P3-1's unit (one counted specification and the claim its effect rests on), a term v1.1 does not define; carried as ruled. |
| C14 | PR-5.2, S2 (R6, with ruling (i)) | (ruling R1 of 2026-12-08T04:30:09Z, post hoc: PR-0.5); | (ruling R1 of 2026-12-08T04:30:09Z, post hoc: PR-0.5). A sentiment lexicon or other scoring rule built by others from text is a pretrained model: PASS only if it was published, or its corpus ends, before the evaluation period begins; UNCLEAR if neither is stated (ruling R6 of 2026-12-08T04:30:09Z, post hoc: PR-0.5); | R6 (2026-12-08T04:30:09Z, "Adopt all six A"): candidate A | yes (post hoc: PR-0.5) | ADAPTATION: the locator prefix of the Text (where to place it, not words to carry) dropped ("PR-5.2, S2 with ruling (i): "); first letter capitalized. No reconciliation needed: R6 states PASS and UNCLEAR for a lexicon, and ruling (i)'s FAIL (training data reaching into the evaluation period) still applies where a stated corpus end is in it. |
| C15 | PR-5.2, S2 (R2, first sentence; reconciled with ruling (i)) | (ruling R6 of 2026-12-08T04:30:09Z, post hoc: PR-0.5); | (ruling R6 of 2026-12-08T04:30:09Z, post hoc: PR-0.5). For a pretrained model re-trained or re-issued at dates inside the evaluation period, the cut-off is read per forecast: each forecast's model state must have a stated cut-off before that forecast's target window (ruling R2 of 2026-12-08T04:30:09Z, post hoc: PR-0.5), so that for such a model ruling (i) reads each forecast's target window in place of the evaluation period; | R2 (2026-12-08T04:30:09Z, "Adopt all six A"): candidate A, its first sentence (S2) | yes (post hoc: PR-0.5) | ADAPTATION: the locator prefix of the Text (where to place it, not words to carry) dropped ("PR-5.2, S2 with ruling (i): "); first letter capitalized. RECONCILIATION with ruling (i) of 2026-12-05T10:01:10Z (v1.1: "PASS only where they provably end before the evaluation period begins ..., FAIL where they reach into it"): a re-issued model's later states train on data inside the evaluation period, which (i) read whole-period fails and R2 passes per forecast; the clause "so that for such a model ruling (i) reads each forecast's target window in place of the evaluation period" makes (i) read per forecast for such a model, so both hold. |
| C16 | PR-5.2, S3 (R8) | - S3: survivorship handled (a universe fixed ex ante, or delistings included); | - S3: survivorship handled (a universe fixed ex ante, or delistings included). Individual stocks a source names without a stated ex-ante selection rule, listed at its writing and evaluated over an earlier period, are survivors used back in time: FAIL. A set drawn from a stated source without a stated rule, its members not named, is UNCLEAR (ruling R8 of 2026-12-08T04:30:09Z, post hoc: PR-0.5); | R8 (2026-12-08T04:30:09Z, "Confirm all four"): candidate A | yes (post hoc: PR-0.5) | ADAPTATION: the locator prefix of the Text (where to place it, not words to carry) dropped ("PR-5.2, S3: "); first letter capitalized; v1.1's "included);" ends with a period and the bullet's ";" moves to the end; the Text's two sentences kept as two. |
| C17 | PR-5.6, claim discipline (R10) | UNVERIFIED and cannot enter S. The search log carries PRISMA 2020 counts; snowballing stops after two rounds that | UNVERIFIED and cannot enter S. A copy at a location OpenAlex or RePEc lists, or on an author's own page, is an admitted route even when it reposts a publisher's PDF; its host, the host's owner and any download stamp are recorded with the entry (ruling R10 of 2026-12-08T04:30:09Z, post hoc: PR-0.5). The search log carries PRISMA 2020 counts; snowballing stops after two rounds that | R10 (2026-12-08T04:30:09Z, "Confirm all four"): candidate A | yes (post hoc: PR-0.5) | ADAPTATION: the locator prefix of the Text (where to place it, not words to carry) dropped ("Claim discipline (PR-5.6): "); first letter capitalized; placed after the claim-discipline clauses, before the search log's sentence, which keeps its words on its own line. AMBIGUITY: "admitted route" is not a v1.1 term (read: a location a raw fetch, PR-5.6's first clause, may be made from); carried as ruled. |
| C18 | PR-5.6, the stopping rule (scoped) with its definitions | The search log carries PRISMA 2020 counts; snowballing stops after two rounds that add no eligible source. | The search log carries PRISMA 2020 counts; snowballing stops after two rounds that add no eligible source bearing on E5 or PES, each round complete or complete within its stated keyword filters (the Overtoad's ruling of 2026-12-08T04:30:09Z, which scopes the rule; post hoc: PR-0.5; PR-0.7 (21)): - Bearing on E5 or PES: an eligible source bears on E5 or PES when PR-5.1 lets it bear on them, that is when it reports its own out-of-sample evaluation of forecasts of an equity return target (a stock's, a portfolio's or an index's return, or its direction) at a horizon within a factor 4 of a grid horizon (PR-2.2), whether or not PR-2.3 maps its statistic or PR-5.2's screen passes it; a source whose out-of-sample effects are all on volatility (E5 and PES concern return targets: PR-2.2, PR-5.4) or on another asset class does not. This is the catalog's `bears_on_e5` flag that line L1's part 3 counted toward the rule (`notes/JUNIPER_2026-12-03_JUNIPER-RECURRENCE_LMU-AND-EQUITIES-FORECASTING-LITERATURE-REVIEW.md`, Part 1.3; `reports/2026-12-03_lmu-skill-reevaluation/l1/prisma.json`, `stopping_rule`), as line L1's protocol defines it from PR-5.1: "only equity sources (stocks, portfolios, indexes) with an out-of-sample evaluation" (`reports/2026-12-03_lmu-skill-reevaluation/l1/protocol.md`, section 1); - Complete: a round counts toward the rule only when it is complete or complete within its stated keyword filters. It is complete when every candidate of each of its seeds (each reference and each citer; the round's seeds as line L1's part-3 protocol defines them: `reports/2026-12-03_lmu-skill-reevaluation/l1/protocol_part3.md`, P3-8) has been screened at title level, and every record kept at title level has been assessed in full text (cataloged, or excluded with a full-text code) or logged as not retrievable with the routes tried, no record being left budget-coded (E-PRIORITY or E-BUDGET) or kept and never sought (P3-8); - Complete within its stated keyword filters: a round meets the test above with each keyword-filtered forward set's candidates taken to be the citers that match the filter its logged query states, every one of them screened at title level (a first page or a most-cited subset of them does not suffice), and the citers outside the filter left unscreened (P3-8; line L1's note, Part 1.3); - Reviews and surveys: a review or survey, coded discovery only (PR-5.1, ruling (m)), never counts toward the rule, whether it is cataloged or coded discovery only at title level and whatever another screen coded the same record: it bears on E5 or PES only through the primary sources it finds, which count when they are cataloged, and a record coded discovery only at title level is not kept for full text, so it leaves its round's completeness unchanged. | PR-5.6's stopping rule scoped (2026-12-08T04:30:09Z, "Scope rule, part 4 first"): only additions that bear on E5 or PES count, and a round complete within its stated keyword filters counts toward the rule (answers part 3's p3-e) | yes (post hoc: PR-0.5) | The ruling's words are the log's (no candidate Text exists for it). ADAPTATION: "each round complete or complete within its stated keyword filters": the ruling's answer to p3-e presupposes that only complete rounds count (protocol_part3.md P3-8; without it "a round complete within its filters counts" would say nothing); v1.1's "two rounds" is kept, not P3-8's "two consecutive complete rounds" (no ruling adds "consecutive": AMBIGUITY for the fidelity review). DEFINITIONS (brief item 2): "bears on E5 or PES" as part 3 counted it (the catalog's bears_on_e5 flag: the L1 note's Part 1.3 table and prisma.json's stopping_rule.rounds.additions_bearing_on_e5_or_pes, built by util/ad-hoc/2026-12-03_lmu_reeval_l1_build.py rounds_accounting()), defined by l1/protocol.md section 1 from PR-5.1, with the return-target and factor-4 limits PR-2.2 and PR-5.4 already impose (as the flags' own reasons apply them); "complete within its stated keyword filters" from P3-8 and the L1 note's Part 1.3 ("matching less screened"). READING FOR THE ORCHESTRATOR TO CONFIRM: the last sub-bullet (reviews and surveys) settles p3-d's and p3-h's effect on the rule (CHANGES.md, "p3-d and p3-h"). P3-8's "always said so" (a round's state reported as within its filters) is not carried: it is not part of the ruling. |
| C19 | Part 9 (two carry items for L5's pre-registration) | ALIGNMENT is E1's), reported beside it and deciding no share. PR-6.6 and PR-7.5 stand. | ALIGNMENT is E1's), reported beside it and deciding no share. PR-6.6 and PR-7.5 stand. Carried by v1.2 for L5's pre-registration to fix, as carry items and not rulings (each found after the results it comes from had been read; neither changes a rule here): which value an own-ticker median takes for an effect whose mapped R2 is that of the cross-sectionally demeaned target, Wong et al.'s and Wolff and Echterling's among them, the value as mapped or that value multiplied by the target's idiosyncratic share, as PR-2.3 multiplies it before it meets a raw-return SESOI (line L1's part-3 result review, C3-16: `notes/JUNIPER_2026-12-03_JUNIPER-RECURRENCE_LMU-AND-EQUITIES-FORECASTING-LITERATURE-REVIEW.md`, Part 5; no cell's state moves through it); and, for T1.1, line L4's finding that Figure 3's rising error is the paper code's read misalignment, so that a comparison of a fitted readout with the analytic decoder with C4's calibration reads each delay at its sample's center (rho = (s + 0.5)/theta under equation (4)'s drive, (s - 0.5)/theta under the model's), theta = T + 0.5 with rho = s/T being aligned at delay T alone (`notes/JUNIPER_2026-12-07_JUNIPER-RECURRENCE_LMU-KNOWN-GOOD-IMPLEMENTATION-COMPARISON.md`, Parts 6 and 11). | Brief item 6: the two items the handoff's item 3 names for L5 that v1.1's Part 9 lacks (C3-16: RULINGS_NEEDED.txt's last paragraph; L4's T1.1 item: tmp/reeval/l4/editor/PROPOSED_ISSUE_COMMENTS_corrections.txt, item 2) | no (carry items, not rulings) | Checked first: v1.1's Part 9 names "the PES_h,k values (PR-2.2, from L1's catalogue)" and "the known outcomes and tolerances of tier 1 and tier 2" but neither which value an own-ticker median takes for a cross-sectionally demeaned R2 nor T1.1's read at the sample's center. Sources cited are landed notes (the L1 note's Part 5, the L4 note's Parts 6 and 11), not scratch paths. |

## Adaptations (every one; each only what joining needs)

- **Locator prefixes dropped** (C05 to C17): each Text opens with where it goes ("PR-2.2: ", "PR-5.2, S2: ", "PR-5.2, S2
  with ruling (i): ", "PR-5.2, S3: ", "Claim discipline (PR-5.6): ", "PR-2.3, ruling (h): ", "PR-2.3, (O1): "); the
  prefix is placement, not words to carry.
- **First letters capitalized** where a Text starts a sentence (R1, R2's S2 sentence, R4 to R11); final periods replaced
  by each placement's attribution, "(ruling Rn of 2026-12-08T04:30:09Z, post hoc: PR-0.5)", then the bullet's own punctuation.
- **Elisions** (R3, R12): the Text's "..." stands for v1.1's own clause, which stays. R3 joins it after a comma (v1.1's
  ";" moves to the end, C09); R12 replaces (O1)'s "on the same rows" and its "; a statement ... does not cover them" is
  set in parentheses with the attribution, so that it joins before the colon introducing the bound (C10).
- **Split** (R2): its S2 sentence goes in S2 (C15) and its S1 sentence in S1 (C11), each grade the one it names.
- **Bullet punctuation** (C11, C12, C16): where a carried sentence follows a bullet that ended with ";", that ";" became
  "." and the bullet's ";" moved to the end of the added text. Each carried sentence starts its own line, so v1.1's
  "A headline chosen among" (C05 to C07) and the search log's sentence (C17) move to their own lines, words unchanged;
  C10 rewraps v1.1's words after the inserted clause, words unchanged.
- **The scoped rule's "complete"** (C18): the ruling's answer to p3-e ("a round complete within its stated keyword
  filters" counts) presupposes that only complete rounds count (protocol_part3.md P3-8); v1.1's rule did not say so,
  and without it the ruling's clause would say nothing. "Consecutive" is not added (below).

## Reconciliations (the smallest text that makes both rulings hold; listed for the fidelity review)

1. **C08, R11 beside ruling (g).** The log words (g) as "PR-2.2 widens only a headline the source chose after seeing
   its evaluation results", and v1.1 widens "A headline chosen among several specifications after the source's
   evaluation results were seen"; R11 widens "a headline that is the best of the reported specifications on the
   evaluation results ... unless the source shows it fixed before its test", which a source need not say it chose after.
   Added after R11's attribution: "so that, without that showing, it is read as a headline chosen after the results were seen". R11's case becomes a case of (g)'s,
   so (g)'s "only" holds; it is protocol_part3.md P3-2's own reading.
2. **C15, R2 beside ruling (i).** v1.1 (ruling (i)): a pretrained model's training data pass "only where they provably
   end before the evaluation period begins ..., FAIL where they reach into it". R2: a model re-trained or re-issued
   inside the evaluation period is read per forecast, each state's cut-off before its forecast's target window. A later
   state's training data reach into the evaluation period, so (i) read whole-period fails what R2 passes. Added after
   R2's attribution: "so that for such a model ruling (i) reads each forecast's target window in place of the evaluation period".

No other carried text contradicts v1.1: R6 states PASS and UNCLEAR for a lexicon and leaves (i)'s FAIL in force; R1
says which specifications "the counted specification" of a median is; R5 orders map and median across specifications,
where PR-2.3's "(mean IC)^2 ..., never the mean of IC^2" averages one specification over dates; R12 narrows (O1)'s rows.

## p3-d and p3-h: READING FOR THE ORCHESTRATOR TO CONFIRM

**Decision: the scoped rule settles both items' effect on the stopping rule, whatever each item's own answer; v1.2 says
so as a consequence of the ruling (C18's last sub-bullet, "Reviews and surveys"); no SLOTS.md is written.**

- p3-d asks whether a cataloged review or survey counts as an eligible addition (protocol_part3.md P3-8 counted it, with
  the count without reviews beside). p3-h asks whether a record one screen codes D-REVIEW and another E-TYPE or E-DUP is
  discovery only or excluded (part 3's build counted it discovery only, P3-7).
- Under v1.2's definition (C18) only an addition that reports its own out-of-sample evaluation of equity-return
  forecasts bears on E5 or PES. A review or survey has no such evaluation of its own: P3-7 recognizes one by "a synthesis
  or tally of other studies' results with no out-of-sample evaluation of its own" ("A study that evaluates models on
  its own data is not a review"), and v1.1's PR-5.1 (ruling (m)) says it "bears on E5 or PES only through" the primary
  sources it finds. So neither a cataloged review (p3-d) nor a title-level D-REVIEW record (p3-h) can ever be an
  addition the scoped rule counts.
- Completeness is unmoved too: a cataloged review has been assessed in full text; a D-REVIEW record is "neither kept
  for full text as a source nor excluded on merit" (P3-7), and E-TYPE and E-DUP are title-level exclusions, so under
  either answer to p3-h the record is not one P3-8's completeness test needs assessed.
- The landed catalog agrees: of its 193 sources, the 3 coded discovery only (buczynski2021, kong2026bias, rc2009) carry
  `bears_on_e5` false and none carries P3-S2's second field `bears_on_e5_or_pes`; round 2's one review addition
  (buczynski2021) is among its 79 eligible additions and not among its 50 bearing on E5 or PES
  (`reports/2026-12-03_lmu-skill-reevaluation/l1/prisma.json`, `stopping_rule.rounds`; census by `tmp/reeval/v1_2/analysis/bears_flag_census.py`).
  P3-8's "conservative bound" (the rule's state also stated counting D-REVIEW records) therefore equals the main count
  under the scoped rule.
- Left untouched: p3-d's and p3-h's own answers (whether a review is an eligible source; which code a twice-coded record
  keeps) still matter for the unscoped counts a report may show beside, and for seeding (P3-7: a review "may seed
  backward snowballing"), which no ruling addresses; neither moves the stopping rule.

## Ambiguities the rulings leave (for the fidelity review)

1. **"Bears on E5 or PES" as the catalog sets it.** Part 3 counted the catalog's `bears_on_e5` flag (the L1 note's Part
   1.3; prisma.json's `additions_bearing_on_e5_or_pes`, from the build's `rounds_accounting()`). The flags of rounds 1
   and 2 follow protocol.md section 1 and PR-5.1: an equity-return source with an out-of-sample evaluation, mapped or
   not (for example abhyankar2012 and liu2026candle, whose statistics PR-2.3 does not map, are true; sources whose
   horizons lie beyond a factor 4 of every grid horizon are false). Round 3's 17 additions (P3-S2) carry two fields: `bears_on_e5` true for 5 and false for 12 whose
   statistics do not map (for example kelly2026pit, kkx2019text, valeyre2024), and `bears_on_e5_or_pes` true for all 17,
   one of them (gao2025lookahead) with no out-of-sample return evaluation. The landed count (3, 50 and 5 bearing, the log's
   row of 2026-12-08T04:30:09Z) therefore mixes readings; under v1.2's definition round 3's would be larger, and under
   P3-S2's second field 17 (3, 50, 17: `tmp/reeval/v1_2/analysis/bears_flag_census.out`). v1.2 states the definition (PR-5.1's, the
   protocol's); line L1's part-4 build must re-derive the flag for every addition under it. A few round-1 and round-2
   flags also exclude sources whose statistics compare only model variants with each other (chang2026debate,
   chang2026hipes): whether such a comparison is an "out-of-sample evaluation of forecasts" is left to that build.
   No rule's state changes: every round so far is incomplete, so the rule is NOT MET under any reading.
2. **"Consecutive".** v1.1 and the plan say "two rounds"; protocol_part3.md P3-8 and the handoff say "two consecutive
   complete rounds". No ruling adds "consecutive", so v1.2 keeps "two rounds" (each complete or complete within its
   filters).
3. **R1's "the unit's"** names P3-1's unit (one counted specification and the claim its effect rests on), undefined in
   v1.1; carried as ruled.
4. **R4's "of the same standing"** (P3-1's order: a value mapped by PR-2.3, then an (O1) bound, then the headline, then
   the nearest class) is undefined in v1.1, and its "(h, kind)" stands beside v1.1's "(h, k)"; carried as ruled.
5. **R3's label.** Candidate A's answer and the log say "labeled computed"; its Text does not. v1.2 carries the Text.
6. **R9's "the median over them"** (the registered hypotheses) beside v1.1's "the median over its reported
   specifications": the same set in the case ruled (Upadhyay's H9 and H11); R9 is read as the special case.
7. **R10's "admitted route"** is undefined in v1.1 (read: a location a raw fetch, PR-5.6's first clause, may use).
8. **Seeds.** The ruling scopes what counts toward the rule, not which sources seed the next round; v1.2 points at
   P3-8 for the seeds (every source cataloged from the round's records, plus the plan's unreached roots).
9. **The header's "Plan of record ... (v0.5)"** is left as v1.1 left it (the plan version the rules were ratified
   with; the brief's item 5 does not name it); the fidelity review may prefer v0.8.
10. **P3-8's "always said so"** (a round's state reported as within its filters) is not carried: it is no part of the
   ruling; line L1's part-4 protocol can keep it.

## Departures from the plan (PR-0.7), checked ruling by ruling against plan v0.7

| Ruling | Plan text checked | Departs? |
| --- | --- | --- |
| R1 | Part 6's screen sentence and Part 1.2's E5 row (each effect passes RQ9's screen, graded per claim) | no: it says how PR-5.2 grades a median's specifications, which the plan does not address |
| R2 | Part 6's screen items (look-ahead; tuning on the test period) | no: per-forecast cut-offs are the look-ahead test; S1 on how a specification was chosen is the tuning test |
| R3 | none (the mappings are the pre-registration's own: PR-0.7 (5)) | no |
| R4 | none (PES is the pre-registration's own: PR-0.7 (3), (5)) | no |
| R5 | none (as R4) | no |
| R6 | Part 6's screen items (look-ahead) | no |
| R7 | Part 6's screen items (look-ahead) | no |
| R8 | Part 6's screen items (survivorship) | no |
| R9 | none (as R4) | no |
| R10 | Part 6's claim discipline: "fetched raw: its bytes through curl or an API (arXiv, Crossref, the publisher), never through a tool that returns a model's answer" | no: a reposted copy fetched by curl is raw bytes; the parenthesis names APIs, not every admitted host |
| R11 | none (PR-2.2's widening and PR-5.4 are the pre-registration's own) | no |
| R12 | none ((O1) is the pre-registration's own) | no |
| Stopping rule scoped | Part 6: "Snowballing stops when two rounds add no eligible source." | YES: PR-0.7 (21) (C04); the plan's Part 6 aligned in its v0.8 (plan_v0_8.md, P04) |

## Numbers (brief item 7)

No ruling moves a number. `build_draft.py` requires every number of each old span to survive in its new span; the
only number an old span loses is C02's plan version (v0.7 to v0.8, bookkeeping). Numbers the new spans add are dates
and times of rulings, rule and ruling numbers (PR-0.5, PR-2.2, R1 to R12, (21)), v1.1's sha256, and, in new sentences,
PR-2.2's own "factor 4" (C18) and the carry item's read offsets ("(s + 0.5)/theta", "(s - 0.5)/theta", "T + 0.5":
the L4 note's, C19); none restates or changes a v1.1 value (`build_report.json`, `numbers_check`).

## Considered and left unchanged

- PR-0.3's and PR-8.1's "the sha256 of the version it was written against": no ruling touches them (P-5 concerns the
  scripts' refusal texts, which `script_constants.txt` fixes).
- The header's **Review record** line (round 1 only), as v1.1's review left it (V11-16(b)).
- PR-5.1: unchanged; the scoped rule cites it. PR-5.4: unchanged; R11 and R12 change what its REFUTED condition reads
  through PR-2.2 and PR-2.3, not its text.
- Part 9's "Added by v1.1, post hoc ..." paragraph: history, kept; the carry items follow it.
- p3-e: answered by the ruling itself (C18's "Complete within its stated keyword filters").

## Per-change numbers and fidelity records

`build_report.json` holds, per change, the numbers lost (none but C02's v0.7) and added, and, per ruling, each carried
fragment with whether it is in the draft, attributed, and absent from v1.1:

| Ruling | Fragments | In the draft, attributed, new |
| --- | --- | --- |
| R1 | 1 | yes |
| R2 | 2 | yes |
| R3 | 1 | yes |
| R4 | 1 | yes |
| R5 | 1 | yes |
| R6 | 1 | yes |
| R7 | 1 | yes |
| R8 | 1 | yes |
| R9 | 1 | yes |
| R10 | 1 | yes |
| R11 | 1 | yes |
| R12 | 3 | yes |

Numbers lost per change: {"C02": {"0.7": 1}}.
