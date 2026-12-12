# Plan v0.10: the changes pre-registration v1.4 forces (draft, lane D4)

Written by the v1.4 drafter (brief `tmp/reeval/briefs/PREREG_V1_4_DRAFT.md`) by `tmp/reeval/v1_4/build_draft.py`. The
plan is `notes/JUNIPER_2026-12-03_JUNIPER-RECURRENCE_LMU-SKILL-STUDY-REEVALUATION-PLAN.md`, v0.9, sha256 `c96f244e8146a53c977b43f8f263aa5163613671ab7a86c934c074a40a19ac27`
(frozen copy `tmp/reeval/v1_4/frozen/plan_v0_9.md`). Each old text below occurs exactly once in v0.9 (the builder stops
otherwise); the changes apply in order (P01 to P04 on the status line, P05 after Part 14.8), and undoing them gives v0.9
back byte for byte (`build_report.json`, `plan`). `plan_v0_10_APPLIED.md` is v0.9 with them applied, the fill-ins
unfilled: `{DATE}` (the landing date), `{V1_4_SHA256}` (v1.4's sha256) and `{V1_4_RECORD}` (the fidelity
review's record, for example `reports/2026-12-03_lmu-skill-reevaluation/validation/prereg_v1_4_record.md`). The plan's
Part numbering was checked first: Parts 1 to 13 with 5A, Part 14.1 to 14.8, Appendix A; Part 6 is line L1's, Part 10
line L5's, Part 4.2 the phases. No ruling departs from the plan, so Part 6 needs no alignment (v1.3's P05 aligned it to
PR-0.7 (22); v1.4 adds no departure). Nothing else in the plan changes.

## P01 -- Status line (the version)

Why: v1.4 is recorded in a new Part 14.9 (as v1.3 moved the plan to v0.9)

Old (v0.9):

```text
**Status**: v0.9 -- the design of record
```

New (v0.10):

```text
**Status**: v0.10 -- the design of record
```

## P02 -- Status line (the pre-registration's versions)

Why: v1.4 recorded (brief: the status line, v0.10, Part 14.9)

Old (v0.9):

```text
its v1.2, which carries the Overtoad's rulings of 2026-12-08, recorded (Part 14.7) and its v1.3, which carries the Overtoad's rulings of 2026-12-10, recorded (Part 14.8).
```

New (v0.10):

```text
its v1.2, which carries the Overtoad's rulings of 2026-12-08, recorded (Part 14.7), its v1.3, which carries the Overtoad's rulings of 2026-12-10, recorded (Part 14.8) and its v1.4, which carries the Overtoad's rulings of 2026-12-11, recorded (Part 14.9).
```

## P03 -- Status line (line L1's parts with results: stale since juniper-ml#2936)

Why: Brief: v0.9's status line lists line L1's bounded part 5 as not yet run, but part 5 landed in juniper-ml#2936 (squash 7a0eeec5, merged 2026-12-11T17:05:22Z: the session-7 handoff's Done table; the running log), the L1 note v0.12, PR-5.6 NOT MET, the coverage a limit (l1/prisma.json, coverage_limit_part5); the evidence README indexes it (its l1/ section, lines 142 to 159). Part 6 is line L1's Part (checked against the plan's headings: 5 L0, 5A LD, 6 L1, 7 L2, 8 L3, 9 L4, 10 L5, 11 S; 14.1 to 14.8, then 14.9).

Old (v0.9):

```text
L1's parts 1 to 4 (Part 6; #2776, #2909, #2924, #2928)
```

New (v0.10):

```text
L1's parts 1 to 5 (Part 6; #2776, #2909, #2924, #2928, #2936; part 5, the bounded one, ended with the pre-registration's PR-5.6 NOT MET and the coverage stated as a limit, the L1 note v0.12)
```

## P04 -- Status line (not yet run)

Why: Part 5 has run (P03); the step the rulings of 2026-12-11T22:32:51Z set for line L1 (its catalog re-edited to them under v1.4: the session-7 handoff's item 1 (b)) takes its place. If the re-edit has landed before v1.4's push, the orchestrator moves it to P03's list instead.

Old (v0.9):

```text
Not yet run: LD's re-selection under the pre-registration's PR-4.6, L1's bounded part 5, L2's part B,
```

New (v0.10):

```text
Not yet run: LD's re-selection under the pre-registration's PR-4.6, L1's catalog re-edited to the pre-registration's v1.4, L2's part B,
```

## P05 -- Part 14.9 (new: v1.4 recorded)

Why: Brief: a new Part 14.9 recording v1.4 in Part 14.8's style (no new departure; the scripts holding v1.3's sha256 hold v1.4's from the same pull request; line L1's catalog to be re-edited to the rulings under v1.4); fill-ins at landing: {DATE}, {V1_4_SHA256}, {V1_4_RECORD} (for example reports/2026-12-03_lmu-skill-reevaluation/validation/prereg_v1_4_record.md). "frozen as validation/frozen/prereg_v1_3.md" follows v1.2's and v1.3's freezing (the orchestrator confirms the path).

