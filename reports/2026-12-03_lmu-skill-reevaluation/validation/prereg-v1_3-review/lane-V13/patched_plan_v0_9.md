# Plan v0.9: the changes pre-registration v1.3 forces (draft, lane D3)

Written by the v1.3 drafter (brief `tmp/reeval/briefs/PREREG_V1_3_DRAFT.md`) by `tmp/reeval/v1_3/build_draft.py`. The
plan is `notes/JUNIPER_2026-12-03_JUNIPER-RECURRENCE_LMU-SKILL-STUDY-REEVALUATION-PLAN.md`, v0.8, sha256 `ff7c41743253941959476507f27be2aec1dcc202aafc9bd65edc777aefcdfc33`
(frozen copy `tmp/reeval/v1_3/frozen/plan_v0_8.md`). Each old text below occurs exactly once in v0.8 (the builder stops
otherwise); the changes apply in order (P01 to P04 on the status line, P05 in Part 6, P06 after Part 14.7), and undoing
them gives v0.8 back byte for byte (`build_report.json`, `plan`). `plan_v0_9_APPLIED.md` is v0.8 with them applied, the
fill-ins unfilled: `{DATE}` (the landing date), `{V1_3_SHA256}` (v1.3's sha256) and `{V1_3_RECORD}` (the
fidelity review's record, for example `reports/2026-12-03_lmu-skill-reevaluation/validation/prereg_v1_3_record.md`). The
plan's Part numbering was checked first: Parts 1 to 13 with 5A, Part 14.1 to 14.7, Appendix A; Part 6 is line L1's, Part 10
line L5's, Part 4.2 the phases. Nothing else in the plan changes.

## P01 -- Status line (the version)

Why: v1.3 is recorded in a new Part 14.8 (as v1.2 moved the plan to v0.8)

Old (v0.8):

```text
**Status**: v0.8 -- the design of record
```

New (v0.9):

```text
**Status**: v0.9 -- the design of record
```

## P02 -- Status line (the pre-registration's versions)

Why: v1.3 recorded (brief: the status line, v0.9, Part 14.8)

Old (v0.8):

```text
its v1.1, which carries the Overtoad's rulings of 2026-12-04 and 2026-12-05, recorded (Part 14.6) and its v1.2, which carries the Overtoad's rulings of 2026-12-08, recorded (Part 14.7).
```

New (v0.9):

```text
its v1.1, which carries the Overtoad's rulings of 2026-12-04 and 2026-12-05, recorded (Part 14.6), its v1.2, which carries the Overtoad's rulings of 2026-12-08, recorded (Part 14.7) and its v1.3, which carries the Overtoad's rulings of 2026-12-10, recorded (Part 14.8).
```

## P03 -- Status line (line L1's parts with results: stale since juniper-ml#2928)

Why: Brief: v0.8's status line says line L1's parts 1 to 3 have results; part 4 landed in juniper-ml#2928 (squash 18dd2202, merged 2026-12-10T19:40:00Z: the running log, tmp/reeval/RUNNING_LOG.md; COMMON_RULES_S7.md), the L1 note v0.10. Part 6 is line L1's Part (checked against the plan's headings: 5 L0, 5A LD, 6 L1, 7 L2, 8 L3, 9 L4, 10 L5, 11 S).

Old (v0.8):

```text
L1's parts 1 to 3 (Part 6; #2776, #2909, #2924)
```

New (v0.9):

```text
L1's parts 1 to 4 (Part 6; #2776, #2909, #2924, #2928)
```

## P04 -- Status line (not yet run)

Why: Part 4 has run (P03); the next step the ruling of 2026-12-10T22:53:54Z sets (one more budgeted part of line L1) takes its place, named as the handoff names it ("L1 part 5, bounded"). If part 5 has landed before v1.3's push, the orchestrator moves it to P03's list instead.

Old (v0.8):

```text
Not yet run: LD's re-selection under the pre-registration's PR-4.6, L1's part 4, L2's part B,
```

New (v0.9):

```text
Not yet run: LD's re-selection under the pre-registration's PR-4.6, L1's bounded part 5, L2's part B,
```

## P05 -- Part 6, search protocol (the stopping rule, aligned to PR-0.7 (22))

Why: The new departure (22), aligned in the body as v0.8 aligned Part 6 to (21) (its sentence cites "PR-5.6 and PR-0.7 (21)" the same way); the words are the log row's (DERIVED, as in the pre-registration's C19).

Old (v0.8):

```text
keyword filters (the pre-registration's PR-5.6 and PR-0.7 (21)). The evidence matrix has a setting-distance column, so no monthly or index-level result
```

New (v0.9):

```text
keyword filters (the pre-registration's PR-5.6 and PR-0.7 (21)); line L1 runs one more budgeted part after its part 4
(about 4 hours: round 5's seeds and the kept records that can bear on E5 or PES first), and L5's pre-registration then
proceeds whatever the rule's state, with the coverage reported as a limit (the pre-registration's PR-5.6 and
PR-0.7 (22)). The evidence matrix has a setting-distance column, so no monthly or index-level result
```

