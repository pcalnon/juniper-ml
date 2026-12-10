# The plan's v0.7: the changes the pre-registration's v1.1 forces

Written 2026-12-05 by the v1.1 drafter (brief `tmp/reeval/briefs/PREREG_V1_1_DRAFT.md`). The plan is
`notes/JUNIPER_2026-12-03_JUNIPER-RECURRENCE_LMU-SKILL-STUDY-REEVALUATION-PLAN.md`, v0.6 in the worktree (sha256
`b6e5b82e013da865b6f6adafd684a60597e7a497ce64fd320336baf66f154d3f` when read). Nothing here is applied: these are the
spans to change in the pull request that lands v1.1 (the handoff's item 3: "the plan's v0.7 aligned").

Why each is forced: the pre-registration's PR-0.3 records each version's sha256 "in the plan's next version"; PR-0.6
says that where the pre-registration departs from the plan (PR-0.7) "the plan's next version is aligned to it"; and
the plan still describes PR-1.3's table as awaiting ratification. The plan was converted to American spelling by
juniper-ml#2772 before v0.6, so new text here is American like the rest of it.

| Id | Section | Forced by | Kind |
| --- | --- | --- | --- |
| P01 | Status line | PR-0.3 (v1.1's sha256 recorded in the plan's next version) | forced |
| P02 | Part 1.2, the paragraph under the table (the SESOI's source) | PR-1.3 ratified (2026-12-04T01:35:00Z) | forced |
| P03 | Part 1.2, the E5 row's presence column | PR-0.7 (18), the per-claim screen | forced (PR-0.6) |
| P04 | Part 6, RQ9 | PR-0.7 (18) | forced (PR-0.6) |
| P05 | Part 6, the search protocol's eligibility sentence | PR-0.7 (18) | forced (PR-0.6) |
| P06 | Part 6, claim discipline's grading bullet | PR-0.7 (18) | forced (PR-0.6) |
| P07 | Part 1.2, the E1 row's share column | PR-0.7 (19), the J6 arm | recommended (the row lists E1's in-process corrections) |
| P08 | Part 10, the pre-registration paragraph | PR-1.3 ratified | forced |
| P09 | Part 11 | PR-0.7 (19) | forced (PR-0.6) |
| P10 | Part 13, Q6's row | PR-1.3 ratified, its values changed (07:21:04Z) | forced |
| P11 | Part 14.6 (new) | PR-0.3; Part 14.5's last sentence no longer holds | forced |
| P12 | Part 10, the pre-registration paragraph's lag rule | PR-0.7 (20), U2's routes (the answer of 2026-12-05T10:01:10Z) | forced (PR-0.6) |
| N01 | Status line, "Nothing in Parts 5 to 11 has been executed." | not v1.1: stale since Phase 1's lines ran | noticed, not drafted |

Updated after the Overtoad's answers of 2026-12-05T10:01:10Z (the log's last four rows): they adopted neither O2-B nor
U3T-B, so Part 1.2 needs no further alignment; P2's answer adds the pre-registration's PR-0.7 (20), aligned by P12, and
the J6 answer (its result reported beside E1's share) is carried into P07 and P09. P11 names the answers.

## P01 -- Status line (line 7)

Replace

```text
**Status**: v0.6 -- the design of record for Phase 1: v0.4, after three rounds of design review (Part 14), with the Overtoad's rulings on Q6 and Q7 recorded (Part 13; Part 14.4 lists what they changed) and the Phase-1 pre-registration v1.0 recorded (Part 14.5).
```

with

```text
**Status**: v0.7 -- the design of record for Phase 1: v0.4, after three rounds of design review (Part 14), with the Overtoad's rulings on Q6 and Q7 recorded (Part 13; Part 14.4 lists what they changed), the Phase-1 pre-registration v1.0 recorded (Part 14.5) and its v1.1, which carries the Overtoad's rulings of 2026-12-04, recorded (Part 14.6).
```

## P02 -- Part 1.2, the paragraph under the table (line 67)

Replace

```text
which the Phase-1 pre-registration proposes (a use case by horizon table of metrics and thresholds) for the Overtoad to ratify.
```

with

```text
which the Phase-1 pre-registration fixes (a use case by horizon table of metrics and thresholds, proposed in its v1.0 and ratified by the Overtoad on 2026-12-04, its values changed after a source check: its v1.1's PR-1.3).
```

## P03 -- Part 1.2, the E5 row (line 63)

Replace

```text
L1's sources that pass RQ9's screen report
```

with

```text
L1's sources whose effects pass RQ9's screen (graded per claim: the pre-registration's PR-5.2 and PR-0.7 (18)) report
```

## P04 -- Part 6, RQ9 (lines 522 to 523)

Replace

```text
the screen a source
  passes before it bears on E5.
```

with

```text
the screen each effect a
  source reports passes before it bears on E5 (graded per claim: the pre-registration's PR-5.2).
```

## P05 -- Part 6, the search protocol (lines 544 to 545)

Replace

```text
of trials) that a source reporting return or volatility skill passes before it bears on E5.
```

with

```text
of trials) that each return or volatility effect a source reports passes before it bears on E5 (graded per claim: the
pre-registration's PR-5.2 and PR-0.7 (18)).
```

## P06 -- Part 6, claim discipline (line 564)

Replace

```text
and, for a source bearing on E5, by the methodological screen above.
```

with

```text
and, for each effect bearing on E5, by the methodological screen above.
```

## P07 -- Part 1.2, the E1 row (line 59; recommended)

Replace

```text
correcting it in process (N8's reference memory; the harness's `alignment: current` for O3, if L0 grades O3 a DEFECT: Part 11)
```

with

```text
correcting it in process (N8's reference memory; the harness's `alignment: current` for O3, if L0 grades O3 a DEFECT: Part 11; for L0's J6, the readout's intercept-only fit where GCV prefers it, as a one-change arm whose result is reported beside E1's share and not counted in it: the pre-registration's Part 9 and PR-0.7 (19))
```

## P08 -- Part 10, the pre-registration paragraph (line 718)

Replace

```text
it also proposes, from Q6, the use case by horizon table of metrics and thresholds for the Overtoad to ratify, and fixes the horizon grid;
```

with

```text
it also carries, from Q6, the use case by horizon table of metrics and thresholds, which the Overtoad ratified on 2026-12-04 (its v1.1), and fixes the horizon grid;
```

## P09 -- Part 11 (line 779)

Replace

```text
never to both. Then the recommendations,
```

with

```text
never to both. The readout's correction for L0's J6 (the intercept-only fit where GCV prefers it) is a one-change arm, not a factor, its result reported beside E1's share and not counted in it (the pre-registration's Part 9 and PR-0.7 (19); post hoc). Then the recommendations,
```

## P10 -- Part 13, Q6's row (line 831)

Replace

```text
The Phase-1 pre-registration proposes the concrete metric and threshold per use case and horizon for the Overtoad to ratify; each is fixed before any result is read against it (Parts 1.2, 10, 11) |
```

with

```text
The Phase-1 pre-registration proposes the concrete metric and threshold per use case and horizon for the Overtoad to ratify; each is fixed before any result is read against it (Parts 1.2, 10, 11). Ratified 2026-12-04T01:35:00Z; c and U2's Sharpe ratios changed at 07:21:04Z after a source check (the pre-registration's v1.1, PR-1.3, and its log) |
```

## P11 -- New Part 14.6, after Part 14.5 (before the `---` that ends Part 14)

Insert

```text
### 14.6 The Phase-1 pre-registration v1.1 (v0.7, <date>)

`reports/2026-12-03_lmu-skill-reevaluation/preregistration_phase1.md` v1.1, sha256 `<v1.1 sha256>`, after a one-lane
fidelity review (`<record path>`), replaces v1.0 (sha256
`8f1612320afbaa089b0b53ef1fe1ab3e5683ddc86a1236b2d9f50483c57e44ba`, Part 14.5). It carries, in one version, the
Overtoad's rulings logged in `reports/2026-12-03_lmu-skill-reevaluation/preregistration_phase1_log.md`: PR-1.3's use
case by horizon table ratified (2026-12-04T01:35:00Z), so Part 14.5's "awaits the Overtoad's ratification" no longer
holds, with c = 5 bp per round trip and U2's annualized market Sharpe ratio 0.40 rising to 0.45 (Delta S^2 = 0.0425 a
year) after a source check (07:21:04Z), and the numbers they move; SESOI_U3 on the QLIKE ratio after the volatility
proxy's measured noise floor is removed; signed mappings and unmapped information ratios (PR-2.3); one-sided bounds in
E5's presence rule (PR-5.4); RQ9's screen graded per claim (PR-5.2); and L0's J6 as a one-change arm in L5's design,
with P4 reported both ways (its Part 9). The rulings of 2026-12-05T10:01:10Z add L1's eligibility items (a headline
widened only when chosen after the results were seen; an R2 computed exactly from reported losses; a pretrained
model's training data graded under S2; S2 per specification, S3 and S4 per source; an R2 against a zero forecast as
a lower bound only), five conventions (authors by ORCID or full name; reviews coded discovery only; the conditional
squared Sharpe ratio; U3's threshold, theta and q on the noise-corrected scale; the J6 arm reported beside E1's
share), U1's statistic demeaned by the later blocks' mean with v1.0's statistic and the ratio of their standard
errors displayed beside, and U2 read at the forecast level with the method-level test beside. Each is labeled post
hoc where its PR-0.5 requires. It adds three departures from this plan, twenty in all (its PR-0.7 (18) to (20)):
RQ9's screen grades each effect, where Part 6 and Part 1.2's E5 row had a source pass it (both now say so); the J6
correction is a one-change arm, where Part 11 crosses the corrections that act on the same cells (Part 11 now says
so); and U2's verdicts take one route per horizon, where Part 10 asks L5 for a lag rule of several lags or a
bootstrap (Part 10 now says so). The scripts that held v1.0's sha256 hold v1.1's from the same pull request.
```

## P12 -- Part 10, the pre-registration paragraph's lag rule (lines 711 to 712)

Replace

```text
(several lags with the verdict at the most conservative, or a stationary block bootstrap: the study's J.1 B1 and I.3
item 9);
```

with

```text
(several lags with the verdict at the most conservative, or a stationary block bootstrap: the study's J.1 B1 and I.3
item 9; for U2's verdicts, the routes the Phase-1 pre-registration's PR-1.3 fixes: its PR-0.7 (20));
```

## N01 -- noticed, not drafted

The status line's last sentence, "Nothing in Parts 5 to 11 has been executed.", is stale: LD, L0, L1 (parts 1 and 2),
L3 and L2 part A have run and L4's environments are built. It is not a consequence of v1.1, so this file proposes no
text for it.