Old (v0.9):

```text
unchanged. The scripts that held v1.2's sha256 hold v1.3's from the same pull request.

---

## Appendix A
```

New (v0.10):

```text
unchanged. The scripts that held v1.2's sha256 hold v1.3's from the same pull request.

### 14.9 The Phase-1 pre-registration v1.4 (v0.10, {DATE})

`reports/2026-12-03_lmu-skill-reevaluation/preregistration_phase1.md` v1.4, sha256 `{V1_4_SHA256}`, after a one-lane
fidelity review (`{V1_4_RECORD}`), replaces v1.3 (sha256
`05304d7e9b6e471806c21810c4016af0f034219266483d5d8620d4faf69c859b`, Part 14.8), frozen as
`reports/2026-12-03_lmu-skill-reevaluation/validation/frozen/prereg_v1_3.md`. It carries the Overtoad's rulings of
2026-12-11T22:32:51Z logged in `reports/2026-12-03_lmu-skill-reevaluation/preregistration_phase1_log.md`, asked after
line L1's part 5 and its result review with the candidate texts whose words it carries
(`reports/2026-12-03_lmu-skill-reevaluation/validation/prereg-v1_4-rulings/RULINGS_NEEDED.txt`, its items R1 to R4 and
A1 to A5, not the pre-registration's rulings R1 to R12 of 2026-12-08T04:30:09Z): before any PES value, a ticker's own
past predicting its return own-ticker whatever the instrument, an index's own past market-wide as well (R1), and the
membership of the cross-section a predictor is computed from, however chosen, no estimate the input depends on (R2);
before any E5 verdict too, a hit rate not mapped where the source shows neither the training data's mean sign nor its
majority class unless the source demeaned the target (R3), and class 0's stocks a large-capitalization index's full
membership over time or the broad universe's large-capitalization segment, a chosen subset of them individual stocks of
any universe (R4); and the stopping rule's
accounting (A1, a keyword-filtered set's count of all its citers taken by a later metadata query, both times recorded
and the outside count an approximation; A2, a rule whose parameters the source does not state not shown fixed before
the evaluation data; A3 to A5 carry no text, the ruling giving them none). R1, R2 and R4 differ from line L1's part-5
result review's edits, so line L1's catalog is re-edited to the rulings under v1.4 (C5-1 with F5-14 and F5-5 undone, R4
applied where F5-2 kept class 0, and each ruling's text applied to like entries in every part). Each is labeled post hoc
where its PR-0.5 requires; none moves a number. It adds no departure from this plan (twenty-two in all, as Part 14.8
records). Its Part 9 is unchanged. The scripts that held v1.3's sha256 hold v1.4's from the same pull request.

---

## Appendix A
```

## Considered and left unchanged (every plan sentence checked against R1 to R4 and A1 to A5)

- Part 1.2's "one per signal kind, cross-sectional and market-wide" and Part 10's "the SESOI of its own kind (cross-sectional
  or market-wide; Part 1.2)": the own-ticker kind R1 reads is the pre-registration's own third kind (its PR-0.7 (5), (3)).
- Part 6's "no monthly or index-level result reaches the daily single-stock setting unmarked": under R1 an index's effect
  enters the own-ticker kind marked by its setting class (class 2 or 3), never read as single-stock evidence.
- Part 6's screen items ("look-ahead, survivorship, ...") and RQ9: R2 reads the pre-registration's S2, which the plan
  defers to ("graded per claim: the pre-registration's PR-5.2"); a judgment the fidelity review may revisit (CHANGES.md).
- Part 10's T3.5 ("scored by hit rate against the majority class"): L5's own forecasts, consistent with R3.
- Part 1.2's E5 row ("next-day single-stock returns of large capitalization stocks") and its "setting-distance order":
  R4 refines the pre-registration's own classes.
- Part 6's stopping rule and eligibility (aligned to PR-0.7 (21) and (22)): A1 and A2 read PR-5.6 and PR-5.1, which the
  plan defers to; Part 6's sentence on line L1's one more budgeted part stays true (it states the rule; part 5 has run).
- Part 4.2's phases and Part 10's "L5's own file is written in Phase 2, with those results in hand": unchanged by any ruling.
- Part 13 (Q1 to Q7): the rulings of 2026-12-11T22:32:51Z resolve none of its questions (their items R1 to R4 and A1 to A5 are another
  list).
- Parts 14.6 to 14.8: records of v1.1 to v1.3, kept as written (14.8's "hold v1.3's from the same pull request" dates the
  move by its pull request, as 14.7's did; 14.9 records the next).
