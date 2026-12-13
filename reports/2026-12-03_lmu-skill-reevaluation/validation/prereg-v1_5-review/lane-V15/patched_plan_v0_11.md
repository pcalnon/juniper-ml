# Plan v0.11: the changes pre-registration v1.5 forces (draft, lane D5, third run)

Written by the v1.5 drafter (brief `tmp/reeval/briefs/PREREG_V1_5_DRAFT.md`) by `tmp/reeval/v1_5/build_draft.py`. The
plan is `notes/JUNIPER_2026-12-03_JUNIPER-RECURRENCE_LMU-SKILL-STUDY-REEVALUATION-PLAN.md`, v0.10, sha256 `97bf112b7639b8166078c7966b10b560e13022e51f47db94cf291f1940dcfc11`
(frozen copy `tmp/reeval/v1_5/frozen/plan_v0_10.md`). Each old text below occurs exactly once in v0.10 (the builder stops
otherwise); the changes apply in order (P01 to P04 on the status line, P05 after Part 14.9), and undoing them gives v0.10
back byte for byte (`build_report.json`, `plan`). `plan_v0_11_APPLIED.md` is v0.10 with them applied, the fill-ins
unfilled: `{DATE}` (the landing date), `{V1_5_SHA256}` (v1.5's sha256) and `{V1_5_RECORD}` (the fidelity
review's record, `reports/2026-12-03_lmu-skill-reevaluation/validation/prereg_v1_5_record.md`). The plan's Part numbering
was checked first: Parts 1 to 13 with 5A, Part 14.1 to 14.9, Appendix A; Part 6 is line L1's, Part 10 line L5's, Part
4.2 the phases. No ruling departs from the plan, so Part 6 needs no alignment. The whole plan was swept for sentences a
ruling of 2026-12-12T04:26:35Z contradicts or juniper-ml#2949 made stale (searched: "re-edit", "v0.1", "v0.9", "L1 note", "not
yet", "is to ", "listed for", "for the Overtoad", "awaiting", "open for", "to be ruled", "catalog", "signal kind",
"own-ticker", "market-wide", "own past", "median over", "of its own kind"): only the status line's two statements (P03, P04)
are stale; the closing list gives every other hit. Nothing else in the plan changes.

## P01 -- Status line (the version)

Why: v1.5 is recorded in a new Part 14.10 (as v1.4 moved the plan to v0.10).

Old (v0.10):

```text
**Status**: v0.10 -- the design of record
```

New (v0.11):

```text
**Status**: v0.11 -- the design of record
```

## P02 -- Status line (the pre-registration's versions)

Why: v1.5 recorded (brief: the status line, v0.11, Part 14.10).

Old (v0.10):

```text
its v1.3, which carries the Overtoad's rulings of 2026-12-10, recorded (Part 14.8) and its v1.4, which carries the Overtoad's rulings of 2026-12-11, recorded (Part 14.9).
```

New (v0.11):

```text
its v1.3, which carries the Overtoad's rulings of 2026-12-10, recorded (Part 14.8), its v1.4, which carries the Overtoad's rulings of 2026-12-11, recorded (Part 14.9) and its v1.5, which carries the Overtoad's rulings of 2026-12-12, recorded (Part 14.10).
```

## P03 -- Status line (line L1's results on main: stale since juniper-ml#2949)

Why: Brief: v0.10's status line names the L1 note v0.12 and lists line L1's catalog re-edit as not yet run, both false since juniper-ml#2949 (squash dce0f7be) merged at 2026-12-12T04:37:34Z with the L1 note v0.13 (the session-8 handoff's Done table; COMMON_RULES_S9.md). The evidence README indexes the re-edit (its l1/ section: the catalog "re-edited to those rulings on 2026-12-12", determinability.json's rulings_s8_counts_four_ways, prisma.json's accounting "unchanged by the re-edit"), so the sentence's "each indexed in" the README stays true with #2949 added. "left that state unchanged": determinability.json, rulings_s8_counts_four_ways.stopping_rule.unchanged_by_the_rulings (true); RULINGS_NEEDED.txt ("PR-5.6's accounting is the same under every way"). "the L1 note v0.14": the version the same landing gives the note (version_mentions.txt proposes it: the statements of the rulings of 2026-12-12T04:26:35Z as confirmed); if the landing keeps the note at v0.13, write v0.13. Part 6 is line L1's Part (the plan's headings checked: 5 L0, 5A LD, 6 L1, 7 L2, 8 L3, 9 L4, 10 L5, 11 S; 14.1 to 14.9, then 14.10).

