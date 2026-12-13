# juniper-recurrence: LMU and Equities Forecasting -- Literature Review (line L1)

**Project**: juniper-ml (the reevaluation arc of juniper-recurrence's LMU equities skill study, line L1)
**Author**: Paul Calnon
**Created**: 2026-12-03 (UTC); part 2 2026-12-04 (UTC); part 3 2026-12-07 (UTC); part 4 2026-12-10 (UTC); part 5 2026-12-11
(UTC)
**Status**: v0.14 -- PARTS 1 TO 5 of line L1's review, its catalog re-edited to the Overtoad's rulings of
2026-12-11T22:32:51Z under the pre-registration's v1.4, which carries them (session 8's lane E8, 2026-12-12; Validation
record, "Re-edit to the rulings of 2026-12-11T22:32:51Z (session 8)"), and the re-edit confirmed as applied by the
Overtoad's rulings of 2026-12-12T04:26:35Z, S1 to S4 and S9, whose texts for S2, S3 and S4 the pre-registration's v1.5
carries (v0.14, 2026-12-13; no grade, count, source or output changed; Validation record,
"Landing edits, 2026-12-13 (session 9)"); v0.12's status, below, gives the catalog as part 5's result review edited it. The rulings, every one post hoc (PR-0.5): R1 (candidate B), a ticker's own past predicting
its return is own-ticker whatever the instrument (a stock, an index, a fund), and an index's own past is market-wide as
well; R2 (B), the membership of the cross-section a predictor is computed from, however chosen, is not an estimate the
input depends on; R3 (A), no constant forecast's hit rate is p0 where the source shows neither the training data's mean
sign nor its majority class, unless it demeaned the target; R4 (B, a new coding), class 0's stocks are a
large-capitalization index's full membership over time or the broad universe's large-capitalization segment, a chosen
subset of them individual stocks of any universe (class 2); A1 to A5 as recommended. R1 and R2 reverse the review's C5-1
and F5-5, R3 confirms its C5-6. Scope (the orchestrator's decision): v1.4's sentences carry no clause limiting them to
part 5's entries and the arc codes like entries alike, so each ruling is applied to every entry it reaches in every
part. The editor (`util/ad-hoc/2026-12-12_lmu_reeval_l1_rulings_edits.py`) changed 221 entries (276 changes, every one
post hoc): R1 gives 54 of the review's 56 part-5 effects own-ticker beside market-wide again (the other two, sets mixing
stocks with indexes, already held both) and, applied to like entries, codes 87 more effects on an index's, a fund's or a
portfolio's own past own-ticker as well (five of them, coded cross-sectional only, market-wide as well) and 7 part-4
own-ticker index or fund effects market-wide as well; R2 restores Babiak et al.'s and Almeida et al.'s S2 PASS and,
applied to like entries, regrades six units (two PASS, one FAIL to UNCLEAR, three UNCLEAR kept on another ground the
source shows); R3, applied to like entries, leaves nine more hit rates unmapped and records the check on five that stay
mapped; R4 re-codes Kwiatkowski and Chudziak's median rank IC and pgc-sp-ic-1d with part 5's 19 other chosen subsets as
individual stocks of any universe and, applied to like entries, 68 effects of parts 1 to 4, keeping 27 effects in 21
entries class 0 (Fons et al., Wolff and Echterling and Martin and Wagner among them, each checked against its source).
The catalog holds 754 review sources and 10 Q6 parameter sources, 240 effects mapped (249 before the re-edit); the
verify script reports 8,175 checks, 0 FAIL, 0 UNVERIFIED and 86 SKIP. Under v1.4, PES_h,k is determinable in 24 of 24
cells, every one at class 2 (`determinability.json`, `rulings_s8_counts_four_ways`: 24 as part 5 delivered them, 20 as
its result review edited them, 24 with the rulings at part 5's scope, 24 with like entries in every part; the like
entries move no cell's state and no PR-5.4 row). PR-5.4 per grid horizon: h 1 and 2, 1 eligible value (Fons et al.'s),
no bound of the same statistic; h 3 to 10, 1 value, its one-sided lower bound above 0; h 21 and 42, 2 values from 2
groups, no bound; h 63, 1, no bound; no (O1) bound is eligible. PR-5.6's stopping rule is NOT MET (Part 1.3), its
accounting unchanged by the rulings: a budget stop, the coverage stated as a limit, after which L5's pre-registration
proceeds (v1.4 PR-0.7 (22)). The scope decision and the readings the re-edit listed for the Overtoad were confirmed as applied at
2026-12-12T04:26:35Z (the log's two rows of that time; the candidate texts archived as
`reports/2026-12-03_lmu-skill-reevaluation/validation/prereg-v1_5-rulings/RULINGS_NEEDED.txt`, whose limits L1 to L9 stay
limits, needed for no count). No PES value and no E5 verdict is computed; the counts are
determinability only.
**v0.12's status** (2026-12-11, after part 5's result review, kept as a record): v0.12 -- PARTS 1 TO 5 of line L1's review, after part 5's result review (two lanes, F5 and C5, 2026-12-11;
Validation record, "Result review, part 5"); v0.11's status, below, gives part 5's work as delivered. Lane F5 re-fetched
167 of 168 sources from their identifiers alone and lane C5 re-derived every count from v1.3's text. The editor
(`util/ad-hoc/2026-12-11_lmu_reeval_l1_review5_edits.py`; every change post hoc, PR-0.5) coded an index's own past as
the market-wide kind only, as `protocol.md` section 1 defines the kinds (C5-1: 56 part-5 effects); failed four units
under R7 and Q5 (Lee and Chun, Babiak et al., Almeida et al., Iyke and Ho: S2 UNCLEAR); left nine hit rates unmapped
whose always-up p0 the sources do not show to be the training data's constant (Q2: C5-6); graded Ito et al.'s S3 UNCLEAR
(R8); put CoSTER in both kinds with its ten-seed mean; counted Hidaka et al.'s UK row; restored part 4's FT-HORIZON for
one record whose horizon is stated; re-coded 2,962 of P5-S's title-level decisions, made by keyword rules without the
title being read, as not screened (C5-2); and corrected the stopping rule's accounting (C5-3 to C5-5, C5-8). It kept
Avino et al.'s S2 PASS (Table 5's note estimates the linearization constant recursively: F5-4 not adopted) and
Kwiatkowski and Chudziak's class 0 (v1.3's words; the part-5 protocol's narrower large-cap sentence is listed for the
Overtoad: F5-2). The catalog holds 754 review sources (331 added by part 5, 248 of them bearing on E5 or PES) and 10 Q6
parameter sources; the verify script reports 8,175 checks, 0 FAIL, 0 UNVERIFIED and 86 SKIP. Under v1.3, PES_h,k is
determinable in 20 of 24 cells (24 as part 5 delivered them): the cross-sectional kind at class 2 at every grid horizon;
the market-wide kind at class 2 at h 1, 2, 10, 21, 42 and 63 and class 3 at h 3, UNDETERMINED at h 5; the own-ticker
kind at class 2 at h 1, 2, 3, 5 and 10, UNDETERMINED at h 21, 42 and 63. PR-5.4 per grid horizon is unchanged: h 1 and
2, 2 eligible values from 2 groups, none with a bound of the same statistic; h 3 to 10, 1 value, its one-sided lower
bound above 0; h 21 and 42, 2 values from 2 groups, no bound; h 63, 1, no bound; no (O1) bound is eligible. PR-5.6's
stopping rule is NOT MET (Part 1.3): a budget stop, the coverage stated as a limit, after which L5's pre-registration
proceeds (v1.3 PR-0.7 (22)). The readings that move counts are listed for the Overtoad
(`tmp/reeval/l1/editor_p5/RULINGS_NEEDED.txt`). No PES value and no E5 verdict is computed; the counts are
determinability only.
**v0.11's status** (2026-12-11, as part 5 delivered it, kept as a record): v0.11 -- PARTS 1 TO 5 of line L1's review. Part 5 (2026-12-11, from 12:14:50Z; brief
`tmp/reeval/briefs/L1_PART5.md`) is the one bounded part the Overtoad ruled before L5's pre-registration ("Bounded part
5, then L5", 2026-12-10T22:53:54Z); it is bound by the pre-registration's v1.3, which carries that ruling and the
rulings on Q1 to Q6 (Q1 and Q2 adopted as their candidate A, Q3 to Q6 confirmed) and S1 to S10 (adopted as recommended),
and by its own protocol, `protocol_part5.md`, written before any grade, build or screening change. The catalog as part
4's result review edited it binds; part 4's counts as delivered stay a record. Step 1 applied v1.3's catalog changes
before any part-5 record was screened (S1: two fixed rules and a portfolio sort cataloged; S2: seven claims-only entries
whose horizon is never stated, the seventh found after step 1's rebuild, and `yan2025hstmamba` no longer bearing; Q6: 40
effects coded "all US stocks" listed, 21 re-coded; S10: the ten missing all-citer counts logged): it moves no PES cell
and no PR-5.4 row (Part 5). Four forks then took round 5, the kept records that can bear on E5 or PES, the seeds not
run, NBER's retries and `lin2025chart` (Part 9). The catalog holds 755 review sources (332 added by part 5, 249 of them
bearing on E5 or PES) and 10 Q6 parameter sources; the verify script reports 8,179 checks, 0 FAIL, 0 UNVERIFIED and 87
SKIP. Under v1.3, PES_h,k is determinable in 24 of 24 cells (17 as part 4's result review left them): the own-ticker
kind at class 2 at h 1, 2, 3, 5, 10, 21, 42 and 63; the cross-sectional kind at class 2 at h 1, 2, 3, 5, 10, 21, 42 and
63; the market-wide kind at class 2 at h 1, 2, 3, 5, 10, 21, 42 and 63, so in every cell, each at class 2. PR-5.4 per
grid horizon: h 1 and 2, 2 eligible values from 2 groups, 0 with a bound of the same statistic, 0 with a one-sided lower
bound above 0 (0 as widened); h 3 to 10, 1 eligible value from 1 group, 1 with a bound of the same statistic, 1 with a
one-sided lower bound above 0 (1 as widened); h 21 and 42, 2 eligible values from 2 groups, 0 with a bound of the same
statistic, 0 with a one-sided lower bound above 0 (0 as widened); h 63, 1 eligible value from 1 group, 0 with a bound of
the same statistic, 0 with a one-sided lower bound above 0 (0 as widened); no (O1) bound is eligible. PR-5.6's stopping
rule is NOT MET (Part 1.3): a budget stop, with the coverage stated as a limit, after which L5's pre-registration
proceeds (v1.3 PR-0.7 (22)). No PES value and no E5 verdict is computed; the counts are determinability only.
**v0.10's status** (2026-12-10, after part 4's result review, kept as a record): v0.10 -- PARTS 1 TO 4 of line L1's review, after part 4's result review (two lanes, F4 and C4, 2026-12-10;
Validation record, "Result review, part 4"). Part 4 (2026-12-10, from 14:49:58Z; brief `tmp/reeval/briefs/L1_PART4.md`)
is bound by the pre-registration's v1.2 and by its own protocol, `protocol_part4.md`, written before any grade, build or
screening change; v0.9's status, below, gives its work. The result review re-fetched 53 sources from their identifiers
alone and re-derived every count. Its editor (`util/ad-hoc/2026-12-10_lmu_reeval_l1_review4_edits.py`; every change post
hoc, PR-0.5) failed four units part 4 had passed: Stockformer's, whose input factors are screened on a period the paper
calls its test set (S1 FAIL, C4-1), and Liu's, Scholz's and Cakmakli and van Dijk's under ruling R7, a stated one-period
lag alone showing neither the time stamp nor the estimation window (S2 UNCLEAR: F4-2, C4-4, F4-5, F4-6). It put Fons et
al.'s and Lin et al.'s own-past models in the own-ticker kind as well (C4-2), coded Feng et al.'s 80 US stocks and 21
ETFs as portfolios are, not class 1 (F4-3, C4-3), flagged Chue and Xu's quarterly effect a headline (F4-4), mapped
Zhang's CSI 300 hit rate against its train-mean constant forecast, always down (F4-1), and corrected the stopping rule's
accounting (C4-5, C4-6). The catalog holds 423 review sources (240 added by part 4, 233 of them bearing on E5 or PES
under v1.2's definition) and 10 Q6 parameter sources; the verify script reports 4,905 checks, 0 FAIL, 0 UNVERIFIED and
50 SKIP. Under v1.2, as the review edited the catalog, PES_h,k is determinable for the cross-sectional kind at class 2
at h 2, 3, 5, 10, 21, 42 and 63; the market-wide kind at class 2 at h 1, 2, 21, 42 and 63; the market-wide kind at class
3 at h 3 and 10; the own-ticker kind at class 2 at h 2, 3 and 10, and UNDETERMINED in every other cell: 17 of 24 cells,
as part 4 delivered them, but not the same ones (h 1 cross-sectional is now UNDETERMINED and h 10 own-ticker
determinable; h 21 cross-sectional is at class 2, not 1). PR-5.4 per grid horizon: h 1 and 2, 1 eligible value from 1
group, 0 with a bound of the same statistic, 0 with a one-sided lower bound above 0 (0 as widened); h 3 to 10, 1
eligible value from 1 group, 1 with a bound of the same statistic, 1 with a one-sided lower bound above 0 (1 as
widened); h 21 and 42, 2 eligible values from 2 groups, 0 with a bound of the same statistic, 0 with a one-sided lower
bound above 0 (0 as widened); h 63, 1 eligible value from 1 group, 0 with a bound of the same statistic, 0 with a
one-sided lower bound above 0 (0 as widened); no (O1) bound is eligible. As part 4 delivered the catalog (a record:
`determinability.json`, `review4_counts_both_ways`), PR-5.4 saw two values from two groups at h 3, 5 and 10 and three
from three at h 21. Two readings the review's edits rest on go to the Overtoad with the counts each answer gives (Feng
et al.'s class; the constant forecast behind Zhang's hit rate: Part 9). PR-5.6's stopping rule, as v1.2 scopes it, is
NOT MET (Part 1.3), with 4,545 kept records never sought (4,551 as part 4 delivered it: six were resolved in full text
as duplicates, C4-5). No PES value and no E5 verdict is computed; the counts are determinability only.
**v0.9's status** (2026-12-10, before part 4's result review, kept as a record): v0.9 -- PARTS 1 TO 4 of line L1's review. Part 4 (2026-12-10, from 14:49:58Z; brief
`tmp/reeval/briefs/L1_PART4.md`) is bound by the pre-registration's v1.2, which carries the Overtoad's rulings of
2026-12-08T04:30:09Z (R1 to R12, each adopted as its candidate A, and PR-5.6's stopping rule scoped to additions that
bear on E5 or PES; Part 5's part-4 block gives each with the v1.2 rule it became), and by its own protocol,
`protocol_part4.md`, written before any grade, build or screening change. The catalog as part 3's result review edited
it binds (R7 to R10 confirmed those regrades); part 3's counts as delivered stay a record. Part 4 applies R4 (PR-2.2's
tie-break: the effect whose own horizon is nearest h) and R5 (a median over a source's specifications taken over their
mapped, signed R2 values) in the build: on part 3's catalog they change the values counted at h 42 and 63 and three
medians' values, and no cell's state (Part 5). It makes `fetch refs` report and fetch singly every reference a batch
lookup drops (30 ids in 20 of the 47 backward sets parts 1 to 3 logged, all returned), and works through v0.8's coverage
list (Part 9): item 6's two unscreened entries were screened (both fail; volatility claims, no count moves), and P4-W
(items 1 and 7) cataloged 10 (7 bearing on E5 or PES), excluded 2 in full text and logged 82 not retrieved; P4-F (item
2) cataloged 67 (67 bearing on E5 or PES), excluded 10 in full text and logged 12 not retrieved after screening 2,144
records at title level in 15 queries; P4-K (items 3 and 4) cataloged 88 (86 bearing on E5 or PES), excluded 21 in full
text and logged 182 not retrieved (its 8 logged queries were arXiv title searches for open copies, which screen no
record); P4-S (items 5 and 8) cataloged 12 (11 bearing on E5 or PES), excluded 2 in full text and logged 3 not retrieved
after screening 21,686 records at title level in 399 queries; P4-X (kept records of items 2 and 5) cataloged 63 (62
bearing on E5 or PES), excluded 20 in full text, coded 2 discovery only and logged 95 not retrieved. The catalog holds
423 review sources (240 added by part 4, 233 of them bearing on E5 or PES under v1.2's definition) and 10 Q6 parameter
sources; the verify script reports 4,896 checks, 0 FAIL, 0 UNVERIFIED and 49 SKIP. Under v1.2, PES_h,k is determinable
for the cross-sectional kind at class 1 at h 21; the cross-sectional kind at class 2 at h 1, 2, 3, 5, 10, 42 and 63; the
market-wide kind at class 2 at h 1, 2, 21, 42 and 63; the market-wide kind at class 3 at h 3 and 10; the own-ticker kind
at class 2 at h 2 and 3, and UNDETERMINED in every other cell. PR-5.4 per grid horizon: h 1 and 2, 1 eligible value from
1 group, 0 with a bound of the same statistic, 0 with a one-sided lower bound above 0 (0 as widened); h 3 to 10, 2
eligible values from 2 groups, 1 with a bound of the same statistic, 1 with a one-sided lower bound above 0 (1 as
widened); h 21, 3 eligible values from 3 groups, 0 with a bound of the same statistic, 0 with a one-sided lower bound
above 0 (0 as widened); h 42, 2 eligible values from 2 groups, 0 with a bound of the same statistic, 0 with a one-sided
lower bound above 0 (0 as widened); h 63, 1 eligible value from 1 group, 0 with a bound of the same statistic, 0 with a
one-sided lower bound above 0 (0 as widened); no (O1) bound is eligible. PR-5.6's stopping rule, as v1.2 scopes it, is
NOT MET (Part 1.3). No PES value and no E5 verdict is computed; the counts are determinability only.
**v0.8's status** (2026-12-08, kept as a record): v0.8 -- PARTS 1 TO 3 of line L1's review, after part 3's result review (two lanes, F3 and C3, 2026-12-08;
Validation record, "Result review, part 3"). Part 3 (2026-12-07, from 22:59:01Z; brief `tmp/reeval/briefs/L1_PART3.md`)
is bound by the pre-registration's v1.1 and by its own protocol, `protocol_part3.md`, written before any grade changed.
It regrades the catalog under v1.1's rulings (Part 5), screens the three RQ8 sources the synthesis had read unscreened,
seeks the records kept and never sought and the reports not retrieved, and continues the snowballing (Parts 1.2 and
1.3). The result review re-fetched 85 sources from their identifiers and re-derived every count. Its editor mapped Wang
(2026)'s two sector-ETF effects under P3-3 (F3-1), regraded three sources that part 3 had graded unlike like sources
(C3-1 to C3-3: Becker and Leschinski's S2 and Jiang, Lee, Martin and Zhou's S2 UNCLEAR, Mandal's S3 FAIL), kept the sign
of every squared correlation (F3-2), and labeled post hoc (PR-0.5) every change made after counts had been read (C3-5;
`util/ad-hoc/2026-12-08_lmu_reeval_l1_review3_edits.py`). The catalog holds 183 review sources (94 added by part 3) and
10 Q6 parameter sources; the verify script reports 1,946 checks over the 193, 0 FAIL, 0 UNVERIFIED and 38 SKIP. Under
v1.1, as the review edited the catalog (Parts 5 and 6), PES_h,k is determinable at class 2 for the market-wide kind at
h 21, 42 and 63 (at class 3 at h 10) and for the cross-sectional kind at h 10, and UNDETERMINED in every other cell.
PR-5.4 sees no eligible value at h 1 and 2, one class-0 value at h 3 to 10 (its lower bound above 0), two at h 21 and
42 (one class 0, one class 1; two groups; no bound of either statistic) and one at h 63; no (O1) bound is eligible. As
part 3 delivered the catalog (kept as a record: `determinability.json`, `review3_counts_both_ways`), the own-ticker kind
was determinable at class 2 at h 2 and 3 and PR-5.4 saw two class-0 values from two groups at h 1 and 2; the review's
F3-1 and C3-1 to C3-3 move those counts, and each reading still to be ruled is listed for the Overtoad with what it
moves (Part 9). PR-5.6's stopping rule is NOT MET (Part 1.3).
No PES value and no E5 verdict is computed; the counts are determinability only.
**Earlier versions**: v0.7 (2026-12-07) -- PARTS 1 TO 3, before part 3's result review; its counts are kept beside v0.8's
as records (Parts 5 and 6). v0.6 -- PARTS 1 AND 2, after part 2's result review (two lanes, F2 and C2; Validation
record) and the Overtoad's rulings of 2026-12-04T07:21:04Z, recorded at landing on 2026-12-05 (Validation record, "Landing
edits"). v0.6 (2026-12-07) records the Overtoad's rulings of 2026-12-05T10:01:10Z on items (g), (h), (i) and (l) and
proposal (m), with (k2) and (O1), wherever v0.5 treated them as open; the pre-registration's v1.1, which lands with
v0.6, carries them (Part 7, item 1; Validation record, "v0.6"). The rest of this paragraph is v0.6's status, kept as
part 2 left it.
L1 lands as these two parts; Part 9 lists what a part 3 must do before any PES value or E5 verdict is
computed. Part 1 (2026-12-03) is kept as its result review left it; part 2 (2026-12-04, brief
`tmp/reeval/briefs/L1_PART2.md`) adds the Q6 parameter check (part A: Part 7, item 8; `q6_values_check.md`), 50 more
sources for the review (part B: the sources the result review named, part 1's kept keys never sought, its retrieved but
uncataloged reports, the volatility screens), and snowballing round 2 with the priority-2 searches (part C). The
catalog holds 89 review sources and 10 Q6 parameter sources; the verify script reports 874 checks over the 99, 0 FAIL,
0 UNVERIFIED and 34 SKIP (identifiers and citation years no registry here can check: Validation record).
Determinability, counts only (Parts 5 and 6), with PR-5.2's screen graded per source, the reading its pass rule gives,
now applied to every source: PES_h,k is UNDETERMINED in every cell, and PR-5.4 sees one eligible class-0 effect at h 1
and 2 (Mandal's R2, which L1 computed from reported losses: none if such values are left out), none at h 3, 5 and 10,
and one at h 21, 42 and 63 (Martin and Wagner). Read per claim (S1, S5) and per specification (S2), the own-ticker kind
is determinable at class 2 at h 2 and 3, the market-wide kind at class 2 at h 21 and 42 and at class 3 at h 10 and 63,
and PR-5.4 sees two eligible effects from independent author groups at h 1 and 2. The Overtoad ruled at
2026-12-04T07:21:04Z that the per-claim reading binds (post hoc, PR-0.5; PR-5.2 is amended in the pre-registration's
next version). The catalog still applies the per-source grades, with the per-claim grades and counts beside; part 3
regrades it under the ruling and under items (g) to (i), ruled at 2026-12-05T10:01:10Z (Part 7, item 1; Part 9, item 1). The stopping rule is NOT met: round 2 added eligible sources and round 3
was not run (budget); 41 kept records were never sought and 30 reports were sought and not retrieved (Parts 1.2, 1.3
and 8). No PES value and no E5 verdict are computed. The Overtoad's rulings of 2026-12-04T01:35:00Z
(`reports/2026-12-03_lmu-skill-reevaluation/preregistration_phase1_log.md`) ratified PR-1.3's values, before anyone had
read part A, and adopted the amendment candidates (a) to (c) (and (d), for L5); the text changes in the
pre-registration's v1.1, written before any PES value or E5 verdict is computed. Part A's verdicts, as the result
review corrected them, contradicted several ratified values; at 2026-12-04T07:21:04Z the Overtoad adopted the source values (c =
5 bp per round trip; U2's market Sharpe ratio 0.40 rising to 0.45; delta_3 stays 0.02), to be written into v1.1 before
any result is read against them (Part 7, item 8).
**Plan**: `notes/JUNIPER_2026-12-03_JUNIPER-RECURRENCE_LMU-SKILL-STUDY-REEVALUATION-PLAN.md` (v0.6), Part 6, cited as
"the plan".
**Pre-registration**: `reports/2026-12-03_lmu-skill-reevaluation/preregistration_phase1.md` v1.0, sha256
`8f1612320afbaa089b0b53ef1fe1ab3e5683ddc86a1236b2d9f50483c57e44ba`, cited as "the pre-registration"; its PR-2.2,
PR-2.3, PR-5.1 to PR-5.6 and PR-0.7 bind this line. Its PR-1.3 values were ratified on 2026-12-04 and changed after part A's check (above);
nothing here is read against them. The pre-registration's v1.1 (sha256
`705b5d9e6f39e8851c62e477bc611dd331ff22108c1301ffb6090b83b13bcf2d`), cited as "v1.1", carries the rulings of 2026-12-04 and
2026-12-05 and replaces v1.0 at that path in the pull request that lands this note's v0.6 (v1.0 is frozen as
`reports/2026-12-03_lmu-skill-reevaluation/validation/frozen/prereg_v1_0.md`); parts 1 and 2 read v1.0, and part 3 is
bound by v1.1. Every output part 3 writes records v1.1's sha256 (`util/ad-hoc/2026-12-03_lmu_reeval_l1_common.py` held
it, held v1.2's from the pull request that landed v1.2, v1.3's from the pull request that landed v1.3 and v1.4's from the pull request that landed v1.4, and holds v1.5's since the pull request that lands v1.5); `identity_check.json`, `q6_values_check.json` and `q6_values_check.md` keep the version they were computed under.
The pre-registration's v1.2 (sha256 `0058f7707d827d9c2897017e100d0f00a71f18707eb19877bc15fc1926800fb7`), cited as
"v1.2", carries the Overtoad's rulings of 2026-12-08T04:30:09Z and replaces v1.1 at that path in the pull request that
lands it (v1.1 is frozen as `reports/2026-12-03_lmu-skill-reevaluation/validation/frozen/prereg_v1_1.md`); part 4 is
bound by v1.2, and every output part 4 writes records v1.2's sha256. The pre-registration's v1.3 (sha256
`05304d7e9b6e471806c21810c4016af0f034219266483d5d8620d4faf69c859b`), cited as "v1.3", carries the Overtoad's rulings of 2026-12-10T22:53:54Z and replaces v1.2 at
that path in the pull request that lands it (v1.2 is frozen as `reports/2026-12-03_lmu-skill-reevaluation/validation/frozen/prereg_v1_2.md`); line L1's part 5
is bound by v1.3. The pre-registration's v1.4 (sha256
`03cfac6505d317ad080b85c3726694509e43f56f7d5bafd4e8f21ff0239414ed`), cited as "v1.4", carries the Overtoad's rulings of 2026-12-11T22:32:51Z and replaces v1.3 at
that path in the pull request that lands it (v1.3 is frozen as `reports/2026-12-03_lmu-skill-reevaluation/validation/frozen/prereg_v1_3.md`); the re-edit of
line L1's catalog to those rulings is bound by v1.4. The pre-registration's v1.5 (sha256
`837bb5de74b4d6a62e00809aaa329cbabd8370cb85501483f16d86ebbc05b645`), cited as "v1.5", carries the Overtoad's rulings of 2026-12-12T04:26:35Z and replaces v1.4 at
that path in the pull request that lands it (v1.4 is frozen as `reports/2026-12-03_lmu-skill-reevaluation/validation/frozen/prereg_v1_4.md`); those rulings
confirm line L1's catalog as re-edited, which v1.5 leaves as it is.
**Part 3's protocol**: `reports/2026-12-03_lmu-skill-reevaluation/l1/protocol_part3.md` (sha256
`0f2ed806675932c21e64a9f089ea5cbe9f133dc94a9f64cf3f302fdebe06eee9`, recorded in `tmp/reeval/l1/LOG.md` at
2026-12-07T23:05:15Z, before any part-3 grade, mapping, author group or screening code changed and before any part-3
search or fetch), cited as "the part-3 protocol", its rules as P3-1 to P3-9.
**Part 4's protocol**: `reports/2026-12-03_lmu-skill-reevaluation/l1/protocol_part4.md` (sha256
`7c1b39ae4669ccf9e9ffc00a38ce0d91b62967e6211fc3b2f12d4afd9d4a279f`, recorded in `tmp/reeval/l1/LOG.md` at
2026-12-10T14:58:07Z, before any part-4 grade, build rule, fetch tool or screening decision changed and before any
part-4 search or fetch), cited as "the part-4 protocol", its rules as P4-1 to P4-8.
**Part 5's protocol**: `reports/2026-12-03_lmu-skill-reevaluation/l1/protocol_part5.md` (sha256
`b99631053ea4144beadbc53ff33a31a2380e048f4be4beb8f49701e25445233f`, recorded in `tmp/reeval/l1/LOG.md` at
2026-12-11T12:22:11Z, before any part-5 grade, build rule, fetch tool or screening change and before any part-5
search or fetch), cited as "the part-5 protocol", its rules as P5-1 to P5-8.
**Study under reevaluation**: `notes/JUNIPER_2026-12-01_JUNIPER-RECURRENCE_LMU-EQUITIES-SKILL-STUDY.md`, cited as "the
study".

Evidence (all under `reports/2026-12-03_lmu-skill-reevaluation/l1/`): `protocol.md` (eligibility, screen grades and
decision rules, written at 17:08Z on 2026-12-03 before the first query; unchanged in part 2), `catalogue.json` (99
entries: 89 review sources and 10 Q6 parameter sources, each with identifiers, raw sha256, grade, screen (per source,
with the per-claim reading's grades beside it where they differ), effects with their PR-2.3 mappings and setting
classes, claims with excerpts and locators), `search_log.jsonl` (65 logged queries, 40 of them part 2's, with every
hit's screening decision), `prisma.json` (part 2's report-level counts, full-text decisions, snowballing rounds and the
Q6 stream kept apart), `effects_tables.md`, `determinability.json` (counts only, under both readings of the screen),
`q6_values_check.json` and `q6_values_check.md` (part 2, part A), `papers_disposition.md`, `verify_report.txt` and
`verify_results.json` (874 checks, 0 FAIL, 0 UNVERIFIED), `identity_check.json`, `outputs_manifest.json`,
`SHA256SUMS`. Scripts: `util/ad-hoc/2026-12-03_lmu_reeval_l1_common.py`,
`util/ad-hoc/2026-12-03_lmu_reeval_l1_fetch.py`, `util/ad-hoc/2026-12-03_lmu_reeval_l1_verify_citations.py`,
`util/ad-hoc/2026-12-03_lmu_reeval_l1_build.py` (part 1's, extended by part 2: Part 1.1, and by its result review),
`util/ad-hoc/2026-12-03_lmu_reeval_l1_review_edits.py` (part 1's result review's catalog edits), part 2's
`util/ad-hoc/2026-12-04_lmu_reeval_l1_q6check.py`, `util/ad-hoc/2026-12-04_lmu_reeval_l1_part2_edits.py` and
`util/ad-hoc/2026-12-04_lmu_reeval_l1_c_view.py` (a read-only screening view), and
`util/ad-hoc/2026-12-04_lmu_reeval_l1_review2_edits.py` (part 2's result review's catalog edits). Raw bytes and text extractions stay
under `tmp/reeval/l1/raw/` (never committed); the only source text committed is excerpts of at most 50 words. Part 2's
working records are under `tmp/reeval/l1/part2/` (`CONVENTIONS.txt`, `fulltext_decisions.jsonl`,
`not_retrieved.jsonl`, each worker's `SUMMARY.txt`, `C/rounds.json`).

**Part 3's evidence** (2026-12-07): `protocol_part3.md` (above) and `regrade_part3.json` (every grade, mapping and cell
that changed under v1.1, with the ruling and the P3 rule that changed it, part 2's values beside) join the outputs, and
every output above is rebuilt under v1.1's reading: `catalogue.json` carries each source's v1.1 screen (`screen_v11`),
part 2's per-source grades moved to `screen_part2_per_source` (superseded) and its per-claim grades kept in
`screen_per_claim` (a record); `determinability.json` gives v1.1's counts first and part 2's readings as records.
Scripts: part 3's `util/ad-hoc/2026-12-07_lmu_reeval_l1_part3_regrade.py` (item 1's catalog edits) and
`util/ad-hoc/2026-12-07_lmu_reeval_l1_part3_tools.py` (work lists, the claim registry and the re-screening overlay), and
part 3's extensions of `util/ad-hoc/2026-12-03_lmu_reeval_l1_build.py`, `util/ad-hoc/2026-12-03_lmu_reeval_l1_fetch.py`
and `util/ad-hoc/2026-12-03_lmu_reeval_l1_verify_citations.py` (Part 1.1). Part 3's working records are under
`tmp/reeval/l1/part3/` (`CONVENTIONS_P3.txt`, `worklists.json`, `claims_registry.jsonl`, `rescreen.jsonl`,
`fulltext_decisions.jsonl`, `not_retrieved.jsonl`, `route_keys.jsonl`, `regrade_edits.json`, and each process's
directory with its `SUMMARY.txt`, `additions.jsonl` and, for the snowballing processes, `rounds.json`).

**Part 3's result review** (2026-12-08; Validation record, "Result review, part 3"): the two lanes' findings and fixes are
archived in `reports/2026-12-03_lmu-skill-reevaluation/validation/l1-review-p3/`. The editor's catalog edits are
`util/ad-hoc/2026-12-08_lmu_reeval_l1_review3_edits.py` (each edited entry's `review3_edits` list; every change post hoc),
and the counts both ways are `util/ad-hoc/2026-12-08_lmu_reeval_l1_review3_scenarios.py`'s: it rebuilds part 3's catalog
as delivered from the edits script's backups, checks it against part 3's delivered `determinability.json`, and adds
`review3_counts_both_ways` to `determinability.json` after the build (a post-build step: build, then this script, then the
verify run and `SHA256SUMS`). `regrade_part3.json`'s `catalog_edits` gains `post_hoc_part3_after_trial_builds` (C3-5) and
`result_review_p3_changes`. The editor's working records are under `tmp/reeval/l1/editor_p3/` (`LOG.md`, `scenarios.txt`,
`RULINGS_NEEDED.txt`).

**Part 4's evidence** (2026-12-10): `protocol_part4.md` and `additions_part4.json` (every source part 4 added or edited,
with the rule that decided it, and every value R4 or R5 moved) join the outputs, and every output is rebuilt under
v1.2's reading: `catalogue.json` carries each effect's v1.2 mapping (part 3's beside as `mapping_part3_reading` where R5
moved it) and each source's `bears_on_e5_or_pes_v12`; `determinability.json` gives v1.2's counts first, the values a
median would take listed per cell (never their median), the comparison with part 3's as-edited tables cell by cell
(`r4_r5_against_part3_as_edited`), what part 4's additions move (`part4_moves`), and part 3's and part 2's counts
carried verbatim as records (`records_part3_as_edited`); `prisma.json` counts part 4's queries apart and carries the
stopping rule as v1.2 scopes it, part 3's accounting beside (`stopping_rule_part3_as_landed`). Scripts: part 4's
`util/ad-hoc/2026-12-10_lmu_reeval_l1_part4_common.py` (the rules v1.2 adds: the one bearing function, R3, R4 and R5),
`util/ad-hoc/2026-12-10_lmu_reeval_l1_part4_tools.py` (work lists, the claim registry, the re-screening overlay and the
working records), `util/ad-hoc/2026-12-10_lmu_reeval_l1_part4_edits.py` (item 6's screens), and part 4's extensions of
`util/ad-hoc/2026-12-03_lmu_reeval_l1_build.py`, `util/ad-hoc/2026-12-03_lmu_reeval_l1_fetch.py` and
`util/ad-hoc/2026-12-03_lmu_reeval_l1_verify_citations.py` (Part 1.1). Part 4's working records are under
`tmp/reeval/l1/part4/` (`CONVENTIONS_P4.txt`, `worklists.json`, `claims_registry.jsonl`, `rescreen.jsonl`,
`fulltext_decisions.jsonl`, `not_retrieved.jsonl`, `route_keys.jsonl`, `oos_equity_return.json`, and each process's
directory with its `SUMMARY.txt`, `additions.jsonl` and `rounds.json`).

**Part 4's result review** (2026-12-10; Validation record, "Result review, part 4"): the two lanes' findings, fixes and
reports are archived in `reports/2026-12-03_lmu-skill-reevaluation/validation/l1-review-p4/` (`lane-F4/` and `lane-C4/`,
with a `SHA256SUMS`). The editor's catalog edits are `util/ad-hoc/2026-12-10_lmu_reeval_l1_review4_edits.py` (each
edited entry's `review4_edits`; every change post hoc), and the counts both ways are
`util/ad-hoc/2026-12-10_lmu_reeval_l1_review4_scenarios.py`'s: it rebuilds part 4's catalog as delivered from the edits
script's backups, checks it against part 4's delivered `determinability.json`, and adds `review4_counts_both_ways` to
`determinability.json` after the build (a post-build step: build, then this script, then the verify run and
`SHA256SUMS`). The build gains the review's accounting fixes (C4-5, C4-6, C4-8 and F4-8: its header), and
`additions_part4.json` gains `result_review_p4_changes`. The editor's working records are under
`tmp/reeval/l1/editor_p4/` (`LOG.md`, `scenarios.txt`, `RULINGS_NEEDED.txt`).

**Part 5's evidence** (2026-12-11): `protocol_part5.md` and `additions_part5.json` (every source part 5 added or edited,
with the rule that decided it, step 1's moves, what part 5's additions move, and the Q6 record of the effects coded "all
US stocks") join the outputs, and every output is rebuilt under v1.3's reading (v1.2's functions, which v1.3's rulings
leave unchanged: Q1 to Q6 act through the catalog's coding and S1 to S10 through the bearing records, the full-text
codes and the accounting; every label naming the version an output is computed under now says v1.3):
`determinability.json` adds `part5_moves`, `step1_moves_part5` and `records_part4_as_edited` (part 4's counts as its
result review edited them, with `review4_counts_both_ways`, carried verbatim); `prisma.json` counts part 5's queries
apart, carries round 5 and the stopping rule with `coverage_limit_part5`, and keeps part 4's accounting beside
(`stopping_rule_part4_as_edited`); `additions_part4.json` is part 4's record and is no longer rewritten. Scripts: part
5's `util/ad-hoc/2026-12-11_lmu_reeval_l1_part5_tools.py` (part 4's commands pointed at part 5's working files, the work
lists, the offline triage view and S10's metadata query), `util/ad-hoc/2026-12-11_lmu_reeval_l1_part5_edits.py` (step
1's edits of existing entries: S2 and Q6) and `util/ad-hoc/2026-12-11_lmu_reeval_l1_part5_snapshot_build.py` (step 1's
trial builds on a snapshot of the build's inputs), and part 5's extensions of
`util/ad-hoc/2026-12-03_lmu_reeval_l1_build.py` and `util/ad-hoc/2026-12-03_lmu_reeval_l1_verify_citations.py` (Part
1.1). Part 5's working records are under `tmp/reeval/l1/part5/` (`CONVENTIONS_P5.txt`, `worklists.json`,
`claims_registry.jsonl`, `fulltext_decisions.jsonl`, `not_retrieved.jsonl`, `STEP1_DONE.txt`, the snapshot and step 1's
trial builds, and each process's directory with its `SUMMARY.txt`, `additions.jsonl`, `triage.tsv` and, for the
snowballing processes, `rounds.json`).

Every claim below names its catalog entry (`catalogue.json`, key in brackets, claim or effect id after the colon); the
entry holds the verbatim excerpt, its PDF page and its section, table or equation. Only claims whose excerpt the
verification script found on its stated page are used (PR-5.6); it matches after NFKC folding (ligatures, composed
accents), unified dashes and quotes and a tolerated line-break hyphen, a little wider than the plan's
"whitespace-normalized" (three excerpts need the NFKC step: ct-id2, lmu-c2, plmu-c1).

---

## 1. Search, screening and PRISMA counts

### 1.1 Protocol

Eligibility, the screen grades S1 to S5 and the setting-class rules were fixed in `protocol.md` before any search
(sha256 recorded in the line's running log). Engines: OpenAlex (search, references, citations), the arXiv API, Crossref
(metadata), NBER, publisher, repository and author pages for raw full text. The web search tool served discovery of
full-text locations only; no claim rests on it. Semantic Scholar was not used (no key; its public pool was not needed).
Three departures from `protocol.md` and the plan's Part 6, recorded by the result review: Semantic Scholar, which both
name (the protocol: "where it answers without a key"; its public endpoint answers), and the plan's Hugging Face papers
index and NBER, SSRN and RePEc searches were not used for discovery; the title-level code E-PRIORITY (74 decisions, 72
distinct records) is not in `protocol.md` but only in the fetch script, last modified after the searches; and the
protocol's "full text for every kept hit that can be fetched raw" was not kept (Part 1.2).
Every request carried the User-Agent `juniper-lit-review/1.0` and no other header but Accept. That string names the
project, which the plan's Part 6 rules out (no query carries project details), so it was not generic. The result review
changed the scripts' constant to `lit-review/1.0`; what was sent, and to which services, is in the Validation record.

**Part 2 (2026-12-04, from 00:15Z; brief `tmp/reeval/briefs/L1_PART2.md`).** Part 2 kept `protocol.md` unchanged and
part 1's tools, and every request carried the generic User-Agent `lit-review/1.0` and nothing else identifying. It ran
as five processes at once: the line agent (part A, the Q6 parameter check, then integration) and four workers (B1: the
sources that decide E5 and PES; B3: the kept keys never sought, the volatility screens and the retrieved but
uncataloged reports; B5: the RQ4, RQ6 and RQ9 candidates; C: snowballing and priority 2), each owning disjoint
catalog keys (`tmp/reeval/l1/part2/CONVENTIONS.txt`). The tooling changed in six ways, each stated in the script's
header:

- the rate limiter (`util/ad-hoc/2026-12-03_lmu_reeval_l1_common.py`) now holds a file lock across processes, and the
  arXiv API interval rose from 3.2 s to 6 s after the API answered "Rate exceeded" to several processes;
- the verify script (`util/ad-hoc/2026-12-03_lmu_reeval_l1_verify_citations.py`) gained `check`, which verifies chosen
  entries without writing the committed outputs, and a corrected FAIL counter. **Part 1's counter could never count a
  failure**: it tested the first six characters after the key (" E FAI"), so "0 FAIL" carried no information. Every
  failing check was still listed as UNVERIFIED, which is the count part 1's record rests on, so "216 checks, 0
  UNVERIFIED" stands;
- the build (`util/ad-hoc/2026-12-03_lmu_reeval_l1_build.py`) maps PR-2.3's utility branch (a certainty-equivalent
  gain with the source's gamma), keeps the Q6 parameter sources out of the effect tables and the review's PRISMA
  counts, records the full-text stage and the reports not retrieved, counts a query logged twice (a rerun after a rate
  limit) once, and writes `determinability.json` (counts only: Part 5);
- full-text decisions are logged with a code (FT-TOPIC, FT-ASSET, FT-NOOOS, FT-TYPE, FT-SUPERSEDED, FT-DUP) in
  `tmp/reeval/l1/part2/fulltext_decisions.jsonl`, and reports with no open route, with the routes tried, in
  `tmp/reeval/l1/part2/not_retrieved.jsonl`;
- the Q6 check (`util/ad-hoc/2026-12-04_lmu_reeval_l1_q6check.py`) and the line agent's claims on existing entries
  (`util/ad-hoc/2026-12-04_lmu_reeval_l1_part2_edits.py`) are new scripts;
- SSRN was not used: its downloads need a login or a challenge page, which the brief rules out, so a source open only
  there is recorded as not retrieved.

**Part 2's result review (2026-12-04; Validation record).** Its editor changed the tooling in four ways, each stated in
the script's header: the verify script reports a URL identifier as `I SKIP` (no registry resolves it), checks a
recorded first page for the five sources with no DOI or arXiv id, and compares each citation's year with its
identifiers' years (F2-8); the build counts determinability under both readings of the screen, with and without the
R2 values L1 computed from reported losses, labels the counts as ruled on 2026-12-04, and counts a thesis's landing page
as retrieving nothing (C2-9); `util/ad-hoc/2026-12-04_lmu_reeval_l1_review2_edits.py` makes the catalog edits; and the
Q6 check uses the two sources the review found and states each verdict's setting. Every request carried the generic
User-Agent `lit-review/1.0` and nothing else identifying.

**Part 3 (2026-12-07, from 22:59:01Z; brief `tmp/reeval/briefs/L1_PART3.md`).** Part 3 kept `protocol.md` unchanged and
wrote `protocol_part3.md` before any grade changed: how it applies each of v1.1's rulings, as decision rules a second
reader can apply to the same entry (P3-1, the screen's unit: S1 and S5 on the claim the counted effect rests on, S2 on
the counted specification's inputs, a median over specifications taking the worst S2 among them, S3 and S4 once per
source, and the counted effect chosen before its screen is read; P3-2, which headlines PR-2.2 widens and over what k;
P3-3, an R2 computed from reported losses; P3-4, an R2 against a zero forecast as a lower bound; P3-5, a pretrained
model's training data under S2; P3-6, author identity; P3-7, reviews and surveys; P3-8, the stopping rule's
accounting). It ran as five processes at once, each owning disjoint catalog keys, raw keys and search tags through a
claim registry held under a file lock (`tmp/reeval/l1/part3/CONVENTIONS_P3.txt`): the line agent (P3-A: the regrade,
item 1; the three RQ8 screens, item 5; integration) and four forks (P3-K: the records kept and never sought, item 2;
P3-U: the reports not retrieved, item 4; P3-S1: round 2's completion; P3-S2: round 3 and later, item 3). Every request
carried the generic User-Agent `lit-review/1.0` and nothing else identifying; no SSRN, login, challenge page,
TLS-verification bypass, paywall workaround, shadow library or e-mail parameter was used. The tooling changed in these
ways, each stated in the script's header:

- `util/ad-hoc/2026-12-03_lmu_reeval_l1_fetch.py`: `cites --page N` pages through a forward set, and the screening code
  `D-REVIEW` records a review or survey as discovery only (P3-7);
- `util/ad-hoc/2026-12-03_lmu_reeval_l1_verify_citations.py`: the E checks and `fillpages` cover the excerpts of the
  v1.1 screen (`screen_v11`) and of part 2's superseded per-source grades, and `check --dir part3` writes under part 3's
  directory;
- `util/ad-hoc/2026-12-03_lmu_reeval_l1_build.py`: v1.1's reading is THE reading (the screen per unit, PR-2.2's
  counted effect chosen before its screen, (O1) bounds counted apart and never in PES, (h) values recomputed by two
  algebraic forms, groups by author identity, (g)'s widening); part 2's readings are kept as records, and re-run here
  they reproduce part 2's determinability counts exactly (every cell and every PR-5.4 row); PRISMA applies part 3's
  re-screening overlay and its full-text, not-retrieved and route-key files (a retrieved file that cannot be read,
  decision `not_assessed`, is listed with its reason, never as an exclusion; a published version not retrieved is a
  version note only where the cataloged excerpts come from another version; part 3's fetch under one of the Q6 check's
  raw keys counts for the review), counts D-REVIEW records (any screen's) and budget codes apart from exclusions, and
  maps three title-level key aliases before counting kept records never sought; `identity_check.json` is no longer rewritten; `regrade_part3.json` is new;
- new: `util/ad-hoc/2026-12-07_lmu_reeval_l1_part3_tools.py` (work lists, the claim registry, the re-screening overlay)
  and `util/ad-hoc/2026-12-07_lmu_reeval_l1_part3_regrade.py` (the regrade: idempotent, every changed catalog file
  backed up once to `tmp/reeval/l1/part3/backup_cat/`).

**Part 3's result review (2026-12-08; Validation record).** Its editor changed the tooling in these ways, each stated in
the script's header: the build's `map_effect` keeps the sign of a squared correlation in its three branches, on both
paths (F3-2: v1.1's PR-2.3, ruling (a)); new, `util/ad-hoc/2026-12-08_lmu_reeval_l1_review3_edits.py` (the review's
catalog edits: idempotent, run after the part-3 regrade script, every changed file backed up once to
`tmp/reeval/l1/editor_p3/backup/`) and `util/ad-hoc/2026-12-08_lmu_reeval_l1_review3_scenarios.py` (the counts both ways,
above). The editor's tools sent no request: the only registry record they read, OpenAlex's for Becker and Leschinski,
is the one the review's lane C3 fetched, and the verify run read cached identifier responses.

**Part 4 (2026-12-10, from 14:49:58Z; brief `tmp/reeval/briefs/L1_PART4.md`).** Part 4 kept `protocol.md` and
`protocol_part3.md` unchanged and wrote `protocol_part4.md` before any grade, build or screening change: how it applies
what v1.2 adds to v1.1, as decision rules a second reader can apply to the same entry (P4-1, R4's tie-break and what
"the same standing" means in the build; P4-2, R5 and R9; P4-3, R3; P4-4, R1, R2 and R6 to R12 for a new source, each
with the part-3 rule it matches; P4-5, PR-5.6 as v1.2 scopes it: the one function that decides bearing on E5 or PES,
rounds and seeds, completeness within keyword filters, reviews, budget codes and how a record kept in two rounds is
counted; P4-6, R10's admitted routes and the `provenance_v12` record; P4-7, the backward sets' completeness check; P4-8,
the order of work). It ran as five processes at once, each owning disjoint catalog keys, raw keys and search tags
through a claim registry held under a file lock (`tmp/reeval/l1/part4/CONVENTIONS_P4.txt`): the line agent (P4-A: step
1, item 6, the build and the integration) and four forks (P4-W: the out-of-sample studies Welch and Goyal cite and the
reports not retrieved, items 1 and 7; P4-F: the in-filter citers never screened, item 2; P4-K: the records kept and
never sought, items 3 and 4; P4-S: round 3's unrun seeds, P3-S1's unrun step and round 4, items 5 and 8), and from
15:53:40Z, when P4-W finished, a fifth fork in its place (P4-X: the records P4-F's and P4-S's screens kept that no
process had claimed), so never more than five at once. Every request carried the generic User-Agent `lit-review/1.0` and
nothing else identifying; no SSRN, login, challenge page, TLS-verification bypass, paywall workaround, shadow library or
e-mail parameter was used. The tooling changed in these ways, each stated in the script's header:

- `util/ad-hoc/2026-12-03_lmu_reeval_l1_fetch.py`: `refs` no longer drops references silently. Every requested id that a
  batch lookup (OpenAlex's `openalex_id` filter, 50 ids a call) did not return is fetched singly, following OpenAlex's
  redirect for a merged work, its outcome logged in the query's entry (`refs_completeness`); `refsmissing` re-checks a
  backward set logged through the old path. Of the 47 backward sets parts 1 to 3 logged, 20 had lost 30 ids (part 3's
  own: 19 in 12 sets; the result review had counted 9 of 302 in 7); all 30 were returned singly, screened under
  `p4a_*_miss` tags in the original set's round, and five kept (Tay 2006, Jaeger 2001 and Rossi 2011 in round 3; De
  Brouwer et al. 2019 and Dey et al. 2016 in round 2), one more kept under the key an earlier screen gave it;
- `util/ad-hoc/2026-12-03_lmu_reeval_l1_verify_citations.py`: `check --dir part4`;
- `util/ad-hoc/2026-12-03_lmu_reeval_l1_build.py`: v1.2's reading is THE reading (R4's counted effect; R5's and R3's
  values); part 3's reading, re-run on part 3's catalog, reproduces its committed as-edited `determinability.json`
  exactly and is compared with v1.2's cell by cell; every source's bearing on E5 or PES comes from one function; the
  stopping rule is accounted as v1.2 scopes it (Part 1.3); part 4's re-screening overlay and its full-text,
  not-retrieved and route-key files are read and its queries counted apart; part 3's and part 2's counts are carried
  verbatim as records, `regrade_part3.json` is no longer rewritten (part 3's record), and the post-build step of
  `util/ad-hoc/2026-12-08_lmu_reeval_l1_review3_scenarios.py` is retired (its result is the carried record);
- new: `util/ad-hoc/2026-12-10_lmu_reeval_l1_part4_common.py`, `util/ad-hoc/2026-12-10_lmu_reeval_l1_part4_tools.py` and
  `util/ad-hoc/2026-12-10_lmu_reeval_l1_part4_edits.py`.

**Part 4's result review (2026-12-10; Validation record).** Its editor changed the tooling in these ways, each stated in
the script's header: the build no longer counts a kept record that a full-text decision resolves as the same report as a
cataloged source (FT-DUP or FT-SUPERSEDED, with no raw file of its own) as kept and never sought (C4-5:
`DUPLICATE_FT_CODES`; `prisma.json` lists the six apart); it lists, per round, the keyword-filtered forward sets that
logged no count of all citers, so the citers outside the filters are marked a lower bound (C4-6); its catalog reading
says `prisma.json`'s P4-5 (g) placement governs an addition's round (C4-8); its R5 mapping notes that the recorded rho
is the median-then-map reading's (F4-8); and `additions_part4.json` gains `result_review_p4_changes`. New:
`util/ad-hoc/2026-12-10_lmu_reeval_l1_review4_edits.py` (the review's catalog edits: idempotent, every changed file
backed up once to `tmp/reeval/l1/editor_p4/backup/`) and `util/ad-hoc/2026-12-10_lmu_reeval_l1_review4_scenarios.py`
(the counts both ways). The editor's tools sent no request: the edits and the verify run read the line's own extractions
and cached identifier responses.

**Part 5 (2026-12-11, from 12:14:50Z; brief `tmp/reeval/briefs/L1_PART5.md`).** Part 5 kept `protocol.md`,
`protocol_part3.md` and `protocol_part4.md` unchanged and wrote `protocol_part5.md` (P5-1 to P5-8) before any change.
The build reads part 5's working files beside part 4's, counts part 5's queries apart from 12:14:50Z, places each part-5
addition as v1.3's S9 words it, takes the count of all citers that S10's metadata queries logged for the ten
keyword-filtered sets that had none, states the coverage as a limit (`coverage_limit_part5`, P5-7), and writes
`additions_part5.json`; its part-4 and part-3 comparisons leave part 5's entries out, so they keep reproducing their
records; its labels name v1.3 through the version constant. `verify check` accepts `--dir part5`. Before part 5 wrote
anything, a snapshot of the build's inputs was taken (2026-12-11T12:18:44Z); the extended build reproduces part 4's
committed counts on it in every cell, PR-5.4 row and round field compared, and step 1's moves are that snapshot plus
step 1's files alone (Part 5).

### 1.2 PRISMA 2020 flow counts (`prisma.json`)

Part 2 counts the retrieval stage by report, not by fetch attempt: a second route to the same report, or a fetched file
that is not the report (a landing page, a third-party slide summary), no longer counts as a report of its own. It adds
the full-text stage the result review asked for (L1C-8). The Q6 parameter check's 5 queries (part 2's result review
logged two, the OpenAlex queries by which its lane C2 found Kourtis et al. and the FEDS paper) and 10 sources are
outside these counts (`prisma.json`, `q6_stream`).

| Stage | Part 1 (2026-12-03) | Parts 1 and 2 | Parts 1 to 3 | Parts 1 to 4 | Parts 1 to 5 |
| --- | --- | --- | --- | --- | --- |
| Records identified by database searches and citation tracking | 318 (25 queries) | 1,988 (65 queries; part 2's 40 queries returned 1,670) | 7,163 (132 queries; part 3's 71 returned 5,175); 3 forward queries logged with no citer to screen | 31,024 (574 queries; part 4's 442 returned 23,861) | 55,055 (994 queries; part 5's 420 returned 24,031) |
| Other methods | the 14 PDFs in `papers/` (`papers_disposition.md`); 16 of the plan's 22 named roots retrieved raw | the same 14 PDFs; 17 of the 22 roots retrieved raw (part 2 added Lehmann; Goyal, Welch and Zafirov, Rapach, Strauss and Zhou, and Jegadeesh were sought and not retrieved, as Clark and West and French and Roll were in part 1); the sources the result review named and part 1's kept keys never sought, sought by identifier | the same 14 PDFs; 19 of the 22 roots retrieved raw (part 3 added Goyal, Welch and Zafirov and Clark and West; Rapach, Strauss and Zhou (2010), Jegadeesh and French and Roll still not retrieved); item 2's 41 kept records and item 4's 29 reports sought again by identifier, and 11 kept round-2 records at P3-A's request | the same 14 PDFs; the plan's roots as part 3 left them; part 4's work lists sought by identifier (items 1 and 3 to 7) | the same 14 PDFs; the plan's roots as part 4 left them; part 5's work lists sought by identifier (kept records never sought, NBER's retries, `lin2025chart`) |
| Duplicates removed before screening | 30 | 341 | 2,058 | 13,050 | 25,679 |
| Records screened at title level | 288 | 1,647 (1,360 first screened in part 2) | 5,105 (3,466 first screened in part 3) | 17,973 (12,869 first screened in part 4) | 26,776 (11,403 first screened in part 5; 2,599 more records were coded at title level without being read, so not screened: the result review's C5-2, Part 1.3) |
| Excluded at screening (distinct records) | 243 | 1,515: off topic 683; no out-of-sample evaluation 369; not assessed by priority (E-PRIORITY) 169 (97 first decided in part 2); superseded 121; publication type 93; other asset class 58; duplicate 16; horizon 6 | 3,512: off topic 1,523; no out-of-sample evaluation 907; publication type 439; other asset class 377; superseded 197; horizon 46; duplicate 23. Apart, not exclusions: 133 reviews and surveys coded D-REVIEW (discovery only), and 58 records still holding E-PRIORITY (part 1: 58), not reached; part 2's 99 E-PRIORITY decisions were re-screened | 12,134: other asset class 1,172; duplicate 26; horizon 142; no out-of-sample evaluation 2,420; superseded 1,112; off topic 6,279; publication type 983. Apart, not exclusions: 440 reviews and surveys coded D-REVIEW, and 0 records still holding a budget code, not reached | 17,479: E-ASSET 2,139; E-DUP 26; E-HORIZON 182; E-NOOOS 3,975; E-SUPERSEDED 1,118; E-TOPIC 8,913; E-TYPE 1,126 (as part 5 delivered it, 20,078 with E-TOPIC 11,512: the result review's C5-2 re-coded P5-S's unread rule codes not screened). Apart, not exclusions: 673 reviews and surveys coded D-REVIEW, and 0 records still holding a budget code |
| Kept for full-text assessment | 45 | 132 (85 first kept in part 2). 41 were never sought, not excluded on merit: 34 of round 2's and 6 of the priority-2 searches' kept records the budget did not reach, and Andersen and Bollerslev (1998), left to the Q6 check and closed at its publisher (`kept_at_screening_never_sought`; one of the 34, Andersen, Bollerslev and Meddahi 2005, was sought by part A and not retrieved: Part 8) | 1,402 (1,167 first kept in part 3); 1,142 never sought, not excluded on merit (`kept_at_screening_never_sought`): the rounds' unread kept records (Part 1.3) | 5,399 (3,942 first kept in part 4); 4,545 never sought, not excluded on merit (`kept_at_screening_never_sought`; Part 1.3 by round), and 6 resolved in full text as the same report as a cataloged source (FT-DUP 5, FT-SUPERSEDED 1; as part 4 delivered it, 4,551 never sought: the result review's C4-5) | 8,624 (3,225 first kept in part 5); 6,890 never sought, not excluded on merit (`kept_at_screening_never_sought`; Part 1.3 by round), and 8 resolved in full text as the same report as a cataloged source |
| Reports sought / retrieved raw / not retrieved | 62 / 56 / 6 (by fetch key) | 124 / 94 / 30 (by report). For 25 the routes tried are recorded (`not_retrieved.jsonl`): none served the report without SSRN, a login or a challenge page, except Dangl and Halling's open copy, which failed TLS verification and was not bypassed. Four failed on their one attempt (HTTP 403 twice, a read timeout, a DNS failure). One, a PhD thesis, was seen only through its repository landing page | 296 / 206 / 90 (by report); the routes tried for each in part 2's and part 3's `not_retrieved.jsonl`: SSRN only, closed publishers, logins, challenge pages, refusals (HTTP 401, 403, 404, 500), a TLS failure not bypassed, a timeout, a DNS failure | 902 / 511 / 391 (by report); the routes tried for each in parts 2 to 4's `not_retrieved.jsonl` | 1,800 / 953 / 847 (by report); the routes tried for each in parts 2 to 5's `not_retrieved.jsonl` |
| Reports assessed in full text | 39 cataloged; 17 retrieved and not assessed | 94: 89 cataloged; 5 excluded with reasons (FT-TOPIC 5: four reviews and a copy of a seed-corpus PDF dispositioned OUT); none retrieved and left unassessed. Part 2 had excluded the thesis as FT-TYPE from its landing page (`tobek2019_landing`) and counted that page as a retrieved report; the result review counts it as it counts the four other landing pages and the slide summary, as retrieving nothing (C2-9) | 183 cataloged; 16 excluded with reasons (FT-ASSET 2, FT-NOOOS 11, FT-TOPIC 2, FT-TYPE 1); 5 reviews coded discovery only (FT-REVIEW); 2 retrieved and not assessed (2 unreadable scans) | 423 cataloged; 64 excluded with reasons (FT-ASSET 9, FT-HORIZON 9, FT-NOOOS 37, FT-REVIEW 1, FT-TOPIC 6, FT-TYPE 2); 7 reviews coded discovery only (FT-REVIEW); 17 retrieved and not assessed | 754 cataloged (755 as part 5 delivered it: the result review's F5-11 restored one FT-HORIZON); 139 excluded with reasons (FT-ASSET 16, FT-HORIZON 10, FT-NOOOS 78, FT-REVIEW 2, FT-SUPERSEDED 1, FT-TOPIC 21, FT-TYPE 11); 12 reviews coded discovery only (FT-REVIEW); 48 retrieved and not assessed |
| Sources screened by RQ9 (PR-5.2) / passing | 10 / 3 | 41 / 12 graded per source, the reading now applied to every source (23 graded per claim; 16 under part 2's mixed grades: Parts 5 and 7) | 108 in 133 units under v1.1's per-unit reading, 36 units passing: 28 sources pass in every unit, 6 in some (as part 3 delivered it, 40 units, 31 and 6: the result review's C3-1 to C3-3 fail four units; part 2's two readings kept as records) | 347 in 386 units under v1.2's per-unit reading, 70 units passing: 60 sources pass in every unit, 7 in some (as part 4 delivered it, 74 units, 64 and 7: the result review's C4-1, F4-2, C4-4 and F4-6 fail four units) | 578 in 648 units under v1.4's per-unit reading after the re-edit to the rulings of 2026-12-11T22:32:51Z, 117 units passing: 102 sources pass in every unit, 11 in some (R2 restores Babiak et al.'s and Almeida et al.'s three units and passes Guo and Savickas's; as part 5's result review left it, 113 units, 99 and 11; as part 5 delivered it, 117 units, 102 and 11: the result review's F5-3, F5-5 and F5-6 fail five units and its F5-1 passes one) |
| Effects cataloged / mapped by PR-2.3 | 11 / 1 | 38 / 19 | 97 / 63 values (4 computed from reported losses, ruling (h): Mandal's, Welch and Goyal's, and Wang's two, which the result review's F3-1 mapped; as part 3 delivered it, 61 values, 2 computed), and 1 (O1) lower bound counted apart | 308 / 118 values (6 computed from reported losses), and 1 (O1) lower bound(s) counted apart | 672 / 240 values (15 computed from reported losses; R3 of 2026-12-11T22:32:51Z, applied to like entries, leaves nine more hit rates unmapped; 249 as part 5's result review left it, its C5-6 leaving nine unmapped, and 258 as part 5 delivered it), and 1 (O1) lower bound(s) counted apart |

Part 1's column gives the counts part 1 reported on 2026-12-03. With the title normalization fixed at landing
(Validation record, "Landing edits"), one of its pairs (TFDNet) is a duplicate too, so 287 of the 1,647 records were
first screened in part 1.

"Not assessed by priority" (`E-PRIORITY`) counts records left unread under the budget, not records excluded on
merit. Part 2 assigned it too: 72 of the 169 records were first decided by part 1 and 97 by part 2 (99 decisions in 18
part-2 queries, 13 of them in the forward sets from Campbell and Thompson and from Welch and Goyal). Part 2 applied it
beyond the code's definition (a setting at best class 2 or 3 by title, or a statistic unlikely to map): to an S&P 500
stock-selection study (Caparrini, Arroyo and Escayola Mansilla 2024, a class-0 setting by its title) and to index
return-predictability studies among the 13, the market-wide kind's candidate evidence.

**Part 3's accounting** (`prisma.json`; the part-3 protocol's P3-7 and P3-8). P3-S1 re-screened part 2's 99 E-PRIORITY
decisions under the proper codes (93 kept, 3 E-NOOOS, 1 E-SUPERSEDED, 1 E-TYPE, 1 D-REVIEW; of the 93 kept, 6 were
cataloged, 2 excluded in full text and 27 not retrieved, and 58 were never sought, against the brief's "the kept ones
assessed in full text"), and part 3 counts E-PRIORITY and E-BUDGET apart as budget codes,
never exclusions: the 58 records still holding E-PRIORITY are all part 1's, not reached. A review or survey
coded D-REVIEW at title level is counted apart too (133 records: part 2's 32 E-TYPE codes on review titles
re-coded, and part 3's own), and four full-text exclusions of reviews are re-coded FT-REVIEW, discovery only. The
re-screening is an overlay (`tmp/reeval/l1/part3/rescreen.jsonl`): the screen files keep the original decisions.

**Part 4's accounting** (`prisma.json`; the part-4 protocol's P4-5 (e) and P4-8). Part 4 assigned no budget code: a
record it could not reach stays kept and never sought, and its round incomplete. Of the 58 records part 3's re-screen of
part 2's E-PRIORITY codes kept and never sought (the result review's C3-11), part 4 cataloged 17, excluded 2 in full
text and logged 39 not retrieved; none is still kept and never sought. Part 1's records still holding E-PRIORITY were
re-screened under the proper codes by P4-S (74 records: D-REVIEW 9, E-NOOOS 7, E-TOPIC 2, kept 56). Reviews and surveys
coded D-REVIEW at title level are counted apart (440 records), as are the records still holding a budget code (0), not
reached.

**Part 5's accounting** (`prisma.json`; the part-5 protocol's P5-4 and P5-5). Part 5 assigned no budget code: a record
it could not reach stays kept and never sought, and its round incomplete. Step 1 re-coded part 4's full-text exclusions
that v1.3 reads otherwise: two FT-NOOOS records cataloged under S1 (and a third, left not assessed by part 4,
cataloged), and six FT-HORIZON records cataloged with their claims only under S2 (FT-HORIZON now means a stated horizon
outside every tolerance). The kept records never sought were triaged by title and saved abstract (T1a, T1, T2, T3: an
order of work, never an exclusion; Part 1.3 counts them by class).

### 1.3 Snowballing and the stopping rule

Wohlin's backward and forward snowballing ran one round from three roots: forward from the LMU paper (all 47 citers
matching "financial", and the 15 most cited of 105 matching "time series forecasting"), forward from Fischer and Krauss
(the 15 most cited of 283 matching citers) and from Gu, Kelly and Xiu (15 of 133), and backward from Fischer and Krauss
(all 56 references). Round 1 added eligible sources (the one LMU-on-equities paper, `wang2024lmu`; two daily-horizon
equity papers), so the PR-5.6 rule (two consecutive rounds adding no eligible source) is NOT met. Not reached: round 2
from round 1's additions; the unscreened citers: each forward set was a keyword-filtered subset of the
citations (283 of Fischer and Krauss's 4,063 OpenAlex citers, 133 of GKX's 3,843, 47 plus 105 of the LMU paper's 322), so
about 4,048, 3,828 and 260 citers went unscreened, not 268, 118 and 90; forward snowballing from the parallel-LMU paper and
from every finance root the plan names except GKX (Welch and Goyal's and Campbell and Thompson's citers hold the
index-level literature that PR-2.2's classes 2 and 3 need: Part 5); backward snowballing from every other root; and the
plan's named roots Jegadeesh (1990) and Lehmann (1990), dropped at title level inside the Fischer and Krauss references
(E-NOOOS and E-TOPIC; E-TOPIC does not fit a weekly-reversal study of individual stocks) and never fetched.

**Part 2 (worker C; `tmp/reeval/l1/part2/C/rounds.json`, copied into `prisma.json` as `snowballing_rounds`).** Round 2
ran from round 1's five additions (kdh2017, gns2022, hippo2020, s4_2022, wang2024lmu) and from the roots round 1 had not
reached: forward from the parallel-LMU paper (all 54 OpenAlex citers) and, keyword-filtered, from Welch and Goyal and
Campbell and Thompson; backward from 12 named roots (the LMU and parallel-LMU papers, McLean and Pontiff, Harvey, Liu
and Zhu, Hansen and Lunde, Corsi, Patton, Kelly, Malamud and Zhou, Nagel, M6, Zeng et al., Gu, Kelly and Xiu); not run in round 2: backward from Welch and Goyal, Campbell and Thompson, Lehmann, Chronos and
TimesFM, and forward from the 12 other retrieved roots. Its 26
queries gave 1,479 title-level decisions and 86 distinct kept keys: 32 were already cataloged or owned by another
worker, and of the 54 new ones 12 were cataloged, 8 could not be retrieved and 34 were kept but not reached (budget).
The keyword-filtered forward sets (screened, of the citers matching the filter, of all citers): Welch and Goyal 50 of
1,585 of 4,402; Campbell and Thompson 50 of 1,184 of 3,304; Krauss, Do and Huck 30 of 341 of 1,072; Ghosh, Neufeld and
Sahoo 30 of 208 of 272; HiPPO 60 of 143 of 1,083; S4 80 under two filters (of 184 and 224) of 5,250. So about 4,352,
3,254, 1,042, 242, 1,023 and 5,170 of those citers went unscreened. Six OpenAlex searches for priority 2 screened 170
records (6 cataloged, 2 not retrievable, 6 not reached); four arXiv searches failed with HTTP 429 and are logged
unscreened. **Round 2 added 12 eligible sources, so PR-5.6's rule (two consecutive rounds adding no eligible source) is
NOT MET; round 3, from round 2's additions and the other workers' new entries, was not run (budget).** Jegadeesh
(1990) was sought and is not retrievable without a login; Lehmann (1990) was retrieved as NBER w2533 and cataloged.

**Part 3 (P3-S1 and P3-S2; `tmp/reeval/l1/part3/P3-S1/rounds.json`, `tmp/reeval/l1/part3/P3-S2/rounds.json`, copied into
`prisma.json` as `snowballing_rounds.part3`), accounted as the part-3 protocol's P3-8 defines it.** A round snowballs
backward and forward from the previous round's included sources; it is complete only when every candidate is screened
at title level and every kept record is assessed in full text or logged as not retrievable; a keyword-filtered forward
set makes it at most "complete within its filters"; E-PRIORITY is a budget code, never a merit exclusion; an eligible
source, for the rule, is one cataloged under PR-5.1 for any RQ (reviews included and marked discovery only; the count
without them beside).

Round 2's completion: P3-S1 ran the seeds round 2 had left, backward from Welch and Goyal, Campbell and Thompson and
Lehmann (both versions), and forward from Welch and Goyal and from Campbell and Thompson inside part 2's own keyword
filters, paged to the end: all 1,622 citers matching "out-of-sample equity premium" and all 1,211 matching
"out-of-sample stock return predictability" were screened, while the citers outside the filters (about 2,793 and
2,109) were not. P3-S2 ran Chronos's and TimesFM's backward sets (92 and 42 references) and re-ran part 2's four
failed arXiv searches (database searches, not a round). Round 3 (P3-S2) ran from 23 seeds (14 in both directions, 9
backward only) and from 4 more in part, and left 26 seeds unrun, among them every state-space seed; one of its forward
sets (Lopez-Lira and Tang's citers) is keyword-filtered and only its first page was screened. Per round (`prisma.json`, `stopping_rule.rounds`; an eligible addition is a source cataloged under PR-5.1 for
any RQ, its round the one whose query kept it; "bearing on E5 or PES" is the catalog's `bears_on_e5` flag):

| Round | queries | kept records | kept, never sought | budget-coded | eligible additions (without reviews) | bearing on E5 or PES | complete |
| --- | --- | --- | --- | --- | --- | --- | --- |
| 1 | 6 | 15 | 0 | 17 | 5 (5) | 3 | no |
| 2 | 48 | 972 | 799 | 0 | 79 (78) | 50 | no |
| 3 | 44 | 475 | 370 | 0 | 17 (17) | 5 | no |

Round 4 was not started. **PR-5.6's rule is NOT MET**: no round is complete (each holds kept records never sought, and
round 1 budget-coded ones), and rounds 2 and 3 each added eligible sources. Nor is any round complete within its
keyword filters: inside them, 476 matching citers of round 1's filtered forward sets (Fischer and Krauss 268, Gu, Kelly
and Xiu 118, the LMU paper 90), 900 of round 2's other than Welch and Goyal's and Campbell and Thompson's (Krauss, Do
and Huck 311; Ghosh, Neufeld and Sahoo 178; HiPPO 83; S4 144 and 184) and 249 of round 3's (Lopez-Lira and Tang) were
never screened at title level (`prisma.json`, `stopping_rule.rounds`, `keyword_filtered_forward_sets`: matching less
screened), and the citers outside those filters (this Part's part-1 and part-2 paragraphs) were not screened either.
The Fischer and Krauss, Gu, Kelly and Xiu and Krauss, Do and Huck sets hold the individual-stock daily studies that
classes 0 and 1 need. P3-S2's own count for round 3
(`tmp/reeval/l1/part3/P3-S2/SUMMARY.txt`) reads "bearing on E5 or PES" as any equity-return study.

**Part 4 (P4-W, P4-F, P4-K, P4-S and P4-X; the round queries in `tmp/reeval/l1/part4/*/rounds.json`, copied into
`prisma.json` as `snowballing_rounds.part4`), accounted as v1.2's PR-5.6 scopes it (the Overtoad's ruling of
2026-12-08T04:30:09Z; the part-4 protocol's P4-5).** The rule now counts only additions that bear on E5 or PES, and a
round counts toward it only when it is complete or complete within its stated keyword filters. "Bearing on E5 or PES" is
decided by one build function for every cataloged source (P4-5 (a): the source's own out-of-sample evaluation of
forecasts of an equity return target at a horizon within a factor 4 of a grid horizon, whether or not PR-2.3 maps its
statistic or the screen passes it; a review never). Applied to the additions parts 1 to 3 landed, it marks 3 of round
1's 5 additions, 55 of round 2's 79 and 16 of round 3's 17, where part 3's flag, as landed, marked 3, 50 and 5 of 5, 79
and 17 (v1.2's PR-5.6 records the gap in round 3). The one function marks five of round 2's landed additions that part
3's flag did not (`barendse2026sharpe`, `chang2026debate`, `chang2026hipes`, `dnx2024` and `ht2012`: each an
out-of-sample evaluation of equity return forecasts whose statistic PR-2.3 does not map, so part 3 recorded no effect)
and eleven of round 3's (`gao2025lookahead`, `guo2024newsflow`, `kelly2026pit`, `kkx2019text`, `laguerre2026`,
`liang2026priceseer`, `np2016`, `park2026joint`, `qiu2016`, `valeyre2024` and `yan2026datedgpt`), and none the other
way; of round 3's 17 it leaves out `bulut2026` alone (simulated return processes, and an exploratory 56-asset panel
whose assets the fetched text does not name: the part-4 proposal p4-h), which P3-S2's own additions record had counted.
The entries cataloged before part 4 with no equity return effect record are decided by P4-A's `oos_equity_return`
records (`tmp/reeval/l1/part4/oos_equity_return.json`, 118 entries, written before any part-4 build was read). Each
record is counted once, in the round of the earliest round query that returned it (P4-5 (g); the result review's C3-12),
so 4,545 kept records never sought, deduplicated over every query, equal the rounds' 116 (round 1), 1,388 (round 2),
1,035 (round 3), 1,991 (round 4) plus 15 kept only by database searches (4,551 as part 4 delivered it, before the result
review's C4-5 removed six records resolved in full text as duplicates). The in-filter citers never screened are counted
per keyword-filtered forward set, as distinct OpenAlex ids over the set's pages (P4-5 (h); the result review's C3-6),
and every seed a round needs (every source cataloged from the previous round's records, in both directions; a review
backward only; for round 2 also the plan's retrieved roots) is checked against the queries run (P4-5 (b)):

| Round | queries | kept records | kept, never sought | budget-coded | in-filter citers never screened | seeds not run (of needed) | parts 1 to 3's additions: all; bearing under v1.2 (part 3's flag) | part 4's additions (bearing) | complete |
| --- | --- | --- | --- | --- | --- | --- | --- | --- | --- |
| 1 | 11 | 212 | 116 | 0 | 0 | 0 (of 0) | 5; 3 (3) | 55 (54) | no |
| 2 | 105 | 1,857 | 1,388 | 0 | 0 | 50 (of 79) | 79; 55 (50) | 93 (89) | no |
| 3 | 224 | 1,298 | 1,035 | 0 | 0 | 109 (of 172) | 17; 16 (5) | 87 (86) | no |
| 4 | 192 | 1,998 | 1,991 | 0 | 0 | 17 (of 104) | 0; 0 (0) | 5 (4) | no |

Round by round (`prisma.json`, `stopping_rule.rounds`): every keyword-filtered forward set of rounds 1 to 4 has now been
screened to its end inside its logged filter (P4-F paged part 2's and part 3's sets; P4-S stated each of its own filters
before any citer was seen: `tmp/reeval/l1/part4/P4-S/rounds.json`), and every unfiltered forward set to its end, so no
round holds an in-filter citer never screened; the citers outside the filters, which "complete within its stated keyword
filters" leaves aside, are counted only where a query logged OpenAlex's count of all citers, which ten filtered sets
lack (round 1's four, five of round 2's and one of round 4's; `prisma.json`, `stopping_rule.rounds`,
`keyword_filtered_sets_without_all_citers`): at least 23,791 in round 2 and at least 728 in round 4, 13,305 in round 3
(each of its filtered sets counted), and none counted by the build in round 1, whose totals only part 1's prose records
(this Part's part-1 paragraph); P4-5 (c) and P3-8 ask for all citers (the result review's C4-6). Kept records never
sought: 116 in round 1, 1,388 in round 2, 1,035 in round 3 and 1,991 in round 4. Seeds not run in every direction: 50 of
79 in round 2, 109 of 172 in round 3 and 17 of 104 in round 4. Part 4's additions: 55 (54 bearing) in round 1, 93 (89
bearing) in round 2, 87 (86 bearing) in round 3 and 5 (4 bearing) in round 4. Round 4 is the last round with logged
queries. **PR-5.6's rule is NOT MET**: no round is complete, or complete within its stated keyword filters (each holds
kept records never sought, and rounds 2 to 4 hold seeds not run), and every round run added sources bearing on E5 or
PES, so no two consecutive rounds meet the rule. It is a budget stop, not the rule met. Two implementation corrections
were made after part 4's first trial build had been read, to match the protocol's text (post hoc as to implementation,
PR-0.5; the build's header): a forward set's screened citers are counted as distinct OpenAlex ids, where the first trial
had counted merged records (it left 63 and 33 of Welch and Goyal's and Campbell and Thompson's matching citers
"unscreened"), and a logged query that returned no citer is not an unscreened query. Two more were made after the forks
had reported, each raised by P4-K's `SUMMARY.txt`: part 4's additions are placed in their rounds by P4-5 (g), as the
never-sought keys are, each stem's own round used only where no kept decision carries its key (10 of 240 differ, each
listed in `prisma.json`, `stopping_rule.additions_round_check`); and twelve pairs of keys under which one report was
kept twice are read as one (round 2's kept-never-sought count falls from 1,401 to 1,392). The four are listed for the
Overtoad in `tmp/reeval/l1/proposed_prereg_note.txt` (part 4's section). The result review's editor made the count
follow P4-5 (c): six records kept at title level and resolved in full text as the same report as a cataloged source
(FT-DUP five, FT-SUPERSEDED one) were assessed, so they are not kept and never sought (C4-5; `prisma.json`,
`screening.kept_records_resolved_as_duplicates_at_full_text`): round 2's count falls to 1,388, round 3's to 1,035 and
round 4's to 1,991. Round 1's seed check is folded into round 2's: the build counts the plan's retrieved roots as round
2's seeds, so round 1 shows 0 of 0 (C4-9). PR-5.6's state is NOT MET either way.

**Part 5 (P5-A's step 1, P5-R, P5-J, P5-K and P5-S; the round queries in `tmp/reeval/l1/part5/*/rounds.json`, copied
into `prisma.json` as `snowballing_rounds.part5`), accounted as v1.3's PR-5.6 words it.** The Overtoad's rulings of
2026-12-10T22:53:54Z on S1 to S10 (each adopted as recommended, post hoc: PR-0.5) are v1.3's text: a rule fixed before
the evaluation data is an out-of-sample evaluation (S1, PR-5.1), a horizon never stated does not bear (S2), an equity
return target includes a price at a future date or a high or low over a window (S3) and must be shown by the source
(S8), an intraday horizon converts at the regular session (S4), a record and an addition belong to the round of the
earliest round query that returned them (S5, S9), round n + 1 snowballs from every source cataloged from round n's
records, a review backward only (S6), screened citers are distinct ids (S7), the build's post hoc corrections and the
review's C4-5 stand (S9), and a keyword-filtered set counts toward completeness within its filters only with its count
of all citers logged (S10). They confirm part 4's accounting (the part-5 protocol's P5-2 cites the P4-n each confirms).
Step 1 logged the ten missing all-citer counts (S10; one OpenAlex metadata query per set, at 12:26:34Z to 12:26:43Z,
later than the sets' own queries, so each outside-filter count is computed from counts taken at two times): round 1 0 to
7,657, round 2 23,791 to 35,261, round 4 728 to 903 as summed per set (a seed work with two filtered sets counted
once: round 1 7,379 and round 2 30,132, the result review's C5-4), each computed from counts taken at two times, so
an approximation, not an exact count. Step 1's other changes moved eligible additions
(round 1 60 to 61, round 2 172 to 177, round 3 104 to 107, round 4 5 to 5), bearing additions (round 1 57 to 57, round 2
144 to 144, round 3 102 to 104, round 4 4 to 4: the momentum-trend grid in, `yan2025hstmamba` out, in round 2) and seeds
not run (round 1 0 to 0, round 2 50 to 51, round 3 109 to 114, round 4 17 to 20). Round 5 ran from round 4's additions as counted after step 1 (the same five). The result review (2026-12-11; every
change post hoc, PR-0.5) then took the momentum-trend grid out of the bearing count (its parameters are withheld, so
P5-2's S1 does not read it out of sample: C5-7) and restored part 4's FT-HORIZON for `oaw4413866808`, whose horizon is
stated (F5-11): round 2's additions fall from 280 to 279 and its bearing ones from 243 to 242. Per round, after part 5
and its result review (`prisma.json`, `stopping_rule.rounds`; an addition's bearing by the ONE function; "complete"
gives every reason a round is not; the citers outside the filters count each seed work once, C5-4, and are labeled where
part 5's late all-citer counts enter them, C5-3):

| Round | queries | kept records | kept, never sought | budget-coded | in-filter citers never screened | citers outside the filters | seeds not run (of needed) | additions (bearing) | of them part 5's (bearing) | complete |
| --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- |
| 1 | 11 | 212 | 103 | 0 | 0 | 7,379 (in part counts taken at two times; 4 filtered sets of 3 seed works) | 0 (of 0) | 68 (63) | 8 (6) | no (103 kept records never sought; 3 kept records retrieved and not assessed in full text) |
| 2 | 205 | 2,637 | 1,987 | 0 | 0 | 31,969 (in part counts taken at two times; 19 filtered sets of 18 seed works) | 7 (of 87) | 279 (242) | 107 (99) | no (1987 kept records never sought; 22 kept records retrieved and not assessed in full text; 543 records coded at title level without being read (not screened: PR-5.6; the result review of part 5, C5-2); 7 seeds not run in every direction) |
| 3 | 473 | 3,330 | 2,803 | 0 | 0 | 29,263 (exact; 32 filtered sets) | 103 (of 279) | 167 (138) | 63 (36) | no (2803 kept records never sought; 15 kept records retrieved and not assessed in full text; 1935 records coded at title level without being read (not screened: PR-5.6; the result review of part 5, C5-2); 103 seeds not run in every direction) |
| 4 | 225 | 2,185 | 1,890 | 0 | 0 | 903 (in part counts taken at two times; 7 filtered sets) | 60 (of 167) | 90 (66) | 85 (62) | no (1890 kept records never sought; 7 kept records retrieved and not assessed in full text; 121 records coded at title level without being read (not screened: PR-5.6; the result review of part 5, C5-2); 60 seeds not run in every direction) |
| 5 | 35 | 235 | 99 | 0 | 0 | 0 (exact; 0 filtered sets) | 73 (of 90) | 68 (45) | 68 (45) | no (99 kept records never sought; 73 seeds not run in every direction) |

**PR-5.6's rule is NOT MET**: no two consecutive rounds are complete, or complete within their stated keyword filters,
while adding no source bearing on E5 or PES. **The coverage, stated as a limit** (the part-5 protocol's P5-7;
`prisma.json`, `stopping_rule.coverage_limit_part5`): per round, the records kept and never sought (with how part 5
triaged them: an order of work, never an exclusion; "not triaged" counts the kept records no part-5 triage file
classed), the records coded at title level without being read (the result review's C5-2), the kept records retrieved and not
assessed (C5-5; those a fork stopped for budget in brackets), the reports sought and not retrieved (C5-5), the seeds not
run in every direction, and the citers outside the keyword filters as counted (each seed work once):

| Round | kept, never sought (by triage class) | coded at title level without being read (not screened) | retrieved, not assessed (of them for budget) | sought, not retrieved | seeds not run | citers outside the filters | complete |
| --- | --- | --- | --- | --- | --- | --- | --- |
| 1 | 103 (T1 16, T2 69, T3 18) | 0 | 3 (3) | 18 | 0 | 7,379 (in part counts taken at two times; 4 filtered sets of 3 seed works) | no (103 kept records never sought; 3 kept records retrieved and not assessed in full text) |
| 2 | 1,987 (T1 300, T2 955, T3 715, not triaged 17) | 543 | 22 (6) | 278 | 7 | 31,969 (in part counts taken at two times; 19 filtered sets of 18 seed works) | no (1987 kept records never sought; 22 kept records retrieved and not assessed in full text; 543 records coded at title level without being read (not screened: PR-5.6; the result review of part 5, C5-2); 7 seeds not run in every direction) |
| 3 | 2,803 (T1 147, T2 1,293, T3 1,317, not triaged 46) | 1,935 | 15 (2) | 287 | 103 | 29,263 (exact; 32 filtered sets) | no (2803 kept records never sought; 15 kept records retrieved and not assessed in full text; 1935 records coded at title level without being read (not screened: PR-5.6; the result review of part 5, C5-2); 103 seeds not run in every direction) |
| 4 | 1,890 (T1 9, T2 1,341, T3 533, not triaged 7) | 121 | 7 (5) | 177 | 60 | 903 (in part counts taken at two times; 7 filtered sets) | no (1890 kept records never sought; 7 kept records retrieved and not assessed in full text; 121 records coded at title level without being read (not screened: PR-5.6; the result review of part 5, C5-2); 60 seeds not run in every direction) |
| 5 | 99 (T1 82, T2 10, T3 7) | 0 | 0 (0) | 42 | 73 | 0 (exact; 0 filtered sets) | no (99 kept records never sought; 73 seeds not run in every direction) |

Plus 8 records kept only by database searches (T2 4, T3 4), and 847 reports sought and not retrieved (Part 8) (802 of them placed in rounds 1 to 5 as the table gives them, 45 in no round). Coded E-TOPIC at title level without being read, so not screened at title level as PR-5.6 asks: P5-S's keyword rules A and B, which no protocol fixed before they ran and which changed after titles were read, coded 2,735 decisions unread; the result review re-coded 2,962 decisions on 2,673 OpenAlex records not screened (`tmp/reeval/l1/editor_p5/rescreen_review5.jsonl`; every P5-S decision on a record that carries an unread rule decision, is kept by no screen and is decided by no other process), and the build, counting a record once after its duplicate detection, finds 2,599 (round 2 543, round 3 1,935, round 4 121; C5-2; P5-S's random audit of 120 rule-B decisions re-kept 6, 5.0%, 95% interval 2.3% to 10.5%, `tmp/reeval/l1/part5/P5-S/audit_b2.txt`). Retrieved and not assessed: 48 kept records over parts 1 to 5 (21 of them part 5's, 16 of the 48 stopped for budget; one, a landing page, in no round), each leaving its round incomplete as a record never sought does (C5-5). Not started: round 6 and every later round. E-BUDGET (or E-PRIORITY) would leave its round incomplete; part 5 assigned neither code: a record it did not reach stays kept and never sought, and a retrieved report a fork did not finish is retrieved and not assessed, each leaving its round incomplete the same way. This
is a budget stop, never the rule met: L5's pre-registration proceeds with this coverage as its limit (v1.3 PR-0.7 (22);
the ruling of 2026-12-10T22:53:54Z).

**The re-edit to the rulings of 2026-12-11T22:32:51Z (session 8, 2026-12-12; v1.4).** The rulings change kinds, S2
grades, mappings and setting classes. An addition's bearing (one function for every source, `bears_on_e5_or_pes_v12`,
reads whether an effect carries one of PR-2.2's three return kinds, its equity universe and its horizon) and a round's
completeness read none of them in a way the re-edit moves (it adds return kinds to effects that carry one and moves
effects between equity universes), so PR-5.6's accounting is unchanged: every count in the two tables above, recomputed
on the re-edited catalog, equals the one before (`tmp/reeval/l1/editor_s8/scenarios.json`, `stopping_rule`;
`determinability.json`, `rulings_s8_counts_four_ways`), and the rule stays NOT MET. Ruling A1 (v1.4 PR-5.6) lets a
keyword-filtered set count toward completeness within its filters with the count of all its citers taken by a metadata
query before its round is called complete, both times recorded and the outside count labeled an approximation: the ten
sets whose count part 5's step 1 took now meet S10 as v1.4 words it (`prisma.json` labels those counts so), which
completes no round, each being incomplete for other reasons; A2 to A5 confirm the readings the counts above already
apply (the log's row of 2026-12-11T22:32:51Z).

---

## 2. Annotated bibliography (part 1: 39 sources; after part 2 and its result review: 89 review sources and 10 Q6 sources; after part 3: 183 review sources; `catalogue.json`)

Grade: PR = peer-reviewed, PR+R = peer-reviewed and replicated, PP = preprint, D = documentation. "WP" marks a citation
whose excerpts come from the fetched working paper, not the published article.

The screen results quoted inline in the part-1 and part-2 entries below are those parts' grades (per source); part 3's
grades under v1.1 are in `catalogue.json` (`screen_v11`) and in the tables of Parts 5 and 6, and they differ for some of
those entries (for example `goel2025rv`, S2 FAIL; `rahimikia2025`; `wan2026collapse` and `huang2026pretrained`, which
part 3 screened: item 5).

**Single-stock and market return predictability (RQ4).** `gkx2020` Gu, Kelly and Xiu, RFS 2020 (WP: NBER w25398), PR+R:
13 models on all CRSP stocks 1957-2016, monthly and annual, R2 against a zero forecast. `fk2018` Fischer and Krauss, EJOR
2018 (WP: FAU DP 11/2017), PR: LSTM on point-in-time S&P 500 constituents, next-day direction, 1992-2015. `kdh2017`
Krauss, Do and Huck, EJOR 2017 (WP: FAU DP 03/2016), PR: trees, nets and an ensemble, same design. `gns2022` Ghosh,
Neufeld and Sahoo, FRL 2022 (arXiv), PR: intraday direction, S&P 500 constituents 1993-2018. `stockgpt2024` Mai, arXiv
2024, PP: a generative model of daily US returns, test 2001-2023. `ct2008` Campbell and Thompson, RFS 2008 (WP: NBER
w11468), PR+R: restricted predictive regressions for the US index, monthly. `wg2008` Welch and Goyal, RFS 2008 (WP: NBER
w10483), PR+R: the market-level out-of-sample null. Part 1 neither screened it nor extracted its per-predictor monthly
results (the working paper's Table 1 gives each predictor's and the prevailing mean's out-of-sample RMSE, hence the
out-of-sample R2 exactly); part 2 did both (screen FAIL on S2; Part 3, RQ4), so it still enters no PES cell.

**Decay, multiple testing and defects (RQ9).** `mp2016` McLean and Pontiff, JF 2016 (published PDF), PR+R. `hlz2016`
Harvey, Liu and Zhu, RFS 2016 (WP: NBER w20592), PR. `hxz2020` Hou, Xue and Zhang, RFS 2020 (WP: NBER w23394), PR.
`jkp2023` Jensen, Kelly and Pedersen, JF 2023 (WP: NBER w28432), PR: the counter-evidence. `nmv2016` Novy-Marx and
Velikov, RFS 2016 (WP: NBER w20721), PR: costs. `nm2015` Novy-Marx, NBER w21329, PP: multi-signal overfitting.
`kong2026bias` Kong et al., arXiv 2026, PP: prevalence of look-ahead and survivorship bias in finance-LLM papers.

**Volatility (RQ5).** `patton2011` Patton, J. Econometrics 2011 (WP: UTS QFRC RP 175, 2006), PR: robust losses.
`corsi2009` Corsi, JFEC 2009 (published PDF), PR+R: the HAR. `hl2005` Hansen and Lunde, JAE 2005 (WP 2001) and
`hl2005_abstract` (its published abstract, EconPapers record), PR. `csv2023` Christensen, Siggaard and Veliyev, JFEC
(accepted manuscript), PR: ML against HAR on DJIA stocks. `audrino2024` Audrino and Chassot, arXiv 2024, PP: HAR not
beaten with a refined fitting scheme. `brini2026` Brini et al., arXiv 2026, PP: zero-shot foundation models against HAR.

**Irregular sampling and the clock (RQ6).** `tsiakas2004` Tsiakas, Econometric Society 2004 conference paper, PP.
`grud2018`, `latentode2019`, `mtan2021`, `seft2020`, `hawkes2017`: the seed corpus's irregular-sampling models (arXiv,
each PR).

**The LMU family, numerics and fixed-feature models (RQ1, RQ2, RQ7, RQ3).** `lmu2019` Voelker, Kaji&#263; and Eliasmith,
NeurIPS 2019, PR. `plmu2021` Chilkuri and Eliasmith, ICML 2021, PR. `hippo2020` Gu et al., NeurIPS 2020, PR. `s4_2022`
Gu, Goel and R&eacute;, ICLR 2022, PR. `rc2009` Luko&#353;evi&#269;ius and Jaeger, Computer Science Review 2009, PR.
`hmrt2022` Hastie, Montanari, Rosset and Tibshirani, Annals of Statistics 2022 (arXiv), PR. `kmz2024` Kelly, Malamud
and Zhou, JF 2024 (WP: NBER w30217), PR, contested: also an index-timing source for RQ4 (market-wide effects cataloged,
not mapped; screen FAIL on S5). `nagel2025` Nagel, NBER w34104, PP. `wang2024lmu` Wang, Li and Xu,
Data Intelligence 2024, PR: the only LMU-on-equities study found.

**Beyond sequence models (RQ8).** `m6_2023` Makridakis et al., arXiv 2023 (IJF preprint), competition report.
`zeng2023` Zeng et al., AAAI 2023 (arXiv), PR. (`gkx2020`, `kdh2017`, `csv2023`, `brini2026` above also bear on RQ8.)

**Identities (priority 3).** `ct2008` (the squared-Sharpe identity) and `xu2010` Xu, Hou, Hung and Zou, arXiv 2010, PP
(Sheppard's theorem and the Spearman-Pearson relation, read from the rendered equations).

**Part 2 additions (2026-12-04).** "Screen" is PR-5.2's result graded per source, the reading the part-2 result review
applied to every source (Part 5); where the per-claim reading differs it is given in brackets. "Not mapped" means PR-2.3
has no form for the statistic the source reports.

- *Single stocks, daily to weekly (RQ4).* `becker2018` Becker and Leschinski, Hannover Economic Papers 624 (2018), PP:
  the daily sign of the 30 DJIA stocks of January 1996, out of sample 2004-2017; screen FAIL (S1: its trading claims
  use the classifier with the best 2004-2017 hit rate; per claim PASS; under v1.1 both units fail on S2 UNCLEAR after
  part 3's result review, C3-1). `mandal2026` Mandal, arXiv 2611.40394 (2026),
  PP: next-day returns of NVIDIA and JPMorgan, walk-forward 2019-2020; screen PASS (S3 UNCLEAR; under v1.1 S3 FAIL
  after part 3's result review, C3-2, so its unit fails). `we2023` Wolff and
  Echterling, Journal of Forecasting 2024 (online 2023), PR: weekly, the historical S&P 500 constituents, out of sample
  2002-2021; screen FAIL (S5: economic claims before costs, break-even costs only, graded as Fieberg et al.'s; per claim
  PASS). `dehkordi2026` Dehkordi et al., arXiv 2611.03985 (2026), PP: a
  pre-registered, blinded test of news-reading models on point-in-time S&P 500 members, January to July 2026; screen
  FAIL (S2 UNCLEAR: its base models were released after the test period, training data undisclosed). `jkx2023` Jiang,
  Kelly and Xiu, JF 2023, PR: image-based convolutional networks, all CRSP stocks, test 2001-2019; screen PASS, not
  mapped. `gpz2025` Guijarro-Ordonez, Pelger and Zanotti, Management Science 2026, PR: daily statistical arbitrage on
  the 550 largest US stocks, 1998-2016; screen PASS, not mapped. `llt2026` Lopez-Lira and Tang, JFE 2026, PR: language
  model scores of news, US stocks 2021-2024; screen FAIL (S5), not mapped. `lehmann1990` Lehmann, QJE 1990 (WP: NBER
  w2533), PR: weekly reversals of NYSE and AMEX stocks, 1962-1986, a plan root; screen PASS (S3 UNCLEAR), not mapped.
  `fieberg2022` Fieberg, Metko, Poddig and Loy, OR Spectrum 2023, PR: European stocks, monthly, R2 against a zero
  forecast; screen FAIL (S5; per claim PASS, its effects unmapped).
- *Indexes (RQ4, the market-wide kind).* `wg2008` now carries one effect, the median of its 15 monthly per-specification
  out-of-sample R2 (each computed from its out-of-sample RMSE and the prevailing mean's; the 15 are kept under
  `per_specification`, not as effects), and is screened (FAIL: S2 UNCLEAR; per specification PASS). `nrtz2014` Neely,
  Rapach, Tu and Zhou, Management Science 2014 (WP: St. Louis Fed 2010-008H), PR: screen FAIL (S2, per specification
  too for its headline). `fsc2011` Ferreira and Santa-Clara, JFE 2011 (WP: NBER w14571), PR: screen FAIL (S2, S5).
  `rrz2016` Rapach, Ringgenberg and Zhou, JFE 2016, PR: short interest, monthly and quarterly; screen FAIL (S2 UNCLEAR
  and S5, graded per source; per claim PASS). `kp2013` Kelly and Pruitt, JF 2013 (WP 2012), PR: screen FAIL (S2, S5).
  `babiak2026` Babiak and Barunik, Journal of Empirical Finance 2026, PR: neural networks on the S&P 500, monthly; screen
  FAIL (S2). Part 1's `ct2008` fails S2 per source and passes per specification; `gkx2020` now fails S5 per source (its
  economic claims are before costs; per claim PASS).
- *Decay, multiple testing and defects (RQ9).* `chenzimm2020` Chen and Zimmermann, Review of Asset Pricing Studies 2020
  (WP: FEDS 2018-033), PR: screen PASS. `gl2023` Glasserman and Lin, Journal of Financial Data Science 2024 (arXiv
  2309.17322), PR: look-ahead in language-model backtests; screen PASS. `ahm2019` Arnott, Harvey and Markowitz,
  Journal of Financial Data Science 2019, PR: a backtesting protocol (no effect, not screened).
- *Volatility (RQ5).* Screened now: `corsi2009` FAIL per source (S1: its ARFIMA comparator is estimated on the whole
  sample; per claim PASS, its HAR-against-AR comparison clean); `hl2005` PASS (S3 UNCLEAR); `hl2005_abstract` FAIL (S1, S2 and S3
  UNCLEAR: an abstract states none of them); `brini2026` FAIL (S3: its equities are survivors; S1 UNCLEAR). New: `zhang2023` Zhang, Zhang, Cucuringu and Qian, JFEC
  2024 (arXiv 2202.08962), PR, screen FAIL (S3); `kilic2026` Kilic, FEDS 2025-061r1 (2026), PP, screen FAIL (S3, S5);
  `pollok2025` Pollok, arXiv 2506.07928 (2025), PP, screen FAIL (S5; S1 UNCLEAR).
- *Irregular sampling and the clock (RQ6).* `chan1994` Chan, Fong and Stulz (1994; NBER working paper), PP; `cfc2022`
  Hasani et al., Nature Machine Intelligence 2022, PR (no financial data).
- *The LMU family, numerics, fixed features, foundation models (RQ1, RQ2, RQ7, RQ8).* `film2022` Zhou et al. (FiLM),
  NeurIPS 2022; `s4d2022` Gu, Gupta, Goel and Re, NeurIPS 2022; `dss2022` Gupta, Gu and Berant, NeurIPS 2022;
  `lru2023` Orvieto et al., ICML 2023; `lssl2021` Gu et al., NeurIPS 2021; `hippo_train2022` Gu et al., ICLR 2023;
  `ngrc2021` Gauthier et al., Nature Communications 2021; `qrc2026` Li et al., Physical Review Research 2026 (screen
  FAIL: S1, S2 UNCLEAR); `chronos2024` Ansari et al., TMLR 2024; `timesfm2024` Das et al., ICML 2024; all PR.
- *Snowballing round 2 and the priority-2 searches (worker C).* RQ4: `mw2019` Martin and Wagner, JF 2019 (the
  accepted manuscript), PR: option-implied expected returns of S&P 500 stocks, 1996-2014; screen PASS. RQ3 and RQ4:
  `finmamba2026` Hu et al., KDD-MLF workshop 2026, PR (workshop), screen FAIL (S5); `fjellstrom2022` Fjellström, IEEE conference paper 2022, PR,
  screen FAIL (S3, S5). RQ5: `abdl2003` Andersen, Bollerslev, Diebold and Labys, Econometrica 2003, PR+R (exchange
  rates; screen PASS); `goel2025rv` Goel et al. (2025), PP (equity indexes; screen PASS). RQ8: `rahimikia2025`
  Rahimikia, Ni and Wang, arXiv (2025), PP, screen FAIL (S5); `wan2026collapse` Wan et al. (2026), PP, and
  `huang2026pretrained` Huang (2026), PR, both not screened; `elsayed2021` Elsayed et al. (2021), PP. RQ1 and RQ2:
  `gallicchio2024rmn` Gallicchio and Ceni, ESANN 2024, PR (a fixed Legendre memory with a ridge readout on the last
  state); `lmulang2021` Chilkuri et al. (2021), PP; `s5_2023` Smith, Warrington and Linderman, ICLR 2023, PR;
  `yu2024robust` Yu et al. (2023, ICLR 2024), PR; `hippolegs_num2026` Park, Suh and Hong (2024), PP. RQ7: `mm2022rf`
  Mei and Montanari, Communications on Pure and Applied Mathematics 2022, PR; `fallahgoul2025` Fallahgoul, arXiv
  (2025), PP; `coudenhove2026` de Coudenhove et al. (2026), PP. RQ9: `buczynski2021` Buczynski, Cuzzolin and Sahakian
  (2021), a structured review of 27 experiments (discovery and counts only).
- *The Q6 parameter check (part A; not E5 or PES evidence, outside the review's counts).* `cz2022` Chen and Velikov,
  JFQA 2023 (WP: FEDS 2020-039); `fim2012` Frazzini, Israel and Moskowitz (2012 working paper); `hagstromer2021`
  Hagströmer, JFE 2021 (WP 2019); `davolio2002` D'Avolio, JFE 2002; `dd2014` Drechsler and Drechsler, NBER w20282;
  `dkr2025` Daniel, Klos and Rottke (2025 conference draft); `mm2017` Moreira and Muir, JF 2017 (WP: NBER w22208);
  `bek2011` Brownlees, Engle and Kelly, Journal of Risk 2011 (the authors' online appendix). Added by part 2's result
  review (found by its lane C2, raw-fetched by its editor): `kourtis2016` Kourtis, Markellos and Symeonidis, Journal of
  Futures Markets 2016 (the authors' manuscript), PR: HAR against GJR-GARCH(1,1) by QLIKE on 13 equity indexes;
  `huang2024feds` Huang, Jorion, Lee and Schwarz, FEDS 2024-080, PP: commission-free retail market orders, 2021-2023.

**Part 3's 94 new sources**, grouped by their first RQ: key, authors and year, the grade as cataloged, the
process that added it (P3-K: item 2; P3-U: item 4 and its follow-up; P3-S1: round 2's completion; P3-S2: round 3),
and the v1.1 screen's result (MIXED: some units pass). Each entry's claims, effects, units and author identities are
in `catalogue.json`; Part 3 synthesizes them.

- *RQ4.* `abhyankar2012` Abhyankar, Basu and Stremme (2012), peer-reviewed (JFQA), P3-K: screen FAIL;
  `barunik2024dist` Baruník, Hronec and Tobek (2024), preprint, P3-S2: screen FAIL; `chang2026rnn` Chang and Lyu
  (2026), preprint, P3-S2: screen FAIL; `chang2026weekly` Chang and Ochieng (2026), peer-reviewed article, P3-S1:
  screen PASS; `chen2025chatgpt` Chen et al. (2025), preprint, P3-S1: screen FAIL; `chen2026lookahead` Chen et al.
  (2026), preprint, P3-S1: screen PASS; `egt2013` Elliott, Gargano and Timmermann (2013), peer-reviewed (J.
  Econometrics 2013); excerpts from the working paper, P3-K: screen FAIL; `fang2026csihf` Fang and Ślepaczuk (2026),
  preprint, P3-S1: screen PASS; `feng2018deep` Feng, He and Polson (2018), preprint, P3-S1: not screened;
  `guo2024newsflow` Guo and Hauptmann (2024), conference paper, P3-S2: screen FAIL; `gwz2024` Goyal, Welch and Zafirov
  (2024), peer-reviewed (Review of Financial Studies), P3-U: screen FAIL; `hargreaves2026asx` Hargreaves and Le Trung
  (2026), peer-reviewed article, P3-S1: screen FAIL; `hjalmarsson2010` Hjalmarsson (2009), working paper version of a
  journal article, P3-S2: screen FAIL; `hjtz2015` Huang et al. (2015), peer-reviewed (RFS), P3-K: screen FAIL;
  `jalali2026mag7` Jalali, Najand and Cohen (2026), peer-reviewed article, P3-S1: screen FAIL; `jamil2026morocco`
  Jamil, El Yamlahi and Bouayad Amine (2026), peer-reviewed article, P3-S1: not screened; `jlmz2019` Jiang et al.
  (2019), peer-reviewed (JFE), P3-K: screen FAIL (S2 UNCLEAR on its 2011 lexicon, the result review's C3-3; part 3
  graded it PASS); `kang2025korea` Kang, Ryu and Webb (2025), peer-reviewed article,
  P3-S1: screen PASS; `kelly2026pit` Kelly et al. (2026), preprint, P3-S2: screen FAIL; `kharitonov2026news`
  Kharitonov and Algazinov (2026), preprint (technical report), P3-S1: screen FAIL; `kj2014` Kelly and Jiang (2014),
  peer-reviewed (RFS 2014); excerpts from the NBER working paper, P3-K: screen PASS; `kkx2019text` Ke, Kelly and Xiu
  (2019), working paper, P3-S2: screen MIXED; `laguerre2026` Laguerre (2026), preprint, P3-S2: screen FAIL;
  `lai2025attention` Lai (2025), preprint, P3-S2: screen FAIL; `lai2025mlp` Lai (2025), preprint, P3-S1: screen FAIL;
  `li2026dee` Li (2026), peer-reviewed conference paper (text from the arXiv copy), P3-S1: screen FAIL;
  `liang2026priceseer` Liang et al. (2025), preprint, P3-S2: screen FAIL; `liu2026candle` Liu and Zheng (2026),
  peer-reviewed article (text from the arXiv copy), P3-S1: screen PASS; `liu2026etf` Liu (2026), conference paper
  (proceedings; peer review not stated), P3-S1: screen PASS; `liu2026trends` Liu (2026), preprint, P3-S1: screen PASS;
  `lns2013` Li, Ng and Swaminathan (2013), peer-reviewed (JFE 2013); excerpts from the authors' manuscript, P3-K:
  screen FAIL; `manahov2026tcn` Manahov, Hou and Stafylas (2026), peer-reviewed article (accepted manuscript), P3-S1:
  screen FAIL; `marconi2026` Marconi (2025), preprint (arXiv), P3-U: screen FAIL; `markovic2026aapl` Marković and
  Dukić (2026), conference paper (proceedings; peer review not stated), P3-S1: screen FAIL; `martin2017` Martin
  (2017), peer-reviewed (QJE), P3-K: screen PASS; `martin2022` Martin and Nagel (2022), peer-reviewed (JFE), P3-K:
  screen PASS; `mehrabian2025` Mehrabian et al. (2025), peer-reviewed (ICASSP conference); excerpts from the arXiv
  version, P3-K: screen FAIL; `ng2015oil` Narayan and Gupta (2015), peer-reviewed article (authors' manuscript),
  P3-S1: screen FAIL; `np2016` Nyberg and Pönkä (2016), working paper version of a journal article, P3-S2: screen
  FAIL; `oaw3003243649` Lee (2020), preprint (arXiv), P3-U: screen PASS; `oaw3015751288` Wong et al. (2022),
  peer-reviewed article (Intelligent Systems in Accounting, Finance and Management, 2022); text read from the arXiv v4
  preprint, P3-U: screen PASS; `oaw4310147724` Messmer and Audrino (2022), peer-reviewed article (Forecasting, MDPI),
  P3-U: screen PASS; `oaw4367692654` Xie, Sun and Fan (2023), peer-reviewed article (Financial Innovation, 2023),
  P3-U: screen MIXED; `oaw4399268403` Wang (2024), peer-reviewed article (Financial Innovation, 2024), P3-U: screen
  FAIL; `oaw7201884821` Döbelt (2026), preprint (arXiv), P3-U: screen FAIL; `oaw7225260409` Song and Ding (2026),
  preprint (arXiv), P3-U: screen FAIL; `pallavi2022sp500` Pallavi (2022), journal article (peer review not stated),
  P3-S1: screen FAIL; `park2026joint` Park (2026), preprint, P3-S2: screen FAIL; `ptv2014` Pettenuzzo, Timmermann and
  Valkanov (2014), peer-reviewed (JFE 2014); excerpts from the working paper, P3-K: screen FAIL; `qin2026csi300` Qin
  (2026), conference paper (proceedings; peer review not stated), P3-S1: screen FAIL; `qiu2016` Qiu and Song (2016),
  journal article, P3-S2: screen FAIL; `salotra2026tsx` Salotra and Pinsky (2026), peer-reviewed article, P3-S1: not
  screened; `sitaula2026sp500` Sitaula and Opitz (2026), preprint, P3-S1: screen FAIL; `swamy2026frontier` Swamy B et
  al. (2026), peer-reviewed article, P3-S1: not screened; `tan2025magnet` Tan et al. (2025), preprint, P3-S1: not
  screened; `tian2026ekflstm` Tian et al. (2026), peer-reviewed article, P3-S1: not screened; `ugwunze2026gamlss`
  Ugwunze et al. (2026), peer-reviewed article, P3-S1: screen FAIL; `upadhyay2026` Upadhyay (2026), preprint, P3-S2:
  screen MIXED; `valeyre2024` Valeyre and Aboura (2024), preprint, P3-S2: screen FAIL; `wang2026sector` Wang (2026),
  conference paper (proceedings; peer review not stated), P3-S1: screen PASS; `yae2023r2hack` Yae and Luo (2023),
  peer-reviewed article, P3-S1: screen FAIL; `yan2025hstmamba` Yan, Wang and Tan (2025), peer-reviewed conference
  paper (text from the arXiv copy), P3-S1: not screened; `yan2026datedgpt` Yan et al. (2026), preprint, P3-S2: screen
  FAIL; `zhou2023dnn` Zhou, Zhou and Long (2023), peer-reviewed article, P3-S1: screen FAIL.
- *RQ9.* `barendse2026sharpe` Barendse and Cheng (2026), preprint, P3-S1: not screened; `bbpz2014` Bailey et al.
  (2014), peer-reviewed (Notices of the AMS), P3-U: not screened; `cgs2020` Chordia, Goyal and Saretto (2020),
  peer-reviewed (Review of Financial Studies), P3-U: not screened; `cw2005` Clark and West (2007), peer-reviewed
  (Journal of Econometrics; excerpts from the NBER working paper), P3-U: not screened; `dehaan2026tfm` deHaan and
  Huang (2026), preprint, P3-S1: not screened; `dnx2024` Da, Nagel and Xiu (2024), preprint (NBER working paper),
  P3-K: not screened; `gao2025lookahead` Gao, Jiang and Yan (2025), preprint, P3-S2: screen FAIL; `ht2012` Hansen and
  Timmermann (2012), preprint (working paper), P3-K: not screened; `jm2020` Jacobs and Müller (2020), peer-reviewed
  (Journal of Financial Economics; excerpts from the accepted manuscript), P3-U: not screened; `liu2026agents` Liu
  (2026), preprint, P3-S1: not screened.
- *RQ5.* `abm2004` Andersen, Bollerslev and Meddahi (2004), peer-reviewed (IER 2004); excerpts from the CIRANO working
  paper, P3-K: not screened; `abm2005` Andersen, Bollerslev and Meddahi (2005), peer-reviewed (Econometrica), P3-K:
  screen FAIL; `bollerslev2018risk` Bollerslev et al. (2018), peer-reviewed (RFS), P3-K: screen PASS; `cheng2021`
  Cheng, Swanson and Yang (2021), peer-reviewed (J. Empirical Finance 2021); excerpts from the working paper, P3-K:
  screen FAIL; `jheng2026` Jheng et al. (2026), peer-reviewed (journal), P3-K: screen FAIL.
- *RQ1.* `inubushi2017` Inubushi and Yoshimura (2017), peer-reviewed (Scientific Reports), P3-K: not screened;
  `lmuformer2024` Liu et al. (2024), peer-reviewed (ICLR 2024), P3-K: not screened; `voelker2018` Voelker and
  Eliasmith (2018), peer-reviewed (Neural Computation), P3-U: not screened; `yu2025hope` Yu, Mahoney and Erichson
  (2024), preprint (arXiv), P3-K: not screened.
- *RQ2.* `kadiyala2025mamba` Kadiyala and Mirzaeinia (2025), preprint, P3-S1: not screened; `liang2026blockdiag` Liang
  and Li (2026), peer-reviewed (Knowledge-Based Systems); excerpts from the arXiv version, P3-K: not screened;
  `shuvo2026mamba` Shuvo et al. (2026), peer-reviewed article, P3-S1: not screened.
- *RQ7.* `grigoryeva2015` Grigoryeva et al. (2015), peer-reviewed (Scientific Reports), P3-K: not screened;
  `rahimi2007` Rahimi and Recht (2007), peer-reviewed (NeurIPS 2007), P3-K: not screened.
- *RQ8.* `andreoletti2026collapse` Andreoletti (2026), preprint, P3-S1: not screened; `bulut2026` Bulut (2026),
  preprint, P3-S2: screen FAIL; `chang2026debate` Chang and Chung (2026), peer-reviewed article, P3-S1: not screened;
  `chang2026hipes` Chang and Chung (2026), peer-reviewed article, P3-S1: not screened; `kronos2026` Shi et al. (2026),
  peer-reviewed (AAAI conference), P3-K: screen FAIL.
- *methods.* `prisma2020` Page et al. (2021), documentation (a reporting guideline, peer-reviewed), P3-U: not
  screened.

### Part 4's additions (240 sources; `additions_part4.json`)

Each entry: its RQs, catalog key and citation, the fork that cataloged it, the round the build counts it in (P4-5 (g);
where the fork's stem recorded another, that one beside it: Part 1.3), whether it bears on E5 or PES under v1.2's
definition (P4-5 (a)), and its screen result under v1.2 (P3-1 with P4-4). The claims, effects, grades and excerpts are
in `catalogue.json`.

- *RQ4.* `abdulrahman2022` Al-Nefaie, A. H. and Aldhyani, T. H. H. (2022). Predicting Close Price in Emerging Saudi
  Stock Exchange: Time Series Models. Electronics 11(21), 3443; P4-K, round 2, bears on E5 or PES; screen FAIL.
- *RQ3, RQ4.* `anam2026` Anam, S., Shamsuddin, M. R., Kustiawan, E., Mahanani, D. M. and Yusuf, F. I. (2026). Grey
  Wolf-Optimized XGBoost Regressor for Stock Index Prediction with Financial Features. BAREKENG: Jurnal Ilmu Matematika
  dan Terapan 20(3), 2131-2150; P4-K, round 3, bears on E5 or PES; screen FAIL.
- *RQ5.* `arneric2014` Arnerić, J., Poklepović, T. and Aljinović, Z. (2014). GARCH based artificial neural networks in
  forecasting conditional variance of stock returns. Croatian Operational Research Review 5(2), 329-343; P4-K, round 3,
  does not bear on E5 or PES; screen FAIL.
- *RQ4, RQ9.* `azevedo2023` Azevedo, V., Kaiser, G. S. and Mueller, S. (2023). Stock market anomalies and machine
  learning across the globe. Journal of Asset Management 24(5), 419-441; P4-K, round 3, bears on E5 or PES; screen FAIL.
- *RQ4.* `bk2010` van Binsbergen, J. H. and Koijen, R. S. J. (2010). Predictive Regressions: A Present-Value Approach.
  Journal of Finance 65(4), 1439-1471 (WP: NBER Working Paper 16263, 2010); P4-K, round 2, bears on E5 or PES; screen
  PASS.
- *RQ3, RQ4.* `borisovna2026` Gribanova, E., Viktorenko, E. and Gerasimov, R. (2026). Forecasting Dynamics of Stock
  Based on Sparse Neural Networks and Large Language Models. Journal of Corporate Finance Research 19(4), 88-104; P4-K,
  round 3, bears on E5 or PES; screen FAIL.
- *RQ3, RQ4.* `borovykh2018` Borovykh, A., Bohte, S. and Oosterlee, C. W. (2018). Dilated convolutional neural networks
  for time series forecasting. Journal of Computational Finance (2018/2019); P4-K, round 2, bears on E5 or PES; screen
  FAIL.
- *RQ4, RQ7.* `borup2022` Borup, D., Christensen, B. J., Mühlbach, N. S. and Nielsen, M. S. (2023). Targeting predictors
  in random forest regression. International Journal of Forecasting 39(2), 841-868 (preprint: arXiv 2004.01411); P4-K,
  round 2, bears on E5 or PES; screen FAIL.
- *RQ3, RQ4, RQ5.* `botunac2025` Botunac, I., Petković, T. and Bosna, J. (2025). Automated Trading Framework Using
  LLM-Driven Features and Deep Reinforcement Learning. Big Data and Cognitive Computing 9(12), 317; P4-K, round 3, bears
  on E5 or PES; screen FAIL.
- *RQ9, RQ4.* `bs2012` Bajgrowicz, P. and Scaillet, O. (2012). Technical trading revisited: False discoveries,
  persistence tests, and transaction costs. Journal of Financial Economics 106(3), 473-491; P4-W, round 2, bears on E5
  or PES; screen FAIL.
- *RQ8, RQ4, RQ9.* `chen2024chatgptextrap` Chen, S., Green, T. C., Gulen, H. and Zhou, D. (2024). What Does ChatGPT Make
  of Historical Stock Returns? Extrapolation and Miscalibration in LLM Stock Return Forecasts. arXiv 2409.11540; P4-K,
  round 3, bears on E5 or PES; screen FAIL.
- *RQ4.* `chen2025twostage` Chen, Q. (2025). A Two-Stage Framework for Stock Price Prediction: LLM-Based Forecasting
  with Risk-Aware PPO Adjustment. Journal of Computer and Communications 13(4), 120-139; P4-K, round 3, bears on E5 or
  PES; screen FAIL.
- *RQ4.* `chen2026agentic` Chen, Z. and Pu, D. (2026). Autonomous Market Intelligence: Agentic AI Nowcasting Predicts
  Stock Returns. arXiv:2601.11958v1; P4-K, round 3, bears on E5 or PES; screen PASS.
- *RQ4, RQ7.* `chen2026rhyme` Chen, H., Liu, H., Wu, K. and Zhou, D. (2026). When Price Charts Rhyme: Historical Visual
  Retrieval for Stock Return Prediction. arXiv 2611.23723; P4-K, round 3, bears on E5 or PES; screen PASS.
- *RQ4.* `chen2026sharp` Chen, X., Zhu, W., Zheng, S., Rasul, K., Deng, Y. and Li, H. (2026). SHARP: A Self-Evolving
  Human-Auditable Rubric Policy for Financial Trading Agents. arXiv:2605.06822v1; P4-K, round 3, bears on E5 or PES;
  screen FAIL.
- *RQ3, RQ4.* `cheong2021` Cheong, J., Lee, H. and Kang, M. (2021). Stock Index Prediction using Cointegration test and
  Quantile Loss. arXiv:2109.15045; P4-K, round 3, bears on E5 or PES; screen FAIL.
- *RQ4, RQ7.* `cpz2024` Chen, L., Pelger, M. and Zhu, J. (2024). Deep Learning in Asset Pricing. Management Science
  70(2), 714-750 (preprint: arXiv 1904.00745); P4-K, round 2, bears on E5 or PES; screen FAIL.
- *RQ1, RQ2.* `dejong2019` de Jong, J., Voelker, A. R., van Rijn, H., Stewart, T. C. and Eliasmith, C. (2019). Flexible
  Timing with Delay Networks - The Scalar Property and Neural Scaling. Conference paper (International Conference on
  Cognitive Modelling, 2019); P4-W, round 2, does not bear on E5 or PES; screen NOT SCREENED.
- *RQ4, RQ8.* `deng2024fewshot` Deng, Y., He, X., Hu, J. and Yiu, S.-M. (2024). Enhancing Few-Shot Stock Trend
  Prediction with Large Language Models. arXiv 2407.09003; P4-K, round 3, bears on E5 or PES; screen FAIL.
- *RQ4.* `ding2014events` Ding, X., Zhang, Y., Liu, T. and Duan, J. (2014). Using Structured Events to Predict Stock
  Price Movement: An Empirical Investigation. Proceedings of the 2014 Conference on Empirical Methods in Natural
  Language Processing (EMNLP), 1415-1425; P4-K, round 3, bears on E5 or PES; screen FAIL.
- *RQ4, RQ3.* `ding2015deep` Ding, X., Zhang, Y., Liu, T. and Duan, J. (2015). Deep Learning for Event-Driven Stock
  Prediction. Proceedings of the Twenty-Fourth International Joint Conference on Artificial Intelligence (IJCAI 2015);
  P4-K, round 3, bears on E5 or PES; screen FAIL.
- *RQ4, RQ8.* `ding2023llm` Ding, Y., Jia, S., Ma, T., Mao, B., Zhou, X., Li, L. and Han, D. (2023). Integrating Stock
  Features and Global Information via Large Language Models for Enhanced Stock Return Prediction. arXiv 2310.05627;
  P4-K, round 3, bears on E5 or PES; screen FAIL.
- *RQ4.* `ding2024tradexpert` Ding, Q., Shi, H., Guo, J. and Liu, B. (2024). TradExpert: Revolutionizing Trading with
  Mixture of Expert LLMs. arXiv:2411.00782v2 (May 2025; ICLR 2025 workshop on Advances in Financial AI); P4-K, round 3,
  bears on E5 or PES; screen FAIL.
- *RQ3, RQ4.* `ding2026` Ding, J., Shen, T. and Tan, L. (2026). Human-Like and Machine Learning from Stock Charts:
  Complementary or Redundant? Working paper (version of November 18, 2026); P4-K, round 3, bears on E5 or PES; screen
  PASS.
- *RQ8, RQ4.* `elahi2024` Elahi, A. and Taghvaei, F. (2024). Combining Financial Data and News Articles for Stock Price
  Movement Prediction Using Large Language Models. 2024 IEEE International Conference on Big Data (BigData), 4875-4883
  (preprint: arXiv 2411.01368); P4-K, round 3, bears on E5 or PES; screen FAIL.
- *RQ4, RQ7.* `epstein2025attn` Epstein, E. L., Wang, R., Choi, J. and Pelger, M. (2025). Attention Factors for
  Statistical Arbitrage. Proceedings of the 6th ACM International Conference on AI in Finance (ICAIF '25), 396-404
  (preprint: arXiv 2510.11616); P4-K, round 3, bears on E5 or PES; screen FAIL.
- *RQ4.* `fieberg2024rdc` Fieberg, C., Liedtke, G. and Poddig, T. (2024). Recurrent double-conditional factor model. OR
  Spectrum 47(1), 205-254 (online 2024, issue of 2025); P4-K, round 3, bears on E5 or PES; screen PASS.
- *RQ4.* `fpx2023dlfactor` Feng, G., He, J., Polson, N. G. and Xu, J. (2023). Deep Learning in Characteristics-Sorted
  Factor Models. Journal of Financial and Quantitative Analysis 59(7), 3001-3036 (issued online 2023, print 2024); P4-K,
  round 1 (its stem: round 3), bears on E5 or PES; screen FAIL.
- *RQ3, RQ4.* `gami2026` Gami, D. and Jha, A. K. (2026). The "Equity Sniper" Protocol: A Precision-optimised Framework
  for Predicting Extreme Alpha Moves via Precursor Signals. International Journal of Intelligent Engineering and Systems
  19(5), 828-842; P4-K, round 3, bears on E5 or PES; screen FAIL.
- *RQ4, RQ3.* `gezici2024` Gezici, A. H. B. and Sefer, E. (2024). Deep Transformer-Based Asset Price and Direction
  Prediction. IEEE Access 12, 24164-24178; P4-K, round 2, bears on E5 or PES; screen FAIL.
- *RQ4.* `gupta2023investar` Gupta, U. (2023). GPT-InvestAR: Enhancing Stock Investment Strategies through Annual Report
  Analysis with Large Language Models. arXiv:2309.03079v1; P4-K, round 3, bears on E5 or PES; screen FAIL.
- *RQ4.* `huang2026factor` Huang, A. Y. and Fan, Z. (2026). Beyond Prompting: An Autonomous Framework for Systematic
  Factor Investing via Agentic AI. arXiv:2603.14288v2; P4-K, round 3, bears on E5 or PES; screen FAIL.
- *RQ7.* `jaeger2004` Jaeger, H. and Haas, H. (2004). Harnessing Nonlinearity: Predicting Chaotic Systems and Saving
  Energy in Wireless Communication. Science 304(5667), 78-80 (read as the authors' preprint); P4-W, round 2, does not
  bear on E5 or PES; screen NOT SCREENED.
- *RQ4.* `jeon2026blind` Jeon, J. and Lee, H. (2026). Can Blindfolded LLMs Still Trade? An Anonymization-First Framework
  for Portfolio Optimization. arXiv:2603.17692v1 (ICLR 2026 workshop on Advances in Financial AI); P4-K, round 3, bears
  on E5 or PES; screen FAIL.
- *RQ4.* `kirtac2025` Kirtac, K. and Germano, G. (2025). Leveraging LLM-based sentiment analysis for portfolio
  optimization with proximal policy optimization. Proceedings of the Workshop for Research on Agent Language Models
  (REALM 2025), ACL Anthology; P4-K, round 3, bears on E5 or PES; screen FAIL.
- *RQ4, RQ8.* `koa2024` Koa, K. J. L., Ma, Y., Ng, R. and Chua, T.-S. (2024). Learning to Generate Explainable Stock
  Predictions using Self-Reflective Large Language Models. Proceedings of the ACM Web Conference 2024, 4304-4315
  (preprint: arXiv 2402.03659); P4-K, round 3, bears on E5 or PES; screen FAIL.
- *RQ4, RQ9.* `kottas2026` Kottas, F. (2026). Do Daily Adaptive Machine Learning Stock Rankings Survive Trading Costs?
  Evidence from Cross-Sectional Technical Signals. Economies 14(9), 393; P4-K, round 3, bears on E5 or PES; screen FAIL.
- *RQ4, RQ9.* `lee2019dqn` Lee, J., Kim, R., Koh, Y. and Kang, J. (2019). Global Stock Market Prediction Based on Stock
  Chart Images Using Deep Q-Network. IEEE Access 7, 167260-167277 (preprint: arXiv 1902.10948); P4-K, round 2, bears on
  E5 or PES; screen FAIL.
- *RQ4.* `legrice2026` Le Grice, J. (2026). Tabular Deep Learning for Algorithmic Trading: Cross-Regime Bayesian
  Optimisation for Equity Signal Generation. arXiv:2608.27076v1; P4-K, round 3, bears on E5 or PES; screen FAIL.
- *RQ4, RQ3.* `li2022cluster` Li, M., Zhu, Y., Shen, Y. and Angelova, M. (2022). Clustering-enhanced stock price
  prediction using deep learning. World Wide Web 26(1), 207-232 (2023); P4-K, round 2, bears on E5 or PES; screen FAIL.
- *RQ4, RQ8.* `li2024causalstock` Li, S., Sun, Y., Lin, Y., Gao, X., Shang, S. and Yan, R. (2024). CausalStock: Deep
  End-to-end Causal Discovery for News-driven Multi-stock Movement Prediction. Advances in Neural Information Processing
  Systems 37, 47432-47454 (preprint: arXiv 2411.06391); P4-K, round 3, bears on E5 or PES; screen FAIL.
- *RQ4.* `li2024interval` Li, M., Yang, K., Lin, W., Wei, Y. and Wang, S. (2024). An interval constraint-based trading
  strategy with social sentiment for the stock market. Financial Innovation 10, 56; P4-K, round 2, bears on E5 or PES;
  screen FAIL.
- *RQ4, RQ3.* `li2024sgp` Li, Q., Kamaruddin, N., Yuhaniz, S. S. and Al-Jaifi, H. A. A. (2024). Forecasting stock prices
  changes using long-short term memory neural network with symbolic genetic programming. Scientific Reports 14, 422;
  P4-K, round 2, bears on E5 or PES; screen FAIL.
- *RQ4.* `li2025rdagent` Li, Y., Yang, X., Yang, X., Xu, M., Wang, X., Liu, W. and Bian, J. (2025). R&D-Agent-Quant: A
  Multi-Agent Framework for Data-Centric Factors and Model Joint Optimization. arXiv:2505.15155v2 (NeurIPS 2025); P4-K,
  round 3, bears on E5 or PES; screen FAIL.
- *RQ3, RQ4.* `liang2026ml` Liang, Y., Zohren, S. and Cucuringu, M. (2026). From Economic Explanation to Performance
  Improvement in Machine-Learning Portfolios. arXiv:2610.15144; P4-K, round 3, bears on E5 or PES; screen PASS.
- *RQ3, RQ4.* `liao2026ssm` Liao, H., Kong, X., Mu, Y., Li, J., Han, J., Hu, G. and Zhang, T. (2026). A Hybrid Model for
  Stock Index Forecasting Integrating Multi-Scale Local Attention and State-Space Modeling. Mathematics 14(16), 2947;
  P4-K, round 3, bears on E5 or PES; screen PASS.
- *RQ3, RQ4.* `lin2025chart` Lin, T., Chen, Z., An, N. and Chen, Y. (2025). Stock Price Prediction Based on Standardized
  Price–Volume Charts and a Convolutional Neural Network. Journal of Business and Data Analytics 3(6), 1-17; P4-K, round
  3, bears on E5 or PES; screen PASS.
- *RQ4, RQ3.* `ll2019rf` Lohrmann, C. and Luukka, P. (2019). Classification of intraday S&P500 returns with a Random
  Forest. International Journal of Forecasting 35(1), 390-407; P4-W, round 2, bears on E5 or PES; screen FAIL.
- *RQ4, RQ9.* `lvn2008` Lettau, M. and Van Nieuwerburgh, S. (2008). Reconciling the Return Predictability Evidence.
  Review of Financial Studies 21(4), 1607-1652 (read as NYU Stern working paper FIN-06-013, April 27, 2006; also NBER
  Working Paper 12109); P4-W, round 2, bears on E5 or PES; screen FAIL.
- *RQ3, RQ4.* `mai2024factor` Mai, J., Zhang, S., Zhao, H. and Pan, L. (2024). Factor Investment or Feature Selection
  Analysis? Mathematics 13(1), 9; P4-K, round 3, bears on E5 or PES; screen FAIL.
- *RQ3, RQ4.* `mambastock2024` Shi, Z. (2024). MambaStock: Selective state space model for stock prediction.
  arXiv:2402.18959v1; P4-K, round 3 (its stem: no round), bears on E5 or PES; screen FAIL.
- *RQ3, RQ4.* `mikeleviciu2026` Mikelevičius, J., Jurčenko, I. and Belovas, I. (2026). Comparison of Random Forest
  Classification and Regression on Zigzag-Labeled Data for Equity Trading Strategies. Vilnius University Open Series,
  166-181; P4-K, round 3, bears on E5 or PES; screen FAIL.
- *RQ4.* `moreno2025` Moreno, A. and Ordieres-Meré, J. (2025). Predicting stock price trends using language models to
  extract the sentiment from analyst reports: Evidence from IBEX 35-listed companies. Economics Letters 254, 112404;
  P4-K, round 3, bears on E5 or PES; screen FAIL.
- *RQ4.* `mumtaz2024` Mumtaz, U. and Mumtaz, S. (2024). Potential of ChatGPT in predicting stock market trends based on
  Twitter Sentiment Analysis. CARMA 2024 (6th International Conference on Advanced Research Methods and Analytics);
  arXiv:2311.06273v1 (2023); P4-K, round 3, bears on E5 or PES; screen FAIL.
- *RQ3, RQ4, RQ5.* `mun2025` Mun, Y. and Kim, N. (2025). Leveraging Large Language Models for Sentiment Analysis and
  Investment Strategy Development in Financial Markets. Journal of Theoretical and Applied Electronic Commerce Research
  20(2), 77; P4-K, round 3, bears on E5 or PES; screen FAIL.
- *RQ4, RQ9.* `mz2016` Moritz, B. and Zimmermann, T. (2016). Tree-Based Conditional Portfolio Sorts: The Relation
  between Past and Future Stock Returns. Working paper (SSRN 2740751); chapter 3 of B. Moritz, Applications of Textual
  Analysis and Machine Learning in Asset Pricing, dissertation, LMU Munich (2018); P4-K, round 2, bears on E5 or PES;
  screen FAIL.
- *RQ4, RQ9.* `nti2020` Nti, I. K., Adekoya, A. F. and Weyori, B. A. (2020). A comprehensive evaluation of ensemble
  learning for stock-market prediction. Journal of Big Data 7, 20; P4-K, round 2, bears on E5 or PES; screen FAIL.
- *RQ3, RQ4.* `nyberg2011` Nyberg, H. (2011). Forecasting the direction of the US stock market with dynamic binary
  probit models. International Journal of Forecasting 27(2), 561-578. Read as HECER Discussion Paper No. 227 (June
  2008); P4-K, round 2, bears on E5 or PES; screen FAIL.
- *RQ4, RQ9.* `oaw2098063401` Niaki, S. T. A. and Hoseinzade, S. (2013). Forecasting S&P 500 index using artificial
  neural networks and design of experiments. Journal of Industrial Engineering International 9(1), 1; P4-X, round 3,
  bears on E5 or PES; screen FAIL.
- *RQ4.* `oaw2107094664` Cakmakli, C. and van Dijk, D. (2010). Getting the Most Out of Macroeconomic Information for
  Predicting Stock Returns and Volatility. Tinbergen Institute Discussion Paper TI 2010-115/4; P4-K, round 2, bears on
  E5 or PES; screen FAIL (the part-4 result review, F4-6).
- *RQ4.* `oaw2394439017` Clegg, M. and Krauss, C. (2018). Pairs trading with partial cointegration. Quantitative Finance
  18(1), 121-138 (online 2017; WP: FAU Discussion Papers in Economics 05/2016); P4-F, round 1 (its stem: round 2), bears
  on E5 or PES; screen PASS.
- *RQ4.* `oaw2568147658` Stübinger, J., Mangold, B. and Krauss, C. (2018). Statistical arbitrage with vine copulas.
  Quantitative Finance 18(11), 1831-1849 (WP: FAU Discussion Papers in Economics 11/2016); P4-F, round 2, bears on E5 or
  PES; screen PASS.
- *RQ4, RQ3.* `oaw2781849598` Abe, M. and Nakayama, H. (2018). Deep Learning for Forecasting Stock Returns in the
  Cross-Section. In: Advances in Knowledge Discovery and Data Mining (PAKDD 2018), Lecture Notes in Computer Science,
  273-284; P4-X, round 2, bears on E5 or PES; screen FAIL.
- *RQ4.* `oaw2808091802` Latmiral, L. (2018). Weak Correlations of Stocks Future Returns (v2 titled 'Explanatory Power
  of Stocks Correlations'). arXiv:1806.05160v2; P4-K, round 2, bears on E5 or PES; screen FAIL.
- *RQ4.* `oaw2810156540` Feuerriegel, S. and Gordon, J. (2018). Long-term stock index forecasting based on text mining
  of regulatory disclosures. Decision Support Systems 112, 88-97. arXiv:1806.09866; P4-X, round 2, bears on E5 or PES;
  screen FAIL.
- *RQ4, RQ3.* `oaw2893230400` Feng, F., He, X., Wang, X., Luo, C., Liu, Y. and Chua, T.-S. (2019). Temporal Relational
  Ranking for Stock Prediction. ACM Transactions on Information Systems 37(2), 1-30; P4-X, round 3, bears on E5 or PES;
  screen FAIL.
- *RQ4, RQ3.* `oaw2895790973` Chung, H. and Shin, K.-s. (2018). Genetic Algorithm-Optimized Long Short-Term Memory
  Network for Stock Market Prediction. Sustainability 10(10), 3765; P4-X, round 1, bears on E5 or PES; screen FAIL.
- *RQ4.* `oaw2907549061` Zeng, K., Atta Mills, E. F. E., Zhang, X. and Zeng, S. (2018). Co-momentum and Stock Market
  Returns. Proceedings of the 3rd International Conference on Economic and Business Management (FEBM 2018), Advances in
  Economics, Business and Management Research 56; P4-K, round 2, bears on E5 or PES; screen PASS.
- *RQ4, RQ3.* `oaw2911355214` Lv, D., Huang, Z., Li, M., Xiang, Y. (2019). Selection of the optimal trading model for
  stock investment in different industries. PLoS ONE 14(2), e0212137; P4-F, round 1, bears on E5 or PES; screen FAIL.
- *RQ4.* `oaw2912234954` Gupta, K. and Chatterjee, N. (2019). Top performing stocks recommendation strategy for
  portfolio (PDF title: 'Stocks recommendation strategy based on a comparison between large number of stocks').
  arXiv:1901.11013v3; P4-K, round 2, bears on E5 or PES; screen FAIL.
- *RQ4, RQ8.* `oaw2917431595` Schnaubelt, M., Fischer, T. G. and Krauss, C. (2020). Separating the signal from the noise
  – Financial machine learning for Twitter. Journal of Economic Dynamics and Control 114, 103895 (WP: FAU Discussion
  Papers in Economics 14/2018); P4-F, round 1, bears on E5 or PES; screen PASS.
- *RQ4, RQ3.* `oaw2919933185` Chalvatzis, C., Hristu-Varsakelis, D. (2019). High-performance stock index trading: making
  effective use of a deep long short-term memory network. arXiv:1902.03125 [q-fin.ST]; P4-F, round 1, bears on E5 or
  PES; screen FAIL.
- *RQ4.* `oaw2921232549` Lee, S. I. and Yoo, S. J. (2020). Multimodal deep learning for finance: integrating and
  forecasting international stock markets. The Journal of Supercomputing 76(10) (online 2019). arXiv:1903.06478; P4-X,
  round 2, bears on E5 or PES; screen FAIL.
- *RQ4, RQ3.* `oaw2950493732` Lee, S. I., & Yoo, S. J. (2017). Threshold-Based Portfolio: The Role of the Threshold and
  Its Applications. arXiv:1709.09822 [q-fin.PM]; P4-F, round 2, bears on E5 or PES; screen FAIL.
- *RQ4, RQ3.* `oaw2992007116` Epprecht, C. and Veiga, Á. (2012). Evaluating the Predictability of Stock Market Returns
  via STARX-Tree Models. China-USA Business Review 11(1), 1-21; P4-X, round 3, bears on E5 or PES; screen FAIL.
- *RQ4.* `oaw2999404547` Dai, Z. and Zhou, H. (2020). Prediction of Stock Returns: Sum-of-the-Parts Method and Economic
  Constraint Method. Sustainability 12(2), 541; P4-K, round 2, bears on E5 or PES; screen FAIL.
- *RQ4.* `oaw3004096023` McMillan, D. G. (2020). Forecasting U.S. stock returns. The European Journal of Finance
  27(1-2), 86-109; P4-K, round 2, bears on E5 or PES; screen FAIL.
- *RQ4, RQ3.* `oaw3005806582` Abe, M. and Nakagawa, K. (2020). Cross-sectional Stock Price Prediction using Deep
  Learning for Actual Investment Management. Proceedings of the 2020 Asia Service Sciences and Software Engineering
  Conference (ASSE 2020), ACM; P4-X, round 2, bears on E5 or PES; screen FAIL.
- *RQ4, RQ3.* `oaw3035414307` Ding, Q., Wu, S., Sun, H., Guo, J. and Guo, J. (2020). Hierarchical Multi-Scale Gaussian
  Transformer for Stock Movement Prediction. In Proceedings of the Twenty-Ninth International Joint Conference on
  Artificial Intelligence (IJCAI-20); P4-X, round 3, bears on E5 or PES; screen FAIL.
- *RQ4.* `oaw3041078964` Rana, S., Bommer, W. H. and Phillips, G. M. (2020). Predicting Returns for Growth and Value
  Stocks: A Forecast Assessment Approach Using Global Asset Pricing Models. International Journal of Economics and
  Financial Issues 10(4), 88-106; P4-K, round 2, bears on E5 or PES; screen FAIL.
- *RQ4, RQ3.* `oaw3081799531` Shen, J. and Shafiq, M. O. (2020). Short-term stock market price trend prediction using a
  comprehensive deep learning system. Journal of Big Data 7(1), 66; P4-X, round 1, bears on E5 or PES; screen FAIL.
- *RQ4, RQ3.* `oaw3087587740` Cong, L. W., Tang, K., Wang, J., & Zhang, Y. (2020). Deep Sequence Modeling: Development
  and Applications in Asset Pricing. The Journal of Financial Data Science 3(1), 28-42. arXiv:2108.08999; P4-F, round 1,
  bears on E5 or PES; screen FAIL.
- *RQ4.* `oaw3093968402` Gao, X., Gu, C. and Koedijk, K. (2020). Institutional investor sentiment and aggregate stock
  returns. European Financial Management 27(5), 899-924 (issue of 2021); P4-K, round 2, bears on E5 or PES; screen PASS.
- *RQ4, RQ3.* `oaw3096607841` Fons, E., Dawson, P., Zeng, X., Keane, J., Iosifidis, A. (2020). Evaluating data
  augmentation for financial time series classification. arXiv:2010.15111 [q-fin.ST]; P4-F, round 1, bears on E5 or PES;
  screen PASS.
- *RQ4.* `oaw3104820786` Huotari, T., Savolainen, J. and Collan, M. (2020). Deep Reinforcement Learning Agent for S&P
  500 Stock Selection. Axioms 9(4), 130; P4-F, round 2, bears on E5 or PES; screen FAIL.
- *RQ4.* `oaw3112391668` Schnaubelt, M., & Seifert, O. (2020). Valuation ratios, surprises, uncertainty or sentiment:
  How does financial machine learning predict returns from earnings announcements? FAU Discussion Papers in Economics,
  No. 04/2020. Friedrich-Alexander-Universität Erlangen-Nürnberg; P4-F, round 1, bears on E5 or PES; screen PASS.
- *RQ4.* `oaw3121403382` Jank, S. (2015). Changes in the Composition of Publicly Traded Firms: Implications for the
  Dividend-Price Ratio and Return Predictability. Management Science 61(6), 1362-1377; P4-K, round 2, bears on E5 or
  PES; screen PASS.
- *RQ4, RQ9.* `oaw3121542091` Goyal, A. and Welch, I. (2003). Predicting the Equity Premium with Dividend Ratios.
  Management Science 49(5), 639-654; P4-W, round 2, bears on E5 or PES; screen FAIL.
- *RQ4.* `oaw3122106326` Ammann, M., Frey, R. and Verhofen, M. (2014). Do Newspaper Articles Predict Aggregate Stock
  Returns? Journal of Behavioral Finance 15(3), 195-213; P4-K, round 2, bears on E5 or PES; screen MIXED: u1 PASS; u2
  FAIL.
- *RQ4.* `oaw3123023837` Guo, H. (2006). On the Out-of-Sample Predictability of Stock Market Returns. The Journal of
  Business 79(2), 645-670; P4-W, round 2, bears on E5 or PES; screen FAIL.
- *RQ9.* `oaw3124211260` Inoue, A. and Kilian, L. (2005). In-Sample or Out-of-Sample Tests of Predictability: Which One
  Should We Use? Econometric Reviews 23(4), 371-402 (read as the working paper of July 2002: IGIER, Bocconi; also ECB
  Working Paper 195); P4-W, round 2, does not bear on E5 or PES; screen NOT SCREENED.
- *RQ4.* `oaw3124542506` Jiang, D. (2013). The second moment matters! Cross-sectional dispersion of firm valuations and
  expected returns. Journal of Banking & Finance 37(10) (the fetched version: MPRA Paper 8325, 'Cross-Sectional
  Dispersion of Firm Valuations and Expected Stock Returns', April 2008); P4-K, round 2, bears on E5 or PES; screen
  FAIL.
- *RQ4, RQ8.* `oaw3136444076` Leung, R. C. W. and Tam, Y.-M. (2021). Statistical Arbitrage Risk Premium by Machine
  Learning. arXiv 2103.09987; P4-F, round 1, bears on E5 or PES; screen FAIL.
- *RQ4.* `oaw3177436021` Giovannelli, A., Massacci, D. and Soccorsi, S. (2021). Forecasting stock returns with large
  dimensional factor models. Journal of Empirical Finance 63, 252-269; P4-K, round 2, bears on E5 or PES; screen FAIL.
- *RQ4, RQ3.* `oaw3192793763` Lin, Y., Liu, S., Yang, H., Wu, H., Jiang, B. (2021). Improving stock trading decisions
  based on pattern recognition using machine learning technology. PLoS ONE 16(8), e0255558; P4-F, round 1, bears on E5
  or PES; screen PASS.
- *RQ4.* `oaw3203592051` Xie, J. (2021). A New Multivariate Predictive Model for Stock Returns. arXiv:2110.01873v1;
  P4-K, round 2, bears on E5 or PES; screen FAIL.
- *RQ4, RQ3.* `oaw3208499031` Xu, W., Liu, W., Wang, L., Xia, Y., Bian, J., Yin, J. and Liu, T.-Y. (2021). HIST: A
  Graph-based Framework for Stock Trend Forecasting via Mining Concept-Oriented Shared Information. arXiv:2110.13716;
  P4-X, round 3, bears on E5 or PES; screen FAIL.
- *RQ4, RQ3.* `oaw3211645172` Zhang, C., Zhang, Z., Cucuringu, M., & Zohren, S. (2021). A Universal End-to-End Approach
  to Portfolio Optimization via Deep Learning. arXiv:2111.09170 [q-fin.PM]; P4-F, round 1, bears on E5 or PES; screen
  PASS.
- *RQ4.* `oaw3212540499` Antolín-Díaz, J., Petrella, I. and Rubio-Ramírez, J. F. (2026). Dividend Momentum and Stock
  Return Predictability: A Bayesian Approach. The Review of Financial Studies (the fetched version: FEDEA Documento de
  Trabajo 2021/14, November 2021, whose title page names the same three authors and whose series cover names Petrella,
  Hernández-Pizarro and Rubio-Ramírez: the part-4 result review, F4-7); P4-K, round 2, bears on E5 or PES; screen PASS.
- *RQ4, RQ3.* `oaw4210596068` Michańków, J., Sakowski, P., Ślepaczuk, R. (2022). LSTM in Algorithmic Investment
  Strategies on BTC and S&P500 Index. Sensors 22(3), 917; P4-F, round 1, bears on E5 or PES; screen FAIL.
- *RQ4, RQ8.* `oaw4281977148` Bockel-Rickermann, C. (2022). Predicting Day-Ahead Stock Returns using Search Engine Query
  Volumes: An Application of Gradient Boosted Decision Trees to the S&P 100. arXiv 2205.15853; P4-F, round 2, bears on
  E5 or PES; screen FAIL.
- *RQ4.* `oaw4283784718` Chue, T. K. and Xu, J. (2022). Profitability, asset investment, and aggregate stock returns.
  Journal of Banking & Finance (the fetched version: the authors' paper presented at the 2018 China International
  Conference in Finance); P4-K, round 2, bears on E5 or PES; screen PASS.
- *RQ4, RQ3.* `oaw4283804236` Duan, Y., Wang, L., Zhang, Q. and Li, J. (2022). FactorVAE: A Probabilistic Dynamic Factor
  Model Based on Variational Autoencoder for Predicting Cross-Sectional Stock Returns. Proceedings of the AAAI
  Conference on Artificial Intelligence 36(4), 4468-4476; P4-X, round 3, bears on E5 or PES; screen FAIL.
- *RQ4.* `oaw4283826048` Lee, J., Park, S., Ahn, J., & Kwak, J. (2022). ETF Portfolio Construction via Neural Network
  trained on Financial Statement Data. arXiv:2207.01187 [q-fin.CP]; P4-F, round 2, bears on E5 or PES; screen FAIL.
- *RQ4.* `oaw4289521096` Scholz, M. (2022). Forecast combinations for benchmarks of long-term stock returns using
  machine learning methods. Annals of Operations Research 352, 583-612 (online 2022, issue of 2025); P4-K, round 2,
  bears on E5 or PES; screen FAIL (the part-4 result review, C4-4).
- *RQ4.* `oaw4290599852` Mohapatra, S., Mukherjee, R., Roy, A., Sengupta, A., & Puniyani, A. (2022). Can Ensemble
  Machine Learning Methods Predict Stock Returns for Indian Banks Using Technical Indicators? Journal of Risk and
  Financial Management 15(8), 350; P4-F, round 3 (its stem: round 2), bears on E5 or PES; screen FAIL.
- *RQ4.* `oaw4290989865` Xu, D., Xu, Z., Chen, S. and Fujita, H. (2023). A multi-channel cross-residual deep learning
  framework for news-oriented stock movement prediction. Economic Research-Ekonomska Istraživanja 36(2), 2106271; P4-X,
  round 2, bears on E5 or PES; screen FAIL.
- *RQ4, RQ8, RQ9.* `oaw4293555976` Azevedo, V. and Hoegner, C. (2023). Enhancing stock market anomalies with machine
  learning. Review of Quantitative Finance and Accounting 60, 195-230 (online 2022); P4-F, round 1, bears on E5 or PES;
  screen FAIL.
- *RQ4, RQ3.* `oaw4295725512` Chaweewanchon, A., & Chaysiri, R. (2022). Markowitz Mean-Variance Portfolio Optimization
  with Predictive Stock Selection Using Machine Learning. International Journal of Financial Studies 10(3), 64; P4-F,
  round 1, bears on E5 or PES; screen FAIL.
- *RQ4.* `oaw4309848493` Yang, H., Park, H., & Lee, K. (2022). A Selective Portfolio Management Algorithm with
  Off-Policy Reinforcement Learning Using Dirichlet Distribution. Axioms 11(12), 664; P4-F, round 2, bears on E5 or PES;
  screen FAIL.
- *RQ4, RQ3, RQ9.* `oaw4311328018` Wei, X., Ouyang, H. and Liu, M. (2022). Stock index trend prediction based on TabNet
  feature selection and long short-term memory. PLOS ONE 17(12), e0269195; P4-X, round 2, bears on E5 or PES; screen
  FAIL.
- *RQ4, RQ3.* `oaw4311526945` Cheng, C.-H., Tsai, M.-C. and Chang, C. (2022). A Time Series Model Based on Deep Learning
  and Integrated Indicator Selection Method for Forecasting Stock Prices and Evaluating Trading Profits. Systems 10(6),
  243; P4-X, round 1, bears on E5 or PES; screen FAIL.
- *RQ9, RQ4.* `oaw4312091386` Chen, A. Y., Lopez-Lira, A. and Zimmermann, T. (2022). Does Peer-Reviewed Research Help
  Predict Stock Returns? arXiv:2212.10317 (version 7, December 2025); P4-X, round 3, bears on E5 or PES; screen FAIL.
- *RQ4.* `oaw4318242471` Han, W., Zhang, B., Xie, Q., Peng, M., Lai, Y., & Huang, J. (2023). Select and Trade: Towards
  Unified Pair Trading with Hierarchical Reinforcement Learning. arXiv:2301.10724 [q-fin.CP]; P4-F, round 2, bears on E5
  or PES; screen FAIL.
- *RQ4.* `oaw4321795974` Shen, Q., Zhang, Y., Xiao, J., Dong, X. and Lin, Z. (2023). Research of daily stock closing
  price prediction for new energy companies in China. Data Science in Finance and Economics 3(1), 14-29; P4-X, round 3,
  bears on E5 or PES; screen FAIL.
- *RQ4.* `oaw4323067301` Steinbacher, M. (2023). Predicting Stock Price Movement as an Image Classification Problem.
  arXiv 2303.01111 (published in Computational Economics, 2025); P4-K, round 2, bears on E5 or PES; screen FAIL.
- *RQ4, RQ3.* `oaw4324102100` Matuozzo, A., Yoo, P. D., & Provetti, A. (2023). A right kind of wrong: European equity
  market forecasting with custom feature engineering and loss functions. Expert Systems with Applications 223, 119854;
  P4-F, round 1, bears on E5 or PES; screen FAIL.
- *RQ4, RQ9.* `oaw4362589500` Farmer, L. E., Schmidt, L. and Timmermann, A. (2023). Pockets of Predictability. Journal
  of Finance 78(3), 1279-1341 (read as the version of November 23, 2021); P4-W, round 2, bears on E5 or PES; screen
  FAIL.
- *RQ4, RQ3.* `oaw4362712217` Khoa, B. T., Vinh, D. P., Hiep, T. T., Quang, N. D. and Huynh, T. T. (2023). Predict Stock
  Price Movement Using Long Short-Term Memory Recurrent Neural Network and Support Vector Machine. Quality - Access to
  Success 24(194); P4-X, round 2, bears on E5 or PES; screen FAIL.
- *RQ4.* `oaw4362735289` Zhang, Y.-J., Zhang, H., Gupta, R. (2023). A new hybrid method with data-characteristic-driven
  analysis for artificial intelligence and robotics index return forecasting. Financial Innovation 9, 75; P4-F, round 2,
  bears on E5 or PES; screen FAIL.
- *RQ4, RQ3.* `oaw4366753169` Vásquez Sáenz, J., Quiroga, F. M. and Bariviera, A. F. (2023). Data vs. information: Using
  clustering techniques to enhance stock returns forecasting. International Review of Financial Analysis 88, 102657;
  P4-X, round 2, bears on E5 or PES; screen FAIL.
- *RQ4.* `oaw4367628225` Kang, S., Kim, J.-K. (2023). Using a Deep Learning Model to Simulate Human Stock Traders'
  Methods of Chart Analysis. arXiv:2304.14870 [q-fin.ST]; P4-F, round 2, bears on E5 or PES; screen FAIL.
- *RQ4, RQ3.* `oaw4378881184` Chen, Z., Zheng, L. N., Lu, C., Yuan, J. and Zhu, D. (2023). ChatGPT Informed Graph Neural
  Network for Stock Movement Prediction. arXiv:2306.03763 (v4; SIGKDD 2023 Workshop on Robust NLP for Finance); P4-X,
  round 3, bears on E5 or PES; screen PASS.
- *RQ4, RQ3.* `oaw4379539262` Zeng, Q. and Jiang, T. (2023). Financial sentiment analysis using FinBERT with application
  in predicting stock movement. arXiv:2306.02136 (v3, 2025); P4-X, round 3, bears on E5 or PES; screen FAIL.
- *RQ4.* `oaw4382318009` Wu, Q., Li, J., Liu, Z., Li, Y., Cucuringu, M. (2023). Symphony in the Latent Space: Provably
  Integrating High-Dimensional Techniques with Non-linear Machine Learning Models. Proceedings of the AAAI Conference on
  Artificial Intelligence 37(9), 10361-10369; P4-F, round 1, bears on E5 or PES; screen FAIL.
- *RQ4.* `oaw4383550879` Yu, H., Hao, X., Wu, L., Zhao, Y. and Wang, Y. (2023). Eye in outer space: satellite imageries
  of container ports can predict world stock returns. Humanities and Social Sciences Communications 10, 383; P4-K, round
  2, bears on E5 or PES; screen PASS.
- *RQ4.* `oaw4385412392` Kim, E., Cho, T., Koo, B., Kang, H.-G. (2023). Conditional autoencoder asset pricing models for
  the Korean stock market. PLoS ONE 18(7), e0281783; P4-F, round 1, bears on E5 or PES; screen FAIL.
- *RQ4, RQ3.* `oaw4387158543` Michańków, J., Sakowski, P., Ślepaczuk, R. (2023). Hedging Properties of Algorithmic
  Investment Strategies using Long Short-Term Memory and Time Series models for Equity Indices. arXiv:2309.15640
  [q-fin.PM]; P4-F, round 2, bears on E5 or PES; screen FAIL.
- *RQ4.* `oaw4390897246` Ma, B., Xue, Y., Lu, Y. and Chen, J. (2023). Stockformer: A Price-Volume Factor Stock Selection
  Model Based on Wavelet Transform and Multi-Task Self-Attention Networks. arXiv:2401.06139v2 (June 2024); P4-K, round
  2, bears on E5 or PES; screen FAIL (the part-4 result review, C4-1).
- *RQ4, RQ7.* `oaw4391800214` Kelly, B., Kuznetsov, B., Malamud, S. and Zhang, Y. (2024). Large and Deep Factor Models.
  arXiv:2402.06635; P4-X, round 2, bears on E5 or PES; screen FAIL.
- *RQ4, RQ8, RQ3.* `oaw4393153055` Liu, M., Zhu, M., Wang, X., Ma, G., Yin, J. and Zheng, X. (2024). ECHO-GL: Earnings
  Calls-Driven Heterogeneous Graph Learning for Stock Movement Prediction. Proceedings of the AAAI Conference on
  Artificial Intelligence 38(12), 13972-13980; P4-X, round 3, bears on E5 or PES; screen FAIL.
- *RQ4, RQ3.* `oaw4393158552` Li, T., Liu, Z., Shen, Y., Wang, X., Chen, H. and Huang, S. (2024). MASTER: Market-Guided
  Stock Transformer for Stock Price Forecasting. Proceedings of the AAAI Conference on Artificial Intelligence 38(1),
  162-170; P4-X, round 3, bears on E5 or PES; screen FAIL.
- *RQ4.* `oaw4393160226` Qian, H., Zhou, H., Zhao, Q., Chen, H., Yao, H., Wang, J., Liu, Z., Yu, F., Zhang, Z. and Zhou,
  J. (2024). MDGNN: Multi-Relational Dynamic Graph Neural Network for Comprehensive and Dynamic Stock Investment
  Prediction. Proceedings of the AAAI Conference on Artificial Intelligence 38(13); P4-X, round 3, bears on E5 or PES;
  screen FAIL.
- *RQ4.* `oaw4394785806` Monteiro, A. S., Sebastião, H. and Silva, N. (2024). Prediction and Allocation of Stocks,
  Bonds, and REITs in the US Market. Computational Economics 65(3), 1191-1230 (online 2024, issue of 2025); P4-K, round
  2, bears on E5 or PES; screen FAIL.
- *RQ4, RQ3, RQ9.* `oaw4394978523` Htun, H. H., Biehl, M. and Petkov, N. (2024). Forecasting relative returns for S&P
  500 stocks using machine learning. Financial Innovation 10, 118; P4-F, round 2, bears on E5 or PES; screen FAIL.
- *RQ4.* `oaw4399121977` Neufeld, A., Sester, J., Yin, D. (2024). Detecting Data-Driven Robust Statistical Arbitrage
  Strategies with Deep Neural Networks. SIAM Journal on Financial Mathematics 15(2), 436-472; P4-F, round 2, bears on E5
  or PES; screen PASS.
- *RQ4.* `oaw4399997410` Wang, J., Chen, Z. (2024). Factor-GAN: Enhancing stock price prediction and factor investment
  with Generative Adversarial Networks. PLoS ONE 19(6), e0306094; P4-F, round 1, bears on E5 or PES; screen FAIL.
- *RQ4, RQ3.* `oaw4400733161` Pham, H. V., Lam, H. P., Le, N. D., Pham, T. B. and Trinh, T. D. (2024). An improved
  convolutional recurrent neural network for stock price forecasting. IAES International Journal of Artificial
  Intelligence (IJ-AI) 13(3), 3381-3394; P4-X, round 2, bears on E5 or PES; screen FAIL.
- *RQ4.* `oaw4403341513` Liu, Y. (2024). Research on the Predictive Ability of Economic Policy Uncertainty on Stock
  Returns of Industries. Transactions on Economics, Business and Management Research 10 (MEEA 2024); P4-K, round 2,
  bears on E5 or PES; screen FAIL (the part-4 result review, F4-2).
- *RQ4, RQ3.* `oaw4403582519` Zhu, P., Li, Y., Hu, Y., Liu, Q., Cheng, D. and Liang, Y. (2024). LSR-IGRU: Stock Trend
  Prediction Based on Long Short-Term Relationships and Improved GRU. In Proceedings of the 33rd ACM International
  Conference on Information and Knowledge Management (CIKM '24). arXiv:2409.08282; P4-X, round 3, bears on E5 or PES;
  screen FAIL.
- *RQ9, RQ4.* `oaw4404091095` Braggion, F., Driessen, J. and Moore, L. (2024). The Cross-Section of Stock Returns Around
  the World in the Early Twentieth Century. The Review of Asset Pricing Studies; P4-X, round 2, bears on E5 or PES;
  screen FAIL.
- *RQ4, RQ3.* `oaw4404351480` Gopal, A. (2024). NeuralFactors: A Novel Factor Learning Approach to Generative Modeling
  of Equities. In Proceedings of the 5th ACM International Conference on AI in Finance (ICAIF '24), 99-107.
  arXiv:2408.01499; P4-F, round 2, bears on E5 or PES; screen FAIL.
- *RQ4.* `oaw4407031014` Zhou, L., Zhang, Y., Yu, J., Wang, G., Liu, Z., Yongchareon, S. and Wang, N. (2025).
  LLM-Augmented Linear Transformer–CNN for Enhanced Stock Price Prediction. Mathematics 13(3), 487; P4-X, round 3, bears
  on E5 or PES; screen FAIL.
- *RQ4.* `oaw4407837473` Zhao, H. (2025). Predicting Stock Prices and Optimizing Portfolios: A Random Forest and Monte
  Carlo-Based Approach Using NASDAQ-100. Advances in Economics, Business and Management Research 315 (ICDEBA 2024),
  Atlantis Press; P4-X, round 1, bears on E5 or PES; screen FAIL.
- *RQ4.* `oaw4408187273` Salisu, A. A. and Gupta, R. (2025). Commodity Risk and Forecastability of International Stock
  Returns: The Role of Oil Returns Skewness. Risks 13(3), 49; P4-K, round 2, bears on E5 or PES; screen FAIL.
- *RQ4.* `oaw4409965009` Qiu, S., Wang, Y., Ke, Z., Shen, Q., Li, Z., Zhang, R. and Ouyang, K. (2025). A Generative
  Adversarial Network-Based Investor Sentiment Indicator: Superior Predictability for the Stock Market. Mathematics
  13(9), 1476; P4-X, round 3, bears on E5 or PES; screen FAIL.
- *RQ4.* `oaw4411924869` Yongchareon, S. (2025). AI-Driven Intelligent Financial Forecasting: A Comparative Study of
  Advanced Deep Learning Models for Long-Term Stock Market Prediction. Machine Learning and Knowledge Extraction 7(3),
  61; P4-X, round 3, bears on E5 or PES; screen FAIL.
- *RQ4.* `oaw4412833794` Tak, R. and Pele, D. T. (2025). LLM-Driven Stock Prediction: Capturing Market Trends with
  LLaMA. Proceedings of the International Conference on Business Excellence 19(1), 529-540; P4-X, round 2, bears on E5
  or PES; screen FAIL.
- *RQ4, RQ3.* `oaw4412954078` Liu, B., & Ichise, R. (2025). PortRSMs: Learning Regime Shifts for Portfolio Policy.
  Journal of Risk and Financial Management 18(8), 434; P4-F, round 2, bears on E5 or PES; screen FAIL.
- *RQ4.* `oaw4413683371` Ruan, L., & Jiang, H. (2025). Stock Price Prediction Using FinBERT-Enhanced Sentiment with SHAP
  Explainability and Differential Privacy. Mathematics 13(17), 2747; P4-F, round 1, bears on E5 or PES; screen FAIL.
- *RQ4.* `oaw4413858580` Huang, R. (2025). Stock Prediction Based on Machine Learning Models. In Proceedings of ICIAAI
  2025, Advances in Computer Science Research 122, 787-795. Atlantis Press; P4-X, round 1 (its stem: round 2), bears on
  E5 or PES; screen FAIL.
- *RQ4.* `oaw4413858724` Zhang, X. (2025). Stock Return Forecasting Using SHAP-Based Feature Selection and
  Risk-Controlled Portfolio Construction. In Y. Sun (Ed.), Proceedings of the 2025 3rd International Conference on
  Image, Algorithms, and Artificial Intelligence (ICIAAI 2025), Advances in Computer Science Research 122, 770-778.
  Atlantis Press; P4-F, round 1, bears on E5 or PES; screen FAIL.
- *RQ8, RQ9.* `oaw4414825069` Chen, Y., Yao, Z., Liu, Y., Xin, A., Ye, J., Yu, J., Hou, L. and Li, J. (2025).
  StockBench: Can LLM Agents Trade Stocks Profitably In Real-world Markets? arXiv 2510.02209; P4-S, round 4, bears on E5
  or PES; screen FAIL.
- *RQ4, RQ3.* `oaw4414834770` Sonani, M. S., Badii, A. and Moin, A. (2025). Stock Price Prediction Using a Hybrid
  LSTM-GNN Model: Integrating Time-Series and Graph-Based Analysis. arXiv:2502.15813; P4-X, round 3, bears on E5 or PES;
  screen FAIL.
- *RQ4, RQ9.* `oaw4415082464` Liao, Y., Ma, X., Neuhierl, A. and Schilling, L. (2025). The Uncertainty of Machine
  Learning Predictions in Asset Pricing. arXiv:2503.00549; P4-X, round 2, bears on E5 or PES; screen FAIL.
- *RQ3, RQ4, RQ9.* `oaw4415174377` Berger, T. (2025). Deep Learning and Econometric Time Series Analysis: An Assessment
  of Daily Return Forecasts. Journal of Forecasting 45(1), 377-390; P4-F, round 3 (its stem: round 2), bears on E5 or
  PES; screen FAIL.
- *RQ4, RQ3.* `oaw4415299013` Rajpal, S. S., Mahadeva, R., Goyal, A. K., Sarda, V. (2025). Improving Forecasting
  Accuracy of Stock Market Indices Utilizing Attention-Based LSTM Networks with a Novel Asymmetric Loss Function. AI
  6(10), 268; P4-F, round 1, bears on E5 or PES; screen FAIL.
- *RQ4, RQ8, RQ9.* `oaw4415315931` Koval, R., Andrews, N. and Yan, X. (2025). Context-Aware Language Models for
  Forecasting Market Impact from Sequences of Financial News. arXiv 2509.12519; P4-F, round 3, bears on E5 or PES;
  screen FAIL.
- *RQ4, RQ3.* `oaw4415555476` Jayanth, S. (2025). A 15-Year Empirical Comparison of Deep Learning, Tree-Based, and
  Regression Models for Stock Market Forecasting. Preprint, Research Archive of Rising Scholars; P4-X, round 2, bears on
  E5 or PES; screen FAIL.
- *RQ4, RQ3.* `oaw4415702393` Yaakoub, A., Oukhouya, H., Elhia, M., Zari, T. and Guerbaz, R. (2025). Deep Learning for
  Financial Time Series: Does LSTM Outperform ARIMA and SVR in International Stock Market Predictions? Statistics,
  Optimization and Information Computing 14, 2181-2199; P4-X, round 3, bears on E5 or PES; screen FAIL.
- *RQ4, RQ8.* `oaw4415883458` Guo, T. and Hauptmann, E. (2025). Exploring the Synergy of Quantitative Factors and
  Newsflow Representations from Large Language Models for Stock Return Prediction. arXiv 2510.15691; P4-F, round 3,
  bears on E5 or PES; screen FAIL.
- *RQ4, RQ9.* `oaw4416105422` Du, Y. (2025). Machine Learning Enhanced Multi-Factor Quantitative Trading: A
  Cross-Sectional Portfolio Optimization Approach with Bias Correction. arXiv:2507.07107 [q-fin.PM]; P4-F, round 1,
  bears on E5 or PES; screen PASS.
- *RQ4, RQ3.* `oaw4416371316` Hwang, Y., & Zohren, S. (2025). Signature-Informed Transformer for Asset Allocation.
  arXiv:2510.03129 [cs.LG]; P4-F, round 1, bears on E5 or PES; screen FAIL.
- *RQ8, RQ9.* `oaw4416399884` Li, X., Zeng, Y., Xing, X., Xu, J. and Xu, X. (2025). Profit Mirage: Revisiting
  Information Leakage in LLM-based Financial Agents. arXiv 2510.07920; P4-S, round 4, does not bear on E5 or PES; screen
  FAIL.
- *RQ4.* `oaw4417116158` Du, Y. (2025). Deep Learning Enhanced Multi-Day Turnover Quantitative Trading Algorithm for
  Chinese A-Share Market. arXiv:2506.06356; P4-X, round 1 (its stem: round 2), bears on E5 or PES; screen FAIL.
- *RQ4, RQ9.* `oaw4417452949` Deep, G., Deep, A., Lamptey, W. (2025). Interpretable Hypothesis-Driven Trading: A
  Rigorous Walk-Forward Validation Framework for Market Microstructure Signals. arXiv:2512.12924 [q-fin.TR]; P4-F, round
  1, bears on E5 or PES; screen FAIL.
- *RQ4, RQ8.* `oaw7116968106` Li, G., Qiao, D. and Zheng, M. (2025). Structured Event Representation and Stock Return
  Predictability. arXiv:2512.19484; P4-X, round 3, bears on E5 or PES; screen FAIL.
- *RQ4, RQ8, RQ9.* `oaw7117766478` Capponi, A., Huang, C., Wang, K., Sidaoui, J. A. and Zou, J. (2025). The
  Nonstationarity-Complexity Tradeoff in Return Prediction. arXiv 2512.23596; P4-F, round 1, bears on E5 or PES; screen
  FAIL.
- *RQ4, RQ5.* `oaw7119475148` Ahmad, R., Kashif, M., Innan, N., Shafique, M. (2026). Quantum vs. Classical Machine
  Learning: A Benchmark Study for Financial Prediction. arXiv:2601.03802 [cs.LG]; P4-F, round 1, bears on E5 or PES;
  screen FAIL.
- *RQ4, RQ3.* `oaw7124704442` Spulbăr, C., Ene, C. C. (2025). Rolling Walk-Forward LSTM for Daily Stock-Return
  Prediction in European Defence Markets. Studies in Business and Economics 20(3); P4-F, round 1, bears on E5 or PES;
  screen FAIL.
- *RQ4.* `oaw7128378329` Shahsafi, S., & Naderkhani, F. (2026). A Hybrid Framework for Multi-Stock Trading: Deep
  Q-Networks with Portfolio Optimization. Journal of Risk and Financial Management 19(2), 132; P4-F, round 2, bears on
  E5 or PES; screen FAIL.
- *RQ4.* `oaw7133227832` Bendatu, V. P., & Lu, Y. (2026). Portfolio Reinforcement Learning with Scenario-Context
  Rollout. arXiv:2602.24037 [cs.AI]; P4-F, round 1, bears on E5 or PES; screen FAIL.
- *RQ4, RQ3.* `oaw7134250732` Liu, T. (2026). A Comparative Study of Transformer-Based and Classical Models for
  Financial Time-Series Forecasting. Journal of Risk and Financial Management 19(3), 203; P4-F, round 1, bears on E5 or
  PES; screen FAIL.
- *RQ4, RQ9.* `oaw7134259114` Liu, J., Grith, M., Dong, X. and Cucuringu, M. (2026). A Bipartite Graph Approach to
  U.S.-China Cross-Market Return Forecasting. arXiv:2603.10559; P4-X, round 2, bears on E5 or PES; screen FAIL.
- *RQ4, RQ3.* `oaw7134923591` Sripriya N., Murali, A., Gurudev, A. (2026). Mitigating Persistence Effects in LSTM-Based
  Stock Prediction: Portfolio Optimization with Sentiment Integration. Research Square preprint,
  doi:10.21203/rs.3.rs-8703148/v1; P4-F, round 1, bears on E5 or PES; screen FAIL.
- *RQ4, RQ3.* `oaw7138007687` Buchanan, H., Benhamou, E. (2026). E-TRENDS: Enhanced LSTM Trend Forecasting for Equities.
  arXiv:2603.14453 [q-fin.TR]; P4-F, round 1, bears on E5 or PES; screen FAIL.
- *RQ4.* `oaw7140101823` Crisóstomo, R., & Mykhalyuk, D. (2026). Large Language Models and Stock Investing: Is the Human
  Factor Required? CNMV Working Paper No. 96. arXiv:2603.19944; P4-F, round 3, bears on E5 or PES; screen FAIL.
- *RQ4, RQ9.* `oaw7140103998` Pagliaro, A. (2026). Regime-Aware LightGBM for Stock Market Forecasting: A Validated
  Walk-Forward Framework with Statistical Rigor and Explainable AI Analysis. Electronics 15(6), 1334; P4-F, round 1,
  bears on E5 or PES; screen FAIL.
- *RQ4.* `oaw7154083884` Stübinger, J., & Wöhner, L. (2026). Hybrid Sentiment Analysis in Financial Markets: Multi-Stage
  LLM Integration for Market-Neutral Alpha Generation. AI 7(4), 138; P4-F, round 3, bears on E5 or PES; screen FAIL.
- *RQ4.* `oaw7154738402` Mariani, M. C., Malakar, S., Bagchi, A., Basu, S., Goswami, S., Tweneboah, O. K., Biswas, S.,
  Dey, A., & Sinha, A. (2026). Evaluating the Efficacy of Large Language Models in Stock Market Decision-Making: A
  Decision-Focused, Price-Only, Multi-Country Analysis Using Historical Price Data. Machine Learning and Knowledge
  Extraction 8(4), 104; P4-F, round 3, bears on E5 or PES; screen FAIL.
- *RQ4, RQ3.* `oaw7155410697` Li, J. and Zhang, L. (2026). ACT: Anti-Crosstalk Learning for Cross-Sectional Stock
  Ranking via Temporal Disentanglement and Structural Purification. arXiv:2604.20204; P4-X, round 3, bears on E5 or PES;
  screen FAIL.
- *RQ8, RQ9.* `oaw7162446488` Li, W. W., Wang, M. and Ma, T. (2026). Summoning the Oracle to Slay It: Mitigating
  Look-Ahead Bias in Financial Backtesting with Large Language Models. Proceedings of the 2026 Conference on Empirical
  Methods in Natural Language Processing, pages 11694-11713; P4-S, round 4, bears on E5 or PES; screen FAIL.
- *RQ4, RQ3.* `oaw7163191548` Zhu, C., Dawod, A. Y., Yu, X. and Zhou, Q. (2026). LSTM-RF Stock Prediction Algorithm via
  Short-Term Directional Probability-Based Model Selection. Information 17(6), 548; P4-X, round 2, bears on E5 or PES;
  screen FAIL.
- *RQ4, RQ3.* `oaw7163357577` Jain, S. and Kaur, K. (2026). Zero-Shot LLM Sentiment and Reasoning Feature Extraction for
  Stock Market Prediction: A Multi-Stock XGBoost Framework with SHAP Explainability. In Proceedings of BEDAIML 2026,
  Advances in Intelligent Systems Research 209. Atlantis Press; P4-X, round 2 (its stem: round 3), bears on E5 or PES;
  screen FAIL.
- *RQ4, RQ3, RQ9.* `oaw7163700999` Bajgai, P. and Zhou, Z. (2026). State-Dependent Value of News Sentiment in S&P 500
  Direction Forecasting. International Journal of Financial Studies 14(6), 151; P4-F, round 1, bears on E5 or PES;
  screen FAIL.
- *RQ4, RQ9.* `oaw7164012258` Xiao, H., Xu, J., Qu, F., Xie, Z. and Li, X. (2026). RankGLU: Residual Gated Score
  Formation for Cross-Sectional Stock Prediction. arXiv 2606.08930; P4-F, round 2, bears on E5 or PES; screen FAIL.
- *RQ4, RQ3, RQ9.* `oaw7164042215` Zhang, A., Cheng, Y. and Leung, K. (2026). Benchmarking Deep Time Series Models for
  Equity Portfolios. arXiv 2606.09420; P4-S, round 2, bears on E5 or PES; screen FAIL.
- *RQ4, RQ9.* `oaw7164341103` Chen, J., Jing, Z., Guo, Y. and Zhou, B. (2026). Deep learning and stock returns: neural
  networks combining sequential information and cross-sectional information. Humanities and Social Sciences
  Communications, 13, 1627. doi:10.1057/s41599-026-07500-9; P4-S, round 1, bears on E5 or PES; screen FAIL.
- *RQ8, RQ9.* `oaw7166168876` Noguer i Alonso, M. and Pereira Franklin, R. (2026). Pretrained Time-Series Foundation
  Models for Financial Return Forecasting. arXiv 2606.27100; P4-S, round 4, bears on E5 or PES; screen FAIL.
- *RQ4, RQ9.* `oaw7166672109` Sarkar, D. (2026). Does Regime-Gated Attention Help Stock Return Prediction? A
  Leakage-Controlled, Pre-Registered Evaluation. arXiv 2606.29347; P4-S, round 2, bears on E5 or PES; screen FAIL.
- *RQ4.* `oaw7171449170` Bustarviejo, J., Bousoño-Calzón, C., Aceituno-Aceituno, P., Zuñiga-Vicente, J. A. (2026).
  Exploiting market state data for forecasting stock prices: an analysis using predictive algorithms for the Dow Jones
  and Nasdaq indexes. Financial Innovation 12, 140; P4-F, round 1, bears on E5 or PES; screen FAIL.
- *RQ4, RQ3.* `oaw7171556075` Aydın, A., Işık, M. and Yalçınkaya, M. A. (2026). An Empirical Comparison of Deep Learning
  Models for Stock Direction Prediction: Evidence from Delta Air Lines. Information Technology in Economics and Business
  3(2), 85-90; P4-F, round 1, bears on E5 or PES; screen FAIL.
- *RQ4, RQ3, RQ9.* `oaw7203641698` Lin, H., Chen, Y., Wang, Y., Briola, A. and Aste, T. (2026). Dependence-Informed
  Sparse Neural Architecture for Stock Return Prediction. Proceedings of the 7th ACM International Conference on AI in
  Finance (ICAIF 2026); arXiv:2608.14323; P4-X, round 2, bears on E5 or PES; screen FAIL.
- *RQ3, RQ4, RQ2.* `oaw7204746876` Chen, M., Zhang, E., Li, A., Lo, Y., Yu, K., Ren, J. and Liu, Y. (2026). A Compact
  Selective State-Space Model for Cross-Sectional Stock Return Ranking from Raw Intraday Bars. arXiv 2608.28060; P4-F,
  round 2, bears on E5 or PES; screen PASS.
- *RQ4.* `oaw7204972248` Hu, Y., Kong, Z., Lv, H. and Han, D. (2026). Large Language Model-Driven Dynamic Relationship
  Networks with Temporal Attention Mechanisms for Stock Movement Prediction. IEICE Transactions on Information and
  Systems (advance publication, 2 September 2026); P4-X, round 3, bears on E5 or PES; screen FAIL.
- *RQ4, RQ9.* `oaw7212000637` Chen, M., Liu, Q., Lo, Y. and Liu, Y. (2026). Centering Drives Normalization Gains:
  Price-Offset Nuisances in Cross-Sectional Return Prediction. arXiv 2609.07122; P4-S, round 2, bears on E5 or PES;
  screen PASS.
- *RQ4, RQ3.* `oaw7212006721` Guo, K. (2026). Nyström Attention Matches Full Attention for Cross-Sectional Stock
  Prediction. arXiv:2609.08106; P4-X, round 3, bears on E5 or PES; screen FAIL.
- *RQ4, RQ3.* `oaw7213012948` Mostafa, S. E., Ahmed, Y., Darwish, F. and Solayman, M. (2026). A Hybrid LSTM-XGBoost
  Framework for Multi-Horizon Stock Return Prediction Across Diversified Equity Portfolios. arXiv:2609.13125 (IEEE IMSA
  2026); P4-X, round 1 (its stem: round 2), bears on E5 or PES; screen FAIL.
- *RQ9, RQ8, RQ4.* `oaw7214093364` Soleimani, M. (2026). Target alignment, dilution and forecast selection when
  cross-sectional forecasts share a common target. arXiv:2609.26303; P4-X, round 3, bears on E5 or PES; screen FAIL.
- *RQ4, RQ3.* `oaw7214368794` Pandey, V., Pandey, M. and Pathak, Y. (2026). Adaptive mixture of experts framework for
  multi horizon stock market forecasting using heterogeneous deep learning models. Discover Computing 29, 662; P4-X,
  round 1, bears on E5 or PES; screen FAIL.
- *RQ4, RQ9.* `oaw7214643479` Puertas-Vilchis, C. and León-Castro, E. (2026). Macroeconomic Information and the Relative
  Predictability of U.S. Sector Returns. Mathematics 14(19), 3508; P4-X, round 3, bears on E5 or PES; screen FAIL.
- *RQ4.* `oaw7214786869` Liu, T., Liu, L. and Hu, X. (2026). RICE-Alpha: Reliability-Informed Correction with Event
  Graphs for LLM-Agent Stock Forecasting. arXiv:2609.34004 (v2); P4-X, round 3, bears on E5 or PES; screen FAIL.
- *RQ8, RQ4, RQ9.* `oaw7214926253` Guo, J., Huang, S., Li, S., Gao, Y., Cheng, Z., Ge, J., Liang, S., Li, Z., Lu, H.,
  Yin, M., Liu, S., Liu, J., Kuang, X. and Wang, M. (2026). Can Language Models Learn to Forecast Stock Prices? arXiv
  2609.36914; P4-S, round 3, bears on E5 or PES; screen FAIL.
- *RQ4, RQ8, RQ3.* `oaw7214944784` Al Bakkari, Z., El Azami, I. and El Makrani, A. (2026). S&P 500 forecasting with
  financial news sentiment using FinBERT-CNN-LSTM. Bulletin of Electrical Engineering and Informatics 15(5), 4474-4486;
  P4-X, round 1, bears on E5 or PES; screen FAIL.
- *RQ4, RQ9, RQ3.* `oaw7215082022` Aggarwal, A. (2026). Price, Sentiment, and Activity in Bitcoin and U.S. Equities: A
  Comparative Machine-Learning and Predictive-Inference Framework, 2014 to 2026. Student Journal of Business and
  Economics 1(3), 1-16; P4-X, round 1, bears on E5 or PES; screen FAIL.
- *RQ4.* `oaw7220439867` Chen, K.-Y., Zheng, S.-C., Den, Y.-C., Liao, W.-C., Chang, T.-H. (2026). DIVINE: Simple
  Cross-Market Stock Pretraining via Diverse Indicator Reconstruction. arXiv:2610.02866 [cs.LG]; P4-F, round 1, bears on
  E5 or PES; screen FAIL.
- *RQ4, RQ3.* `oaw7221355586` Gupta, D. (2026). Do Equities and Bitcoin Run on the Same Fuel? A Modality-Controlled
  Comparison of Price, Sentiment, and Activity Signals for Next-Day Return Prediction. Oxford Journal of Student
  Scholarship 12(2); P4-F, round 1, bears on E5 or PES; screen FAIL.
- *RQ4, RQ9.* `oaw7222072057` Bhootra, D. (2026). The January Barometer in the 21st Century: Does January Still Predict
  the Rest of the Year in the U.S. Stock Market? Student Journal of Business and Economics 1(3), 215-226; P4-X, round 2,
  bears on E5 or PES; screen PASS.
- *RQ4, RQ8, RQ9.* `oaw7222660835` Foley, K., Prakash, S., Hartadi, J., Takkallapalli, C. and Vatsal, S. (2026). Reading
  the News Without Hindsight: NoLBERT Topics and the Cross-Section of Stock Returns. arXiv:2610.22745; P4-X, round 2,
  bears on E5 or PES; screen FAIL.
- *RQ8, RQ4, RQ9.* `oaw7222970008` Lin, Y. (2026). Leakage-Controlled Evaluation of Cross-Temporal Multimodal Fusion for
  Stock Movement Prediction. Proceedings of the International Conference on Research in Accounting, Finance and
  Management (ICRAFM 2026), 17. doi:10.70267/icrafm.202617524531; P4-S, round 4, bears on E5 or PES; screen FAIL.
- *RQ4.* `oaw7223062057` Wang, S., Ji, T., Wang, L., Mansi, S., Lu, C.-T., Chen, Y. (2026). From SEC Filings to
  Financial Signals: Evaluating LLMs on Stock Market Reactions and Analyst Forecasts. arXiv:2610.24268 [cs.AI]; P4-F,
  round 3, bears on E5 or PES; screen FAIL.
- *RQ4.* `oaw7223090860` Handro, P. (2026). From Oil Prices to Stock Trading: A Machine Learning Approach. European
  Research Studies Journal XXIX(3), 1038-1060; P4-X, round 1, bears on E5 or PES; screen FAIL.
- *RQ4.* `oaw7223374977` Feng, Y., Lau, N., Dai, J., Xu, J., Pan, L., & Liu, Y. (2026). Governed Self-Evolution for
  Autonomous Investing: A Multi-Agent LLM System with an Invariant Core. arXiv:2610.30557 [cs.AI]; P4-F, round 1, bears
  on E5 or PES; screen PASS.
- *RQ4, RQ9.* `oaw7224317465` Zhang, W. (2026). A Study on the Incremental Value of Technical Indicator Features in
  Predicting the Next-Day Direction of the CSI 300 Index. Financial Economics Research 3(5), 137-151; P4-X, round 2,
  bears on E5 or PES; screen PASS.
- *RQ5.* `oaw7225379375` Bhati, N., Kataria, A. and Dhaundiyal, P. (2026). Does Earnings-Call Climate Exposure Improve
  Machine-Learning Forecasts of Stock Downside Risk? Out-of-Sample Evidence from U.S. Firms. Cureus Journal of Computer
  Science 3, es44389-026-00359-6; P4-X, round 1, does not bear on E5 or PES; screen FAIL.
- *RQ4.* `oaw7225994911` Zhou, J. (2026). Stock Return Prediction Based on Financial Text Sentiment Analysis and Dynamic
  Lead-Lag Relationships in FF5 Residual Networks. In Proceedings of ICIFDE 2026, Advances in Economics, Business and
  Management Research 412, 182-191. Atlantis Press; P4-X, round 3, bears on E5 or PES; screen FAIL.
- *RQ8, RQ9.* `oaw7234777917` Wang, J. (2026). LLM Trading Agents Earn Beta, Not Alpha: A Look-Ahead-Free Benchmark.
  arXiv 2611.19530; P4-S, round 3, bears on E5 or PES; screen FAIL.
- *RQ4.* `oaw7235033351` Fu, H., Kong, X., Li, Z., Mao, J. (2026). Conditional Asset Pricing Transformer.
  arXiv:2611.19783 [stat.ML]; P4-F, round 1, bears on E5 or PES; screen FAIL.
- *RQ4, RQ9.* `oaw7236475145` Wang, J. (2026). The Only Edge Was Memorized in Training: LLM Trading Agents Around
  Earnings and Bad News. arXiv:2611.22177 [cs.AI]; P4-F, round 3, bears on E5 or PES; screen FAIL.
- *RQ4, RQ9.* `oaw7237023653` Gupta, V., Rathi, G., Sharma, R., Upadhyay, R. R. (2026). A modular deep learning
  framework with exact Shapley attribution for explainable stock market forecasting and risk-aware decision support.
  Scientific Reports (article in press), doi:10.1038/s41598-026-80656-1; P4-F, round 1, bears on E5 or PES; screen PASS.
- *RQ4, RQ9, RQ8.* `oaw7239728990` He, C. (2026). The Information Content of News Embeddings. arXiv 2611.33458; P4-S,
  round 3, bears on E5 or PES; screen FAIL.
- *RQ4, RQ3.* `oaw7240073720` Beştaş, M. (2026). Metaheuristic tuned LSTM forecasting and dandelion optimizer portfolio
  allocation test mean variance concentration in S&P 500 large cap equities. Discover Artificial Intelligence 6, 1967;
  P4-F, round 1, bears on E5 or PES; screen FAIL.
- *RQ4, RQ9.* `oaw7240083248` Yadav, A. and Shewale, B. Y. (2026). Do Simple Trading Rules Survive Out of Sample?
  Evidence On Backtest Overfitting and Trading Costs from Indian Equity Indices, With Lessons for No-Code Backtesting
  Platforms. Iconic Research and Engineering Journals 10(5), 6636-6651; P4-X, round 2, bears on E5 or PES; screen PASS.
- *RQ4.* `oaw7240231813` Chepngetich, J., Koech, J., Otieno, A. and Koech, E. (2026). Comparing Artificial Neural
  Network and Random Forest Models for Predicting Stock Prices at the Nairobi Securities Exchange. Science Journal of
  Business and Management 14(4), 211-233; P4-X, round 2, bears on E5 or PES; screen FAIL.
- *RQ4, RQ9.* `oaw7241947390` Jing, Y. and Barbierato, E. (2026). Evaluating Lagged News and Target Leakage in Stock
  Return Direction Forecasting: Evidence from Chinese A-Shares. Forecasting 8(6), 120; P4-X, round 3, bears on E5 or
  PES; screen FAIL.
- *RQ4, RQ8, RQ3, RQ9.* `oaw7242853076` Amofa-Adarkwa, R., Gargar, G. K. and Inyan, A. M. T. (2026). Predictability or
  Degeneracy? Evaluation Design and Model Comparison in NVIDIA Return Forecasting. Central European Economic Journal
  13(60), 418-438; P4-F, round 1, bears on E5 or PES; screen FAIL.
- *RQ4.* `palomino2026` Palomino Selem, C. and Delgado Yana, R. M. (2026). Comparative analysis between traditional
  momentum and machine learning (random forest): evidence from the S&P 500 (2000-2024). Tendencias 27(2), 32-61; P4-K,
  round 3, bears on E5 or PES; screen FAIL.
- *RQ4.* `papaioannou2017` Papaioannou, P., Dionysopoulos, T., Janetzko, D. and Siettos, C. (2016). S&P500 Forecasting
  and Trading using Convolution Analysis of Major Asset Classes. arXiv 1612.04370 (published, with two further authors,
  in Procedia Computer Science 113, 2017); P4-K, round 2, bears on E5 or PES; screen FAIL.
- *RQ4, RQ3.* `qiu2020lstm` Qiu, J., Wang, B. and Zhou, C. (2020). Forecasting stock prices with long-short term memory
  neural network based on attention mechanism. PLOS ONE 15(1), e0227222; P4-K, round 2, bears on E5 or PES; screen FAIL.
- *RQ4.* `sadorsky2021` Sadorsky, P. (2021). A Random Forests Approach to Predicting Clean Energy Stock Prices. Journal
  of Risk and Financial Management 14(2), 48; P4-K, round 2, bears on E5 or PES; screen FAIL.
- *RQ5.* `salisu2022gpr` Salisu, A. A., Ogbonna, A. E., Lasisi, L. and Olaniran, A. (2022). Geopolitical risk and stock
  market volatility in emerging markets: A GARCH - MIDAS approach. North American Journal of Economics and Finance 62,
  101755; P4-K, round 2, does not bear on E5 or PES; screen FAIL.
- *RQ4, RQ3.* `sn2018` Siami-Namini, S. and Siami Namin, A. (2018). Forecasting Economics and Financial Time Series:
  ARIMA vs. LSTM. arXiv 1803.06386; P4-K, round 2, bears on E5 or PES; screen FAIL.
- *RQ4, RQ9, RQ3.* `spears2023` Spears, T., Zohren, S. and Roberts, S. (2023). On statistical arbitrage under a
  conditional factor model of equity returns. arXiv 2309.02205; P4-K, round 3 (its stem: no round), bears on E5 or PES;
  screen FAIL.
- *RQ4.* `sv2020covid` Salisu, A. A. and Vo, X. V. (2020). Predicting stock returns in the presence of COVID-19
  pandemic: The role of health news. International Review of Financial Analysis 71, 101546; P4-W, round 2, bears on E5
  or PES; screen FAIL.
- *RQ4, RQ8.* `tong2024ploutos` Tong, H., Li, J., Wu, N., Gong, M., Zhang, D. and Zhang, Q. (2024). Ploutos: Towards
  interpretable stock movement prediction with financial large language model. arXiv 2403.00782; P4-K, round 3, bears on
  E5 or PES; screen FAIL.
- *RQ8, RQ4.* `wang2025llmeval` Wang, B. (2025). Empirical Evaluation of Large Language Models for Asset-Return
  Prediction. Academic Journal of Sociology and Management 3(4), 18-25; P4-K, round 3, bears on E5 or PES; screen FAIL.
- *RQ4.* `wang2026lvmh` Wang, Y. (2026). Machine Learning based Stock Price Prediction: A Case Study of LVMH Group.
  Advances in Economics, Business and Management Research, 1396-1402 (conference proceedings, Atlantis Press); P4-K,
  round 3, bears on E5 or PES; screen FAIL.
- *RQ4.* `xu2018stocknet` Xu, Y. and Cohen, S. B. (2018). Stock Movement Prediction from Tweets and Historical Prices.
  Proceedings of the 56th Annual Meeting of the Association for Computational Linguistics (Volume 1: Long Papers),
  1970-1979; P4-K, round 3, bears on E5 or PES; screen PASS.
- *RQ4, RQ3.* `zhu2025mcigru` Zhu, P., Li, Y., Hu, Y., Xiang, S., Liu, Q., Cheng, D. and Liang, Y. (2025). MCI-GRU:
  Stock prediction model based on multi-head cross-attention and improved GRU. Neurocomputing 638, 130168 (preprint:
  arXiv 2410.20679); P4-K, round 3, bears on E5 or PES; screen FAIL.
- *RQ4, RQ7.* `zhu2026graph` Zhu, E., Zhu, M., Martin, B. and Cucuringu, M. (2026). Graph-Informed Deep Factor Model for
  Statistical Arbitrage. arXiv 2611.34209; P4-K, round 3, bears on E5 or PES; screen FAIL.

---

### Part 5's additions (331 sources; `additions_part5.json`)

Each entry: its RQs, catalog name and citation, the process that cataloged it (P5-A for step 1's re-codings under v1.3's
S1 and S2), the round the build counts it in (v1.3's S9; where the stem recorded another, that one beside it: Part 1.3),
whether it bears on E5 or PES under v1.3's definition (P4-5 (a) as S2, S3, S4 and S8 word it), and its screen result
under v1.4, after the catalog's re-edit to the rulings of 2026-12-11T22:32:51Z (P3-1 with P4-4 and P5-1, PR-5.2's S2 as
ruling R2 words it: Babiak et al. and Almeida et al. pass again and Guo and Savickas pass, the result review having
failed the first two and part 5 the third). The claims, effects, grades and excerpts are in `catalogue.json`.

- *RQ4.* `borisovna2025` Gribanova, E., Gerasimov, R. and Viktorenko, E. (2025). Application of Inverse Optimization
    Algorithms in Neural Network Models for Short-Term Stock Price Forecasting. Big Data and Cognitive Computing 9(9),
    235.; P5-K, round 3, bears on E5 or PES; screen FAIL.
- *RQ4.* `chuang2025news` Chuang, H.-M., He, H.-C. and Hu, M.-C. (2025). Chinese Financial News Analysis for Sentiment
    and Stock Prediction: A Comparative Framework with Language Models. Big Data and Cognitive Computing 9(10), 263.;
    P5-K, round 3, bears on E5 or PES; screen FAIL.
- *RQ4.* `kurisinkel2024` Kurisinkel, L. J., Mishra, P. and Zhang, Y. (2024). Text2TimeSeries: Enhancing Financial
    Forecasting through Time Series Prediction Updates with Event-Driven Insights from Large Language Models.
    arXiv:2407.03689.; P5-K, round 3, bears on E5 or PES; screen FAIL.
- *RQ4, RQ5.* `oaw1505940993` Schrimpf, A. (2010). International stock return predictability under model uncertainty.
    Journal of International Money and Finance 29(7), 1256-1282.; P5-J, round 2, bears on E5 or PES; screen FAIL.
- *RQ4, RQ5.* `oaw1562996097` Chronopoulos, D. K., Papadimitriou, F. I., & Vlastakis, N. (2018). Information demand and
    stock return predictability. Journal of International Money and Finance 80, 59-74.; P5-J, round 2, bears on E5 or PES;
    screen FAIL.
- *RQ4, RQ5.* `oaw1685160399` Lin, C.-C. (2015). Asia-Pacific stock return predictability and market information flows.
    Emerging Markets Finance and Trade 51(3), 658-671.; P5-J, round 2, bears on E5 or PES; screen PASS.
- *RQ4.* `oaw1918540025` Skuza, M. and Romanowski, A. (2015). Sentiment Analysis of Twitter Data within Big Data
    Distributed Environment for Stock Prediction. Proceedings of the Federated Conference on Computer Science and
    Information Systems (FedCSIS 2015), Annals of Computer Science and Information Systems 5, 1349-1354.; P5-R, round 5,
    does not bear on E5 or PES; screen NOT SCREENED.
- *RQ4, RQ5.* `oaw1930654410` Bai, J. (2010). Equity premium predictions with adaptive macro indexes. Federal Reserve
    Bank of New York Staff Report No. 475.; P5-J, round 2, bears on E5 or PES; screen FAIL.
- *RQ4, RQ5.* `oaw1990857600` Gupta, R., Hammoudeh, S., Modise, M. P., & Nguyen, D. K. (2014). Can economic uncertainty,
    financial stress and consumer sentiments predict U.S. equity premium? Journal of International Financial Markets,
    Institutions and Money 33, 367-378.; P5-J, round 2, bears on E5 or PES; screen FAIL.
- *RQ4, RQ9.* `oaw2011287014` Aiolfi, M. and Favero, C. A. (2005). Model uncertainty, thick modelling and the
    predictability of stock returns. Journal of Forecasting 24(4), 233-254 (read as IGIER Working Paper 221, Universita
    Bocconi, July 2002).; P5-K, round 3, bears on E5 or PES; screen FAIL.
- *RQ4.* `oaw2033466599` Gupta, R. and Modise, M. P. (2013). Macroeconomic Variables and South African Stock Return
    Predictability. Economic Modelling 30, 612-622.; P5-K, round 3, bears on E5 or PES; screen FAIL.
- *RQ4, RQ5.* `oaw2140433784` Hillebrand, E., Lee, T.-H., & Medeiros, M. C. (2014). Bagging constrained equity premium
    predictors. In N. Haldrup, M. Meitz, & P. Saikkonen (Eds.), Essays in Nonlinear Time Series Econometrics (pp.
    330-356). Oxford University Press.; P5-J, round 2, bears on E5 or PES; screen FAIL.
- *RQ4, RQ5.* `oaw2143409751` Lee, T.-H., Tu, Y., & Ullah, A. (2015). Forecasting equity premium: Global historical
    average versus local historical average and constraints. Journal of Business & Economic Statistics 33(3), 393-402.;
    P5-J, round 2, bears on E5 or PES; screen FAIL.
- *RQ4, RQ5.* `oaw2148875370` Guo, H., & Savickas, R. (2006). Understanding stock return predictability. Federal Reserve
    Bank of St. Louis Working Paper 2006-019B.; P5-J, round 2, bears on E5 or PES; screen PASS.
- *RQ4.* `oaw2163952404` Söderlind, P. (2010). Predicting stock price movements: regressions versus economists. Applied
    Economics Letters 17(9), 869-874 (read as University of St. Gallen Discussion Paper 2007-23).; P5-J, round 2, bears on
    E5 or PES; screen FAIL.
- *RQ4, RQ5.* `oaw2193665509` Baetje, F., & Menkhoff, L. (2016). Equity premium prediction: Are economic and technical
    indicators unstable? International Journal of Forecasting 32(4), 1193-1207.; P5-J, round 2, bears on E5 or PES; screen
    MIXED: u1 FAIL (S1 or S2 not PASS); u2 PASS; u3 FAIL (S1 or S2 not PASS).
- *RQ4, RQ5.* `oaw2202287205` Bätje, F., & Menkhoff, L. (2013). Macro determinants of U.S. stock market risk premia in
    bull and bear markets. Diskussionsbeitrag No. 520, School of Economics and Management, Leibniz Universität Hannover.;
    P5-J, round 2, bears on E5 or PES; screen FAIL.
- *RQ4.* `oaw2250964698` Lee, H., Surdeanu, M., MacCartney, B. and Jurafsky, D. (2014). On the Importance of Text
    Analysis for Stock Price Prediction. Proceedings of the Ninth International Conference on Language Resources and
    Evaluation (LREC 2014), 1170-1175.; P5-R, round 5, bears on E5 or PES; screen PASS.
- *RQ4, RQ9.* `oaw2310081078` Gupta, R., Modise, M. P., & Uwilingiye, J. (2016). Out-of-Sample Equity Premium
    Predictability in South Africa: Evidence from a Large Number of Predictors. Emerging Markets Finance and Trade 52(8),
    1935-1955.; P5-J, round 2, bears on E5 or PES; screen FAIL.
- *RQ4, RQ5.* `oaw2342047277` Gupta, R., Majumdar, A., & Wohar, M. E. (2017). The role of current account balance in
    forecasting the US equity premium: Evidence from a quantile predictive regression approach. Open Economies Review
    28(1), 47-59.; P5-J, round 2, bears on E5 or PES; screen FAIL.
- *RQ4.* `oaw2399785704` Thomadakis, A. (2016). Do Combination Forecasts Outperform the Historical Average? Economic and
    Statistical Evidence. MPRA Paper No. 71589, University of Warwick working paper.; P5-J, round 2, bears on E5 or PES;
    screen FAIL.
- *RQ4.* `oaw2566921287` Chin, C.-L., Jais, M., Balia, S. S., Ahmad, A. C. and Abidin, A. Z. (2016). Candlestick
    Charting and Trading Volume: Evidence from Bursa Malaysia. International Review of Management and Marketing 6(S8),
    153-165.; P5-K, round 3, bears on E5 or PES; screen PASS.
- *RQ4, RQ5.* `oaw2590819004` Bätje, F., & Menkhoff, L. (2016). Predicting the equity premium via its components.
    Beiträge zur Jahrestagung des Vereins für Socialpolitik 2016, Session Empirical Finance II, No. E12-V2.; P5-J, round
    2, bears on E5 or PES; screen FAIL.
- *RQ4.* `oaw2609521642` Bharathi, S. and Geetha, A. (2017). Sentiment Analysis for Effective Stock Market Prediction.
    International Journal of Intelligent Engineering and Systems 10(3), 146-154.; P5-R, round 5, bears on E5 or PES;
    screen FAIL.
- *RQ4.* `oaw2610570919` Hsu, A., Palomino, F., & Qian, C. (2017). The Decline in Asset Return Predictability and
    Macroeconomic Volatility. Finance and Economics Discussion Series 2017-050. Washington: Board of Governors of the
    Federal Reserve System.; P5-S, round 3, does not bear on E5 or PES; screen NOT SCREENED.
- *RQ4.* `oaw2734777338` Bao, W., Yue, J. and Rao, Y. (2017). A deep learning framework for financial time series using
    stacked autoencoders and long-short term memory. PLoS ONE 12(7), e0180944.; P5-K, round 3, bears on E5 or PES; screen
    FAIL.
- *RQ4, RQ5.* `oaw2767764109` Zhu, M., Chen, R., Du, K., & Wang, Y.-G. (2018). Dividend growth and equity premium
    predictability. International Review of Economics & Finance 56, 125-137.; P5-J, round 2, bears on E5 or PES; screen
    FAIL.
- *RQ4, RQ5.* `oaw2768095610` Hollstein, F., Prokopczuk, M., Tharann, B., & Wese Simen, C. (2019). Predicting the equity
    market with option-implied variables. The European Journal of Finance 25(10), 937-965.; P5-J, round 2, bears on E5 or
    PES; screen PASS.
- *RQ4, RQ5.* `oaw2774823108` Gruener, A., & Finke, C. (2018). Lead-lag relationships in international stock markets
    revisited: Are they exploitable? International Journal of Financial Research 9(1), 8-30.; P5-J, round 2, bears on E5
    or PES; screen FAIL.
- *RQ4, RQ5.* `oaw2791387620` Ferreira, F. F., Silva, A. C., & Yen, J.-Y. (2018). Detailed study of a moving average
    trading rule. Quantitative Finance 18(9), 1599-1617.; P5-J, round 2, bears on E5 or PES; screen FAIL.
- *RQ4, RQ9.* `oaw2794265711` Vincent, K., Hsu, Y.-C., & Lin, H.-W. W. (2018). Analyzing the Performance of Multifactor
    Investment Strategies under a Multiple Testing Framework. The Journal of Portfolio Management 44(4), 113 (read as IEAS
    Working Paper 17-A001, Academia Sinica).; P5-J, round 2, bears on E5 or PES; screen FAIL.
- *RQ4.* `oaw2794757410` Matsubara, T., Akita, R. and Uehara, K. (2018). Stock Price Prediction by Deep Neural
    Generative Model of News Articles. IEICE Transactions on Information and Systems E101.D(4), 901-908.; P5-K, round 4,
    bears on E5 or PES; screen FAIL.
- *RQ4.* `oaw2804654044` Tealab, A., Hefny, H. and Badr, A. (2018). Short-Term Stock Market Fuzzy Trading System with
    Fuzzy Capital Management. International Journal of Intelligent Engineering and Systems 11(3), 49-59.; P5-K, round 4,
    does not bear on E5 or PES; screen NOT SCREENED.
- *RQ4.* `oaw2890524355` Nayak, S. C. and Misra, B. B. (2018). Estimating stock closing indices using a GA-weighted
    condensed polynomial neural network. Financial Innovation 4, 21.; P5-R, round 5, bears on E5 or PES; screen FAIL.
- *RQ4, RQ5.* `oaw2892861093` Chang, C.-L., Ilomäki, J., Laurila, H., & McAleer, M. (2018). Long run returns
    predictability and volatility with moving averages. Risks 6(4), 105.; P5-J, round 2, bears on E5 or PES; screen PASS.
- *RQ4.* `oaw2901138302` Liu, H. (2018). Leveraging Financial News for Stock Trend Prediction with Attention-Based
    Recurrent Neural Network. arXiv 1811.06173.; P5-K, round 4, bears on E5 or PES; screen FAIL.
- *RQ4.* `oaw2907029474` Rundo, F., Trenta, F., Di Stallo, A. L. and Battiato, S. (2019). Advanced Markov-Based Machine
    Learning Framework for Making Adaptive Trading System. Computation 7(1), 4.; P5-K, round 4, bears on E5 or PES; screen
    FAIL.
- *RQ4, RQ5.* `oaw2907261132` McMillan, D. G. (2019). Stock return predictability: Using the cyclical component of the
    price ratio. Research in International Business and Finance 48, 228-242.; P5-J, round 2, bears on E5 or PES; screen
    FAIL.
- *RQ4.* `oaw2911218645` Skehin, T., Crane, M., & Bezbradica, M. (2018). Day Ahead Forecasting of FAANG Stocks Using
    ARIMA, LSTM Networks and Wavelets. Paper submitted to the 26th AIAI Irish Conference on Artificial Intelligence and
    Cognitive Science (AICS 2018); DCU institutional repository (DORAS) copy.; P5-S, round 3, does not bear on E5 or PES;
    screen NOT SCREENED.
- *RQ4.* `oaw2943261979` Avino, D. E., Stancu, A., & Wese Simen, C. (2021). The Predictive Power of the Dividend Risk
    Premium. Journal of Financial and Quantitative Analysis 56(8), 2843-2869.; P5-J, round 2, bears on E5 or PES; screen
    PASS.
- *RQ4, RQ9.* `oaw2948842003` Bousoño-Calzón, C., Bustarviejo-Muñoz, J., Aceituno-Aceituno, P., & Escudero-Garzás, J. J.
    (2019). On the Economic Significance of Stock Market Prediction and the No Free Lunch Theorem. IEEE Access 7.; P5-J,
    round 2, bears on E5 or PES; screen FAIL.
- *RQ4.* `oaw2950843237` Zhong, X. and Enke, D. (2019). Predicting the daily return direction of the stock market using
    hybrid machine learning algorithms. Financial Innovation 5, 24.; P5-K, round 4, bears on E5 or PES; screen FAIL.
- *RQ4, RQ5.* `oaw2952727064` Kroujiline, D., Gusev, M., Ushanov, D., Sharov, S. V., & Govorkov, B. (2016). Forecasting
    stock market returns over multiple time horizons. Quantitative Finance 16(11), 1695-1712.; P5-J, round 2, bears on E5
    or PES; screen FAIL.
- *RQ4.* `oaw2966123114` Jurdi, D., & Kim, J. H. (2019). Predicting the U.S. Stock Market Return: Evidence from the
    Improved Augmented Regression Method. MPRA Paper No. 94028.; P5-J, round 2, bears on E5 or PES; screen FAIL.
- *RQ4, RQ8.* `oaw2975166957` Matsunaga, D., Suzumura, T. and Takahashi, T. (2019). Exploring Graph Neural Networks for
    Stock Market Predictions with Rolling Window Analysis. NeurIPS 2019 Workshop on Robust AI in Financial Services; arXiv
    1909.10660.; P5-K, round 4, bears on E5 or PES; screen FAIL.
- *RQ4.* `oaw2977140623` Liu, J., Chao, F., Lin, Y.-C. and Lin, C.-M. (2019). Stock Prices Prediction using Deep
    Learning Models. arXiv 1909.12227.; P5-K, round 4, bears on E5 or PES; screen FAIL.
- *RQ4.* `oaw2987147499` Nguyen, T.-T. and Yoon, S. (2019). A Novel Approach to Short-Term Stock Price Movement
    Prediction using Transfer Learning. Applied Sciences 9(22), 4745.; P5-K, round 4, bears on E5 or PES; screen FAIL.
- *RQ4.* `oaw2990838508` Mallikarjuna, M. and Rao, R. P. (2019). Evaluation of forecasting methods from selected stock
    market returns. Financial Innovation 5, 40.; P5-R, round 5, does not bear on E5 or PES; screen NOT SCREENED.
- *RQ4, RQ5.* `oaw2995348872` Kaivanto, K., & Zhang, P. (2019). Popular music, sentiment, and noise trading. Lancaster
    University Management School, Economics Working Paper Series 2019/020.; P5-J, round 2, bears on E5 or PES; screen
    FAIL.
- *RQ4.* `oaw2995421442` Li, X., Li, Y., Yang, H., Yang, L. and Liu, X.-Y. (2019). DP-LSTM: Differential
    Privacy-inspired LSTM for Stock Prediction Using Financial News. NeurIPS 2019 workshop; arXiv 1912.10806.; P5-K, round
    4, does not bear on E5 or PES; screen NOT SCREENED.
- *RQ4.* `oaw2997193501` Shah, D., Isah, H. and Zulkernine, F. (2018). Predicting the Effects of News Sentiments on the
    Stock Market. 2018 IEEE International Conference on Big Data (arXiv 1812.04199).; P5-R, round 5, does not bear on E5
    or PES; screen NOT SCREENED.
- *RQ4.* `oaw2997497843` Li, Y., Ni, P., & Chang, V. (2020). Application of deep reinforcement learning in stock trading
    strategies and stock forecasting. Computing 102, 1305-1322.; P5-S, round 3, does not bear on E5 or PES; screen NOT
    SCREENED.
- *RQ4, RQ9.* `oaw2998062930` Lee, H. (2019). Data-Mining Bootstrap Procedure with Potential Predictors in Forecasting
    Models: Evidence from Eight Countries in the Asia-Pacific Stock Markets. East Asian Economic Review 23(4), 333-351.;
    P5-S, round 3, bears on E5 or PES; screen FAIL.
- *RQ4.* `oaw2998217116` Nabi, R. M., Saeed, S. A. M., Harron, H. B. and Fujita, H. (2019). Ultimate Prediction of Stock
    Market Price Movement. Journal of Computer Science 15(12), 1795-1808.; P5-K, round 4, does not bear on E5 or PES;
    screen NOT SCREENED.
- *RQ4.* `oaw2999889947` Lanbouri, Z. and Achchab, S. (2020). A new approach for trading based on Long Short Term Memory
    technique. International Journal of Computer Science Issues; arXiv 2001.03333.; P5-K, round 4, bears on E5 or PES;
    screen FAIL.
- *RQ4, RQ5.* `oaw3005978845` Keppo, J., Shumway, T., & Weagley, D. (2021). Are monthly market returns predictable? The
    Review of Asset Pricing Studies, 11(4), 806-836.; P5-J, round 2, bears on E5 or PES; screen PASS.
- *RQ4.* `oaw3015568951` Bukhari, A. H., Raja, M. A. Z., Sulaiman, M., Islam, S., Shoaib, M., & Kumam, P. (2020).
    Fractional Neuro-Sequential ARFIMA-LSTM for Financial Market Forecasting. IEEE Access 8.; P5-S, round 3, does not bear
    on E5 or PES; screen NOT SCREENED.
- *RQ4.* `oaw3026955511` Ma, Y., Zong, L. and Wang, P. (2020). A Novel Distributed Representation of News (DRNews) for
    Stock Market Predictions. arXiv 2005.11706.; P5-K, round 4, bears on E5 or PES; screen FAIL.
- *RQ4.* `oaw3027969370` Yu, B., Mizrach, B. and Swanson, N. R. (2020). New Evidence of the Marginal Predictive Content
    of Small and Large Jumps in the Cross-Section. Econometrics 8(2), 19.; P5-A, round 3, bears on E5 or PES; screen FAIL.
- *RQ4.* `oaw3034493169` Doshi, A., Issa, A., Sachdeva, P., Rafati, S., & Rakshit, S. (2020). Deep Stock Predictions.
    arXiv:2006.04992.; P5-S, round 3, does not bear on E5 or PES; screen NOT SCREENED.
- *RQ4, RQ5.* `oaw3040970586` Harvey, D. I., Leybourne, S. J., Sollis, R., & Taylor, A. M. R. (2021). Real-time
    detection of regimes of predictability in the US equity premium. Journal of Applied Econometrics 36(1), 45-70.; P5-J,
    round 2, bears on E5 or PES; screen FAIL.
- *RQ4, RQ5.* `oaw3046587362` Iyke, B. N., & Ho, S.-Y. (2021). Stock return predictability over four centuries: The role
    of commodity returns. Finance Research Letters 40, 101711.; P5-J, round 2, bears on E5 or PES; screen FAIL.
- *RQ4.* `oaw3052356208` Gao, P., Zhang, R. and Yang, X. (2020). The Application of Stock Index Price Prediction with
    Neural Network. Mathematical and Computational Applications 25(3), 53.; P5-K, round 4, bears on E5 or PES; screen
    FAIL.
- *RQ4, RQ5.* `oaw3090269120` Alqahtani, A., Bouri, E., & Vo, X. V. (2020). Predictability of GCC stock returns: The
    role of geopolitical risk and crude oil returns. Economic Analysis and Policy 68, 239-249.; P5-J, round 2, bears on E5
    or PES; screen FAIL.
- *RQ4.* `oaw3096278480` Ecer, F., Ardabili, S., Band, S. S. and Mosavi, A. (2020). Training Multilayer Perceptron with
    Genetic Algorithms and Particle Swarm Optimization for Modeling Stock Price Index Prediction. Entropy 22(11), 1239.;
    P5-R, round 5, does not bear on E5 or PES; screen NOT SCREENED.
- *RQ4, RQ5.* `oaw3101049831` de Oliveira Souza, T. (2020). Two out-of-sample forecasting models of the equity premium.
    Discussion Papers on Business and Economics No. 11/2020, University of Southern Denmark.; P5-J, round 2, bears on E5
    or PES; screen MIXED: u1 FAIL (S1 or S2 not PASS); u2 PASS.
- *RQ4.* `oaw3107551118` Chang, V., Man, X., Xu, Q. A. and Hsu, C.-H. (2021). Pairs trading on different portfolios
    based on machine learning. Expert Systems 38(3), e12649.; P5-K, round 3, does not bear on E5 or PES; screen NOT
    SCREENED.
- *RQ4.* `oaw3115276530` Chen, S. and Zhou, C. (2021). Stock Prediction Based on Genetic Algorithm Feature Selection and
    Long Short-Term Memory Neural Network. IEEE Access 9, 9066-9072.; P5-K, round 4, bears on E5 or PES; screen FAIL.
- *RQ4.* `oaw3119920894` Villada-Duque, F., López-Lezama, J. M. and Barrientos-Marín, J. (2020). Forecasting Prices in
    Financial Markets Using Artificial Neural Networks. International Journal of Engineering Research and Technology
    13(11), 3247-3250.; P5-R, round 5, bears on E5 or PES; screen NOT SCREENED.
- *RQ4.* `oaw3121251767` Fan, Z., Xiao, X., & Zhou, H. (2022). Moment risk premia and stock return predictability.
    Journal of Financial and Quantitative Analysis, 57(1), 67-93.; P5-J, round 2, bears on E5 or PES; screen FAIL.
- *RQ4, RQ5.* `oaw3121577202` Oikonomikou, L. E. (2016). Comparing the market risk premia forecasts in JSE and NYSE
    equity markets. Courant Research Centre 'Poverty, Equity and Growth' Discussion Paper No. 203, University of
    Göttingen.; P5-J, round 2, bears on E5 or PES; screen PASS.
- *RQ4, RQ5.* `oaw3121774162` Siliverstovs, B. (2017). International stock return predictability: On the role of the
    United States in bad and good times. Applied Economics Letters 24(11), 771-773.; P5-J, round 2, bears on E5 or PES;
    screen PASS.
- *RQ4, RQ5.* `oaw3122613348` Haase, F., & Neuenkirch, M. (2023). Predictability of bull and bear markets: A new look at
    forecasting stock market regimes (and returns) in the US. International Journal of Forecasting 39(2), 587-605.; P5-J,
    round 2, bears on E5 or PES; screen PASS.
- *RQ4, RQ5.* `oaw3122679999` Papapostolou, N. C., Pouliasis, P. K., Nomikos, N. K., & Kyriakou, I. (2016). Shipping
    investor sentiment and international stock return predictability. Transportation Research Part E 96, 81-94.; P5-J,
    round 2, bears on E5 or PES; screen FAIL.
- *RQ4, RQ9.* `oaw3122943125` Caporale, G. M., Gil-Alana, L., & Plastun, A. (2018). Short-Term Price Overreactions:
    Identification, Testing, Exploitation. Computational Economics 51(4), 913-940.; P5-J, round 2, bears on E5 or PES;
    screen FAIL.
- *RQ4, RQ9.* `oaw3123314333` Faria, G., & Verona, F. (2017). Forecasting the equity risk premium with
    frequency-decomposed predictors. Bank of Finland Research Discussion Papers, No. 1/2017.; P5-J, round 2, bears on E5
    or PES; screen FAIL.
- *RQ4.* `oaw3123613927` Gurrib, I. (2020). Can the leading US energy stock prices be predicted using the Ichimoku
    Cloud? International Journal of Energy Economics and Policy 11(1), 41-51.; P5-A, round 3, bears on E5 or PES; screen
    FAIL.
- *RQ4.* `oaw3124029809` Kellard, N., Nankervis, J., & Papadimitriou, F. (2006). Predicting the UK Equity Premium with
    Dividend Ratios: An Out-Of-Sample Recursive Residuals Graphical Approach. University of Essex working paper (April
    2006), posted in RePEc's mmf2006 collection.; P5-S, round 3, bears on E5 or PES; screen PASS.
- *RQ4, RQ5.* `oaw3124059488` Buncic, D., & Tischhauser, M. (2017). Macroeconomic factors and equity premium
    predictability. International Review of Economics & Finance 51, 621-644.; P5-J, round 2, bears on E5 or PES; screen
    FAIL.
- *RQ4.* `oaw3124194156` Kamalov, F., Smail, L., & Gurrib, I. (2020). Stock price forecast with deep learning. 2020
    International Conference on Decision Aid Sciences and Application (DASA), 1098-1102.; P5-S, round 3, bears on E5 or
    PES; screen FAIL.
- *RQ4, RQ7.* `oaw3124617862` Sun, G., Lin, J., Yang, C., Yin, X., Li, Z., Guo, P., Sun, J., Fan, X., & Pan, B. (2021).
    Stock Price Forecasting: An Echo State Network Approach. Computer Systems Science & Engineering 36(3).; P5-S, round 3,
    does not bear on E5 or PES; screen NOT SCREENED.
- *RQ4, RQ5.* `oaw3124660817` Faria, G., & Verona, F. (2016). Forecasting stock market returns by summing the
    frequency-decomposed parts. Bank of Finland Research Discussion Papers 29/2016.; P5-J, round 2, bears on E5 or PES;
    screen FAIL.
- *RQ4.* `oaw3125210124` Oliver Muncharaz, J. (2020). Comparing classic time series models and the LSTM recurrent neural
    network: An application to S&P 500 stocks. Finance, Markets and Valuation 6(2), 137-148.; P5-K, round 4, does not bear
    on E5 or PES; screen NOT SCREENED.
- *RQ4.* `oaw3125324090` Meligkotsidou, L., Panopoulou, E., Vrontos, I. D., & Vrontos, S. D. (2019). Out-of-sample
    equity premium prediction: A complete subset quantile regression approach. The European Journal of Finance.; P5-J,
    round 2, bears on E5 or PES; screen FAIL.
- *RQ4, RQ5.* `oaw3125343699` Andriosopoulos, D., Chronopoulos, D. K., & Papadimitriou, F. I. (2014). Can the
    information content of share repurchases improve the accuracy of equity premium predictions? Journal of Empirical
    Finance 26, 96-111.; P5-J, round 2, bears on E5 or PES; screen FAIL.
- *RQ4.* `oaw3126338114` Kaczmarek, T., & Perez, K. (2022). Building portfolios based on machine learning predictions.
    Economic Research-Ekonomska Istraživanja 35(1), 19-37.; P5-J, round 2, bears on E5 or PES; screen FAIL.
- *RQ4.* `oaw3126479554` Ji, Y., Liew, A. W.-C., & Yang, L. (2021). A Novel Improved Particle Swarm Optimization With
    Long-Short Term Memory Hybrid Model for Stock Indices Forecast. IEEE Access 9, 23660-23671.; P5-S, round 4, does not
    bear on E5 or PES; screen NOT SCREENED.
- *RQ4, RQ9.* `oaw3129107627` Turner, Z., Labille, K. and Gauch, S. (2021). Lexicon-based sentiment analysis for stock
    movement prediction. Journal of Construction Materials 2(3), 3-5.; P5-R, round 5, bears on E5 or PES; screen FAIL.
- *RQ4.* `oaw3145838940` Zhang, X., Liu, S., & Zheng, X. (2021). Stock Price Movement Prediction Based on a Deep
    Factorization Machine and the Attention Mechanism. Mathematics 9(8), 800.; P5-S, round 3, bears on E5 or PES; screen
    FAIL.
- *RQ4, RQ5.* `oaw3149036107` Byrne, J. P., & Fu, R. (2016). Stock return prediction with fully flexible models and
    coefficients. MPRA Paper No. 75366, Heriot-Watt University.; P5-J, round 2, bears on E5 or PES; screen FAIL.
- *RQ4.* `oaw3150379512` Chen, X., Li, B., & Worthington, A. C. (2021). Higher moments and US industry returns: realized
    skewness and kurtosis. Review of Accounting and Finance.; P5-J, round 2, bears on E5 or PES; screen FAIL.
- *RQ4, RQ5.* `oaw3154062084` Yin, A. (2021). Forecasting the market equity premium: Does nonlinearity matter?
    International Journal of Economics and Finance 13(5), 9-22.; P5-J, round 2, bears on E5 or PES; screen FAIL.
- *RQ4.* `oaw3154339981` Sawhney, R., Wadhwa, A., Agarwal, S. and Shah, R. R. (2021). FAST: Financial News and Tweet
    Based Time Aware Network for Stock Trading. Proceedings of EACL 2021, 2164-2175.; P5-K, round 4, bears on E5 or PES;
    screen FAIL.
- *RQ4, RQ8.* `oaw3160222876` Hsu, Y.-L., Tsai, Y.-C. and Li, C.-T. (2021). FinGAT: Financial Graph Attention Networks
    for Recommending Top-K Profitable Stocks. IEEE Transactions on Knowledge and Data Engineering; arXiv 2106.10159.;
    P5-K, round 4, bears on E5 or PES; screen NOT SCREENED.
- *RQ4.* `oaw3164235215` Zhang, Y., Li, J., Wang, H. and Choi, S.-C. T. (2021). Sentiment-Guided Adversarial Learning
    for Stock Price Prediction. Frontiers in Applied Mathematics and Statistics 7, 601105.; P5-K, round 4, does not bear
    on E5 or PES; screen NOT SCREENED.
- *RQ4.* `oaw3165031664` Chang, S.-H., Hsu, C.-W., Li, H.-Y., Zeng, W.-S. and Ho, J.-M. (2021). Short-Term Stock
    Price-Trend Prediction Using Meta-Learning. 2021 IEEE International Conference on Systems, Man, and Cybernetics (SMC);
    arXiv 2105.13599.; P5-K, round 4, does not bear on E5 or PES; screen NOT SCREENED.
- *RQ4.* `oaw3172892456` Sawhney, R., Wadhwa, A., Agarwal, S. and Shah, R. R. (2021). Quantitative Day Trading from
    Natural Language using Reinforcement Learning. Proceedings of NAACL-HLT 2021, 4018-4030.; P5-K, round 4, bears on E5
    or PES; screen FAIL.
- *RQ4.* `oaw3175475299` Mokhtari, S., Yen, K. K. and Liu, J. (2021). Effectiveness of Artificial Intelligence in Stock
    Market Prediction based on Machine Learning. International Journal of Computer Applications 183(7), 1-8 (arXiv
    2107.01031).; P5-R, round 5, does not bear on E5 or PES; screen NOT SCREENED.
- *RQ4, RQ5.* `oaw3175739105` Ito, K., Minami, K., Imajo, K., & Nakagawa, K. (2021). Trader-Company method: A
    metaheuristic for interpretable stock price prediction. Proceedings of the 20th International Conference on Autonomous
    Agents and Multiagent Systems (AAMAS 2021).; P5-J, round 2, bears on E5 or PES; screen PASS.
- *RQ4.* `oaw3178576742` Tuarob, S., Wettayakorn, P., Phetchai, P., Traivijitkhun, S., Lim, S., Noraset, T. and
    Thaipisutikul, T. (2021). DAViS: a unified solution for data collection, analyzation, and visualization in real-time
    stock market prediction. Financial Innovation 7, 56.; P5-R, round 5, bears on E5 or PES; screen FAIL.
- *RQ4, RQ5.* `oaw3183041490` Charles, A., Darné, O., & Kim, J. H. (2021). Stock return predictability: Evaluation based
    on interval forecasts. Oxford Bulletin of Economics and Statistics 83(6), 1385-1409.; P5-J, round 2, bears on E5 or
    PES; screen FAIL.
- *RQ4, RQ5.* `oaw3183681204` Moench, E., & Stein, T. (2025). Equity premium predictability over the business cycle.
    Journal of Financial and Quantitative Analysis.; P5-J, round 2, bears on E5 or PES; screen PASS.
- *RQ4.* `oaw3183959511` Chen, Q. (2021). Stock Movement Prediction with Financial News using Contextualized Embedding
    from BERT. arXiv 2107.08721.; P5-K, round 4, bears on E5 or PES; screen NOT SCREENED.
- *RQ4.* `oaw3194570300` Zhong, S. and Hitchcock, D. B. (2021). S&P 500 Stock Price Prediction Using Technical,
    Fundamental and Text Data. Statistics, Optimization & Information Computing 9(4), 769-788.; P5-K, round 4, bears on E5
    or PES; screen FAIL.
- *RQ4, RQ9.* `oaw3202207894` Sameer El Khatib, A. (2021). Sorte ou Técnica? Um Estudo sobre o Desempenho do Mercado de
    Ações à Luz de Diferentes Técnicas de Previsão [Luck or Technique? A Study on the Performance of the Stock Market in
    the Light of Different Forecasting Techniques]. Teoria e Prática em Administração 11(2), 13-27.; P5-R, round 5, does
    not bear on E5 or PES; screen NOT SCREENED.
- *RQ4.* `oaw4205875928` Bae, S. and Jeong, M. (2021). Forecasting KOSPI Return Using a Modified Stochastic AdaBoosting.
    East Asian Economic Review 25(4), 403-424.; P5-R, round 5, bears on E5 or PES; screen FAIL.
- *RQ4.* `oaw4224303069` Díaz, R., Solares, E., de-León-Gómez, V. and Salas, F. G. (2022). Stock Portfolio Management in
    the Presence of Downtrends Using Computational Intelligence. Applied Sciences 12(8), 4067.; P5-R, round 5, bears on E5
    or PES; screen FAIL.
- *RQ4, RQ9.* `oaw4226038403` Solares, E., Salas, F. G., De-Leon-Gomez, V. and Díaz, R. (2022). A Comprehensive Soft
    Computing-Based Approach to Portfolio Management by Discarding Undesirable Stocks. IEEE Access 10, 40467-40481.; P5-R,
    round 5, bears on E5 or PES; screen NOT SCREENED.
- *RQ4.* `oaw4283691037` Saud, A. S. and Shakya, S. (2022). Directional movement index based machine learning strategy
    for predicting stock trading signals. International Journal of Electrical and Computer Engineering 12(4), 4185-4194.;
    P5-K, round 4, does not bear on E5 or PES; screen NOT SCREENED.
- *RQ4.* `oaw4285376825` Aminimehr, A., Bajalan, S. and Hekmat, H. (2021). A study on the characteristics of TSE index
    return data and introducing a regime switching prediction method based on neural networks [in Persian, English
    abstract]. Journal of Financial Management Perspective 11(34), 145-171.; P5-R, round 5, bears on E5 or PES; screen
    FAIL.
- *RQ4.* `oaw4287589027` Djoumbissie, D. R. (2020). Predicting direction of any stock index in a unified Transfer
    Learning Framework with an a Priori Causal Graph as main Input. arXiv:2011.13113 (v3, 28 April 2022).; P5-K, round 4,
    bears on E5 or PES; screen FAIL.
- *RQ4.* `oaw4291007905` Wang, J., Li, X., Jia, H. and Peng, T. (2022). A graph-based approach to multi-source
    heterogeneous information fusion in stock market. PLOS ONE 17(8), e0272083.; P5-R, round 5, does not bear on E5 or
    PES; screen NOT SCREENED.
- *RQ4, RQ5.* `oaw4294534113` Bai, Y. (2022). 150 years of return predictability around the world: A holistic view
    across assets. arXiv 2209.00121 (preliminary draft).; P5-J, round 2, bears on E5 or PES; screen PASS.
- *RQ4.* `oaw4294691400` Kabbani, T. and Duman, E. (2022). Deep Reinforcement Learning Approach for Trading Automation
    in the Stock Market. IEEE Access 10, 93564-93574.; P5-K, round 4, bears on E5 or PES; screen FAIL.
- *RQ4.* `oaw4294865749` Zhang, R. (2022). LSTM-based Stock Prediction Modeling and Analysis. In Proceedings of the 2022
    7th International Conference on Financial Innovation and Economic Development (ICFIED 2022), Advances in Economics,
    Business and Management Research 211 (Atlantis Press).; P5-S, round 3, bears on E5 or PES; screen FAIL.
- *RQ4.* `oaw4297105294` Tonkin, I., Gepp, A., Harris, G., & Vanstone, B. (2023). Adapting deep learning models between
    regional markets. Neural Computing and Applications 35(2), 1483-1492.; P5-J, round 1, bears on E5 or PES; screen FAIL.
- *RQ4.* `oaw4297910699` Almeida, C., Freire, G., Garcia, R., & Hizmeri, R. (2026). Tail risk and asset prices in the
    short-term. Review of Finance 30(6), 1895-1935.; P5-S, round 3, bears on E5 or PES; screen PASS.
- *RQ4.* `oaw4307320955` Malladi, R. K. (2024). Application of Supervised Machine Learning Techniques to Forecast the
    COVID-19 U.S. Recession and Stock Market Crash. Computational Economics 63, 1021-1045.; P5-R, round 5, bears on E5 or
    PES; screen NOT SCREENED.
- *RQ4, RQ5.* `oaw4308305283` Un, K. S., & Ausloos, M. (2022). Equity premium prediction: Taking into account the role
    of long, even asymmetric, swings in stock market behavior. Physica A 606, 128285.; P5-J, round 2, bears on E5 or PES;
    screen MIXED: u1 FAIL (S1 or S2 not PASS); u2 PASS; u3 FAIL (S1 or S2 not PASS).
- *RQ4.* `oaw4308440268` Hassan, M. A., Youssif, A. A., Imam, O. and Ghoneim, A. S. (2022). On the Impact of News for
    Reliable Stock Market Predictions: An LSTM-based Ensemble using FinBERT Word-Embeddings. WSEAS Transactions on
    Computers 21, 294-303.; P5-R, round 5, bears on E5 or PES; screen FAIL.
- *RQ4.* `oaw4311431117` Jafari, A. and Haratizadeh, S. (2022). NETpred: Network-based modeling and prediction of
    multiple connected market indices. arXiv 2212.05916.; P5-R, round 5, bears on E5 or PES; screen FAIL.
- *RQ4.* `oaw4312629921` Diqi, M. (2022). StockTM: Accurate Stock Price Prediction Model Using LSTM. International
    Journal of Informatics and Computation (IJICOM) 4(1).; P5-S, round 3, does not bear on E5 or PES; screen NOT SCREENED.
- *RQ4.* `oaw4312946116` He, K. and Jiang, Q. (2022). Research on stock prediction algorithm based on CNN and LSTM.
    Academic Journal of Computing & Information Science 5(12), 98-106.; P5-K, round 4, bears on E5 or PES; screen NOT
    SCREENED.
- *RQ4, RQ5.* `oaw4313479078` Alexandridis, A. K., Apergis, I., Panopoulou, E., & Voukelatos, N. (2023). Equity premium
    prediction: The role of information from the options market. Journal of Financial Markets 64, 100801.; P5-J, round 2,
    bears on E5 or PES; screen PASS.
- *RQ4.* `oaw4316039381` Ferrer Fernández, M., Henry, Ó. T., Pybis, S., & Stamatogiannis, M. P. (2023). Can we forecast
    better in periods of low uncertainty? The role of technical indicators. Journal of Empirical Finance.; P5-J, round 2,
    bears on E5 or PES; screen PASS.
- *RQ4.* `oaw4316496616` Moskalenko, V., Santalova, A. and Fonta, N. (2022). Study of Neural Networks for Forecasting
    the Value of Company Shares in an Unstable Economy. Bulletin of National Technical University KhPI, Series: System
    Analysis, Control and Information Technologies 2(8), 16-23.; P5-R, round 5, does not bear on E5 or PES; screen NOT
    SCREENED.
- *RQ4.* `oaw4317930845` Liapis, C. M., Karanikola, A. and Kotsiantis, S. (2023). Investigating Deep Stock Market
    Forecasting with Sentiment Analysis. Entropy 25(2), 219.; P5-R, round 5, bears on E5 or PES; screen NOT SCREENED.
- *RQ4, RQ5.* `oaw4318473863` Mohd Nor, S., Zawawi, N. H. M., Wickremasinghe, G., & Halim, Z. A. (2023). Is technical
    analysis profitable on renewable energy stocks? Evidence from trend-reinforcing, mean-reverting and hybrid fractal
    trading systems. Axioms 12(2), 127.; P5-J, round 2, bears on E5 or PES; screen FAIL.
- *RQ4.* `oaw4320085943` Sun, S., Wang, R. and An, B. (2022). Quantitative Stock Investment by Routing Uncertainty-Aware
    Trading Experts: A Multi-Task Learning Approach. arXiv:2207.07578.; P5-K, round 4, bears on E5 or PES; screen FAIL.
- *RQ4.* `oaw4320917115` Velu, S. R., Ravi, V. and Tabianan, K. (2023). Multi-Lexicon Classification and Valence-Based
    Sentiment Analysis as Features for Deep Neural Stock Price Prediction. Sci 5(1), 8.; P5-R, round 5, does not bear on
    E5 or PES; screen NOT SCREENED.
- *RQ4.* `oaw4323907194` Wang, C., Ren, J. and Liang, H. (2023). MSGraph: Modeling multi-scale K-line sequences with
    graph attention network for profitable indices recommendation. Electronic Research Archive 31(5), 2626-2650.; P5-K,
    round 4, bears on E5 or PES; screen FAIL.
- *RQ4.* `oaw4324361235` Hao, Z., Zhang, H., & Zhang, Y. (2023). Stock Portfolio Management by Using Fuzzy Ensemble Deep
    Reinforcement Learning Algorithm. Journal of Risk and Financial Management 16(3), 201.; P5-S, round 3, bears on E5 or
    PES; screen FAIL.
- *RQ4.* `oaw4365140906` Sami, H. M., Ahshan, K. A., & Rozario, P. N. (2023). Determining the Best Activation Functions
    for Predicting Stock Prices in Different (Stock Exchanges) Through Multivariable Time Series Forecasting of LSTM.
    Australian Journal of Engineering and Innovative Technology 5(2), 63-71.; P5-S, round 3, does not bear on E5 or PES;
    screen NOT SCREENED.
- *RQ4, RQ9.* `oaw4365935582` Tahernezhad, F., Najafi, A. A. and Mohseni, H. (2022). Market Timing by Considering the
    Investor Sentiment Index in Tehran Stock Exchange [in Persian, English abstract]. Journal of Financial Management
    Perspective 12(37), 175-204.; P5-R, round 5, does not bear on E5 or PES; screen NOT SCREENED.
- *RQ4.* `oaw4366732161` Shah, A., Doshi, M., Parekh, M., Deliwala, N. and Chawan, P. M. (2023). Identifying Trades
    Using Technical Analysis and ML/DL Models. arXiv 2304.09936.; P5-A, round 2, does not bear on E5 or PES; screen NOT
    SCREENED.
- *RQ4.* `oaw4366778062` Zhang, Y. (2023). Stock Price Prediction using LSTM Model. Highlights in Science, Engineering
    and Technology 44 (SDPIT 2023).; P5-S, round 3, does not bear on E5 or PES; screen NOT SCREENED.
- *RQ4, RQ5.* `oaw4376104808` Iworiso, J. (2023). Forecasting stock market out-of-sample with regularised regression
    training techniques. International Journal of Econometrics and Financial Management 11(1), 1-12.; P5-J, round 2, bears
    on E5 or PES; screen FAIL.
- *RQ4.* `oaw4376646587` Saravanan, V., Paudel, L., Acharya, P., Paramasivam, P. and Pillai, A. S. (2023). An Efficient
    LSTM-Based Deep Learning Model for Stock Prediction Analytics and Real-time Visualization. Research Square preprint,
    doi:10.21203/rs.3.rs-2920654/v1.; P5-K, round 4, does not bear on E5 or PES; screen NOT SCREENED.
- *RQ4.* `oaw4379404804` Saranya, K., Vijayashaarathi, S., Sasirekha, N., Koushikrajaa, M. and Lohith Raksha, S. (2023).
    Stock Market Price Prediction Using Machine Learning. Journal of Population Therapeutics and Clinical Pharmacology
    30(12), e130-e136.; P5-K, round 4, does not bear on E5 or PES; screen NOT SCREENED.
- *RQ4.* `oaw4379986297` Alexander, N. and Scherer, W. T. (2023). Using Machine Learning to Forecast Market Direction
    with Efficient Frontier Coefficients. The Journal of Financial Data Science, doi:10.3905/jfds.2023.1.128.; P5-K, round
    3, bears on E5 or PES; screen PASS.
- *RQ4.* `oaw4382491923` Qiao, Y., Xia, Y., Li, X., Li, Z. and Ge, Y. (2023). Higher-order Graph Attention Network for
    Stock Selection with Joint Analysis. arXiv:2306.15526.; P5-K, round 4, bears on E5 or PES; screen FAIL.
- *RQ4.* `oaw4382582948` Oukhouya, H., & El Himdi, K. (2023). Comparing Machine Learning Methods—SVR, XGBoost, LSTM, and
    MLP— For Forecasting the Moroccan Stock Market. Computer Sciences & Mathematics Forum 7(1), 39.; P5-S, round 3, does
    not bear on E5 or PES; screen NOT SCREENED.
- *RQ4.* `oaw4382654762` Nirob, F. A. and Hasan, M. M. (2023). Predicting Stock Price from Historical Data using LSTM
    Technique. Journal of Artificial Intelligence and Data Science 3(1), 36-49.; P5-K, round 4, does not bear on E5 or
    PES; screen NOT SCREENED.
- *RQ4.* `oaw4384518871` Wang, S. (2023). A Stock Price Prediction Method Based on BiLSTM and Improved Transformer. IEEE
    Access 11, 104211-104223.; P5-K, round 4, bears on E5 or PES; screen FAIL.
- *RQ4, RQ5.* `oaw4385458056` Kakad, R., & Shinde, S. (2023). LSTM-based stock price prediction by utilizing an adaptive
    labelling strategy to optimize the feature selection duration. International Journal for Research in Applied Science
    and Engineering Technology 11(7).; P5-J, round 2, bears on E5 or PES; screen FAIL.
- *RQ4.* `oaw4385506464` Low, P. R. and Sakk, E. (2023). Comparison between autoregressive integrated moving average and
    long short term memory models for stock price prediction. IAES International Journal of Artificial Intelligence 12(4),
    1828-1835.; P5-R, round 5, bears on E5 or PES; screen FAIL.
- *RQ4.* `oaw4386162289` Lin, Z. (2023). Comparative Study of LSTM and Transformer for A-Share Stock Price Prediction.
    Atlantis Highlights in Intelligent Systems (Atlantis Press), doi:10.2991/978-94-6463-222-4_7.; P5-K, round 4, bears on
    E5 or PES; screen FAIL.
- *RQ4.* `oaw4386165526` Mroua, M. and Lamine, A. (2023). Financial time series prediction under Covid-19 pandemic
    crisis with Long Short-Term Memory (LSTM) network. Humanities and Social Sciences Communications 10, 530.; P5-K, round
    4, bears on E5 or PES; screen PASS.
- *RQ4, RQ5.* `oaw4387142759` Du, Q., Wang, Y., Wei, C., & Wei, K. C. J. (2023). Machine learning, anomalies, and the
    expected market return: Evidence from China. Pacific-Basin Finance Journal 82, 102168.; P5-J, round 2, bears on E5 or
    PES; screen FAIL.
- *RQ4.* `oaw4387672029` Soliman, W. M., Chen, Z., Johnson, C. and Wong, S. (2023). ETF Markets' Prediction & Assets
    Management Platform Using Probabilistic Autoregressive Recurrent Networks. The Eurasia Proceedings of Science,
    Technology, Engineering & Mathematics 23, 485-494 (ICRETS 2023).; P5-R, round 5, does not bear on E5 or PES; screen
    NOT SCREENED.
- *RQ4.* `oaw4387936145` Huang, X. (2023). Stock Price Prediction Based On Neural Networks Incorporating Attention
    Mechanisms. In Y. Jiao et al. (eds.), Proceedings of the 3rd International Conference on Internet Finance and Digital
    Economy (ICIFDE 2023), Atlantis Highlights in Economics, Business and Management 1, 506-514 (Atlantis Press).; P5-S,
    round 3, bears on E5 or PES; screen FAIL.
- *RQ4.* `oaw4387994863` Chipwanya, R. (2023). Stock Market Directional Bias Prediction Using ML Algorithms. arXiv
    2310.16855.; P5-R, round 5, bears on E5 or PES; screen NOT SCREENED.
- *RQ4.* `oaw4388020207` Lin, Y. and Liu, B. (2023). A Framework for Enhancing Stock Investment Performance by
    Predicting Important Trading Points with Return-Adaptive Piecewise Linear Representation and Batch Attention
    Multi-Scale Convolutional Recurrent Neural Network. Entropy 25(11), 1500.; P5-K, round 4, does not bear on E5 or PES;
    screen NOT SCREENED.
- *RQ4.* `oaw4388202031` Shaju, B., & Narayan, V. (2023). Prediction Model for Stock Trading Using Combined Long Short
    Term Memory and Neural Prophet with Regressors. International Journal of Intelligent Engineering and Systems 16(6).;
    P5-S, round 3, does not bear on E5 or PES; screen NOT SCREENED.
- *RQ4.* `oaw4388531802` Yang, S., Ding, Y., Xie, B., Guo, Y., Bai, X., Qian, J., Gao, Y., Wang, W., & Ren, J. (2023).
    Advancing Financial Forecasts: A Deep Dive into Memory Attention and Long-Distance Loss in Stock Price Predictions.
    Applied Sciences 13(22), 12160.; P5-S, round 3, bears on E5 or PES; screen FAIL.
- *RQ4.* `oaw4388844339` Chen, A. Y. and Dim, C. (2023). High-Throughput Asset Pricing. arXiv:2311.10685 (v3, 2 June
    2025).; P5-K, round 3, bears on E5 or PES; screen PASS.
- *RQ4.* `oaw4388863722` Mcwera, A., & Mba, J. C. (2023). Predicting stock market direction in South African banking
    sector using ensemble machine learning techniques. Data Science in Finance and Economics 3(4), 401-426.; P5-S, round
    3, bears on E5 or PES; screen FAIL.
- *RQ4.* `oaw4388969047` Tsai, P.-F., Gao, C.-H. and Yuan, S.-M. (2023). Stock Selection Using Machine Learning Based on
    Financial Ratios. Mathematics 11(23), 4758.; P5-R, round 5, bears on E5 or PES; screen FAIL.
- *RQ4.* `oaw4388994286` Wei, Z., Dai, B. and Lin, D. (2023). E2EAI: End-to-End Deep Learning Framework for Active
    Investing. Proceedings of the Fourth ACM International Conference on AI in Finance (ICAIF 2023).; P5-K, round 4, does
    not bear on E5 or PES; screen NOT SCREENED.
- *RQ4.* `oaw4389388190` Dutta, D. (2023). ARIMA-Based Forecasting of S&P BSE SENSEX Returns. Management Journal for
    Advanced Research 3(6), 1-8.; P5-K, round 3, bears on E5 or PES; screen NOT SCREENED.
- *RQ4.* `oaw4389428491` Reyes Santiago, A. and González Maíz Jiménez, J. (2023). Machine learning portfolios for US
    stock prices: Directional forecasting before and during the COVID-19 pandemic. Contaduría y Administración 69(4),
    254-277.; P5-R, round 5, bears on E5 or PES; screen FAIL.
- *RQ4.* `oaw4389505778` Goel, H., Agarwal, M., Chhabra, M. and Som, B. K. (2023). The Predictive Power of Macroeconomic
    Variables on the Indian Stock Market Utilizing an Ann Model Approach: An Empirical Investigation Based on BSE Sensex.
    Folia Oeconomica Stetinensia 23(2), 116-131.; P5-R, round 5, does not bear on E5 or PES; screen NOT SCREENED.
- *RQ4.* `oaw4391135931` Pathak, P. (2024). Stock Market Prediction using Machine Learning. International Journal For
    Multidisciplinary Research 6(1).; P5-R, round 5, does not bear on E5 or PES; screen NOT SCREENED.
- *RQ4.* `oaw4392107045` Wang, Q., & Xiao, Y. (2024). Optimized Investment Strategy Based on Long Short-Term Memory
    Networks (LSTMs). American Journal of Applied Mathematics and Statistics 12(1), 15-23.; P5-S, round 3, does not bear
    on E5 or PES; screen NOT SCREENED.
- *RQ4.* `oaw4393259685` Dhokane, R. M., & Agarwal, S. (2023). Stock market prediction using the LSTM algorithm in
    association with the Relative Strength Index (RSI) and Exponential Moving Average (EMA) indicators. Research Square
    preprint, posted 4 October 2023 (published 2024 as 'A Predictive Model of the Stock Market Using the LSTM Algorithm
    with a Combination of Exponential Moving Average (EMA) and Relative Strength Index (RSI) Indicators', Journal of The
    Institution of Engineers (India): Series B).; P5-S, round 3, bears on E5 or PES; screen FAIL.
- *RQ4.* `oaw4398140683` Halder, S., Bagchi, D., Samanta, A., Mondal, D., Samanta, S., Hati, S. and Kundu, A. (2024).
    Strategic Selection of Machine Learning Models for Short-term Trading Optimization. International Journal for
    Multidisciplinary Research 6(3).; P5-K, round 4, does not bear on E5 or PES; screen NOT SCREENED.
- *RQ4, RQ5.* `oaw4398206872` Zhou, C., Huang, Y., Cui, K., & Lu, X. (2024). R-DDQN: Optimizing algorithmic trading
    strategies using a reward network in a double DQN. Mathematics 12(11), 1621.; P5-J, round 2, bears on E5 or PES;
    screen FAIL.
- *RQ4.* `oaw4399091994` Zolfagharinia, H., Najafi, M., Rizvi, S. and Haghighi, A. (2024). Unleashing the Power of
    Tweets and News in Stock-Price Prediction Using Machine-Learning Techniques. Algorithms 17(6), 234.; P5-K, round 4,
    bears on E5 or PES; screen FAIL.
- *RQ4.* `oaw4399457765` Hollstein, F., Prokopczuk, M., Tharann, B., & Wese Simen, C. (2025). Predicting the equity
    premium around the globe: Comprehensive evidence from a large sample. International Journal of Forecasting 41(1),
    208-228.; P5-J, round 2, bears on E5 or PES; screen FAIL.
- *RQ4, RQ5.* `oaw4399850177` Bessler, W., & Wolff, D. (2024). Portfolio optimization with sector return prediction
    models. Journal of Risk and Financial Management 17(6), 254.; P5-J, round 2, bears on E5 or PES; screen FAIL.
- *RQ4.* `oaw4400264091` Ardisurya and Rizkinia, M. (2024). Implementation of Diffusion Variational Autoencoder for
    Stock Price Prediction with the Integration of Historical and Market Sentiment Data. International Journal of
    Electrical, Computer and Biomedical Engineering 2(2), 229-242.; P5-R, round 5, does not bear on E5 or PES; screen NOT
    SCREENED.
- *RQ4.* `oaw4400469846` Akyüz, S. Ö., Karadayı Ataş, P. and Benkhaldoun, A. (2024). Predicting stock market by
    sentiment analysis and deep learning. Operations Research and Decisions 34(2).; P5-K, round 4, bears on E5 or PES;
    screen FAIL.
- *RQ4.* `oaw4400702902` Gui, H. (2024). Machine learning in weekly movement prediction. arXiv:2407.09831.; P5-K, round
    4, bears on E5 or PES; screen PASS.
- *RQ4.* `oaw4400902176` Zhang, C. (2024). Fusion of Movement and Naïve Predictions for Point Forecasting in Univariate
    Random Walks. SSRN 4903513; arXiv 2406.14469 (v11, 2025, retitled 'Movement Prediction-Adjusted Naive Forecast: Is the
    Naive Baseline Unbeatable in Financial Time Series Forecasting?').; P5-R, round 5, bears on E5 or PES; screen FAIL.
- *RQ4.* `oaw4400980336` Ashby, M. (2024). Are Regulatory Short Sale Data a Profitable Predictor of UK Stock Returns?
    Journal of Risk and Financial Management 17(8), 320.; P5-J, round 2, bears on E5 or PES; screen FAIL.
- *RQ4.* `oaw4401063612` Tashakkori, A., Erfanibehrouz, N., Mirshekari, S., Sodagartojgi, A., & Gupta, V. (2024).
    Enhancing stock market prediction accuracy with recurrent deep learning models: A case study on the CAC40 index. World
    Journal of Advanced Research and Reviews 23(1), 2309-2321.; P5-S, round 3, bears on E5 or PES; screen FAIL.
- *RQ4.* `oaw4401224434` Poernamawatie, F., Susipta, I. N., & Winarno, D. (2024). Sharia Bank of Indonesia Stock Price
    Prediction using Long Short-Term Memory. Journal of Economics, Finance and Management Studies 7(7), 4777-4782.; P5-S,
    round 4, does not bear on E5 or PES; screen NOT SCREENED.
- *RQ4.* `oaw4401684387` Yao, Y. (2024). Predicting Stock Prices Using The RF-LSTM Combination Model. Highlights in
    Science, Engineering and Technology 111 (ACME 2024).; P5-S, round 3, does not bear on E5 or PES; screen NOT SCREENED.
- *RQ4, RQ5.* `oaw4401918010` Xiao, S. (2024). A study of Chinese stock price prediction based on LSTM and time series
    linear regression model. Advances in Economics, Management and Political Sciences 98 (Proceedings of ICFTBA 2024
    Workshop).; P5-J, round 2, bears on E5 or PES; screen FAIL.
- *RQ4.* `oaw4402074318` Hu, L. and Shen, Y. (2024). Hybrid Machine Learning Models for Predicting Relative Returns of
    Five Major Global Stock Indices. Research Square preprint, doi:10.21203/rs.3.rs-4818027/v1.; P5-K, round 3, bears on
    E5 or PES; screen PASS.
- *RQ4.* `oaw4402082994` Zografopoulos, L., Iannino, M. C., Psaradellis, I., & Sermpinis, G. (2025). Industry return
    prediction via interpretable deep learning. European Journal of Operational Research 321, 257-268.; P5-J, round 2,
    bears on E5 or PES; screen FAIL.
- *RQ4.* `oaw4402136487` Gurung, M., Neupane, P. and Shrestha, S. (2024). Stock Market Prediction in Nepali Stock Market
    using Machine Learning Model. KEC Journal of Science and Engineering 8(1), 158-168.; P5-K, round 4, does not bear on
    E5 or PES; screen NOT SCREENED.
- *RQ4.* `oaw4402319571` Gao, Z., & Jing, J. (2024). Stock Price Forecasting with Optimized Long Short-Term Memory
    Network with Manta Ray Foraging Optimization. International Journal of Advanced Computer Science and Applications
    15(8).; P5-S, round 3, does not bear on E5 or PES; screen NOT SCREENED.
- *RQ4.* `oaw4402340734` Sunday, D. O. (2024). Application of Long Short-Term Memory (LSTM) in Stock Price Prediction.
    International Journal of Development and Economic Sustainability 12(3), 36-45.; P5-S, round 3, does not bear on E5 or
    PES; screen NOT SCREENED.
- *RQ4.* `oaw4402670431` Wang, M., Izumi, K. and Sakaji, H. (2024). LLMFactor: Extracting Profitable Factors through
    Prompts for Explainable Stock Movement Prediction. Findings of the Association for Computational Linguistics: ACL
    2024.; P5-K, round 4, bears on E5 or PES; screen FAIL.
- *RQ4.* `oaw4402938219` Ayyıldız, N. (2024). Bankacılık Sektörüne Derin Öğrenme Yöntemiyle Bakış: BİST Banka Endeksi
    Hareket Yönlerinin Tahmini. İnsan ve Toplum Bilimleri Araştırmaları Dergisi 13(3), 1277-1291.; P5-R, round 5, does not
    bear on E5 or PES; screen NOT SCREENED.
- *RQ4.* `oaw4402990167` Sinha, A. K. (2024). Daily and Weekly Geometric Brownian Motion Stock Index Forecasts. Journal
    of Risk and Financial Management 17(10), 434.; P5-K, round 4, bears on E5 or PES; screen PASS.
- *RQ4.* `oaw4403303078` Sang, S., & Li, L. (2024). A Stock Prediction Method Based on Heterogeneous Bidirectional LSTM.
    Applied Sciences 14(20), 9158.; P5-S, round 3, bears on E5 or PES; screen FAIL.
- *RQ4.* `oaw4403460289` Tripathi, A., Tripathi, A., Trenz, O., & Mishra, P. K. (2024). Comparative Analysis of Selected
    Time Series Forecasting Approaches for Indian Markets. In Proceedings of the 26th International Scientific Conference
    Economic Competitiveness and Sustainability (Brno, 21-22 March 2024), Mendel University in Brno, 167-.; P5-S, round 3,
    does not bear on E5 or PES; screen NOT SCREENED.
- *RQ4.* `oaw4403928990` Phan, J. and Chang, H.-F. (2024). Leveraging Fundamental Analysis for Stock Trend Prediction
    for Profit. arXiv:2410.03913.; P5-K, round 4, bears on E5 or PES; screen FAIL.
- *RQ4.* `oaw4404149230` Li, P., Wei, Y. and Yin, L. (2025). Research on Stock Price Prediction Method Based on the
    GAN-LSTM-Attention Model. Computers, Materials & Continua 82(1), 609-625.; P5-A, round 2, does not bear on E5 or PES;
    screen NOT SCREENED.
- *RQ4.* `oaw4404369585` Fatemi, S., & Hu, Y. (2024). FinVision: A Multi-Agent Framework for Stock Market Prediction. In
    Proceedings of the 5th ACM International Conference on AI in Finance (ICAIF '24). (Read as arXiv:2411.08899v1.); P5-S,
    round 3, bears on E5 or PES; screen FAIL.
- *RQ4, RQ5.* `oaw4404438176` Demirer, R., & Yüksel, A. (2025). Do industries lead the stock market? Evidence from an
    emerging stock market. Borsa Istanbul Review 25, 21-33.; P5-J, round 2, bears on E5 or PES; screen PASS.
- *RQ4.* `oaw4404649746` Guo, J. (2024). Deep Learning in Long-Short Stock Portfolio Allocation: An Empirical Study.
    arXiv 2411.13555.; P5-K, round 4, bears on E5 or PES; screen FAIL.
- *RQ4.* `oaw4404754916` Ye, P., Zhang, H., & Zhou, X. (2024). CNN-CBAM-LSTM: Enhancing Stock Return Prediction Through
    Long and Short Information Mining in Stock Prediction. Mathematics 12(23), 3738.; P5-S, round 3, bears on E5 or PES;
    screen FAIL.
- *RQ4.* `oaw4404860092` Xiao, J. (2024). Research on Stock Price Prediction Based on ARIMA and LSTM Neural Network:
    Taking Citic Securities (600030) as an Example [in Chinese]. E-Commerce Letters 13(4), 6072-6083.; P5-R, round 5,
    bears on E5 or PES; screen NOT SCREENED.
- *RQ4.* `oaw4404862536` Bhute, A., Tripathi, M. M., Jadav, D., Kasar, A. and Bathia, A. (2024). Backtesting Brilliance:
    Leveraging Analytics for Comparing Buy & Hold Vs. Trading Strategies based on Technical Indicators. Journal of
    Informatics Education and Research 4(3).; P5-K, round 3, does not bear on E5 or PES; screen NOT SCREENED.
- *RQ4.* `oaw4405010097` Ayantse, C., Yaya, O. S., Joseph, O. U., & Arawomo, D. F. (2024). Predicting Nigerian Stock
    Market Returns Based on Daily Business News Headlines. Science Journal of Applied Mathematics and Statistics 12(6),
    90-98.; P5-S, round 3, does not bear on E5 or PES; screen NOT SCREENED.
- *RQ4, RQ9.* `oaw4405075875` Shamraeva, V. V. (2024). Mathematical Methods for Forecasting Stock Price Changes and
    Their Implementation Using Machine Learning Methods [in Russian]. Fundamental Research (Fundamental'nye issledovaniya)
    11, 88-96.; P5-R, round 5, does not bear on E5 or PES; screen NOT SCREENED.
- *RQ4.* `oaw4405135983` Saketha, N., & Chitra, K. (2024). FINSYNC AI: Stock Market Analysis. International Journal of
    Advanced Research in Science, Communication and Technology 4(6), November 2024.; P5-S, round 3, does not bear on E5 or
    PES; screen NOT SCREENED.
- *RQ4.* `oaw4405389670` Yuan, S. (2024). CSU's Predictive Power for Stock Expected Returns. Transactions on Economics,
    Business and Management Research 13 (BMMFT 2024).; P5-J, round 2, bears on E5 or PES; screen PASS.
- *RQ4.* `oaw4405399017` Navani, J. and Giri, N. (2024). Can AI models Outperform the Traditional Buy-and-Hold Strategy?
    Journal of Electrical Systems 20(11s), 1211-1219.; P5-R, round 5, bears on E5 or PES; screen FAIL.
- *RQ4.* `oaw4405468694` Liang, Y., Liu, Y., Wang, N., Yang, H., Zhang, B. and Wang, C. D. (2024). FinGPT: Enhancing
    Sentiment-Based Stock Movement Prediction with Dissemination-Aware and Context-Enriched LLMs. arXiv:2412.10823 (v2, 22
    June 2025).; P5-K, round 4, bears on E5 or PES; screen NOT SCREENED.
- *RQ4.* `oaw4405597245` Gülmez, B. (2024). Stock price prediction using the Sand Cat Swarm Optimization and an improved
    deep Long Short Term Memory network. Borsa Istanbul Review 24, 32-46.; P5-S, round 4, does not bear on E5 or PES;
    screen NOT SCREENED.
- *RQ4, RQ5.* `oaw4406030387` Dai, Z., Zhu, H., Chang, X., & Wen, F. (2025). Forecasting stock returns: The role of
    VIX-based upper and lower shadow. Financial Innovation 11, 19.; P5-J, round 2, bears on E5 or PES; screen FAIL.
- *RQ4.* `oaw4406184350` Rudhistiar, D., Wahyudi, M. H., Wahyani, W., & Yusri, T. A. S. (2024). Stock Price Prediction
    for Bank Syariah Indonesia Using Bidirectional Long Short-Term Memory (Bi-LSTM). International Journal of Computer
    Science and Information Technology 1(2), November 2024.; P5-S, round 3, does not bear on E5 or PES; screen NOT
    SCREENED.
- *RQ4.* `oaw4406334409` Cici Karaboğa, E. N., Şekeroğlu, G., Kızıloğlu, E., Karaboğa, K. and Acılar, A. M. (2024).
    Price prediction of dual-listed stocks with RF and LSTM algorithms: NYSE and BIST comparison. Mathematical Modelling
    and Numerical Simulation with Applications 4(5), 207-230.; P5-R, round 5, bears on E5 or PES; screen FAIL.
- *RQ4, RQ5.* `oaw4406342316` de Almeida, D., Fuertes, A.-M., & Hotta, L. K. (2025). Out-of-sample predictability of the
    equity risk premium. Mathematics 13(2), 257.; P5-J, round 2, bears on E5 or PES; screen FAIL.
- *RQ4, RQ5.* `oaw4406384499` Zeng, X., Liang, C., Yang, Q., Wang, F., & Cai, J. (2025). Enhancing stock index
    prediction: A hybrid LSTM-PSO model for improved forecasting accuracy. PLOS ONE 20(1), e0310296.; P5-J, round 2, bears
    on E5 or PES; screen FAIL.
- *RQ4.* `oaw4406628021` Tu, T. D., & Nath, B. (2025). Predicting Stock Market Trends in Vietnam Using SVM, XGBoost, and
    LSTM Architectures. Journal on Information Technologies & Communications 2025(1).; P5-S, round 3, does not bear on E5
    or PES; screen NOT SCREENED.
- *RQ4.* `oaw4407223634` Yang, J., Li, P., Cui, Y., Han, X. and Zhou, M. (2025). Multi-Sensor Temporal Fusion
    Transformer for Stock Performance Prediction: An Adaptive Sharpe Ratio Approach. Sensors 25(3), 976.; P5-K, round 4,
    does not bear on E5 or PES; screen NOT SCREENED.
- *RQ4, RQ5.* `oaw4407287578` Pham, T. N., Bannigidadmath, D., & Powell, R. J. (2025). Industry return predictability
    using health policy uncertainty. Financial Innovation 11, 82.; P5-J, round 2, bears on E5 or PES; screen FAIL.
- *RQ4, RQ5.* `oaw4407667788` Zhu, C., Dawod, A. Y., Xi, Y., & Chen, G. (2025). A portfolio optimization model for
    return trend rate and risk trend rate based on machine learning. IAES International Journal of Artificial Intelligence
    14(2), 933-944.; P5-J, round 2, bears on E5 or PES; screen FAIL.
- *RQ4.* `oaw4409002685` Shi, S., Li, F., & Li, W. (2025). A Hybrid Long Short-Term Memory-Graph Convolutional Network
    Model for Enhanced Stock Return Prediction: Integrating Temporal and Spatial Dependencies. Mathematics 13(7), 1142.;
    P5-S, round 3, does not bear on E5 or PES; screen NOT SCREENED.
- *RQ4.* `oaw4409270785` Ayyıldız, N. (2025). Piyasa Yönünün Derin Öğrenme ile Tahmini: E-7 Ülke Borsaları Üzerine Bir
    Uygulama [Predicting Market Direction With Deep Learning: An Application on E-7 Country Stock Markets]. Maliye Finans
    Yazıları 123, 92-111.; P5-R, round 5, bears on E5 or PES; screen FAIL.
- *RQ4.* `oaw4409612982` Sofyan, D. and Saepudin, D. (2024). Clustering-Based Stock Return Prediction using K-Medoids
    and Long Short-Term Memory (LSTM). Building of Informatics, Technology and Science 6(3), 1301-1312.; P5-K, round 3,
    bears on E5 or PES; screen FAIL.
- *RQ4.* `oaw4409779945` Batool, K. and Fatima, U. (2025). Multi-Modal Data Driven Algorithm for Efficient Trade Market
    Prediction. Research Square preprint rs-6509598 v1.; P5-R, round 5, bears on E5 or PES; screen NOT SCREENED.
- *RQ4.* `oaw4409891731` Jiang, Y. (2024). Forecasting Stock Prices with Machine Learning: A Practice in China A-Share
    Market. Journal of Big Data and Computing 2(3), 130-135.; P5-R, round 5, does not bear on E5 or PES; screen NOT
    SCREENED.
- *RQ4, RQ9.* `oaw4410468753` Saputra, I. A. A., Sidiq, M. R., Guritno, S. S. and Cahyono, H. D. (2024). Stock
    Prediction Performance Optimization: Enhancing Covariance Matrix with KNN. Jurnal Teknik Informatika (JUTIF) 5(6),
    1561-1567.; P5-R, round 5, does not bear on E5 or PES; screen NOT SCREENED.
- *RQ4.* `oaw4410885507` Sendi, A., Hoque, F. and Hoque, M. T. (2025). Decoding Stock Trends: A Comparative Study of
    GRU, LSTM, and Transformer Models in Tech Sector Prediction. Transactions on Engineering and Computing Sciences
    13(03), 46-60.; P5-A, round 2, does not bear on E5 or PES; screen NOT SCREENED.
- *RQ4.* `oaw4410940142` Rath, S., Das, N. R., & Pattanayak, B. K. (2025). Next-gen market predictor: Transformed moving
    average Fast-RNN hybrid with advanced CNNs. International Journal of Image, Graphics and Signal Processing, 17(3),
    104-122.; P5-J, round 1 (its stem: round 2), does not bear on E5 or PES; screen NOT SCREENED.
- *RQ4, RQ5.* `oaw4411841342` Yoon, K., & Kim, J. (2025). Stock return prediction using macroeconomic drivers: The case
    of the KOSPI index. Korean Journal of Financial Studies 54(3), 141-169.; P5-J, round 2, bears on E5 or PES; screen
    FAIL.
- *RQ4.* `oaw4411921479` Ibrahim, M. M., Islam Khan, A. U. and Kaplan, M. (2025). From headlines to stock trends:
    Natural language processing and explainable artificial intelligence approach to predicting Türkiye's financial pulse.
    Borsa Istanbul Review 25(6), 1152-1165.; P5-R, round 5, does not bear on E5 or PES; screen NOT SCREENED.
- *RQ4.* `oaw4412185259` Li, J. (2025). Convex-Analytic Mean-Variance Allocation with LightGBM Forecasts. Advances in
    Economics, Management and Political Sciences (Proceedings of ICEMGD 2025 Symposium).; P5-K, round 3, bears on E5 or
    PES; screen FAIL.
- *RQ4.* `oaw4412820232` Gani, M. I. A., & Setyaningsih, P. W. (2025). Comparison of LSTM and Transformer models in
    predicting NVIDIA stock closing prices and the application of rule-based trading strategies. Sistemasi: Jurnal Sistem
    Informasi 14(5).; P5-J, round 2, does not bear on E5 or PES; screen NOT SCREENED.
- *RQ4.* `oaw4412876924` Wang, M., Ma, T. and Cohen, S. B. (2025). Pre-training Time Series Models with Stock Data
    Customization. Proceedings of the 31st ACM SIGKDD Conference on Knowledge Discovery and Data Mining (KDD 2025).; P5-K,
    round 4, bears on E5 or PES; screen FAIL.
- *RQ4.* `oaw4413811231` Maradiya, D., Jindal, A. and Jos, C. (2025). Integrating price and textual data for next-day
    stock movement prediction: a study using StockNet dataset. Discover Data 3, 34.; P5-K, round 4, bears on E5 or PES;
    screen FAIL.
- *RQ4, RQ5.* `oaw4413825453` Faria, G., & Verona, F. (2024). Unlocking predictive potential: The frequency-domain
    approach to equity premium forecasting. Bank of Finland Research Discussion Papers 10/2024.; P5-J, round 2, bears on
    E5 or PES; screen FAIL.
- *RQ4.* `oaw4414360605` Song, L., Li, H., Chen, S., Gan, X., Shi, B., Ma, J., Pan, Y., Wang, X. and Shang, X. (2025).
    Multi-Scale Temporal Neural Network for Stock Trend Prediction Enhanced by Temporal Hyperedge Learning. Proceedings of
    the Thirty-Fourth International Joint Conference on Artificial Intelligence (IJCAI-25).; P5-K, round 4, bears on E5 or
    PES; screen FAIL.
- *RQ4.* `oaw4414535161` Bursa, N. (2026). Stock market telepathy: Graph neural networks predicting the secret
    conversations between MINT and G7 countries. Communications in Statistics: Case Studies, Data Analysis and
    Applications 12(3), 415-435 (arXiv 2506.01945).; P5-R, round 5, does not bear on E5 or PES; screen NOT SCREENED.
- *RQ4, RQ5.* `oaw4414809832` Ožbot, M., Škrjanc, I., & Štruc, V. (2025). A neuro-fuzzy system for interpretable
    long-term stock market forecasting. arXiv 2510.00960.; P5-J, round 2, bears on E5 or PES; screen FAIL.
- *RQ4.* `oaw4415221793` Xu, S., Cheng, Q. and Lee, C.-G. (2026). A Causal Perspective of Stock Prediction Models. IEEE
    Transactions on Knowledge and Data Engineering, doi:10.1109/TKDE.2025.3621851.; P5-K, round 4, bears on E5 or PES;
    screen FAIL.
- *RQ4.* `oaw4415240560` Luan, Y. (2025). Deep Learning for Short-Term Equity Trend Forecasting: A Behavior-Driven
    Multi-Factor Approach. arXiv:2508.14656.; P5-K, round 3, bears on E5 or PES; screen FAIL.
- *RQ4.* `oaw4415916631` Fang, Y. (2025). Can the Multi-dimensional Random Forest Lacking Macroscopic Technical Features
    Improve the Accuracy of Stock Prediction in Index Model? Advances in Economics, Management and Political Sciences
    (Proceedings of ICFTBA 2025 Symposium).; P5-K, round 4, does not bear on E5 or PES; screen NOT SCREENED.
- *RQ4.* `oaw4416078683` Kwiatkowski, J. and Chudziak, J. A. (2025). On Evaluating Loss Functions for Stock Ranking: An
    Empirical Analysis with Transformer Model. Proceedings of the 34th ACM International Conference on Information and
    Knowledge Management (CIKM 2025), 4910-4914; arXiv 2510.14156.; P5-K, round 4, bears on E5 or PES; screen PASS.
- *RQ4, RQ5.* `oaw4416232539` Lee, J., & Jeon, H. (2025). Return prediction for mean-variance portfolio selection: How
    decision-focused learning shapes forecasting models. arXiv 2409.09684v4.; P5-J, round 2, bears on E5 or PES; screen
    FAIL.
- *RQ4.* `oaw4416346062` Lwele, E., Emmanuel, S. and Sitali, S. G. (2025). Risk-Aware Deep Reinforcement Learning for
    Dynamic Portfolio Optimization. arXiv 2511.11481.; P5-R, round 5, bears on E5 or PES; screen NOT SCREENED.
- *RQ4.* `oaw4416688330` Gunapriya, B., Thirumalraj, M. A., Manjunatha, B., Gopikha, S. and Balku, R. (2025). Chinese
    and Iran Stock Market Analysis Using DPO-Based Gated-Recurrent with Long-Short Term Memory. FMDB Transactions on
    Sustainable Computing Systems 3(3).; P5-K, round 4, bears on E5 or PES; screen FAIL.
- *RQ4, RQ9.* `oaw4416999305` AlRashedy, A. S., & Mathkour, H. I. (2025). Label-Driven Optimization of Trading Models
    Across Indices and Stocks: Maximizing Percentage Profitability. Mathematics 13(23), 3889.; P5-S, round 4 (its stem:
    round 2), bears on E5 or PES; screen FAIL.
- *RQ4.* `oaw4417024874` Li, Z., Lyu, J., Wang, Z. and Yang, L. (2025). Forecasting Stock Prices with Deep Learning
    Models: A Comparison of Long-Short Term Memory (LSTM), Gated Recurrent Unit (GRU), Attention Mechanism, and
    Transformer Model. Journal of Trends in Financial and Economics, doi:10.61784/jtfe3063.; P5-K, round 4, does not bear
    on E5 or PES; screen NOT SCREENED.
- *RQ4.* `oaw4417107293` Lynch, S. T., Derakhshan, P. and Lynch, S. (2025). A Novel Hybrid Temporal Fusion Transformer
    Graph Neural Network Model for Stock Market Prediction. AppliedMath 5(4), 176.; P5-K, round 4, bears on E5 or PES;
    screen FAIL.
- *RQ4.* `oaw4417115566` Çalık, Ş. S., Akyüz, A., Kilimci, Z. H., & Çolak, K. (2025). Explainable-AI powered stock price
    prediction using time series transformers: A case study on BIST100. arXiv 2506.06345.; P5-J, round 2, does not bear on
    E5 or PES; screen NOT SCREENED.
- *RQ4.* `oaw4417183366` Guo, J. (2025). Integration of Wavelet Transform Convolution and Channel Attention with LSTM
    for Stock Price Prediction based Portfolio Allocation. arXiv 2507.01973.; P5-R, round 5, bears on E5 or PES; screen
    FAIL.
- *RQ4.* `oaw4417194932` Jin, F., Song, X. and Zhong, J. (2025). Stock Market Prediction Using Machine Learning: A
    Multi-Model Ensemble. Advances in Economics, Management and Political Sciences (Proceedings of the 4th International
    Conference on Financial Technology and Business Analysis).; P5-K, round 4, bears on E5 or PES; screen NOT SCREENED.
- *RQ4, RQ5.* `oaw4417332268` Indra, Supian, S., Sukono, Riaman, Saputra, M. P. A., Azahra, A. S., & Pirdaus, D. I.
    (2025). Stock return prediction on the LQ45 market index in the Indonesia Stock Exchange using a machine learning
    algorithm based on technical indicators. Journal of Risk and Financial Management, 18(12), 714.; P5-J, round 2, bears
    on E5 or PES; screen FAIL.
- *RQ4.* `oaw7103882313` Li, S., & Sherwood, B. (2025). Quantile predictions for equity premium using penalized quantile
    regression with consistent variable selection across multiple quantiles. arXiv 2505.16019v1.; P5-J, round 2, bears on
    E5 or PES; screen FAIL.
- *RQ4.* `oaw7108226166` AlBalla, M., Alawajy, A., Alsalamah, S. and Almuallem, Z. (2025). Informative Inputs Over
    Complex Features: Long Short-Term Memory Forecasting in the Saudi Stock Market. International Journal of Advanced
    Computer Science and Applications 16(11).; P5-K, round 3, bears on E5 or PES; screen FAIL.
- *RQ4, RQ8.* `oaw7109570914` Weinberg, A. I. (2025). Hybrid Quantum-Classical Ensemble Learning for S&P 500 Directional
    Prediction. arXiv:2512.15738.; P5-J, round 2, bears on E5 or PES; screen FAIL.
- *RQ4.* `oaw7113755027` Hidaka, T., Saito, Y., & Sakamoto, J. (2023). Historical relationships and international market
    return predictability: The role of the UK in the former British colonies, protectorates and mandates. Discussion Paper
    21-08-Rev., Graduate School of Economics, Osaka University.; P5-J, round 2, bears on E5 or PES; screen MIXED: u1 PASS;
    u2 FAIL (S1 or S2 not PASS).
- *RQ4.* `oaw7116350876` Alalmai, S. F. (2025). Prediction of TASI returns using sentiment analysis and hybrid modeling
    methods: ARIMAX, random forest, and XGBoost. International Journal of Advanced and Applied Sciences 12(12), 266-279.;
    P5-K, round 4, bears on E5 or PES; screen FAIL.
- *RQ4.* `oaw7117363889` Zhang, Y. (2025). Forecasting The Closing Prices of Google and Microsoft with ARIMA Model.
    Highlights in Business, Economics and Management 65, 200-206.; P5-S, round 3, bears on E5 or PES; screen FAIL.
- *RQ4.* `oaw7117466052` Kaczmarek, K. and Rutkowska, A. (2025). Application of tree ensemble methods to the two-asset
    portfolio selection problem – a case study. Przegląd Statystyczny (Statistical Review) 72(2), 54-83.; P5-R, round 5,
    bears on E5 or PES; screen FAIL.
- *RQ4.* `oaw7124140191` Zou, Z., Zhou, X.-X., Liu, S.-J., & Hsu, C.-Y. (2026). FT-iTransformer: A stock price
    prediction model based on time-frequency domain collaborative analysis. Technologies, 14(1), 61.; P5-J, round 2, does
    not bear on E5 or PES; screen NOT SCREENED.
- *RQ4.* `oaw7124443300` Cohen, G., Aiche, A. and Eichel, R. (2026). Entropy-Augmented Forecasting and Portfolio
    Construction at the Industry-Group Level: A Causal Machine-Learning Approach Using Gradient-Boosted Decision Trees.
    Entropy 28(1), 108.; P5-K, round 4, bears on E5 or PES; screen FAIL.
- *RQ4.* `oaw7124967256` Luckianto, M. and Gunawan, A. A. S. (2026). MARAG-Fin: An Intelligent Multi-agent RAG-LLM
    Architecture Integrating Financial News Sentiment and Time Series Data for Data-driven Trading Decision-making.
    International Journal of Intelligent Engineering and Systems 19(2), 738-753.; P5-R, round 5, bears on E5 or PES;
    screen FAIL.
- *RQ4.* `oaw7125927312` Hargreaves, C. A. and Fan, Z. (2026). Denoising Stock Price Time Series with Singular Spectrum
    Analysis for Enhanced Deep Learning Forecasting. Analytics 5(1), 9.; P5-R, round 5, bears on E5 or PES; screen FAIL.
- *RQ4.* `oaw7126091356` Bukhori, H. A., Aruchunan, E., Anam, S., Bukhori, S. and Maulana, A. (2026). Heterogeneous
    Graph Neural Networks for Stock Price Prediction: Modeling Temporal and Cross-Stock Dependencies. BAREKENG: Journal of
    Mathematics and Its Applications 20(2), 981-1000.; P5-K, round 4, bears on E5 or PES; screen FAIL.
- *RQ4.* `oaw7126245038` Yang, X. (2026). Theoretical Framework and Empirical Analysis of Stock Price and Trend
    Prediction Using LSTM Models. Academic Journal of Science and Technology 19(2), 126-135.; P5-S, round 4, bears on E5
    or PES; screen PASS.
- *RQ4.* `oaw7126252234` Özden, C. (2026). The asymmetric impact of investor sentiment on stock returns: A sectoral deep
    learning analysis on BIST 30 index. Niğde Ömer Halisdemir Üniversitesi Mühendislik Bilimleri Dergisi 16, 1839166.;
    P5-R, round 5, bears on E5 or PES; screen FAIL.
- *RQ4.* `oaw7128518322` Saidd, N. A. (2026). Do Technical Indicators Improve Deep Learning Forecasts? An Empirical
    Ablation Study Across Asset Classes. Preprints.org, doi 10.20944/preprints202602.0692.v1 (also SSRN 7686780).; P5-J,
    round 1, bears on E5 or PES; screen FAIL.
- *RQ4.* `oaw7128921727` Ben Jbara, A., Rabah Gana, M. and Dakhlaoui, M. (2026). Exploring Market Efficiency with GRU-D
    Neural Networks: Evidence from Global Stock Markets. International Journal of Financial Studies 14(2), 46.; P5-K,
    round 3, does not bear on E5 or PES; screen NOT SCREENED.
- *RQ4, RQ5.* `oaw7131367252` Wang, Y. (2026). Stock return prediction with financial and textual sentiment factors:
    Evidence from the Chinese A-share market. In H. Chen et al. (Eds.), Proceedings of the 5th International Conference on
    Economic Development and Business Culture (ICEDBC 2025), Advances in Economics, Business and Management Research 376.
    Atlantis Press.; P5-J, round 1 (its stem: round 2), bears on E5 or PES; screen FAIL.
- *RQ4.* `oaw7135068890` Ozdemir, M. (2026). Performance Comparison of Deep and Shallow Artificial Neural Networks for
    the S&P 500 Index. Turkish Journal of Forecasting 10(1), 8-19.; P5-R, round 5, bears on E5 or PES; screen NOT
    SCREENED.
- *RQ4.* `oaw7140080376` Liao, P.-J., Lee, H.-S., Cheng, Y.-F., Chen, L.-W., Lee, H.-y. and Wang, H.-M. (2026).
    Generalized Stock Price Prediction for Multiple Stocks Combined with News Fusion. arXiv:2603.19286.; P5-K, round 4,
    bears on E5 or PES; screen FAIL.
- *RQ4.* `oaw7140224406` Wei, Y. (2026). Explainable Machine Learning for Stock Return Prediction-Taking Apple Data as
    an Example. Advances in Economics, Management and Political Sciences (Proceedings of the 4th International Conference
    on Management Research and Economic Development).; P5-K, round 4, bears on E5 or PES; screen FAIL.
- *RQ4.* `oaw7143280918` Wang, J., Fan, L., Li, B. and Zhang, L. (2026). A Dynamic Factor Gating Architecture with
    Market Regime Awareness for Stock Return Forecasting. Preprints.org, 202603.2262, v1.; P5-A, round 3, does not bear on
    E5 or PES; screen NOT SCREENED.
- *RQ4.* `oaw7144361936` Lee, H., & Chun, S. (2026). Do technical indicators enhance the predictability of the equity
    market risk premium? Evidence from Korea. International Journal of Financial Studies, 14(4), 78.; P5-J, round 2, bears
    on E5 or PES; screen FAIL.
- *RQ4.* `oaw7147017119` Akand, A. F. M. R. H., Shahidullah, M., Hossain, A., Islam, M. A., Hassan, A., Islam, A.,
    Ferdousmou, J., Rob, M. A., & Hasan, R. (2026). Predictive Analytics for Stock Market Trends Using Ensemble Machine
    Learning Models. In Proceedings of INCOSEF 2025, Advances in Economics, Business and Management Research 380.; P5-J,
    round 1, bears on E5 or PES; screen PASS.
- *RQ4.* `oaw7150720250` Mudasar, A. Q., Bukhari, F., Talib, R., Khurshid, I., Jamil, M. A. and Naqvi, K. (2025).
    Predicting Stock Exchange Closing Prices using Machine Learning Techniques. Journal of Statistics, Computing and
    Interdisciplinary Research 7(1), 1-25.; P5-K, round 4, does not bear on E5 or PES; screen NOT SCREENED.
- *RQ4.* `oaw7153289834` Babiak, M., Baruník, J., & Kurka, J. (2026). Skewness Dispersion and Stock Market Returns.
    arXiv:2604.07870.; P5-J, round 2, bears on E5 or PES; screen PASS.
- *RQ4.* `oaw7160279148` Saha, B., Nath, S., Roy, D., Dey, A., Saha, A., Habib, D. and Ghosh, A. (2026). Building a
    Robust Stock Price Prediction Using LSTM and VECM. KSII Transactions on Internet and Information Systems 20(4).; P5-K,
    round 4, does not bear on E5 or PES; screen NOT SCREENED.
- *RQ4, RQ5.* `oaw7160552681` Wang, H., Xie, D., Duan, Y., Xiong, W., & Chen, D. (2026). Optimizing stock market
    prediction and stock trading strategies with deep learning models enhanced by nonlinear feature identification and
    robust prediction evaluation. Financial Innovation, 12, 117.; P5-J, round 2, bears on E5 or PES; screen FAIL.
- *RQ4.* `oaw7161231560` Huh, J., Jeon, J., & Jeong, S. (2026). Equity premium forecasting with reliability-screened
    forward-looking signals. PLoS One, 21(5), e0341578.; P5-J, round 2, bears on E5 or PES; screen FAIL.
- *RQ4, RQ8.* `oaw7162131910` Das, S. R., Goyal, T., & Yadav, M. (2026). Multivariate Financial Forecasting using the
    Chronos Time Series Foundation Models. arXiv:2605.21504.; P5-J, round 2, bears on E5 or PES; screen FAIL.
- *RQ4.* `oaw7162328295` Patel, M., Panchal, S. S., Soni, N. and Panchal, S. R. (2026). Multi-Lag Smoothing Techniques
    for Stock Market Time-Series Forecasting and Performance Evaluation. International Research Journal of
    Multidisciplinary Technovation, doi:10.54392/irjmt26318.; P5-K, round 3, bears on E5 or PES; screen FAIL.
- *RQ4.* `oaw7162506921` Yu, T. (2026). Evaluation of Deep Learning and Traditional Models for Index-Level and
    Stock-Level Financial Forecasting. Empirical Studies in Economics and Finance 1(1).; P5-J, round 2, bears on E5 or
    PES; screen FAIL.
- *RQ4.* `oaw7162632831` Bielinskyi, A., Soloviev, V., Matviychuk, A. and Bezkorovainyi, V. (2026). Stock Market
    Movement Forecasting Using Machine Learning and Complex Network Measures. Artificial Intelligence and Applications,
    doi:10.47852/bonviewAIA62027537.; P5-K, round 4, bears on E5 or PES; screen PASS.
- *RQ4.* `oaw7164407409` Karaoglu, A. M. and Gowda, S. N. (2026). Can News Predict the Market? Limits of Zero-Shot
    Financial NLP and the Role of Explainable AI. arXiv:2606.12210.; P5-K, round 4, bears on E5 or PES; screen FAIL.
- *RQ4.* `oaw7164814215` Tian, C., Tansuchat, R., & Sriboonchitta, S. (2026). Regime-Aware Stock Index Forecasting Under
    Latent Market States: A Hybrid Statistical Learning Framework with Cross-Market Validation. Forecasting 8(3), 50.;
    P5-J, round 2, bears on E5 or PES; screen PASS.
- *RQ4.* `oaw7164857223` An, N. T. K. (2026). Modeling and forecasting excess market returns using a two-factor CIR
    model. International Journal of Analysis and Applications, 24, 180.; P5-J, round 2, bears on E5 or PES; screen FAIL.
- *RQ4, RQ9.* `oaw7164999578` Fonseca, X. (2026). Point-in-Time Backtesting of Momentum-Trend Equity Strategies: A
    Formal Bias Taxonomy, ATR Trailing Stop Analysis, and Investor-Experience Metrics. Mathematics 14(12), 2182.; P5-A,
    round 2, does not bear on E5 or PES; screen FAIL.
- *RQ4.* `oaw7165120537` Zheng, H., Zeng, X., Hu, G., & Zhang, T. (2026). A hybrid model for stock index forecasting
    integrating adaptive frequency-domain decomposition and enhanced Transformer encoder. Mathematics, 14(12), 2202.;
    P5-J, round 2, bears on E5 or PES; screen FAIL.
- *RQ4.* `oaw7166108232` Vinay, A., Jaswanth, G., Likhith, N., Shankar, A. and Bhaskar, M. G. (2026). StockSense: A
    Real-Time Stock Market Sentiment Analysis. Iconic Research and Engineering Journals 9(12).; P5-K, round 4, bears on E5
    or PES; screen FAIL.
- *RQ4.* `oaw7167339126` Wafi, A. S., El-Halaby, S., & Albitar, K. (2026). Stock return forecasting under climate policy
    uncertainty: A regime-dependent model comparison. Finance Research Letters 108, 110456.; P5-J, round 2, bears on E5 or
    PES; screen FAIL.
- *RQ4.* `oaw7167892079` Shiraya, K., Yamakami, T., & Yamazaki, A. (2026). Estimating the stochastic discount factor
    from option prices and predicting the equity premium. arXiv 2607.08500v3.; P5-J, round 2, bears on E5 or PES; screen
    PASS.
- *RQ4.* `oaw7169714868` Xu, Y., & Song, A. (2026). Predicting Chinese stock market returns: Rich information from
    business confidence index. Mathematics, 14(14), 2622.; P5-J, round 2, bears on E5 or PES; screen FAIL.
- *RQ4.* `oaw7169887739` Peng, B. (2026). Bayesian-Optimized LSTM with Sentiment-Augmented Technical Indicators for
    Stock Return Prediction: Evidence from CSI 300. Advances in Economics, Management and Political Sciences (Proceedings
    of the 4th International Conference on Management Research and Economic Development).; P5-K, round 4, bears on E5 or
    PES; screen FAIL.
- *RQ4.* `oaw7172199641` Santosa, H., Kusrini and Martínez-Béjar, R. (2026). Comparative Evaluation of FinBERT and
    IndoBERT for LSTM-Based Stock Price Prediction in Indonesia. Jurnal Masyarakat Informatika 17(2).; P5-K, round 4, does
    not bear on E5 or PES; screen NOT SCREENED.
- *RQ4, RQ5.* `oaw7172445871` Wang, Z. (2026). Do technical indicators generate tradable value? Evidence from market
    states, price-path images, and transaction costs. Advances in Economics, Management and Political Sciences
    (Proceedings of ICFTBA 2026 Symposium).; P5-J, round 2, bears on E5 or PES; screen PASS.
- *RQ4, RQ9.* `oaw7197554664` Moskalenko, V., Santalova, A., Fonta, N. and Nikulina, E. (2022). The value of shares
    prediction in an unstable economy using neural networks. COLINS-2022: 6th International Conference on Computational
    Linguistics and Intelligent Systems, CEUR Workshop Proceedings 3171, paper 89.; P5-R, round 5, does not bear on E5 or
    PES; screen NOT SCREENED.
- *RQ4.* `oaw7202206167` Yang, C.-W. (2026). Does News Tone from Large Language Models (LLMs) Predict Stock Returns?
    Evidence from Korea. Korean Journal of Financial Studies 55(4), 299-336.; P5-K, round 3, bears on E5 or PES; screen
    FAIL.
- *RQ4.* `oaw7204606549` Chen, A. (2026). A Statistical-Finance Benchmark for Same-Day Directional Stock Prediction:
    Walk-Forward Evidence from SPY. arXiv:2608.26106.; P5-K, round 4, bears on E5 or PES; screen FAIL.
- *RQ4, RQ5.* `oaw7209521927` Etcil, M., Kolukisa, B., & Bakir-Gungor, B. (2026). An explainable machine learning
    approach using fundamental ratios for stock return prediction and portfolio rebalancing. Kahramanmaras Sutcu Imam
    University Journal of Engineering Sciences, 29(3).; P5-J, round 2, bears on E5 or PES; screen FAIL.
- *RQ4, RQ5.* `oaw7213246523` Vancsura, L., & Tatay, T. (2026). Forecast-integrated trading algorithms with adaptive
    risk management: Multi-asset empirical evaluation. FinTech, 5(3), 82.; P5-J, round 1 (its stem: round 2), bears on E5
    or PES; screen FAIL.
- *RQ4.* `oaw7213251478` Zhao, Y. (2026). Integrating FinBERT based news sentiment and technical indicators for LSTM
    stock price forecasting. Journal of Applied Economics and Policy Studies 19(10).; P5-K, round 4, bears on E5 or PES;
    screen FAIL.
- *RQ4.* `oaw7213287274` Vuković, D., Gushchin, S., Lodiagin, B., & Poleshkin, G. (2026). Forecasting accuracy to
    portfolio value: Model risk and regime dependence in an emerging equity market. Research Square preprint
    rs-11010674/v1.; P5-J, round 2, bears on E5 or PES; screen FAIL.
- *RQ4.* `oaw7214586772` Phan, P. L., Phan, T. K., Nguyen, V. T. and Tran, T. H. (2026). A Dynamic Dual-Graph GCN-GRU
    Framework for Stock Movement Prediction. International Journal of Information Technology and Computer Science 18(5),
    190-216.; P5-K, round 4, bears on E5 or PES; screen FAIL.
- *RQ4.* `oaw7215091786` Almusned, A., Hassan, M. M., Al-Qurishi, M. and Alkhamees, B. (2026). Predicting
    Next-Trading-Session Stock Movements from Arabic Corporate Announcements: A Hybrid Transformer-Boosted Ensemble.
    International Journal of Advanced Computer Science and Applications 17(9).; P5-K, round 4, bears on E5 or PES; screen
    NOT SCREENED.
- *RQ4.* `oaw7220389750` Mehtarizadeh, H., Mansouri, N., Mohammad Hasani Zade, B. and Hosseini, M. M. (2026). An
    innovative approach to stock forecasting: combining LSTM, VMD, and artificial rabbit optimization. Future Business
    Journal 12, 313.; P5-A, round 2, does not bear on E5 or PES; screen NOT SCREENED.
- *RQ4.* `oaw7220649994` Muhidin, A., Nugroho, A. and Danny, M. (2026). Comparative analysis of ARIMA, RNN, LSTM, and
    GRU for multi-sector Indonesian stock price forecasting. Journal of Soft Computing Exploration 7(3).; P5-K, round 4,
    bears on E5 or PES; screen PASS.
- *RQ4.* `oaw7221199476` Fang, Z., Yang, Z. and Zhou, L. (2026). Opening-Price Shortcut in Stock Prediction: A
    Conditional Opening Prior-and-Evidence Framework. arXiv:2610.06948.; P5-K, round 4, bears on E5 or PES; screen NOT
    SCREENED.
- *RQ4, RQ5.* `oaw7221467319` Zhao, C. (2026). Predicting CSI 800 sector index returns in China: A multifactor
    statistical and regularized learning approach. Student Journal of Business and Economics, 1(3), 161-174.; P5-J, round
    2, bears on E5 or PES; screen FAIL.
- *RQ4.* `oaw7223175298` Sun, H. (2026). Short-Term Stock Price Direction Prediction Using Machine Learning Models. In
    Proceedings of FIMM 2026, Advances in Economics, Business and Management Research 408, 549-555.; P5-A, round 1, does
    not bear on E5 or PES; screen NOT SCREENED.
- *RQ4, RQ5.* `oaw7223180466` Zhang, Z. (2026). Comparing LSTM and Transformer architectures for daily close price
    prediction on Chinese A-share stocks. In L. C. Yoong (Ed.), Proceedings of the 2026 2nd International Conference on
    Financial Innovation and Marketing Management (FIMM 2026), Advances in Economics, Business and Management Research
    408. Atlantis Press.; P5-J, round 2, bears on E5 or PES; screen FAIL.
- *RQ4.* `oaw7223695257` Trung, L. B., Ngoc, D. K., Truong, L. V. and Anh, L. T. K. (2026). Time-Varying Stochastic
    Graph Learning for Probabilistic Financial Forecasting. International Journal of Analysis and Applications 24, 363.;
    P5-K, round 4, bears on E5 or PES; screen PASS.
- *RQ4, RQ5.* `oaw7225337358` Sikder, M. S. (2026). Regime dependent machine learning and the limits of algorithmic
    trading in the Dhaka Stock Exchange. Research Square preprint rs-11137245/v1.; P5-J, round 2, bears on E5 or PES;
    screen FAIL.
- *RQ4.* `oaw7225435293` Ang-ing, A., Thumronglaohapan, S., Minsan, P., & Minsan, W. (2026). Application of Time Series
    Forecasting Techniques for Multi-step Forecasting of Stock Closing Prices in the S&P 500 Index. Academic Journal of
    Science and Applied Science 2569(2), e5037.; P5-S, round 3, does not bear on E5 or PES; screen NOT SCREENED.
- *RQ4.* `oaw7225615170` Sadorsky, P. (2026). Investing in AI Stocks: Machine-Learning Forecasts, Portfolio Strategies,
    and Stress Tests. Journal of Risk and Financial Management 19(11), 904.; P5-K, round 3, bears on E5 or PES; screen
    FAIL.
- *RQ4.* `oaw7239565207` Di, Z., Chen, J., Yang, Y., Ding, L. and Xiang, Y. (2024). LLM-Driven Knowledge Enhancement for
    Securities Index Prediction. CEUR Workshop Proceedings, Vol-3818, paper 6.; P5-K, round 4, bears on E5 or PES; screen
    FAIL.
- *RQ4.* `oaw7241577656` Yıldız, U. E. and Kaya, T. (2026). Does Macro News Outweigh Firm News? LLM-Enriched Evidence on
    Weekly Return Predictability from Borsa İstanbul. International Journal of Financial Studies 14(12), 331.; P5-K, round
    4, bears on E5 or PES; screen FAIL.
- *RQ4, RQ5.* `oaw7241987575` Liu, C. (2026). Forecasting Semiconductor Equity Returns and Volatility Across Market
    States and AI Related Periods. Proceedings of ICFTBA 2026 Symposium, Advances in Economics, Management and Political
    Sciences.; P5-J, round 2, bears on E5 or PES; screen PASS.
- *RQ4.* `oaw7242007994` Liu, Q., Rao, H. and Dong, X. (2026). A New Chinese A-Share Market Benchmark for Data-Driven
    Investment Management: MASTER-EXT25 and the CoSTER Stock-Ranking Model. Computation 14(12), 309.; P5-K, round 4, bears
    on E5 or PES; screen PASS.
- *RQ4, RQ5.* `oaw7242169459` Liu, Q., & Wang, Y. (2026). Quantitative stock selection based on ST-HGAT. Quantitative
    Finance and Economics, 10(4), 801-847.; P5-J, round 1 (its stem: round 2), bears on E5 or PES; screen PASS.
- *RQ4.* `oaw7250137013` P., S., De, S. and Datta, R. (2026). Comparative Study and Hybrid ARIMA-LSTM Framework for
    Stock Price Forecasting with Interactive Visualization. International Journal of Information Engineering and
    Electronic Business 18(6), 164-175.; P5-R, round 5, bears on E5 or PES; screen NOT SCREENED.
- *RQ5.* `oaw7162025944` Xiong, Z. (2026). Continuous timing signals for growth-defensive style allocation: Factor
    attribution, risk matching, out-of-sample evidence, and a bond/credit incremental extension. arXiv 2605.20636v2.;
    P5-J, round 2, bears on E5 or PES; screen FAIL.
- *RQ8.* `oaw4410636586` Li, X., Zeng, Y., Xing, X., Xu, J. and Xu, X. (2025). HedgeAgents: A Balanced-aware Multi-agent
    Financial Trading System. Companion Proceedings of the ACM Web Conference 2025 (arXiv 2502.13165).; P5-R, round 5,
    bears on E5 or PES; screen FAIL.
- *RQ8, RQ4.* `oaw4417009334` Wang, H., Xiao, W., Han, S. and Huang, H. (2025). StockMem: An Event-Reflection Memory
    Framework for Stock Forecasting. arXiv 2512.02720.; P5-R, round 5, bears on E5 or PES; screen FAIL.
- *RQ8, RQ4.* `oaw7092301035` Deng, Z., Yan, W., Yu, C. and Wang, J. (2025). AlphaQuanter: An End-to-End Tool-Augmented
    Agentic Reinforcement Learning Framework for Stock Trading. arXiv 2510.14264.; P5-R, round 5, bears on E5 or PES;
    screen FAIL.
- *RQ8.* `oaw7140339128` Chen, L., Li, S., Yan, J., Liu, S., Cheng, X., Zhang, H., Deng, J., Li, X., Li, J., Zhu, W.,
    Zhu, Y., Yuan, L., Xie, Q., Tang, N., Liu, Y. V. and Yang, Q. (2026). Benchmarking LLM-Based Investment Advisor Agents
    for Asset Allocation in the Chinese ETF Market: Overview of NLPCC 2026 Shared Task 4. arXiv 2603.22305.; P5-R, round
    5, bears on E5 or PES; screen PASS.
- *RQ8, RQ9.* `oaw7162682214` Yadav, K., Naik, K., Rane, A. and Shimpi, O. (2026). REGIQUANT: A Multi-Agent LLM and
    Reinforcement-Learning System for Regime-Aware Quantitative Trading. International Research Journal of Modernization
    in Engineering Technology and Science 8(5).; P5-R, round 5, bears on E5 or PES; screen FAIL.
- *RQ8, RQ4.* `oaw7163998496` Wu, Y., Zhang, B., Liu, Y., Fang, X., Luan, J., Zhang, M., Liu, J., Zeng, H., Yu, D., Liu,
    C., Du, H., Ni, Y. and Li, Y. (2026). GIFT: LLM-Guided State-Reward Interface for Financial Reinforcement Learning.
    arXiv 2606.08450.; P5-R, round 5, bears on E5 or PES; screen FAIL.
- *RQ8.* `oaw7168251472` Li, C., Ma, P., Duan, Q., Lin, Z. and Wu, P. (2026). NextFund: A Unified Performance Tracking
    Platform for Agentic Portfolio Management. arXiv 2607.11141.; P5-R, round 5, bears on E5 or PES; screen FAIL.
- *RQ8, RQ4, RQ9.* `oaw7223242562` Qian, H., Jiang, Z., Li, W., Xu, C., Lin, X., Peng, Y., Han, R., Zheng, Y., Yang, K.,
    Na, Q., Fu, Y. and Xiao, C. (2026). Quant-Arena: Benchmarking LLM Agents for Quantitative Trading Research. arXiv
    2610.30113.; P5-R, round 5, bears on E5 or PES; screen FAIL.
- *RQ8, RQ9.* `oaw7225148395` Liu, Z., Lai, S. K., Feng, X., Shang, H., Li, Y., Fang, Z., Liu, X. and Guo, S. (2026).
    AStockArena: Beyond Returns, Can We Entrust Real Capital to the Decisions of Financial Agents? arXiv 2611.00515.;
    P5-R, round 5, bears on E5 or PES; screen PASS.
- *RQ8, RQ9, RQ4.* `oaw7225174542` Liu, F., Li, M., You, J., Zheng, Y., Min, C., Zhang, Y., Chen, H. and Liu, Q. (2026).
    FinForesight: A Diagnostic Backtesting Benchmark for Deep Research Systems in Financial Forecasting. arXiv
    2611.01621.; P5-R, round 5, bears on E5 or PES; screen FAIL.
- *RQ8, RQ9.* `oaw7242287369` Hou, J., Song, Y. and Gao, K. (2026). Benchmarking LLM Trading Agents on Multimodal
    Financial Data. arXiv 2612.01126.; P5-R, round 5, bears on E5 or PES; screen FAIL.
- *RQ8, RQ9.* `oaw7248823791` Guo, Z., Gu, Y., Wang, C., Zha, L., Guo, Y. and Tan, F. (2026). TradeCraft: What Decision
    Processes Set Profitable Trading Agents Apart? arXiv 2612.09395.; P5-R, round 5, bears on E5 or PES; screen FAIL.
- *RQ9.* `oaw2115080396` Hjalmarsson, E. (2006). Should We Expect Significant Out-of-Sample Results when Predicting
    Stock Returns? International Finance Discussion Papers 855. Washington: Board of Governors of the Federal Reserve
    System.; P5-S, round 3, does not bear on E5 or PES; screen NOT SCREENED.
- *RQ9.* `oaw7111342420` Merchant, H. and Levy, B. (2025). A Fast and Effective Solution to the Problem of Look-ahead
    Bias in LLMs. arXiv 2512.06607.; P5-R, round 5, does not bear on E5 or PES; screen NOT SCREENED.
- *RQ9, RQ8.* `oaw7161806729` Zhang, Z. and Stadie, B. C. (2026). TEMPO: Temporal Enforcement via Mode-Separated Policy
    Optimization for Trustworthy LLM Backtesting. arXiv 2605.18843.; P5-R, round 5, bears on E5 or PES; screen PASS.
- *RQ9.* `oaw7163011273` Kotawala, A. (2026). NumLeak: Public Numeric Benchmarks as Latent Labels in Foundation Models.
    arXiv 2605.30393.; P5-R, round 5, does not bear on E5 or PES; screen NOT SCREENED.

---

## 3. Synthesis by research question

### RQ4 -- predictability of single-stock returns, by horizon

- **Daily, US large capitalization (class 0 at h 1 and 2).** On point-in-time S&P 500 constituents, long-short
  portfolios of the ten most and least likely outperformers earned 0.46% a day before costs (LSTM, 1992-2015) [fk2018:
  fk-c1] and above 0.45% (an ensemble) [kdh2017: kdh-c1]; the LSTM classified 54.3% of its top and flop selections
  correctly [fk2018: fk-acc-k10]. Both papers report the after-cost profit gone after 2010, not the forecasts' edge: every
  learner lost 14 to 25% a year after costs in 2010-2015 [kdh2017: kdh-ens-k10-net-2010], yet "all our models still
  produce positive mean returns prior to transaction costs" there [kdh2017: kdh-c4], and the LSTM "continues realizing
  higher accuracy scores in almost all years and is able to keep capital approximately constant, after transaction
  costs" [fk2018: fk-c2], so its return before costs stayed positive. A later intraday variant reports 0.64% a day
  before costs for its three-feature LSTM [gns2022: gns-c2], against 0.41% for the single-feature LSTM over its longer
  sample [gns2022: gns-c1].
  None of these statistics maps to an R2 under PR-2.3 (a hit rate on the extreme selections, not on all forecasts; a
  portfolio return), so none enters E5 or PES.
- **Daily, all US stocks (class 1 at h 1 and 2).** A generative model reports an average daily cross-sectional R2 of
  1.2% [stockgpt2024: stockgpt-fm-d] and 0.55% for 20-day forecasts [stockgpt2024: stockgpt-fm-20d]. These are means of
  per-date adjusted R2 (in effect of IC^2), which PR-2.3 excludes. The source passes RQ9's screen, S4 its one
  UNCLEAR: the line had graded its S3 UNCLEAR for not mentioning delisting returns, which gkx2020's fetched text does
  not mention either while grading S3 PASS on the same CRSP common-stock universe; graded alike (the result review),
  StockGPT's S3 is PASS, which changes no mapping. Its statistic ranks stocks against one another on each date, so it
  is cataloged under the cross-sectional kind as well as own-ticker.
- **Monthly (class 0 and 1 at h 21 and 42).** GKX's best model (NN3) has a monthly out-of-sample R2 of 0.40% on all
  stocks and 0.70% on the top 1,000 by market equity [gkx2020: gkx-nn3-all-m, gkx-nn3-top1000-m], against a forecast of
  ZERO; benchmarked against the historical mean "the out-of-sample monthly R2 of all methods rises by roughly three
  percentage points" [gkx2020: gkx-c1], because for individual stocks the historical mean is worse than zero [gkx2020:
  gkx-c2]. PR-2.3 maps only R2 against the historical mean, so GKX's effects are cataloged, not mapped (Part 7, item 1).
  What GKX report converts to a bound, not a value: where the historical mean is the worse benchmark, R2 against it
  exceeds R2 against zero by identity, while "roughly three percentage points" is approximate, full-sample and not given
  for the top 1,000 (taken at face value it puts NN3 near 3.4% a month). The gap is the noise of per-stock historical
  means, GKX's reason for benchmarking against zero; it depends on each history's length, so it would not carry over
  unchanged to the study's per-ticker train means.
- **Market-wide (class 2 at h 21 and 42, class 3 at h 10 and 63).** Restricted predictive regressions give small
  positive monthly R2 against the historical mean (Panel D's 15 predictors range from -0.988% to 1.549%, median 0.249%)
  [ct2008: ct-panelD-median-m, ct-c2]; Welch and Goyal's working paper finds that no popular predictor would have
  helped an investor beat the historical mean [wg2008: wg-c1]. Campbell and Thompson fail S2 (the publication lag of
  the accounting predictors is not stated in the fetched text), so their effect is cataloged, not eligible.
  Random-feature timing of the market reaches an out-of-sample R2 of 0.6% a month against a zero forecast on a
  volatility-standardized target, and an information ratio of 0.31 a year against the market, before costs [kmz2024:
  kmz-nl-r2-m, kmz-nl-ir-m]; neither maps under PR-2.3 as reported, and the source fails S5 (no costs stated).
- **What is expected to win** (the plan's RQ4): in this catalog, the edges reported at the daily single-stock horizon
  are before costs, concentrated in extreme selections, and decayed to zero or below after costs by 2010-2015 in the two
  class-0 papers, while staying positive before costs [kdh2017: kdh-c4]. The two papers share an author (Krauss), a
  design and a sample, so under PR-5.3 they are one author group's evidence, not a replication. Part 2 cataloged
  Becker and Leschinski (2018), whose daily sign forecasts on the 1996 DJIA stocks keep alphas significant after
  bid-ask costs over 2004-2017 [becker2018: bl-c1] (next bullet); Avramov, Cheng and Metzker (10.1287/mnsc.2022.4449),
  who report machine-learning profits concentrated in difficult-to-arbitrage stocks, could not be retrieved (Part 8).
  At the monthly horizon, non-linear models on many characteristics reach R2 of order 0.4 to 0.7% against zero, and
  penalized or reduced linear models less [gkx2020: gkx-c4 for unpenalized OLS at -3.46%]. Part 1's catalog held no
  class-0 or class-1 source with a mappable, screened statistic at any grid horizon; part 2's does (next bullet).
- **Part 2: single stocks, daily to monthly (classes 0 and 1).** Four sources report a statistic PR-2.3 maps and pass
  the screen read per claim (under the rulings of 2026-12-11T22:32:51Z, Becker and Leschinski's 1996 DJIA stocks and
  Mandal's two named stocks are individual stocks of any universe, class 2, under R4, and Becker and Leschinski's hit
  rates are not mapped, under R3: Part 5); graded per source, the reading now applied to every source, two pass (Mandal; Martin and
  Wagner), while Becker and Leschinski fail S1 (their trading claims use the classifier with the best test-period hit
  rate) and Wolff and Echterling fail S5 (economic claims before costs) (Part 5). On the 30 DJIA stocks of 1996, the logistic regression's out-of-sample daily sign hit rate (2004-2017) is
  51.99% against 50.86% for the always-up forecast on the same rows, the best of six classifiers (DM 2.14)
  [becker2018: bl-logit-hr-d]; the six classifiers' median is 50.97% [becker2018: bl-median6-hr-d]. On NVIDIA and
  JPMorgan (walk-forward, 2019-2020), the median of five fitted specifications' R2 against the historical mean,
  computed from the reported MSEs, is 0.36% (the AR(1)), the two gradient-boosting ones -1.6% and -1.8%, and no model's
  squared error differs significantly from the zero forecast's [mandal2026: mandal-r2hm-pooled-d, mandal-c1]. On the
  historical S&P 500 constituents, nine models' weekly accuracy in beating the cross-sectional median runs from 50.43%
  to 50.81%, median 50.61%, each significant [we2023: we-acc-median-w, we-c2]. For S&P 500 stocks over 1996-2014,
  option-implied expected returns, a formula with no fitted parameter, reach an out-of-sample R2 of 1.40% at 30 days
  and 4.97% at 91 days against each stock's own historical mean [mw2019: mw-r2-rx-1m, mw-r2-rx-3m] (found by
  snowballing round 2). Beside them, not mapped or not eligible: the blinded, pre-registered test of news-reading
  models finds no skill after the open (mean rank IC 0.010, t 0.82, after 0.054 on validation) and fails S2 on its
  models' release dates [dehkordi2026: dk-c2, dk-c3]; weekly reversal profits on NYSE and AMEX stocks, 1962-1986, are
  large and survive costs [lehmann1990: leh-c1, leh-c2], but a reversal-portfolio profit has no PR-2.3 form;
  image-based networks' gross long-short Sharpe ratios (up to 7.2 weekly, equal-weighted) fall to 4.0 net of 10 to 20
  bp, and their one R2, a McFadden R2 of 0.13% to 0.20%, has no PR-2.3 form [jkx2023: jkx-c1, jkx-c2, jkx-c5];
  statistical arbitrage on the 550 largest US stocks keeps its economic significance after costs, a portfolio Sharpe
  ratio not mapped [gpz2025: gpz-c2].
- **Part 2: indexes (the market-wide kind).** The out-of-sample R2 against the historical mean is small and its sign
  depends on the specification. Welch and Goyal's 15 monthly predictors have a median of -0.435%, 13 of 15 below the
  prevailing mean in Panel A [wg2008: wg-median15-m, wg-c2]. Combining forecasts reaches 1.79% a month (the best of
  31; their median 0.11%) [nrtz2014: nrtz-pcall-m, nrtz-median31-m] (own-ticker as well since R1 of
  2026-12-11T22:32:51Z, the index's technical indicators being among the predictors), the sum-of-the-parts method 1.23% (the median of
  16 variants) [fsc2011: fsc-sop-median16-m], short interest 1.94% a month and 6.54% a quarter (1990-2014) [rrz2016:
  rrz-sii-m, rrz-sii-q], partial least squares on book-to-market ratios 0.76% (the median of three 0.60%) [kp2013:
  kp-pls100-m, kp-median3-m], and a long short-term memory network 1.6% [babiak2026: babiak-lstm-r2q-m]. Graded per
  source, every one of these sources fails the screen, on S2 (the Goyal-Welch data's unstated accounting lags, graded
  as part 1 graded Campbell and Thompson) or on S5 (economic side claims before costs), so PR-2.2's market-wide classes
  hold no eligible index effect. Graded per claim and per specification, Welch and Goyal, Campbell and Thompson and
  Rapach, Ringgenberg and Zhou pass, and with Martin and Wagner the market-wide kind becomes determinable (Part 5;
  `tmp/reeval/l1/proposed_prereg_note.txt`, items (k) and (l)).

- **Part 3: the market-return studies kept and never sought, and the plan's update root (the market-wide kind).**
  Read under v1.1, two new index sources pass the screen and enter the market-wide pools, and a third did until part
  3's result review. Tail risk estimated from each month's cross-section of daily returns gives an out-of-sample R2
  against the historical mean of 0.3% at one month and 4.5% at one year, 1973-2010 [kj2014: kj-tail-r2-m,
  kj-tail-r2-y]; and the option-implied lower bound on the expected market return (SVIX), a forecast with no fitted
  parameter, 0.42% at one month to 4.86% at six, 1996-2012 [martin2017: m17-svix-r2-1m, m17-svix-r2-6m]. Their inputs
  are prices or option prices dated before each forecast, so S2 passes per specification. Managers' textual sentiment
  reaches 8.38% at one month over a short 2007-2014 window [jlmz2019: jlmz-sms-r2-m], but its tone is measured with the
  Loughran and McDonald (2011) word lists, a lexicon published after the evaluation began whose source corpus no fetched
  source dates; graded under P3-5 as part 3 graded Mandal's lexicon, S2 is UNCLEAR and the unit fails (the result
  review's C3-3; whether a lexicon is a pretrained model at all is listed for the Overtoad, Part 9). The studies built
  on accounting predictors fail S2 as the Goyal-Welch-data sources do:
  complete subset regressions reach 4.1% at one quarter for the best of 12 subset sizes, whose median is -0.81%
  [egt2013: egt-csr-k2-r2-q, egt-csr-median12-r2-q]; equity-premium-constrained forecasts have medians of 0.17% at one
  month and 0.68% at one quarter [ptv2014: ptv-constrained-median32-m, ptv-constrained-median30-q], and also fail S1 (prior
  hyperparameters set with full-sample information, as the source states). The aligned sentiment index (1.23% a month,
  1985-2010) fails S2 because its proxies are residualized on NBER recession dates fixed after the fact [hjtz2015:
  hjtz-spls-r2-m], and the implied cost of capital (1.22% a month, 1998-2011) fails S1 because its two-year average was
  chosen after an in-sample analysis covering the evaluation period [lns2013: lns-icc-r2-m]. Goyal, Welch and Zafirov's
  update, retrieved from the first author's own site, finds that since 2008 most of the original variables have
  deteriorated out of sample and that half of the recently published predictors that keep in-sample significance
  predict poorly [gwz2024: gwz-c1, gwz-c6]; their medians against the prevailing mean are -0.20% a month, 0.07% a
  quarter and 1.49% a year [gwz2024: gwz-median37-m, gwz-median5-q, gwz-median7-a], and the source fails S2 by its own
  statement that it typically assumes financial-statement and macroeconomic variables are available immediately
  [gwz2024: gwz-c4]. Round 2's completion and the follow-up found two more that pass and count: point-in-time Chronos
  Tiny states beat the expanding historical average by 3.45% of its squared error at one month, 2001-2024
  [chen2026lookahead: chen-chrtiny-r2hm-1m, chen-c4], the variant the source quotes among five (widened over k 5; the
  five's median is 0.29% [chen2026lookahead: chen-med5-r2hm-1m]), and a network on 14 technical indicators of the S&P
  500 with dropout, the best of four models, reaches 1.11% a month against the historical average, its out-of-sample
  dates not stated [oaw3003243649: lee-dnn-tech-dropout-m, lee-c1]. Others fail or do not map: monitoring the
  Goyal-Welch combination forecast with classifiers gives 0.57% a month from 1947 (S2 UNCLEAR, the Goyal-Welch
  accounting inputs) [yae2023r2hack: yae-rmm-r2hm-m, yae-c3]; deep networks reach 3.42% a month over 2011-2016 (S1, S2
  UNCLEAR) [zhou2023dnn: zhou-dnn42-r2hm-m]; a ChatGPT reading of Wall Street Journal news predicts the market, 1.17%
  a month, with a training cut-off (September 2021) inside the 2006-2022 evaluation, so S2 fails under ruling (i)
  [chen2025chatgpt: chen-nrg-r2hm-m, cz-c1]; one-month sign forecasts of eleven national indexes fail S1, their
  predictor sets chosen on the full sample [np2016: np-c1, np-c2]; and across 14 countries' monthly index returns the
  median of 92 out-of-sample R2 values against the historical mean is -0.16%, the earnings- and dividend-price ratios
  showing no consistent predictability (S2 UNCLEAR, as Campbell and Thompson) [hjalmarsson2010: hja-median92-r2hm-m,
  hja-c2]; oil prices predict US stock returns out of sample, 1.3% a month, but from a seasonally adjusted series (S2
  FAIL) [ng2015oil: ng-op-r2hm-m, ng-c1]. At the daily horizon one index source passes: gradient-boosted trees on the
  CSI 300's own volatility forecasts, filtered regime probabilities and lagged returns reach a next-day Pearson
  correlation of 0.0449, 2014-2023 (class 2 at h 1 and 2, market-wide and, since R1 of 2026-12-11T22:32:51Z,
  own-ticker), predictability the source finds weak and
  concentrated in low-volatility regimes [fang2026csihf: fang-xgb-ic-1d, fang-c1]. For sector ETFs, correcting the
  pooled test for cross-sector correlation turns a 22-day p of 0.0001 into 0.125 [wang2026sector: wsec-c1]; LASSO's R2
  against the historical mean, computed under P3-3 from the RMSEs Table 2 prints for it and for the historical mean on
  the same pooled rows, is -0.018% next-day and 1.82% at 22 days [wang2026sector: wang-lasso-r2zero-1d,
  wang-lasso-r2zero-22d], and both enter the market-wide pools and, since R1 of 2026-12-11T22:32:51Z, the own-ticker
  pools (class 2 at h 1, 2, 21 and 42; class 3 at h 3, 10 and 63;
  part 3 had left them unmapped as R2 values against zero: the result review's F3-1). A weekly S&P 500 study reports an
  out-of-sample R2 of
  about 0.77, far beyond any index effect cataloged, around its test period's own mean (unmapped, flagged as
  implausible) [chang2026weekly: chang-c1]. Since R1 of 2026-12-11T22:32:51Z the index effects above whose predictors
  include the index's own past enter own-ticker as well as market-wide (Part 5): [chen2026lookahead:
  chen-chrtiny-r2hm-1m, chen-med5-r2hm-1m], [oaw3003243649: lee-dnn-tech-dropout-m], [zhou2023dnn: zhou-dnn42-r2hm-m]
  and [chang2026weekly: chang-histgb-r2test-w], beside Fang and Ślepaczuk's and Wang's.
- **Part 3: single stocks and the cross-section (classes 0 to 2).** One new source adds an eligible class-1 value:
  Wong, Chan, Azizi and Xu's online early-stopping network, trained 1957-1974 and validated 1975-1986 once, reaches a
  mean monthly cross-sectional Pearson IC of 4.53% on all US stocks, 1987-2016, against 3.82% for their replication of
  Gu, Kelly and Xiu's network [oaw3015751288: wong-oes-ic-all-m, wong-c3, wong-c8]; its inputs are Gu, Kelly and Xiu's
  lagged characteristics, so S2 passes as part 2 graded those characteristics. Messmer and Audrino find large caps not
  predictable by Lasso-type or OLS estimators over 1992-2020, the zero forecast having the lowest squared error
  [oaw4310147724: messmer-c3]; their R2 values are against zero with no historical-mean comparison, so ruling (O1) does
  not apply and they stay unmapped [oaw4310147724: messmer-large-median8-m, messmer-all-median8-m]. The other class-0
  and class-1 additions, as part 3 coded them, fail their units (under R4 of 2026-12-11T22:32:51Z the first three,
  Lai's, Jalali et al.'s and Kharitonov and Algazinov's sets, are class 2: Part 5): on 420 large caps kept only if they survive the test period (S3), a two-layer
  perceptron's average monthly R2 against each stock's training mean is 4.45% [lai2025mlp: lai-mlp2-r2hm-m, lai-c3];
  on the seven largest US stocks, unrestricted models fail to beat the historical average and the best theme reaches
  0.76% (S3: a universe chosen on its later size) [jalali2026mag7: jalali-c1, jalali-c2]; news text on 43 large caps
  gives a next-session R2 of 0.12% against the training mean and no configuration above the majority-direction rule
  (S2: no reliable publication times) [kharitonov2026news: kh-r2hm-combined-d, kh-c3]; and a daily CRSP panel's
  median R2 against zero is -0.135% [oaw7225260409: song-crsp-median9-d]. Unmapped beside them: news-sentiment
  long-short Sharpe ratios of 4.29 equal-weighted before costs, 2004-2017 [kkx2019text: kkx-c2], a random-split panel
  with an unstated benchmark [oaw4399268403: wang-c2, wang-c3], an AAPL price forecast scored by level losses
  [markovic2026aapl: mk-c1], ASX 100 price forecasts scored by MAPE and a trading ROI with no significance test
  [hargreaves2026asx: hl-c2, hl-c3] and Korean stocks' R2 against zero [kang2025korea: kang-c2]; a CSI 300
  ensemble's daily rank IC of 0.060 maps, at class 2, but its unit fails (S1 UNCLEAR) [li2026dee: li-c2].
- **Part 3's result review: two of part 2's class-0 sources regraded as like sources are graded.** Becker and
  Leschinski's counted logistic regression takes the VIX return, a variance premium whose conditional variance comes
  from a HAR model, and the yield curve's third principal component; whether their day-t values were available at the
  3:55pm forecast time, and over which window the HAR model and the components were estimated, is not stated, so S2 is
  UNCLEAR, as Kharitonov and Algazinov's news without publication times is (C3-1). Mandal's two stocks, NVIDIA and
  JPMorgan Chase, are current large caps named without a selection rule and carried back to 2019-2020, so S3 is FAIL,
  as Park's ten and Marković and Dukić's one hand-named large caps are (C3-2). Both units fail: no class-0 value remains at
  h 1 and 2, and the own-ticker cells at h 2 and 3 are UNDETERMINED (Parts 5 and 6). Part 3's grades, under which both
  passed, are kept in the entries as superseded records.

### RQ9 -- decay, multiple testing and the screen

- Decay: 97 published cross-sectional predictors earn 26% less out of sample and 58% less after publication [mp2016:
  mp-c1]; the out-of-sample decline bounds data mining from above [mp2016: mp-c2]; decay grows with the in-sample return
  [mp2016: mp-c3]. The two class-0 daily papers, one author group, show the same pattern in time (Part 3, RQ4); an
  independent pre-registered blinded test, cataloged in part 2, shows a news signal's IC with the move after the open
  falling from 0.054 in validation to 0.010 on S&P 500 stocks [dehkordi2026: dk-c3, dk-c2] (it fails S2: below).
- Multiple testing: a new factor needs t above 3.0 [hlz2016: hlz-c1]; with NYSE breakpoints and value weights 64% of
  447 anomalies are insignificant at 5% and 85% at t of three [hxz2020: hxz-c1], and significant ones are smaller than
  first reported [hxz2020: hxz-c2]; combining in-sample-selected signals makes "highly significant" backtests from random
  signals [nm2015: nm-c1]. Counter-evidence: most factors replicate and work out of sample across 93 countries
  [jkp2023: jkp-c1].
- Costs: few anomalies with one-sided monthly turnover above 50% survive costs [nmv2016: nmv-c1] -- the daily
  strategies above turn over far more.
- Defects in ML stock-prediction papers: in 164 recent finance-LLM conference papers 26.8% acknowledge look-ahead bias
  and 1.2% survivorship bias [kong2026bias: kong-c1] (a tally of published studies: coded discovery only under ruling
  (m) by part 3, so this is what the review reports, not a primary result); the one LMU-on-equities paper selects its reported model "that
  performed best in multiple random initializations" [wang2024lmu: screen S1], which with its 9:1 train-test split and no
  validation split can only be the test set (its S3 and S4 are UNCLEAR as well).
- The screen's outcome for part 1's sources (`catalogue.json`, `screen_result`, graded per source since part 2's result
  review): PASS for kdh2017 and stockgpt2024 (S4 UNCLEAR only; its S3 graded as gkx2020's identical CRSP universe is);
  FAIL for gkx2020 (S5: its Sharpe ratios are before costs; it passed when the line graded its counted R2 claims only),
  ct2008 (S2 not PASS; S5, utility gains before costs), fk2018 (S1 UNCLEAR: its dropout was set "In initial
  experiments" on data it does not name; S4 FAIL: values tried and dropped uncounted), gns2022 (S1 and S3 UNCLEAR; S4
  FAIL: "several LSTM architectures" tested, uncounted; its S5 is PASS, its Table 3 reporting returns after costs),
  wang2024lmu (S1), kmz2024 (S5: its Sharpe and information ratios carry no costs), csv2023 and audrino2024 (S3:
  survivor universes). Part 1 left wg2008 and the volatility sources corsi2009, hl2005, hl2005_abstract and brini2026
  NOT SCREENED; part 2 screened them (wg2008 FAIL on S2; hl2005 PASS; corsi2009 PASS as part 2 graded it, FAIL per
  source on S1, its ARFIMA comparator being estimated on the whole sample; hl2005_abstract and brini2026 FAIL) and every
  source it added (Part 2). patton2011 is theory.
- **Part 2: counter-evidence, decay and defects.** Across 156 replicated predictors, publication-bias-adjusted returns
  are only 12% below in-sample returns [chenzimm2020: chenzimm-c1], with a t hurdle of 1.8 [chenzimm2020:
  chenzimm-c2], while post-publication returns fall by about half [chenzimm2020: chenzimm-c4]: the decline exceeds
  the bias adjustment, which the authors read as mispricing that trading removes [chenzimm2020: chenzimm-c3]. A
  language model's backtest inside its training window is biased, so only the period after it is out of sample
  [gl2023: gl-c3]. Among 20 random strategies one will likely clear t = 2.0 [ahm2019: ahm-c1], and no historical
  hold-out is truly out of sample, only live trading [ahm2019: ahm-c3]. The one pre-registered, blinded test in the
  catalog shows a news signal's validation-to-test fall, from an IC of 0.054 to 0.010 [dehkordi2026: dk-c3, dk-c2].
  Jacobs and Mueller and Chordia, Goyal and Saretto could not be retrieved (Part 8), so RQ9's international decay and
  its p-hacking evidence still rest on part 1's sources.
- **Part 3: the RQ9 reports part 2 could not retrieve.** Found on the authors' own pages or an open repository (P3-U):
  across 241 anomalies in 39 stock markets, the United States is the only country with a reliable post-publication
  decline in long-short returns [jm2020: jm-c1], which the authors read as mispricing in markets segmented by barriers to
  arbitrage, not data mining [jm2020: jm-c2]; inferring the strategies researchers could have tried from over two million
  random ones, t thresholds that control for multiple testing are 3.8 for time-series and 3.4 for cross-sectional
  regressions, and without the control about 45% of rejections would be false [cgs2020: cgs-c2, cgs-c3]; a modest number
  of trials yields a spuriously high backtested Sharpe ratio, so with five years of data no more than about 45
  independent configurations should be tried [bbpz2014: bbpz-c1, bbpz-c2]. Clark and West's MSPE-adjusted test, the
  significance most index sources report, is one-sided, of nested models, under the null that the smaller model generates
  the data [cw2005: cw-c1, cw-c3]: the reason PR-5.4 never reads its t as a bound of an R2. None of these four reports a
  forecast effect, so none is screened or counted.
- **Part 3: the evaluation's own degrees of freedom.** Choosing the split between estimation and evaluation samples,
  rather than fixing it ex ante, can make conventional tests of predictive accuracy badly oversized, and stock-return
  results depend critically on the split [ht2012: ht-c1, ht-c3]; the out-of-sample R2 can be hacked without multiple
  tests, by building a model on properties that appear only in the test sample, and the Goyal-Welch combination
  forecast's R2 falls as the split moves from 1947 to 2007, turning negative after 1987 [yae2023r2hack: yae-c1, yae-c2].
  Three practices inflate deep-learning stock forecasts (denoised targets, no persistence baseline, best-of-N reporting),
  and under a corrected protocol no linear, RNN or LSTM model beats persistence for the next-day S&P 500 close
  [sitaula2026sp500: sit-c1, sit-c2]. Language-model research agents left to choose their own evidence standard
  reported beating the historical mean in 16 to 44% of null samples, against 8% for a Holm-adjusted test
  [liu2026agents: liuag-c1], and a genuine predictor with a population R2 of up to 1% can still lose to the historical
  mean over 360 out-of-sample months [liu2026agents: liuag-c4]. When investors learn from many predictors, in-sample
  tests reject no predictability even under optimal use of information, while out-of-sample tests keep their meaning;
  US past-return predictability is much weaker out of sample and nil in recent years [martin2022: mn-c1, mn-c2]; and
  with weak, rare alphas, estimation error keeps even optimal learners from exploiting all true pricing errors
  [dnx2024: dnx-c1]. Each bears on the screen's S1 and S4 and on PR-2.2's widening, not on a count.
- **Part 3: look-ahead in pretrained models, measured.** The sources that train point-in-time models show what ruling
  (i) guards against. A family of language models trained from scratch with annual cut-offs finds that models whose
  training data cover the outcome period add a look-ahead premium of 26.4 bp per standard deviation of the news signal
  [yan2026datedgpt: dgpt-c1, dgpt-c4]; a language model's estimated propensity to have internalized an outcome is
  positive throughout its training window and collapses after its cut-off, where the signal's interaction with it loses
  significance [gao2025lookahead: gao-c1, gao-c4]; and point-in-time embeddings' portfolios stay close to those of
  checkpoints that violate temporal validity, Sharpe ratios of about 1.0 to 1.5 out of sample in 2014-2020 [kelly2026pit:
  kmsx-c2, kmsx-c3]. Chen et al. find temporal exposure an information-set violation without inflated accuracy in their
  numerical setting (RQ8). The effect of look-ahead is therefore measurable and not uniform in sign, which is why S2
  grades a pretrained model on its stated cut-off rather than on a presumed direction of bias.

### RQ5 -- volatility forecasting (the U3 use case)

- Losses: a loss is "robust" if it ranks forecasts the same under a conditionally unbiased proxy as under the true
  variance [patton2011: patton-c1]; of nine common losses only MSE and QLIKE meet the necessary condition
  [patton2011: patton-c2, patton-c3]; the theory covers daily squared returns [patton2011: patton-c4], a noisy proxy
  [patton2011: patton-c5]. This supports ranking by the pre-registration's U3 metric (QLIKE, MSE beside it) for RV_h
  built from daily returns, under Patton's condition that the proxy is conditionally unbiased. It does not make the
  ratio margin delta_3 proxy-invariant (proxy noise adds the same loss to every forecast and pulls a ratio of mean losses
  toward 1), and dropping the rows whose RV_h is 0 conditions on the proxy, outside that condition.
- Baselines: the HAR is an AR-type model in daily, weekly and monthly realized volatility [corsi2009: corsi-c1], the
  monthly term spanning 22 working days [corsi2009: corsi-c2], and beats short-memory models out of sample at one day,
  one week and two weeks on USD/CHF, S&P 500 futures and T-Bond futures realized volatility (RMSE, MAE and
  Mincer-Zarnowitz R2; no single stock), comparing similarly to an ARFIMA [corsi2009: corsi-c3]. GARCH(1,1): the 2001
  working paper finds the best of 330 models not significantly better [hl2005: hl-c1, hl-c2], while the published abstract finds it "clearly inferior to models that can
  accommodate a leverage effect in our analysis of IBM returns" [hl2005_abstract: hl-c3] -- the two versions disagree on
  the one equity, and the published one governs.
- ML against HAR: random forests cut one-day MSE by 9.9% against HAR on 29 DJIA stocks, 2001-2017, only with an
  expanded predictor set (its M_ALL: nine firm and macro predictors beside HAR's lags, implied volatility and VIX among
  them); on HAR's own lags (M_HAR) "the random forest is about equal in performance" [csv2023: csv-rf-mse-1d, csv-c3],
  and ML's gains grow with the horizon [csv2023: csv-c1]; with a refined rolling-window scheme, ML fails to
  beat HAR across 1,445 stocks on QLIKE and MSE when both use only realized volatility and VIX [audrino2024: audrino-c1,
  audrino-c2]; zero-shot foundation models do not beat HAR as a class at 1, 5 and 22 days on 50 assets in equities,
  currencies and futures [brini2026: brini-c1], one narrowly [brini2026: brini-c2]. csv2023 and audrino2024 fail S3
  (survivor universes), which matters less for volatility than for returns but is recorded. Part 1 left corsi2009,
  hl2005, hl2005_abstract and brini2026 unscreened; part 2 screened them: hl2005 (the 2001 working paper) PASS, and
  corsi2009 PASS as part 2 graded it but FAIL graded per source (its ARFIMA comparator is estimated on the whole sample;
  its HAR-against-AR comparison is clean), while hl2005_abstract (an abstract states no design) and brini2026 (survivor
  equities) FAIL. So the asymmetric-GARCH candidate of Part 7, item 4, still rests on an abstract that fails the screen,
  beside a GARCH-family comparison on the S&P 500 that the Q6 check reads (Part 7, item 8).
- **Part 2: machine learning against HAR on single stocks.** Neural networks trained on 93 large US stocks pooled with
  a market-volatility proxy forecast realized volatility better than per-stock baselines that use only past daily
  realized variances [zhang2023: zhang-c1]: at one day, a pooled LSTM's mean QLIKE is 0.958 of the per-stock HAR's,
  but a linear model on the same pooled features does better (0.937; L1's arithmetic on the source's table,
  `zhang-qlike-1d`), and the networks' gains are intraday [zhang2023: zhang-c2]. Machine learning sometimes improves on HAR but not systematically on a broader econometric
  set, where a Markov-switching HAR dominates at one day across the individual stocks [kilic2026: kilic-c1,
  kilic-c2]. On the realized variance of point-in-time S&P 500 members, 1993-2019, "it is hard to significantly and
  unambiguously beat the benchmark models" [pollok2025: pollok-c2]. All three fail the screen (S3 survivor panels, or
  S5 economic claims without costs). With part 1's two sources, the evidence on whether machine learning beats HAR
  on single stocks stays mixed and turns on the information set (pooling and market features help; HAR's own lags at
  one day do not), so HAR stays the baseline L5 must beat. The QLIKE margin delta_3 is checked in Part 7, item 8.
- For delta_3 (the pre-registration's 2% QLIKE margin, ratified on 2026-12-04): the differences these sources report
  between strong models are of the order of several percent (9.9% in MSE in one study, none in another); no source
  here reports a QLIKE ratio between HAR and GARCH(1,1) on daily-return proxies. Part 2 checked delta_3 against the
  sources part A reached (Part 7, item 8): Brownlees, Engle and Kelly's online appendix (GARCH-family models under two
  proxies) and Brini et al.'s HAR-family ratios; its result review added zhang2023's HAR-D variants and Kourtis,
  Markellos and Symeonidis, who compare HAR with GJR-GARCH(1,1) by QLIKE on 13 equity indexes (HAR best in every market
  at one day), but in the log form on realized volatility, which gives differences and no ratio. Bollerslev, Patton and
  Quaedvlieg's working paper was fetched, but its loss tables extract with interleaved columns, so no ratio is quoted
  from it, and Hansen, Huang and Shek were not sought. A QLIKE ratio between HAR and GARCH(1,1) itself on the same
  daily data is still missing.
- **Part 3: proxy noise, the question part A left open.** Andersen, Bollerslev and Meddahi's two papers, kept by round
  2 and never sought, were retrieved: with realized volatility as the proxy, the Mincer-Zarnowitz R2 understates a
  forecast's true R2 against latent integrated volatility by a factor set by the proxy's measurement-error variance
  [abm2005: abm05-c1], and correcting published evaluations for it raises their R2 by up to forty percent on exchange
  rates [abm2005: abm05-c2]; forecasts built on realized volatility come close to the optimal infeasible forecasts in
  their models [abm2004: abm04-c2]. Both concern a proxy's noise in an R2 of variance forecasts, not a ratio of mean
  QLIKE losses, so they support ruling (d)'s removal of the noise floor (L5 measures NF_h) without supplying delta_3's
  scale. Hansen and Lunde's "Consistent ranking of volatility models" (2006), kept by round 2, was sought and has no
  open copy (Part 8). Of part 3's other RQ5 sources, Bollerslev, Hood, Huss and Pedersen find
  that models whose parameters are shared within an asset class forecast realized volatility better out of sample than
  individually estimated ones, at one month on an expanding window [bollerslev2018risk: bhhp-c1, bhhp-c2], and pass the
  screen; Cheng, Swanson and Yang's double-shrinkage forecasts of SPY's daily volatility (2009-2017) fail S3, their input
  stocks being survivors [cheng2021: cheng-c1, cheng-c2]; and Jheng et al.'s zero-shot foundation-model VaR and ES on
  five Central and Eastern European markets fail S2 under ruling (i) [jheng2026: jheng-c1, jheng-c3]. None reports a
  QLIKE ratio between HAR and GARCH(1,1).

### RQ6 -- irregular sampling and the trading-time clock

- Every irregular-sampling model in the seed corpus is evaluated on clinical, activity or event data, none on daily
  equity returns: GRU-D [grud2018: grud-c1], latent ODEs [latentode2019: latentode-c1], mTAN [mtan2021: mtan-c1], SeFT
  [seft2020: seft-c1]; the neural Hawkes process's only financial data are intraday buy and sell events of one stock
  [hawkes2017: hawkes-c1]. Two arXiv searches for irregular-sampling models on stock data found no applicable source
  (`search_log.jsonl`, tags rq6_ax1, rq6_ax2). So no source here shows a delta-t-aware model gaining on daily market data
  with weekend and holiday gaps.
- The clock: French and Roll (1986), the plan's named source, could not be retrieved raw (Part 1.2), so its claim that
  variance accrues mainly while exchanges are open is NOT used here. The one retrieved source on non-trading periods finds
  that information accumulated over weekends and holidays predicts the next day's volatility of global indices
  [tsiakas2004: tsiakas-c1], in a model whose daily volatility runs from open to close [tsiakas2004: tsiakas-c2]. That
  bears on J8 and on U3's calendar-span `target_dt`, but it is an index-level conference paper.
- **Part 2.** The RQ6 candidates of Part 8 could not be retrieved without a login or a challenge page: Nelson (1991),
  Barclay, Litzenberger and Warner (1990), the Tsiakas (2008) article and Jones, Kaul and Lipson (1994) (Part 8); the
  record kept as `tsiakas2008` is the cataloged 2004 paper (FT-DUP). On the clock, NYSE and AMEX morning volatility and
  volume are highest for dually listed stocks whose home markets accumulate the most public information overnight
  [chan1994: chan-c1], which supports reading a session's variance as information arriving across the closed hours,
  not uniformly in calendar time. Closed-form continuous-time networks handle irregularly sampled sequences but are
  tested on no financial data [cfc2022: cfc-c1, cfc-c2]. Part 1's conclusion stands: no source shows a delta-t-aware
  model gaining on daily equity data. Part 3 added no RQ6 source: the four RQ6 reports were sought again by P3-U and
  stay unretrieved (Part 8), and `tsiakas2004` stays unscreened.

### RQ1 -- the LMU family

- The LMU's memory approximates a delay by d ODEs with Pad&eacute;-derived (A, B) [lmu2019: lmu-c1]; its authors
  initialize (Abar, Bbar) by ZOH and theta from the task, and report that they need no training on their tasks [lmu2019:
  lmu-c2]. The parallel LMU freezes (Abar, Bbar) [plmu2021: plmu-c1] and reports psMNIST 98.49% against the LMU's 97.15%
  [plmu2021: plmu-c2] and Mackey-Glass NRMSE 0.044 against 0.049 [plmu2021: plmu-c3]: the plan's E2 prior is confirmed
  from the fetched bytes. HiPPO derives the LMU from first principles [hippo2020: hippo-c1] as the translated Legendre
  measure on [t - theta, t] [hippo2020: hippo-c2].
- Juniper's configuration (fixed memory, identity per-feature drive, closed-form readout at the last step) sits between
  the parallel LMU (frozen memory, trained dense layers) and reservoir computing (random fixed recurrence, trained linear
  readout) [rc2009: rc-c1]. No source in this catalog evaluates exactly that configuration against a trained LMU.
- **Part 2.** Two descendants keep the LMU's memory frozen. FiLM keeps the LMU's (A, B) fixed and untrained, the
  configuration closest to Juniper's found among the LMU's citers [film2022: film-c1], and reports 20.3% lower MSE
  than FEDformer on six long-horizon benchmarks whose one financial set is exchange rates [film2022: film-c3,
  film-c4]. The LMU language model freezes the discretized memory as the parallel LMU does [lmulang2021: lmulang-c1].
  S4D's ablation is the closest test found of a frozen LegT memory: freezing (A, B) is comparable to training them on
  two tasks but substantially worse on Speech Commands, and the finite-window LegT suffers most when frozen [s4d2022:
  s4d-c3, s4d-c4]. HiPPO-LegT is the LMU's system, the Legendre Delay Network [hippo_train2022: htyh-c1]; the LSSL
  trains A where the LMU fixes it [lssl2021: lssl-c1]; the diagonal and linear descendants (DSS, the LRU, S5) train
  their dynamics [dss2022: dss-c1; lru2023: lru-c1; s5_2023: s5-c1]. The nearest configuration to Juniper's found is
  the Reservoir Memory Network: an untrained Legendre (or circular-shift) memory feeding an untrained reservoir, with
  only a ridge readout trained on each sequence's last state [gallicchio2024rmn: rmn-c1, rmn-c2]; it beats plain echo
  state networks on classification benchmarks, compared with reservoirs, not with a trained LMU [gallicchio2024rmn:
  rmn-c3]. Still no source evaluates Juniper's exact configuration (fixed memory, identity drive, closed-form readout
  at the last step) against a trained LMU, on equities or anywhere else; S4D's frozen-LegT result, on non-financial
  tasks, is the nearest such comparison and counsels caution.
- **Part 3.** The records round 2 kept and never sought add LMU and state-space descendants, none on financial data.
  LMUFormer adds a convolutional patch embedding and channel mixer to the LMU, with a spiking variant [lmuformer2024:
  lmuf-c1], and keeps the LMU's discretized state matrices in its memory update [lmuformer2024: lmuf-c3]; it matches
  transformer models on Speech Commands V2 with 53 times fewer parameters [lmuformer2024: lmuf-c2]. HOPE reports that
  state-of-the-art SSMs need specially designed initializations and log-scale training of their state matrices, and
  parameterizes them by the Markov parameters of Hankel operators instead [yu2025hope: hope-c1, hope-c2]. The answer
  above stands: no source evaluates Juniper's configuration against a trained LMU.

### RQ2 -- numerics of Legendre state matrices

- S4 shows that naive diagonalization of the HiPPO matrix is numerically infeasible, its eigenvectors having entries
  exponentially large in the state size [s4_2022: s4-c1, s4-c2]. Its Lemma 3.2 concerns S4's equation (2), the matrix it
  calls "the HiPPO matrix" (A_nk = -(2n+1)^1/2 (2k+1)^1/2 below the diagonal, -(n+1) on it: the scaled-Legendre form,
  L1's identification), not the LMU's matrix, so it is evidence about the class, not a proof for juniper-recurrence#248; the
  LMU matrix's own conditioning is L0's to measure (the plan's Part 3.3 records the design review's probe).
- **Part 2.** LegT and LegS are different systems: the LMU's LegT is time-invariant, S4's LegS was meant for a
  time-varying system, so results about one do not carry over to the other unexamined [hippo_train2022: htyh-c2].
  Diagonalizing the HiPPO matrix is exponentially ill-conditioned in the state size [yu2024robust: yu-c1], an analysis
  stated for LegS [yu2024robust: yu-c3]; S5 and S4D avoid the problem by diagonalizing a normal part instead
  [s5_2023: s5-c1; yu2024robust: yu-c2], and DSS's equivalent diagonal system can have far larger parameter norms
  [dss2022: dss-c3]. Part 3 retrieved the delay network's own derivation (Voelker and Eliasmith 2018, from the
  authors' lab site): a naive state-space realization of the Pade approximant has state dimensions that grow
  exponentially in magnitude (the factorials of its equation 3.4), so the source derives a normalized equivalent
  realization [voelker2018: v18-c3], and its appendix connects the pure-delay
  synapse model to zero-order-hold discretization [voelker2018: v18-c5]. That is the LegT system's own conditioning
  argument, the nearest source found to juniper-recurrence#248's question, though a statement about realizations, not a
  measurement of the matrix L0 must measure. Zero-order hold and the bilinear rule differ little empirically on S4D's benchmarks [s4d2022:
  s4d-c1, s4d-c2]. The LegS ODE is well posed and its discretizations converge [hippolegs_num2026: hlegs-c1,
  hlegs-c2], LegS again. Every numerical result found concerns LegS or a diagonal relative; the LegT matrix's own
  conditioning remains L0's to measure (N3). Part 3 adds one more diagonal relative: the eSSM diagonalizes its system
  matrix to decouple the system and then block-diagonalizes it to save parameters [liang2026blockdiag: liang-c1],
  a design statement with no conditioning analysis of the LegT matrix.

### RQ7 -- fixed-feature models and random-feature ridge

- Ridgeless least squares: below the interpolation boundary the risk is pure variance and diverges as features
  approach rows [hmrt2022: hmrt-c1] -- the regime of the study's fold 0 for the capped RFF readout (P = T, the boundary
  itself); the linear readout's 242 columns against 189 rows at d 16 sit just above it (ratio 1.28), where the same page
  finds the risk "composed of both bias and variance" [hmrt2022: hmrt-c2].
- KMZ prove and report that complex timing models can profit despite negative R2 [kmz2024: kmz-c1, kmz-c2, kmz-c3]
  (their headline shrunk models' out-of-sample R2 against a zero forecast is positive, 0.6% a month [kmz2024:
  kmz-nl-r2-m]; the ridgeless and lightly shrunk fits' is negative);
  Nagel shows that when P >> T the RFF forecast is a similarity-weighted average of the training returns [nagel2025:
  nagel-c1], in short windows a volatility-timed momentum that does not learn from the data [nagel2025: nagel-c2,
  nagel-c4] and fails when returns reverse [nagel2025: nagel-c3].
- **Part 2.** Random-features ridge's test error peaks at the interpolation threshold and descends beyond it (double
  descent) [mm2022rf: mm-c2], the regime of the study's fold 0 above. The within-sample standardization that random
  Fourier feature implementations apply changes the kernel they approximate, and at typical settings reliable
  learning would need 25 to 30 years of data [fallahgoul2025: fallahgoul-c1, fallahgoul-c2]. Reservoir computing is
  equivalent to a nonlinear vector autoregression [ngrc2021: ngrc-c1]. Diagonalizing a linear reservoir leaves an
  unregularized readout's fit unchanged, but a ridge penalty then weighs different coefficients [coudenhove2026:
  coud-c3]: a diagonalized LMU memory (juniper-recurrence#248) with a ridge readout is not the same model as the
  undiagonalized one. A simulated quantum reservoir on the S&P 500's monthly realized volatility fails the screen
  [qrc2026].
- **Part 3.** Random features map inputs so that inner products approximate a chosen shift-invariant kernel, letting
  linear methods stand in for kernel machines [rahimi2007: rr-c1], the construction behind the study's RFF readout.
  A random-feature study of financial forecasting finds that the learning capacity of random-feature ridge is set by
  the signal-to-noise ratio and the penalty, which implies a minimum penalty against an out-of-sample drop in signal
  [laguerre2026: lag-c1]; on the US market (the 14 Goyal-Welch-Zafirov predictors, monthly) its strategy's
  certainty-equivalent returns are near 8% a year at risk aversion 2 [laguerre2026: lag-c2, lag-c3], an economic claim
  against a zero forecast that PR-2.3 does not map, and the source fails S3 (its stock exercise's survivors) and its
  units S5 (no cost stated). On reservoirs, an
  approximate model replaces trial-and-error choice of a delay reservoir's architecture by optimization [grigoryeva2015:
  grig-c1, grig-c2], and mixing linear with nonlinear units improves information processing, sometimes markedly with
  only a few linear units [inubushi2017: inub-c1]; neither uses financial data.

### RQ3 -- LMUs, SSMs and RNNs on financial series

- Forward snowballing from the LMU paper found one LMU-on-equities study: a bidirectional LMU in a wide-and-deep model
  on CSI 300 daily data, three years (2020-2022), predicting the next 20 days' high and low prices [wang2024lmu: wang-c1,
  wang-c2]; it selects its model on the test set and fails S1. LSTMs on daily S&P 500 data: Part 3, RQ4. No SSM-on-equities
  source was reached (not searched beyond the LMU's citers: Part 1.3).
- **Part 2.** A selective state-space (Mamba) stock model is judged by portfolio metrics over a one-year test (2023)
  and fails S5 [finmamba2026: finmamba-c1, finmamba-c2]; LSTMs on OMX30 stocks score near 50% accuracy on a universe
  of 2020 members carried back to 2002 (S3 FAIL) [fjellstrom2022: fjell-c1, fjell-c2]. No second LMU-on-equities
  study was found, and none of these reports an effect PR-2.3 maps. Two state-space stock models were kept and could
  not be retrieved (Part 8).
- **Part 3.** Still no second LMU-on-equities study. A graph-Mamba model beats its baselines on three US market
  indexes' daily data, 2010-2023, in RMSE, IC and rank IC [mehrabian2025: samba-c1, samba-c2], but its IC is "an average
  Pearson correlation" whose averaging unit is not defined [mehrabian2025: samba-c3], so it is not mapped, and its unit
  fails, being UNCLEAR on S1 and S2, which must PASS. Recurrent networks on single stocks: an LSTM with sector
  embeddings on point-in-time S&P 500 constituents beats a random forest in a Diebold-Mariano comparison [oaw7201884821:
  dob-c5], with accuracy measured on the long and short selections only [oaw7201884821: dob-c4] and returns that decay
  after 2008 [oaw7201884821: dob-c6] (S2 UNCLEAR: the sector labels' dates); evolved small recurrent networks reach a
  next-day IC of about 0.01 on current S&P 500 constituents carried back, a survivor universe the source names (S3
  FAIL) [chang2026rnn: chang-c1, chang-c3]; and on 420 large caps required to survive the test period (S3 FAIL), a
  vanilla RNN's average monthly R2 against each stock's training mean beats eight attention and recurrent
  alternatives over 2013-2021 [lai2025attention: lai-att-c1, lai-att-c3]. Selective state-space (Mamba) stock models
  reached through the E-PRIORITY re-screen report wins over other architectures in accuracy or price error, on index
  constituents 2020-2024 [tan2025magnet: mag-c1, mag-c3], with sentiment inputs [kadiyala2025mamba: kad-c1] or in hybrids
  with Transformers [shuvo2026mamba: shu-c1]; none reports a statistic PR-2.3 maps, so none is screened.

### RQ8 -- beyond sequence models

- M6: 100 assets, live, cross-sectional relative forecasts [m6_2023: m6-c1]; no clear link between forecast accuracy and
  investment performance [m6_2023: m6-c2]; 3 teams beat the benchmark's forecasts in all 12 months [m6_2023: m6-c3].
  Screened by part 3 (item 5): the live forecasting-accuracy claims pass (forecasts submitted before each period, a
  universe of 100 assets fixed in advance), and the investment claims fail S5 (information ratios with no transaction
  cost stated). Its metrics (ranked probability scores, information ratios) do not map under PR-2.3.
- One-layer linear models beat Transformer forecasters on all nine long-horizon benchmarks, often by 20 to 50% [zeng2023:
  zeng-c1].
- On volatility, zero-shot foundation models do not beat HAR as a class [brini2026: brini-c1]. Part 1 fetched Chronos
  and TimesFM without cataloging them; part 2 cataloged their own benchmark claims [chronos2024: chronos-c1;
  timesfm2024: timesfm-c1].
- **Part 2: foundation models and boosted trees on financial series.** On large-scale daily excess returns,
  off-the-shelf time-series foundation models generally perform poorly [rahimikia2025: rahimikia-c1]: out-of-sample
  R2 against a zero forecast of -1.37% for Chronos and -0.03% for CatBoost, daily, 2001-2023 (screen FAIL on S5;
  `rahimikia-chronos-r2-d`, `rahimikia-catboost-r2-d`). On 1,000 US stocks' hourly returns, foundation-model
  forecasts collapse toward flat and rank stocks poorly [wan2026collapse: wan-c1, wan-c2], and across more than 10,000
  equities, bonds and currencies large pretrained models improve stability more than accuracy [huang2026pretrained:
  huang-c1]; these two report return-forecasting nulls. Part 2 left them unscreened; part 3 screened them (item 5) and
  both fail: Wan et al. on S2 under ruling (i), since the claim rests on pretrained models among which TimesFM's corpus
  runs to November 2023, inside their late-2022-to-2026 test (their equity selection is UNCLEAR on S3 as well), and
  Huang on S3 (no survivorship correction, as the source states; its pretrained models' cut-offs cannot be compared with
  an evaluation period the text does not state, S2 UNCLEAR). Neither statistic maps under PR-2.3, so no count moves.
  A fine-tuned TimesFM forecasts the realized volatility of 21 equity indexes, where zero-shot it is only a baseline
  [goel2025rv: goel-c1]. On nine general benchmarks, a gradient-boosted tree on windowed inputs beat eight deep
  forecasters [elsayed2021: elsayed-c1].
- **Part 3: foundation and language models, and their training data's dates.** Ruling (i) is the binding constraint
  here, and the sources that meet it report little. Chen et al. train annual point-in-time states of Chronos and TimesFM
  and find that states trained past the forecast origin generally reduce accuracy (higher MSFE in 18 of 20 US
  model-horizon combinations), so training on post-origin data is an information-set violation, not evidence of
  inflated accuracy [chen2026lookahead: chen-c1, chen-c2]; their origin-aligned Chronos Tiny beats the expanding
  historical average at one month [chen2026lookahead: chen-c4] and passes the screen (Part 3, RQ4). Language models
  released before a live test period (Nasdaq-100, 2025-2026) beat neither a no-change forecast in squared error nor
  chance in direction [liu2026trends: liu-c1, liu-c2], and a pre-registered blind test of five frozen foundation models
  on equity-index futures finds no intraday cell better than no-change [upadhyay2026: upa-c1] and a daily rank signal
  that vanished on a later hold-out [upadhyay2026: upa-c2, upa-c5]. Where the cut-off is undisclosed or reaches the
  test period, the units fail S2: Kronos, pretrained on over 12 billion K-lines, reports zero-shot RankIC gains on
  benchmarks whose asset, horizon and period the fetched version does not state [kronos2026: kronos-c1, kronos-c3];
  Jheng et al.'s zero-shot VaR and ES on five Central and Eastern European markets [jheng2026: jheng-c1]; Marconi's TTM
  and Chronos, of which Chronos failed to beat even naive forecasts consistently in any of three tasks [marconi2026:
  marconi-c1, marconi-c5]. Six proprietary language models forecasting 110 US stocks after a 2025 cut-off reach
  direction hit rates of 0.6 at 3 days falling to 0.51 at 10, with no base rate given [liang2026priceseer: liang-c3];
  next-day forecasts from news text on 43 large caps exceed the majority-direction rule in no configuration
  [kharitonov2026news: kh-c3], and the articles carry no reliable publication time [kharitonov2026news: kh-c5]. On
  high-frequency EUR/USD, Transformers' squared-loss forecasts collapse toward the trivial one, adding variance without
  reducing bias [andreoletti2026collapse: and-c1, and-c2, and-c3]. Zero-shot Chronos, whose pretraining data include
  no single-stock or index series, forecasts the next day's residual returns of about 550 large US stocks, 2001-2016,
  with a gross Sharpe ratio of 3.17 that falls to -1.49 at 3 bp a trade [valeyre2024: val-c2, val-c3, val-c4]; in
  simulation, older history that conflicts with the current relationship lowers frozen foundation models' chance of
  beating a zero forecast, and on 56 assets neither input length beats it [bulut2026: bul-c2, bul-c3]; and language
  models fine-tuned on company newsflow, 2003-2019, are scored by decile statistics only and fail S2, their base models'
  training data reaching the test years [guo2024newsflow: guo-c1, guo-c3]. None of these statistics enters a PES cell
  except Chen et al.'s.

### Identities (priority 3)

| Identity (pre-registration use) | Source and exact locator | Status |
| --- | --- | --- |
| Squared-Sharpe identity, DeltaS2 = R2 (1 + S^2) / (1 - R2) (PR-2.1 U2, PR-2.3) | Campbell and Thompson, NBER w11468, Section 3, equations (4), (6), (7), (8) [ct2008: ct-id1 to ct-id4] | VERIFIED, with a precision: equation (8) is the difference in the mean-variance investor's average excess return times gamma, which equals the average CONDITIONAL squared Sharpe ratio. Read as the realized squared Sharpe ratio of the timing strategy, it holds only where both R2 and S_h^2 are small (L1's own derivation for a Gaussian predictor, not the source's): as R2 -> 0 the realized increment's ratio to the identity's tends to (1 - 3 S_h^2) / (1 + S_h^2), so the gap is set by the horizon's baseline Sharpe ratio, not by R2, and does not close at small R2; at PR-1.3's illustrative U2 values the realized increment is 0.995 (h 1), 0.976 (h 5), 0.903 (h 21) and 0.734 (h 63) of the identity's, by the closed form; a seeded Monte Carlo (`identity_check.json`, n 4,000,000, which records its delta-method standard errors and the R2 -> 0 limit beside the closed form) lies within 1.9 of its own delta-method standard errors (0.00004 to 0.00027) of the closed form at every h, so it corroborates the ratio's departure from 1 at h 21 and 63 only: at h 1 and 5 its own ratios are 1.004 and 1.035. So SESOI_U2,h read through the realized Sharpe ratio would be higher at long h: the same direction as the pre-registration's stated "lower bound" |
| Sheppard's orthant formula, P(Z1 > 0, Z2 > 0) = 1/4 (1 + (2/pi) arcsin rho), so p = 1/2 + arcsin(rho)/pi (PR-2.1's derivation, PR-2.3's hit rate) | Xu et al., arXiv 1011.2009, page 6, equation (9), "usually called Sheppard's theorem", proposed earlier by Stieltjes [xu2010: xu-id1] | VERIFIED from the rendered page; Sheppard's 1899 paper itself was not fetched |
| Rank-to-Pearson, rho = 2 sin(pi rho_s / 6) (PR-2.3) | Xu et al., page 7, Lemma 2, equations (16) and (17): E(r_S) -> (6/pi) arcsin(rho/2), attributed to Moran [xu2010: xu-id2] | VERIFIED from the rendered page (an asymptotic expectation under bivariate normality) |

The build script computes every PR-2.3 mapping twice (closed form, and bisection on the forward relation above) and
stops on a disagreement above 1e-12 (`outputs_manifest.json`).

### Part 4's additions, by RQ (v1.2)

Part 4's additions by research question, with every new screened value whose unit passes (counts and values listed,
never a median), in the catalog as part 4's result review edited it (Part 5):

- **RQ1** (1 source, 0 bearing on E5 or PES): `dejong2019`. None reports a screened value that passes its unit.
- **RQ2** (2 sources, 1 bearing on E5 or PES): `dejong2019`, `oaw7204746876`. Screened values that pass their unit:
  `chen-strata-rankic-1d` [oaw7204746876] (R2 0.005809; h 1 class 2, h 2 class 2, h 3 class 2).
- **RQ3** (83 sources, 83 bearing on E5 or PES): `anam2026`, `borisovna2026`, `borovykh2018`, `botunac2025`,
  `cheong2021`, `ding2015deep`, `ding2026`, `gami2026`, `gezici2024`, `li2022cluster`, `li2024sgp`, `liang2026ml`,
  `liao2026ssm`, `lin2025chart`, `ll2019rf`, `mai2024factor`, `mambastock2024`, `mikeleviciu2026`, `mun2025`,
  `nyberg2011`, `oaw2781849598`, `oaw2893230400`, `oaw2895790973`, `oaw2911355214`, `oaw2919933185`, `oaw2950493732`,
  `oaw2992007116`, `oaw3005806582`, `oaw3035414307`, `oaw3081799531`, `oaw3087587740`, `oaw3096607841`, `oaw3192793763`,
  `oaw3208499031`, `oaw3211645172`, `oaw4210596068`, `oaw4283804236`, `oaw4295725512`, `oaw4311328018`, `oaw4311526945`,
  `oaw4324102100`, `oaw4362712217`, `oaw4366753169`, `oaw4378881184`, `oaw4379539262`, `oaw4387158543`, `oaw4393153055`,
  `oaw4393158552`, `oaw4394978523`, `oaw4400733161`, `oaw4403582519`, `oaw4404351480`, `oaw4412954078`, `oaw4414834770`,
  `oaw4415174377`, `oaw4415299013`, `oaw4415555476`, `oaw4415702393`, `oaw4416371316`, `oaw7124704442`, `oaw7134250732`,
  `oaw7134923591`, `oaw7138007687`, `oaw7155410697`, `oaw7163191548`, `oaw7163357577`, `oaw7163700999`, `oaw7164042215`,
  `oaw7171556075`, `oaw7203641698`, `oaw7204746876`, `oaw7212006721`, `oaw7213012948`, `oaw7214368794`, `oaw7214944784`,
  `oaw7215082022`, `oaw7221355586`, `oaw7240073720`, `oaw7242853076`, `qiu2020lstm`, `sn2018`, `spears2023`,
  `zhu2025mcigru`. Screened values that pass their unit: `fons-lstm-hit-1d` [oaw3096607841] (R2 0.001194; h 1 class 0, h
  2 class 0, h 3 class 2); `chen-strata-rankic-1d` [oaw7204746876] (R2 0.005809; h 1 class 2, h 2 class 2, h 3 class 2);
  `lcc-all-rankic` [lin2025chart] (R2 0.002526; h 5 class 2, h 10 class 2, h 21 class 2, h 42 class 2, h 63 class 2).
- **RQ4** (229 sources, 229 bearing on E5 or PES): `abdulrahman2022`, `anam2026`, `azevedo2023`, `bk2010`,
  `borisovna2026`, `borovykh2018`, `borup2022`, `botunac2025`, `bs2012`, `chen2024chatgptextrap`, `chen2025twostage`,
  `chen2026agentic`, `chen2026rhyme`, `chen2026sharp`, `cheong2021`, `cpz2024`, `deng2024fewshot`, `ding2014events`,
  `ding2015deep`, `ding2023llm`, `ding2024tradexpert`, `ding2026`, `elahi2024`, `epstein2025attn`, `fieberg2024rdc`,
  `fpx2023dlfactor`, `gami2026`, `gezici2024`, `gupta2023investar`, `huang2026factor`, `jeon2026blind`, `kirtac2025`,
  `koa2024`, `kottas2026`, `lee2019dqn`, `legrice2026`, `li2022cluster`, `li2024causalstock`, `li2024interval`,
  `li2024sgp`, `li2025rdagent`, `liang2026ml`, `liao2026ssm`, `lin2025chart`, `ll2019rf`, `lvn2008`, `mai2024factor`,
  `mambastock2024`, `mikeleviciu2026`, `moreno2025`, `mumtaz2024`, `mun2025`, `mz2016`, `nti2020`, `nyberg2011`,
  `oaw2098063401`, `oaw2107094664`, `oaw2394439017`, `oaw2568147658`, `oaw2781849598`, `oaw2808091802`, `oaw2810156540`,
  `oaw2893230400`, `oaw2895790973`, `oaw2907549061`, `oaw2911355214`, `oaw2912234954`, `oaw2917431595`, `oaw2919933185`,
  `oaw2921232549`, `oaw2950493732`, `oaw2992007116`, `oaw2999404547`, `oaw3004096023`, `oaw3005806582`, `oaw3035414307`,
  `oaw3041078964`, `oaw3081799531`, `oaw3087587740`, `oaw3093968402`, `oaw3096607841`, `oaw3104820786`, `oaw3112391668`,
  `oaw3121403382`, `oaw3121542091`, `oaw3122106326`, `oaw3123023837`, `oaw3124542506`, `oaw3136444076`, `oaw3177436021`,
  `oaw3192793763`, `oaw3203592051`, `oaw3208499031`, `oaw3211645172`, `oaw3212540499`, `oaw4210596068`, `oaw4281977148`,
  `oaw4283784718`, `oaw4283804236`, `oaw4283826048`, `oaw4289521096`, `oaw4290599852`, `oaw4290989865`, `oaw4293555976`,
  `oaw4295725512`, `oaw4309848493`, `oaw4311328018`, `oaw4311526945`, `oaw4312091386`, `oaw4318242471`, `oaw4321795974`,
  `oaw4323067301`, `oaw4324102100`, `oaw4362589500`, `oaw4362712217`, `oaw4362735289`, `oaw4366753169`, `oaw4367628225`,
  `oaw4378881184`, `oaw4379539262`, `oaw4382318009`, `oaw4383550879`, `oaw4385412392`, `oaw4387158543`, `oaw4390897246`,
  `oaw4391800214`, `oaw4393153055`, `oaw4393158552`, `oaw4393160226`, `oaw4394785806`, `oaw4394978523`, `oaw4399121977`,
  `oaw4399997410`, `oaw4400733161`, `oaw4403341513`, `oaw4403582519`, `oaw4404091095`, `oaw4404351480`, `oaw4407031014`,
  `oaw4407837473`, `oaw4408187273`, `oaw4409965009`, `oaw4411924869`, `oaw4412833794`, `oaw4412954078`, `oaw4413683371`,
  `oaw4413858580`, `oaw4413858724`, `oaw4414834770`, `oaw4415082464`, `oaw4415174377`, `oaw4415299013`, `oaw4415315931`,
  `oaw4415555476`, `oaw4415702393`, `oaw4415883458`, `oaw4416105422`, `oaw4416371316`, `oaw4417116158`, `oaw4417452949`,
  `oaw7116968106`, `oaw7117766478`, `oaw7119475148`, `oaw7124704442`, `oaw7128378329`, `oaw7133227832`, `oaw7134250732`,
  `oaw7134259114`, `oaw7134923591`, `oaw7138007687`, `oaw7140101823`, `oaw7140103998`, `oaw7154083884`, `oaw7154738402`,
  `oaw7155410697`, `oaw7163191548`, `oaw7163357577`, `oaw7163700999`, `oaw7164012258`, `oaw7164042215`, `oaw7164341103`,
  `oaw7166672109`, `oaw7171449170`, `oaw7171556075`, `oaw7203641698`, `oaw7204746876`, `oaw7204972248`, `oaw7212000637`,
  `oaw7212006721`, `oaw7213012948`, `oaw7214093364`, `oaw7214368794`, `oaw7214643479`, `oaw7214786869`, `oaw7214926253`,
  `oaw7214944784`, `oaw7215082022`, `oaw7220439867`, `oaw7221355586`, `oaw7222072057`, `oaw7222660835`, `oaw7222970008`,
  `oaw7223062057`, `oaw7223090860`, `oaw7223374977`, `oaw7224317465`, `oaw7225994911`, `oaw7235033351`, `oaw7236475145`,
  `oaw7237023653`, `oaw7239728990`, `oaw7240073720`, `oaw7240083248`, `oaw7240231813`, `oaw7241947390`, `oaw7242853076`,
  `palomino2026`, `papaioannou2017`, `qiu2020lstm`, `sadorsky2021`, `sn2018`, `spears2023`, `sv2020covid`,
  `tong2024ploutos`, `wang2025llmeval`, `wang2026lvmh`, `xu2018stocknet`, `zhu2025mcigru`, `zhu2026graph`. Screened
  values that pass their unit: `fons-lstm-hit-1d` [oaw3096607841] (R2 0.001194; h 1 class 0, h 2 class 0, h 3 class 2);
  `chen-strata-rankic-1d` [oaw7204746876] (R2 0.005809; h 1 class 2, h 2 class 2, h 3 class 2); `feng-ta-rankic-5d`
  [oaw7223374977] (R2 -0.000018; h 2 class 3, h 3 class 2, h 5 class 2, h 10 class 2); `feng-ta-rankic-10d`
  [oaw7223374977] (R2 0.000396; h 3 class 3, h 5 class 2, h 10 class 2, h 21 class 3); `feng-ta-rankic-20d`
  [oaw7223374977] (R2 0.001054; h 5 class 3, h 10 class 2, h 21 class 2, h 42 class 3, h 63 class 3); `bk-pv-r2-y`
  [bk2010] (R2 0.010600; h 63 class 3); `lcc-all-rankic` [lin2025chart] (R2 0.002526; h 5 class 2, h 10 class 2, h 21
  class 2, h 42 class 2, h 63 class 2); `gao-sins-r2os-m` [oaw3093968402] (R2 0.022200; h 10 class 3, h 21 class 2, h 42
  class 2, h 63 class 3); `jank-adjdp-r2os-y` [oaw3121403382] (R2 0.110000; h 63 class 3); `apr-restricted-r2os-y`
  [oaw3212540499] (R2 0.050000; h 63 class 3); `cx-joint-r2os-y` [oaw4283784718] (R2 0.200000; h 63 class 3);
  `cx-joint-r2os-q` [oaw4283784718] (R2 0.070000; h 21 class 3, h 42 class 2, h 63 class 2); `jb-janbar-hitp0-231d`
  [oaw7222072057] (R2 -0.345492; h 63 class 3); `zw-csi300-hitp0-1d` [oaw7224317465] (R2 0.028192; h 1 class 2, h 2
  class 2, h 3 class 3).
- **RQ5** (6 sources, 3 bearing on E5 or PES): `arneric2014`, `botunac2025`, `mun2025`, `oaw7119475148`,
  `oaw7225379375`, `salisu2022gpr`. None reports a screened value that passes its unit.
- **RQ7** (7 sources, 6 bearing on E5 or PES): `borup2022`, `chen2026rhyme`, `cpz2024`, `epstein2025attn`, `jaeger2004`,
  `oaw4391800214`, `zhu2026graph`. None reports a screened value that passes its unit.
- **RQ8** (29 sources, 28 bearing on E5 or PES): `chen2024chatgptextrap`, `deng2024fewshot`, `ding2023llm`, `elahi2024`,
  `koa2024`, `li2024causalstock`, `oaw2917431595`, `oaw3136444076`, `oaw4281977148`, `oaw4293555976`, `oaw4393153055`,
  `oaw4414825069`, `oaw4415315931`, `oaw4415883458`, `oaw4416399884`, `oaw7116968106`, `oaw7117766478`, `oaw7162446488`,
  `oaw7166168876`, `oaw7214093364`, `oaw7214926253`, `oaw7214944784`, `oaw7222660835`, `oaw7222970008`, `oaw7234777917`,
  `oaw7239728990`, `oaw7242853076`, `tong2024ploutos`, `wang2025llmeval`. None reports a screened value that passes its
  unit.
- **RQ9** (52 sources, 50 bearing on E5 or PES): `azevedo2023`, `bs2012`, `chen2024chatgptextrap`, `kottas2026`,
  `lee2019dqn`, `lvn2008`, `mz2016`, `nti2020`, `oaw2098063401`, `oaw3121542091`, `oaw3124211260`, `oaw4293555976`,
  `oaw4311328018`, `oaw4312091386`, `oaw4362589500`, `oaw4394978523`, `oaw4404091095`, `oaw4414825069`, `oaw4415082464`,
  `oaw4415174377`, `oaw4415315931`, `oaw4416105422`, `oaw4416399884`, `oaw4417452949`, `oaw7117766478`, `oaw7134259114`,
  `oaw7140103998`, `oaw7162446488`, `oaw7163700999`, `oaw7164012258`, `oaw7164042215`, `oaw7164341103`, `oaw7166168876`,
  `oaw7166672109`, `oaw7203641698`, `oaw7212000637`, `oaw7214093364`, `oaw7214643479`, `oaw7214926253`, `oaw7215082022`,
  `oaw7222072057`, `oaw7222660835`, `oaw7222970008`, `oaw7224317465`, `oaw7234777917`, `oaw7236475145`, `oaw7237023653`,
  `oaw7239728990`, `oaw7240083248`, `oaw7241947390`, `oaw7242853076`, `spears2023`. Screened values that pass their
  unit: `jb-janbar-hitp0-231d` [oaw7222072057] (R2 -0.345492; h 63 class 3); `zw-csi300-hitp0-1d` [oaw7224317465] (R2
  0.028192; h 1 class 2, h 2 class 2, h 3 class 3).

---

### Part 5's additions, by RQ (v1.4)

Part 5's additions by research question, with every new mapped screened value whose unit passes, under v1.4 after the
catalog's re-edit to the rulings of 2026-12-11T22:32:51Z (part 5 listed them under v1.3; R2 adds Almeida et al.'s,
Babiak et al.'s and Guo and Savickas's values and R4 puts Kwiatkowski and Chudziak's at class 2; counts and values
listed, never a median; Part 5):

- **RQ4** (319 sources, 239 bearing on E5 or PES): `borisovna2025`, `chuang2025news`, `kurisinkel2024`, `oaw1505940993`,
    `oaw1562996097`, `oaw1685160399`, `oaw1918540025`, `oaw1930654410`, `oaw1990857600`, `oaw2011287014`, `oaw2033466599`,
    `oaw2140433784`, `oaw2143409751`, `oaw2148875370`, `oaw2163952404`, `oaw2193665509`, `oaw2202287205`, `oaw2250964698`,
    `oaw2310081078`, `oaw2342047277`, `oaw2399785704`, `oaw2566921287`, `oaw2590819004`, `oaw2609521642`, `oaw2610570919`,
    `oaw2734777338`, `oaw2767764109`, `oaw2768095610`, `oaw2774823108`, `oaw2791387620`, `oaw2794265711`, `oaw2794757410`,
    `oaw2804654044`, `oaw2890524355`, `oaw2892861093`, `oaw2901138302`, `oaw2907029474`, `oaw2907261132`, `oaw2911218645`,
    `oaw2943261979`, `oaw2948842003`, `oaw2950843237`, `oaw2952727064`, `oaw2966123114`, `oaw2975166957`, `oaw2977140623`,
    `oaw2987147499`, `oaw2990838508`, `oaw2995348872`, `oaw2995421442`, `oaw2997193501`, `oaw2997497843`, `oaw2998062930`,
    `oaw2998217116`, `oaw2999889947`, `oaw3005978845`, `oaw3015568951`, `oaw3026955511`, `oaw3027969370`, `oaw3034493169`,
    `oaw3040970586`, `oaw3046587362`, `oaw3052356208`, `oaw3090269120`, `oaw3096278480`, `oaw3101049831`, `oaw3107551118`,
    `oaw3115276530`, `oaw3119920894`, `oaw3121251767`, `oaw3121577202`, `oaw3121774162`, `oaw3122613348`, `oaw3122679999`,
    `oaw3122943125`, `oaw3123314333`, `oaw3123613927`, `oaw3124029809`, `oaw3124059488`, `oaw3124194156`, `oaw3124617862`,
    `oaw3124660817`, `oaw3125210124`, `oaw3125324090`, `oaw3125343699`, `oaw3126338114`, `oaw3126479554`, `oaw3129107627`,
    `oaw3145838940`, `oaw3149036107`, `oaw3150379512`, `oaw3154062084`, `oaw3154339981`, `oaw3160222876`, `oaw3164235215`,
    `oaw3165031664`, `oaw3172892456`, `oaw3175475299`, `oaw3175739105`, `oaw3178576742`, `oaw3183041490`, `oaw3183681204`,
    `oaw3183959511`, `oaw3194570300`, `oaw3202207894`, `oaw4205875928`, `oaw4224303069`, `oaw4226038403`, `oaw4283691037`,
    `oaw4285376825`, `oaw4287589027`, `oaw4291007905`, `oaw4294534113`, `oaw4294691400`, `oaw4294865749`, `oaw4297105294`,
    `oaw4297910699`, `oaw4307320955`, `oaw4308305283`, `oaw4308440268`, `oaw4311431117`, `oaw4312629921`, `oaw4312946116`,
    `oaw4313479078`, `oaw4316039381`, `oaw4316496616`, `oaw4317930845`, `oaw4318473863`, `oaw4320085943`, `oaw4320917115`,
    `oaw4323907194`, `oaw4324361235`, `oaw4365140906`, `oaw4365935582`, `oaw4366732161`, `oaw4366778062`, `oaw4376104808`,
    `oaw4376646587`, `oaw4379404804`, `oaw4379986297`, `oaw4382491923`, `oaw4382582948`, `oaw4382654762`, `oaw4384518871`,
    `oaw4385458056`, `oaw4385506464`, `oaw4386162289`, `oaw4386165526`, `oaw4387142759`, `oaw4387672029`, `oaw4387936145`,
    `oaw4387994863`, `oaw4388020207`, `oaw4388202031`, `oaw4388531802`, `oaw4388844339`, `oaw4388863722`, `oaw4388969047`,
    `oaw4388994286`, `oaw4389388190`, `oaw4389428491`, `oaw4389505778`, `oaw4391135931`, `oaw4392107045`, `oaw4393259685`,
    `oaw4398140683`, `oaw4398206872`, `oaw4399091994`, `oaw4399457765`, `oaw4399850177`, `oaw4400264091`, `oaw4400469846`,
    `oaw4400702902`, `oaw4400902176`, `oaw4400980336`, `oaw4401063612`, `oaw4401224434`, `oaw4401684387`, `oaw4401918010`,
    `oaw4402074318`, `oaw4402082994`, `oaw4402136487`, `oaw4402319571`, `oaw4402340734`, `oaw4402670431`, `oaw4402938219`,
    `oaw4402990167`, `oaw4403303078`, `oaw4403460289`, `oaw4403928990`, `oaw4404149230`, `oaw4404369585`, `oaw4404438176`,
    `oaw4404649746`, `oaw4404754916`, `oaw4404860092`, `oaw4404862536`, `oaw4405010097`, `oaw4405075875`, `oaw4405135983`,
    `oaw4405389670`, `oaw4405399017`, `oaw4405468694`, `oaw4405597245`, `oaw4406030387`, `oaw4406184350`, `oaw4406334409`,
    `oaw4406342316`, `oaw4406384499`, `oaw4406628021`, `oaw4407223634`, `oaw4407287578`, `oaw4407667788`, `oaw4409002685`,
    `oaw4409270785`, `oaw4409612982`, `oaw4409779945`, `oaw4409891731`, `oaw4410468753`, `oaw4410885507`, `oaw4410940142`,
    `oaw4411841342`, `oaw4411921479`, `oaw4412185259`, `oaw4412820232`, `oaw4412876924`, `oaw4413811231`, `oaw4413825453`,
    `oaw4414360605`, `oaw4414535161`, `oaw4414809832`, `oaw4415221793`, `oaw4415240560`, `oaw4415916631`, `oaw4416078683`,
    `oaw4416232539`, `oaw4416346062`, `oaw4416688330`, `oaw4416999305`, `oaw4417009334`, `oaw4417024874`, `oaw4417107293`,
    `oaw4417115566`, `oaw4417183366`, `oaw4417194932`, `oaw4417332268`, `oaw7092301035`, `oaw7103882313`, `oaw7108226166`,
    `oaw7109570914`, `oaw7113755027`, `oaw7116350876`, `oaw7117363889`, `oaw7117466052`, `oaw7124140191`, `oaw7124443300`,
    `oaw7124967256`, `oaw7125927312`, `oaw7126091356`, `oaw7126245038`, `oaw7126252234`, `oaw7128518322`, `oaw7128921727`,
    `oaw7131367252`, `oaw7135068890`, `oaw7140080376`, `oaw7140224406`, `oaw7143280918`, `oaw7144361936`, `oaw7147017119`,
    `oaw7150720250`, `oaw7153289834`, `oaw7160279148`, `oaw7160552681`, `oaw7161231560`, `oaw7162131910`, `oaw7162328295`,
    `oaw7162506921`, `oaw7162632831`, `oaw7163998496`, `oaw7164407409`, `oaw7164814215`, `oaw7164857223`, `oaw7164999578`,
    `oaw7165120537`, `oaw7166108232`, `oaw7167339126`, `oaw7167892079`, `oaw7169714868`, `oaw7169887739`, `oaw7172199641`,
    `oaw7172445871`, `oaw7197554664`, `oaw7202206167`, `oaw7204606549`, `oaw7209521927`, `oaw7213246523`, `oaw7213251478`,
    `oaw7213287274`, `oaw7214586772`, `oaw7215091786`, `oaw7220389750`, `oaw7220649994`, `oaw7221199476`, `oaw7221467319`,
    `oaw7223175298`, `oaw7223180466`, `oaw7223242562`, `oaw7223695257`, `oaw7225174542`, `oaw7225337358`, `oaw7225435293`,
    `oaw7225615170`, `oaw7239565207`, `oaw7241577656`, `oaw7241987575`, `oaw7242007994`, `oaw7242169459`, `oaw7250137013`.
    Screened values that pass their unit: `guo06-med2-r2hm-63d` [oaw2148875370] (R2 0.035000; h 21 class 3, h 42 class 2,
    h 63 class 2); `bm16-tech-med14-r2hm-21d` [oaw2193665509] (R2 0.004300; h 10 class 3, h 21 class 2, h 42 class 2, h 63
    class 3); `hollstein19-med11-r2hm-21d` [oaw2768095610] (R2 -0.024000; h 10 class 3, h 21 class 2, h 42 class 2, h 63
    class 3); `avino-dpcorr-r2hm-21d` [oaw2943261979] (R2 0.021800; h 10 class 3, h 21 class 2, h 42 class 2, h 63 class
    3); `sil17-med10-r2hm-21d` [oaw3121774162] (R2 0.014120; h 10 class 3, h 21 class 2, h 42 class 2, h 63 class 3);
    `hn22-med31-r2hm-5d` [oaw3122613348] (R2 -0.002610; h 2 class 3, h 3 class 2, h 5 class 2, h 10 class 2);
    `kel06-med2-r2hm-21d` [oaw3124029809] (R2 0.085316; h 10 class 3, h 21 class 2, h 42 class 2, h 63 class 3);
    `ms25-med8-r2hm-21d` [oaw3183681204] (R2 0.000800; h 10 class 3, h 21 class 2, h 42 class 2, h 63 class 3);
    `ms25-med8-r2hm-63d` [oaw3183681204] (R2 0.010600; h 21 class 3, h 42 class 2, h 63 class 2); `ms25-med8-r2hm-126d`
    [oaw3183681204] (R2 0.019700; h 42 class 3, h 63 class 2); `ms25-med8-r2hm-252d` [oaw3183681204] (R2 0.045300; h 63
    class 3); `bai22-eq-med16-r2hm-252d` [oaw4294534113] (R2 -0.022500; h 63 class 3); `alm26-lq-r2hm-1d` [oaw4297910699]
    (R2 0.000250; h 1 class 2, h 2 class 2, h 3 class 3); `alm26-lq-r2hm-5d` [oaw4297910699] (R2 0.002050; h 2 class 3, h
    3 class 2, h 5 class 2, h 10 class 2); `alm26-lq-r2hm-22d` [oaw4297910699] (R2 0.007290; h 10 class 3, h 21 class 2, h
    42 class 2, h 63 class 3); `alm26-lq-r2hm-66d` [oaw4297910699] (R2 0.015650; h 21 class 3, h 42 class 2, h 63 class
    2); `alm26-lp-r2hm-1d` [oaw4297910699] (R2 0.000220; h 1 class 2, h 2 class 2, h 3 class 3); `alm26-lp-r2hm-5d`
    [oaw4297910699] (R2 0.000040; h 2 class 3, h 3 class 2, h 5 class 2, h 10 class 2); `alm26-lp-r2hm-22d`
    [oaw4297910699] (R2 0.004360; h 10 class 3, h 21 class 2, h 42 class 2, h 63 class 3); `alm26-lp-r2hm-66d`
    [oaw4297910699] (R2 0.011960; h 21 class 3, h 42 class 2, h 63 class 2); `ua22-tech-med14-r2hm-21d` [oaw4308305283]
    (R2 0.002350; h 10 class 3, h 21 class 2, h 42 class 2, h 63 class 3); `aapv23-med64-r2hm-1d` [oaw4313479078] (R2
    0.005350; h 1 class 2, h 2 class 2, h 3 class 3); `yuan-csu-r2hm-21d` [oaw4405389670] (R2 0.014700; h 10 class 3, h 21
    class 2, h 42 class 2, h 63 class 3); `yuan-csu-r2hm-63d` [oaw4405389670] (R2 0.030500; h 21 class 3, h 42 class 2, h
    63 class 2); `yuan-csu-r2hm-126d` [oaw4405389670] (R2 0.015400; h 42 class 3, h 63 class 2); `yuan-csu-r2hm-252d`
    [oaw4405389670] (R2 0.066300; h 63 class 3); `kc-median8-rankic-1d` [oaw4416078683] (R2 0.006356; h 1 class 2, h 2
    class 2, h 3 class 2); `hss23-base-med105-r2hm-21d` [oaw7113755027] (R2 -0.003000; h 10 class 3, h 21 class 2, h 42
    class 2, h 63 class 3); `babiak-sdmed10-r2hm-21d` [oaw7153289834] (R2 0.031250; h 10 class 3, h 21 class 2, h 42 class
    2, h 63 class 3); `babiak-sdmed10-r2hm-63d` [oaw7153289834] (R2 0.062550; h 21 class 3, h 42 class 2, h 63 class 2);
    `babiak-sdmed10-r2hm-126d` [oaw7153289834] (R2 0.071900; h 42 class 3, h 63 class 2); `syy26-med10-r2hm-21d`
    [oaw7167892079] (R2 0.017300; h 10 class 3, h 21 class 2, h 42 class 2, h 63 class 3); `syy26-med10-r2hm-42d`
    [oaw7167892079] (R2 0.031550; h 21 class 2, h 42 class 2, h 63 class 2); `syy26-med10-r2hm-63d` [oaw7167892079] (R2
    0.050900; h 21 class 3, h 42 class 2, h 63 class 2); `syy26-med10-r2hm-84d` [oaw7167892079] (R2 0.090650; h 21 class
    3, h 42 class 2, h 63 class 2); `syy26-med10-r2hm-126d` [oaw7167892079] (R2 0.088150; h 42 class 3, h 63 class 2);
    `syy26-med10-r2hm-189d` [oaw7167892079] (R2 0.138900; h 63 class 3); `syy26-med10-r2hm-252d` [oaw7167892079] (R2
    0.080350; h 63 class 3); `liu-arma-r2hm-5d` [oaw7241987575] (R2 0.004900; h 2 class 3, h 3 class 2, h 5 class 2, h 10
    class 2); `liu-med4-r2hm-20d` [oaw7241987575] (R2 0.002000; h 5 class 3, h 10 class 2, h 21 class 2, h 42 class 3, h
    63 class 3); `liu-arma-r2hm-60d` [oaw7241987575] (R2 0.001000; h 21 class 3, h 42 class 2, h 63 class 2);
    `cos-csi300-ric-4d` [oaw7242007994] (R2 0.005231; h 1 class 2, h 2 class 2, h 3 class 2, h 5 class 2, h 10 class 2).
- **RQ5** (69 sources, 69 bearing on E5 or PES): `oaw1505940993`, `oaw1562996097`, `oaw1685160399`, `oaw1930654410`,
    `oaw1990857600`, `oaw2140433784`, `oaw2143409751`, `oaw2148875370`, `oaw2193665509`, `oaw2202287205`, `oaw2342047277`,
    `oaw2590819004`, `oaw2767764109`, `oaw2768095610`, `oaw2774823108`, `oaw2791387620`, `oaw2892861093`, `oaw2907261132`,
    `oaw2952727064`, `oaw2995348872`, `oaw3005978845`, `oaw3040970586`, `oaw3046587362`, `oaw3090269120`, `oaw3101049831`,
    `oaw3121577202`, `oaw3121774162`, `oaw3122613348`, `oaw3122679999`, `oaw3124059488`, `oaw3124660817`, `oaw3125343699`,
    `oaw3149036107`, `oaw3154062084`, `oaw3175739105`, `oaw3183041490`, `oaw3183681204`, `oaw4294534113`, `oaw4308305283`,
    `oaw4313479078`, `oaw4318473863`, `oaw4376104808`, `oaw4385458056`, `oaw4387142759`, `oaw4398206872`, `oaw4399850177`,
    `oaw4401918010`, `oaw4404438176`, `oaw4406030387`, `oaw4406342316`, `oaw4406384499`, `oaw4407287578`, `oaw4407667788`,
    `oaw4411841342`, `oaw4413825453`, `oaw4414809832`, `oaw4416232539`, `oaw4417332268`, `oaw7131367252`, `oaw7160552681`,
    `oaw7162025944`, `oaw7172445871`, `oaw7209521927`, `oaw7213246523`, `oaw7221467319`, `oaw7223180466`, `oaw7225337358`,
    `oaw7241987575`, `oaw7242169459`. Screened values that pass their unit: `guo06-med2-r2hm-63d` [oaw2148875370] (R2
    0.035000; h 21 class 3, h 42 class 2, h 63 class 2); `bm16-tech-med14-r2hm-21d` [oaw2193665509] (R2 0.004300; h 10
    class 3, h 21 class 2, h 42 class 2, h 63 class 3); `hollstein19-med11-r2hm-21d` [oaw2768095610] (R2 -0.024000; h 10
    class 3, h 21 class 2, h 42 class 2, h 63 class 3); `sil17-med10-r2hm-21d` [oaw3121774162] (R2 0.014120; h 10 class 3,
    h 21 class 2, h 42 class 2, h 63 class 3); `hn22-med31-r2hm-5d` [oaw3122613348] (R2 -0.002610; h 2 class 3, h 3 class
    2, h 5 class 2, h 10 class 2); `ms25-med8-r2hm-21d` [oaw3183681204] (R2 0.000800; h 10 class 3, h 21 class 2, h 42
    class 2, h 63 class 3); `ms25-med8-r2hm-63d` [oaw3183681204] (R2 0.010600; h 21 class 3, h 42 class 2, h 63 class 2);
    `ms25-med8-r2hm-126d` [oaw3183681204] (R2 0.019700; h 42 class 3, h 63 class 2); `ms25-med8-r2hm-252d` [oaw3183681204]
    (R2 0.045300; h 63 class 3); `bai22-eq-med16-r2hm-252d` [oaw4294534113] (R2 -0.022500; h 63 class 3);
    `ua22-tech-med14-r2hm-21d` [oaw4308305283] (R2 0.002350; h 10 class 3, h 21 class 2, h 42 class 2, h 63 class 3);
    `aapv23-med64-r2hm-1d` [oaw4313479078] (R2 0.005350; h 1 class 2, h 2 class 2, h 3 class 3); `liu-arma-r2hm-5d`
    [oaw7241987575] (R2 0.004900; h 2 class 3, h 3 class 2, h 5 class 2, h 10 class 2); `liu-med4-r2hm-20d`
    [oaw7241987575] (R2 0.002000; h 5 class 3, h 10 class 2, h 21 class 2, h 42 class 3, h 63 class 3);
    `liu-arma-r2hm-60d` [oaw7241987575] (R2 0.001000; h 21 class 3, h 42 class 2, h 63 class 2).
- **RQ7** (1 source, 0 bearing on E5 or PES): `oaw3124617862`. None reports a mapped screened value that passes its
    unit.
- **RQ8** (17 sources, 17 bearing on E5 or PES): `oaw2975166957`, `oaw3160222876`, `oaw4410636586`, `oaw4417009334`,
    `oaw7092301035`, `oaw7109570914`, `oaw7140339128`, `oaw7161806729`, `oaw7162131910`, `oaw7162682214`, `oaw7163998496`,
    `oaw7168251472`, `oaw7223242562`, `oaw7225148395`, `oaw7225174542`, `oaw7242287369`, `oaw7248823791`. None reports a
    mapped screened value that passes its unit.
- **RQ9** (26 sources, 17 bearing on E5 or PES): `oaw2011287014`, `oaw2115080396`, `oaw2310081078`, `oaw2794265711`,
    `oaw2948842003`, `oaw2998062930`, `oaw3122943125`, `oaw3123314333`, `oaw3129107627`, `oaw3202207894`, `oaw4226038403`,
    `oaw4365935582`, `oaw4405075875`, `oaw4410468753`, `oaw4416999305`, `oaw7111342420`, `oaw7161806729`, `oaw7162682214`,
    `oaw7163011273`, `oaw7164999578`, `oaw7197554664`, `oaw7223242562`, `oaw7225148395`, `oaw7225174542`, `oaw7242287369`,
    `oaw7248823791`. None reports a mapped screened value that passes its unit.

---

## 4. Evidence matrix

Setting distance is PR-2.2's class at the grid horizon(s) where the effect can enter; "-" = no mapping.

| Method | Task | Horizon | Metric | Reported result | Setting distance | Locator | Excerpt (verbatim) |
| --- | --- | --- | --- | --- | --- | --- | --- |
| NN3 (GKX) | all CRSP stocks, 1987-2016 | 1 month | R2 vs zero | 0.40% | class 1 at h 21, 42 (not mapped; v1.1: an (O1) lower bound, its unit failing S2) | Table 1 | "Neural networks are the best performing nonlinear method, and the best predictor overall." |
| NN3 (GKX) | top 1,000 stocks | 1 month | R2 vs zero | 0.70% | class 0 at h 21, 42 (not mapped) | Table 1 | "break out predictability for large stocks (the top 1,000 stocks by market equity each month)" |
| LSTM (FK) | S&P 500, 1992-2015 | 1 day | hit rate, k = 10 selections | 54.3% | class 0 at h 1, 2 (not mapped; screen FAIL) | Sec. 4.1.2 | "115, 000 top and flop stocks, of which 54.3 percent are correctly classified." |
| Ensemble (KDH) | S&P 500, 2010-2015 | 1 day | annualized return after costs | -14% to -25% | class 0 at h 1, 2 (not mapped; screened PASS) | Sec. 5.3 | "All base learners and the ensemble produce negative annualized returns ranging between -14 and -25 percent p.a. after transaction costs." |
| StockGPT | US stocks, 2001-2023 | 1 day | mean daily cross-sectional adjusted R2 | 1.2% | class 1 at h 1, 2 (not mapped; screened PASS) | Table 2 | "the average cross-sectional R2 is 1.2% equivalent to a 11% cross-sectional correlation" |
| Restricted regressions (CT) | US index, 1927-2003 | 1 month | R2 vs historical mean | median 0.249% (Panel D) | class 2 at h 21, 42 (mapped 0.00249; screen FAIL; v1.1 FAIL, S2 of the median's specifications) | Table 1, Panel D | "the earnings-price ratio of 0.25% in Panel D of Table 1." |
| Random-feature ridge (KMZ) | US market, 1926-2020, volatility-standardized | 1 month | R2 vs zero; information ratio vs market | 0.6% (Table 1; the text says 1%); 0.31 a year, before costs | class 2 at h 21, 42 (not mapped; screen FAIL) | Table 1, Panel A | "In Panel A, the out-of-sample R2 is 1% per month, with a Sharpe ratio of 0.46 with an information ratio of 0.31 versus the market." |
| Random forest (CSV) | 29 DJIA stocks, 2001-2017, expanded predictor set (M_ALL; about equal to HAR on HAR's lags) | 1 day | MSE vs HAR | -9.9% | volatility (U3; screen FAIL) | Table 3 | "It delivers a 9.9% reduction in MSE against HAR." |
| Frozen-memory LMU (PLMU) | psMNIST; Mackey-Glass | - | accuracy; NRMSE | 98.49% vs LMU 97.15%; 0.044 vs 0.049 | not equities | Tables 2, 3 | "LSTM LMU Hybrid Our Model 0.059 0.049 0.045 0.044" |
| Logistic regression (Becker and Leschinski; best of 6) | 30 DJIA stocks of 1996, 2004-2017 | 1 day | sign hit rate; always-up p0 on the same rows | 51.99% against 50.86% (DM 2.14) | class 2 at h 1, 2 and 3 and not mapped since the rulings of 2026-12-11T22:32:51Z (R4: the DJIA's members of one date; R3: p0 not shown to be the training data's constant); before them class 0 at h 1, 2 (mapped 0.00126; screen FAIL per source, S1; PASS per claim; v1.1 FAIL, S2 UNCLEAR after part 3's result review, C3-1; part 3: PASS, widened k 6) | Table 3 | "Among the classifiers, the logistic regression achieves the highest hitrate with 51.99 percent, followed by the generalized additive model with 51.35 percent." |
| Five fitted models, median (Mandal) | NVIDIA and JPMorgan, 2019-2020 | 1 day | R2 against the historical mean, from reported MSEs | 0.36% (the AR(1)) | class 2 at h 1, 2 and 3 since R4 of 2026-12-11T22:32:51Z (two named stocks); before it class 0 at h 1, 2 (mapped 0.0036, computed from reported MSEs, a value under ruling (h); screened PASS; v1.1 FAIL, S3 after part 3's result review, C3-2; part 3: PASS) | Table 2 | "Over 476 out-of-sample days in 2019–2020, no model beats the zero-return forecast with statistical confidence on the pooled sample" |
| Nine classifiers, median (Wolff and Echterling) | historical S&P 500 constituents, 2002-2021 | 1 week | accuracy against the cross-sectional median (p0 1/2) | 50.61% (gradient boosting) | class 0 at h 3, 5, 10 (mapped 0.00037; screen FAIL per source, S5; PASS per claim; v1.1 PASS) | Table 2 | "Boosting 50.61%*** 50.74% 50.48%" (table cells) |
| Option-implied expected return (Martin and Wagner) | S&P 500 stocks, 1996-2014 | 30 and 91 days | R2 against each stock's historical mean | 1.40%; 4.97% | class 0 at h 21, 42 and 63 (mapped; screened PASS) | Table IX | "The data is monthly and covers S&P 500 stocks from January 1996 to October 2014." |
| News-reading model (Dehkordi et al.; pre-registered) | point-in-time S&P 500 members, January-July 2026 | after the open, 1 day | mean daily rank IC | 0.010 (t 0.82) | class 2 at h 1, 2 and 3 since R4 of 2026-12-11T22:32:51Z (the members whose news passed a learned filter); before it class 0 at h 1, 2 (mapped 0.00011; screen FAIL, S2; v1.1 FAIL, S2 UNCLEAR under ruling (i)) | Table 3 | "No model predicts the move after the open." |
| Principal components of all predictors (Neely et al.; best of 31) | US equity premium, 1966-2011 | 1 month | R2 against the historical mean | 1.79% | class 2 at h 21, 42 (mapped; screen FAIL, S2) | Table 4, Panel C | "The PC-ALL forecast thus appears to be the best-to-date out-of-sample forecast of the equity risk premium." |
| Short interest (Rapach, Ringgenberg and Zhou) | S&P 500, 1990-2014 | 1 month | R2 against the historical mean | 1.94% | class 2 at h 21, 42 (mapped; screen FAIL per source, S2 and S5; PASS per claim; v1.1 PASS) | Table 5 | "In contrast, the monthly R2OS statistic for SII is positive (1.94%) and significant according to the Clark and West (2007) statistic" |
| Tail risk (Kelly and Jiang; part 3) | US market, 1973-2010 | 1 month; 1 year | R2 against the historical mean | 0.3%; 4.5% | class 2 at h 21, 42, class 3 at h 10, 63 (mapped; v1.1 PASS) | Section 3.2, Table 5 | "At the one month, one year, three year and five year horizons, the tail risk out-of-sample R2 is 0.3%, 4.5%, 15.7% and 20.1%, versus 0.7%, 6.1%, 16.6% and 20.9% in-sample." |
| Manager sentiment index (Jiang, Lee, Martin and Zhou; part 3) | US market, 2007-2014 | 1 month | R2 against the historical mean | 8.38% | class 2 at h 21, 42, class 3 at h 10, 63 (mapped; v1.1 FAIL, S2 UNCLEAR on its 2011 lexicon after part 3's result review, C3-3; part 3: PASS) | Section 4.1, Table 9 | "The first row of Table 9 shows that the manager sentiment index SMS exhibits strong out-of-sample predictive ability for the aggregate market, with an R2OS of 8.38%." |
| SVIX, no fitted parameter (Martin; part 3) | S&P 500, 1996-2012 | 1 to 12 months | R2 against the rolling historical mean | 0.42% (1 month) to 4.86% (6 months) | class 2 at h 21, 42, 63 (mapped; v1.1 PASS) | Section III, Table II | "The rightmost column of Table II reports the values of R2OS at each horizon." |
| Point-in-time Chronos Tiny (Chen et al.; part 3; the quoted variant of five) | US equity premium, monthly origins 2001-2024 | 1 and 3 months | R2 against the expanding historical average | 3.45%; 9.26% (the five variants' median 0.29% at 1 month) | class 2 at h 21, 42, 63, class 3 at h 10 (mapped; v1.1 PASS, widened k 5; S2 passes only under the per-forecast reading p3-f, confirmed after trial builds: post hoc, Part 9) | Section 1, Table 2 | "the PIT forecast from Chronos Tiny reduces mean squared forecast error (MSFE) relative to the historical-average benchmark by 3.45% at the one-month horizon" |
| Network on technical indicators with dropout (Lee; part 3; best of 4) | S&P 500 index, monthly, 1950-2017 (out-of-sample dates not stated) | 1 month | R2 against the historical average | 1.11% | class 2 at h 21, 42, class 3 at h 10, 63 (mapped; v1.1 PASS, widened k 4) | Section 4.1.1, Table 2 | "The DNN with a dropout achieves an average predictability of 0.53% in-sample and 1.11% out-of-sample." |
| Online early-stopping network (Wong, Chan, Azizi and Xu; part 3) | all US stocks (Gu et al.'s data), 1987-2016 | 1 month | mean monthly cross-sectional Pearson IC | 4.53% | class 1 at h 21, 42, class 2 at h 10, 63 (mapped; v1.1 PASS; not widened: the proposed method) | Section 5.2, Table 4 | "Without interaction terms, OES and DNN achieve IC of 4.53 % and 3.82 %, respectively." |
| LASSO on 22 lagged features (Wang; part 3; the model the abstract names) | eleven US sector ETFs, pooled, 2024-2025 | 1 day; 22 days | R2 against the historical mean, from Table 2's RMSEs (P3-3) | -0.018%; 1.82% | class 2 at h 1, 2, 21, 42, class 3 at h 3, 10, 63 (mapped after part 3's result review, F3-1; v1.1 PASS, widened k 3) | Section 4.2, Table 2 | "At the 22-day horizon the two tests diverge sharply. LASSO attains an out-of-sample R-squared of 6.33 percent, ARIMA 4.93 percent and the historical mean 4.60 percent" |

Part 5's additions are not added as rows: each one's method, task, horizon, metric, reported result, class and excerpt
is in `catalogue.json` and `effects_tables.md`, and Part 3 lists the ones whose mapped value passes its unit.

---

## 5. The catalog's effects by (h, kind, class), ready for PR-2.2

**The re-edit to the rulings of 2026-12-11T22:32:51Z (session 8, 2026-12-12; the reading that binds, under v1.4).** The
Overtoad ruled on the readings part 5's result review listed (the log's three rows of 2026-12-11T22:32:51Z,
`reports/2026-12-03_lmu-skill-reevaluation/preregistration_phase1_log.md`; the candidate texts in
`reports/2026-12-03_lmu-skill-reevaluation/validation/prereg-v1_4-rulings/RULINGS_NEEDED.txt`), every ruling post hoc
(PR-0.5), and the pre-registration's v1.4 carries them: R1 (candidate B) in PR-2.2, a ticker's own past predicting its
return own-ticker whatever the instrument (a stock, an index, a fund), and an index's own past market-wide as well; R2
(B) in PR-5.2's S2, the membership of the cross-section a predictor is computed from, however chosen, no estimate the
input depends on; R3 (A) in PR-2.3, no constant forecast's hit rate p0 where the source shows neither the training
data's mean sign nor its majority class, unless it demeaned the target; R4 (B) in PR-2.2, class 0's stocks a
large-capitalization index's full membership over time or the broad universe's large-capitalization segment, a chosen
subset of them individual stocks of any universe (class 2). R1 and R2 reverse the review's C5-1 (with F5-14) and F5-5,
R3 confirms its C5-6, and R4 is a new coding (the review's F5-2 had kept Kwiatkowski and Chudziak at class 0). Scope
(the orchestrator's decision): v1.4's sentences carry no clause limiting them to part 5's entries and the arc codes like
entries alike, so each ruling is applied to every entry it reaches in every part. The editor
(`util/ad-hoc/2026-12-12_lmu_reeval_l1_rulings_edits.py`, from the catalog as the review left it; where a record did not
decide, two lanes read the sources: `tmp/reeval/l1/editor_s8/lanes/`) changed 221 entries. R1 gave 54 of the review's 56
part-5 effects own-ticker beside market-wide again (26 of them own-ticker only as part 5 delivered them; the other two,
sets mixing stocks with indexes, kept the two kinds C5-1 had given them, their reason now citing R1) and, applied to
like entries, coded 87 more effects on an index's, a fund's or a portfolio's own past (its own lagged returns or prices,
its own series fed to a model, or technical signals from its own prices or volume; for a median, when any specification
it is taken over does) own-ticker as well (five of them, coded cross-sectional only, market-wide as well: Feng et al.'s
technical ratings of 80 stocks and 21 ETFs, one set of long-short strategy portfolios and one median over 13 trading
systems on 16 Chinese sector ETFs), and 7 part-4 own-ticker index or fund effects market-wide as well; a valuation
ratio, sentiment, an option-implied quantity, tail risk, short interest, a macroeconomic factor, another asset's return,
the constituents' series and a realized variance used as a risk predictor are not an index's own past. R2 restored part
5's S2 PASS for Babiak et al. and Almeida et al. and, applied to like entries, passed Guo and Savickas's average
idiosyncratic variance over the 100 largest stocks and one graph model's relations, and regraded four units whose
recorded ground was a membership (one FAIL to UNCLEAR, three UNCLEAR kept on another ground the source shows). R3,
applied to like entries, left nine more hit rates unmapped (Kharitonov and Algazinov's, Pallavi's, Mostafa et al.'s
three, Aggarwal's two and Becker and Leschinski's two: each p0 an always-up rate, the evaluation rows' own up or
majority share, or a majority rule whose class the source does not say it took from the training rows, none shown to be
the training data's constant) and checked five that stay mapped (Fons et al.'s target is demeaned; Zhang's and Matsubara
et al.'s two show the training data's majority class; the January barometer, a calendar rule with no training data, is
left open). R4 re-coded Kwiatkowski and Chudziak's median rank IC and `pgc-sp-ic-1d` with part 5's 19 other chosen
subsets as individual stocks of any universe and, applied to like entries, 68 effects in 61 entries of parts 1 to 4
(named stocks, snapshots, survivors and subsets chosen by a further rule), keeping 27 effects in 21 entries class 0, a
large-capitalization index's full membership over time or the broad universe's large-capitalization segment: Fons et
al.'s, Wolff and Echterling's and Martin and Wagner's, the class-0 values PR-5.4 reads, each checked against its source
with an excerpt. The counts four ways (`determinability.json`, `rulings_s8_counts_four_ways`, computed with the build's
own functions by `util/ad-hoc/2026-12-12_lmu_reeval_l1_rulings_scenarios.py`): (i) as part 5 delivered the catalog,
PES_h,k determinable in 24 of 24 cells; (ii) as its result review edited it, 20; (iii) the rulings at part 5's scope,
24, reproducing session 8's probe; (iv) the rulings with like entries in every part, 24, every cell at class 2. From
(ii) to (iii) own-ticker h 21, 42 and 63 move from UNDETERMINED (2, 2) to class 2 ((5, 5), (5, 5), (3, 3)), market-wide
h 5 from UNDETERMINED (2, 2) to class 2 (3, 3) and market-wide h 3 from class 3 (6, 6) to class 2 (3, 3), as the
candidate texts' B counts stated, and PR-5.4 at h 1 and 2 falls from two values to one (Fons et al.'s); from (iii) to
(iv) the like entries move no cell's state and no PR-5.4 row and raise effects and groups in 14 cells (R1's in every
own-ticker cell and, through Feng et al.'s technical ratings of stocks and ETFs, in market-wide h 3 to 21; R2's, Guo and
Savickas's, in market-wide h 42 and 63), a 15th (market-wide h 2) listing one more class-3 effect; R3's and R4's like
entries move nothing. Listed for the Overtoad with the
counts under each answer and confirmed as applied at 2026-12-12T04:26:35Z (the log's two rows of that time; the candidate
texts archived as `reports/2026-12-03_lmu-skill-reevaluation/validation/prereg-v1_5-rulings/RULINGS_NEEDED.txt`), each named with what its answer not chosen would have moved: the scope (only the entries the candidate texts named gives way
(iii); every entry part 5 cataloged gives way (iii) with Haase and Neuenkirch's own-ticker and Guo and Savickas's PASS), a median over specifications only some of which take the index's own past (own-ticker h 3, 5 and 10 one effect
fewer), an index's realized variance as its own past (own-ticker h 42 and 63 one more), a statistic pooled over stocks
and index funds together read as not market-wide (Feng et al.'s: market-wide h 3, 5, 10 and 21 one effect fewer) and,
before any E5 verdict, Fons et al.'s membership (read as not shown point in time, PR-5.4 would hold no value at h 1 and
2). What part 5's additions move under v1.4 (`determinability.json`, `part5_moves`; `effects_tables.md`, "What part 5's
additions move under v1.4"): 21 cells, each at class 2 with them (from UNDETERMINED at cross-sectional h 1 and
market-wide h 5, from class 3 at market-wide h 3 and 10), and no PR-5.4 row (Kwiatkowski and Chudziak's value, which
part 5 added at h 1 and 2, is class 2).

**Determinability under v1.4, after the re-edit** (binds; counts only: the values listed are the values a median WOULD take, never their median; `determinability.json`, `pes_by_h_kind`):

| h | kind | state | effects | groups | sources counted (counted effect, R2) |
| --- | --- | --- | --- | --- | --- |
| 1 | own-ticker | class 2 | 7 | 7 | fang2026csihf fang-xgb-ic-1d (0.002016), oaw3096607841 fons-lstm-hit-1d (0.001194), oaw4416078683 kc-median8-rankic-1d (0.006356), oaw7204746876 chen-strata-rankic-1d (0.005809), oaw7224317465 zw-csi300-hitp0-1d (0.028192), oaw7242007994 cos-csi300-ric-4d (0.005231), wang2026sector wang-lasso-r2zero-1d (-0.000177) |
| 1 | cross-sectional | class 2 | 4 | 4 | oaw3096607841 fons-lstm-hit-1d (0.001194), oaw4416078683 kc-median8-rankic-1d (0.006356), oaw7204746876 chen-strata-rankic-1d (0.005809), oaw7242007994 cos-csi300-ric-4d (0.005231) |
| 1 | market-wide | class 2 | 5 | 5 | fang2026csihf fang-xgb-ic-1d (0.002016), oaw4297910699 alm26-lq-r2hm-1d (0.000250), oaw4313479078 aapv23-med64-r2hm-1d (0.005350), oaw7224317465 zw-csi300-hitp0-1d (0.028192), wang2026sector wang-lasso-r2zero-1d (-0.000177) |
| 2 | own-ticker | class 2 | 8 | 8 | fang2026csihf fang-xgb-ic-1d (0.002016), oaw3096607841 fons-lstm-hit-1d (0.001194), oaw4416078683 kc-median8-rankic-1d (0.006356), oaw7204746876 chen-strata-rankic-1d (0.005809), oaw7224317465 zw-csi300-hitp0-1d (0.028192), oaw7242007994 cos-csi300-ric-4d (0.005231), wang2026sector wang-lasso-r2zero-1d (-0.000177), we2023 we-acc-median-w (0.000367) |
| 2 | cross-sectional | class 2 | 5 | 5 | oaw3096607841 fons-lstm-hit-1d (0.001194), oaw4416078683 kc-median8-rankic-1d (0.006356), oaw7204746876 chen-strata-rankic-1d (0.005809), oaw7242007994 cos-csi300-ric-4d (0.005231), we2023 we-acc-median-w (0.000367) |
| 2 | market-wide | class 2 | 5 | 5 | fang2026csihf fang-xgb-ic-1d (0.002016), oaw4297910699 alm26-lq-r2hm-1d (0.000250), oaw4313479078 aapv23-med64-r2hm-1d (0.005350), oaw7224317465 zw-csi300-hitp0-1d (0.028192), wang2026sector wang-lasso-r2zero-1d (-0.000177) |
| 3 | own-ticker | class 2 | 8 | 8 | oaw3096607841 fons-lstm-hit-1d (0.001194), oaw3122613348 hn22-med31-r2hm-5d (-0.002610), oaw4416078683 kc-median8-rankic-1d (0.006356), oaw7204746876 chen-strata-rankic-1d (0.005809), oaw7223374977 feng-ta-rankic-5d (-0.000018), oaw7241987575 liu-arma-r2hm-5d (0.004900), oaw7242007994 cos-csi300-ric-4d (0.005231), we2023 we-acc-median-w (0.000367) |
| 3 | cross-sectional | class 2 | 6 | 6 | oaw3096607841 fons-lstm-hit-1d (0.001194), oaw4416078683 kc-median8-rankic-1d (0.006356), oaw7204746876 chen-strata-rankic-1d (0.005809), oaw7223374977 feng-ta-rankic-5d (-0.000018), oaw7242007994 cos-csi300-ric-4d (0.005231), we2023 we-acc-median-w (0.000367) |
| 3 | market-wide | class 2 | 4 | 4 | oaw3122613348 hn22-med31-r2hm-5d (-0.002610), oaw4297910699 alm26-lq-r2hm-5d (0.002050), oaw7223374977 feng-ta-rankic-5d (-0.000018), oaw7241987575 liu-arma-r2hm-5d (0.004900) |
| 5 | own-ticker | class 2 | 6 | 6 | lin2025chart lcc-all-rankic (0.002526), oaw3122613348 hn22-med31-r2hm-5d (-0.002610), oaw7223374977 feng-ta-rankic-5d (-0.000018), oaw7241987575 liu-arma-r2hm-5d (0.004900), oaw7242007994 cos-csi300-ric-4d (0.005231), we2023 we-acc-median-w (0.000367) |
| 5 | cross-sectional | class 2 | 4 | 4 | lin2025chart lcc-all-rankic (0.002526), oaw7223374977 feng-ta-rankic-5d (-0.000018), oaw7242007994 cos-csi300-ric-4d (0.005231), we2023 we-acc-median-w (0.000367) |
| 5 | market-wide | class 2 | 4 | 4 | oaw3122613348 hn22-med31-r2hm-5d (-0.002610), oaw4297910699 alm26-lq-r2hm-5d (0.002050), oaw7223374977 feng-ta-rankic-5d (-0.000018), oaw7241987575 liu-arma-r2hm-5d (0.004900) |
| 10 | own-ticker | class 2 | 7 | 7 | lin2025chart lcc-all-rankic (0.002526), oaw3015751288 wong-oes-ic-all-m (0.002052), oaw3122613348 hn22-med31-r2hm-5d (-0.002610), oaw7223374977 feng-ta-rankic-10d (0.000396), oaw7241987575 liu-arma-r2hm-5d (0.004900), oaw7242007994 cos-csi300-ric-4d (0.005231), we2023 we-acc-median-w (0.000367) |
| 10 | cross-sectional | class 2 | 6 | 6 | lin2025chart lcc-all-rankic (0.002526), mw2019 mw-r2-rx-1m (0.014000), oaw3015751288 wong-oes-ic-all-m (0.002052), oaw7223374977 feng-ta-rankic-10d (0.000396), oaw7242007994 cos-csi300-ric-4d (0.005231), we2023 we-acc-median-w (0.000367) |
| 10 | market-wide | class 2 | 5 | 5 | mw2019 mw-r2-rx-1m (0.014000), oaw3122613348 hn22-med31-r2hm-5d (-0.002610), oaw4297910699 alm26-lq-r2hm-5d (0.002050), oaw7223374977 feng-ta-rankic-10d (0.000396), oaw7241987575 liu-arma-r2hm-5d (0.004900) |
| 21 | own-ticker | class 2 | 9 | 9 | chen2026lookahead chen-chrtiny-r2hm-1m (0.034500), lin2025chart lcc-all-rankic (0.002526), oaw2193665509 bm16-tech-med14-r2hm-21d (0.004300), oaw3003243649 lee-dnn-tech-dropout-m (0.011100), oaw3015751288 wong-oes-ic-all-m (0.002052), oaw4308305283 ua22-tech-med14-r2hm-21d (0.002350), oaw7223374977 feng-ta-rankic-20d (0.001054), oaw7241987575 liu-med4-r2hm-20d (0.002000), wang2026sector wang-lasso-r2zero-22d (0.018160) |
| 21 | cross-sectional | class 2 | 4 | 4 | lin2025chart lcc-all-rankic (0.002526), mw2019 mw-r2-rx-1m (0.014000), oaw3015751288 wong-oes-ic-all-m (0.002052), oaw7223374977 feng-ta-rankic-20d (0.001054) |
| 21 | market-wide | class 2 | 20 | 18 | chen2026lookahead chen-chrtiny-r2hm-1m (0.034500), kj2014 kj-tail-r2-m (0.003000), martin2017 m17-svix-r2-1m (0.004200), mw2019 mw-r2-rx-1m (0.014000), oaw2768095610 hollstein19-med11-r2hm-21d (-0.024000), oaw2943261979 avino-dpcorr-r2hm-21d (0.021800), oaw3003243649 lee-dnn-tech-dropout-m (0.011100), oaw3093968402 gao-sins-r2os-m (0.022200), oaw3121774162 sil17-med10-r2hm-21d (0.014120), oaw3124029809 kel06-med2-r2hm-21d (0.085316), oaw3183681204 ms25-med8-r2hm-21d (0.000800), oaw4297910699 alm26-lq-r2hm-22d (0.007290), oaw4405389670 yuan-csu-r2hm-21d (0.014700), oaw7113755027 hss23-base-med105-r2hm-21d (-0.003000), oaw7153289834 babiak-sdmed10-r2hm-21d (0.031250), oaw7167892079 syy26-med10-r2hm-21d (0.017300), oaw7223374977 feng-ta-rankic-20d (0.001054), oaw7241987575 liu-med4-r2hm-20d (0.002000), rrz2016 rrz-sii-m (0.019400), wang2026sector wang-lasso-r2zero-22d (0.018160) |
| 42 | own-ticker | class 2 | 8 | 8 | chen2026lookahead chen-chrtiny-r2hm-3m (0.092600), lin2025chart lcc-all-rankic (0.002526), oaw2193665509 bm16-tech-med14-r2hm-21d (0.004300), oaw3003243649 lee-dnn-tech-dropout-m (0.011100), oaw3015751288 wong-oes-ic-all-m (0.002052), oaw4308305283 ua22-tech-med14-r2hm-21d (0.002350), oaw7241987575 liu-arma-r2hm-60d (0.001000), wang2026sector wang-lasso-r2zero-22d (0.018160) |
| 42 | cross-sectional | class 2 | 3 | 3 | lin2025chart lcc-all-rankic (0.002526), mw2019 mw-r2-rx-3m (0.049700), oaw3015751288 wong-oes-ic-all-m (0.002052) |
| 42 | market-wide | class 2 | 21 | 19 | chen2026lookahead chen-chrtiny-r2hm-3m (0.092600), kj2014 kj-tail-r2-m (0.003000), martin2017 m17-svix-r2-2m (0.011100), mw2019 mw-r2-rx-3m (0.049700), oaw2148875370 guo06-med2-r2hm-63d (0.035000), oaw2768095610 hollstein19-med11-r2hm-21d (-0.024000), oaw2943261979 avino-dpcorr-r2hm-21d (0.021800), oaw3003243649 lee-dnn-tech-dropout-m (0.011100), oaw3093968402 gao-sins-r2os-m (0.022200), oaw3121774162 sil17-med10-r2hm-21d (0.014120), oaw3124029809 kel06-med2-r2hm-21d (0.085316), oaw3183681204 ms25-med8-r2hm-63d (0.010600), oaw4283784718 cx-joint-r2os-q (0.070000), oaw4297910699 alm26-lq-r2hm-66d (0.015650), oaw4405389670 yuan-csu-r2hm-63d (0.030500), oaw7113755027 hss23-base-med105-r2hm-21d (-0.003000), oaw7153289834 babiak-sdmed10-r2hm-63d (0.062550), oaw7167892079 syy26-med10-r2hm-42d (0.031550), oaw7241987575 liu-arma-r2hm-60d (0.001000), rrz2016 rrz-sii-q (0.065400), wang2026sector wang-lasso-r2zero-22d (0.018160) |
| 63 | own-ticker | class 2 | 4 | 4 | chen2026lookahead chen-chrtiny-r2hm-3m (0.092600), lin2025chart lcc-all-rankic (0.002526), oaw3015751288 wong-oes-ic-all-m (0.002052), oaw7241987575 liu-arma-r2hm-60d (0.001000) |
| 63 | cross-sectional | class 2 | 3 | 3 | lin2025chart lcc-all-rankic (0.002526), mw2019 mw-r2-rx-3m (0.049700), oaw3015751288 wong-oes-ic-all-m (0.002052) |
| 63 | market-wide | class 2 | 12 | 11 | chen2026lookahead chen-chrtiny-r2hm-3m (0.092600), martin2017 m17-svix-r2-3m (0.014900), mw2019 mw-r2-rx-3m (0.049700), oaw2148875370 guo06-med2-r2hm-63d (0.035000), oaw3183681204 ms25-med8-r2hm-63d (0.010600), oaw4283784718 cx-joint-r2os-q (0.070000), oaw4297910699 alm26-lq-r2hm-66d (0.015650), oaw4405389670 yuan-csu-r2hm-63d (0.030500), oaw7153289834 babiak-sdmed10-r2hm-63d (0.062550), oaw7167892079 syy26-med10-r2hm-63d (0.050900), oaw7241987575 liu-arma-r2hm-60d (0.001000), rrz2016 rrz-sii-q (0.065400) |

**Part 5's result review (2026-12-11; two lanes, F5 and C5, then its editor; every change post hoc, PR-0.5).** The
table under v1.3 below carries the catalog as the review's editor edited it, a record since the re-edit above
(`util/ad-hoc/2026-12-11_lmu_reeval_l1_review5_edits.py`); part 5's counts as delivered are kept beside as a record
(`determinability.json`, `review5_counts_both_ways`, computed with the build's own functions by
`util/ad-hoc/2026-12-11_lmu_reeval_l1_review5_scenarios.py`). As delivered, PES_h,k was determinable in 24 of 24 cells;
as edited, in 20. Two changes moved a cell's state. The review coded an index's (an index fund's, an industry group's)
own past as the market-wide kind only, as `protocol.md` section 1 defines the kinds and parts 2 to 4 coded like effects (C5-1 with
F5-14: 56 part-5 effects; the two sets that mix stocks with indexes keep own-ticker as well): own-ticker h 21, 42 and 63
fell to UNDETERMINED (2, 2), and h 3, 5 and 10 lost sources and stayed class 2. Almeida et al.'s S2 was UNCLEAR under R7
(ii) and Q5 (the tail measure pools the intraday returns of an 875-stock panel whose selection rule is not stated:
F5-5): market-wide h 5 fell to UNDETERMINED (2, 2) and market-wide h 3 moved to class 3 (6, 6). Changes that move
listed values or counts but no state: Lee and Chun's, Babiak et al.'s and Iyke and Ho's S2 UNCLEAR (F5-3, F5-5, F5-6:
the market-wide cells at h 10, 21, 42 and 63 lose them); CoSTER in both kinds, its value the ten-seed mean of its
registered hypothesis (F5-7, F5-8: the cross-sectional cells at h 1 to 10 gain it); Hidaka et al.'s UK row, the source's
headline predictor (F5-9: -0.003 listed at market-wide h 21 and 42). Ito et al.'s S3 is UNCLEAR (R8: F5-1), so its unit
passes, but its hit rate and eight others are not mapped, their always-up p0 not shown to be the training data's
constant (Q2: C5-6; 249 mapped values, not 258). Kwiatkowski and Chudziak's class 0 was kept under v1.3's words (F5-2:
the part-5 protocol's P5-1 reads a chosen subset of US large caps as individual stocks of any universe, and yields to
v1.3 by its own precedence clause). Lane F5's F5-4 was not adopted: Avino et al.'s Table 5 note estimates the
linearization constant recursively. Listed for the Overtoad with the counts under each answer
(`tmp/reeval/l1/editor_p5/RULINGS_NEEDED.txt`): C5-1's reading (its opposite makes 23 cells determinable), F5-5's (21),
Q2's for Ito et al. (mapped against the always-up p0, Ito et al. would make own-ticker h 1 and 2 class 0 (3, 3)) and
F5-2's (P5-1's reading leaves one value at h 1 and 2). All four were ruled at 2026-12-11T22:32:51Z (C5-1's and F5-5's
opposites as R1's and R2's candidate B, Q2's reading as edited as R3's candidate A, P5-1's reading as R4's candidate B),
and the catalog is re-edited to them (above).

**Part 5: v1.3's reading, the reading that bound part 5 and its result review** (a record beside v1.4's above; its counts are juniper-ml#2936's outputs, before the re-edit) (the part-5 protocol, P5-1 to P5-3; `determinability.json`,
`pes_by_h_kind`, `step1_moves_part5` and `part5_moves`; `effects_tables.md`, "Determinability under v1.3" and "What part
5's additions move under v1.3"). The Overtoad ruled at 2026-12-10T22:53:54Z on the readings v0.10 listed for a ruling
(the log's rows of that time, `reports/2026-12-03_lmu-skill-reevaluation/preregistration_phase1_log.md`; the candidate
texts in `reports/2026-12-03_lmu-skill-reevaluation/validation/prereg-v1_3-rulings/RULINGS_NEEDED.txt` and, for S1 to
S10, `proposed_prereg_note_part4.txt` beside it), every ruling post hoc (PR-0.5), and v1.3 carries them: Q1 (adopted as
its candidate A) in PR-2.2's setting distance, a statistic over a cross-section mixing individual stocks with
portfolios, funds or indexes taking the farthest class any member would take; Q2 (candidate A) in PR-2.3, a hit rate's
p0 being the hit rate of the constant a no-skill model fitted to the training data forecasts; Q3 (confirmed) in PR-2.2,
a headline specification a headline at every horizon it reports and R4's same standing comparing a value with a value, a
bound with a bound and a headline with a headline, whatever their kind; Q4 (confirmed) in PR-2.2, R5 mattering only for
an even-count median of a statistic PR-2.3 does not map to itself; Q5 (confirmed) in PR-5.2's S2, the review's R7
regrades standing, with a revised value not shown available unless its vintage is and a sample-wide filter an estimate
the input depends on; Q6 (confirmed) in PR-2.2, class 1's "all US stocks" the broad universe itself. So the catalog as
part 4's result review edited it binds (Feng et al.'s class and Zhang's train-mean p0 stand), and part 4's counts as
delivered stay a record. Step 1 applied Q6 to the effects coded "all US stocks" (40 effects in 36 sources: 19 keep class
1's universe, 20 are chosen subsets re-coded as individual stocks of any universe, and 1 pools stocks with ETFs and is
coded a portfolio under Q1; `additions_part5.json`, `q6_us_all_stocks`, one line each), cataloged the sources S1 and S2
re-code, and logged S10's counts: on part 4's catalog as its review edited it, step 1 moves no cell and no PR-5.4 row
(RULINGS_NEEDED.txt expected Q6 to move no count; none moves). What part 5's additions move under v1.3 (the catalog
without part 5's entries against the full catalog): h 1, own-ticker: UNDETERMINED (2, 2) without part 5's entries, class
2 (4, 4) with them (added: oaw4416078683, oaw7242007994); h 1, cross-sectional: UNDETERMINED (2, 2) without part 5's
entries, class 2 (4, 4) with them (added: oaw4416078683, oaw7242007994); h 1, market-wide: class 2 (3, 3) without part
5's entries, class 2 (4, 4) with them (added: oaw4313479078); h 2, own-ticker: class 2 (3, 3) without part 5's entries,
class 2 (5, 5) with them (added: oaw4416078683, oaw7242007994); h 2, cross-sectional: class 2 (3, 3) without part 5's
entries, class 2 (5, 5) with them (added: oaw4416078683, oaw7242007994); h 2, market-wide: class 2 (3, 3) without part
5's entries, class 2 (4, 4) with them (added: oaw3122613348, oaw4313479078, oaw7241987575); h 3, own-ticker: class 2 (3,
3) without part 5's entries, class 2 (5, 5) with them (added: oaw4416078683, oaw7242007994); h 3, cross-sectional: class
2 (4, 4) without part 5's entries, class 2 (6, 6) with them (added: oaw4416078683, oaw7242007994); h 3, market-wide:
class 3 (3, 3) without part 5's entries, class 3 (6, 6) with them (added: oaw3122613348, oaw4313479078, oaw7241987575);
h 5, own-ticker: UNDETERMINED (2, 2) without part 5's entries, class 2 (3, 3) with them (added: oaw7242007994); h 5,
cross-sectional: class 2 (3, 3) without part 5's entries, class 2 (4, 4) with them (added: oaw7242007994); h 5,
market-wide: UNDETERMINED (0, 0) without part 5's entries, UNDETERMINED (2, 2) with them (added: oaw3122613348,
oaw7241987575); h 10, own-ticker: class 2 (3, 3) without part 5's entries, class 2 (4, 4) with them (added:
oaw7242007994); h 10, cross-sectional: class 2 (5, 5) without part 5's entries, class 2 (6, 6) with them (added:
oaw7242007994); h 10, market-wide: class 3 (8, 7) without part 5's entries, class 2 (3, 3) with them (added:
oaw2768095610, oaw2943261979, oaw3121774162, oaw3122613348, oaw3124029809, oaw3183681204, oaw4405389670, oaw7113755027,
oaw7167892079, oaw7241987575); h 21, market-wide: class 2 (8, 7) without part 5's entries, class 2 (17, 15) with them
(added: oaw2768095610, oaw2943261979, oaw3121774162, oaw3124029809, oaw3183681204, oaw4405389670, oaw7113755027,
oaw7167892079, oaw7241987575); h 42, market-wide: class 2 (9, 8) without part 5's entries, class 2 (18, 16) with them
(added: oaw2768095610, oaw2943261979, oaw3121774162, oaw3124029809, oaw3183681204, oaw4405389670, oaw7113755027,
oaw7167892079, oaw7241987575); h 63, market-wide: class 2 (5, 4) without part 5's entries, class 2 (9, 8) with them
(added: oaw2768095610, oaw2943261979, oaw3121774162, oaw3124029809, oaw3183681204, oaw4294534113, oaw4405389670,
oaw7113755027, oaw7167892079, oaw7241987575); PR-5.4: h 1: fons-lstm-hit-1d -> fons-lstm-hit-1d, kc-median8-rankic-1d; h
2: fons-lstm-hit-1d -> fons-lstm-hit-1d, kc-median8-rankic-1d.

**Determinability under v1.3, as part 5's result review edited the catalog** (bound until the re-edit, a record beside v1.4's above; way (ii) of `rulings_s8_counts_four_ways`; counts only: the values listed are the values a median WOULD take, never their median):

| h | kind | state | effects | groups | sources counted (counted effect, R2) |
| --- | --- | --- | --- | --- | --- |
| 1 | own-ticker | class 2 | 4 | 4 | oaw3096607841 fons-lstm-hit-1d (0.001194), oaw4416078683 kc-median8-rankic-1d (0.006356), oaw7204746876 chen-strata-rankic-1d (0.005809), oaw7242007994 cos-csi300-ric-4d (0.005231) |
| 1 | cross-sectional | class 2 | 4 | 4 | oaw3096607841 fons-lstm-hit-1d (0.001194), oaw4416078683 kc-median8-rankic-1d (0.006356), oaw7204746876 chen-strata-rankic-1d (0.005809), oaw7242007994 cos-csi300-ric-4d (0.005231) |
| 1 | market-wide | class 2 | 4 | 4 | fang2026csihf fang-xgb-ic-1d (0.002016), oaw4313479078 aapv23-med64-r2hm-1d (0.005350), oaw7224317465 zw-csi300-hitp0-1d (0.028192), wang2026sector wang-lasso-r2zero-1d (-0.000177) |
| 2 | own-ticker | class 2 | 5 | 5 | oaw3096607841 fons-lstm-hit-1d (0.001194), oaw4416078683 kc-median8-rankic-1d (0.006356), oaw7204746876 chen-strata-rankic-1d (0.005809), oaw7242007994 cos-csi300-ric-4d (0.005231), we2023 we-acc-median-w (0.000367) |
| 2 | cross-sectional | class 2 | 5 | 5 | oaw3096607841 fons-lstm-hit-1d (0.001194), oaw4416078683 kc-median8-rankic-1d (0.006356), oaw7204746876 chen-strata-rankic-1d (0.005809), oaw7242007994 cos-csi300-ric-4d (0.005231), we2023 we-acc-median-w (0.000367) |
| 2 | market-wide | class 2 | 4 | 4 | fang2026csihf fang-xgb-ic-1d (0.002016), oaw4313479078 aapv23-med64-r2hm-1d (0.005350), oaw7224317465 zw-csi300-hitp0-1d (0.028192), wang2026sector wang-lasso-r2zero-1d (-0.000177) |
| 3 | own-ticker | class 2 | 5 | 5 | oaw3096607841 fons-lstm-hit-1d (0.001194), oaw4416078683 kc-median8-rankic-1d (0.006356), oaw7204746876 chen-strata-rankic-1d (0.005809), oaw7242007994 cos-csi300-ric-4d (0.005231), we2023 we-acc-median-w (0.000367) |
| 3 | cross-sectional | class 2 | 6 | 6 | oaw3096607841 fons-lstm-hit-1d (0.001194), oaw4416078683 kc-median8-rankic-1d (0.006356), oaw7204746876 chen-strata-rankic-1d (0.005809), oaw7223374977 feng-ta-rankic-5d (-0.000018), oaw7242007994 cos-csi300-ric-4d (0.005231), we2023 we-acc-median-w (0.000367) |
| 3 | market-wide | class 3 | 6 | 6 | fang2026csihf fang-xgb-ic-1d (0.002016), oaw3122613348 hn22-med31-r2hm-5d (-0.002610), oaw4313479078 aapv23-med64-r2hm-1d (0.005350), oaw7224317465 zw-csi300-hitp0-1d (0.028192), oaw7241987575 liu-arma-r2hm-5d (0.004900), wang2026sector wang-lasso-r2zero-1d (-0.000177) |
| 5 | own-ticker | class 2 | 3 | 3 | lin2025chart lcc-all-rankic (0.002526), oaw7242007994 cos-csi300-ric-4d (0.005231), we2023 we-acc-median-w (0.000367) |
| 5 | cross-sectional | class 2 | 4 | 4 | lin2025chart lcc-all-rankic (0.002526), oaw7223374977 feng-ta-rankic-5d (-0.000018), oaw7242007994 cos-csi300-ric-4d (0.005231), we2023 we-acc-median-w (0.000367) |
| 5 | market-wide | UNDETERMINED | 2 | 2 | oaw3122613348 hn22-med31-r2hm-5d (-0.002610), oaw7241987575 liu-arma-r2hm-5d (0.004900) |
| 10 | own-ticker | class 2 | 4 | 4 | lin2025chart lcc-all-rankic (0.002526), oaw3015751288 wong-oes-ic-all-m (0.002052), oaw7242007994 cos-csi300-ric-4d (0.005231), we2023 we-acc-median-w (0.000367) |
| 10 | cross-sectional | class 2 | 6 | 6 | lin2025chart lcc-all-rankic (0.002526), mw2019 mw-r2-rx-1m (0.014000), oaw3015751288 wong-oes-ic-all-m (0.002052), oaw7223374977 feng-ta-rankic-10d (0.000396), oaw7242007994 cos-csi300-ric-4d (0.005231), we2023 we-acc-median-w (0.000367) |
| 10 | market-wide | class 2 | 3 | 3 | mw2019 mw-r2-rx-1m (0.014000), oaw3122613348 hn22-med31-r2hm-5d (-0.002610), oaw7241987575 liu-arma-r2hm-5d (0.004900) |
| 21 | own-ticker | UNDETERMINED | 2 | 2 | lin2025chart lcc-all-rankic (0.002526), oaw3015751288 wong-oes-ic-all-m (0.002052) |
| 21 | cross-sectional | class 2 | 4 | 4 | lin2025chart lcc-all-rankic (0.002526), mw2019 mw-r2-rx-1m (0.014000), oaw3015751288 wong-oes-ic-all-m (0.002052), oaw7223374977 feng-ta-rankic-20d (0.001054) |
| 21 | market-wide | class 2 | 17 | 15 | chen2026lookahead chen-chrtiny-r2hm-1m (0.034500), kj2014 kj-tail-r2-m (0.003000), martin2017 m17-svix-r2-1m (0.004200), mw2019 mw-r2-rx-1m (0.014000), oaw2768095610 hollstein19-med11-r2hm-21d (-0.024000), oaw2943261979 avino-dpcorr-r2hm-21d (0.021800), oaw3003243649 lee-dnn-tech-dropout-m (0.011100), oaw3093968402 gao-sins-r2os-m (0.022200), oaw3121774162 sil17-med10-r2hm-21d (0.014120), oaw3124029809 kel06-med2-r2hm-21d (0.085316), oaw3183681204 ms25-med8-r2hm-21d (0.000800), oaw4405389670 yuan-csu-r2hm-21d (0.014700), oaw7113755027 hss23-base-med105-r2hm-21d (-0.003000), oaw7167892079 syy26-med10-r2hm-21d (0.017300), oaw7241987575 liu-med4-r2hm-20d (0.002000), rrz2016 rrz-sii-m (0.019400), wang2026sector wang-lasso-r2zero-22d (0.018160) |
| 42 | own-ticker | UNDETERMINED | 2 | 2 | lin2025chart lcc-all-rankic (0.002526), oaw3015751288 wong-oes-ic-all-m (0.002052) |
| 42 | cross-sectional | class 2 | 3 | 3 | lin2025chart lcc-all-rankic (0.002526), mw2019 mw-r2-rx-3m (0.049700), oaw3015751288 wong-oes-ic-all-m (0.002052) |
| 42 | market-wide | class 2 | 18 | 16 | chen2026lookahead chen-chrtiny-r2hm-3m (0.092600), kj2014 kj-tail-r2-m (0.003000), martin2017 m17-svix-r2-2m (0.011100), mw2019 mw-r2-rx-3m (0.049700), oaw2768095610 hollstein19-med11-r2hm-21d (-0.024000), oaw2943261979 avino-dpcorr-r2hm-21d (0.021800), oaw3003243649 lee-dnn-tech-dropout-m (0.011100), oaw3093968402 gao-sins-r2os-m (0.022200), oaw3121774162 sil17-med10-r2hm-21d (0.014120), oaw3124029809 kel06-med2-r2hm-21d (0.085316), oaw3183681204 ms25-med8-r2hm-63d (0.010600), oaw4283784718 cx-joint-r2os-q (0.070000), oaw4405389670 yuan-csu-r2hm-63d (0.030500), oaw7113755027 hss23-base-med105-r2hm-21d (-0.003000), oaw7167892079 syy26-med10-r2hm-42d (0.031550), oaw7241987575 liu-arma-r2hm-60d (0.001000), rrz2016 rrz-sii-q (0.065400), wang2026sector wang-lasso-r2zero-22d (0.018160) |
| 63 | own-ticker | UNDETERMINED | 2 | 2 | lin2025chart lcc-all-rankic (0.002526), oaw3015751288 wong-oes-ic-all-m (0.002052) |
| 63 | cross-sectional | class 2 | 3 | 3 | lin2025chart lcc-all-rankic (0.002526), mw2019 mw-r2-rx-3m (0.049700), oaw3015751288 wong-oes-ic-all-m (0.002052) |
| 63 | market-wide | class 2 | 9 | 8 | chen2026lookahead chen-chrtiny-r2hm-3m (0.092600), martin2017 m17-svix-r2-3m (0.014900), mw2019 mw-r2-rx-3m (0.049700), oaw3183681204 ms25-med8-r2hm-63d (0.010600), oaw4283784718 cx-joint-r2os-q (0.070000), oaw4405389670 yuan-csu-r2hm-63d (0.030500), oaw7167892079 syy26-med10-r2hm-63d (0.050900), oaw7241987575 liu-arma-r2hm-60d (0.001000), rrz2016 rrz-sii-q (0.065400) |

**Part 4: v1.2's reading, the reading that bound part 4** (a record beside v1.3's above) (the part-4 protocol, P4-1 to P4-5; `determinability.json`,
`pes_by_h_kind`, `r4_r5_against_part3_as_edited` and `part4_moves`; `effects_tables.md`, "Determinability under v1.2"
and "R4 and R5 against part 3's as-edited tables"). The Overtoad ruled at 2026-12-08T04:30:09Z on every reading v0.8 had
listed for a ruling (the log's rows of that time,
`reports/2026-12-03_lmu-skill-reevaluation/preregistration_phase1_log.md`; the candidate texts in
`reports/2026-12-03_lmu-skill-reevaluation/validation/prereg-v1_2-rulings/RULINGS_NEEDED.txt`), each as its candidate A
(post hoc, PR-0.5), and v1.2 carries them: R1 (p3-a) and R7 in PR-5.2's S2; R2 (p3-f) in S1 and S2; R6 in S2; R8 in S3;
R3 (p3-g) and R12 (p3-c) in PR-2.3; R4, R5, R9 and R11 (p3-b) in PR-2.2; R10 in PR-5.6's claim discipline; and the
stopping rule scoped in PR-5.6 (PR-0.7 (21)). R1, R2 and R6 to R12 confirm the catalog as part 3's review left it:
Campbell and Thompson's and Welch and Goyal's medians stay out, Chen et al.'s per-forecast S2 stands, Jiang, Lee, Martin
and Zhou's lexicon fails S2, Becker and Leschinski's S2 and Mandal's S3 stay as the review graded them, Upadhyay's H9 is
not a headline, and the reposted copies stay admitted, so part 3's as-edited cells are both v1.1's record and the
starting point of v1.2's. R3 maps no entry part 3 cataloged (Wang's R2 values come from printed RMSEs, P3-3); among part
4's entries it maps `amofa-median5-r2hm-1d` [oaw7242853076], each computed by the build in two forms that agree to 1e-12
(P4-3).

R4 and R5, applied in the build, change which values count and no cell's state. Part 3's reading re-run on part 3's
catalog reproduces part 3's committed as-edited `determinability.json`: yes, every cell and every PR-5.4 row. Read under
v1.2 on the same catalog, the cells whose state (class, effects, groups) or eligible sources change: none. Where a
counted effect or its value changes:

| cell | source | part 3's counted effect (R2) | v1.2's counted effect (R2) | rule | eligible |
| --- | --- | --- | --- | --- | --- |
| h 1, own-ticker | pallavi2022sp500 | pal-med4-hitp0-1d (-0.007151) | pal-med4-hitp0-1d (-0.007158) | R5 | no |
| h 1, market-wide | upadhyay2026 | upa-median2-ic-d (0.001934) | upa-median2-ic-d (0.006808) | R5 | no |
| h 2, own-ticker | pallavi2022sp500 | pal-med4-hitp0-1d (-0.007151) | pal-med4-hitp0-1d (-0.007158) | R5 | no |
| h 2, market-wide | upadhyay2026 | upa-median2-ic-d (0.001934) | upa-median2-ic-d (0.006808) | R5 | no |
| h 3, own-ticker | pallavi2022sp500 | pal-med4-hitp0-1d (-0.007151) | pal-med4-hitp0-1d (-0.007158) | R5 | no |
| h 3, market-wide | upadhyay2026 | upa-median2-ic-d (0.001934) | upa-median2-ic-d (0.006808) | R5 | no |
| h 42, cross-sectional | mw2019 | mw-r2-rx-1m (0.014000) | mw-r2-rx-3m (0.049700) | R4 | yes |
| h 42, market-wide | martin2017 | m17-svix-r2-1m (0.004200) | m17-svix-r2-2m (0.011100) | R4 | yes |
| h 42, market-wide | ptv2014 | ptv-constrained-median32-m (0.001650) | ptv-constrained-median30-q (0.006800) | R4 | no |
| h 42, market-wide | chen2026lookahead | chen-chrtiny-r2hm-1m (0.034500) | chen-chrtiny-r2hm-3m (0.092600) | R4 | yes |
| h 42, market-wide | gwz2024 | gwz-median37-m (-0.002000) | gwz-median5-q (0.000700) | R4 | no |
| h 42, market-wide | rrz2016 | rrz-sii-m (0.019400) | rrz-sii-q (0.065400) | R4 | yes |
| h 42, market-wide | mw2019 | mw-r2-rx-1m (0.014000) | mw-r2-rx-3m (0.049700) | R4 | yes |
| h 63, market-wide | martin2017 | m17-svix-r2-2m (0.011100) | m17-svix-r2-3m (0.014900) | R4 | yes |

R4 counts the nearer-horizon effect at h 42 (Martin's two-month, Martin and Wagner's 91-day, Chen et al.'s three-month
and Rapach, Ringgenberg and Zhou's quarterly R2, each in place of a one-month R2; two ineligible sources likewise) and
at h 63 (Martin's three-month R2 in place of his two-month); R5 moves three values, none of them an eligible counted
value: `pal-med4-hitp0-1d` (pallavi2022sp500) -0.00715121 to -0.00715824; `upa-median2-ic-d` (upadhyay2026) 0.00193413
to 0.00680759; `bl-median6-hr-d` (becker2018) 1.19422e-05 to 1.44095e-05. Among part 4's own entries, R4 also chooses
between two effects of one standing and class: Feng et al.'s 10-day rank IC over their 5-day one at h 10 cross-sectional
(catalog order would take the 5-day; the result review's C4-10), and Mariani et al.'s three-month accuracy over their
one-month one at h 42 and 63, own-ticker and cross-sectional (neither is mapped, and their unit fails). What part 4's
additions move under v1.2, in the catalog as the result review edited it: h 1, own-ticker: UNDETERMINED (0, 0) without
part 4's entries, UNDETERMINED (2, 2) with them (added: oaw3096607841, oaw7204746876); h 1, cross-sectional:
UNDETERMINED (0, 0) without part 4's entries, UNDETERMINED (2, 2) with them (added: oaw3096607841, oaw7204746876); h 1,
market-wide: UNDETERMINED (2, 2) without part 4's entries, class 2 (3, 3) with them (added: oaw7224317465); h 2,
own-ticker: UNDETERMINED (1, 1) without part 4's entries, class 2 (3, 3) with them (added: oaw3096607841,
oaw7204746876); h 2, cross-sectional: UNDETERMINED (1, 1) without part 4's entries, class 2 (3, 3) with them (added:
oaw3096607841, oaw7204746876, oaw7223374977); h 2, market-wide: UNDETERMINED (2, 2) without part 4's entries, class 2
(3, 3) with them (added: oaw7224317465); h 3, own-ticker: UNDETERMINED (1, 1) without part 4's entries, class 2 (3, 3)
with them (added: oaw3096607841, oaw7204746876); h 3, cross-sectional: UNDETERMINED (1, 1) without part 4's entries,
class 2 (4, 4) with them (added: oaw3096607841, oaw7204746876, oaw7223374977); h 3, market-wide: UNDETERMINED (2, 2)
without part 4's entries, class 3 (3, 3) with them (added: oaw7224317465); h 5, own-ticker: UNDETERMINED (1, 1) without
part 4's entries, UNDETERMINED (2, 2) with them (added: lin2025chart); h 5, cross-sectional: UNDETERMINED (1, 1) without
part 4's entries, class 2 (3, 3) with them (added: lin2025chart, oaw7223374977); h 10, own-ticker: UNDETERMINED (2, 2)
without part 4's entries, class 2 (3, 3) with them (added: lin2025chart); h 10, cross-sectional: class 2 (3, 3) without
part 4's entries, class 2 (5, 5) with them (added: lin2025chart, oaw7223374977); h 10, market-wide: class 3 (7, 6)
without part 4's entries, class 3 (8, 7) with them (added: oaw3093968402); h 21, own-ticker: UNDETERMINED (1, 1) without
part 4's entries, UNDETERMINED (2, 2) with them (added: lin2025chart); h 21, cross-sectional: UNDETERMINED (2, 2)
without part 4's entries, class 2 (4, 4) with them (added: lin2025chart, oaw7223374977); h 21, market-wide: class 2 (7,
6) without part 4's entries, class 2 (8, 7) with them (added: oaw3093968402, oaw4283784718); h 42, own-ticker:
UNDETERMINED (1, 1) without part 4's entries, UNDETERMINED (2, 2) with them (added: lin2025chart); h 42,
cross-sectional: UNDETERMINED (2, 2) without part 4's entries, class 2 (3, 3) with them (added: lin2025chart,
oaw7223374977); h 42, market-wide: class 2 (7, 6) without part 4's entries, class 2 (9, 8) with them (added:
oaw3093968402, oaw4283784718); h 63, own-ticker: UNDETERMINED (1, 1) without part 4's entries, UNDETERMINED (2, 2) with
them (added: lin2025chart); h 63, cross-sectional: UNDETERMINED (2, 2) without part 4's entries, class 2 (3, 3) with
them (added: lin2025chart, oaw7223374977); h 63, market-wide: class 2 (4, 3) without part 4's entries, class 2 (5, 4)
with them (added: bk2010, oaw3093968402, oaw3121403382, oaw3212540499, oaw4283784718, oaw7222072057); PR-5.4: h 1: none
-> fons-lstm-hit-1d; h 2: none -> fons-lstm-hit-1d.

**The result review of part 4** (2026-12-10; Validation record, "Result review, part 4"). Its editor changed grades,
kinds, a setting class, a headline flag, a mapping and an author list in ten of part 4's entries, and provenance
records, identifiers and reasons that move no count in 28 more (one of them part 3's), every change post hoc (PR-0.5:
`util/ad-hoc/2026-12-10_lmu_reeval_l1_review4_edits.py`; each entry's `review4_edits`; `additions_part4.json`,
`result_review_p4_changes`). The tables of this Part and of Part 6 are the catalog as the review edited it; part 4's
counts as delivered are a record (`determinability.json`, `review4_counts_both_ways`, computed with the build's own
functions by `util/ad-hoc/2026-12-10_lmu_reeval_l1_review4_scenarios.py`). Each change, and what it moves alone against
part 4's catalog as delivered:

- Stockformer [oaw4390897246] fails S1: its Section 5.4 screens the 360 input factors by their mean IC over each
  sub-dataset and drops every factor below 0.02, and its worked example is the period May 9 to August 2, 2023, which its
  Table 11 calls the test dataset (claims maxue-c2 and maxue-c3); its S2 is UNCLEAR too, the adjacency matrix's
  estimation window not being stated (ruling R7 (ii); C4-1). Alone, h 1 cross-sectional goes from class 2 (3, 3) to
  UNDETERMINED (2, 2), h 2 and 3 own-ticker from class 2 (3, 3) to UNDETERMINED (2, 2), and h 2 and 3 cross-sectional
  from (5, 5) to (4, 4).
- Fons et al.'s LSTM [oaw3096607841] and Lin et al.'s chart network [lin2025chart] predict from each stock's own past
  prices, so each enters the own-ticker kind as well as the cross-sectional one (PR-2.2: a specification enters every kind
  its predictors belong to), as the catalog codes Fischer and Krauss [fk2018], whose design Fons et al. follow, Krauss,
  Do and Huck [kdh2017], Stockformer and STRATA [oaw7204746876] (C4-2). Fons et al. alone make h 1 own-ticker
  determinable at class 2 (3, 3) and raise h 2 and 3 own-ticker to (4, 4); Lin et al. alone make h 10 own-ticker
  determinable at class 2 (3, 3) and raise h 5, 21, 42 and 63 own-ticker from (1, 1) to (2, 2). The review could not
  re-fetch Lin et al. (its one admitted route failed TLS for lane F4), so that entry's excerpts and its rank IC of 0.048
  rest on the line's own fetch.
- Feng et al.'s live ratings [oaw7223374977] score 80 US stocks, which the source neither names nor sizes, and 21 ETFs
  (claims feng-c4 to feng-c6), which `protocol.md`'s class table does not place in class 1. The edited catalog codes the
  cross-section as its funds are coded: class 2 within a factor 2, class 3 within a factor 4 (F4-3, C4-3; a reading put to
  the Overtoad, with the stocks-only and "anything else" readings: Part 9). Alone, h 21 cross-sectional goes from class
  1 (3, 3) to class 2 (4, 4), h 2 cross-sectional from (5, 5) to (4, 4), h 42 and 63 cross-sectional from (4, 4) to
  (3, 3), and PR-5.4 sees one value from one group at h 3, 5 and 10 (not two) and two from two groups at h 21 (not three).
  Its 20-day t of 1.2 moves into the schema's numeric field (C4-13), which PR-5.4 reads only at class 0 or 1.
- Liu's [oaw4403341513], Scholz's [oaw4289521096] and Cakmakli and van Dijk's [oaw2107094664] S2 grades are UNCLEAR under
  ruling R7, a stated one-period lag alone showing neither the time stamp nor the estimation window (F4-2, C4-4, F4-5;
  and F4-6, read from R7's text: a revised panel and a whole-sample outlier screen). Liu's and Cakmakli and van Dijk's
  each move h 10 and 21 market-wide from (10, 9) to (9, 8) and h 42 from (11, 10) to (10, 9); Scholz's, at class 3
  outside h 63's class-2 pool, moves no count. No state changes.
- Chue and Xu's quarterly effect [oaw4283784718: cx-joint-r2os-q] is a headline, the headline joint model at one quarter
  (F4-4): h 63 market-wide goes from class 2 (4, 3) to class 2 (5, 4), the quarterly R2 counted at class 2 in place of
  the annual one at class 3.
- Zhang's CSI 300 hit rate [oaw7224317465: zw-csi300-hitp0-1d] is mapped against its constant forecast's hit rate taken
  as the train-mean forecast's, always down (down days are the majority in training and test; the training period's
  cumulative return is -26.92%: claims zw-c3, zw-c7 and zw-c8): p0 0.5083, not the always-up 0.4917, and its R2 0.028192,
  not 0.047989 (F4-1, C4-11; a reading put to the Overtoad, Part 9). No count moves; the value listed at h 1, 2 and 3
  market-wide does.

Together, with Antolín-Díaz et al.'s fuller author list (F4-7), which moves no count: PES_h,k is determinable in 17 of
24 cells, as part 4 delivered them, but not the same 17 (h 1 cross-sectional is UNDETERMINED (2, 2); h 10 own-ticker is
determinable at class 2 (3, 3)); h 21 cross-sectional is determinable at class 2 (4, 4), not class 1 (3, 3); and
PR-5.4 sees one value from one group at h 3, 5 and 10 and two from two groups at h 21.

**Determinability under v1.2** (bound part 4, a record beside v1.3's; in the catalog as part 4's result review edited it; counts only: the values
listed are those a PES median would take at the class found, or at class 3 where the cell is UNDETERMINED, never their
median; PR-0.4). Part 4's counts as delivered, and what each review change and each reading put to the Overtoad moves,
are in `determinability.json`, `review4_counts_both_ways`:

| h | kind | v1.2 (binds): state | sources counted (class; R2 listed, never a median) |
| --- | --- | --- | --- |
| 1 | own-ticker | UNDETERMINED: 2 effects, 2 groups | oaw3096607841 (0; 0.001194), oaw7204746876 (2; 0.005809) |
| 2 | own-ticker | class 2: 3 effects, 3 groups | oaw3096607841 (0; 0.001194), oaw7204746876 (2; 0.005809), we2023 (2; 0.000367) |
| 3 | own-ticker | class 2: 3 effects, 3 groups | oaw3096607841 (2; 0.001194), oaw7204746876 (2; 0.005809), we2023 (0; 0.000367) |
| 5 | own-ticker | UNDETERMINED: 2 effects, 2 groups | lin2025chart (2; 0.002526), we2023 (0; 0.000367) |
| 10 | own-ticker | class 2: 3 effects, 3 groups | lin2025chart (2; 0.002526), oaw3015751288 (2; 0.002052), we2023 (0; 0.000367) |
| 21 | own-ticker | UNDETERMINED: 2 effects, 2 groups | lin2025chart (2; 0.002526), oaw3015751288 (1; 0.002052) |
| 42 | own-ticker | UNDETERMINED: 2 effects, 2 groups | lin2025chart (2; 0.002526), oaw3015751288 (1; 0.002052) |
| 63 | own-ticker | UNDETERMINED: 2 effects, 2 groups | lin2025chart (2; 0.002526), oaw3015751288 (2; 0.002052) |
| 1 | cross-sectional | UNDETERMINED: 2 effects, 2 groups | oaw3096607841 (0; 0.001194), oaw7204746876 (2; 0.005809) |
| 2 | cross-sectional | class 2: 3 effects, 3 groups | oaw3096607841 (0; 0.001194), oaw7204746876 (2; 0.005809), oaw7223374977 (3), we2023 (2; 0.000367) |
| 3 | cross-sectional | class 2: 4 effects, 4 groups | oaw3096607841 (2; 0.001194), oaw7204746876 (2; 0.005809), oaw7223374977 (2; -0.000018), we2023 (0; 0.000367) |
| 5 | cross-sectional | class 2: 3 effects, 3 groups | lin2025chart (2; 0.002526), oaw7223374977 (2; -0.000018), we2023 (0; 0.000367) |
| 10 | cross-sectional | class 2: 5 effects, 5 groups | lin2025chart (2; 0.002526), mw2019 (2; 0.014000), oaw3015751288 (2; 0.002052), oaw7223374977 (2; 0.000396), we2023 (0; 0.000367) |
| 21 | cross-sectional | class 2: 4 effects, 4 groups | lin2025chart (2; 0.002526), mw2019 (0; 0.014000), oaw3015751288 (1; 0.002052), oaw7223374977 (2; 0.001054) |
| 42 | cross-sectional | class 2: 3 effects, 3 groups | lin2025chart (2; 0.002526), mw2019 (0; 0.049700), oaw3015751288 (1; 0.002052), oaw7223374977 (3) |
| 63 | cross-sectional | class 2: 3 effects, 3 groups | lin2025chart (2; 0.002526), mw2019 (0; 0.049700), oaw3015751288 (2; 0.002052), oaw7223374977 (3) |
| 1 | market-wide | class 2: 3 effects, 3 groups | fang2026csihf (2; 0.002016), oaw7224317465 (2; 0.028192), wang2026sector (2; -0.000177) |
| 2 | market-wide | class 2: 3 effects, 3 groups | fang2026csihf (2; 0.002016), oaw7224317465 (2; 0.028192), wang2026sector (2; -0.000177) |
| 3 | market-wide | class 3: 3 effects, 3 groups | fang2026csihf (3; 0.002016), oaw7224317465 (3; 0.028192), wang2026sector (3; -0.000177) |
| 5 | market-wide | UNDETERMINED: none | none |
| 10 | market-wide | class 3: 8 effects, 7 groups | chen2026lookahead (3; 0.034500), kj2014 (3; 0.003000), martin2017 (3; 0.004200), mw2019 (2; 0.014000), oaw3003243649 (3; 0.011100), oaw3093968402 (3; 0.022200), rrz2016 (3; 0.019400), wang2026sector (3; 0.018160) |
| 21 | market-wide | class 2: 8 effects, 7 groups | chen2026lookahead (2; 0.034500), kj2014 (2; 0.003000), martin2017 (2; 0.004200), mw2019 (0; 0.014000), oaw3003243649 (2; 0.011100), oaw3093968402 (2; 0.022200), oaw4283784718 (3), rrz2016 (2; 0.019400), wang2026sector (2; 0.018160) |
| 42 | market-wide | class 2: 9 effects, 8 groups | chen2026lookahead (2; 0.092600), kj2014 (2; 0.003000), martin2017 (2; 0.011100), mw2019 (0; 0.049700), oaw3003243649 (2; 0.011100), oaw3093968402 (2; 0.022200), oaw4283784718 (2; 0.070000), rrz2016 (2; 0.065400), wang2026sector (2; 0.018160) |
| 63 | market-wide | class 2: 5 effects, 4 groups | bk2010 (3), chen2026lookahead (2; 0.092600), kj2014 (3), martin2017 (2; 0.014900), mw2019 (0; 0.049700), oaw3003243649 (3), oaw3093968402 (3), oaw3121403382 (3), oaw3212540499 (3), oaw4283784718 (2; 0.070000), oaw7222072057 (3), rrz2016 (2; 0.065400), wang2026sector (3) |

Part 3's as-edited column below ("v1.1 as edited") is the record these counts are compared with; part 3's counts as
delivered and part 2's readings stay records beside it.

**Part 3: the catalog regraded under v1.1, the reading that bound part 3** (a record; the catalog as its review left it binds: R7 to R10) (the part-3 protocol, P3-1 to P3-7;
`util/ad-hoc/2026-12-07_lmu_reeval_l1_part3_regrade.py`; every change in `regrade_part3.json`). Every entry part 2 had
screened (41), and the three RQ8 sources of item 5, now carry `screen_v11`: units, each a counted specification and the
claim its effect rests on, graded S1, S2 and S5, beside the source's one S3 and S4. A unit passes on its five grades
(no FAIL, at most one UNCLEAR, S1 and S2 PASS), and an effect is eligible only through its own unit. PR-2.2's one
effect per source per (h, kind) is chosen first (a value PR-2.3 maps, then an (O1) bound, then the headline, then the
nearest class) and screened second, so a passing specification of a source is never substituted for its failing
counted one: Neely, Rapach, Tu and Zhou's counted effect is their headline PC-ALL (S2 UNCLEAR), and their price-only
PC-TECH, which would pass, does not count. The 44 entries hold 53 units, 17 of which pass after the result review (20
as part 3 delivered them): 13 sources pass in every unit (15), three in some (Corsi's HAR comparison with the AR models,
the M6 report's forecasting-accuracy unit and Rahimikia et al.'s CatBoost unit), 28 in none (26), and the three reviews
are discovery only; the review's C3-1 and C3-2 fail Becker and Leschinski's two units and Mandal's one. Part 3's new
entries were graded the same way by the forks as they cataloged them: 64 sources screened in 80 units, 19 passing (20
as delivered; C3-3 fails Jiang, Lee, Martin and Zhou's), 15 sources passing in every unit (16; `prisma.json`,
`eligibility_and_inclusion.screen_v11`, counts all 108 screened sources: 133 units, 36 passing, 40 as delivered).

Against part 2's per-claim column, the reading the Overtoad ruled at 2026-12-04T07:21:04Z, the regrade changes the
eligibility of two effects, and both changes come from P3-1's rule for a median:

- **Campbell and Thompson** (`ct-panelD-median-m`) and **Welch and Goyal** (`wg-median15-m`) leave every pool. Neither
  source names a headline, so PR-2.2 counts the median over its reported specifications (Panel D's 15 predictors;
  Panel A's 15 specifications), and the counted specification of a median is every specification it is taken over
  (P3-1). Those include the accounting predictors (earnings, dividends, book values; for Welch and Goyal, e/p, d/e, the
  kitchen sink and the model-selection forecast, claim wg-c6) whose publication lags the fetched texts do not state, so
  the worst S2 among them is UNCLEAR and the unit fails (S2 must be PASS). Part 2's per-claim column graded their S2
  PASS on the price-based specifications alone ("the counted effect would be the median over the specifications that
  pass (not recomputed: counts only)") while it counted the median over all of them: the screen read one set of
  specifications and the count another. The Overtoad adopted ruling (k2) as reading S2 per specification "as in the
  counts the Overtoad was shown" (the log's row of 2026-12-05T10:01:10Z), and those counts held both medians in the
  market-wide pools: P3-1's reading, though v1.1's text supports it ("S2 the inputs of the counted specification"),
  reverses that part of what the Overtoad was shown, so p3-a is listed for a ruling before any PES value (Part 9; the
  result review's C3-7). The other per-claim passes stand: Rapach, Ringgenberg and Zhou's counted
  specification is the short-interest index alone, whose inputs were public (claim rrz-c3), and Wolff and Echterling's
  and Martin and Wagner's units pass as part 2's per-claim column had them. Becker and Leschinski's and Mandal's passed
  under part 3's grades too, until the result review regraded them as like sources are graded (C3-1, C3-2: below).

The other rulings change grades or fields but move no part-1 or part-2 effect into or out of a pool:

- **(i), pretrained models (P3-5).** Dehkordi et al.'s S2 stays UNCLEAR (their base models were released after the
  January-July 2026 test and their training data are undisclosed). Brini et al.'s concern moves from S1 to S2 (UNCLEAR:
  the source says exact pretraining cut-offs are not published), and the source still fails S3. Goel et al. now fail
  S2: the pre-trained TimesFM's corpus runs to November 2023 (two claims added to `timesfm2024`: Google Trends 2007 to
  2022, Wikipedia pageviews January 2012 to November 2023), into the test blocks of their 2000-2021 sample. Rahimikia et
  al.'s zero-shot Chronos unit is UNCLEAR on S2, their counted CatBoost unit PASS. Mandal's sentiment model, VADER, a
  lexicon published in 2014, passes (and Jiang, Lee, Martin and Zhou's Loughran and McDonald lexicon of 2011, graded the
  same way by the result review, does not: C3-3; whether a lexicon is a pretrained model at all is listed for the
  Overtoad, Part 9). Lopez-Lira and Tang's and Glasserman and Lin's language models' cut-off (September
  2021, before each sample) moves from S1 to S2, PASS; Lopez-Lira and Tang's unit still fails S5, its counted effect
  being the long-short return before costs (part 2's per-claim column had read it as a statistical claim).
- **(h), R2 computed from reported losses (P3-3).** Mandal's and Welch and Goyal's R2 values are values under v1.1, each
  recomputed by the build from the losses recorded in the entry (`h_arithmetic`), by two algebraic forms that agree to
  1e-12; no other part-1 or part-2 return source reports both losses without the R2. Among part 3's entries, Wang
  (2026) prints both RMSEs (Table 2), and the result review mapped its two effects so (F3-1; lane F3's sweep of every
  source with an unmapped effect found no other).
- **(O1), an R2 against a zero forecast (P3-4).** Gu, Kelly and Xiu's all-stocks NN3 R2 (0.40% a month) becomes a lower
  bound, class 1 at h 21 and 42: the source reports that against historical mean returns "the out-of-sample monthly R2
  of all methods rises by roughly three percentage points" (gkx-c1). Its Top 1000 figure stays unmapped: that statement
  concerns the full sample, and large stocks' longer histories make the historical mean less noisy, so it does not
  cover the subsample. The bound is not eligible, though: re-examined under P3-1, NN3's inputs include eight Welch and
  Goyal macroeconomic predictors (the earnings-price and book-to-market ratios among them) whose publication lags the
  source does not state, so its S2 is UNCLEAR, graded as every other source built on the Goyal-Welch data, and its unit
  fails. Part 2 had graded the source's S2 PASS on its characteristics' stated lags alone; the regrade's first run copied
  that grade, and it was corrected at 2026-12-07T23:51:00Z, after a trial build had shown the bound counted (recorded with
  its time in the entry's `part3_edits` and in `regrade_part3.json`; three S2 grades of part 3's own entries (Yae and Luo, Laguerre, Nyberg and Pönkä) and the kinds of seven index
  or portfolio effects were also changed after a trial build had been read, and Chen et al.'s per-forecast S2 reading
  was confirmed then, all post hoc: Part 9). Kelly, Malamud and Zhou, Fieberg et al. and Rahimikia et al. report no historical-mean loss on the same rows, so
  their R2 values against zero stay unmapped. (Fieberg et al.'s recorded value is the best of eight models, not the
  median PR-2.2 asks for, 0.425% by L1's arithmetic: unmapped, so no count moves.)
- **(g), the widening (P3-2).** Becker and Leschinski's best of six classifiers was chosen after the 2004-2017 hit rates
  were read and is widened over k 6 (its units fail S2 since the result review's C3-1, so no eligible class-0 or
  class-1 value is now a widened headline); Dehkordi et al.'s pre-registered primary is not widened. The index headlines chosen
  after their results (Neely et al.'s PC-ALL, k 31; Kelly and Pruitt's 100-portfolio set, k 3; Babiak and Barunik's
  LSTM, k 8) would be widened, but they are class 2 or 3, which PR-5.4 does not read, and each fails S2 anyway; Rapach,
  Ringgenberg and Zhou's short-interest index, the source's one proposed predictor, is not a headline chosen among
  several. Gu, Kelly and Xiu's NN3 (the best of 13) carries k 13 on its bound.
- **(l), author identity (P3-6).** The 26 part-1 and part-2 sources with an effect record now list each author's full
  name and ORCID with its basis (the paper, Crossref or OpenAlex; checked against the source's first pages), and groups
  are counted on identities; part 3's new sources record theirs as they are cataloged. The ruling moves group counts,
  not any cell's state: read by family name, as part 2 grouped authors, the market-wide pool at h 10 to 42 would hold
  2 groups (Xiumin Martin links Jiang, Lee, Martin and Zhou to Ian Martin's two papers, Joshua Lee to Sang Il
  Lee, and Fuwei Jiang to Hao Jiang), where identities give 5: Ian Martin's two papers, Guofu Zhou's two (Jiang,
  Lee, Martin and Zhou; Rapach, Ringgenberg and Zhou), Kelly and Jiang, Lee (2020) and Chen et al. Every other cell
  counts the same groups either way, and two groups suffice for the rule, so no state changes. (That is part 3's
  catalog as delivered. With Jiang, Lee, Martin and Zhou out and Wang in after the result review, family names and
  identities give the same 6 groups in every market-wide pool. Becker and Leschinski's ORCIDs, which OpenAlex lists and
  P3-6's basis order required, are recorded since the review's C3-14; no group moves. Every recorded ORCID of a counted
  source but Wolff's comes from OpenAlex, a registry, where v1.1 says "where the sources give one": a wider reading that
  moves no group either way.)
- **(m), reviews and surveys (P3-7).** `kong2026bias`, `buczynski2021` and `rc2009` are coded discovery only; part 2's 32
  title-level E-TYPE codes on review or survey titles are re-coded D-REVIEW, and its four full-text FT-TOPIC exclusions
  of reviews (Zou and Zhao; Bartram, Branke and Motahari; Jiang; Tiezzi et al.) FT-REVIEW, through an overlay that keeps
  the original decisions (`tmp/reeval/l1/part3/rescreen.jsonl`, `tmp/reeval/l1/part3/fulltext_decisions.jsonl`).

**Determinability under v1.1** (`determinability.json`, `pes_by_h_kind`; `effects_tables.md`, "Determinability under
v1.1"). Each cell gives the class at which PR-2.2's pooling first holds three eligible effects from two independent
author groups, or UNDETERMINED with the effects and groups reached by class 3, and the sources counted with their
classes. The binding column is the catalog as part 3's result review edited it (F3-1, C3-1 to C3-3); part 3's counts as
it delivered them stand beside as a record (`determinability.json`, `review3_counts_both_ways`, which
`util/ad-hoc/2026-12-08_lmu_reeval_l1_review3_scenarios.py` recomputes from the edits script's backups and checks against
part 3's own output), and so do part 2's two readings (`records_part2`, with the computed R2 values in). Rows whose
horizons give identical cells in every column are merged. Counts only: no median and no PES value is computed (PR-0.4).

| h | kind | v1.1 as edited (binds): state | sources counted (class) | v1.1 as part 3 delivered it (record) | part 2 per claim (record) | part 2 per source (record) |
| --- | --- | --- | --- | --- | --- | --- |
| 1 | own-ticker | UNDETERMINED: none | none | UNDETERMINED: 2 effects, 2 groups (becker2018, mandal2026) | UNDETERMINED: 2 effects, 2 groups (becker2018, mandal2026) | UNDETERMINED: 1 effect, 1 group (mandal2026) |
| 2 | own-ticker | UNDETERMINED: 1 effect, 1 group | we2023 (2) | class 2: 3 effects, 3 groups (becker2018, mandal2026, we2023) | class 2: 3 effects, 3 groups (becker2018, mandal2026, we2023) | UNDETERMINED: 1 effect, 1 group (mandal2026) |
| 3 | own-ticker | UNDETERMINED: 1 effect, 1 group | we2023 (0) | class 2: 3 effects, 3 groups (becker2018, mandal2026, we2023) | class 2: 3 effects, 3 groups (becker2018, mandal2026, we2023) | UNDETERMINED: 1 effect, 1 group (mandal2026) |
| 5 | own-ticker | UNDETERMINED: 1 effect, 1 group | we2023 (0) | the same | UNDETERMINED: 1 effect, 1 group (we2023) | UNDETERMINED: none |
| 10 | own-ticker | UNDETERMINED: 2 effects, 2 groups | oaw3015751288 (2), we2023 (0) | the same | UNDETERMINED: 1 effect, 1 group (we2023) | UNDETERMINED: none |
| 21 and 42 | own-ticker | UNDETERMINED: 1 effect, 1 group | oaw3015751288 (1) | the same | UNDETERMINED: none | UNDETERMINED: none |
| 63 | own-ticker | UNDETERMINED: 1 effect, 1 group | oaw3015751288 (2) | the same | UNDETERMINED: none | UNDETERMINED: none |
| 1 | cross-sectional | UNDETERMINED: none | none | the same | UNDETERMINED: none | UNDETERMINED: none |
| 2 | cross-sectional | UNDETERMINED: 1 effect, 1 group | we2023 (2) | the same | UNDETERMINED: 1 effect, 1 group (we2023) | UNDETERMINED: none |
| 3 and 5 | cross-sectional | UNDETERMINED: 1 effect, 1 group | we2023 (0) | the same | UNDETERMINED: 1 effect, 1 group (we2023) | UNDETERMINED: none |
| 10 | cross-sectional | class 2: 3 effects, 3 groups | mw2019 (2), oaw3015751288 (2), we2023 (0) | the same | UNDETERMINED: 2 effects, 2 groups (mw2019, we2023) | UNDETERMINED: 1 effect, 1 group (mw2019) |
| 21 and 42 | cross-sectional | UNDETERMINED: 2 effects, 2 groups | mw2019 (0), oaw3015751288 (1) | the same | UNDETERMINED: 1 effect, 1 group (mw2019) | UNDETERMINED: 1 effect, 1 group (mw2019) |
| 63 | cross-sectional | UNDETERMINED: 2 effects, 2 groups | mw2019 (0), oaw3015751288 (2) | the same | UNDETERMINED: 1 effect, 1 group (mw2019) | UNDETERMINED: 1 effect, 1 group (mw2019) |
| 1 and 2 | market-wide | UNDETERMINED: 2 effects, 2 groups | fang2026csihf (2), wang2026sector (2) | UNDETERMINED: 2 effects, 2 groups (becker2018, fang2026csihf) | UNDETERMINED: 1 effect, 1 group (becker2018) | UNDETERMINED: none |
| 3 | market-wide | UNDETERMINED: 2 effects, 2 groups | fang2026csihf (3), wang2026sector (3) | UNDETERMINED: 2 effects, 2 groups (becker2018, fang2026csihf) | UNDETERMINED: 1 effect, 1 group (becker2018) | UNDETERMINED: none |
| 5 | market-wide | UNDETERMINED: none | none | the same | UNDETERMINED: none | UNDETERMINED: none |
| 10 | market-wide | class 3: 7 effects, 6 groups | chen2026lookahead (3), kj2014 (3), martin2017 (3), mw2019 (2), oaw3003243649 (3), rrz2016 (3), wang2026sector (3) | class 3: 7 effects, 5 groups (jlmz2019 where wang2026sector is) | class 3: 4 effects, 4 groups (ct2008, mw2019, rrz2016, wg2008) | UNDETERMINED: 1 effect, 1 group (mw2019) |
| 21 and 42 | market-wide | class 2: 7 effects, 6 groups | chen2026lookahead (2), kj2014 (2), martin2017 (2), mw2019 (0), oaw3003243649 (2), rrz2016 (2), wang2026sector (2) | class 2: 7 effects, 5 groups (jlmz2019 where wang2026sector is) | class 2: 4 effects, 4 groups (ct2008, mw2019, rrz2016, wg2008) | UNDETERMINED: 1 effect, 1 group (mw2019) |
| 63 | market-wide | class 2: 4 effects, 3 groups | chen2026lookahead (2), kj2014 (3), martin2017 (2), mw2019 (0), oaw3003243649 (3), rrz2016 (2), wang2026sector (3) | class 2: 4 effects, 3 groups (jlmz2019 at class 3 where wang2026sector is) | class 3: 4 effects, 4 groups (ct2008, mw2019, rrz2016, wg2008) | UNDETERMINED: 1 effect, 1 group (mw2019) |

**What the result review's changes move** (each post hoc, PR-0.5: made at the review, after the counts were read;
`determinability.json`, `review3_counts_both_ways`, lists the cells each change moves alone, and
`tmp/reeval/l1/editor_p3/scenarios.txt` each change undone):

- **F3-1, Wang (2026) mapped.** Table 2 prints LASSO's and the historical mean's RMSEs on the same pooled rows, so P3-3
  maps both cataloged effects (-0.018% next-day, 1.82% at 22 days; the two algebraic forms agree to 1e-12, and the ratio
  of the printed R2 values against zero agrees to rounding); part 3 had left them unmapped as R2 values against zero,
  for a reason the table contradicts. Alone, on part 3's catalog, the change makes the market-wide cells at h 1 and 2
  determinable at class 2 and at h 3 at class 3 (Becker and Leschinski, Fang and Ślepaczuk, Wang: 3 effects, 3 groups)
  and adds one effect and one group at h 10 to 42. The source's 5-day row is recorded in the entry, not added as an
  effect: it would add one market-wide effect at h 5 and change no cell's state.
- **C3-1, Becker and Leschinski's S2 UNCLEAR** (P3-1; Part 3, RQ4): both units fail. Alone, the own-ticker cells at h 2
  and 3 become UNDETERMINED (2 effects, 2 groups), the own-ticker cell at h 1 and the market-wide cells at h 1 to 3 lose
  one effect, and PR-5.4 at h 1 and 2 loses its only bound (Part 6).
- **C3-2, Mandal's S3 FAIL** (`protocol.md`; Part 3, RQ4): its unit fails. Alone, the own-ticker cells at h 2 and 3
  become UNDETERMINED (2 effects, 2 groups) and PR-5.4 at h 1 and 2 keeps Becker and Leschinski's value alone.
- **C3-3, Jiang, Lee, Martin and Zhou's S2 UNCLEAR** (P3-5, applied as part 3 applied it to Mandal's lexicon; Part 3,
  RQ4): its unit fails; the market-wide cells at h 10 to 42 lose one effect and no group (the source shares Guofu Zhou
  with Rapach, Ringgenberg and Zhou), and at h 63, where it stood at class 3, no count; no state changes.
- **Together** (the binding column): no own-ticker cell is determinable (h 2 and 3 hold Wolff and Echterling alone, h 1
  nothing); the market-wide cells at h 1 to 3 stay UNDETERMINED, Wang's effects having replaced Becker and Leschinski's
  (2 effects, 2 groups); and the market-wide cells at h 10 to 42 hold 7 effects from 6 groups (5 as delivered), Wang in
  and Jiang, Lee, Martin and Zhou out. Restoring Becker and Leschinski's S2 alone would make the market-wide cells at h
  1 to 3 determinable (class 2 at h 1 and 2, class 3 at h 3) and leave the own-ticker cells UNDETERMINED; restoring both
  their S2 and Mandal's S3 gives back part 3's own-ticker counts.
- **C3-4, Chen et al.: no grade changes.** Their S1 stays PASS, re-examined against the source's statement that the
  architecture and released parameters were not available at the historical forecast dates: P3-1 grades how a
  specification was chosen, and the states' hyperparameters follow the original model specifications, fixed in advance
  [rahimikia2025: rahimikia-p3r-c1], so the unit is graded as every pretrained model part 3 screened. Their S2 passes
  only under the per-forecast reading of P3-5 (p3-f), confirmed after trial builds had been read (post hoc), and Kelly
  et al.'s and Yan et al.'s vintages rest on the same reading (no counted effect). Read whole-period, or with an S1 that
  asks an architecture to precede the forecast dates, Chen et al.'s units fail and the market-wide cells hold 6 effects
  from 5 groups at h 10 to 42 and 3 from 2 at h 63, no state changing: both readings were put to the Overtoad, who adopted p3-f as ruling R2 on 2026-12-08T04:30:09Z (v1.2's PR-5.2, S2 read per forecast), so the counts as edited stand.

Every cell of the binding column that differs from part 2's per-claim column, and why:

- **Market-wide, h 10 to 63.** Campbell and Thompson and Welch and Goyal leave (P3-1, above). Part 3's catalog adds
  Kelly and Jiang and Martin (2017) (P3-K, item 2), Chen et al. (P3-S1, round 2), Lee (2020; P3-U's follow-up) and Wang
  (2026; P3-S1, mapped by the result review's F3-1), each through a passing unit and an effect PR-2.3 maps (Part 3,
  RQ4); Jiang, Lee, Martin and Zhou entered too until the review's C3-3. Chen et al.'s counts rest on the reading p3-f
  (above). Every source in these pools forecasts with predictors that need no publication lag (option prices, short
  interest, daily returns, the index's own history, lagged ETF, market and volatility series), while the sources built on
  the Goyal-Welch accounting predictors without a stated lag fail S2, among them every comprehensive comparison the
  catalog holds (Welch and Goyal; Campbell and Thompson; Goyal, Welch and Zafirov; Hjalmarsson): the pools hold mainly
  sources that propose a predictor, a selection PR-2.2's warning that the median is an upper estimate applies to with
  force (the result review's C3-17). The h 10 cell stays at class 3 and h 21 and 42 at class 2, now on 7 effects from 6
  groups (part 2: 4 from 4); h 63 moves from class 3 to class 2, where Chen et al.'s three-month R2 and Martin's
  two-month R2 (class 2; part 3's build took Martin's earlier-listed effect when two tie in class; under v1.2's R4 his three-month R2 counts: Part 5, part 4) join Martin and
  Wagner (class 0) and Rapach, Ringgenberg and Zhou's quarterly R2 (class 2): 4 effects from 3 groups, Ian Martin's two
  papers being one.
- **Cross-sectional and own-ticker, h 10 to 63.** Wong, Chan, Azizi and Xu's mean monthly IC on all US stocks (class 1
  at h 21 and 42, class 2 at h 10 and 63; P3-U's follow-up) adds an effect to both kinds: the cross-sectional cell at h
  10 becomes determinable at class 2 (Martin and Wagner, Wong et al. and Wolff and Echterling: 3 effects, 3 groups),
  and the other cells it enters stay UNDETERMINED with one more effect. In the own-ticker pools Wong et al.'s and Wolff
  and Echterling's mapped R2 is that of the cross-sectionally demeaned target, which PR-2.3 multiplies by the target's
  idiosyncratic share before it meets a raw-return SESOI: no cell's state moves through it, and which value an
  own-ticker median takes is L5's to fix (the result review's C3-16).
- **Market-wide, h 1 to 3.** Fang and Ślepaczuk's next-day CSI 300 correlation (class 2 at h 1 and 2, class 3 at h 3;
  P3-S1) and Wang's next-day sector-ETF R2 against the historical mean (-0.018%, P3-3 from Table 2's RMSEs: F3-1; class 2
  at h 1 and 2, class 3 at h 3) make 2 effects from 2 groups: UNDETERMINED, where part 2's per-claim column held Becker
  and Leschinski alone, whose units now fail S2 (C3-1). Upadhyay's registered daily hypothesis H9 (Kronos-small, rank
  IC +0.116 on NQ Blind; its unit would pass), read as the source's headline rather than the median of H9 and H11 the
  catalog counts (the abstract names neither), would make these cells determinable, at class 2 at h 1 and 2 and at
  class 3 at h 3: a reading put to the Overtoad (the result review's C3-9), who adopted R9 on 2026-12-08T04:30:09Z: a source that registers several primary hypotheses and names none as its headline counts the median over them, so the cells stay UNDETERMINED. (P3-S1 had coded Fang and
  Ślepaczuk's effect own-ticker as well, which would have made the own-ticker cell at h 1 determinable at class 2 in
  part 3's catalog; an index's own past is market-wide under `protocol.md` §1, and the kinds of seven index or portfolio
  effects of five sources were corrected at integration, after trial builds had been read: Part 9; R1 of 2026-12-11T22:32:51Z has since given all seven own-ticker beside
  market-wide again: Part 5.)
- **Own-ticker, h 1 to 3.** Part 2's per-claim column and part 3's delivered catalog had the own-ticker kind
  determinable at class 2 at h 2 and 3 (Becker and Leschinski, Mandal, Wolff and Echterling, each necessary). Graded as
  like sources are (C3-1, C3-2: Part 3, RQ4), Becker and Leschinski's and Mandal's units fail, and the cells hold Wolff
  and Echterling alone (h 1: nothing). Every other cell is UNDETERMINED in both columns. No (O1) bound enters any cell
  (Gu, Kelly and Xiu's fails S2, and a bound never enters PES).

**Part 2's text (v0.6), kept as the record of part 2's two readings.** Everything below in this Part describes part 2's
catalog and its per-source and per-claim readings, which v1.1 supersedes; its counts are reproduced exactly by the
rebuilt `determinability.json` (`records_part2`).

`effects_tables.md` lists every return effect at every grid horizon where its class is defined, with its kind(s), screen
result (per source, the per-claim result beside it where it differs) and mapping. PR-2.2 admits one effect per source
per (h, kind); the build marks the one that counts (the `counts` column: a mapped effect first, then the headline, then
the nearest class). After part 2, 38 return and volatility effects are cataloged and 19 map under PR-2.3. Graded per
source, the screened, mapped return effects come from two sources: mandal2026 (class 0 at h 1 and 2) and mw2019
(class 0 at h 21, 42 and 63). Graded per claim, five more join them: becker2018 (class 0 at h 1 and 2), we2023 (class
0 at h 3, 5 and 10; class 2 at h 2), and the index sources Campbell and Thompson, Welch and Goyal and Rapach,
Ringgenberg and Zhou (classes 2 and 3 at h 10 to 63). Neely, Rapach, Tu and Zhou, Ferreira and Santa-Clara, Kelly and
Pruitt and Babiak and Barunik fail under both readings (S2: the unstated publication lags of the accounting inputs
their counted specifications use), and so does Dehkordi et al. (S2).

**The screen's grading unit (decision E3 of part 2's result review; C2-1, C2-3).** PR-5.2's text grades a source: "A
source reporting a return or volatility effect, skill or a null, passes when it has no FAIL and at most one UNCLEAR,
and S1 and S2 are PASS". Its S5 speaks of "an economic claim", and `protocol.md` makes S5 NOT APPLICABLE only "for a
purely statistical claim". The line's grades mixed two readings: S1 per claim for Becker and Leschinski and for
Corsi, S2 per claim for Rapach, Ringgenberg and Zhou, and S5 per claim (NOT APPLICABLE, though each source makes an
economic claim) for Gu, Kelly and Xiu, Campbell and Thompson, Welch and Goyal, Audrino and Chassot and Brini et al.,
but per source for the other index sources and for Kelly, Malamud and Zhou; and it graded
Wolff and Echterling's S5 UNCLEAR, a grade S5 has no branch for when the economic claim is stated, where Fieberg et
al.'s like claims (before costs, turnover only) are FAIL. The result review applied one reading to every source, the
one PR-5.2's pass rule gives, per source (`util/ad-hoc/2026-12-04_lmu_reeval_l1_review2_edits.py`): Becker and
Leschinski's S1 becomes FAIL (their trading claims use the classifier with the best 2004-2017 hit rate, graded as
wang2024lmu's S1), Wolff and Echterling's S5 FAIL (break-even costs only), Rapach, Ringgenberg and Zhou's S2 UNCLEAR
(their 14 comparison predictors), Gu, Kelly and Xiu's and Campbell and Thompson's S5 FAIL (economic claims before
costs), Corsi's S1 FAIL (the ARFIMA comparator estimated on the whole sample), and the S5 of Welch and Goyal, Audrino
and Chassot and Brini et al. PASS (their economic claims weigh costs). Each grade that the other reading, per claim (S1,
S5) and per specification (S2), would change is recorded beside it (`screen_per_claim`). Graded per source, 12 of the 41
screened sources pass; graded per claim, 23. Like sources are graded alike under each reading. The Overtoad ruled at
2026-12-04T07:21:04Z that the per-claim reading binds (post hoc, PR-0.5; Part 7, item 1); the catalog keeps the
per-source grades until part 3 regrades it (Part 9, item 1), and the counts below give both, as part 2 did for the
amendment candidates. A count marked "computed R2 out" leaves out the two R2 values L1 computed from reported losses
(Mandal's and Welch and Goyal's: Part 6).

**Determinability (`determinability.json`; counts only).** Per (h, kind), whether PR-2.2's rule finds a class holding
at least three eligible effects (one per source) from at least two independent author groups, pooling outward, and the
farthest class it needs. No median is taken and no PES value exists here. The counts are as ruled on 2026-12-04, which
for PES are the v1.0 text's: rulings (a), a signed mapping, and (b), one-sided bounds, change no effect's eligibility,
and ruling (c) leaves information ratios unmapped, as v1.0 does. Its unadopted alternative, an information ratio
against the market mapped as DeltaS^2 = IR^2, would add no eligible effect under either reading: no screened source
reports one.

| h | kind | per source (the reading applied) | per source, computed R2 out | per claim | per claim, computed R2 out |
| --- | --- | --- | --- | --- | --- |
| 1 | own-ticker | UNDETERMINED: 1 effect (mandal2026) | UNDETERMINED: none | UNDETERMINED: 2 effects, 2 groups (becker2018, mandal2026) | UNDETERMINED: 1 effect (becker2018) |
| 2 and 3 | own-ticker | UNDETERMINED: 1 effect (mandal2026) | UNDETERMINED: none | determinable at class 2: 3 effects, 3 groups (becker2018 and mandal2026 at class 0, we2023 at class 2) | UNDETERMINED: 2 effects, 2 groups |
| 5 and 10 | own-ticker | UNDETERMINED: none | UNDETERMINED: none | UNDETERMINED: 1 effect (we2023) | UNDETERMINED: 1 effect (we2023) |
| 21 to 63 | own-ticker | UNDETERMINED: none | the same | the same | the same |
| 1 to 63 | cross-sectional | UNDETERMINED: at most 1 effect (mw2019, h 10 to 63) | the same | UNDETERMINED: at most 2 effects (h 10: we2023, mw2019) | the same |
| 1 to 5 | market-wide | UNDETERMINED: none | the same | UNDETERMINED: at most 1 effect (becker2018, h 1 to 3) | the same |
| 10 and 63 | market-wide | UNDETERMINED: 1 effect (mw2019) | the same | determinable at class 3: 4 effects, 4 groups (ct2008, rrz2016, wg2008, mw2019) | determinable at class 3: 3 effects, 3 groups (wg2008 out) |
| 21 and 42 | market-wide | UNDETERMINED: 1 effect (mw2019) | the same | determinable at class 2: 4 effects, 4 groups | determinable at class 2: 3 effects, 3 groups |

So graded per source, PES_h,k is UNDETERMINED in every cell. Graded per claim, the own-ticker kind is determinable at
h 2 and 3 only with Mandal's computed R2, and the market-wide kind at h 10 to 63 with or without Welch and Goyal's.
Neely, Rapach, Tu and Zhou's technical specifications (PC-TECH) would pass S2 per specification, but the effect PR-2.2
counts for that source is its headline, PC-ALL, which uses all 14 macroeconomic variables (a fifth market-wide effect
if PC-TECH counted). Becker and Leschinski enter the market-wide kind as well as own-ticker (C2-12), which changes no
cell. PES itself is L5's pre-registration to fix (the pre-registration's Part 9); this Part reports only whether the
rule can produce a value.

---

## 6. E5: the evidence PR-5.4 needs per use case and horizon

**The re-edit to the rulings of 2026-12-11T22:32:51Z (session 8; v1.4, the reading that binds).** R4's candidate B makes
Kwiatkowski and Chudziak's median rank IC (110 S&P 500 stocks, the 10 largest of each GICS sector, the selection date
not stated) individual stocks of any universe, class 2, so PR-5.4, which reads classes 0 and 1 only, no longer reads it:
h 1 and 2 hold one value, Fons et al.'s. R3's candidate A keeps Ito et al.'s hit rate unmapped. Every other change, R1's
and R2's and the like entries' in every part, moves no PR-5.4 row: Fons et al.'s (all S&P 500 constituents, about 500 a
day over 1990 to 2018), Wolff and Echterling's (the historical constituents, the members at the end of each training
period) and Martin and Wagner's (time-t constituents) universes are a large-capitalization index's full membership over
time, so they stay class 0 (Fons et al.'s membership, whose point-in-time lists are not stated, was listed for the
Overtoad (read as not shown, PR-5.4 would hold no value at h 1 and 2) and confirmed as class 0 at 2026-12-12T04:26:35Z,
with Martin and Wagner's option-data coverage gap (item S9 with lane K8's K8-4, the re-edit's one-lane check:
`reports/2026-12-03_lmu-skill-reevaluation/validation/l1-reedit-s8/lane-K8/findings.txt`; the candidate texts archived as
`reports/2026-12-03_lmu-skill-reevaluation/validation/prereg-v1_5-rulings/RULINGS_NEEDED.txt`)). Counts only: no SESOI or m_u is compared and no
verdict is computed (PR-0.4).

| h | v1.4 (binds): eligible values (class; R2) | groups | with a bound | LB above 0: unwidened; widened | (O1) bounds apart | v1.3 as the review edited it (record): eligible |
| --- | --- | --- | --- | --- | --- | --- |
| 1 | fons-lstm-hit-1d (0; 0.001194) | 1 | 0 | 0; 0 | none | fons-lstm-hit-1d, kc-median8-rankic-1d |
| 2 | fons-lstm-hit-1d (0; 0.001194) | 1 | 0 | 0; 0 | none | fons-lstm-hit-1d, kc-median8-rankic-1d |
| 3 | we-acc-median-w (0; 0.000367) | 1 | 1 | 1; 1 | none | we-acc-median-w |
| 5 | we-acc-median-w (0; 0.000367) | 1 | 1 | 1; 1 | none | we-acc-median-w |
| 10 | we-acc-median-w (0; 0.000367) | 1 | 1 | 1; 1 | none | we-acc-median-w |
| 21 | mw-r2-rx-1m (0; 0.014000), wong-oes-ic-all-m (1; 0.002052) | 2 | 0 | 0; 0 | none | wong-oes-ic-all-m, mw-r2-rx-1m |
| 42 | mw-r2-rx-3m (0; 0.049700), wong-oes-ic-all-m (1; 0.002052) | 2 | 0 | 0; 0 | none | wong-oes-ic-all-m, mw-r2-rx-3m |
| 63 | mw-r2-rx-3m (0; 0.049700) | 1 | 0 | 0; 0 | none | mw-r2-rx-3m |

**The result review (2026-12-11) moves no PR-5.4 row.** Ito et al.'s unit now passes (S3 UNCLEAR: F5-1), but its hit
rate is not mapped (C5-6: its always-up p0 is not shown to be the training data's constant), so PR-5.4 does not read it;
Kwiatkowski and Chudziak's 110 S&P 500 stocks stayed class 0 under v1.3's words (F5-2; class 2 since R4, above). Two readings listed for the
Overtoad move these rows (`tmp/reeval/l1/editor_p5/RULINGS_NEEDED.txt`; `determinability.json`,
`review5_counts_both_ways`): the part-5 protocol's P5-1 (a chosen subset of US large caps is individual stocks of any
universe) leaves one value at h 1 and 2, Fons et al.'s; Ito et al.'s hit rate mapped against its always-up p0 adds a
third value from a third group at h 1 and 2, none with a bound of the same statistic; under both readings, one value.
Both were ruled at 2026-12-11T22:32:51Z: R4's candidate B adopts P5-1's reading (one value at h 1 and 2), R3's
candidate A keeps Ito et al.'s hit rate unmapped (above).

**Part 5, under v1.3 (the reading that bound part 5 and its result review, a record beside v1.4's above; `determinability.json`, `pr54_by_h` before the re-edit).** The same counts as part 4's, in
the catalog as part 4's result review edited it with part 5's additions, each eligible value's R2 listed; part 4's
as-edited eligible values beside as a record. Counts only: no SESOI or m_u is compared and no verdict is computed
(PR-0.4). The two readings v0.10 left open for the Overtoad before any E5 verdict are v1.3's text (the ruling of
2026-12-10T22:53:54Z, post hoc: PR-0.5): Feng et al.'s cross-section of unnamed US stocks and ETFs takes the farthest
class any member would take (Q1: class 2 within a factor 2, class 3 beyond), so PR-5.4, which reads classes 0 and 1
only, does not read its values; and Zhang's hit rate is mapped against the train-mean constant forecast (Q2), a class-2
and class-3 effect PR-5.4 does not read either.

| h | v1.3 (binds): eligible values (class; R2) | groups | with a bound | LB above 0: unwidened; widened | (O1) bounds apart | v1.2 as edited (record, part 4): eligible |
| --- | --- | --- | --- | --- | --- | --- |
| 1 | fons-lstm-hit-1d (0; 0.001194), kc-median8-rankic-1d (0; 0.006356) | 2 | 0 | 0; 0 | none | fons-lstm-hit-1d |
| 2 | fons-lstm-hit-1d (0; 0.001194), kc-median8-rankic-1d (0; 0.006356) | 2 | 0 | 0; 0 | none | fons-lstm-hit-1d |
| 3 | we-acc-median-w (0; 0.000367) | 1 | 1 | 1; 1 | none | we-acc-median-w |
| 5 | we-acc-median-w (0; 0.000367) | 1 | 1 | 1; 1 | none | we-acc-median-w |
| 10 | we-acc-median-w (0; 0.000367) | 1 | 1 | 1; 1 | none | we-acc-median-w |
| 21 | wong-oes-ic-all-m (1; 0.002052), mw-r2-rx-1m (0; 0.014000) | 2 | 0 | 0; 0 | none | wong-oes-ic-all-m, mw-r2-rx-1m |
| 42 | wong-oes-ic-all-m (1; 0.002052), mw-r2-rx-3m (0; 0.049700) | 2 | 0 | 0; 0 | none | wong-oes-ic-all-m, mw-r2-rx-3m |
| 63 | mw-r2-rx-3m (0; 0.049700) | 1 | 0 | 0; 0 | none | mw-r2-rx-3m |

What part 5's additions move in PR-5.4's rows: h 1: fons-lstm-hit-1d -> fons-lstm-hit-1d, kc-median8-rankic-1d; h 2:
fons-lstm-hit-1d -> fons-lstm-hit-1d, kc-median8-rankic-1d. Step 1 moved none.

**Part 4, under v1.2 (a record; the reading that bound part 4; `determinability.json`, `pr54_by_h`), in the catalog as part 4's result
review edited it.** The same counts as part 3's, with v1.2's counted effects (R4) and values (R5), each eligible value's
R2 listed; part 3's as-edited eligible values beside as a record. Counts only: no SESOI or m_u is compared and no
verdict is computed (PR-0.4).

| h | v1.2 (binds): eligible values (class; R2) | groups | with a bound | LB above 0: unwidened; widened | (O1) bounds apart | v1.1 as edited (record, part 3): eligible |
| --- | --- | --- | --- | --- | --- | --- |
| 1 | fons-lstm-hit-1d (0; 0.001194) | 1 | 0 | 0; 0 | none | none |
| 2 | fons-lstm-hit-1d (0; 0.001194) | 1 | 0 | 0; 0 | none | none |
| 3 | we-acc-median-w (0; 0.000367) | 1 | 1 | 1; 1 | none | we-acc-median-w |
| 5 | we-acc-median-w (0; 0.000367) | 1 | 1 | 1; 1 | none | we-acc-median-w |
| 10 | we-acc-median-w (0; 0.000367) | 1 | 1 | 1; 1 | none | we-acc-median-w |
| 21 | mw-r2-rx-1m (0; 0.014000), wong-oes-ic-all-m (1; 0.002052) | 2 | 0 | 0; 0 | none | wong-oes-ic-all-m, mw-r2-rx-1m |
| 42 | mw-r2-rx-3m (0; 0.049700), wong-oes-ic-all-m (1; 0.002052) | 2 | 0 | 0; 0 | none | wong-oes-ic-all-m, mw-r2-rx-1m |
| 63 | mw-r2-rx-3m (0; 0.049700) | 1 | 0 | 0; 0 | none | mw-r2-rx-3m |

Against part 3's as-edited rows: h 1: none as edited, fons-lstm-hit-1d under v1.2; h 2: none as edited, fons-lstm-hit-1d
under v1.2; h 3: we-acc-median-w as edited, feng-ta-rankic-5d, we-acc-median-w under v1.2; h 5: we-acc-median-w as
edited, feng-ta-rankic-5d, we-acc-median-w under v1.2; h 10: we-acc-median-w as edited, feng-ta-rankic-10d,
we-acc-median-w under v1.2; h 21: wong-oes-ic-all-m, mw-r2-rx-1m as edited, wong-oes-ic-all-m, feng-ta-rankic-20d,
mw-r2-rx-1m under v1.2; h 42: wong-oes-ic-all-m, mw-r2-rx-1m as edited, wong-oes-ic-all-m, mw-r2-rx-3m under v1.2. R4
moves only h 42's class-0 value (Martin and Wagner's 91-day R2 in place of their 30-day one); no bound of the same
statistic is added, no lower bound above 0 changes and no (O1) bound becomes eligible. Part 4's additions, as the result
review edited them, change PR-5.4's eligible values at h 1 and 2 only: h 1: none without them, fons-lstm-hit-1d with
them; h 2: none without them, fons-lstm-hit-1d with them. As part 4 delivered the catalog (a record:
`determinability.json`, `review4_counts_both_ways`), Feng et al.'s live rank IC, coded class 1, was also eligible at h 3
and 5 (its 5-day value), h 10 (its 10-day value) and h 21 (its 20-day value): two values from two groups at h 3, 5 and
10 and three from three at h 21. The result review's F4-3 and C4-3 place it in class 2 within a factor 2 and class 3
beyond, which PR-5.4 does not read; read as part 4 coded it, its 20-day value would carry a bound of the same statistic
(t = 1.2, C4-13), its one-sided lower bound not above 0.

**Part 3, under v1.1 (a record; the reading that bound part 3; `determinability.json`, `pr54_by_h`).** Per grid horizon h (U1 and U2 see
the same evidence): the eligible screened values in classes 0 or 1, one per source per (h, kind), each through its own
unit; their independent author groups by identity (ruling (l)); how many carry a t of the same statistic; and how many
of those have a one-sided 95% lower bound above 0, signed (rulings (a) and (b)), unwidened and as PR-2.2 widens a
headline chosen after the evaluation results (ruling (g)). The (O1) lower bounds are counted apart: they may meet
PR-5.4's conditions on a lower bound and a point estimate, never one on an upper bound. Counts only: no SESOI or m_u is
compared and no verdict is computed (PR-0.4).

| h | v1.1 as edited (binds): eligible values (class) | groups | with a bound | LB above 0: unwidened; widened | (O1) bounds apart | v1.1 as part 3 delivered it (record): eligible; groups; LB above 0 unwidened, widened | part 2 per claim (record): eligible; groups; LB above 0 as ruled, widened | part 2 per source (record): eligible |
| --- | --- | --- | --- | --- | --- | --- | --- | --- |
| 1 and 2 | none | 0 | 0 | 0; 0 | none | bl-logit-hr-d, mandal-r2hm-pooled-d; 2; 1, 0 | bl-logit-hr-d, mandal-r2hm-pooled-d; 2; 1, 0 | mandal-r2hm-pooled-d |
| 3 to 10 | we-acc-median-w (0) | 1 | 1 | 1; 1 | none | the same | we-acc-median-w; 1; 1, 1 | none |
| 21 and 42 | wong-oes-ic-all-m (1), mw-r2-rx-1m (0) | 2 | 0 | 0; 0 | none | the same | mw-r2-rx-1m; 1; 0, 0 | mw-r2-rx-1m |
| 63 | mw-r2-rx-3m (0) | 1 | 0 | 0; 0 | none | the same | mw-r2-rx-3m; 1; 0, 0 | mw-r2-rx-3m |

Against part 2's per-claim column two rows change. At h 1 and 2 no eligible value remains: part 2's two class-0 values,
Becker and Leschinski's and Mandal's, fail their units since the result review graded them as like sources are graded
(C3-1, C3-2: Part 3, RQ4). As part 3 delivered the catalog both were eligible, from two groups, and only Becker and
Leschinski's carried a bound of the same statistic (DM 2.14), its one-sided lower bound above 0 unwidened and not after
the widening over its six classifiers that ruling (g) requires for a best performer chosen on the test years. Alone,
C3-1 would leave Mandal's value at h 1 and 2 without a bound, and C3-2 Becker and Leschinski's with its bound; each is
put to the Overtoad, who confirmed both on 2026-12-08T04:30:09Z (R7, R8). At h 21 and 42 Wong, Chan, Azizi and Xu's mean monthly IC on all US
stocks (class 1; the paper's proposed method, fixed before its results, so not widened) joins Martin and Wagner's
class-0 R2: two eligible values from two independent author groups, the only horizons where PR-5.4's two-group
precondition is now met, but neither source reports a standard error, t or interval of its statistic, so no lower
bound can be read. At h 3 to 10 Wolff and Echterling's median is one group, its bound above 0 both ways (a median is not
widened; the bound is the source's `***` marker of an unnamed test against 50% accuracy, read by duality as a t of at
least 3.09, with no standard error, t or count reported and the stock-week forecasts dependent by construction: the
result review's C3-13); at h 63 Martin and Wagner stand alone. No (O1) bound is eligible at any h: Gu, Kelly and Xiu's
fails S2 (Part 5), and no other source reports the historical mean as the worse benchmark on the rows of an R2 against
zero. Part 3's other class-0 and class-1 effects fail their units (Kharitonov and Algazinov, S2; Jalali, Najand and
Cohen, the two Lai papers and Chang and Lyu, S3; Part 3, RQ4). Under the readings then put to the Overtoad (ruled on 2026-12-08T04:30:09Z: Part 7, item 1), the PR-5.4
rows move only if C3-1 or C3-2 is reversed (above) or the tie-break among a source's effects in one class takes the
nearest horizon (at h 42 Martin and Wagner's three-month R2 would count instead of their one-month R2); no eligible
value is now a widened headline and no (O1) bound is eligible, so p3-b and p3-c move no current count.

**Part 2's text (v0.6), kept as the record of part 2's two readings** (reproduced exactly by `determinability.json`,
`records_part2`).

E5 concerns return targets and use cases U1 and U2; the same evidence serves both (`effects_tables.md`, last table;
`determinability.json`, `pr54_by_h` and `scenarios`). Per grid horizon h: the eligible screened effects in classes 0
or 1 that PR-2.3 maps, one per source per (h, kind); their independent author groups; how many carry a bound of the
same statistic; and how many of those have a 95% lower bound above 0, as ruled on 2026-12-04 ((a) signed and (b)
one-sided) with the v1.0 text's count (two-sided, squared) beside it as a record, and again with PR-2.2's Bonferroni
widening of a headline chosen among several specifications. All are of fitted kind (PR-2.3). Counts only.

| h | per source (the reading applied): eligible effects (mapped R2), groups, with a bound | per claim: eligible effects (mapped R2), groups, with a bound | lower bound above 0, per claim: as ruled (v1.0); Bonferroni-widened |
| --- | --- | --- | --- |
| 1, 2 | 1: mandal-r2hm-pooled-d (0.0036, computed from reported MSEs; none if left out); 1 group; no bound | 2: bl-logit-hr-d (0.00126), mandal-r2hm-pooled-d; 2 groups; 1 bound (Becker and Leschinski's DM 2.14 on p - p0) | 1 (1); 0 (0) (k 6: the best of six classifiers) |
| 3, 5, 10 | none | 1: we-acc-median-w (0.00037); 1 group; 1 bound (one-sided p below 0.001) | 1 (1); 1 (1) (a median, not widened) |
| 21, 42 | 1: mw-r2-rx-1m (0.014); 1 group; no bound | the same | 0 |
| 63 | 1: mw-r2-rx-3m (0.0497); 1 group; no bound | the same | 0 |

Graded per source, no effect has a usable bound, so every lower-bound count is 0. So PR-5.4's precondition for
SUPPORTED or REFUTED, at least two independent eligible effects in classes 0 or 1 at h, is met at no h graded per
source, and at h 1 and 2 only graded per claim, and there only with Mandal's computed R2 in. What either verdict would
then need, the SESOI_u,h and m_u of the ratified values on the pooled design under the v1.1 text, is not computed here
(PR-0.4). The choices that move these counts, each disclosed here (decision E4) and counted both ways in
`determinability.json`:

- the screen's grading unit (Part 5): per source, the reading applied, leaves Mandal (h 1, 2) and Martin and Wagner
  (h 21, 42, 63) eligible; per claim, Becker and Leschinski (h 1, 2) and Wolff and Echterling (h 3, 5, 10) join them;
- PR-2.3's "as reported" (item (h), ruled at 2026-12-05T10:01:10Z: v1.1's PR-2.3 also maps an R2 computed exactly from
  the mean squared errors the source reports for the model and the historical mean on the same rows; part 3 applies it,
  Part 9, item 1): Mandal's R2 is L1's arithmetic on the reported pooled MSEs. The counts are given
  with it, as the line read the text, and without it, as the text read strictly would have them: without it, no
  eligible effect at h 1 to 10 per source, and one at h 1 and 2 per claim (Becker and Leschinski), with the own-ticker
  kind UNDETERMINED at h 2 and 3; Welch and Goyal's computed R2 moves no cell (Part 5);
- Becker and Leschinski's headline (PR-2.2: the source's headline, or the median over its specifications if it names
  none): the paper names the logistic regression its best performer after reading the 2004-2017 hit rates and carries
  it to its trading section, which PR-2.2's text treats as a headline chosen among several (its bound widened by
  Bonferroni over 6 for PR-5.4's REFUTED condition), so it is counted as the headline; read as naming no headline, its
  median of six classifiers (50.97% against 50.86%, no bound) counts instead, and no eligible effect at h 1 and 2 has a
  bound under either reading of the screen (the `becker_median` scenarios);
- PR-2.2's Bonferroni rule (item (g), ruled at 2026-12-05T10:01:10Z: v1.1's PR-2.2 widens only a headline the source
  chose after seeing its evaluation results; part 3 applies it): Becker and Leschinski's bound is above 0 only unwidened;
- PR-5.2's grading of a model built on a pretrained model (item (i), ruled at 2026-12-05T10:01:10Z: v1.1's PR-5.2
  grades a pretrained model's training data under S2, as inputs; part 3 applies it): graded PASS on S2, Dehkordi et al.'s
  pre-registered after-open IC (0.010, t 0.82; a lower bound below 0 under every reading) would be a third class-0
  effect at h 1 and 2. The same overlap concern is graded under S1 for Brini et al. (UNCLEAR) and not at all for Goel et
  al. or Rahimikia et al. (PASS): item (i), as ruled for any pretrained model, covers all four, and graded as Brini
  et al., Goel et al.'s screen would fail (a volatility source: no E5 or PES count moves; C2-11).

Part 1 found no eligible effect at any h. Part 2's catalog adds eligible effects under either reading; its own grades
mixed the two readings, which the result review replaced by the per-source reading throughout, with the per-claim
counts beside it.

---

## 7. Implications

**Part 5 (2026-12-11).** L5's pre-registration is next, whatever PR-5.6's state, with the coverage reported as a limit
(Part 1.3; v1.3 PR-0.7 (22)). What part 5 added moves, under v1.3, in the catalog as its result review edited it: cells
h 1 own-ticker: UNDETERMINED (2, 2) to class 2 (4, 4); h 1 cross-sectional: UNDETERMINED (2, 2) to class 2 (4, 4); h 1
market-wide: class 2 (3, 3) to class 2 (4, 4); h 2 own-ticker: class 2 (3, 3) to class 2 (5, 5); h 2 cross-sectional:
class 2 (3, 3) to class 2 (5, 5); h 2 market-wide: class 2 (3, 3) to class 2 (4, 4); h 3 own-ticker: class 2 (3, 3) to
class 2 (5, 5); h 3 cross-sectional: class 2 (4, 4) to class 2 (6, 6); h 3 market-wide: class 3 (3, 3) to class 3 (6,
6); h 5 own-ticker: UNDETERMINED (2, 2) to class 2 (3, 3); h 5 cross-sectional: class 2 (3, 3) to class 2 (4, 4); h 5
market-wide: UNDETERMINED (0, 0) to UNDETERMINED (2, 2); h 10 own-ticker: class 2 (3, 3) to class 2 (4, 4); h 10
cross-sectional: class 2 (5, 5) to class 2 (6, 6); h 10 market-wide: class 3 (8, 7) to class 2 (3, 3); h 21 market-wide:
class 2 (8, 7) to class 2 (17, 15); h 42 market-wide: class 2 (9, 8) to class 2 (18, 16); h 63 market-wide: class 2 (5,
4) to class 2 (9, 8); PR-5.4 rows h 1: fons-lstm-hit-1d to fons-lstm-hit-1d, kc-median8-rankic-1d; h 2: fons-lstm-hit-1d
to fons-lstm-hit-1d, kc-median8-rankic-1d. After the re-edit to the rulings of 2026-12-11T22:32:51Z (v1.4; Part 5), PR-2.2's rule finds a class holding three
effects from two independent groups in all 24 cells (20 after the result review, before the rulings: own-ticker h 21, 42
and 63 and market-wide h 5 were UNDETERMINED until R1 and R2 reversed C5-1 and F5-5), every one at class 2: L5's
pre-registration can fix a PES value per cell from this catalog's listed values, each from settings at class-2 distance.
PR-5.4's class-0 and class-1 evidence stays thin: part 5 added one eligible value (Kwiatkowski and Chudziak's, at h 1
and 2, no bound), which R4 makes class 2, so PR-5.4 holds one value at h 1 and 2 (Fons et al.'s), and no horizon holds
two eligible values with bounds. Under v1.4, part 5's additions move 21 cells and no PR-5.4 row (Part 5).

1. **For S and the pre-registration (PR-2.3).** The most-cited single-stock evidence reports an R2 against a ZERO
   forecast (GKX), means of per-date cross-sectional R2 (StockGPT), or hit rates and returns of extreme selections
   (Fischer and Krauss; Krauss, Do and Huck). PR-2.3 maps none of them, which empties classes 0 and 1. Two amendments
   would change that, both post hoc and only by a new pre-registration version (PR-0.5): a bound for R2 against zero
   (GKX report the historical-mean benchmark to inflate R2 by about three points, so an R2 against zero is a lower bound
   on the historical-mean R2 where, as they find, the mean is worse than zero), and a mapping for (mean IC)^2 recovered
   from a mean of IC^2 (it cannot be: the mean IC is not reported). The proposed text is in
   `tmp/reeval/l1/proposed_prereg_note.txt` for the orchestrator, with the result review's additions below; L1 changes
   no rule. The first, the bound, was ruled at 2026-12-05T10:01:10Z as (O1) (below; v1.1's PR-2.3).
   Neither amendment is needed for PR-2.2 or PR-5.4 to be computable: as written they compute UNDETERMINED, and a bound
   is not a value, so the first could enter PR-5.4's REFUTED clause but not PES's median. What computability does need
   once mapped hit rates or ICs enter (Part 6) were two **amendment candidates** (the result review's L1C-14): (a) a sign
   convention, since PR-2.3 squares the mapped correlation, so a specification worse than its constant forecast maps to
   a positive R2, against PR-2.2's "Effects at or below zero enter as reported"; (b) whether PR-5.4's 95% lower and
   upper bounds are one- or two-sided (a t between 1.65 and 1.96 clears 0 only one-sided). Two questions went beside
   them: whether an information ratio against the market enters PR-2.3's Sharpe branch as DeltaS^2 = IR^2 (KMZ's linear
   z = 10^3 strategy's 0.33 would map to a monthly R2 near 0.9% while its reported out-of-sample R2 is -3.8%, so the
   branch's output is not a fitted forecast's R2: the result review's L1F-10), and proxy noise, which pulls the U3 ratio
   margin delta_3 toward being met (RQ5, Losses; L1F-9). **Ruled 2026-12-04T01:35:00Z**
   (`reports/2026-12-03_lmu-skill-reevaluation/preregistration_phase1_log.md`), the Overtoad adopting the defaults:
   **(a)** keep the sign, a negative mapped correlation giving a negative R2; **(b)** PR-5.4's 95% bounds are one-sided,
   matching PR-1.3's one-sided tests and PR-5.5; **(c)** information ratios are not mapped (cataloged, kept out of PES);
   **(d)** L5's pre-registration states delta_3 on the ratio after removing the proxy's measured noise floor. (a) and
   (c) amend PR-2.3, (b) PR-5.4 and (d) PR-2.1's SESOI_U3; the text changes in the pre-registration's v1.1, written with
   part A's follow-up before any PES value or E5 verdict is computed (PR-0.5). All four are **post hoc** for every
   effect already cataloged (PR-0.4); this note changes no rule. Parts 5 and 6 count as ruled, with the v1.0 text's
   counts beside as a record: (a) and (b) change no eligibility, and on the bounds they move no count here, since the
   one bounded class-0 effect at h 1 and 2 (read per claim) is positive with |t| 2.14; (c) leaves the counts as v1.0
   has them. PR-2.2's Bonferroni widening matters more: it removes that effect's lower bound above 0.
   Part 2 proposed six more items for the Overtoad, all post hoc (`tmp/reeval/l1/proposed_prereg_note.txt`, part 2):
   (f) the Q6 values, since ratified, part A's contradictions ruled at 2026-12-04T07:21:04Z (item 8); (g)
   "chosen among several"; (h) an R2 computed from reported losses, for which Parts 5 and 6 now give the counts with
   and without such values; (i) S2 for pretrained models, which the result review widens to every pretrained model
   (C2-11); (k) the screen's granularity; (l) author identity. (g), (h), (i) and (l) were ruled at 2026-12-05T10:01:10Z
   (below). **Item (k), the
   question part 2's result review left open (its decision E3), was ruled at 2026-12-04T07:21:04Z: per claim.** The
   Overtoad chose "Per claim (Recommended)": "Each effect is screened on its own grades. S5's own text is
   claim-level, so a paper's statistical effect is not failed for its separate trading claim. Amends PR-5.2 in the
   pre-registration's next version, labeled post hoc." PR-5.2's pass rule grades a source ("A source ... passes when it has no FAIL"), while S5
   speaks of "an economic claim". The line's grades mixed the two readings; the result review applied the per-source
   reading to every source and records the per-claim grades beside it (Part 5). The reading decides both kinds that
   matter: per source, PES is UNDETERMINED in every cell and PR-5.4 sees at most one eligible effect at any h; per claim
   (S1 and S5) and per specification (S2), the own-ticker kind is determinable at h 2 and 3 (with Mandal's computed
   R2), the market-wide kind at h 10 to 63, and PR-5.4 sees two independent eligible effects at h 1 and 2. Either
   reading, adopted now, was post hoc (PR-0.5), as candidates (a) to (d) were; the counts show what the choice moved,
   and the proposed text is in `tmp/reeval/l1/proposed_prereg_note.txt` (its result-review section). The catalog
   keeps part 2's per-source grades, with the per-claim grades beside, until part 3 regrades it under the ruling
   (Part 9, item 1).
   **Items (g), (h), (i) and (l), and the result review's proposal (m) (C2-10), were ruled at 2026-12-05T10:01:10Z**
   (`reports/2026-12-03_lmu-skill-reevaluation/preregistration_phase1_log.md`, two rows of that time; post hoc,
   PR-0.5). Asked at 09:48:25Z with the candidate texts (archived as `reports/2026-12-03_lmu-skill-reevaluation/validation/prereg-v1_1-review/drafter/SLOTS.md`), when only counts had been
   computed (no PES value or E5 verdict), the Overtoad chose "Adopt all five (Recommended)" twice, for L1's open
   eligibility items and for five conventions. In the log's words: (g) PR-2.2 widens only a headline the source chose
   after seeing its evaluation results, and a primary specification fixed before its test is not widened (v1.1's
   PR-2.2); (h) PR-2.3 also maps an R2 computed exactly from the mean squared errors the source reports for the model
   and the historical mean on the same rows (v1.1's PR-2.3); (i) PR-5.2's S2 treats a pretrained model's training data
   as inputs: PASS only if they provably end before the evaluation period, FAIL if they reach into it, UNCLEAR if the
   cut-off is undisclosed (v1.1's PR-5.2); (k2) the per-claim ruling of 2026-12-04T07:21:04Z reads S1 and S5 per
   claim, S2 per specification, and S3 and S4 per source, as in the counts the Overtoad was shown (v1.1's PR-5.2 and
   PR-0.7 (18)); (O1) an R2 against a zero forecast, where the source reports the historical mean as the worse
   benchmark, enters as a lower bound only, never a value (v1.1's PR-2.3); (l) PR-5.3 identifies authors by ORCID,
   else by full name, so a shared family name is not a shared author (v1.1's PR-5.3); (m) reviews and surveys are
   admitted and coded "discovery only": they find primary sources and never count themselves (v1.1's PR-5.1). The
   conventions row also ruled (O2), (d) and (J6), which bear on SESOI_U2, U3's threshold and E1's share, not on the
   catalog (v1.1's PR-2.1, PR-1.3 and PR-3.1, and its Part 9). Part 3 applied every one of them, as the part-3 protocol
   operationalizes them (P3-1 to P3-7), before any part-3 grade changed: the regrade and every count it moved are in
   Part 5 and Part 6, and `regrade_part3.json` lists each change with its ruling. Two choices the rulings' text left
   open were fixed in that protocol, not after the counts: a median over specifications takes the worst S2 among them
   (P3-1), and a headline not shown fixed before its test is widened when it is the best of the reported specifications
   (P3-2). Part 3 changes no rule; where v1.1's text left a choice that the protocol fixed, it puts candidate text for a
   later version in `tmp/reeval/l1/proposed_prereg_note.txt` (its part-3 section, items p3-a to p3-h, all post hoc).
   The Overtoad ruled every reading part 3 had listed on 2026-12-08T04:30:09Z, each as its candidate A (R1 to R12; post
   hoc, PR-0.5), and scoped PR-5.6's stopping rule to additions bearing on E5 or PES; v1.2 carries them (Part 5's part-4
   block lists each with its v1.2 rule), and part 4 applies them under `protocol_part4.md` (R4 and R5 in the build; R1,
   R2 and R6 to R12 to every new source). Part 4's own choices where v1.2's text left one are p4-a to p4-h in the same
   file's part-4 section.
2. **For S (E5, E4).** The literature does not supply the "well-powered out-of-sample nulls in or near this setting"
   E5's presence needs; what it does supply, in class 0 at h 1, is economic decay to zero or below after costs by
   2010-2015 [kdh2017; fk2018], one author group's evidence (Krauss is on both), which is not the same as a
   statistical null: the screened source reports its models' returns before costs still positive there [kdh2017:
   kdh-c4], evidence against one. Part 2 cataloged two class-0 effects at h 1 and 2 from independent author groups:
   the DJIA stocks' daily sign hit rate above the always-up forecast, 2004-2017, significant before widening for the
   best of six classifiers [becker2018: bl-logit-hr-d], and two large caps' small positive R2 against the historical
   mean with no significant gain over a zero forecast [mandal2026: mandal-c1]. Graded per source, the first fails the
   screen (S1: the source's trading claims use the classifier chosen on the test period), so PR-5.4 sees Mandal's
   effect alone, and that one only with its R2 computed from reported losses (Part 6); graded per claim, both are
   eligible. Since then part 3's result review failed Mandal's unit on S3 (a hand-named set of current large caps:
   C3-2), and under the rulings of 2026-12-11T22:32:51Z neither effect is class 0 (R4: the DJIA stocks of one date and
   two named stocks are individual stocks of any universe) and Becker and Leschinski's hit rate is not mapped (R3), so
   PR-5.4 reads neither (Part 6). A blinded test finds no skill after the open but fails the screen [dehkordi2026: dk-c2]. Whether this
   amounts to "well-powered nulls" is PR-5.4's to decide once the v1.1 text and SESOI_u,h and m_u exist (Part 6).
   Part 3, under v1.1 as it delivered the catalog: both class-0 effects at h 1 and 2 were eligible (Becker and
   Leschinski's lower bound clears 0 only before its widening over six classifiers). Graded as like sources are, after
   part 3's result review, neither is: Becker and Leschinski's inputs include market series whose availability at the
   forecast time is not stated (S2 UNCLEAR, C3-1), and Mandal's two stocks are current large caps named without a
   selection rule (S3 FAIL, C3-2), so PR-5.4 sees no eligible value at h 1 and 2 (Part 6; the Overtoad confirmed both
   grades on 2026-12-08T04:30:09Z, rulings R7 and R8). At h 21 and 42 Wong et al.'s class-1 IC joins Martin and Wagner, two groups with no
   bound between them (Part 6). The class-0 and class-1 sources part 3 added mostly fail on S3 (a universe of survivors)
   or S2 (news without publication times, pretrained models whose training data reach the test period), so a null "in
   or near this setting" that passes the screen remains to be found.
3. **For L5 and LD (S3).** By the screen's own definition the study's universes (megacap5 and the other named sets of
   today's large companies) would grade S3 FAIL: a universe chosen on later membership. That biases a return study toward
   survivors' drift and is a property E0 and E3 should name. Part 3's catalog shows how common the design is: four of
   its new single-stock sources fail S3 on exactly this ground: 420 large caps kept only if they survive the test
   period, in two papers [lai2025mlp: lai-c3; lai2025attention: lai-att-c1]; current S&P 500 constituents carried back,
   as the source itself states [chang2026rnn: chang-c1]; and the seven companies called the Magnificent Seven in 2023,
   followed back to 2010 [jalali2026mag7: jalali-str-r2hm-m]. Part 3's result review graded three hand-named sets of
   current large caps alike, FAIL: Park's ten, Marković and Dukić's AAPL and Mandal's NVIDIA and JPMorgan (C3-2; the
   rule it read, confirmed by the Overtoad as ruling R8 on 2026-12-08T04:30:09Z), the study's megacap5 being the same kind of set.
4. **For L5 (T3.2, U3).** QLIKE and MSE are the robust losses for a daily-return proxy [patton2011]; the HAR's three
   components are the standard baseline [corsi2009]; GARCH(1,1) is beaten on IBM by leverage models in the published
   version [hl2005_abstract] -- an asymmetric GARCH is a candidate baseline beside GARCH(1,1). Evidence on whether ML
   beats HAR on single stocks conflicts [csv2023; audrino2024] and hinges on the information set as much as the fitting
   scheme: CSV's random-forest gain needs predictors beyond HAR's lags, and Audrino and Chassot's null holds when both
   sides use realized volatility and VIX only. Two cautions: the asymmetric-GARCH candidate rests on one unscreened
   abstract sentence about one stock [hl2005_abstract], which part 2's screen fails; and part 2 cataloged the three
   ML-volatility studies part 1 had left unassessed [zhang2023; kilic2026; pollok2025] (Part 3, RQ5): pooled features
   help, HAR's own lags at one day do not, and the econometric set is hard to beat, all three failing the screen. HAR
   stays the baseline to beat; the QLIKE margin delta_3 is checked in item 8 below. Two of item 8's sources bear on
   the baselines too: on the S&P 500, 2001-2008, every asymmetric GARCH beats GARCH(1,1) at one day under both proxies
   [bek2011: q6-bek-c10, q6-bek-c11], and on 13 equity indexes, 2000-2012, HAR beats GJR-GARCH(1,1) at one day in every
   market [kourtis2016: q6-kms-c6]; neither is screened (Q6 sources are not E5 or PES evidence).
5. **For L2 and L5 (E6, RQ7).** The readout regime at P near T is where ridgeless risk diverges [hmrt2022]; random-feature
   gains in return timing may be mechanical momentum [nagel2025], so an RFF readout's gain needs a momentum control.
   Part 2 adds that random-features ridge error peaks at the interpolation threshold [mm2022rf: mm-c2] and that a
   ridge readout is not invariant to diagonalizing a linear memory [coudenhove2026: coud-c3], which bears on any
   diagonalized implementation of the memory (juniper-recurrence#248).
6. **For L4 and L0 (RQ1, RQ2).** The frozen-memory result [plmu2021] supports E2's prior; S4's Lemma 3.2 concerns LegS,
   so juniper-recurrence#248 needs the LegT matrix's own measurement (L0, N3), not this citation. Part 2 sharpens both:
   LegT (the LMU's) is time-invariant and LegS time-varying, so results about one do not carry over [hippo_train2022:
   htyh-c2]; every numerical study found concerns LegS or a diagonal relative (Part 3, RQ2); and the nearest test of
   a frozen LegT memory finds it the variant that suffers most when frozen, on non-financial tasks [s4d2022:
   s4d-c4], a caution for E2's prior that L4 can test directly. Part 3 retrieved the LegT system's own derivation: a
   naive realization of the Pade delay has exponentially growing state magnitudes, which the source normalizes
   [voelker2018: v18-c3], the nearest statement found to juniper-recurrence#248's question, still not a measurement.
7. **For L5 (RQ6).** No source shows a delta-t-aware model gaining on daily equity data; the trading-time clock rests on
   one index-level paper here, since French and Roll could not be retrieved.
8. **For the Overtoad (PR-1.3, Q6): the parameter values against raw-fetched sources** (part A, as part 2's result
   review corrected it; `q6_values_check.md`, `q6_values_check.json`). These sources are not E5 or PES evidence and
   enter no effect table. The Overtoad ratified PR-1.3's values at 2026-12-04T01:35:00Z, before anyone had read this
   check; by that ruling, anything it contradicts goes back to the Overtoad as a logged amendment before any result is
   read against it. Where the sources disagree by setting, each verdict names the setting it holds for.
   - c = 10 bp a round trip, defined as the half-spreads, commission and impact of a round trip at small size:
     **HIGH for small trades** on the spread and, from late 2019, on the total; **UNSOURCEABLE** for the total before
     late 2019; **LOW** against institutional round trips. The spread: S&P 500 stocks' effective spread, a round trip
     at small size, averaged 3.22 bp from the midpoint (2.73 bp from the micro-price), dollar-weighted across stocks, in
     a December 2015 week [hagstromer2021: q6-hag-c2]; the DJIA stocks' relative bid-ask spread fell from about 5 bp in
     2004 to about 3 bp in the years to 2017 [becker2018: bl-c5]; NYSE effective spreads had a mode near 5 bp in 2014
     [cz2022: q6-cz-c1]. Commission at small size: most retail brokers stopped charging it in late 2019, and in
     December 2021 to May 2023 six of seven retail accounts charged none [huang2024feds: q6-hjls-c1, q6-hjls-c3], while
     their $100 market orders, in stocks of every size, paid 9% to 53% of the quoted spread on average by broker
     [huang2024feds: q6-hjls-c4, q6-hjls-c7]. Impact at small size: the effective spread is a small liquidity
     demander's whole cost [nmv2016: q6-nmv-c2]. So from late 2019 the total at small size is the spread component,
     and 10 bp is about two to three times it on the 2014-2017 levels (no source here gives the large-cap spread in bp
     after 2017). Before late 2019 no source here prices a small trade's commission, so the total is unsourced there,
     and 10 bp is HIGH only if that commission was below about 5 to 7 bp a round trip. One manager's institutional
     trades of 1998-2011, impact and commissions included, cost 8.28 bp (median) to 10.04 bp (mean) per NYSE-AMEX
     trade, about 17 to 20 bp a round trip [fim2012: q6-fim-c7]: against that setting 10 bp is LOW. Two retail-cost
     articles the review named (Dyhrberg, Shkilko and Werner 2025; Schwarz et al. 2025) refused this client.
   - The general-collateral borrow fee, 0.25% to 0.5% a year (a reviewer's estimate that sets no part of c):
     **HIGH against realized loan fees**. 17 bp value-weighted in 2000-2001 [davolio2002: q6-dav-c2]; in 2004-2012,
     actual loan rates [dd2014: q6-dd-c5] averaged 3, 9, 11, 12, 13, 15, 19 and 31 bp in the fee-sorted deciles 1 to 8,
     so the source's "below 31 bp" is decile 8's value [dd2014: q6-dd-c3, q6-dd-c4]. Only Markit's indicative fee,
     rounded into buckets such as 25 and 37.5 bp until 2018 [dkr2025: q6-dkr-c4], with a mode of 50 bp at times in
     2016 [dkr2025: q6-dkr-c3], reaches the range. A 63-session short pays about 1 to 5 bp at realized fees (6 to 9 bp
     at the indicative buckets), not 6 to 13.
   - A market Sharpe ratio of 0.50: **HIGH against the century-long samples, SUPPORTED for the 25- to 30-year S&P 500
     windows ending in 2014 and 2016**. 0.374 annualized, 1871-2003 [ct2008: q6-ct-c1]; 0.42 for the market factor,
     1926-2015 [mm2017: q6-mm-c2]; 0.39 to 0.46 for the S&P 500 in 2007-2014 and 0.45 to 0.52 over 1990-2014 [rrz2016:
     rrz-c5, rrz-c5b, rrz-c5c]; 0.51 over 1987-2016 [gkx2020: q6-gkx-c1]. So 0.50 lies inside the recent windows and
     about 0.1 above the century-long samples, the long run PR-1.3 names. The 0.40 for 2002-2021 [we2023: we-c4] is a
     return-to-volatility ratio without the risk-free rate, not an excess-return Sharpe ratio.
   - A rise of 0.10 as the smallest acted on: **HIGH** against the smallest rises the sources call economically
     meaningful or significant, and inside, at the lower end, the rises they call substantial or large. The
     predictability literature calls a monthly R2 of 0.25% economically meaningful [ct2008: ct-c1, q6-ct-c2] and one
     near 0.5% economically significant [nrtz2014: q6-nrtz-c1]. By Campbell and Thompson's identity these are DeltaS^2
     of 0.030 to 0.061 a year, a Sharpe-ratio rise of 0.04 to 0.07 from 0.374. The proposal's DeltaS^2 of 0.11 is 1.8
     to 3.6 times larger. Rises the sources call substantial or large run from about 0.10 [mm2017: q6-mm-c4] to 0.26
     [gkx2020: q6-gkx-c2]. All four sources time the market index monthly, not single stocks at 1 to 63 sessions, and
     none states a minimum rise an investor acts on: their words describe the R2 they report, read here as the
     smallest rises they name, not as thresholds.
   - delta_3 = 0.02: **SUPPORTED on realized-variance and noise-floor-removed ratios (ruling (d)); a caution, not a
     verdict, on the raw daily-return-proxy ratio at short h**. On realized variance, close competitors differ by 0 to
     3% in mean QLIKE (HAR variants on 50 assets, 40 of them US large caps, 2015-2026; the mean of per-asset ratios)
     [brini2026: q6-brini-c3] and by 5% (HAR-D fitted per stock against HAR-D with market features, 93 large S&P 500
     stocks, 2015-2021) [zhang2023: q6-zhang-c1, zhang-c3]. On the S&P 500 in 2001-2008 the same GARCH-family pair
     differs far less under daily squared returns than under realized variance (TGARCH against GARCH(1,1) at one day:
     QL ratio 0.968 against 0.890 [bek2011: q6-bek-c6, q6-bek-c7]). That is 20% to 35% of the realized-variance
     difference across the four asymmetric models and HIS (L1's arithmetic; [bek2011: q6-bek-c12, q6-bek-c13]), so a
     2% margin on U3's h-1 proxy (RV_1 = y_1^2) corresponds to about 6% to 10% on realized variance; but BEK's Table 6
     marks each asymmetric model's 2.7% to 3.2% gain over GARCH(1,1) on squared returns as significant at 1% [bek2011:
     q6-bek-c10, q6-bek-c11], so gaps of that size were told apart, and ruling (d) puts delta_3 on the ratio with the
     proxy's noise floor removed. The proxy's additive noise term, QL under squared returns minus QL under realized
     variance, is near-constant across models (1.17 to 1.20). That is the mechanism the result review's L1F-9 named,
     here measured. Patton's IBM comparison loses significance from 5% to 10% when daily squared returns replace
     intraday proxies [patton2011: q6-patton-c8]. On 13 equity indexes, 2000-2012, HAR beats GJR-GARCH(1,1) at one day
     in every market, by 0.003 to 0.117 in mean QLIKE [kourtis2016: q6-kms-c6, q6-kms-c10, q6-kms-c11]; its QLIKE is
     the log form on realized volatility [kourtis2016: q6-kms-c4, q6-kms-c5], so these are differences, not ratios, and
     no source here gives a QLIKE ratio between HAR and GARCH(1,1) itself.
   Every derived number above is computed twice (`q6_values_check.json`, `derived`). Not used: the Kandel and
   Stambaugh working paper (a scan without a text layer); Bollerslev, Patton and Quaedvlieg's loss tables (their
   extraction interleaves columns). **What went back to the Overtoad as logged amendments** (the ruling's words; the
   orchestrator writes them; proposed text in `tmp/reeval/l1/proposed_prereg_note.txt`, its result-review section):
   c (HIGH for small trades, unsourced before late 2019, LOW at institutional size), the market Sharpe ratio (HIGH
   against the century-long samples), the 0.10 rise (HIGH against the smallest rises named), and the borrow fee
   (HIGH against realized fees: PR-1.3's remark that it is of the order of c at h 63 holds only at indicative fees;
   no ratified value moves). delta_3 is SUPPORTED under ruling (d), whose noise-floor removal answers the raw-proxy
   caution. **The outcome** (2026-12-04T07:21:04Z; `preregistration_phase1_log.md`): the Overtoad chose "Adopt source
   values (Recommended)": "c = 5 bp per round trip (small-trade spread plus zero commission, with margin). U2:
   market Sharpe 0.40 rising to 0.45 (Delta S^2 = 0.0425 a year). delta_3 stays 0.02. Written into the
   pre-registration's next version before any result is read against them." The other PR-1.3 values stand as
   ratified at 01:35:00Z; the borrow fee sets no part of c.

---

## 8. Not reached, and known limits

- **Part 5: what part 5 could not reach.** Part 5 logged 432 records not retrieved (P5-R 52, P5-J 32, P5-K 218, P5-S
  130; `tmp/reeval/l1/part5/not_retrieved.jsonl`, every route tried): closed publishers, SSRN-only reports (never
  fetched), refused or failing hosts, and the eight NBER reports, whose series was in maintenance all day;
  `lin2025chart` stays retrieved only by part 4's fetch (its host fails TLS). In all, 847 reports are sought and not
  retrieved (`prisma.json`, `retrieval`); the records kept and never sought, the seeds not run and the rounds not
  started are Part 1.3's limit statement.

- **Part 5's result review: what it adds to the limit.** P5-S's title-level decisions made by keyword rules without the
  title being read are re-coded not screened (C5-2; `tmp/reeval/l1/editor_p5/rescreen_review5.jsonl`, 2,962 decisions on
  2,673 OpenAlex records): the build, which counts a record once after its duplicate detection, finds 2,599 records not
  screened at title level (round 2 543, round 3 1,935, round 4 121; the other 74 are one report with a record another
  decision screened), each leaving its round incomplete; part 5's budget being spent (v1.3 PR-0.7 (22)), none is
  screened now. 48 kept records were retrieved and not assessed in full text (21 of them by part 5's forks; 16 of the 48
  stopped for budget), listed per round (`prisma.json`, `stopping_rule.rounds`, `kept_retrieved_not_assessed`; C5-5),
  and the 847 reports sought and not retrieved are placed per round (rounds 1 to 5: 18, 278, 287, 177 and 42; 45 in no
  round). Lane F5 re-fetched 167 of the 168 sources it drew from their identifiers alone; `oaw3129107627` (a study of
  firms tracked by Seeking Alpha) could not be re-fetched, its only route failing TLS, and its one effect is unmapped,
  so no count rests on it; `lin2025chart` stays retrieved only by part 4's fetch.

- **Part 4: routes for the reports not retrieved (item 7, P4-W), and what part 4 could not reach.** P4-W sought again
  every report part 2 and part 3 had not retrieved (89, less a thesis PR-5.1 does not admit), by every location OpenAlex
  lists (`fetch oa --max 50`), the authors' own pages and their institutions' repositories, working-paper series,
  publisher open access and arXiv, and Bossaerts and Hillion (1999) among the studies Welch and Goyal cite. It retrieved
  and cataloged seven of them (`p4w_bs2012`, `p4w_dejong2019`, `p4w_jaeger2004`, `p4w_ll2019rf`, `p4w_lvn2008`,
  `p4w_oaw4362589500`, `p4w_sv2020covid`) and excluded one in full text (`oaw4388536382`, FT-NOOOS); 82 remain not
  retrieved, each with the day's routes in `tmp/reeval/l1/part4/not_retrieved.jsonl` (open copies that answered this
  client with HTTP 403 or a bot-check page, not passed; NBER's site under maintenance throughout the session; closed
  publishers; SSRN-only copies, not used). Two plan roots stay not retrieved: Rapach, Strauss and Zhou (2010) and
  Jegadeesh (1990). The authors' reply to a comment on Farmer, Schmidt and Timmermann's Pockets of Predictability, which
  reports a look-ahead coding error, was fetched but not cataloged (`tmp/reeval/l1/part4/P4-W/SUMMARY.txt`); the
  source's counted unit fails S1 in any case. The other processes' not-retrieved lines: P4-F 12, P4-K 182, P4-S 3, P4-X
  95. In all, 391 reports sought are not retrieved (`prisma.json`, `retrieval`).
- **Part 4's result review: what it could not re-fetch.** Lane F4 re-fetched 53 of the 54 sources it drew, each by a
  route derived from its identifiers alone; Lin et al.'s chart network (`lin2025chart`), whose only admitted route is
  the publisher's PDF that OpenAlex and Crossref list, failed TLS on eight attempts (2026-12-10, 18:08Z to 18:30Z), so
  its excerpts, its rank IC of 0.048 and its grades rest on the line's own fetch, and it counts in the cross-sectional
  and (after C4-2) own-ticker cells at h 5 to 63. Jank's EconStor copy (`oaw3121403382`) came back with another sha256,
  every excerpt present: EconStor regenerates the bytes it serves (F4-10, as F3-7 found).

- **Part 3: routes for part 2's 29 unreachable reports (item 4, P3-U).** Each was sought again by every location
  OpenAlex lists (`oa --max 50` for every DOI), the authors' own pages and their institutions' repositories,
  working-paper series, publisher open access and arXiv; every route tried is in `tmp/reeval/l1/part3/not_retrieved.jsonl`
  (and every attempt in `tmp/reeval/l1/raw/attempts.jsonl`). Eight were retrieved and cataloged: Goyal, Welch and
  Zafirov (a plan root: the published Open Access PDF on the first author's own site), Clark and West (a plan root: NBER
  Technical Working Paper 326), Chordia, Goyal and Saretto, Jacobs and Mueller, Bailey, Borwein, Lopez de Prado and Zhu,
  Voelker and Eliasmith (2018), the PRISMA 2020 statement (its PLOS Medicine co-publication) and Marconi (2026, its arXiv
  version). Three of these are publisher PDFs posted on an author's own site, a route the brief admits ("the authors' own
  pages"): Goyal, Welch and Zafirov's is Open Access in any case; Chordia, Goyal and Saretto's carries a university's
  license download stamp ("by Universite and EPFL Lausanne user on 01 May 2020"), and no admitted route that serves it
  was reachable (UNIL's repository pages are script applications; the Swiss Finance Institute series links SSRN);
  Voelker and Eliasmith's is the MIT Press PDF (no download stamp) on the authors' lab site. All three are named here for
  the result review; Goyal's two files are on Google Drive, linked from his own site. Still not retrieved (21): the plan's roots Rapach, Strauss
  and Zhou (2010), Jegadeesh (1990) and French and Roll (1986); Dong, Li, Rapach and Zhou; Dangl and Halling (the only
  open copy still fails TLS verification, not bypassed); Avramov, Cheng and Metzker; Han; Nelson; Barclay, Litzenberger
  and Warner; Jones, Kaul and Lipson; the Tsiakas (2008) article; Daul et al.; Basak et al.; Wang et al. (2023); Lee et
  al. (2025); Zhang et al. (2023, Legendre state-space models); Kelly et al. (2025) on the virtue of complexity, Buncic
  and Cartea et al. (SSRN only); the M4 report; and Kim (2013, its host's DNS fails).
- **Part 3: the other reports not retrieved** (`tmp/reeval/l1/part3/not_retrieved.jsonl`, each line with the routes
  tried). Of item 2's records (P3-K), 15: Rapach, Strauss and Zhou (2013), Cenesizoglu and Timmermann (2012), Cooper
  and Priestley (2009), Hansen and Lunde (2006), Forsberg and Ghysels (2007), Loudon, Watt and Yadav (2000), Bajgrowicz
  and Scaillet (2012: its accepted version is public, but no file path to it was found), Chordia, Subrahmanyam and Tong
  (2014), Hsu et al. (2016: a login), Laniewski et al. (2025), Jaeger and Haas (2004), Sarkar et al. (2026), Partington
  (2004), the feedforward LMU (Chilkuri and Eliasmith 2021: OpenReview refused this client) and de Jong et al. (2019).
  Of the snowballing and the follow-up (P3-S1, P3-S2, P3-U): 44 of P3-S1's records (19 closed at the publisher, 9 with SSRN as the only open location, 9 whose open links answered HTTP 403 or 404 or served a page without the report, 7 with no PDF location at all), 8 of P3-S2's (Kadan and Tang 2020; Chabi-Yo, Dim and Vilkov 2023, HTTP 500; Bali et al. 2023, HTTP 403; Liu 2008, a repository's HTML page; Simin 2008, Xu 2004 and Pettenuzzo and Timmermann 2011, SSRN only; and Ang and Bekaert 2007, below) and 2 of P3-U's follow-up (HTTP 403). Two retrieved files could not be read, NBER
  scans whose text layers are unusable (Andersen and Bollerslev 1998; Ang and Bekaert 2007): retrieved and not
  assessed, neither cataloged nor excluded on merit. Three cataloged sources rest on publisher PDFs reposted by a third
  party at a host OpenAlex and RePEc list (`down.aefweb.net`: Huang, Jiang, Tu and Zhou, a JSTOR download; Jiang, Lee,
  Martin and Zhou; and part 2's Rapach, Ringgenberg and Zhou), named here for the result review. The host names no owner (its root
  serves a default server page, and `www.aefweb.net` fails TLS certificate verification, not bypassed); OpenAlex lists
  an admitted copy for two of the three (Singapore Management University's InK repository for Huang et al.; Brigham
  Young University's ScholarsArchive for Jiang et al.), and on 2026-12-08 both refused an automated client (a challenge
  page; HTTP 403). Other part-3 copies outside the publisher, arXiv, a working-paper series or an institutional
  repository: Li, Ng and Swaminathan's manuscript on LSV Asset Management's site (an author's firm), Jacobs and
  Mueller's accepted version on a Humboldt University finance seminar's page, the AEA meeting's copy of Pettenuzzo,
  Timmermann and Valkanov, and the authors' own pages of Elliott, Gargano and Timmermann and of Cheng et al. Each of
  these eleven entries, and Jheng et al.'s published article on Zenodo (CC BY 4.0, an open repository), now records its
  serving host, the host's owner (or that none is named) and whether an admitted route lists the same report
  (`catalogue.json`, `provenance_review3`; the result review's F3-3 and F3-4); all are kept, flagged, and whether the
  third-party reposts and the licensed download are admitted is listed for the Overtoad (Part 9). The result review could
  not re-fetch Li, Ng and Swaminathan's copy (its host ended the TLS handshake), so that entry's excerpts rest on part
  3's fetch alone (F3-6); EconStor serves a differently stamped byte stream on every download, so its copies match a
  re-fetch by their extraction, not by sha256 (F3-7, as L1F-21 found in part 1).
- The bullets below are v0.6's (part 2's state), kept as part 2 left them.

- **Not retrieved (30 reports; `prisma.json`, `retrieval`): 29 unreachable, and a PhD thesis.** The plan's roots Goyal, Welch and Zafirov (the publisher
  and two repositories refuse automated clients; only landing pages were fetched), Rapach, Strauss and Zhou (2010),
  Jegadeesh (1990), Clark and West and French and Roll (1986); the index sources Dong, Li, Rapach and Zhou (2022) and
  Dangl and Halling (2012, whose only open copy failed TLS verification, not bypassed); the RQ4 and RQ9 candidates
  Avramov, Cheng and Metzker (2023; only a third-party slide summary was fetched), Jacobs and Mueller (2020), Chordia,
  Goyal and Saretto (2020), Han (2022), Daul et al. (2022) and Wang et al. (2023); the RQ6 candidates Nelson (1991),
  Barclay, Litzenberger and Warner (1990), the Tsiakas (2008) article and Jones, Kaul and Lipson (1994); the RQ7 and
  RQ1 records Buncic (2025), Cartea et al. (2025) and Kelly et al. (2025) on the virtue of complexity (SSRN only),
  Voelker and Eliasmith (2018) and Zhang et al. (2023) on Legendre state-space models; Basak et al. (2019), Lee et al.
  (2025), Marconi (2026), the M4 report (2020); part 1's Bailey et al. (2014), Kim (2013) and the PRISMA 2020
  statement. The 30th is Tobek (2019), a PhD thesis seen only through its repository landing page, which PR-5.1 does
  not admit (part 2 counted the landing page as the report: C2-9). SSRN was not used (Part 1.1). Published versions not open where a working paper was cataloged: Neely,
  Rapach, Tu and Zhou; Ferreira and Santa-Clara; Lehmann; and part 1's "WP" entries.
- **Kept and never sought: 41 records** (Part 1.2), listed in `prisma.json` (`kept_at_screening_never_sought`).
- **Snowballing:** round 3 not run; most citers of the keyword-filtered forward sets unscreened (Part 1.3); four
  priority-2 arXiv searches failed (HTTP 429) and stayed unscreened.
- **Unscreened sources the synthesis uses:** part 3 screened wan2026collapse, huang2026pretrained and m6_2023 (item 5;
  Part 3, RQ8). Still unscreened: tsiakas2004 (an index volatility claim, RQ6), which no part's work list named, and
  patton2011 (theory).
- **The Q6 check's gaps (Part 7, item 8):** part A logged three queries, all on spread estimators, and no search for
  delta_3, c's small-size setting or the Sharpe values; the part-2 result review's lane C2 found, with one query each,
  open sources the check had not read, and the review logged those two queries in the Q6 stream and cataloged two of
  the sources: Huang, Jorion, Lee and Schwarz (FEDS 2024-080; commission-free retail orders, 2021-2023) and Kourtis,
  Markellos and Symeonidis (J. Futures Markets 2016; HAR against GJR-GARCH(1,1) by QLIKE on 13 indexes). Two more,
  Schwarz et al. (JF 2025) and Dyhrberg, Shkilko and Werner (JFE 2025), refused this client (HTTP 403). Still missing:
  the large-cap spread in bp after 2017, a small trade's commission before late 2019, and a QLIKE ratio between HAR
  and GARCH(1,1) itself on the same daily data; Andersen, Bollerslev and Meddahi (2005), which corrects forecast
  evaluation for proxy noise, could not be retrieved; Kandel and Stambaugh's working paper has no text layer.
- Excerpts come from working papers where marked "WP" or where `fetched_version` says so; the published versions may
  differ (they do for Hansen and Lunde).
- Crossref metadata errors met: NBER w10483's first author is recorded as "Goval" (Goyal), and the Data Intelligence
  title double-escapes its ampersand; the catalog records what Crossref holds, with a note.
- Timestamps: worker B1 stamped some of its log lines and decision records 00:38Z to 01:25Z while it ran 00:20Z to
  00:50Z (its `SUMMARY.txt`); the entries' `added_utc` fields were corrected, the shared JSON-lines records were not.

---

## 9. What part 5 did, and what remains

Part 5 (2026-12-11, from 12:14:50Z; brief `tmp/reeval/briefs/L1_PART5.md`) is the one bounded part of line L1 the
Overtoad ruled before L5's pre-registration ("Bounded part 5, then L5", 2026-12-10T22:53:54Z: about 4 hours, round 5's
seeds and the kept records that can bear on E5 or PES first; v1.3 PR-5.6 and PR-0.7 (22)). It took v0.10's Part 9, "What
remains", item 3 (coverage) as its work list in that order, under v1.3 and the part-5 protocol. Step 0: the part-5
protocol (`protocol_part5.md`, P5-1 to P5-8), its sha256 recorded (`b9963105...`, 12:22:11Z) before any change and given
to every fork. Step 1 (P5-A, before any part-5 record was screened): v1.3's catalog changes (S1, S2, Q6, S10), shown by
a rebuild on a snapshot of part 4's inputs plus step 1's files to move no PES cell and no PR-5.4 row (Parts 1.3 and 5);
a seventh record S2 reaches (`oaw4366732161`, P4-F's FT-HORIZON for an unstated horizon) was found after that rebuild
had been read and was cataloged the same way (post hoc as to its timing, PR-0.5; it moves no count but its round's).
Forks: four forks of P5-A ran items 1 to 4, at most five processes at once, each owning the keys it claimed in an
append-only registry (`tmp/reeval/l1/part5/claims_registry.jsonl`; P5-A pre-claimed the 4,545 kept records never sought
for P5-J and P5-K). They fetched candidate sets and full texts from about 12:24Z but recorded no screening or full-text
decision and created no catalog entry before `tmp/reeval/l1/part5/STEP1_DONE.txt` (12:36:50Z;
`tmp/reeval/l1/part5/P5-A/gate_check.py` finds none). Every fork stopped at its 200-turn limit at least once (P5-J four
times, P5-R, P5-K and P5-S three times each) and was resumed from its own files with its budget unchanged; P5-S, its
seeds all run by about 13:30Z, then took its conventions' last clause: the kept records only it had kept. No fork
started a new record after T0 + 2 h 45 min (14:59:50Z), and only P5-A ran the build and `verify ... run`. Per process
(each process's latest full-text line per record; the records it logged not retrieved):

| process | items | queries (records screened at title level; kept) | full-text decisions (the latest per record) | not retrieved (records) | cataloged (bearing on E5 or PES) |
| --- | --- | --- | --- | --- | --- |
| P5-A | step 1 (S1, S2, Q6, S10) | 10 metadata queries (0; 0) | cataloged 10 (the result review restored one to FT-HORIZON: F5-11) | 0 | 10 (3); 9 (2) after the result review (F5-11, C5-7) |
| P5-R | round 5; NBER's retries; lin2025chart | 35 (1,420; 657) | FT-ASSET 3, FT-NOOOS 11, FT-REVIEW 3, FT-TOPIC 6, FT-TYPE 3, cataloged 68 | 52 | 68 (45) |
| P5-J | kept records never sought, rounds 1 and 2 and database searches | 0 (0; 0) | FT-ASSET 1, FT-HORIZON 1, FT-NOOOS 12, FT-REVIEW 2, FT-SUPERSEDED 2, FT-TOPIC 1, cataloged 109, not_assessed 8 | 32 | 109 (105) |
| P5-K | kept records never sought, rounds 3 and 4 | 3 (0; 0) | FT-ASSET 1, FT-HORIZON 5, FT-NOOOS 15, FT-REVIEW 1, FT-SUPERSEDED 1, FT-TOPIC 6, FT-TYPE 8, cataloged 101, not_assessed 8 | 218 | 101 (78) |
| P5-S | seeds of rounds 2 to 4 not run | 382 (22,611; 8,212) | FT-ASSET 2, FT-DUP 1, FT-HORIZON 1, FT-NOOOS 5, FT-TOPIC 2, FT-TYPE 1, cataloged 44, not_assessed 5 | 130 | 44 (18) |

**The order of the work** (the result review's C5-9). The ruling and the brief put round 5's seeds and the kept records
that can bear on E5 or PES first, the seeds of rounds 2 to 4 third. P5-A gave each of its four forks one item from T0,
in parallel (`tmp/reeval/l1/part5/CONVENTIONS_P5.txt`): P5-R round 5 (item 1), then NBER's retries and `lin2025chart`
(item 4); P5-J and P5-K the kept records (item 2); P5-S the seeds of rounds 2 to 4 (item 3) and, its seeds run by about
13:30Z, the kept records only it had kept. At the budget's end item 3 was finished (184 seeds) while items 1 and 2 were
not (73 round-5 seeds not run; 203 of P5-J's and 32 of P5-K's T1 records not reached): a defensible allocation, but a
choice that shaped the coverage Part 1.3 states as a limit.

1. **Round 5** (P5-R): round 5 ran from round 4's additions as counted after step 1 (the five) and, as they landed, from
   round-4 additions P5-K cataloged (S6): 35 logged queries, 235 records kept at title level. P5-R cataloged 68 sources
   (45 bearing on E5 or PES; one mapped statistic, a Chinese A-shares rank IC, outside classes 0 and 1), excluded 23 in
   full text (three theses FT-TYPE), coded 3 discovery only and logged 52 not retrieved (the NBER records among them).
   Round 5 is not complete: 99 of its kept records are never sought (82 triaged T1) and 73 of its 90 seeds (the round-4
   additions part 5 kept making) are not run. P5-R also applied S2 to 20 sources whose horizon is never stated (claims
   only, not bearing). Eight records P5-R had triaged as round 5's were first returned by earlier rounds' queries
   (P5-S's): the build places them there (S5, S9).

2. **The kept records that can bear on E5 or PES** (P5-J for rounds 1 and 2 and the database searches' records, P5-K for
   rounds 3 and 4): P5-A pre-claimed the 4,545 records part 4 left kept and never sought; P5-J (rounds 1 and 2, and the
   database searches' 15) and P5-K (rounds 3 and 4) triaged every one by title and saved abstract before reading any
   full text (T1a 30 and 21, T1 341 and 375, T2 634 and 1,553, T3 514 and 1,077) and assessed in that order. P5-J
   cataloged 109 (105 bearing), excluded 17, coded 2 discovery only, left 8 retrieved and not assessed and logged 32 not
   retrieved; P5-K cataloged 101 (78 bearing), excluded 37, left 8 not assessed and logged 218 not retrieved. Every T1a
   record of both lists is decided, and P5-K's round-4 T1 records; 203 of P5-J's T1 records and 32 of P5-K's round-3 T1
   records were not reached (most closed or SSRN-only). Of the three mapped class-0 or class-1 return effects at h 1 to
   10 among them as part 5 delivered them, one passes its unit: Kwiatkowski and Chudziak's median daily rank IC over
   110 S&P 500 stocks (`kc-median8-rankic-1d` [oaw4416078683]; S3 UNCLEAR), which PR-5.4 read at h 1 and 2 until R4 of
   2026-12-11T22:32:51Z made it class 2, with the other two (`pgc-sp-ic-1d` and Ito et al.'s hit rate, which the result
   review left unmapped). P5-S's own kept records
   (2,927 claimed): triage T1a 13, T1 440, T2 1,478, T3 996; 44 cataloged (18 bearing), 12 excluded, 5 not assessed, 130
   not retrieved, 2,736 not reached.

3. **The seeds of rounds 2 to 4 not run in every direction** (P5-S): all 184 seeds it was given ran in every direction
   missing (round 2: 51 backward, 35 forward, 16 with no citer; round 3: 113 and 92, 21; round 4: 20 and 13, 7), the
   keyword filters of 17 large forward sets written before any citer was seen and every all-citer count logged; its 382
   queries were screened at title level (22,611 decisions, 4,946 distinct records kept, 2,936 only by P5-S). **A
   selection risk**: 3,046 of its title-level exclusions (E-TOPIC) were made by a keyword rule, titles with none of its
   read terms not read one by one (rule A 464, rule B 2,582); targeted audits re-kept 31 of 90 and 37 of 176 rule decisions (most of them rule B), 1
   of 19 in a rule-A check, and 6 of a random sample of 120 rule-B decisions (5.0%; 95% interval 2.3% to 10.5%), and
   2,735 rule decisions stay unread, about 115 misses expected among the rule-B ones by that rate
   (`tmp/reeval/l1/part5/P5-S/rule_decisions.tsv`, `audit_b2.txt`). Seeds made by part 5's own additions to rounds 1 to
   4, and step 1's seventh record, were not in its list: Part 1.3 counts them as seeds not run. The result review re-coded the
   unread rule decisions not screened (C5-2; 2,599 records after the build's duplicate detection: Part 1.3).

4. **NBER's retries and `lin2025chart`** (P5-R): all seven NBER URLs of the eight records part 4 logged in maintenance
   redirected to the maintenance page again (about 12:42Z, 12:58Z and 13:43Z); the other listed routes failed (CiteSeerX
   and an author's page, HTTP 404); none was retrieved and each carries a part-5 not-retrieved line with every route
   tried. `lin2025chart`'s only route (the publisher's PDF at inatgi.net, which OpenAlex lists) failed TLS again (SSL
   EOF, about 12:59Z; never bypassed), OpenAlex lists no other location and a discovery search found none, so P4-K's raw
   bytes stay its only copy and the result review cannot re-fetch it.

5. **The remaining kept records, and rounds 6 and on**: not reached. 6,890 records kept at title level stay never sought
   (round 1 103, round 2 1,987, round 3 2,803, round 4 1,890, round 5 99, plus 8 kept only by database searches; by part
   5's triage: T1 554, T2 3,672, T3 2,594, not triaged 70); 243 seeds are not run in every direction; round 6 and every
   later round not started (Part 1.3).

**Process defects** (none moving a count unless it says so): P5-S's keyword-rule exclusions (item 3); P5-S assessed
round-3 T1 records 93 to 118 after 119 to 196 (order only); P5-K appended 6 duplicate not-retrieved and 2 duplicate
route-key lines (identical; the build reads by record); P5-J replaced two ledger lines (a placeholder time, a truncated
URL; the later line governs); P5-K fixed a null evaluation period that stopped a trial build; and P5-A's integration
made two post hoc corrections (PR-0.5), recorded in `additions_part5.json` and the build: 43 effects in 22 of P5-J's
entries carried kind labels outside PR-2.2's kinds (for example option-implied, macro-financial, cross-market,
own-index), which kept them out of every PES cell, and were mapped to PR-2.2's kinds
(`util/ad-hoc/2026-12-11_lmu_reeval_l1_part5_edits.py --integration`; the market-wide cells at h 21, 42 and 63 gain
sources, no cell's state moves), and the build's triage reader read two forks' files by the wrong column (the coverage
limit's triage counts only). Tool defects seen: the fetch tool's `arxiv` raises a parse error on a rate-limited answer, `verify check` reports FAIL on an arXiv 429 or 503, and OpenAlex answered HTTP 429 to title searches from about 14:38Z; the result review's editor fixed the first two (`fetch arxiv` and `search arxiv` ask again after a rate-limited answer and report one that persists as a failed query; `verify` asks again before it reports, and a check that still could not run stays a FAIL with that reason).

**What remains** (L1 computes neither a PES value nor an E5 verdict):

1. L5's pre-registration is next (v1.3 PR-0.7 (22) and PR-5.6's last bullet): it fixes PES_h,k from this catalog's cells as
   the re-edit to the rulings of 2026-12-11T22:32:51Z leaves them (v1.5, Part 9, unchanged from v1.3 but for C3-16's widening to a market-wide median) and records SESOI_u,h and m_u, which E5's verdicts need; it proceeds whatever PR-5.6's state, with the
   coverage reported as a limit (Part 1.3). The counts here say only where PR-2.2's rule can produce a value (24 of 24
   cells under v1.4 after the re-edit; 20 under v1.3 after the result review; 24 as part 5 delivered them) and what PR-5.4 would see (Part 6).

2. **The Overtoad's rulings.** Every reading v0.10 listed for a ruling was ruled at 2026-12-10T22:53:54Z and is v1.3's
   text (post hoc, PR-0.5): Q1 and Q2 (adopted as candidate A) and Q3 to Q6 (confirmed) in PR-2.2, PR-2.3 and PR-5.2
   (Part 5); S1 to S10 (adopted as recommended) in PR-5.1 and PR-5.6 (Part 1.3); and the next step, "Bounded part 5,
   then L5", in PR-5.6 and PR-0.7 (22) (this Part). The readings part 5 fixed where v1.3's text left a choice are in
   `tmp/reeval/l1/proposed_prereg_note.txt` (its part-5 section, p5-a to p5-g, fixed in the protocol or at step 1, and
   p5-h to p5-l, raised during the work: an overnight close-to-open horizon read as 0 sessions under S4 (FT-HORIZON); a
   score that rescales a mean rank correlation exactly, left unmapped; a horizon given in time steps whose unit is not
   stated, read as never stated (S2); Q2's constant where the training data's sign is not printed (the source's own
   always-up baseline taken, in 9 effects of 6 entries, none passing its unit); and P5-J's readings (11) to (19) and
   P5-K's S2 grade of a target that starts before the forecast origin, in their `SUMMARY.txt` files), none needed before a PES value or an E5 verdict as part 5 delivered them. The result review's editor listed for the Overtoad, with the counts under each answer, the readings it decided or left open that move counts (`tmp/reeval/l1/editor_p5/RULINGS_NEEDED.txt`), all ruled at 2026-12-11T22:32:51Z and carried by the pre-registration's v1.4 (R1 and R2 as candidate B, R3 as candidate A, R4 as candidate B, A1 to A5 as recommended): C5-1's kind of an index's own past, F5-5's cross-section membership, Q2's constant for Ito et al. (p5-k, which now matters: Ito et al.'s unit passes) and P5-1's large-cap sentence (F5-2), each before L5's pre-registration fixes any PES value or before an E5 verdict, and the accounting readings (p5-a with C5-3, p5-e with C5-7, F5-11), which no longer gate L5's pre-registration. The re-edit's editor listed the scope decision and the readings it applied that move counts: the scope, a median over specifications only some of which take an index's own past, an index's realized variance used as a risk predictor (not its own past, as applied), and a statistic pooled over stocks and index funds together (market-wide as well, as applied), before L5's pre-registration fixes any PES value; Fons et al.'s membership before any E5 verdict. The Overtoad confirmed each as applied at 2026-12-12T04:26:35Z (S1 to S4, and S9 with lane K8's K8-4 on Martin and Wagner's coverage gap: the log's two rows of that time; the candidate texts archived as `reports/2026-12-03_lmu-skill-reevaluation/validation/prereg-v1_5-rulings/RULINGS_NEEDED.txt`), so the catalog does not change; the pre-registration's v1.5 carries the texts of S2, S3 and S4.

3. **Coverage, as a limit** (Part 1.3; `prisma.json`, `stopping_rule.coverage_limit_part5`): PR-5.6's rule is NOT MET:
   6,890 records kept at title level are never sought (round 1 103, round 2 1,987, round 3 2,803, round 4 1,890, round 5
   99; part 5's triage classed T1 554, T2 3,672, T3 2,594, not triaged 70), 2,599 records were coded at title level by P5-S's keyword rules without being read, so not screened (round 2 543, round 3 1,935, round 4 121: the result review's C5-2), 48 kept records were retrieved and not assessed (21 of them in part 5: C5-5), 243 seeds are not run in every direction,
   round 6 and every later round not started, and 847 reports stay not retrieved (Part 8). It is a budget stop, never
   the rule met. On the counts after the re-edit to the rulings of 2026-12-11T22:32:51Z, PES_h,k is determinable in 24 of 24 cells, every one at class 2 (portfolios, indexes, or individual stocks of any universe), never at class 0 or 1, and PR-5.4's rows hold one value at h 1
   and 2 (no bound of the same statistic), one at h 3 to 10 (its one-sided lower bound above 0), two at h 21 and 42 and
   one at h 63 (no bound): class-0 or class-1 evidence with a bound of its statistic is what would change what PR-5.4
   sees.

### What part 4 did (v0.10's Part 9, kept as a record)

Part 4 (2026-12-10, from 14:49:58Z; brief `tmp/reeval/briefs/L1_PART4.md`) took v0.8's Part 9, item 3 (coverage) as its
work list, in the brief's order, under v1.2 and the part-4 protocol. Item by item:

0. **The part-4 protocol** (`protocol_part4.md`, P4-1 to P4-8): written and its sha256 recorded (`7c1b39ae...`,
   2026-12-10T14:58:07Z) before any grade, build rule, fetch tool or screening change, and given to every fork before it
   screened anything. **Step 1, `fetch refs`**: Part 1.1 (30 ids recovered in 20 backward sets; five new records kept).
   **Step 2, the build**: R4 and R5 in the counted effect and its value, the one bearing function and the scoped
   stopping-rule accounting (Parts 1.3 and 5). **Forks.** Items 1 to 8 ran as forks of P4-A, at most five processes at
   once, each owning the keys it claimed in an append-only registry (`tmp/reeval/l1/part4/claims_registry.jsonl`); a
   sixth, P4-X, took over P4-W's slot when P4-W finished (15:53:40Z) and assessed the kept records of items 2 and 5 that
   no process had claimed. No fork started a new record after T0 + 3 h (17:49:58Z), and only P4-A ran the build and
   `verify ... run`. Per process (each process's latest full-text line per record; the records it logged not retrieved):

| process | items | queries (records screened at title level; kept) | full-text decisions (the latest per record) | not retrieved (records) | cataloged (bearing on E5 or PES) |
| --- | --- | --- | --- | --- | --- |
| P4-A | step 1; item 6 | 20 (30; 6) | none | 0 | 0 (0) |
| P4-W | items 1 and 7 | 0 (0; 0) | FT-NOOOS 2, cataloged 10 | 82 | 10 (7) |
| P4-F | item 2 | 15 (2,144; 831) | FT-ASSET 3, FT-HORIZON 2, FT-NOOOS 2, FT-REVIEW 1, FT-TOPIC 2, cataloged 67, not_assessed 3 | 12 | 67 (67) |
| P4-K | items 3 and 4 | 8 (0; 0) | FT-ASSET 4, FT-DUP 6, FT-NOOOS 10, FT-SUPERSEDED 1, cataloged 88 | 182 | 88 (86) |
| P4-S | items 5 and 8 | 399 (21,686; 8,137) | FT-HORIZON 1, FT-NOOOS 1, cataloged 12 | 3 | 12 (11) |
| P4-X | kept records of items 2 and 5 | 0 (0; 0) | FT-HORIZON 6, FT-NOOOS 11, FT-REVIEW 2, FT-TOPIC 2, FT-TYPE 1, cataloged 63, not_assessed 9 | 95 | 63 (62) |

1. **Item 1, the out-of-sample studies Welch and Goyal cite** (P4-W): all six were sought by identifier. Four were
   retrieved and cataloged: Goyal and Welch (2003), Guo (2006; the record v0.8 named "Rapach and Wohar" is Guo's by its
   DOI, 10.1086/499134), Lettau and Van Nieuwerburgh (2008, read as their 2006 working paper) and Inoue and Kilian
   (2005, theory and simulation, which does not bear on E5 or PES). Polk, Thompson and Vuolteenaho (2006) was excluded
   in full text (FT-NOOOS), and Bossaerts and Hillion (1999) was not retrieved. No unit of the three that bear passes
   PR-5.2's screen, so no PES cell's state and no PR-5.4 row moves on them.
2. **Item 2, the nine keyword-filtered forward sets** (P4-F; the result review's C3-6): each set was paged to its end
   inside its logged filter and every matching citer screened at title level: 2,144 citers (OpenAlex's in-filter counts
   had grown since the sets were logged), 709 distinct records kept. Of these, P4-F cataloged 67 (67 bearing on E5 or
   PES), excluded 10 in full text and logged 12 not retrieved; P4-X took 23 more into the catalog. Every set is complete
   within its filter at title level; no set's kept records are all assessed.
3. **Item 3, the 58 records part 3's re-screen of part 2's E-PRIORITY codes kept and never sought** (P4-K; C3-11): part
   4 cataloged 17, excluded 2 in full text and logged 39 not retrieved; none is still kept and never sought (Part 1.2).
4. **Item 4, the other kept records never sought** (round 2's 799 and round 3's 370 at part 3's count, and step 1's
   five; P4-K): triaged by title into four tiers, an order of work and never an exclusion, those bearing on E5 or PES
   first. P4-K cataloged 71 of them (70 bearing), excluded 19 in full text and logged 142 not retrieved; the rest were
   not reached and stay kept and never sought (Part 1.3 counts them by round).
5. **Item 5, round 3's 26 unrun seeds and P3-S1's unrun last step** (P4-S): it ran forward from the 12 round-2 roots
   (keyword-filtered where large, each filter stated before any citer was seen), part 3's 26 seeds and four forward sets
   in round 3, and, as they landed, the seeds part 4's additions to rounds 1 and 2 created; it re-screened part 1's
   E-PRIORITY records (Part 1.2) and cataloged 7 sources (7 bearing). P4-X assessed kept records of these rounds too (40
   cataloged). Part 4's additions kept landing during the session, so rounds 2 and 3 still hold seeds not run (50 of 79
   and 109 of 172; Part 1.3).
6. **Item 6, `tsiakas2004` and `patton2011`** (P4-A, `util/ad-hoc/2026-12-10_lmu_reeval_l1_part4_edits.py`): both
   screened under PR-5.2 for the first time; each one's single unit fails (S1 and S3 respectively), and both are claims
   about volatility, so no count moves.
7. **Item 7, the reports not retrieved** (P4-W): Part 8.
8. **Item 8, rounds 4 and on** (P4-S): round 4 ran from round 3's additions as logged by about 17:22Z, part 3's 17 and
   part 4's, and added 5 (4 bearing), so a round 5 is needed; it was not started (the budget). Round 3's additions
   cataloged after round 4's queries are round 4's 17 seeds not run.

   **Process defects, none moving a count**: P4-S's part-4 re-screen lines are logged twice each (identical; the build
   reads the last); P4-X logged a not-retrieved line for a record P4-F had claimed and also logged (the build counts
   each report once); P4-F fetched one record after its claim had been refused (the fetch failed and saved nothing).
   Every fork's own record is its `SUMMARY.txt` under `tmp/reeval/l1/part4/`.

**The result review of part 4** (2026-12-10, two lanes, F4 and C4; Validation record, "Result review, part 4"): 25
findings, 7 MAJOR, 8 MINOR and 10 NIT, none a BLOCKER, every one accepted (two in part). Its editor failed four units
part 4 had passed, put two own-past models in the own-ticker kind as well, moved Feng et al.'s live ratings out of class
1, flagged Chue and Xu's quarterly effect a headline and mapped Zhang's hit rate against its train-mean constant (Part
5's part-4 block, each with what it moves alone), and corrected the stopping rule's accounting: six records resolved in
full text as duplicates are no longer kept and never sought, and the citers outside the keyword filters are a lower
bound where a filtered set logged no count of all citers (Part 1.3). The determinable cells stay 17 of 24, a different
17, and PR-5.4's class-0 and class-1 values fall to one from one group at h 3 to 10 and two from two groups at h 21
(`determinability.json`, `review4_counts_both_ways`, both ways).

**What remains before any PES value or E5 verdict is computed** (L1 computes neither):

1. PES_h,k is L5's pre-registration's to fix from this catalog's cells (v1.2, Part 9); E5's verdicts need SESOI_u,h and
   m_u, which L5's pre-registration records. The counts here say only where PR-2.2's rule can produce a value and what
   PR-5.4 would see. L5's pre-registration no longer waits for PR-5.6's scoped rule, which is NOT MET: after one more budgeted
   part of line L1 it proceeds whatever the rule's state, with the coverage reported as a limit (the ruling of
   2026-12-10T22:53:54Z, which amends that of 2026-12-08T04:30:09Z: v1.3's PR-5.6 and PR-0.7 (22)).
2. **The Overtoad's rulings.** Every reading v0.8 listed was ruled at 2026-12-08T04:30:09Z (Part 5, part 4's block). The
   readings part 4 fixed where v1.2's text left a choice are in `tmp/reeval/l1/proposed_prereg_note.txt` (its part-4
   section, p4-a to p4-j: p4-a to p4-g fixed in `protocol_part4.md`, and p4-h in P4-A's `oos_equity_return` record
   before any count rather than in the protocol's text, the result review's C4-12; post hoc are p4-i and p4-j, raised by
   P4-X during the work, and four implementation corrections of the build, two after a trial build and two after the
   forks reported: Part 1.3). The part-4 result review's editor puts them, with the readings its own edits rest on, to
   the Overtoad in `tmp/reeval/l1/editor_p4/RULINGS_NEEDED.txt`, each with the counts every answer gives. Before L5's
   pre-registration fixes any PES value: Feng et al.'s class (a cross-section of 80 unnamed US stocks and 21 ETFs: class
   2 within a factor 2 and class 3 beyond, as edited; class 2 throughout if read as its stocks alone; class 3 throughout
   if read as PR-2.2's "anything else"); the constant forecast behind Zhang's hit rate (the train-mean forecast, always
   down, as edited; always up, as part 4 had it; or no mapping at all, which leaves h 1 to 3 market-wide UNDETERMINED);
   p4-f and p4-g (R4's "same standing", with every horizon of a headline specification flagged a headline, as F4-4 has
   it, and R5's scope); and, for confirmation, the editor's R7 regrades and Stockformer's S1. Before any E5 verdict:
   none beyond those (Feng et al.'s class decides whether PR-5.4 reads its values). For the stopping rule's accounting
   only: p4-a to p4-e, p4-h, p4-i, p4-j (which now names `yan2025hstmamba`, read as h 1 where six like records were
   excluded: the result review's C4-7) and the build's corrections with the review's C4-5. For L5, not a ruling: which
   value an own-ticker median takes for a cross-sectional IC's R2 (C3-16, Part 5).
3. Coverage. PR-5.6's rule, as v1.2 scopes it, is NOT MET (Part 1.3): 4,545 records kept at title level are never sought
   (by round in `prisma.json`, `stopping_rule.never_sought_reconciliation`; 4,551 as part 4 delivered it, before the
   result review's C4-5 resolved six as duplicates), 176 seeds of rounds 1 to 4 were not run in every direction, and
   round 5 has not started. Every citer matching a stated keyword filter has been screened (0 remain); the citers
   outside every filter (at least 23,791 in round 2 and at least 728 in round 4, 13,305 in round 3; not counted by the
   build for round 1's four filtered sets, nor for five of round 2's and one of round 4's, whose all-citer counts were
   not logged: the result review's C4-6) were not, as "complete within its stated keyword filters" allows. 391 reports
   stay not retrieved (Part 8). Meeting the rule needs every kept record assessed and every seed run in two consecutive
   rounds that then add no source bearing on E5 or PES; L5's pre-registration no longer waits for it: after one
   more budgeted part of line L1 it proceeds whatever the rule's state, with the coverage reported as a limit (the
   ruling of 2026-12-10T22:53:54Z). On the counts, the PES cells left UNDETERMINED and PR-5.4's rows, which hold one value at h 3
   to 10 (its bound above 0) and none with a bound elsewhere, are where further class-0 or class-1 evidence with a bound
   of its statistic would change what the rules see.

### What part 3 did (v0.8's Part 9, kept as a record)

Part 3 (2026-12-07, from 22:59:01Z; brief `tmp/reeval/briefs/L1_PART3.md`) took v0.6's Part 9 as its work list. Item by
item (the brief ran items 1 and 5 first, then items 2 to 4 as forks):

0. **The part-3 protocol** (`protocol_part3.md`, P3-1 to P3-9): how part 3 applies each of v1.1's rulings, written and
   its sha256 recorded (`0f2ed806...`, 2026-12-07T23:05:15Z) before any grade, mapping, author group or screening code
   changed, and given to every fork before it graded anything.
1. **Item 1, the regrade** (Part 5; `regrade_part3.json`; `util/ad-hoc/2026-12-07_lmu_reeval_l1_part3_regrade.py`):
   the 41 entries part 2 had screened and the three of item 5 now carry `screen_v11` (53 units, 20 passing; 15 sources
   pass in every unit, 3 in some, 26 in none; 3 reviews discovery only), part 2's grades kept beside as
   `screen_part2_per_source`, each change in the entry's `part3_edits`. Against part 2's per-claim column two effects
   leave every pool (Campbell and Thompson's and Welch and Goyal's medians: P3-1), Gu, Kelly and Xiu's NN3 R2 becomes an
   (O1) bound and fails S2, and the other rulings change grades and fields without moving a pool; 26 sources carry
   author identities (ruling (l)). One of the regrade's grades was corrected after a trial build had been read (Gu, Kelly and Xiu's S2;
   Part 5), recorded with its time; three S2 grades of part 3's new entries and the kinds of seven effects were also
   changed after a trial build had been read (below, "Grades, kinds and readings changed after counts had been read"),
   all post hoc. After the result review, the 44 entries hold 17 passing units (13 sources pass in every unit, 3 in
   some, 28 in none): Becker and Leschinski's two units and Mandal's one fail (C3-1, C3-2).
2. **Item 2, the 41 records kept and never sought (P3-K).** Every one has a disposition
   (`tmp/reeval/l1/part3/P3-K/SUMMARY.txt`): 24 retrieved and cataloged, one excluded in full text (Jayachandira 2026,
   FT-NOOOS: a synthetic volatility panel, no pretrained model run on market data), one retrieved and not assessable
   (Andersen and Bollerslev 1998, whose NBER scan has a mirrored text layer: decision `not_assessed`, neither cataloged
   nor excluded on merit) and 15 not retrieved, every route logged (Part 8). The 24: eight market-return studies (Kelly
   and Jiang and Martin 2017, which pass the screen; Jiang, Lee, Martin and Zhou, which passed until the result review's
   C3-3; Huang, Jiang, Tu and Zhou, Pettenuzzo,
   Timmermann and Valkanov, Li, Ng and Swaminathan, Elliott, Gargano and Timmermann and Abhyankar, Basu and Stremme,
   which do not: Part 3, RQ4); five on volatility (Andersen, Bollerslev and Meddahi 2004 and 2005; Bollerslev, Hood, Huss
   and Pedersen; Cheng, Swanson and Yang; and Jheng et al., also RQ8); Martin and Nagel, Da, Nagel and Xiu and Hansen and
   Timmermann (RQ9); Kronos and Mehrabian et al. (RQ8, RQ3); and six architecture and theory sources (RQ1, RQ2, RQ7).
   Of these, Kelly and Jiang and Martin (2017) enter PES cells (Part 5; Jiang, Lee, Martin and Zhou did until C3-3);
   none reaches class 0 or 1.
3. **Item 3, snowballing toward PR-5.6's stopping rule (P3-S1, round 2's completion; P3-S2, round 3 and later).**
   P3-S1 completed the seeds round 2 had left (Welch and Goyal and Campbell and Thompson in both directions, their
   keyword-filtered forward sets paged to the end, and Lehmann backward), re-screened part 2's 99 E-PRIORITY decisions
   and cataloged 38 sources (`tmp/reeval/l1/part3/P3-S1/SUMMARY.txt`); Chen et al. enters the market-wide pools.
   P3-S2 re-ran part 2's four failed arXiv searches, ran Chronos's and TimesFM's backward sets (round 2) and round 3
   from 23 seeds (14 in both directions, 9 backward only) and from 4 more in part, cataloging 17 sources
   (`tmp/reeval/l1/part3/P3-S2/SUMMARY.txt`), none with an eligible class-0 or class-1 value. Not reached:
   round 2's 799 and round 3's 370 kept records never sought (the build's accounting, per round; deduplicated over every query, rounds and database searches together,
   `prisma.json` counts 1,142 kept records never sought, fewer than the rounds' 1,169, so the rounds overlap or count records it treats as sought;
   the forks' own summaries count 790 and 377 at their writing), and P3-S1's last step (forward from twelve more roots, then part 1's E-PRIORITY records); round 4 was not started; PR-5.6's rule is NOT MET (Part 1.3).
4. **Item 4, routes for the 29 unreachable reports (P3-U).** 8 retrieved and cataloged, 21 still not retrieved, every
   route logged (Part 8). Plan roots retrieved: Goyal, Welch and Zafirov and Clark and West (still not: Rapach,
   Strauss and Zhou 2010, Jegadeesh, French and Roll). Asked by P3-A at about 00:03Z, after its own item was done and after a trial build (23:46Z) had
   shown which cells lacked effects (a search decision taken post hoc), P3-U then read 11 of the kept and unclaimed
   round-2 records, chosen by title from its listings (`tmp/reeval/l1/part3/P3-U/kept_unclaimed_0016.txt`) as likely
   class-0 or class-1 evidence at h 3 to 63 (`tmp/reeval/l1/part3/P3-U/SUMMARY.txt`,
   FOLLOW-UP): 7 cataloged, 2 excluded (FT-NOOOS; FT-TYPE, a master's thesis) and 2 not retrieved (HTTP 403). One adds
   a class-1 value: Wong, Chan, Azizi and Xu's online early-stopping network, a mean monthly cross-sectional IC of 4.53%
   on all US stocks, 1987-2016, its unit passing and its method fixed before the results [oaw3015751288:
   wong-oes-ic-all-m], which PR-5.4 sees at h 21 and 42 (Part 6); Lee (2020) enters the market-wide cells at classes 2
   and 3 [oaw3003243649: lee-dnn-tech-dropout-m]; Messmer and Audrino report R2 against a zero forecast only, unmapped
   [oaw4310147724: messmer-large-median8-m]. Nothing was found at h 3 to 10 or at h 63.
5. **Item 5, the three RQ8 sources** (Part 3, RQ8): Wan et al. fail (S2 FAIL under ruling (i); S3 UNCLEAR), Huang fails
   (S3 FAIL; S2 UNCLEAR), and the M6 report's forecasting-accuracy unit passes while its investment unit fails S5. None
   reports a statistic PR-2.3 maps, so no count moves.

**Part 3's result review (2026-12-08; Validation record, "Result review, part 3").** Lane F3 re-fetched 85 of the 86
sources it chose from their identifiers alone and re-derived their excerpts, identifiers, mapped values and medians;
lane C3 re-derived the protocol's timing, every cell and PR-5.4 row from v1.1's text, the author identities and the
coverage. The editor (`util/ad-hoc/2026-12-08_lmu_reeval_l1_review3_edits.py`; every change post hoc, PR-0.5, and listed
in the entry's `review3_edits`):

- mapped Wang (2026)'s two effects under P3-3 from the RMSEs Table 2 prints (F3-1);
- regraded three sources as like sources are graded: Becker and Leschinski's S2 UNCLEAR (C3-1), Mandal's S3 FAIL (C3-2)
  and Jiang, Lee, Martin and Zhou's S2 UNCLEAR (C3-3); kept Chen et al.'s S1 PASS with its reason stated against the
  source's own statement, and marked post hoc the per-vintage reading their S2 and two other entries rest on (C3-4);
- fixed the build so that a squared correlation keeps its sign (F3-2; no count moves);
- labeled post hoc, with its time, every grade, signal kind and reading part 3 changed or confirmed after its first
  trial build (C3-5; below);
- recorded Becker and Leschinski's two ORCIDs (C3-14), the provenance of twelve copies served from an author's own site
  or a third-party host (F3-3, F3-4; Part 8), and both orders of the three medians over an even number of specifications
  (F3-5; no count moves);

and wrote the counts both ways: the edited catalog is the one every output carries, part 3's counts as delivered stand
beside it as a record (Parts 5 and 6; `determinability.json`, `review3_counts_both_ways`). Edited, no own-ticker cell
is determinable and PR-5.4 sees no eligible value at h 1 and 2; as delivered, the own-ticker kind was determinable at
class 2 at h 2 and 3 and PR-5.4 saw two values from two groups there.

**Grades, kinds and readings changed after counts had been read**, each post hoc (PR-0.5) and recorded with its time
(`regrade_part3.json`, `catalog_edits`: `post_hoc_part3_after_trial_builds` and `result_review_p3_changes`; each entry's
`review3_edits` label). By part 3, after its first trial build (2026-12-07T23:46:34Z): the regrade's Gu, Kelly and Xiu
S2 (23:51:00Z; its (O1) bound left PR-5.4's count at h 21 and 42); at integration, for consistency with the arc's grading
of every source built on the Goyal-Welch predictors (accounting inputs without stated publication lags: S2 UNCLEAR),
P3-S1's Yae and Luo (u1 S2 PASS to UNCLEAR, 2026-12-08T00:23:48Z; its effect left the market-wide pools at h 10 to 63,
which it had entered in a trial build) and P3-S2's Laguerre and Nyberg and Pönkä (S2 PASS to UNCLEAR, 00:30:29Z in
their `part3_edits`, logged at 00:30:43Z; no count, as each fails on another criterion), each by the fork that owns the
entry, at P3-A's request; the signal kinds of seven effects of five sources whose target is an index, index futures or
portfolios, coded own-ticker as well as market-wide (P3-S1's Fang and Ślepaczuk, Qin, Wang 2026 and Manahov et al. at
01:00:08Z; P3-S2's Upadhyay, corrected by P3-A at 00:59:54Z after P3-S2 had finished), while `protocol.md` §1 defines
own-ticker as a stock's own past (only Fang and Ślepaczuk's moved a count: it would have made the own-ticker cell at h
1 determinable at class 2; R1 of 2026-12-11T22:32:51Z has since restored own-ticker beside market-wide to all seven:
Part 5); and Chen et al.'s per-forecast S2 reading, confirmed at 00:50:47Z (p3-f; read whole-period,
the market-wide cells would lose one effect and one group at h 10 to 63, no state changing). Each change is what
`protocol.md` and P3-1 require, and none was chosen for the count it moved (the result review's C3-5); the defect was
the record, which now labels them. By the result review: F3-1 and C3-1 to C3-3 (Part 5). P3-A's request for the
follow-up search (P3-U's 11 records, about 00:03Z) also came after the first trial build had shown which cells lacked
class-0 or class-1 effects: a search decision taken post hoc, which decided that the cross-sectional cell at h 10 is
determinable (Wong et al.; item 4 above; the result review's C3-10). Part 3 also confirmed at integration that a record
one screen codes D-REVIEW is counted discovery only even where another screen coded it E-TYPE or E-DUP (p3-h), and left
Wang's R2 against the historical mean unmapped as derived from two R2 values against zero (p3-g); the result review
found that Table 2 prints the RMSEs P3-3 names, so the effects are mapped and Wang needs no new rule (F3-1).

**Observations part 3 put to its review**, now acted on: the tie-break by catalog order among a source's effects in one
class (at h 63 Martin's two-month R2 counts rather than his three-month one, a nearer horizon) is listed for a ruling
(below); the copies served from an author's own site or a third-party host are recorded and flagged (Part 8); and the
values the forks flagged as implausible stay as cataloged and enter no cell: a weekly index R2 of about 0.77
[chang2026weekly: chang-c1], a vanilla RNN's 14.01% monthly stock R2 (the counted median does not depend on it)
[lai2025attention: lai-att-c3] and an 81% daily index hit ratio [qiu2016: qiu-c2]. Three forks hit turn limits and were
resumed (`tmp/reeval/l1/AGENT_REPORT_P3.txt`); no log line records which, when or where they resumed, and the result
review found no orphaned work beyond the records already counted as not reached (C3-15).

**What remained after part 3** (v0.8's list, kept as a record; its item 2's readings were ruled at 2026-12-08T04:30:09Z and its item 3 was part 4's work list: above):

1. PES_h,k is L5's pre-registration's to fix from this catalog's cells (v1.1, Part 9); E5's verdicts need SESOI_u,h and
   m_u, which L5's pre-registration records. The counts here say only where PR-2.2's rule can produce a value and what
   PR-5.4 would see.
2. **The Overtoad's rulings.** Part 3 changes no rule; the readings its protocol fixed where v1.1's text left a choice
   are in `tmp/reeval/l1/proposed_prereg_note.txt` (its part-3 section, p3-a to p3-h, all post hoc), and the editor's
   `tmp/reeval/l1/editor_p3/RULINGS_NEEDED.txt` puts each reading that moves a count, or that a verdict reads, to the
   Overtoad with what it moves (counts only, from `tmp/reeval/l1/editor_p3/scenarios.txt`), candidate answers and the
   text each would add to the pre-registration. Before L5's pre-registration fixes any PES value: p3-a (Campbell and
   Thompson's and Welch and Goyal's medians: in, the market-wide cells at h 10 to 42 hold 9 effects from 8 groups; the
   Overtoad adopted ruling (k2) "as in the counts the Overtoad was shown", which held both: C3-7); p3-f with C3-4's S1
   question (Chen et al., Kelly et al. and Yan et al.; out, 6 effects from 5 groups at h 10 to 42 and 3 from 2 at h
   63); the tie-break among a source's effects in one class (no count, but the effects counted at h 42 and 63 and
   PR-5.4's at h 42 change, so the values a median would take); the order of map and median for an even number of
   specifications (F3-5; no count); whether a sentiment lexicon is a pretrained model under ruling (i) (Jiang, Lee,
   Martin and Zhou back in: 8 effects from 6 groups at h 10 to 42); how S2 grades market inputs whose intraday timing
   and derived inputs whose estimation windows a source leaves unstated, and how S3 grades hand-named current large
   caps (C3-1, C3-2: the edited grades follow the rules' text and like cases; confirm or amend: restoring Becker and
   Leschinski's S2 makes the market-wide cells at h 1 to 3 determinable, restoring it and Mandal's S3 gives back the
   own-ticker cells at h 2 and 3 and PR-5.4's two values at h 1 and 2); whether a registered hypothesis the abstract
   does not name is a headline (Upadhyay's H9: the market-wide cells at h 1 and 2 determinable at class 2, at h 3 at
   class 3; C3-9); and whether copies reposted by a third party, or a licensed download on an author's site, are
   admitted (F3-3, F3-4: out, the market-wide cells at h 10 to 42 hold 6 effects from 5 groups and h 63 3 from 2).
   Before any E5 verdict: p3-b and p3-c, which decide the widening and the (O1) bounds that PR-5.4's REFUTED condition
   reads (neither moves a current count: no eligible value is a widened headline and no (O1) bound is eligible). p3-d,
   p3-e and p3-h bear on the stopping rule's accounting only (C3-8), and p3-g is no longer needed for Wang (F3-1). For
   L5, not a ruling: which value an own-ticker median takes for a cross-sectional IC's R2 (C3-16, Part 5).
3. Coverage. PR-5.6's stopping rule is NOT MET (Part 1.3): round 2 still holds 799 kept records never sought, and
   about 2,793 and 2,109 citers of Welch and Goyal and of Campbell and Thompson lie outside its filters, unscreened;
   1,625 citers matching the other forward sets' own filters (476 in round 1, 900 in round 2, 249 in round 3) were never
   screened at title level, nor were the citers outside those filters (Part 1.3; the result review's C3-6: the Fischer
   and Krauss, Gu, Kelly and Xiu and Krauss, Do and Huck sets hold the individual-stock daily studies classes 0 and 1
   need); of part 2's 93 E-PRIORITY records re-screened and kept, 58 were never sought (Part 1.2; C3-11); round 3 left
   26 seeds unrun and 370 kept records unread; round 4 has not started. 90 reports stay unretrieved (Part 8), and
   `tsiakas2004` and `patton2011` unscreened. The out-of-sample studies Welch and Goyal cite, kept at title level in
   P3-S1's backward set, were never sought (Bossaerts and Hillion; Goyal and Welch 2003; Rapach and Wohar; Inoue and
   Kilian; Polk et al.) or not retrieved (Lettau and Van Nieuwerburgh): the comprehensive comparisons the market-wide
   pools lack (C3-17; Part 5). On the counts, the PES cells left UNDETERMINED and PR-5.4's rows, which hold no bound
   outside h 3 to 10, are where further class-0 or class-1 evidence with a bound of its statistic would change what the
   rules see.

---

## Validation record

### Result review, 2026-12-03 (MEDIUM-HIGH rigor, two lanes)

Both lanes' findings and fixes are archived in `reports/2026-12-03_lmu-skill-reevaluation/validation/l1-review/`
(`lane-F_findings.txt`, `lane-F_fixes.json`, `lane-C_findings.txt`, `lane-C_fixes.json`). Their raw re-fetches and
scripts stay in `tmp/reeval-l1-review/` (gitignored); no raw paper is committed.

- **Lane F (independent raw re-fetch).** Lens: every source behind a numeric claim, plus a seeded random third of the
  rest (seed 7919), re-fetched raw from its identifier alone; in the end all 39. Re-derived: 39 of 39 titles, first
  authors and years against the arXiv API or Crossref; 37 of 39 raw copies byte-identical (fk2018 and kdh2017 differ
  only by EconStor's per-download stamp, their extractions identical); 110 excerpts, 107 on the stated page after
  whitespace normalization and 3 after NFKC folding; Sheppard's and the rank-to-Pearson identities; Campbell and
  Thompson's equations and Table 1; `identity_check.json`'s closed form (an 80-node Gauss-Hermite quadrature agrees to
  1e-16), and its Monte Carlo bit for bit. Counts: 0 BLOCKER, 6 MAJOR, 13 MINOR, 4 NIT.
- **Lane C (coverage and selection).** Lens: what the search missed, and whether eligibility and the screen were applied
  evenly, by its own discovery queries (OpenAlex, the arXiv API, Crossref, Semantic Scholar) and five full texts it
  fetched raw. Re-derived: the kept records never sought; the three forward roots' OpenAlex citer counts; the protocol's
  timestamps against the first fetch and query; and two class-0 and two class-2 sources outside the catalog whose
  statistics PR-2.3 maps. Counts: 0 BLOCKER, 5 MAJOR, 8 MINOR, 1 NIT.
- **How the fixes landed.** Every finding is accepted; none is rejected. Of the 43 text fixes, 39 applied as written
  (`util/ad-hoc/2026-12-03_lmu_reeval_apply_fixes.py`); four of lane C's (L1C-4a, L1C-4c, L1C-6, L1C-7a), written against
  text that lane F's fixes changed, were merged by hand into lane F's entries for L1F-3, L1F-5 and L1F-4. The editor then
  aligned the status line, Parts 1.2, 2, 4, 5 and 8 and this record with the rebuilt outputs, and added Part 9. The
  catalog-side fixes are made by `util/ad-hoc/2026-12-03_lmu_reeval_l1_review_edits.py`; each edited entry's
  `result_review` lists them. It adds four claims (kdh-c4, gns-c2, csv-c3, hmrt-c2), each located on its page before it
  was written. The build (`util/ad-hoc/2026-12-03_lmu_reeval_l1_build.py`) now gives each PR-2.3 refusal its reason
  before looking for a value, marks the one effect per source per (h, kind) that counts, removes duplicates before
  screening, lists the plan's roots and the retrieved but uncataloged reports in `prisma.json`, and records the Monte
  Carlo's standard errors and the ratio's R2 -> 0 limit in `identity_check.json`. Re-run over the whole catalog, the
  verify script reports 216 checks, 0 FAIL, 0 UNVERIFIED (`verify_report.txt`).
- **Where the editor departs from a lane's figure.** L1F-19 gave 25 duplicates, 293 records screened and 46 kept, from
  the line's record identity (identifiers, else the title). Linking records that share identifiers, a normalized title
  or a kept key finds 30 duplicates: the line's two E-DUP exclusions, zhang2023's DOI and arXiv records, and two
  backward references listed twice. That leaves 288 screened and 45 kept, since tsiakas2004 and tsiakas2008 are one
  OpenAlex record kept under two keys. Lane C's 17 never-sought keys are therefore 16 records, and the Tsiakas (2008)
  article its L1C-9 names is not the record kept as tsiakas2008.

| Finding | Severity | Defect (one line) | Verdict |
| --- | --- | --- | --- |
| L1F-1 | MAJOR | The squared-Sharpe precision: as R2 -> 0 the realized ratio tends to (1 - 3 S_h^2)/(1 + S_h^2), a gap set by S_h, not by R2 | Accepted: Identities row rewritten; `identity_check.json` records the limit |
| L1F-2 | MAJOR | fk2018 graded S1 PASS, though its dropout was set "in initial experiments" on unnamed data; S4 is FAIL | Accepted: S1 UNCLEAR, S4 FAIL, screen FAIL; RQ9, Part 5 |
| L1F-3 | MAJOR | "Edge gone after 2010" read the after-cost profit as the forecasts' edge | Accepted: kdh-c4 added; RQ4, RQ9, Part 7 item 2 (merged with L1C-4) |
| L1F-4 | MAJOR | CSV's 9.9% needs the expanded set M_ALL; on HAR's lags the forest is about equal | Accepted: csv-rf-mse-1d names M_ALL, csv-c3 added; RQ5, Parts 4 and 7 |
| L1F-5 | MAJOR | stockgpt2024's S3 graded more strictly than gkx2020's on the same CRSP universe | Accepted (with L1C-6): S3 PASS, screen PASS; no mapping changes |
| L1F-6 | MAJOR | The User-Agent `juniper-lit-review/1.0` named the project and was recorded as generic | Accepted: constant now `lit-review/1.0`; disclosure below |
| L1F-7 | MINOR | gns2022: four of its five grades contradict its text | Accepted: S1 and S3 UNCLEAR, S4 FAIL, S5 PASS; screen still FAIL |
| L1F-8 | MINOR | The Monte Carlo's agreement stated without its standard error | Accepted: standard errors in `identity_check.json` and the Identities row |
| L1F-9 | MINOR | Patton's robustness does not make the ratio margin delta_3 proxy-invariant | Accepted: RQ5 scoped; the point goes to the orchestrator (Part 7 item 1) |
| L1F-10 | MINOR | kmz2024's eligibility misread (its headline R2 is positive), and an index source left unscreened | Accepted: eligibility corrected; two effects, not mapped; S5 FAIL; IR question to the orchestrator |
| L1F-11 | MINOR | 242 columns against 189 rows lie above the interpolation boundary, not below | Accepted: hmrt-c2 added; hmrt-c1 and RQ7 corrected |
| L1F-12 | MINOR | Brini et al.'s 50 assets are equities, currencies and futures, not single US stocks | Accepted: RQ5 |
| L1F-13 | MINOR | Zeng et al.'s "often" became "always" | Accepted: RQ8 |
| L1F-14 | MINOR | The 0.64% figure cited an entry (gns-c1) that does not hold it | Accepted: gns-c2 added; RQ4 |
| L1F-15 | MINOR | fk-net-2010-2015's excerpt was the random forest's sentence | Accepted: the LSTM's sentence |
| L1F-16 | MINOR | corsi-c3 carried no setting | Accepted: its series and metrics; RQ5 |
| L1F-17 | MINOR | PR-2.3 refusals with the wrong reason or none; long-short Sharpe ratios refused only implicitly | Accepted: the build gives the PR-2.3 reason; `statistics_not_mapped` in fk2018 and kdh2017 |
| L1F-18 | MINOR | StockGPT's kind assigned unlike fk2018's; its statistic is an adjusted R2 | Accepted: cross-sectional kind added; value text |
| L1F-19 | MINOR | Duplicates carried through screening and counted as outcomes | Accepted: removed before screening (30, as above); Part 1.2 |
| L1F-20 | NIT | The verifier folds NFKC, wider than "whitespace-normalized" | Accepted: the rule applied is stated |
| L1F-21 | NIT | EconStor stamps each download, so two raw sha256 values cannot be reproduced | Accepted: `fetched_version` names text_sha256 as the reproducible identity |
| L1F-22 | NIT | ct-c1's excerpt stopped mid-sentence | Accepted: the 49-word passage |
| L1F-23 | NIT | "on the test set" was an inference stated as text | Accepted: RQ9 states the inference |
| L1C-1 | MAJOR | E5's "none at any h" is coverage: two eligible class-0 sources lie outside the catalog | Accepted: Part 6; cataloging them is part 2's (Part 9) |
| L1C-2 | MAJOR | PES's market-wide UNDETERMINED is coverage: wg2008 unextracted, index sources missed | Accepted: Parts 2 and 5; wg2008 now bears on E5; extraction is part 2's |
| L1C-3 | MAJOR | Scope overstated: kept records never sought, forward sets keyword-filtered, roots missed | Accepted: status line, Parts 1.2, 1.3, 8 and 9 |
| L1C-4 | MAJOR | The class-0 decay rests on one author group, and counter-evidence is omitted | Accepted: merged into L1F-3's RQ4 and Part 7 texts; RQ9 |
| L1C-5 | MAJOR | The screen applied unevenly; volatility sources and wg2008 unscreened | Accepted: marked NOT SCREENED (Part 1.2, RQ5, RQ9); their screening listed for part 2 |
| L1C-6 | MINOR | gkx2020 and stockgpt2024 graded differently on one universe | Accepted: resolved with L1F-5 |
| L1C-7 | MINOR | RQ5's conflict rests on two papers; three fetched ML-volatility studies uncataloged | Accepted: RQ5, Part 7 item 4 (merged with L1F-4) |
| L1C-8 | MINOR | 17 retrieved reports left out without a reason; no full-text stage | Accepted: `prisma.json` `full_text_assessment`; Part 8; classification is part 2's |
| L1C-9 | MINOR | RQ6 and RQ9 rest on one source each; Lehmann coded E-TOPIC | Accepted: Parts 1.3 and 8; the screen record is left as made |
| L1C-10 | MINOR | What GKX's numbers convert to, and which way the omission cuts, unstated | Accepted: RQ4 monthly bullet |
| L1C-11 | MINOR | Two effects per source at one (h, kind) | Accepted: the build marks the one that counts; Part 5 |
| L1C-12 | MINOR | Three departures from the protocol and the plan unreported | Accepted: Part 1.1 |
| L1C-13 | NIT | Duplicates screened again; the roots not counted | Accepted: with L1F-19; the roots counted in Part 1.2 and `prisma.json` |
| L1C-14 | MINOR | Computability needs a sign convention and the bounds' sidedness | Accepted: amendment candidates, post hoc, in Part 7 item 1; pre-registration unchanged |

- **Part 2** (Part 9), before any E5 verdict or PES value is computed: catalog and screen (PR-5.2, PR-5.6) Becker and
  Leschinski (2018), Dehkordi et al. (2026), Neely, Rapach, Tu and Zhou, Ferreira and Santa-Clara, Welch and Goyal's
  effects, and Goyal, Welch and Zafirov; seek the 17 kept keys never sought (16 records) and the roots Jegadeesh and
  Lehmann; run snowballing round 2 and cover priority 2 (RQ1, RQ2, RQ7, RQ3, RQ8); meet the stopping rule. Until then
  "PES UNDETERMINED in every cell" and "E5 not computable" are part 1's state, partly a gap in coverage, not a finding
  about the literature.
- **Disclosure (L1F-6).** Until the result review, every request of the line's scripts carried the HTTP User-Agent
  `juniper-lit-review/1.0`, which names the project; the only other header was Accept, and no request carried an e-mail
  address or a name. They were: 25 search queries (OpenAlex 18, the arXiv API 7); 62 full-text fetch attempts on 21
  publisher, repository and author hosts (arXiv; NBER; EconStor; RePEc and EconPapers; the Federal Reserve Board; the
  Kansas City Fed; Wiley Online Library; the AMS; the BMJ; SciEngine; NeurIPS proceedings; the Caltech resolver; Aarhus
  University's repository; pages at UTS, WU Vienna, Toronto's Rotman School, Groningen, Houston's Bauer College,
  gwern.net and the KEA); and the verify script's identifier look-ups (the arXiv API and Crossref; 44 cached responses).
  The string is in those services' logs and cannot be withdrawn. It came from the orchestrator's brief, so the error is
  the orchestrator's. The constant is now `lit-review/1.0` (`util/ad-hoc/2026-12-03_lmu_reeval_l1_common.py`); the raw
  records (`meta.json`) keep what was sent; the review's rebuild and verify runs made no request.
- **Verdict**: yes, with the fixes above, as part 1 of the review.

### Result review, part 2

Both lanes' findings and fixes are archived in `reports/2026-12-03_lmu-skill-reevaluation/validation/l1-review-p2/`
(`lane-F2_findings.txt`, `lane-F2_fixes.json`, `lane-C2_findings.txt`, `lane-C2_fixes.json`), with lane F2's mutation
test (`lane-F2_mutation_results.txt`), its re-fetch summary (`lane-F2_refetch_summary.tsv`) and the editor's mutation
test of the repaired verify script (`editor_mutation_check.txt`). Their raw re-fetches and scripts stay in
`tmp/reeval-l1-review-p2/` (gitignored); no raw paper is committed.

- **Lane F2 (raw re-fetch from identifiers alone, claim fidelity, the verify script).** Lens: every part-A source,
  every source whose effects part 2 added, every source with a new numeric claim, and a seeded random third of the rest
  (seed 20261204): 49 sources re-fetched from their identifiers. Re-derived: raw bytes equal to the line's for 47 (the
  other two differ by an EconStor cover page or download stamp, their extractions equal); all 63 DOI and arXiv
  identifiers resolve to the cataloged title, first author and year; 359 of 359 excerpts occur in the lane's own
  extractions; every Q6 number, and the effects of 15 sources against their tables (all 15 of Welch and Goyal's R2
  recomputed). Its mutation test showed the repaired FAIL counter counting every planted failure, and two gaps: URL
  identifiers and citation years were never checked. Counts: 0 BLOCKER, 4 MAJOR, 6 MINOR, 2 NIT.
- **Lane C2 (coverage, selection, screening consistency, counts).** Lens: what the search missed and whether the screen
  and the counts were applied evenly, by its own code and 16 logged discovery queries. Re-derived exactly: the PRISMA
  counts (65 queries, 1,988 records, 339 duplicates, 1,649 screened, 132 kept, 1,517 excluded by code), the
  snowballing and stopping-rule state, and all 24 PES cells and 8 PR-5.4 rows of `determinability.json` (0
  mismatches); every cited claim and effect id exists. It found, with one query each, the two sources part A missed.
  Counts: 0 BLOCKER, 5 MAJOR, 11 MINOR, 4 NIT.
- **How the fixes landed.** Every finding is accepted; C2-2 in part (its headline reading is counted beside the one
  PR-2.2's text gives). The brief's decisions E1 to E9 governed the merge. All 46 text fixes applied with
  `util/ad-hoc/2026-12-03_lmu_reeval_apply_fixes.py`, one target file per run, with no NOT-FOUND, MULTIPLE or OVERLAP.
  The editor then merged 18 of them, all in the note, into the rewritten status line and Parts 5, 6, 7 (items 1, 2 and
  8), 8 and 9, where decisions E2 to E6 changed what they say (F2-1d, F2-2d, F2-3c, F2-3d, F2-3e, F2-4d; C2-1, C2-2a,
  C2-2b, C2-3a, C2-5, C2-7, C2-7b, C2-9, C2-14, C2-15a, C2-15b, C2-15c), and extended eight of lane F2's Q6-script
  texts with the new sources and each verdict's setting (F2-2b, F2-2c, F2-3a, F2-3b, F2-4b, F2-4c, F2-7a, F2-10a). The
  catalog edits are `util/ad-hoc/2026-12-04_lmu_reeval_l1_review2_edits.py`'s; each edited entry's `result_review_p2`
  lists them. Every fix was re-verified on the line's extraction first (`tmp/reeval-l1-review-p2/editor/LOG.md`): the
  Table 7 layout of Rapach, Ringgenberg and Zhou, Drechsler and Drechsler's Table 2 and data section, the stars of
  Brownlees, Engle and Kelly's Table 6, Hagströmer's weighting, Patton's and Brini et al.'s settings, Kilic's title and
  Frazzini, Israel and Moskowitz's columns. Re-run over the whole catalog, the verify script reports 874 checks, 0 FAIL,
  0 UNVERIFIED and 34 SKIP: 21 URL identifiers, which no registry resolves (the five sources with no DOI or arXiv id
  pass on a first-page check instead), and 13 citation years that no registry here records (an arXiv preprint cited by
  its conference year, a volume year after the online date, or no year on the first page). The editor's mutation test
  caught every planted error (a wrong citation year, a wrong year or first author in a URL identifier or its first-page
  check, a missing first-page check); a citation year one to three years after its identifiers' is SKIP, not checked.
- **Decisions the editor took (the brief's E2 to E6).** Part A was re-graded with the two new sources, each verdict
  naming its setting (Part 7, item 8). The screen is graded per source, the reading PR-5.2's pass rule gives, for
  every source, with the per-claim reading's grades and counts beside it (Part 5); the question goes to the Overtoad
  (Part 7, item 1; item (k)). The counts are given with and without the R2 values L1 computed from reported losses,
  and with Becker and Leschinski's median of six beside its best of six (Part 6). The counts are labeled as ruled on
  2026-12-04, the v1.0 text's beside them; the pre-registration is not edited. Part 9 is rewritten as what a part 3
  must do; L1 lands as parts 1 and 2.
- **Where the editor departs from a lane's figure.** F2-2's realized-fee cost of a 63-session short, "about 1 to 4
  bp", is 1 to 5 bp (decile 7's 19 bp a year gives 4.75 bp). F2-7's "5 futures from 2009" was not found in the line's
  extraction, which says only that the currency and futures histories are longer. F2-8 named two sources with no DOI
  or arXiv id; there are five (lmu2019, tsiakas2004 and gallicchio2024rmn too). F2-10's twelve numbers are already in
  zhang-c3, which part A now cites instead of a duplicate claim. The line's delta_3 range "11% to 15%" between
  GARCH(1,1) and the asymmetric models on realized variance is 9% to 14% across all four. C2-14's 29 reports not
  retrieved are 30 once C2-9's landing page counts as retrieving nothing. C2-2 reads Becker and Leschinski as naming no
  headline; PR-2.2's text treats a source's best of several as "a headline chosen among several" (its bound widened for
  REFUTED), so that stays the counted effect and the median is counted beside it.

| Finding | Severity | Defect (one line) | Disposition |
| --- | --- | --- | --- |
| F2-1 | MAJOR | "0.39 to 0.46 over 1990-2014" is the S&P 500's 2007-2014 range; over 1990-2014 Table 7 gives 0.45 to 0.52 | Accepted: rrz-c5 corrected, rrz-c5b and rrz-c5c added; HIGH against the century-long samples, SUPPORTED for the recent windows |
| F2-2 | MAJOR | The borrow fee's SUPPORTED read decile 8's 31 bp as typical; realized fees run 0.03% to 0.19% | Accepted (cost of a 63-session short corrected to 1 to 5 bp): q6-dd-c4, c5, c6 added; HIGH against realized fees |
| F2-3 | MAJOR | q6-bek-c9 misread a TARCH-against-EGARCH sentence; delta_3's HIGH contradicted the check's own scale | Accepted: claim corrected, q6-bek-c10 to c13 added; SUPPORTED on realized-variance and noise-floor-removed ratios |
| F2-4 | MAJOR | c's HIGH priced the spread only; PR-1.3's c includes a small trade's commission | Accepted, merged with C2-8: HIGH for small trades, UNSOURCEABLE before late 2019, LOW at institutional size |
| F2-5 | MINOR | we2023's 0.40 is return over volatility, without the risk-free rate | Accepted: setting and statistic restated |
| F2-6 | MINOR | Patton's comparison runs from January 1994, not 1993 | Accepted |
| F2-7 | MINOR | Brini et al.'s figures are means of per-asset ratios; the setting omitted the period and the survivors | Accepted ("from 2009" not found: "with longer histories") |
| F2-8 | MINOR | URL identifiers passed unresolved; citation years never compared | Accepted: URL identifiers SKIP, five first-page checks, a citation-year check; mutation-tested |
| F2-9 | MINOR | The 0.10 rise's sources time the index monthly and name no threshold | Accepted: Q6 reading and Part 7, item 8 |
| F2-10 | MINOR | zhang2023, the setting nearest U3, unused for delta_3 | Accepted: q6-zhang-c1 added, the numbers cited from zhang-c3 |
| F2-11 | NIT | kilic2026's PDF title differs from the DOI's | Accepted: `fetched_version` |
| F2-12 | NIT | FIM's large-cap impact spans all 19 markets | Accepted |
| C2-1 | MAJOR | we2023's S5 graded UNCLEAR where fieberg2022's like claims grade FAIL, deciding the headline count | Accepted (E3): FAIL per source, NOT APPLICABLE per claim; both counts given |
| C2-2 | MAJOR | Two count-moving choices unnamed: Mandal's computed R2 and Becker and Leschinski's best-of-six headline | Accepted in part (E4): both counted both ways; the best of six stays PR-2.2's headline, the median beside |
| C2-3 | MAJOR | The line's grades mix per-source and per-claim readings, which decide both kinds that matter | Accepted (E3): per source applied throughout, per-claim grades recorded, counts under both; item (k) to the Overtoad |
| C2-4 | MAJOR | "Part 2 assigned E-PRIORITY to no record" is false (97 records), and the code was stretched | Accepted: Parts 1.2 and 9 |
| C2-5 | MAJOR | Part 9 hid that ten market-return studies lie among the 41 records never sought | Accepted: Part 9, part 3's item 2 |
| C2-6 | MINOR | Round 2 was incomplete beyond the 34 records not reached | Accepted: Parts 1.3 and 9 |
| C2-7 | MINOR | The HAR-against-GARCH gap was a search gap | Accepted (E2): Kourtis et al. cataloged and used; its query logged in the Q6 stream |
| C2-8 | MINOR | c's commission and post-2018 gaps were search gaps | Accepted (E2): the FEDS paper cataloged; two articles refused this client |
| C2-9 | MINOR | A thesis's landing page counted as a retrieved report | Accepted: build fixed; 94 retrieved, 30 not retrieved |
| C2-10 | MINOR | Reviews coded three ways | Accepted as proposal (m); the records are not recoded (Part 9's decision) |
| C2-11 | MINOR | The pretrained-model concern graded under S2, S1 or not at all | Accepted: Part 6; item (i) widened, the grades left to its ruling |
| C2-12 | MINOR | becker2018's effects omitted the market-wide kind | Accepted: both enter it; no cell moves |
| C2-13 | MINOR | `effects_tables.md`'s PR-5.4 column disagreed with `determinability.json`, and its notes read as verdicts | Accepted: column relabeled, notes are counts |
| C2-14 | MINOR | "29 reports could not be retrieved without SSRN, a login or a challenge page" overstated | Accepted, with C2-9: 30, each kind stated |
| C2-15 | MINOR | The note predated the 2026-12-04 rulings | Accepted (E5): counts as ruled, v1.0 beside; Part 7 item 1 marks (a) to (d) ruled |
| C2-16 | MINOR | m6_2023 missing from the unscreened sources the synthesis uses | Accepted: Parts 8 and 9 |
| C2-17 | NIT | wg2008 was said to carry 15 effects (it carries one) | Accepted |
| C2-18 | NIT | abm2005 counted as never sought though part A sought it | Accepted: Part 1.2 |
| C2-19 | NIT | delta_3's one-word verdict read HIGH | Accepted: the verdict states both settings |
| C2-20 | NIT | Medians flagged as headlines would be Bonferroni-widened | Accepted: the flags removed |

- **The question left to the Overtoad (decision E3; ruled per claim at 2026-12-04T07:21:04Z: "Landing edits" below).**
  Whether PR-5.2's screen grades a source or the claims and
  specifications an effect rests on (Part 5; Part 7, item 1; `tmp/reeval/l1/proposed_prereg_note.txt`, item (k)). Per
  source, the reading applied: PES is UNDETERMINED in every cell and PR-5.4 sees at most one eligible effect at any h.
  Per claim: the own-ticker kind is determinable at h 2 and 3 (with Mandal's computed R2), the market-wide kind at h
  10 to 63, and PR-5.4 sees two independent eligible effects at h 1 and 2.
- **What a part 3 must do** (Part 9), before any PES value or E5 verdict is computed: have that question ruled (ruled per claim at 2026-12-04T07:21:04Z;
  Part 9, item 1 now regrades the catalog to it); seek
  the 41 records kept and never sought, ten of them market-return studies out of sample; snowball until PR-5.6's
  stopping rule is met; find routes for the 29 unreachable reports; and screen the unscreened RQ8 sources.
- **Requests.** Every request the editor's tools sent carried the generic User-Agent `lit-review/1.0` and no other
  header but Accept: four raw fetches (the UEA repository and the Federal Reserve Board, both served; Macquarie
  University and Wiley, both HTTP 403), four OpenAlex location look-ups and two OpenAlex searches, two Crossref
  look-ups, and the verify script's identifier look-ups (cached where present).
- **Verdict**: yes, with the fixes above; L1 lands as parts 1 and 2, and the decision above and Part 9's list come before
  any PES value or E5 verdict.

### Landing edits, 2026-12-05 (session 3)

Made after part 2's result review, by the orchestrator, and checked by one lane before landing. None changes a
finding above.

- **The Overtoad's rulings of 2026-12-04T07:21:04Z recorded** (status line; Part 5; Part 7, items 1 and 8; Part 9): item (f), the Q6
  values, the source values adopted (c = 5 bp per round trip; U2's market Sharpe ratio 0.40 rising to 0.45, Delta S^2 =
  0.0425 a year; delta_3 stays 0.02); item (k), PR-5.2's screen graded per claim. Both are post hoc (PR-0.5) and are
  written into the pre-registration's v1.1. The catalog's grades are unchanged: the per-source grades applied, the
  per-claim grades beside, until part 3 regrades the catalog (Part 9, item 1).
- **Output field names.** The repository's pinned secret scanner (gitleaks 8.24.3, main's configuration, rule
  generic-api-key) read 11 citation keys as credentials: 26 findings in this line's files, 25 after a field named `key` or
  `raw_key` and one after the word "keys" in prose. `catalogue.json` and `q6_values_check.json` now name those fields `source_id` and `raw_id` (the
  common module's `OUTPUT_FIELD_NAMES`); the build and Q6 scripts write the new names, the verify script reads them, and
  the per-source files under `tmp/reeval/l1/cat/` keep the old ones. Four code literals in
  `util/ad-hoc/2026-12-04_lmu_reeval_l1_q6check.py` and `util/ad-hoc/2026-12-04_lmu_reeval_l1_review2_edits.py` now
  hold their citation keys in names without "key", with no change in behavior; in the archived
  `lane-C2_findings.txt` one comma is replaced, as its own text states. Rebuilt, the outputs are identical once the old
  names are read back, apart from their timestamps and the hashes that cover them (`catalogue.json`, `q6_values_check.json`, `determinability.json`, `identity_check.json`,
  `effects_tables.md`, `q6_values_check.md`; in `catalogue.json` also the one locator corrected below), and the
  verify report's 874 check lines are unchanged.
- **The title normalization's dash defect, fixed.** `norm_title` in `util/ad-hoc/2026-12-03_lmu_reeval_l1_common.py`
  dropped non-ASCII dashes and quotes before turning punctuation into spaces, so "Time–Frequency" became one word
  while "Time-Frequency" became two (line L2's note,
  `notes/JUNIPER_2026-12-04_JUNIPER-RECURRENCE_LMU-EQUITIES-BEST-PRACTICES-GAP-ANALYSIS.md`, which lands with L2 part A,
  D4.9, found the pattern in its twin). Dashes and quotes are now
  unified first. The build's duplicate detection joins two more pairs of records, both excluded off topic ("TFDNet:
  Time–Frequency enhanced Decomposed Network ..." and "Algorithm–hardware co-design of neuromorphic networks ...", each
  against its hyphenated twin): duplicates 339 to 341, records screened 1,649 to 1,647, excluded 1,517 to 1,515 (off
  topic 685 to 683), first screened in part 2 1,361 to 1,360 (Part 1.2). The TFDNet pair lies within part 1's own queries
  (`sb1_lmu_fwd2`, `sb1_lmu_fwd_all`), so part 1's counts, recomputed with the fixed function, would read 31
  duplicates, 287 records screened and 242 excluded (off topic 119); Part 1.2's first column keeps the counts part 1
  reported. `search_log.jsonl` now flags each pair's later record as a repeat (`repeats_of_earlier_records` 15 to 16
  in `sb1_lmu_fwd_all`, 5 to 6 in `sb2_plmu2021_fwd`). No kept, cataloged, eligible or
  determinability count moves, and no verify result: 874 checks, 0 FAIL, 0 UNVERIFIED, 34 SKIP. Lane C2's re-derived
  counts (above) predate the fix.
- **Spelling.** Rebuilt on main's copy of part 1 after juniper-ml#2832's conversion to American spelling, part 2's
  text merged into it, and checked with `util/ad-hoc/2026-11-30_british_spelling_sweep_draft_hits.py`: no convertible
  or undecided hit. The archived `lane-C2_findings.txt` and `lane-F2_findings.txt` (`validation/l1-review-p2/`) had
  their prose spellings converted the same way (nine words and one); file names and quoted program output are unchanged.

- **One locator corrected.** Line L2's review lane S found that claim patton-c5 (`patton2011`) opens Section 2.2
  ("Using better volatility proxies") of the fetched working paper, not Section 2.3 as cataloged; its page was right.
  Checked against this line's own extraction (`tmp/reeval/l1/raw/patton2011/text.txt`, lines 537 to 541) and
  corrected in the per-source file, then rebuilt: the verify report is unchanged (it checks pages, not sections).
- **Checked by one lane** (MEDIUM rigor; records archived as `validation/l1-review-p2/landing-check_findings.txt` and
  `landing-check_fixes.json`). It re-derived the three-way merge and the conflict resolution byte for byte, the
  spelling (all 68 of juniper-ml#2832's conversions survive), the rulings' quotations, the rename's equality, the two
  duplicate pairs and their counts, the secret scan and its control, and the verify run (outputs redirected, network
  blocked). Land with fixes: 0 BLOCKER, 1 MAJOR (Part 5 still called the screen's reading an open question), 4 MINOR
  and 6 NIT; all 12 fixes applied. The locator correction above came after its check.

### v0.6, 2026-12-07 (session 4)

Made for the pull request that lands the pre-registration's v1.1 (sha256 `705b5d9e6f39e8851c62e477bc611dd331ff22108c1301ffb6090b83b13bcf2d`),
which carries the rulings below. No count, grade or catalog entry changed.

- **The Overtoad's rulings of 2026-12-05T10:01:10Z recorded** (status line; Part 6; Part 7, item 1; Part 9): items (g),
  (h), (i) and (l) and proposal (m), with (k2) and (O1), each with the rule of v1.1 it became, verbatim from
  `reports/2026-12-03_lmu-skill-reevaluation/preregistration_phase1_log.md` in Part 7, item 1; all are post hoc
  (PR-0.5). Part 9, item 1 still has part 3 regrade the catalog, now under the per-claim screen and these rulings.

### Result review, part 3 (2026-12-08, two lanes)

Both lanes' findings and fixes are archived in `reports/2026-12-03_lmu-skill-reevaluation/validation/l1-review-p3/`
(`lane-F3/findings.txt`, `lane-F3/fixes.json`, `lane-C3/findings.txt`, `lane-C3/fixes.json`, with a `SHA256SUMS`).
Their raw re-fetches, registry records and scripts stay in `tmp/reeval-l1-review-p3/` (gitignored); no raw paper is
committed. The lanes worked blind to each other, 01:09Z to 01:46Z, bound by `tmp/reeval/briefs/L1P3_REVIEW_COMMON.md`.

- **Lane F3 (raw re-fetch from identifiers alone, claim fidelity, the verify script).** Lens: the 7 new sources with a
  counted effect, the 19 existing sources whose numbers part 3 regraded or counted, the 33 new sources with a numeric
  effect, a seeded random third of the other 54 new sources (seed 20261208: 18) and 9 more whose screens decide an
  effect's eligibility: 86 sources, 85 re-fetched (Li, Ng and Swaminathan's host ended the TLS handshake, F3-6).
  Re-derived: 82 raw copies byte-identical to the catalog's (the other 3 are EconStor's, which stamps every download,
  F3-7); all 97 DOI and arXiv identifiers resolve to the cataloged title, first author and year, and the 3 sources with
  neither pass their first-page checks; all 825 excerpts and table cells on their stated pages of the lane's own
  extractions; every mapped R2 recomputed from its metric, and the medians of Hjalmarsson's 92 and Pettenuzzo et al.'s
  32 values from their tables; classes, the Bonferroni k of the counted headlines and Becker and Leschinski's widened
  bound. Its mutation test of part 3's verify script: 3 controls clean, 21 of 21 planted errors caught. Counts: 0
  BLOCKER, 2 MAJOR, 3 MINOR, 2 NIT. Verdict: yes, with fixes.
- **Lane C3 (fidelity to v1.1's rulings, coverage, selection, the stopping rule, the counts).** Lens: whether like
  sources were graded alike under v1.1, `protocol.md` and `protocol_part3.md`, whether the counts follow v1.1's text, and
  what the search left unscreened, by its own scripts and 12 Crossref and OpenAlex records it fetched. Re-derived: the
  protocol's sha256 and time against the first grade change (23:20:32Z) and the first part-3 search (23:12:02Z); all 24
  (h, kind) cells and every PR-5.4 row from v1.1's text and `protocol.md`'s class rule, written independently of the
  build (0 mismatches); the unit and source pass counts; every counted source's author names and ORCIDs against the
  registries; and no PES value, median across sources, SESOI comparison or verdict word anywhere. Counts: 0 BLOCKER, 6
  MAJOR, 8 MINOR, 3 NIT. Verdict: yes, with fixes; C3-1 and C3-2 regraded (or ruled) before landing.
- **How the fixes landed.** Every finding is accepted, four of them in part (F3-5, C3-4, C3-15 and the prisma.json item
  of C3-6). The 24 text fixes for the note were applied with `util/ad-hoc/2026-12-03_lmu_reeval_apply_fixes.py`, lane
  F3's then lane C3's, to a copy (`--out`): 23 APPLIED and 1 NOT-FOUND (C3-9, whose old text F3-1c had changed; merged by
  hand into Part 5's market-wide h 1 to 3 bullet), no MULTIPLE or OVERLAP. The editor's catalog edits then changed what
  14 of the applied texts said, and those were rewritten from the rebuilt outputs: F3-1a (the status line), F3-1b, F3-1c
  and F3-1e to F3-1i (Part 5's table and bullets, written with Becker and Leschinski's units passing), F3-1d and F3-3b
  (Part 9), C3-1-2 (Part 5's own-ticker bullet, whose regrade it awaited), C3-3-4 (Part 5's market-wide bullet: Jiang,
  Lee, Martin and Zhou now out, Chen et al.'s S1 kept), C3-6b and C3-8 (Part 9's coverage item and rulings list). The
  other nine stand as written (F3-3a, F3-4, C3-5a, C3-5b, C3-6a, C3-9-10, C3-11, C3-12 and C3-13), and so do the build's
  three (F3-2a to F3-2c, applied the same way). The catalog edits are `util/ad-hoc/2026-12-08_lmu_reeval_l1_review3_edits.py`'s (28 entries, 39 changes, each
  edited entry's `review3_edits`; all post hoc), the counts both ways
  `util/ad-hoc/2026-12-08_lmu_reeval_l1_review3_scenarios.py`'s (part 3's catalog as delivered reproduces its
  `determinability.json` exactly; the edited one the rebuilt file). Re-run over the whole catalog, the verify script
  reports 1,946 checks, 0 FAIL, 0 UNVERIFIED and 38 SKIP (three more checks: Wang's two table-cell strings and one claim
  added to Rahimikia et al.).
- **Decisions the editor took, from the rules' text and the sources, not from the counts they move** (the editor's
  brief, `tmp/reeval/briefs/L1P3_EDITOR.md`; each logged in `tmp/reeval/l1/editor_p3/LOG.md` before the edited catalog's
  first trial build was read). C3-1: Becker and Leschinski's counted logistic regression uses the VIX return, a variance
  premium from a HAR model and the yield curve's third principal component (their Table 11); P3-1's PASS needs every
  input shown available at forecast time, and their timing against the 3:55pm forecast and the estimation windows are
  not stated, so UNCLEAR, as part 3 graded Kharitonov and Algazinov's undated news. C3-2: two current large caps named
  without a selection rule and carried back are `protocol.md`'s "survivors used back in time", as part 3 graded Park's
  ten and Marković and Dukić's one; an unnamed set from a stated corpus (Kharitonov and Algazinov's 43) stays UNCLEAR.
  C3-3: graded under P3-5 as part 3 graded Mandal's VADER lexicon, a lexicon published in 2011, after the 2007:01
  evaluation start, with no fetched source dating its corpus, is UNCLEAR. C3-4: P3-1 asks how a specification was
  chosen, not when it became available; the states' hyperparameters follow the original specifications, fixed in
  advance (rahimikia2025: rahimikia-p3r-c1), and every pretrained model part 3 screened has S1 PASS on the same ground,
  so S1 stays PASS. F3-1: the brief maps the two cataloged effects; the source's 5-day row is recorded in the entry with
  its value and what adding it would move (no state). Where the rules leave a grade genuinely open (whether a lexicon is
  a pretrained model; whether an architecture postdating the forecast dates can pass S1 with per-forecast training
  windows), or where the edited grades follow the text but decide cells (C3-1, C3-2), the question goes to the Overtoad
  with the counts both ways (`tmp/reeval/l1/editor_p3/RULINGS_NEEDED.txt`; Part 9).
- **Where the editor departs from a lane.** F3-1's fix texts made the market-wide cells at h 1 to 3 determinable with
  Becker and Leschinski counted; with C3-1 they stay UNDETERMINED (2 effects, 2 groups). C3-4 asked for S1 UNCLEAR unless
  a fetched source shows the architecture fixed before 2001; the editor kept PASS (above) and put the lane's reading to
  the Overtoad with its counts (Chen et al. out: 6 effects from 5 groups at h 10 to 42, 3 from 2 at h 63). C3-6 asked
  that `prisma.json`'s `stopping_rule.summary` state the in-filter unscreened counts: the summary is written by the
  build, which this editor's brief opens only for F3-2, so it still reads "complete at most within their filters",
  true as a bound; its per-set fields give the matching and screened counts the 1,625 follow from (476, 900, 249,
  recounted here), and `tmp/reeval/l1/AGENT_REPORT_P3.txt`'s "round 2 completed within its filters" and "4,902 citers
  outside filters" stand corrected by Part 1.3 and Part 9, not in that record. C3-12's per-round deduplication is the
  build's too: Part 9 states both counts and why they differ. F3-5 asked for the order rule in `protocol_part3.md`,
  C3-14 for a note under its P3-6, C3-7 and C3-8 for text in `tmp/reeval/l1/proposed_prereg_note.txt`, and C3-15 for
  lines in `tmp/reeval/l1/LOG.md`: none of those files is edited (the protocol is fixed, the other two are part 3's
  records); the values are in the entries, the text in `RULINGS_NEEDED.txt` and Parts 5 and 9. Laguerre's and Nyberg and
  Pönkä's regrades are stamped 00:30:29Z in their `part3_edits` and 00:30:43Z in part 3's log; this note now gives both.

| Finding | Severity | Defect (one line) | Disposition |
| --- | --- | --- | --- |
| F3-1 | MAJOR | Wang (2026)'s Table 2 prints the RMSEs P3-3 maps; both effects were left unmapped, one for a reason the table contradicts | Accepted: both mapped (-0.018%, 1.82%), (O1) fields removed; the 5-day row recorded, not added; counts both ways (Part 5) |
| F3-2 | MAJOR | The build squared correlations without their sign, against ruling (a): three negative effects printed positive | Accepted: F3-2a to F3-2c in `map_effect`, both paths; no count moves |
| F3-3 | MINOR | Three, not two, publisher PDFs from authors' own sites; whose sites served them unstated | Accepted: Part 8; `provenance_review3` on the three entries |
| F3-4 | MINOR | The third-party host's owner and the admitted routes to its three reposts unstated; other non-publisher copies unlisted | Accepted: Part 8; `provenance_review3` on nine entries; admission put to the Overtoad |
| F3-5 | MINOR | A median over an even number of specifications depends on whether it is mapped first | Accepted in part: both orders in the three entries (`median_order_review3`); the order rule to the Overtoad; `protocol_part3.md` unedited |
| F3-6 | NIT | Li, Ng and Swaminathan could not be re-fetched (TLS handshake ended) | Accepted: recorded (Part 8; the entry's provenance) |
| F3-7 | NIT | EconStor stamps each download, so three raw sha256 values cannot be reproduced | Accepted: recorded (Part 8; as L1F-21) |
| C3-1 | MAJOR | Becker and Leschinski's S2 kept PASS with inputs whose availability is unstated, where like cases are UNCLEAR | Accepted: u1, u2 S2 UNCLEAR (P3-1); both units fail; counts both ways; confirmation to the Overtoad |
| C3-2 | MAJOR | Mandal's hand-named current large caps graded UNCLEAR, Park's and Marković and Dukić's FAIL | Accepted: S3 FAIL; the unit fails; counts both ways; the rule to the Overtoad |
| C3-3 | MAJOR | Jiang, Lee, Martin and Zhou's 2011 lexicon not graded under P3-5, as Mandal's VADER was | Accepted: u1 S2 UNCLEAR (P3-5); whether a lexicon is a pretrained model to the Overtoad |
| C3-4 | MAJOR | Chen et al. count only under post hoc p3-f; S1 ignores the source's statement on the architecture's date; p3-f names one of three entries | Accepted in part: counts marked as resting on p3-f (Parts 4, 5); S1 kept PASS, reason stated, the lane's reading to the Overtoad; three entries marked |
| C3-5 | MAJOR | Grades and kinds changed after trial builds were not labeled post hoc; two statements said only one was | Accepted: each labeled with its time (`regrade_part3.json`; entries' `review3_edits`; Parts 5, 9) |
| C3-6 | MAJOR | 1,625 in-filter citers never screened: "round 2 complete within its filters" is false | Accepted: Parts 1.3 and 9; `prisma.json`'s summary unchanged (the build's text; above) |
| C3-7 | MINOR | p3-a reverses part of what the Overtoad was shown when ruling (k2) | Accepted: Part 5; `RULINGS_NEEDED.txt` |
| C3-8 | MINOR | Which readings must be ruled before PES values or E5 verdicts unsaid; count-moving readings missing | Accepted: Part 9 item 2; `RULINGS_NEEDED.txt` |
| C3-9 | MINOR | Upadhyay's H9, read as the headline, would make the market-wide cells at h 1 to 3 determinable | Accepted: Part 5 (merged by hand: NOT-FOUND); to the Overtoad |
| C3-10 | MINOR | The 11-record follow-up was chosen after a trial build had shown which cells were short | Accepted: Part 9 items 4 and the post-hoc paragraph |
| C3-11 | MINOR | 58 of the 93 re-screened E-PRIORITY records kept were never sought | Accepted: Part 1.2; Part 9 item 3 |
| C3-12 | MINOR | The rounds' never-sought counts (1,169) exceed the deduplicated 1,142, unreconciled | Accepted: Part 9 states both; the build's accounting unchanged |
| C3-13 | MINOR | PR-5.4's only bound at h 3 to 10 is a `***` marker read by duality, unstated | Accepted: Part 6 |
| C3-14 | NIT | Becker and Leschinski's two OpenAlex ORCIDs missing; registry ORCIDs widen v1.1's "where the sources give one" | Accepted: ORCIDs recorded (basis openalex); Part 5 (l); no group moves |
| C3-15 | NIT | No log line records which forks stopped at a turn limit and when they resumed | Accepted in part: Part 9 records the gap; part 3's `LOG.md` not edited |
| C3-16 | NIT | A cross-sectional IC's R2 enters the own-ticker pools without the idiosyncratic-share step | Accepted: Part 5, for L5 |
| C3-17 | MINOR | The market-wide pools hold predictor proposers; the comprehensive comparisons fail S2 or were never sought | Accepted: Part 5; Part 9 item 3 |

- **Requests.** The editor's tools sent no request: the only registry record they read is the OpenAlex record lane C3
  fetched for Becker and Leschinski (its sha256 checked), and the verify run read cached identifier responses (no new
  cache file, the rate-limiter state untouched).
- **Verdict**: yes, with the fixes above. The counts as edited bind and part 3's counts as delivered are records beside
  them; the readings in Part 9's item 2 go to the Overtoad before any PES value or E5 verdict.

### Landing edits, 2026-12-08 (session 5)

- Part 2's opening paragraph gains one sentence: the screen results quoted inline in the part-1 and part-2 entries are
  those parts' grades, and part 3's grades under v1.1 (`screen_v11`) differ for some of them. Found by the orchestrator
  at landing (the review's lanes had not flagged it); no grade, count or output changed.

### Result review, part 4 (2026-12-10, two lanes)

Both lanes' findings, fixes and reports are archived in
`reports/2026-12-03_lmu-skill-reevaluation/validation/l1-review-p4/` (`lane-F4/` and `lane-C4/`: `findings.txt`,
`fixes.json` and `AGENT_REPORT.txt` each, with a `SHA256SUMS`). Their raw re-fetches, registry records and scripts stay
in `tmp/reeval-l1-review-p4/` (gitignored); no raw paper is committed. The lanes worked blind to each other, 18:04Z to
about 18:33Z on 2026-12-10, bound by `tmp/reeval/briefs/L1P4_REVIEW_COMMON.md`; each checked the 18 delivered files
against `tmp/reeval/s6/l1p4_delivered.sha256` before starting (18 of 18).

- **Lane F4 (raw re-fetch from identifiers alone).** Lens: the 15 counted part-4 sources, the 9 sources R4 or R5 moved,
  and 30 drawn from a pool of 225 by `random.Random(20261210).sample`: 54 sources, 53 re-fetched by routes derived from
  their identifiers alone (an arXiv PDF or an OpenAlex location of the DOI). Re-derived: every identifier resolves
  exactly (title, first author and year); all 531 excerpts occur after NFKC and whitespace normalization alone; 52 of
  the 53 files are byte-identical to the catalog's raw copies (Jank's EconStor copy is regenerated, F4-10); every R4
  pick, R5 median, the R3 value and 15 mappings recomputed by two paths; the line's build functions, loaded read-only,
  reproduce `determinability.json`. Not reached: `lin2025chart`, whose only admitted route failed TLS on eight attempts
  (Part 8). Counts: 0 BLOCKER, 4 MAJOR, 3 MINOR, 5 NIT. Verdict: yes, with fixes.
- **Lane C4 (fidelity to v1.2, coverage and selection, the stopping rule, R4 and R5, the counts).** Re-derived by its
  own code, never the build: all 24 (h, kind) cells and 8 PR-5.4 rows (all match), 5 determinable cells on part 3's
  catalog alone, R4's moves, R5's values and R3's arithmetic, the bearing flag of all 433 entries (0 differences) and
  each round's bearing additions, all 43 keyword-filtered forward sets from the raw query and screen files (0 in-filter
  citers unscreened), PRISMA's RQ9 row, and no duplicate in any pool; no PES value, median across sources, SESOI
  comparison or verdict word anywhere. Counts: 0 BLOCKER, 3 MAJOR, 5 MINOR, 5 NIT. Verdict: yes, with fixes: regrade or
  recode C4-1 to C4-4 and rewrite the status line and Parts 5, 6 and 9 before the counts are cited.
- **How the fixes landed.** Every finding is accepted, two in part (F4-7, C4-7). Split by file, lane F4's five fixes
  target four catalog files and the build and lane C4's three the note. The catalog fixes landed through
  `util/ad-hoc/2026-12-10_lmu_reeval_l1_review4_edits.py` (idempotent: 38 entries, 44 changes, each edited entry's
  `review4_edits`; all post hoc), F4-8's in the build by hand, and the note's with
  `util/ad-hoc/2026-12-03_lmu_reeval_apply_fixes.py` to a copy (`--out`): 3 APPLIED, no NOT-FOUND, MULTIPLE or OVERLAP,
  verbatim and with three texts replaced (`--replace-new`): C4-1-1's paragraph, which asks to be rewritten from the
  rebuilt tables if the catalog is edited (Part 5's "The result review of part 4"), and C4-6-1's and C4-6-2's wording,
  so that round 3's outside-filter count, which every one of its filtered sets logged, is not called a lower bound. The
  build gains C4-5's, C4-6's and C4-8's accounting fixes (its header). Re-run over the whole catalog, the verify script
  reports 4,905 checks, 0 FAIL, 0 UNVERIFIED and 50 SKIP (nine more checks than part 4's: eight claims added and the
  working paper's URL identifier). The counts both ways are
  `util/ad-hoc/2026-12-10_lmu_reeval_l1_review4_scenarios.py`'s (part 4's catalog as delivered reproduces its
  `determinability.json` exactly; the edited one the rebuilt file; the review's other changes move no count).
- **Decisions the editor took, from v1.2's text, the part-4 protocol and the sources, not from the counts they move**
  (the editor's brief, `tmp/reeval/briefs/L1P4_EDITOR.md`; `tmp/reeval/l1/editor_p4/LOG.md`). F4-1: PR-2.3 names the
  no-skill train-mean predictor as the constant forecast its correction exists for; here it is always down (down days
  are the majority in training and test, and the training return is -26.92%), and p0 is the printed 50.83%, as the
  catalog took the printed 49.17%. F4-2, C4-4 and F4-5: R7's text, a stated one-period lag alone shows neither
  condition. F4-6: R7 (ii) names a filter, and the outlier screen's window is "the sample"; the panel is revised, as in
  `oaw3177436021`, whose revised FRED-MD data part 4 graded UNCLEAR. C4-1: P3-1's S1 FAIL is "any of these chosen on the
  reported evaluation period", and the source itself calls the screening period its test dataset. C4-2: PR-2.2's "a
  specification enters every kind its predictors belong to", as six like entries are coded. F4-3 and C4-3: the source
  says the whole universe, its ETFs included, is rated and scored, so the cross-section is not shown to be individual
  stocks; PR-2.2 places funds in class 2 within a factor 2 and class 3 within a factor 4, and the cross-section is
  placed as its farthest members are. Where the rules leave a choice open (Feng et al.'s class; whether a printed class
  share is a reported constant forecast's hit rate, and which constant) the question goes to the Overtoad with the
  counts each answer gives (`tmp/reeval/l1/editor_p4/RULINGS_NEEDED.txt`; Part 9).
- **Where the editor departs from a lane.** F4-1's fix took p0 as 123/242 (R2 0.028229); the editor took the printed
  50.83% (R2 0.028192), as the entry took the printed up-day share. F4-3 and C4-3 named individual stocks of any
  universe (class 2 within a factor 4) as the first recode; the editor codes the cross-section as its funds are, since
  the text puts the ETFs in it, and records the stocks-only reading's counts beside (h 2, 42 and 63 cross-sectional one
  effect more each; no state differs). F4-5 allowed FAIL; the regression's window is not stated, so UNCLEAR (no count
  differs). F4-7 read the working paper as not naming the article's first author; its own title page names him, and only
  FEDEA's series cover gives another list, so the identifier is added and the author list is the union. C4-7 asked for
  one reading applied to all seven unstated-horizon records; that reading is p4-j, open for the Overtoad, so the catalog
  stays as delivered and the counts are given both ways. C4-7 and C4-12 asked for text in
  `tmp/reeval/l1/proposed_prereg_note.txt`, part 4's record, which is not edited; the text is in `RULINGS_NEEDED.txt`
  and Part 9.

| Finding | Severity | Defect (one line) | Disposition |
| --- | --- | --- | --- |
| F4-1 | MAJOR | Zhang (2026)'s hit rate mapped against the always-up 49.17%, though the train-mean constant forecast is always down (down days the majority in training and test) | Accepted: p0 0.5083, the printed down-day share; R2 0.028192 by two paths (0.028229 for 123/242); claims zw-c7, zw-c8; no count moves; the reading to the Overtoad |
| F4-2 | MAJOR | Liu (2024)'s S2 PASS on a stated one-period lag alone, which R7 says shows neither condition | Accepted: S2 UNCLEAR (R7); the unit fails; h 10 and 21 market-wide (10, 9) to (9, 8), h 42 (11, 10) to (10, 9) (with F4-6, (8, 7) and (9, 8)) |
| F4-3 | MAJOR | Feng et al.'s 80 unnamed, unsized US stocks and 21 rated ETFs coded class 1 | Accepted: coded as portfolios are (class 2 within a factor 2, class 3 within a factor 4); h 21 cross-sectional class 2 (4, 4); PR-5.4 one value at h 3 to 10, two at h 21; the reading to the Overtoad |
| F4-4 | MAJOR | Chue and Xu's quarterly effect, the headline model at another horizon, flagged not a headline | Accepted: headline; claim cx-c2 (the quarterly four-month gap) in S2's reason; h 63 market-wide (4, 3) to (5, 4) |
| F4-5 | MINOR | Scholz (2022)'s S2 PASS on a one-year lag; the counted model's short rate is instrumented by a regression fitted from 1958 on | Accepted with C4-4: S2 UNCLEAR (the regression's window is not stated, so not FAIL); no count moves |
| F4-6 | MINOR | Cakmakli and van Dijk's S2 PASS on a release lag; a whole-sample outlier screen and a revised panel (a reading) | Accepted: S2 UNCLEAR from R7's text, as part 4 graded revised FRED-MD data; counts as F4-2; to the Overtoad for confirmation |
| F4-7 | MINOR | The APR entry's only identifier is the article's DOI; the quoted working paper has another author list | Accepted in part: a URL identifier for the working paper; authors the union of its title page and series cover (its title page names Antolín-Díaz); no group moves |
| F4-8 | NIT | Under R5 the mapping keeps a rho the R2 is not computed from | Accepted: F4-8's text applied to `map_effect_v12` (`rho_note`); no value moves |
| F4-9 | NIT | Pallavi's identifier records Crossref's first author '-', so no name is checked | Accepted: the printed author recorded beside it, checked on the PDF's first page |
| F4-10 | NIT | Jank's stamp is the cover's author line; EconStor's bytes are not stable | Accepted: the 'This Version is available at' line for Jank and three like EconStor entries; the bytes noted (Part 8) |
| F4-11 | NIT | 23 provenance routes outside P4-6's vocabulary | Accepted: each mapped to its term, the qualifier kept in basis |
| F4-12 | NIT | Gao, Gu and Koedijk's S2 reason claims a publication practice the source does not state | Accepted: the weekly-average construction (page 7) and the standardization's invariance; S2 stays PASS |
| C4-1 | MAJOR | Stockformer's S1 PASS, though Section 5.4 screens the input factors on a sub-dataset the paper calls a test period | Accepted: S1 FAIL, S2 UNCLEAR (R7 (ii)); claims maxue-c2, maxue-c3; h 1 cross-sectional UNDETERMINED (2, 2); C4-1-1's text rewritten from the rebuilt tables, as it asks |
| C4-2 | MAJOR | Fons et al.'s and Lin et al.'s own-past models coded cross-sectional only, unlike Fischer and Krauss and like sources | Accepted: own-ticker added to both (PR-2.2); h 10 own-ticker class 2 (3, 3); the opposite reading's counts recorded (14 cells) |
| C4-3 | MAJOR | Feng et al.'s chosen universe of stocks and ETFs coded us_all_stocks (class 1) | Accepted with F4-3; the convention (us_all_stocks only for the broad universe itself) proposed in RULINGS_NEEDED.txt |
| C4-4 | MINOR | Liu's and Scholz's S2 PASS on a stated lag alone (R7) | Accepted with F4-2 and F4-5 |
| C4-5 | MINOR | Six kept records resolved in full text as duplicates still counted kept and never sought: 4,545, not 4,551 | Accepted: the build counts an FT-DUP or FT-SUPERSEDED decision without a raw file as assessed; 1,388, 1,035, 1,991 and 4,545 |
| C4-6 | MINOR | Ten keyword-filtered sets logged no count of all citers, so the outside-filter counts are partial | Accepted: C4-6-1 and C4-6-2 applied, worded exactly (round 3's count complete; rounds 2 and 4's lower bounds); `prisma.json` lists the sets |
| C4-7 | MINOR | One unstated-horizon situation read two ways (yan2025hstmamba bearing; six records excluded FT-HORIZON) | Accepted in part: named in p4-j for the Overtoad with its count (round 2's bearing additions 143 under p4-j's candidate, 144 now); no catalog change before the ruling |
| C4-8 | MINOR | Part-4 entries' `round` differs from prisma.json's P4-5 (g) placement for ten additions | Accepted: the catalog's reading says prisma.json's placement governs (the bibliography already gives both) |
| C4-9 | NIT | Round 1's own seeds are never checked; the plan's roots count as round 2's | Accepted: Part 1.3 says so |
| C4-10 | NIT | Part 5's R4 table covers part 3's catalog only; part 4's own R4 choices unnamed | Accepted: Part 5 names them (Feng et al. at h 10; Mariani et al. at h 42 and 63, not mapped) |
| C4-11 | NIT | Which constant p0 is, and why, unrecorded for Zhang (2026) | Accepted with F4-1: the basis recorded; to the Overtoad |
| C4-12 | NIT | p4-h was fixed in P4-A's oos_equity_return record, not in the protocol | Accepted: Part 9 and RULINGS_NEEDED.txt say so; proposed_prereg_note.txt (part 4's record) not edited |
| C4-13 | NIT | Feng et al.'s t = 1.2 kept in a note, not the numeric field PR-5.4 reads | Accepted: t = 1.2 in its field; moot while the class is 2 or 3; counted under the class-1 reading |

- **Requests.** The editor's tools sent no request: the edits read the line's own extractions, and the verify run read
  cached identifier responses (no new cache file; the rate limiter's state untouched).
- **Verdict**: yes, with the fixes above. The counts as edited bind and part 4's counts as delivered are records beside
  them; the readings in `RULINGS_NEEDED.txt` go to the Overtoad, those marked so before L5's pre-registration fixes any
  PES value.

### Landing edits, 2026-12-11 (session 7)

Made for the pull request that lands the pre-registration's v1.3; no grade, count, source or output changed. The
status line's two readings that "go to the Overtoad" and Part 9's item 2, which still present the rulings of
2026-12-10T22:53:54Z as open, are left to line L1's part 5, whose brief (`tmp/reeval/briefs/L1_PART5.md`) assigns
them to this note's v0.11; v1.3 carries them.

- The header records v1.3: which version `util/ad-hoc/2026-12-03_lmu_reeval_l1_common.py` holds, and v1.3's
  sha256, the rulings it carries (2026-12-10T22:53:54Z), where it replaces v1.2 and where v1.2 is frozen; line L1's
  part 5 is bound by v1.3.
- Part 9, "What remains", items 1 and 3: L5's pre-registration no longer waits for PR-5.6's rule, which is NOT
  MET; after one more budgeted part of line L1 it proceeds whatever the rule's state, with the coverage reported as
  a limit (the Overtoad's ruling of 2026-12-10T22:53:54Z, which amends that of 2026-12-08T04:30:09Z). Found by the
  drafter of v1.3 (`validation/prereg-v1_3-review/drafter/version_mentions.txt`).

### Result review, part 5 (2026-12-11, two lanes)

Two blind lanes reviewed part 5 against v1.3 (briefs `tmp/reeval/briefs/L1P5_REVIEW_COMMON.md` and
`tmp/reeval/briefs/L1P5_LANES.md`; findings, fixes and reports archived in
`reports/2026-12-03_lmu-skill-reevaluation/validation/l1-review-p5/lane-F5/` and `lane-C5/`); each checked the delivered
files against `tmp/reeval/s7/l1p5_delivered.sha256` before and after (17 of 17 unchanged). Lane F5 re-fetched raw, from
identifiers alone, 168 sources (the 21 counted in `determinability.json`, 24 with an ineligible class-0 or class-1
effect, the 10 step 1 changed, 20 Q6 re-codings and 93 drawn with seed 20261211 from the other 279): 167 re-fetched (164
byte-identical; `oaw3129107627` failed TLS at its only route, its one effect unmapped), every identifier resolved, all
1,183 excerpts found, and every counted median, 66 mappings (two paths) and 284 table numbers reproduced; verdict
yes-with-fixes (0 BLOCKER, 5 MAJOR, 6 MINOR, 3 NIT). Lane C5 re-derived with its own code from v1.3's text all 24 cells
and PR-5.4's 8 rows (matched but for C5-1's kind reading), part 4's as-edited counts and step 1's moves (none), the
triage classes, the rule-decision counts and the audit's draw, the S10 arithmetic and the step-1 gate (all matched), and
found no PES value, median across sources, SESOI comparison or E5 verdict; verdict yes-with-fixes (0 BLOCKER, 2 MAJOR, 7
MINOR, 2 NIT).

The editor (brief `tmp/reeval/briefs/L1P5_EDITOR.md`) decided each grade from v1.3's text, the protocols and the source,
never from the count it moves, every change post hoc (PR-0.5): catalog edits by
`util/ad-hoc/2026-12-11_lmu_reeval_l1_review5_edits.py` (each edited entry carries `review5_edits`), the counts both
ways by `util/ad-hoc/2026-12-11_lmu_reeval_l1_review5_scenarios.py` (`determinability.json`, `review5_counts_both_ways`:
24 cells determinable as delivered, 20 as edited; PR-5.4 unchanged), and the build, the fetch tool and the verify script
revised where a finding needed it (C5-2 to C5-5, C5-8, F5-11, F5-13 and the two tool defects part 5 reported). The
lanes' fixes to this note were applied with `util/ad-hoc/2026-12-03_lmu_reeval_apply_fixes.py` to a copy (C5's ten, all
APPLIED; F5's six target catalog files and went through the edits script, F5-4's not adopted) and their numbers then
brought into line with the rebuilt outputs. The rebuilt catalog verifies with 8,175 checks, 0 FAIL, 0 UNVERIFIED and 86
SKIP. The readings the Overtoad is asked to rule on, with the counts under each answer, are in
`tmp/reeval/l1/editor_p5/RULINGS_NEEDED.txt`.

| finding | severity | disposition | what changed |
| --- | --- | --- | --- |
| F5-1 | MAJOR | adopted | Ito et al.'s S3 UNCLEAR (R8: an unnamed set from a stated source without a stated rule); its unit passes, its hit rate unmapped (C5-6): no count moves; the always-up reading listed for the Overtoad |
| F5-2 | MAJOR | decided; listed | Kwiatkowski and Chudziak's class 0 kept under v1.3's words (P5-1's narrower large-cap sentence yields by its own precedence clause); the decision recorded in the entry; P5-1's reading (PR-5.4 at h 1 and 2: one value) listed for the Overtoad |
| F5-3 | MAJOR | adopted | Lee and Chun's S2 UNCLEAR (Q5: industrial production at its current vintage; R7); market-wide h 10 to 63 lose it, no state moves |
| F5-4 | MAJOR | not adopted | Avino et al.'s Table 5 note (page 48) estimates rho-bar recursively with the other parameters; page 19's whole-sample value builds the in-sample series; S2 PASS stands, its reason now cites the note |
| F5-5 | MAJOR | adopted; listed | Babiak et al.'s and Almeida et al.'s S2 UNCLEAR (R7 (ii), Q5: the cross-section's selection not shown point in time); market-wide h 5 UNDETERMINED (2, 2), h 3 class 3 (6, 6); listed for confirmation |
| F5-6 | MINOR | adopted | Iyke and Ho's S2 UNCLEAR (R7: Eq. (1)'s same-period term not shown left out of the forecasts); market-wide h 63 loses a class-3 listing |
| F5-7 | MINOR | adopted | CoSTER own-ticker and cross-sectional, as like entries; the cross-sectional cells at h 1 to 10 gain it, no state moves |
| F5-8 | MINOR | adopted | CoSTER's counted value the ten-seed mean 0.06908 (R2 0.005231), the statistic of its registered H1; seed 0's 0.07502 kept beside |
| F5-9 | MINOR | adopted | Hidaka et al. count the UK row, the source's headline predictor: the median of its 15 targets, -0.003 (as sil17); the 105-pair median kept beside |
| F5-10 | MINOR | adopted | eight arXiv ids recorded as arXiv identifiers (arXiv's title, first author, first version's year); the verify run resolves each (PASS) |
| F5-11 | MINOR | adopted | `oaw4413866808` states its horizon (recursive forecasts over about five years): part 4's FT-HORIZON restored, the entry removed from the catalog; round 2's additions 280 to 279 |
| F5-12 | NIT | adopted | Kellard et al.'s computed R2 carries its rounding range, 0.0825 to 0.0881 |
| F5-13 | NIT | adopted | the printed first authors of two DOIs Crossref records without an author (Keren He, Hasan M Sami), checked on page 1; the verify line now says the registry records none |
| F5-14 | NIT | adopted | with C5-1: the index technical-indicator effects coded market-wide only, as Liu's |
| C5-1 | MAJOR | adopted; listed | an index's own past is market-wide only (`protocol.md` section 1; P3-9; parts 2 to 4): 56 part-5 effects re-coded; own-ticker h 21, 42 and 63 UNDETERMINED (2, 2); listed for confirmation |
| C5-2 | MAJOR | adopted | P5-S's unread keyword-rule decisions re-coded not screened (2,962 decisions on 2,673 records; 2,599 records after the build's duplicate detection: 543, 1,935 and 121 in rounds 2 to 4), counted in the limit; their rounds incomplete on this ground too |
| C5-3 | MINOR | adopted; listed | the outside-filter counts resting on part 5's late all-citer queries labeled as counts taken at two times, an approximation; the S10 reading listed (accounting only) |
| C5-4 | MINOR | adopted | each seed work counted once: round 1 7,379 (not 7,657), round 2 31,969 (not 37,098) |
| C5-5 | MINOR | adopted | per round, the kept records retrieved and not assessed (48 in all, 21 part 5's, 16 for budget), each leaving its round incomplete, and the reports not retrieved (847: 802 in rounds 1 to 5, 45 in none) |
| C5-6 | MINOR | adopted; listed | nine hit rates against an always-up p0 unmapped (Q2): 258 to 249 mapped values; no count moves; the always-up reading for Ito et al. listed |
| C5-7 | MINOR | adopted | the momentum-trend grid does not bear (P5-2's S1: its parameters are withheld): round 2's bearing additions 243 to 242 |
| C5-8 | MINOR | adopted | the bearing flag's and the stopping rule's labels name v1.3 (the version constant); no field renamed |
| C5-9 | MINOR | adopted | the allocation of the work to the forks stated in Part 9 |
| C5-10 | NIT | adopted | the Q6 record's time corrected to about 12:32Z (its utc 12:33:53Z), before step 1's rebuilds |
| C5-11 | NIT | adopted | Part 9's audit sentence says the targeted audits read mostly rule-B decisions |

### Landing edits, 2026-12-12 (session 8)

Made for the pull request that lands the pre-registration's v1.4; no grade, count, source or output changed.

- The header records v1.4: that `util/ad-hoc/2026-12-03_lmu_reeval_l1_common.py` holds v1.4's sha256 since the pull
  request that lands v1.4, and v1.4's sha256, the rulings it carries (2026-12-11T22:32:51Z), where it replaces v1.3
  and where v1.3 is frozen; the re-edit of line L1's catalog to those rulings is bound by v1.4. Found by the drafter
  of v1.4 (`reports/2026-12-03_lmu-skill-reevaluation/validation/prereg-v1_4-review/drafter/version_mentions.txt`).
- The statements the rulings make stale (the status line's open readings, Part 5's, Part 6's, Part 7's and Part 9's
  items 1 and 2) describe the catalog as part 5's result review edited it, which the outputs still carry: the
  catalog's re-edit to the rulings brings them up to date in this note's next version.

### Re-edit to the rulings of 2026-12-11T22:32:51Z (session 8)

Lane E8 of session 8 (brief `tmp/reeval/briefs/L1_REEDIT_S8.md`; 2026-12-12, from about 02:04Z) re-edited line L1's
catalog to the Overtoad's rulings of 2026-12-11T22:32:51Z under the pre-registration's v1.4 (sha256 03cfac65...,
installed in the worktree while the re-edit ran, landed by juniper-ml#2946 at 2026-12-12T03:32:17Z), every change post
hoc (PR-0.5), in every part each ruling reaches (the orchestrator's scope decision).
`util/ad-hoc/2026-12-12_lmu_reeval_l1_rulings_edits.py` starts from the catalog as part 5's result review left it (each
file backed up once; idempotent; every excerpt it adds located on its page in the source's extraction; no network
request) and records each change in the entry's `rulings_s8_edits` and in
`tmp/reeval/l1/editor_s8/rulings_edits_report.json`, which `additions_part5.json` embeds (`rulings_s8_changes`). Where
the catalog's record did not decide, two read-only lanes read the sources (`tmp/reeval/l1/editor_s8/lanes/A/` for R1, 60
effects; `lanes/B/` for R2, R3 and R4, 31 items); their excerpts are located by the script. The build gained only the
embedding and two labels v1.4 makes false (`util/ad-hoc/2026-12-03_lmu_reeval_l1_build.py`: S10's late counts under A1,
part5_moves' docstring) and names A1 in the stopping rule's label and `rulings_s8_edits` in the catalog's reading; no
count's computation changed.
`util/ad-hoc/2026-12-12_lmu_reeval_l1_rulings_scenarios.py` computes the counts four ways with the build's own functions
and checks them: way (i) reproduces part 5's delivered determinability.json, way (ii) the committed one
(juniper-ml#2936), way (iii) session 8's probe and way (iv) the rebuilt one, and the stopping rule's counts recomputed
on way (iv) equal the rebuilt prisma.json's and the committed one's. The rebuilt outputs verify: 8,175 checks, 0 FAIL, 0
UNVERIFIED, 86 SKIP. Counts only: no PES value, no median across sources, no SESOI comparison and no E5 verdict was
computed. This version of the note brings in line every statement it found, searching the whole note, of the review's
C5-1, F5-5 and F5-2 edits or of a like entry's old coding as current: the status line; Part 2's and Part 3's part-5
passages, regenerated with part 5's own generator (`tmp/reeval/l1/part5/note_v0_11_more.py`: three screens, two value
lists and their introductions); twelve sources' class, kind or mapping statements in Part 3's RQ4 synthesis; Parts 5 and
6; Part 7's item 2 and part-5 paragraph; and Part 9's items 1 to 3 and its part-3 history of seven effects' kinds.
v0.12's and v0.11's status blocks, the result reviews' tables and the parts' record tables stay as records.

| group | ruling | scope | entries | effects or units | what changed | what it moves (counts only) |
| --- | --- | --- | --- | --- | --- | --- |
| R1-part5 | R1 (B) | part 5's review (C5-1 with F5-14) | 39 | 56 effects | C5-1 undone: own-ticker beside market-wide again for 54 (26 own-ticker only as part 5 delivered them); the two sets mixing stocks with indexes keep both kinds, their reason citing R1 | with R2-part5: own-ticker h 21, 42 and 63 UNDETERMINED to class 2; own-ticker h 3, 5 and 10 one source more each |
| R1-like | R1 (B) | like entries, parts 2 to 5 | 76 | 94 effects | 87 on an index's, a fund's or a portfolio's own past given own-ticker as well (lane E8-A or the record's kind_reason), five of them, coded cross-sectional only, market-wide as well (Feng et al.'s three among them); 7 part-4 own-ticker index or fund effects given market-wide | effects and groups in every own-ticker cell (h 1 (4, 4) to (7, 7) ... h 63 (3, 3) to (4, 4)) and market-wide h 3, 5, 10 and 21; no state, no PR-5.4 row |
| R2-part5 | R2 (B) | part 5's review (F5-5) | 2 | 3 units | Babiak et al.'s u1 and Almeida et al.'s u1 and u2 S2 PASS again | market-wide h 5 UNDETERMINED to class 2 (3, 3), h 3 class 3 to class 2 (3, 3), h 1, 2, 10, 21, 42 and 63 one or two sources more |
| R2-like | R2 (B) | like entries, parts 4 and 5 | 5 | 6 units | Guo and Savickas's u1 and one graph model's u1 PASS; one FAIL to UNCLEAR; three UNCLEAR kept on another ground the source shows (lane E8-B) | Guo and Savickas in market-wide h 42 (20, 18) to (21, 19) and h 63 (11, 10) to (12, 11), listed at h 21; no state |
| R3-like | R3 (A) | like entries, parts 2 to 5 | 9 | 14 effects | 9 hit rates unmapped (p0 not the training data's constant); 5 checked and kept, the January barometer left open (lane E8-B) | none; mapped values 249 to 240 |
| R4-part5 | R4 (B) | part 5's entries | 22 | 22 effects | 21 re-coded other_stocks (Kwiatkowski and Chudziak's and pgc-sp-ic-1d among them); Kaczmarek and Perez kept class 0 | PR-5.4 h 1 and 2: two values to one (Fons et al.'s); no cell's state |
| R4-like | R4 (B) | like entries, parts 1 to 4 | 81 | 94 effects | 68 effects in 61 entries re-coded other_stocks; 26 in 20 kept class 0 (Fons et al., Wolff and Echterling, Martin and Wagner checked with excerpts) | none |

Recorded, not counted: the order of a rebuild (`util/ad-hoc/2026-12-11_lmu_reeval_l1_review5_edits.py` must not run
after the re-edit without the re-edit's `--undo` first: run once out of order at 02:46Z, it re-coded four part-5 index
effects and made four backups from the re-edit's output, which were moved aside and the catalog checked; it also
re-records the pre-registration it runs under in its report, whose v1.3 record was restored), and the readings left
open, listed for the Overtoad with the counts under each answer and confirmed as applied at
2026-12-12T04:26:35Z (the candidate texts archived as
`reports/2026-12-03_lmu-skill-reevaluation/validation/prereg-v1_5-rulings/RULINGS_NEEDED.txt`).

### Landing edits, 2026-12-13 (session 9)

Made for the pull request that lands the pre-registration's v1.5; no grade, count, source or output changed.

- The header records v1.5: that `util/ad-hoc/2026-12-03_lmu_reeval_l1_common.py` holds v1.5's sha256 since the pull
  request that lands v1.5, and v1.5's sha256, the rulings it carries (2026-12-12T04:26:35Z), where it replaces v1.4
  and where v1.4 is frozen; those rulings confirm line L1's catalog as re-edited, which v1.5 leaves as it is. Found by
  the drafter of v1.5 (`reports/2026-12-03_lmu-skill-reevaluation/validation/prereg-v1_5-review/drafter/version_mentions.txt`).
- The status line moves to v0.14. The statements that listed the re-edit's scope and readings for the Overtoad, or
  cited `tmp/reeval/l1/editor_s8/RULINGS_NEEDED.txt` as the open list (the status line, Part 5's and Part 6's re-edit
  paragraphs, Part 9's item 2 and the re-edit's entry in this record), now say that the Overtoad confirmed them as
  applied at 2026-12-12T04:26:35Z (the log's two rows of that time), the candidate texts archived as
  `reports/2026-12-03_lmu-skill-reevaluation/validation/prereg-v1_5-rulings/RULINGS_NEEDED.txt`. Its limits L1 to L9, needed for no
  count, stay as the note states them.
- Part 9's item 1 cites the pre-registration's v1.5, whose Part 9 also carries C3-16's question to a market-wide median
  (Feng et al.'s three mean cross-sectional rank ICs being market-wide by ruling S4 of 2026-12-12T04:26:35Z).