## P06 -- Part 14.8 (new: v1.3 recorded)

Why: Brief: a new Part 14.8 recording v1.3 in Part 14.7's style, with its new departure and the scripts' move; fill-ins at landing: {DATE}, {V1_3_SHA256}, {V1_3_RECORD} (for example reports/2026-12-03_lmu-skill-reevaluation/validation/prereg_v1_3_record.md). "frozen as validation/frozen/prereg_v1_2.md" follows v1.1's freezing (the orchestrator confirms the path).

Old (v0.8):

```text
that held v1.1's sha256 hold v1.2's from the same pull request.

---

## Appendix A
```

New (v0.9):

```text
that held v1.1's sha256 hold v1.2's from the same pull request.

### 14.8 The Phase-1 pre-registration v1.3 (v0.9, {DATE})

`reports/2026-12-03_lmu-skill-reevaluation/preregistration_phase1.md` v1.3, sha256 `{V1_3_SHA256}`, after a one-lane
fidelity review (`{V1_3_RECORD}`), replaces v1.2 (sha256
`0058f7707d827d9c2897017e100d0f00a71f18707eb19877bc15fc1926800fb7`, Part 14.7), frozen as
`reports/2026-12-03_lmu-skill-reevaluation/validation/frozen/prereg_v1_2.md`. It carries the Overtoad's rulings of
2026-12-10T22:53:54Z logged in `reports/2026-12-03_lmu-skill-reevaluation/preregistration_phase1_log.md`, asked after
line L1's part 4 and its result review with the candidate texts whose words it carries
(`reports/2026-12-03_lmu-skill-reevaluation/validation/prereg-v1_3-rulings/RULINGS_NEEDED.txt`, its items Q1 to Q6 and
S1 to S10, with part 4's texts for S1 to S10 beside it in `proposed_prereg_note_part4.txt`): before any PES value, a
statistic over a cross-section that mixes individual stocks with portfolios, funds or indexes placed in the farthest
class any of its members would take (Q1) and a hit rate's p0 taken from the constant a no-skill model fitted to the
training data forecasts (Q2); line L1's part-4 review readings confirmed (a source's headline specification its
headline at every horizon it reports, with R4's same standing stated, Q3; R5 needing each specification's value only
for an even-count median of a statistic not mapped to itself, Q4; revised values and sample-wide filters under R7, Q5;
class 1's "all US stocks" the broad universe itself, Q6); the stopping rule's accounting (S1 to S10: a rule fixed
before the evaluation data an out-of-sample evaluation; a horizon never stated not shown within a factor 4; a future
price a return target; an intraday horizon in sessions; a record's round, a round's seeds and an addition's round;
assets not named not shown to bear; a record resolved in full text as a cataloged report assessed; a keyword-filtered
set's count of all its citers logged; S7's reading and two of the build's corrections carry no text, the ruling giving them none); and
line L1's next step, one more budgeted part, after which L5's pre-registration proceeds whatever the stopping rule's
state, with the coverage reported as a limit (it amends the ruling of 2026-12-08T04:30:09Z that L5's pre-registration
waits for the scoped snowballing, whose sequencing Part 14.7 records). Each is labeled post hoc where its PR-0.5
requires; none moves a number. It adds one departure from this plan, twenty-two in all (its PR-0.7 (22)): line L1's
next step, where Part 6 had snowballing stop when its stopping rule is met (Part 6 now says so). Its PR-0.7 (1) to
(17) stay aligned by reference only, as Part 14.6 records; (18) to (22) are aligned in the body. Its Part 9 is
unchanged. The scripts that held v1.2's sha256 hold v1.3's from the same pull request.

---

## Appendix A
```

## Considered and left unchanged

- Part 4.2's phases ("L2 practices + gaps -> L5 pre-registration (after L2's test rulings)", L1 in Phase 1): the next step
  keeps L5's pre-registration after line L1 (after its part 5) and after L2's test rulings; no departure, no change.
- Part 10's "L5's own file is written in Phase 2, with those results in hand": line L1's results are in hand after part 5,
  the coverage reported as a limit; unchanged.
- Part 1.2's "computed by that rule from L1's catalog and recorded in L5's pre-registration before any T1.2 result is
  read" and its E5 row: Q1 to Q6 and S1 to S10 refine the pre-registration's own rules (PR-0.7 (3), (5)); unchanged.
- Part 6's eligibility and claim discipline: S1 to S10 read PR-5.1 and PR-5.6, which the plan defers to; unchanged.
- Part 14.7 ("with line L1's part 4 snowballing under it before L5's pre-registration is written"): the record of v1.2 and of
  the 2026-12-08 ruling's sequencing, true as written; Part 14.8 records that the 2026-12-10 ruling amends it.
- Part 10's T3.5 ("scored by hit rate against the majority class"): L5's own forecasts, consistent with Q2; unchanged.
- Part 13 (Q1 to Q7): the rulings of 2026-12-10 resolve none of its questions (their items Q1 to Q6 are another list).
- Part 14.6 and 14.7: records of v1.1 and v1.2, kept as written.