Old (v0.10):

```text
L1's parts 1 to 5 (Part 6; #2776, #2909, #2924, #2928, #2936; part 5, the bounded one, ended with the pre-registration's PR-5.6 NOT MET and the coverage stated as a limit, the L1 note v0.12)
```

New (v0.11):

```text
L1's parts 1 to 5 and its catalog re-edited to the pre-registration's v1.4 (Part 6; #2776, #2909, #2924, #2928, #2936, #2949; part 5, the bounded one, ended with the pre-registration's PR-5.6 NOT MET and the coverage stated as a limit, and the re-edit, which the Overtoad confirmed as applied at 2026-12-12T04:26:35Z (Part 14.10), left that state unchanged; the L1 note v0.14)
```

## P04 -- Status line (not yet run)

Why: The re-edit has landed (P03; juniper-ml#2949), so it leaves the list. Nothing replaces it: v1.5 sets line L1 no further step (its rulings confirm the re-edit as applied; the session-8 handoff's item 1: "No catalog re-edit follows").

Old (v0.10):

```text
Not yet run: LD's re-selection under the pre-registration's PR-4.6, L1's catalog re-edited to the pre-registration's v1.4, L2's part B,
```

New (v0.11):

```text
Not yet run: LD's re-selection under the pre-registration's PR-4.6, L2's part B,
```

## P05 -- Part 14.10 (new: v1.5 recorded)

Why: Brief: a new Part 14.10 recording v1.5 in Part 14.9's style (no new departure; the scripts holding v1.4's sha256 hold v1.5's from the same pull request; the catalog unchanged, the rulings having confirmed the re-edit as applied); fill-ins at landing: {DATE}, {V1_5_SHA256}, {V1_5_RECORD} (reports/2026-12-03_lmu-skill-reevaluation/validation/prereg_v1_5_record.md, as tmp/reeval/s9/apply_plan_v0_11.py fills it). "frozen as validation/frozen/prereg_v1_4.md" follows v1.2's to v1.4's freezing (the orchestrator confirms the path). Its Part 9 sentence follows the DRAFT's C07 (DERIVED): if the fidelity review drops C07, it reads "Its Part 9 is unchanged." as Part 14.9's does. The old text starts two lines up so that it occurs once in v0.10 (Part 14.9's last sentences; Part 14.8 ends "hold v1.3's from the same pull request" too).

Old (v0.10):

```text
where its PR-0.5 requires; none moves a number. It adds no departure from this plan (twenty-two in all, as Part 14.8
records). Its Part 9 is unchanged. The scripts that held v1.3's sha256 hold v1.4's from the same pull request.

---

## Appendix A
```

New (v0.11):

