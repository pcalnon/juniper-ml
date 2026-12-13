# Phase-1 pre-registration v1.5 -- fidelity review and landing, record

**Document reviewed**: v1.5's DRAFT, frozen as `validation/frozen/prereg_v1_5_draft.md` (sha256
`2a75256c9bb3c39a7fa6b241b98739a2a0391e228f91d2a08b8d57812b8613d6`, 1081 lines), against v1.4, frozen as
`validation/frozen/prereg_v1_4.md` (sha256 `03cfac6505d317ad080b85c3726694509e43f56f7d5bafd4e8f21ff0239414ed`, 1072
lines), with the plan's v0.11 change list against the plan's v0.10
(`notes/JUNIPER_2026-12-03_JUNIPER-RECURRENCE_LMU-SKILL-STUDY-REEVALUATION-PLAN.md`, sha256 `97bf112b...`).
**Result**: `preregistration_phase1.md` v1.5 (sha256 `837bb5de74b4d6a62e00809aaa329cbabd8370cb85501483f16d86ebbc05b645`,
1081 lines; the same value is in `preregistration_phase1.sha256` and in the log's v1.5 row) and the plan's v0.11 (sha256
`fe7ab9bf7854b46368e4635ddb657c77de39735d6775aaa242a29c05d73287ec`).
**Dates**: drafted, reviewed and landed 2026-12-13 (UTC); session 9 began on 2026-12-12, and its first two runs wrote no
draft (section 1).
**Rulings carried**: every row of `preregistration_phase1_log.md` dated 2026-12-12T04:26:35Z, verbatim there; the
candidate texts they adopt are `validation/prereg-v1_5-rulings/RULINGS_NEEDED.txt` (sha256 `7f08de91...`: candidate A of
S2, S3 and S4 of 2026-12-12T04:26:35Z; S1 and S9 of that time carry no text, their chosen candidates reading "Text: none
needed"). Below, S1 to S4 and S9 are the items ruled at 2026-12-12T04:26:35Z, cited with that time, never the rulings S1
to S10 of 2026-12-10T22:53:54Z nor PR-5.2's grades S1 to S5.

## 1. How v1.5 was made

Session 9 ran three times. Its first two runs (orchestrators 81b9126f and cc488944) ended on 2026-12-12 at 15:57:08Z and
16:33:54Z, when another arc's mutation test of a process-killing helper (juniper-ml#2947's `kill_by_env`) sent SIGKILL
to every process of the user, and lane D5's first two runs died with them before writing a draft (the first at its step
11, its design fixed; the second at its step R4). The third run (orchestrator 671f83d8, from 2026-12-13T11:11Z)
relaunched D5, whose third run wrote the DRAFT and every deliverable, then ran lane V15 and the landing (the arc's
running log, `tmp/reeval/RUNNING_LOG.md`, from "SESSION 9 START", its correction at 2026-12-13T11:18:11Z; the
drafter's `prereg-v1_5-review/drafter/LOG.md`). Below, "session 9" means all three runs.

1. **The DRAFT** (session 9's drafter, lane D5, its third run, 2026-12-13, 11:16Z to 11:54Z): v1.4 amended by the
   rulings of 2026-12-12T04:26:35Z that carry a text, each in PR-2.2 and labeled post hoc (PR-0.5): 7 changes, each a
   row of `prereg-v1_5-review/drafter/CHANGES.md`: the header 3 (C01 to C03); PR-2.2 3 (C04, ruling S3 of
   2026-12-12T04:26:35Z, after the sentence of ruling R1 of 2026-12-11T22:32:51Z, whose "an index's own past" it
   defines; C05, ruling S2 of 2026-12-12T04:26:35Z, after "a specification enters every kind its predictors belong
   to"; C06, ruling S4 of 2026-12-12T04:26:35Z, before the floors); Part 9 1 (C07, DERIVED from S4 of
   2026-12-12T04:26:35Z). S1 and S9 of 2026-12-12T04:26:35Z carry no text (rows N1 and N2: v1.4's words already say
   what each confirms). PR-0.7 is unchanged (no ruling departs from the plan's v0.10, checked ruling by ruling). Applied
   by `prereg-v1_5-review/drafter/build_draft.py`, whose inversion gives v1.4 back byte for byte (`build_report.json`).
   No number moved. The drafter also wrote the plan's change list (`drafter/plan_v0_11.md`: P01 to P05), the log row's
   draft (`drafter/log_row.txt`), a survey of the scripts that name v1.4 (`drafter/script_constants.txt`: 14 hold its
   sha256, with 39 lines to move; its part B classifies the 16 lines of the catalog re-edit's two scripts and line L1's
   build that name v1.4, all HISTORICAL) and a census of every line naming v1.4 in the arc's notes and evidence files
   (`drafter/version_mentions.txt`: 127 mentions, 16 PRESENT, one more PRESENT by consequence of C07 (the L2 note's
   pointer to Part 9), one HISTORICAL line the landing extends (the README's line 73), and five statements of the L1
   note that the rulings of 2026-12-12T04:26:35Z make stale, with the note's v0.14 status line and a proposed
   Validation-record entry).
2. **The adaptations, the DERIVED texts and the ambiguities** (`CHANGES.md`). Each adaptation is only what joining
   needs: each text's locator prefix "PR-2.2: " dropped; each final period replaced by the attribution "(ruling Sn of
   2026-12-12T04:26:35Z, post hoc: PR-0.5)" and the kinds' list's "; "; first letters kept lower case, mid-list; the
   semicolon inside S3's text of 2026-12-12T04:26:35Z kept, its second clause completing its first; v1.4's lines 428 to
   430 rewrapped as one paragraph, cut into three adjacent pieces of v1.4's bytes so that no two changes overlap; and
   C03's list join. No reconciliation was needed: the "enters" of S4 of 2026-12-12T04:26:35Z carries no "only", so a
   pooled statistic that ranks its members keeps the cross-sectional kind beside v1.4's "a specification enters every
   kind its predictors belong to" (ruling Q1 of 2026-12-10T22:53:54Z still giving its class), and S3 of
   2026-12-12T04:26:35Z leaves an index's realized-variance predictor in v1.4's market-wide kind. Two DERIVED texts:
   C07, a sentence of its own after Part 9's v1.2 paragraph, asking C3-16's question of a market-wide median too,
   because S4 of 2026-12-12T04:26:35Z puts Feng et al.'s three mean cross-sectional rank ICs, the only market-wide
   effects in line L1's catalog whose mapped R2 is that of the cross-sectionally demeaned target (a read-only check of
   `l1/catalogue.json`: ids, kinds and metrics), into the market-wide kind; and C03's clause telling the labels of
   2026-12-12T04:26:35Z from the rulings S1 to S10 of 2026-12-10T22:53:54Z and PR-5.2's grades S1 to S5. The drafter
   left seven ambiguities to the review, each about a ruling of 2026-12-12T04:26:35Z or its placement: S3 names an
   index only; S2 names a median, not a combination; PR-2.3's "(kind k cross-sectional)" beside S4; C07 itself (to be
   dropped if the review preferred Part 9 unchanged); the label collisions; S4's "index funds"; and
   `l1/protocol_part5.md`'s P5-1, which codes class 0 more narrowly than v1.4's sentence of ruling R4 of
   2026-12-11T22:32:51Z that S9 of 2026-12-12T04:26:35Z confirms. The fidelity review appended its corrections to
   `CHANGES.md` (`lane-V15/patched_CHANGES.md`).
3. **The fidelity review**: one lane, V15, at high rigor, on 2026-12-13 (11:55Z to 12:26Z): the DRAFT against v1.4, the
   rulings and line L1's catalog as re-edited, the plan's change list against the plan's v0.10, the log row's draft, the
   script survey, the census with its stale statements, and the texts the landing's editors write (section 2).
4. **The fixes**: all 11 of the lane's fixes (`prereg-v1_5-review/lane-V15/fixes.json`). The 1 on the DRAFT (V15-1a)
   turns it into v1.5 byte for byte (applied by the lane's `build_fixes.py` and, independently, by the orchestrator
   with the arc's applier, `util/ad-hoc/2026-12-03_lmu_reeval_apply_fixes.py --strict`, target by target
   (`landing/reapply_v15.py`): both give `837bb5de...`, and each of the six copies the orchestrator re-applied equals
   the lane's); the 2 on the plan's change list (V15-1b and V15-5) give `lane-V15/patched_plan_v0_11.md`, from which
   the plan's v0.11 was applied; the 3 on the log row's draft (V15-1c, V15-2 and V15-3) give
   `lane-V15/patched_log_row.txt`; the 1 on the census (V15-1d, in the L1 note's proposed entry) gives
   `lane-V15/patched_version_mentions.txt`, from which the L1 note's edits and its landing entry were applied; the 3
   on `CHANGES.md` (V15-1e to V15-1g) give `lane-V15/patched_CHANGES.md`; and the 1 on the script editor (V15-4, its
   docstring only) gives the copy that ran (`landing/edit_scripts.py`, equal to the lane's `patched_edit_scripts.py`;
   the copy before it stays in the arc's scratch as `tmp/reeval/s9/edit_scripts.py`). No second review was owed for
   them; the landing pull request as a whole has a one-lane check before its push (section 5).

## 2. The lane

| Lane | Lens | Findings | BLOCKER | MAJOR | MINOR | NIT | Verdict |
| --- | --- | --- | --- | --- | --- | --- | --- |
| V15 | fidelity of v1.5 to v1.4 and to the rulings of 2026-12-12T04:26:35Z: every difference mapped, the carried texts word for word with their time and post hoc labels, the no-text claims for S1 and S9 of that time, no carried text removing a route (checked against line L1's catalog as re-edited), PR-0.7 against the plan, the header and Part 9 (C07), the plan's change list, the log row, the script and note texts, the version census and the stale statements, the spelling of new text | 5 | 0 | 0 | 2 | 3 | push-with-fixes |

The lane's own diff has the drafter's three hunks, and its 15 word-level operations all map: 12 to the header's
bookkeeping (C01 to C03), 2 to the carried texts (C04 to C06) and 1 to the DERIVED sentence (C07)
(`lane-V15/my_hunks.txt`). The PR-2.2 hunk is pure insertion (v1.4's lines 428 to 430 rewrapped, no word lost), no
British form of v1.4's is converted, no number moved, and the four older sha256 in the header equal the frozen copies'
(`validation/frozen/prereg_v1_0.md` to `prereg_v1_3.md`). The texts of S2, S3 and S4 of 2026-12-12T04:26:35Z are their
candidate A's word for word but for the locator and the final period, each labeled with its time and post hoc. The
no-text claims hold: no v1.5 sentence limits a ruling of 2026-12-11T22:32:51Z to part 5's entries (S1 of
2026-12-12T04:26:35Z), and the class-0 sentence of ruling R4 of 2026-12-11T22:32:51Z has no point-in-time condition and
moves only "a chosen subset" to class 2 (S9 of 2026-12-12T04:26:35Z). Read against line L1's catalog as re-edited
(read-only: ids, kinds, metrics and classes, no value printed), v1.5's words give every entry `RULINGS_NEEDED.txt` names
its current kinds (the twelve named under S2 of 2026-12-12T04:26:35Z, the one under S3 and Feng et al.'s three under S4
of that time), and the sentences they touch are untouched and agree with them: the map-then-median of ruling R5 of
2026-12-08T04:30:09Z, the even-count sentence and the farthest class of rulings Q4 and Q1 of 2026-12-10T22:53:54Z, "one
effect per source per (h, k)", PR-5.2's grade-S2 sentence and the class 0 of ruling R4 of 2026-12-11T22:32:51Z. No count
moves.

No PR-0.7 departure is missed or added: the plan's Parts 1.2 and 10 name two kinds, and PR-0.7 (5) is the
pre-registration's own third kind. Each of P01 to P05's old texts occurs once in v0.10, and the applied copy is v0.10
with them alone (`lane-V15/check_plan.out`); no other plan sentence is left false by juniper-ml#2949 or by the rulings
of 2026-12-12T04:26:35Z (the lane's sweep). The log row's counts and claims hold but for V15-1 to V15-3: the 14, 11, 12
and 2 script lines (by simulation of the script editor), the twelve dated line-L1 scripts, ten of them referencing
`check_prereg`, lane K8's 47 of 48 (`validation/l1-reedit-s8/`) and the stopping rule unchanged. The texts the landing's
editors write were checked true in place: `tmp/reeval/s9/edit_scripts.py`'s 39 pairs and the drafter's
`script_edits.json` give byte-identical scripts with no v1.4 left (`lane-V15/check_edit_scripts.out`), and every header
they write names only rules v1.5 leaves unchanged, so each "none of v1.1 to v1.5 changes these rules" holds;
`tmp/reeval/s9c/note_pin_edits.py`, run with `--part9-amended`, finds every pair once, and its texts, the L2 note's D4.8
pointer to Part 9 and its v0.7 entry among them, read true in place (`lane-V15/check_note_pins.out`);
`tmp/reeval/s9c/readme_edits.py` and `tmp/reeval/s9c/log_row.py` parse and fill correctly. The lane's census
(`lane-V15/census_v14.out`) agrees with the drafter's (`drafter/version_mentions.txt`) on every PRESENT mention, and its
sweep finds the same five stale statements, each new text true in place; the limits L1 to L9 of `RULINGS_NEEDED.txt`
stay limits; the L1 note's v0.14 status line and landing entry are right but for V15-1's words. Every text that dates
v1.5's push or landing uses a fill-in or the date argument. Spelling: 0 hits on every new line, the drafter's and the
patched copies' alike, with a control that finds 5 (`lane-V15/spelling_check.txt`). Every file the lane reviewed has the
sha256 at its end that it had at its start.

The run-3 addendum to the lane's brief (`tmp/reeval/briefs/PREREG_V1_5_FIDELITY_RUN3.md`) asked whether C07 states
exactly what S4 of 2026-12-12T04:26:35Z implies for C3-16, no more. The lane's answer: in substance yes, in its words no
(V15-1). Feng et al.'s three mean cross-sectional rank ICs are the only market-wide effects whose mapped R2 is that of
the cross-sectionally demeaned target (3 of the 35 mapped effects with such an R2, of which 19 are own-ticker), so
C3-16's question now also arises in a market-wide median; but PR-2.2 counts one effect per source per (h, k), so no
median holds more than one of the three, and only the class-2 medians at h 3, 5, 10 and 21 hold one (at h 2, 42 and 63
the effect is class 3, outside the class-2 median). C07 adds no alternative and decides nothing, and it keeps on the
page the reading the catalog applies to PR-2.3's "(kind k cross-sectional)" (the parenthetical names the target's kind),
which, read restrictively, would unmap Feng et al.'s values in market-wide cells against S4 of 2026-12-12T04:26:35Z as
applied. The lane asked that line L5's question on C3-16 be widened to V15-1's words (section 6).

The drafter's ambiguities, as the lane's findings take them up: C07 (V15-1 and the answer above), PR-2.3's parenthetical
(the answer above) and the labels (each carried text and C07 labeled with the time 2026-12-12T04:26:35Z; C03's clause in
the words of the drafter's brief, `tmp/reeval/briefs/PREREG_V1_5_DRAFT.md`). The findings do not take up the other four
(S3 of 2026-12-12T04:26:35Z naming an index only, S2's median and combinations, S4's "index funds" and P5-1's class 0);
they stay as `CHANGES.md` leaves them (section 6). The lane's observations, outside its fixes' targets: O1,
`tmp/reeval/s9/version_mentions_apply.py`'s docstring said the census's stale section is not applied, while its code
applies it; O2, `tmp/reeval/s9/archive_review.py` listed the first run's editors, called the drafter "lane D3" and left
out three patched copies; O3, the lane's census finds two historical lines the drafter's does not list (the plan's line
1060 and the README's line 74, inside its line-73 entry), and no PRESENT mention is missed; O4, the L1 note's "v1.4
(binds)" headers (its lines 3393 and 3958 on main) kept as HISTORICAL, as v1.4's census kept "v1.3 (binds)"; O5, the
memory index preloaded into the lane agreed with its brief. The landing corrected O1 and O2 in its own copies
(section 4).

`prereg-v1_5-review/lane-V15/SHA256SUMS` is the lane's own: `sha256sum -c --ignore-missing SHA256SUMS` in that directory
verifies its 18 archived files, and `prereg-v1_5-review/drafter/SHA256SUMS` the drafter's 12. Each list also names files
that are not archived, which `--ignore-missing` skips: the lane's 46 (its catalog probes, its simulations of the
landing's editors, its word and line diffs, its span counts, census and stale sweep, its fix maker, its collections of
new lines, its start and end sha256 lists, and its patched pre-registration, equal to v1.5, and script editor, equal to
`landing/edit_scripts.py`, archived there) and the drafter's 23 (its catalog and count readers, its applier check, its
concatenation fix with the files from before it, its list of JSON and CSV outputs, the DRAFT, equal to
`validation/frozen/prereg_v1_5_draft.md`, its applied plan, its survey and census scripts with their JSON outputs, its
spelling check script and control, and its stale sweep). They stay in the arc's scratch (`tmp/reeval-v1_5-review/`,
`tmp/reeval/v1_5/`).

## 3. Findings, one row each

| Id | Severity | Location | Defect (first sentence) | Fixes | Verdict |
| --- | --- | --- | --- | --- | --- |
| V15-1 | MINOR | Part 9, the new sentence (`CHANGES.md` C07; the DRAFT's lines 1072 to 1074); its echoes in the plan's change list (P05, Part 14.10), the log row's Part 9 clause, the census (the L1 note's proposed landing entry, third bullet) and `CHANGES.md` (C07's row, DERIVED item 1, the Part 9 paragraph) | "C3-16's question also concerns a market-wide median, which holds such effects, Feng et al.'s three mean cross-sectional rank ICs" says a market-wide median holds Feng et al.'s three effects. | V15-1a to V15-1g | APPLIED: "C3-16's question also concerns a market-wide median holding such an effect, Feng et al.'s three mean cross-sectional rank ICs being market-wide (ruling S4 of 2026-12-12T04:26:35Z, post hoc: PR-0.5)", and like words in each echo; PR-2.2 counts one effect per source per (h, k), so no market-wide median holds more than one of them |
| V15-2 | MINOR | the log row's draft, "Read before it": the counts four ways | "PES_h,k determinable in 24 of 24 cells as part 5 delivered the catalog, 20 as its result review edited it, 24 with the rulings at part 5's scope and 24 with like entries in every part, every one at class 2" puts "every one at class 2" after all four counts; read across them it is false for way (ii), whose 20 determinable cells are 19 at class 2 and 1 at class 3. | V15-2 | APPLIED: "PES_h,k determinable in 24 of 24 cells with like entries in every part, every one at class 2 (24 as part 5 delivered the catalog, 20 as its result review edited it, 24 with the rulings at part 5's scope)" |
| V15-3 | NIT | the log row's draft, its Part 9 clause | "C3-16's question (which value a median takes for an effect whose mapped R2 is ...)" drops "own-ticker" from the question v1.2's carry item asks, so the paraphrase widens C3-16 before the row says it "also concerns a market-wide median". | V15-3 | APPLIED: "which value an own-ticker median takes for", the carry item's own words |
| V15-4 | NIT | `tmp/reeval/s9/edit_scripts.py`, its docstring (archived as `landing/edit_scripts.py`) | "while v1.5 changes PR-2.2 only, besides its header": v1.5 also adds a sentence to Part 9 (C07). | V15-4 | APPLIED: "while v1.5 changes PR-2.2 and adds one sentence to Part 9, besides its header)"; the editor's behavior is unchanged (no header it writes names Part 9 or PR-2.2) |
| V15-5 | NIT | the plan's change list, P05 (Part 14.10, its second sentence) | "asked after line L1's catalog had been re-edited to the rulings of 2026-12-11T22:32:51Z and checked by one lane (landed by juniper-ml#2949)" reads as if the re-edit had landed before the rulings were asked; they were asked at 04:21:13Z and answered at 04:26:35Z, and juniper-ml#2949 merged at 04:37:34Z. | V15-5 | APPLIED: "(landed afterwards by juniper-ml#2949)", rewrapped |

## 4. The landing (2026-12-13)

- **The pre-registration.** v1.4 frozen as `validation/frozen/prereg_v1_4.md` (equal to main's `03cfac65...`), the
  DRAFT the lane read as `validation/frozen/prereg_v1_5_draft.md`, v1.5 written to `preregistration_phase1.md`, and its
  sha256 to `preregistration_phase1.sha256` (`tmp/reeval/s9/install_v15.py`, archived as
  `prereg-v1_5-review/landing/install_v15.py`); the install marker, `tmp/reeval/s9c/V15_INSTALLED.txt`, records the
  install, the scripts' move and their checks at 2026-12-13T12:37:03Z. v1.5 is the DRAFT with V15-1a and nothing else:
  re-applied for this record, the fix gives v1.5's bytes, undoing it gives the DRAFT back, and none of the other ten
  fixes' old texts is in the DRAFT. Against v1.4 it removes 6 lines and adds 15, in the header's lines 6, 7 and 13,
  PR-2.2's lines 428 to 430 (now 428 to 435) and Part 9 (4 lines after the v1.2 paragraph); none is in PR-0.7.
- **The log.** One row, `2026-12-13 (push)`: the lane's patched draft with its six fill-ins (the date, v1.5's sha256,
  the script count, this record's path, the review's directory, three times, and the sentence on line L5's
  pre-registration, drafted under v1.4 before the push, on its questions' check and on the Overtoad's answers to them before the push) and no other change
  (`landing/log_row.py`; the row as appended, `landing/log_row_final.txt`). The log is main's 36 lines and that row. The
  last fill-in held, in v1.4's row, the sentence on line L1's catalog re-edit; no re-edit follows v1.5 (the docstring of
  `landing/log_row.py`).
- **The scripts.** The 14 scripts that held v1.4's sha256 (re-grepped at landing; for this record, 14 files under
  `util/` and `tests/` hold v1.5's sha256 and none holds v1.4's) hold v1.5's (`landing/edit_scripts.py`, lane V15's
  patched copy of `tmp/reeval/s9/edit_scripts.py`, whose only change is V15-4's docstring): 14 sha256 constants and 11
  version constants; 12 header and comment lines that name the version, the two that list the plan departures keeping
  PR-0.7 (22) as their last; and two refusal texts that named v1.4, which name v1.5. Each script's own check accepts
  v1.5 and refuses the frozen v1.4, but `2026-12-04_lmu_reeval_l3_v4_output_checks.py`, which records the
  pre-registration without enforcing it, records the mismatch (`landing/prove_checks.json`, written by
  `landing/prove_checks.py`: 14 of 14). The outputs they wrote before keep the sha256 they recorded, as computed
  (PR-8.1).

  | script (`util/ad-hoc/`) | sha256 with v1.4's constants (main) | sha256 with v1.5's (this pull request) |
  | --- | --- | --- |
  | `2026-12-03_lmu_reeval_l0_checks.py` | `8d9198e1360fcf930f76cffba81e9c027579bfd05ca0373b667d5c067f842f32` | `4ff1f1a42588c595fd066809b7ac0e2768ff95351e96c7f23f2554ba8e97c55d` |
  | `2026-12-03_lmu_reeval_l0_n8_recompute.py` | `ea3b590e8edc7d894a21c0cce8009193e31bac9643b60e460dd210e48c808c59` | `90dcb4e116837e52e00a7ca2c1067bf0644443e3fb132995feb5cc7931615003` |
  | `2026-12-03_lmu_reeval_l0p_annotations.py` | `c19672a083eb3a3d9642ad98b277d10e0200a5959ef0885d2a48dc04c7ad5317` | `3b341b3110de63cdc328472b409d1a69086a1b1ad7ecffdc6935f5169e426158` |
  | `2026-12-03_lmu_reeval_l0p_ledger.py` | `c43c129be3714cb97f966e30522be2e59901f9271d9c4fad14eee22259727f36` | `e83d848ac3548a5257673c1e320ef2e7bd769e336db5ec3ef5fb716b1be5866a` |
  | `2026-12-03_lmu_reeval_l1_common.py` | `226b40092e4217c7d84f6a5417d05d6cb76d3cb7180bfe4f385cbd2af0cd0515` | `3b4c8b4cadc3287fc73e74983bce6d35a5c4beaa0b16bec43aaf243a68cb3184` |
  | `2026-12-03_lmu_reeval_l3_topology_viz.py` | `3313d42829297a837b6172acf7efeac4010fe38592e87e1e03c785bb57aaa55c` | `8fc28cfcc8abe6d7a6705aad2b434e7b0ef00232be1b0a198f21208a5e759711` |
  | `2026-12-03_lmu_reeval_ld_common.py` | `33e716209f8a8b2ae4af172fc1b240fb4a225b0bd229ca3e6af572bc1eabda32` | `38072f9d88cf6507752560be883fe13dae4643d9aa3eeba954833b3627a37343` |
  | `2026-12-04_lmu_reeval_l2_claims.py` | `3a82c991eebebd4bae067799a360449d8e3170ca1dca2bbe57106fe2ea8b2cf0` | `b69c6c87adce91bb7e7daca09f8318a0c71860ed768fbce1e61e53830a729b68` |
  | `2026-12-04_lmu_reeval_l2_common.py` | `d6d0f3c759cd916c7470615aace3ec82b71b995d4ab93c500967a6db7f179ea5` | `ea92647d969063aff1e17b8d3f2f7326d7ef386cd4089ccdaaacd5d0f2800018` |
  | `2026-12-04_lmu_reeval_l2_ocr.py` | `7e9f6604d531950c6dc67be519465e1560108abf4b9fd20fd2516c619232d296` | `a1492e4428fbd7b6f2d99db59c26768b715d7272cdaba97681afe156baffeb0b` |
  | `2026-12-04_lmu_reeval_l2_repro_check.py` | `3126d351cfb3207da88f28f0d203cfb1ea92a261f5317e8aa08c25d11fe20b0d` | `38440795dda12e0b51014146c4fe427965ff95ee08009503831f4d044f478c26` |
  | `2026-12-04_lmu_reeval_l3_v4_output_checks.py` | `6f012f3691b487def6fb307349637565580a1f23fd67fea2edecc21f2a939e85` | `95528db7aea0dc2ad5ffa6ee66f6ed662fac676491904e74b1acc4975611c5be` |
  | `2026-12-04_lmu_reeval_l4_envs.py` | `f45b19b3eda8e0aa8aeb5c5b787b503aeec7a88a2b023ee1b7c86f8cea87a5d1` | `ddf504f5c98411cb9abecdb1044cc313fc86cabb4196ed4e96caafad3b459576` |
  | `2026-12-07_lmu_reeval_l4_compare_common.py` | `22c976dfc63b559c6ff9b9c4181af1d51095c6b3622730a4861fe6a7b02e4c39` | `a1626046dba6a26114bca078577707aaa945ab584a93a767aaa089657a033919` |

- **The dated line-L1 scripts and line L1's build** hold no sha256: ten of the twelve dated scripts of parts 4 and 5 and
  of the catalog re-edit call `util/ad-hoc/2026-12-03_lmu_reeval_l1_common.py`'s `check_prereg`, part 4's library,
  `util/ad-hoc/2026-12-10_lmu_reeval_l1_part4_common.py`, is imported only by scripts that do, and part 5's snapshot
  builder runs the build in process, which does. Their 16 lines that name v1.4 (10 and 2 in the re-edit's two scripts,
  4 in the build) stay true as written (`drafter/script_constants.txt`, part B: all HISTORICAL). Among them, the build's
  lines 128 and 1842 show that the label and the docstring v1.4's record left to the re-edit
  (`validation/prereg_v1_4_record.md`, section 6) now word PR-5.6 as v1.4 words it (ruling A1 of 2026-12-11T22:32:51Z),
  which v1.5 leaves unchanged. The JSON and CSV outputs that record v1.4 (6 under `l1/`, 1 under `l4/`:
  `drafter/version_mentions.txt`) keep it, as computed (PR-8.1), but for line L4's record, re-recorded below.
- **The plan.** v0.11 (`landing/apply_plan_v0_11.py`, from `lane-V15/patched_plan_v0_11.md`; fill-ins, all in P05: the
  date, v1.5's sha256, this record's path): P01 to P05 and nothing else (re-derived for this record from main's v0.10:
  equal byte for byte). P01 to P04 bring the status line up to date: v0.11; v1.5 recorded in Part 14.10; line L1's
  catalog re-edit on main (juniper-ml#2949), confirmed as applied at 2026-12-12T04:26:35Z, with the L1 note v0.14; and
  the re-edit no longer under "Not yet run", where v0.10's status line still listed it
  (`validation/prereg_v1_4_record.md`, section 4). P05 adds Part 14.10.
- **The pins and the collateral.** The L2 note,
  `notes/JUNIPER_2026-12-04_JUNIPER-RECURRENCE_LMU-EQUITIES-BEST-PRACTICES-GAP-ANALYSIS.md`, becomes v0.7 (sha256
  `5d85b127...`): its status line, the header's note of where v1.5 replaces v1.4 and where v1.4 is frozen, Part D4.8's
  pointer to the pre-registration's Part 9, now "as v1.1, v1.2 and v1.5 amend it" (C07's consequence, the editor's
  `--part9-amended`), Part D4.10's four script sha256 and its sentence on why they moved, and a dated entry, "v0.7
  (2026-12-13)" (`landing/note_pin_edits.py`, run with the landing's date). The L3 note,
  `notes/JUNIPER_2026-12-03_JUNIPER-RECURRENCE_LMU-TOPOLOGY-VISUALIZATION-SURVEY.md` (sha256 `23ea162f...`), lines 8 and
  9: the topology script's new sha256 and the versions its `figures` subcommand checks (the same editor). The L1 note,
  `notes/JUNIPER_2026-12-03_JUNIPER-RECURRENCE_LMU-AND-EQUITIES-FORECASTING-LITERATURE-REVIEW.md`, becomes v0.14
  (sha256 `59d03b75...`): its status line, which now says the re-edit was confirmed as applied by the rulings of
  2026-12-12T04:26:35Z and that v1.5 carries the texts of S2, S3 and S4 of that time; the five statements those rulings
  made stale (the status line's sentence on the open list, Part 5's and Part 6's re-edit paragraphs, Part 9's item 2
  and the re-edit's entry in the Validation record), each now saying the Overtoad confirmed them as applied, the
  candidate texts archived as `validation/prereg-v1_5-rulings/RULINGS_NEEDED.txt`; the header's sentences on which
  version line L1's shared module holds and on where v1.5 replaces v1.4; Part 9's item 1 (v1.5, with C3-16's
  widening); and a "Landing edits, 2026-12-13 (session 9)" subsection (`landing/version_mentions_apply.py`, on lane
  V15's patched census; `landing/l1_note_landing_entry.py`). The L4 note,
  `notes/JUNIPER_2026-12-07_JUNIPER-RECURRENCE_LMU-KNOWN-GOOD-IMPLEMENTATION-COMPARISON.md` (sha256 `06e9d17a...`): its
  binding-rules block and its Scripts paragraph (`landing/version_mentions_apply.py`). The evidence README,
  `reports/2026-12-03_lmu-skill-reevaluation/README.md` (sha256 `04488ab8...`): six census edits (its intro, the
  pre-registration's and the sidecar's rows, the rulings' row, now "v1.5 carries", its `l4/` line on the re-recording
  and its `l2/` line on the scripts' constants) and four rows (this record, the frozen v1.4 and DRAFT, the review's
  directory) (`landing/readme_edits.py`). The LD and L0 notes are untouched.
- **The helpers.** The third run corrected six of the first run's content helpers before using them, each correction
  stated in the copy's docstring and in the arc's running log (`tmp/reeval/RUNNING_LOG.md`, 2026-12-13T11:18:11Z and
  11:19:42Z): `note_pin_edits.py`
  takes the landing's date as an argument (the first run's copy, kept as `tmp/reeval/s9c/note_pin_edits_run1.py`, wrote
  2026-12-12); `readme_edits.py` places v1.4's frozen row after v1.3's, not v1.2's, and reads the census's stale
  section; `log_row.py` writes under `tmp/reeval/s9c/` (the first copy would have overwritten session 8's
  `tmp/reeval/s8/log_row_final.txt`) and takes its last fill-in as optional; `l1_note_landing_entry.py` takes the
  entry's words from the census (the first copy held session 8's entry); `version_mentions_apply.py`'s docstring says
  the stale section is applied (lane V15's O1); and `apply_plan_v0_11.py` can read the drafter's change list where the
  review patches none of it. `tmp/reeval/s9c/archive_review.py` replaces the first run's archiver (lane V15's O2). The
  copy of `readme_edits.py` that ran (sha256 `d7c8984c...`) is not the one lane V15 read (`c0d8e9f4...`, not kept):
  after the review, the frozen DRAFT row's words were made singular for a single fix, "the review's one fix to it gives
  v1.5" (`tmp/reeval/RUNNING_LOG.md` at 2026-12-13T12:38:25Z). The archive's `landing/` holds the copies that ran:
  `tmp/reeval/s9/`'s `shift_version.py`, `install_v15.py` and `prove_checks.py`, the rest from `tmp/reeval/s9c/`.
- **Line L4's record.** `l4/environments.json` re-recorded under v1.5 at 12:37:56Z, after the plan's v0.11 and the
  scripts' move, with the interpreter flags and environment of the earlier re-recordings (`-I -B` and
  `PYTHONDONTWRITEBYTECODE=1`, which the record holds unchanged): 7 leaves changed, the pre-registration's sha256 and
  version (the sha256 also in the in-process pin record), the script's sha256 (`ddf504f5...`), the plan's
  (`fe7ab9bf...`) and two times; the disk count did not; the freeze files are byte-identical (`l4/SHA256SUMS` changes in
  `environments.json`'s line only); `--verify` passed (`tmp/reeval/RUNNING_LOG.md` at 2026-12-13T12:38:25Z). The record
  as it was before stays in the arc's scratch as `tmp/reeval/s9c/l4_environments_before.json` (equal to main's).
- **Line L5's pre-registration** (lane L5D, launched at about 2026-12-12T15:35Z; its third run's draft v0.1 written on
  2026-12-13) was drafted under v1.4 beside this landing, and its questions for the Overtoad were checked by lane L5Q;
  neither edits a file of this pull request, and the draft computes no SESOI or PES value (`tmp/reeval/RUNNING_LOG.md`
  at 2026-12-12T15:35:45Z). The log's v1.5 row says so in its last fill-in. This record reads only their reports' counts
  (section 6).
- **What the pull request carries.** 25 changed files (the plan and the L1 to L4 notes; the evidence README; the
  pre-registration, its sidecar and its log; line L4's `environments.json` and `SHA256SUMS`; the 14 scripts) and new
  files: the frozen v1.4 and DRAFT, this record and the archive `validation/prereg-v1_5-review/`
  (`tmp/reeval/s9c/archive_review.py`; `drafter/` 13 files, `lane-V15/` 19 and `landing/` 13 when this record was
  written, each a byte copy of its scratch file, checked for this record; the pre-push check's files go in
  `prepush/`). `tmp/reeval/s9/pr_files.py` writes the explicit list after this record: 73 paths when this record was
  written (the 5 notes, 9 files under the evidence directory, this record among them, the 14 scripts and the archive's
  45), before `prepush/`.

## 5. The pre-push check (one lane, the whole pull request)

One lane, P9, on 2026-12-13 from 20:32Z to 20:58Z, on a frozen copy of the pull request (73 files: 25 changed, 48 new;
equal to the live files, and to the base, main at `8c014ec7`, whose four commits since `1740b5c1` touch none of these
paths), against item 1 of session 8's handoff and the sources above: 9 findings, 0 BLOCKER, 1 MAJOR, 4 MINOR and 4 NIT;
verdict push-with-fixes. Its files are in `prereg-v1_5-review/prepush/` (`findings.txt`, `fixes.json`, `LOG.md`,
`AGENT_REPORT.txt`). It re-derived v1.5 from the DRAFT and lane V15's fix, the plan's v0.11 from v0.10 and the patched
change list, every recorded sha256, line L4's record (the seven permitted values changed) and the 23 census edits;
replayed the log row; re-ran the scripts' checks (14 of 14); and read line L1's catalog's counts only, never a value.

- **The MAJOR.** P9-1: the log row's "Read before it" and this record's section 6 described line L5's questions as
  still to be asked, and listed four of them as open, while the Overtoad was answering them. Fixed (P9-1a to P9-1h);
  the orchestrator extended P9-1a, P9-1b and P9-1e to all 22 answers, which the Overtoad gave before the push, in six
  dialogs answered from 2026-12-13T12:54:27Z to 21:01:34Z (`tmp/reeval/RUNNING_LOG.md` at 21:02:16Z), as P9-1 asks.
- **The MINORs.** P9-2: the L1 note's Part 5 paragraph and Part 9's item 2 said "confirmed as applied" beside readings
  that the answers not chosen would have applied (an index's realized variance as its own past; a pooled statistic
  not market-wide), the opposite of S3 and S4 of 2026-12-12T04:26:35Z: each reading now names the answer chosen.
  P9-3: v1.5's header says its full sha256 is in the arc's running log, which held only its prefix: the line of
  2026-12-13T21:03:01Z records it. P9-4: the L1 note cited lane K8's K8-4 without its file: it now names
  `validation/l1-reedit-s8/lane-K8/findings.txt` (and moves a clause that sat after the wrong source, P9-6). P9-7: the
  date 2026-12-13 marks the landing in about ten places, true because the pull request was pushed on that day.
- **The NITs.** P9-5: the README now indexes `validation/l1-reedit-s8/`, missing since juniper-ml#2949. P9-6 is inside
  P9-4's fix. P9-8: the L1 note's "v1.4 (binds)" labels are true as written; no fix. P9-9: the archived
  `readme_edits.py`'s docstring names `tmp/reeval/s9/`'s copy of the census parser while its code loads
  `tmp/reeval/s8/`'s, which is byte-identical; left as it is.
- All 12 fixes were applied with the arc's applier, `--strict`, each on its target
  (`prereg-v1_5-review/landing/apply_prepush_fixes.py`; the fixes as applied in
  `prereg-v1_5-review/landing/prepush_fixes_applied.json`).

## 6. Left open, for L5's pre-registration or a later ruling

Of v1.4's record's section 6 (`validation/prereg_v1_4_record.md`), line L1's catalog re-edit is done (juniper-ml#2949,
merged 2026-12-12T04:37:34Z, with the L1 note v0.13), and the rulings of 2026-12-12T04:26:35Z confirmed it as applied.
What that section left to the re-edit is done as well: the build's label and docstring (section 4) and the L1 note's
statements on part 5's review readings, which v1.5's census finds already marked as ruled at 2026-12-11T22:32:51Z
(`drafter/version_mentions.txt`, its list of statements kept); the part-5 review editor's two lines that call F5-2's
reading open stay that review's record (`drafter/script_constants.txt`, part B). Still open:

- **Line L5's pre-registration.** Draft v0.1, by lane L5D under v1.4 (`tmp/reeval/l5/prereg_draft/`: 13 Parts, 106
  rules, L5-0.1 to L5-12.4). Its questions for the Overtoad, Q1 to Q22 as drafted, were checked by lane L5Q before they
  were asked (`tmp/reeval/l5/questions_check/`: 25 findings, 0 BLOCKER, 8 MAJOR, 13 MINOR and 4 NIT; Q10 dropped and a
  new Q23 added, so 22 again, in `patched_QUESTIONS_FOR_THE_OVERTOAD.txt`, sha256 `46018c63...`; 24 fixes to the draft,
  `draft_fixes.json`, held for its v0.2 and applied to nothing). The questions were asked after L5Q's fixes, from 2026-12-13T12:39:36Z, while this
  pull request's checks ran (`tmp/reeval/RUNNING_LOG.md` at 2026-12-13T11:55:29Z), and before any SESOI or PES value was
  computed; the Overtoad answered all 22 (L5D-Q1 to Q9 and Q11 to Q23) before this pull request was pushed (the
  same log at 2026-12-13T21:02:16Z: six dialogs answered from 12:54:27Z to 21:01:34Z), rulings for line L5's
  pre-registration that change no text of v1.5; a values lane follows the rulings, then the draft's review round on a v0.2 that carries the values and the
  rulings (the same log at 2026-12-12T15:40:23Z), which reads v1.5. Lane D5 and lane V15 asked that the question on
  C3-16 (Q9) cover the market-wide median; lane L5Q widened it so (its L5Q-7: Feng et al.'s three effects, placed by
  ruling S4 of 2026-12-12T04:26:35Z and the catalog, whatever C07's words).
- **Carried in Part 9 for L5's pre-registration**, neither a ruling: which value an own-ticker median takes for a
  cross-sectionally demeaned R2 (line L1's C3-16), a question v1.5's C07 also asks of a market-wide median holding such
  an effect (Feng et al.'s three mean cross-sectional rank ICs being market-wide by ruling S4 of
  2026-12-12T04:26:35Z), which the Overtoad answered for line L5's pre-registration before this push (L5D-Q9,
  "Multiplied (Recommended)": an own-ticker or market-wide median takes the value multiplied by the target's
  idiosyncratic share, the value as mapped reported beside; `tmp/reeval/RUNNING_LOG.md` at 2026-12-13T20:29:32Z);
  and T1.1's read at each delay's sample center (line L4).
- **The coverage limit's reporter**, as v1.3's and v1.4's records left it (`validation/prereg_v1_4_record.md`, section
  6): v1.5's PR-5.6 keeps v1.4's words, and no ruling of 2026-12-12T04:26:35Z names who carries the limit into the
  verdicts. Line L1's part 5 reported it (`l1/prisma.json`, `stopping_rule.coverage_limit_part5`: 2,599 records coded at
  title level without being read, 48 kept records retrieved and not assessed, and 847 reports not retrieved), and
  session 7's handoff gives carrying it into the verdicts to L5's pre-registration (its item 2, in
  `prompts/thread-handoff_automated-prompts/`:
  `HANDOFF_2026-12-11_lmu-reeval-s7-prereg-v1-3-and-l1p5-landed-rulings-logged-prereg-v1-4-and-catalog-reedit-next.md`),
  whose draft has a decision rule for it in its Part 9 (lane L5D's report,
  `tmp/reeval/l5/prereg_draft/AGENT_REPORT.txt`).
- **A chosen subset of non-US developed-market large-capitalization stocks.** v1.5's class 1, like v1.3's
  (`validation/prereg_v1_4_record.md`, section 6), also names developed-market large-capitalization stocks; ruling R4 of
  2026-12-11T22:32:51Z places a chosen subset of US large caps in class 2, and no ruling addresses a chosen subset of
  the others, those of 2026-12-12T04:26:35Z included (their S9 concerns Fons et al.'s and Martin and Wagner's universes:
  `validation/prereg-v1_5-rulings/RULINGS_NEEDED.txt`).
- **Open in v1.1's and v1.2's records** (`validation/prereg_v1_1_record.md` and
  `validation/prereg_v1_2_record.md`, section 6 of each), none of them among the items ruled at 2026-12-12T04:26:35Z:
  whether "evaluated" (P1) means an interval or a test; whether "measured size" is line L2's synthetic figure or L5's
  own; PR-3.1's bootstrap, oversized at the forecast level too (these three were lane L5D's questions Q6, Q7 and Q8,
  as lane L5Q revised them, which the Overtoad answered before this push for line L5's pre-registration to carry:
  `tmp/reeval/RUNNING_LOG.md` at 2026-12-13T13:25:06Z); and p3-d's and p3-h's own answers, for the counts reported beside the stopping rule.
- **The drafter's ambiguities that the review did not take up** (`drafter/CHANGES.md`, its items 1, 2, 6 and 7), each
  about a ruling of 2026-12-12T04:26:35Z and each left with no text: S3 names an index only (a fund's or a portfolio's
  own past, and a stock's own realized variance used as a risk predictor, are outside its words; line L1's catalog as
  re-edited reads a fund's and a portfolio's own past as S3 reads an index's, a reading the Overtoad confirmed as
  applied);
  S2 names a median, not a combination (a forecast combination over a source's specifications is itself a
  specification, which v1.4's "a specification enters every kind its predictors belong to" already gives every kind
  any of them belongs to); S4's "index funds" (a pool that mixes stocks with funds tracking no index, or with
  portfolios that are neither, is `RULINGS_NEEDED.txt`'s limit L9, needed for no count); and `l1/protocol_part5.md`'s
  P5-1, whose class-0 coding is narrower than the sentence of ruling R4 of 2026-12-11T22:32:51Z that S9 confirms and
  which yields to the pre-registration by its own line 18 (the drafter: the L1 note might say so where it cites P5-1).
  PR-2.3's "(kind k cross-sectional)" keeps v1.4's words, C07 putting on the page the reading the catalog applies
  (section 2).
- **The limits L1 to L9** of `validation/prereg-v1_5-rulings/RULINGS_NEEDED.txt` stay limits, needed for no count, as
  the census states them and lane V15 found (`drafter/version_mentions.txt`; `lane-V15/findings.txt`).
- **For a later landing: three stale statements of older events**, none made stale by the rulings of
  2026-12-12T04:26:35Z and none changed by this landing. Two were named by lane D5 (`drafter/version_mentions.txt`, its
  list of statements kept): the L1 note's line 657 on main (664 in v0.14), part 4's four readings "listed for the
  Overtoad in `tmp/reeval/l1/proposed_prereg_note.txt`", ruled at 2026-12-10T22:53:54Z (the rulings S1 to S10 of that
  time); and `l0/checks_summary.md`'s line 6, "awaiting the L0 result review", stale since L0's landing
  (juniper-ml#2778). The third, the plan's header line 13, "Adjacent arc (running concurrently)", lane V15 found stale
  for another reason and out of its scope (`lane-V15/LOG.md`, step 5); the adjacent arc it describes has closed
  (juniper-ml#2942 and #2950: `tmp/reeval/briefs/COMMON_RULES_S9.md`).