```text
where its PR-0.5 requires; none moves a number. It adds no departure from this plan (twenty-two in all, as Part 14.8
records). Its Part 9 is unchanged. The scripts that held v1.3's sha256 hold v1.4's from the same pull request.

### 14.10 The Phase-1 pre-registration v1.5 (v0.11, {DATE})

`reports/2026-12-03_lmu-skill-reevaluation/preregistration_phase1.md` v1.5, sha256 `{V1_5_SHA256}`, after a one-lane
fidelity review (`{V1_5_RECORD}`), replaces v1.4 (sha256
`03cfac6505d317ad080b85c3726694509e43f56f7d5bafd4e8f21ff0239414ed`, Part 14.9), frozen as
`reports/2026-12-03_lmu-skill-reevaluation/validation/frozen/prereg_v1_4.md`. It carries the Overtoad's rulings of
2026-12-12T04:26:35Z logged in `reports/2026-12-03_lmu-skill-reevaluation/preregistration_phase1_log.md`, asked after
line L1's catalog had been re-edited to the rulings of 2026-12-11T22:32:51Z and checked by one lane (landed
afterwards by juniper-ml#2949), with the candidate texts whose words it carries
(`reports/2026-12-03_lmu-skill-reevaluation/validation/prereg-v1_5-rulings/RULINGS_NEEDED.txt`, its items S1 to S4 and
S9, not the pre-registration's rulings S1 to S10 of 2026-12-10T22:53:54Z nor PR-5.2's grades S1 to S5), each
confirming the re-edit as applied: before any PES value, the sentences carrying the rulings of 2026-12-11T22:32:51Z
reaching every catalog entry they describe, whatever part of line L1 cataloged it (S1), a median over a source's
specifications entering every kind any of them belongs to (S2), an index's own past its own lagged returns or prices,
or signals computed from its own prices or volume, a realized variance or volatility used as a risk predictor not
(S3), and a statistic pooled over individual stocks and index funds, each member's own past its predictor, entering
own-ticker and market-wide (S4); before any E5 verdict, Fons et al.'s and Martin and Wagner's universes a
large-capitalization index's full membership over time, class 0 (S9). S2, S3 and S4 carry their candidate texts in its
PR-2.2; S1 and S9 carry no text, its earlier words already saying what each confirms. Line L1's catalog does not
change, the rulings having confirmed the re-edit as applied, and no count moves. Each is labeled post hoc where its
PR-0.5 requires; none moves a number. It adds no departure from this plan (twenty-two in all, as Part 14.8 records).
Its Part 9 widens the carry item C3-16 to a market-wide median holding an effect whose mapped R2 is that of the
cross-sectionally demeaned target, Feng et al.'s three mean cross-sectional rank ICs being market-wide by S4. The
scripts that held v1.4's sha256 hold v1.5's from the same pull request.

---

## Appendix A
```

## Considered and left unchanged (every plan sentence checked against S1 to S4, S9 and juniper-ml#2949)

- Part 14.9's "so line L1's catalog is re-edited to the rulings under v1.4 (C5-1 with F5-14 and F5-5 undone, R4 applied where F5-2 kept class 0, and each ruling's text applied to like entries in every part)": a record of v1.4's push, kept (the re-edit has since landed, juniper-ml#2949: P03 and Part 14.10 say so), as Part 14.8's "hold v1.3's from the same pull request" was kept by v0.10.
- Part 1.2's "one per signal kind, cross-sectional and market-wide: Part 10" and Part 10's "Each floor is compared with the SESOI of its own kind (cross-sectional or market-wide; Part 1.2)": S2 to S4 say which kinds a literature effect enters; the own-ticker kind and the pooled-arm reading are the pre-registration's PR-0.7 (5) and (3).
- Part 6's "no monthly or index-level result reaches the daily single-stock setting unmarked": S4's pooled statistic keeps its setting class (ruling Q1 of 2026-12-10T22:53:54Z: class 2 or 3), so it is marked; S3's realized-variance predictors stay market-wide, marked likewise.
- Part 6's screen items ("look-ahead, survivorship, ...") and its eligibility: S9 leaves survivorship to the screen's S3, as the item names it; S1 sets no scope the plan states.
- Part 6's stopping rule (aligned to PR-0.7 (21) and (22)): unchanged by the rulings (determinability.json, rulings_s8_counts_four_ways.stopping_rule.unchanged_by_the_rulings).
- Part 10's pre-registration paragraph ("L5's own file is written in Phase 2, with those results in hand") and Part 4.2's phases: unchanged by any ruling.
- Part 13 (Q1 to Q7): the rulings of 2026-12-12T04:26:35Z resolve none of its questions (their items S1 to S4 and S9 are another list).
- The header's "Adjacent arc (running concurrently)" line and Part 4.3: the R1 to R5 arc has closed (juniper-ml#2942 and #2950, 2026-12-12: COMMON_RULES_S9.md), which no ruling and no juniper-ml#2949 change made stale; Part 4.3's fence still binds (COMMON_RULES_S9.md). Left to the orchestrator; outside this change list.
- The pre-push lane P8's P8-5 suggestion ("Not yet on main" for the status line's "Not yet run" at v0.11): not adopted (the brief keeps the plan's other text). L5's pre-registration has been drafted since 2026-12-12 (lane L5D, session 9), but no L5 run has begun, so "Not yet run: ... L5 (Part 10)" stays true in the status line's own sense.
- Parts 14.6 to 14.9: records of v1.1 to v1.4, kept as written.
