#!/usr/bin/env python3
"""Build the Phase-1 pre-registration's v1.3 DRAFT from v1.2 by exact, listed replacements, and the plan's v0.9 changes.

Project: juniper-ml
Sub-Project: LMU skill-study reevaluation arc -- Phase-1 pre-registration v1.3 (draft), lane D3
Application: scratch builder for the v1.3 drafter (tmp/reeval/v1_3/; not a util/ script)
Author: Paul Calnon
Version: 0.1.0
License: MIT License
Created: 2026-12-11
Status: DRAFT scratch, written under the brief tmp/reeval/briefs/PREREG_V1_3_DRAFT.md
Retire when: RETAINED (the change list is the record of what v1.3 moves)
Related: tmp/reeval/v1_3/frozen/ (v1.2 0058f770..., its log 25dd7f5a..., RULINGS_NEEDED.txt db50143d...,
         proposed_prereg_note_part4.txt 38b85429..., plan v0.8 ff7c4174...), tmp/reeval/v1_2/build_draft.py (the model),
         tmp/reeval/v1_3/script_constants.py (script_edits.json), tmp/reeval/v1_3/version_mentions.py

Every change is (id, section, old, new, ruling, post hoc, notes). Each `old` must occur exactly once in the text it is
applied to; changes apply in order. The builder then undoes every change in reverse order and requires the result to
equal v1.2 byte for byte, which proves that no byte outside the listed spans moved (v1.2's British spellings outside
them included). It also checks, from the frozen RULINGS_NEEDED.txt, proposed_prereg_note_part4.txt and log themselves,
that each ruling's text appears in the draft word for word up to the adaptations CHANGES.md records, attributed and
absent from v1.2 (fidelity self-check), and that no number of any changed span moves (numbers check). The plan's changes
are applied to the frozen plan v0.8 the same way.

Outputs (this directory): preregistration_phase1_v1_3_DRAFT.md, v1_2_to_v1_3_DRAFT.diff, CHANGES.md, plan_v0_9.md,
plan_v0_9_APPLIED.md (the plan with the changes applied, fill-ins unfilled), log_row.txt, new_text.txt (every new or
changed line, for the spelling check), build_report.json.

    PYTHONDONTWRITEBYTECODE=1 /opt/miniforge3/envs/JuniperCascor1/bin/python -B tmp/reeval/v1_3/build_draft.py
"""

from __future__ import annotations

import collections
import difflib
import hashlib
import json
import re
import sys
import textwrap
import time
from pathlib import Path

HERE = Path(__file__).resolve().parent
FROZEN = HERE / "frozen"
V12 = FROZEN / "prereg_v1_2.md"
V12_SHA256 = "0058f7707d827d9c2897017e100d0f00a71f18707eb19877bc15fc1926800fb7"
V11_SHA256 = "705b5d9e6f39e8851c62e477bc611dd331ff22108c1301ffb6090b83b13bcf2d"
V10_SHA256 = "8f1612320afbaa089b0b53ef1fe1ab3e5683ddc86a1236b2d9f50483c57e44ba"
RULINGS = FROZEN / "RULINGS_NEEDED.txt"
RULINGS_SHA256 = "db50143d09a4a875ee00379e6d297755fda209a9dafe1708856532585d7050fb"
P4NOTE = FROZEN / "proposed_prereg_note_part4.txt"
P4NOTE_SHA256 = "38b85429dddbb080963b8916f3c924624ced8c8665c1b1a5b312855f62ef21d8"
LOG = FROZEN / "preregistration_phase1_log.md"
LOG_SHA256 = "25dd7f5ab1b43fe360bc0a3bfed5c1bef8c84bbf4eae468e3987f60bcc0ef853"
PLAN = FROZEN / "plan_v0_8.md"
PLAN_SHA256 = "ff7c41743253941959476507f27be2aec1dcc202aafc9bd65edc777aefcdfc33"
SCRIPT_EDITS = HERE / "script_edits.json"
MENTIONS = HERE / "version_mentions.json"

OUT = HERE / "preregistration_phase1_v1_3_DRAFT.md"
DIFF = HERE / "v1_2_to_v1_3_DRAFT.diff"
CHANGES_MD = HERE / "CHANGES.md"
PLAN_MD = HERE / "plan_v0_9.md"
PLAN_APPLIED = HERE / "plan_v0_9_APPLIED.md"
LOG_ROW = HERE / "log_row.txt"
NEW_TEXT = HERE / "new_text.txt"
REPORT = HERE / "build_report.json"

T = "2026-12-10T22:53:54Z"
T_SCOPE = "2026-12-08T04:30:09Z"
NBSP = " "
NOTE_L1 = "notes/JUNIPER_2026-12-03_JUNIPER-RECURRENCE_LMU-AND-EQUITIES-FORECASTING-LITERATURE-REVIEW.md"
REEVAL = "reports/2026-12-03_lmu-skill-reevaluation"
RULINGS_REL = REEVAL + "/validation/prereg-v1_3-rulings/RULINGS_NEEDED.txt"
P4NOTE_REL = REEVAL + "/validation/prereg-v1_3-rulings/proposed_prereg_note_part4.txt"
LOG_REL = REEVAL + "/preregistration_phase1_log.md"
PLAN_REL = "notes/JUNIPER_2026-12-03_JUNIPER-RECURRENCE_LMU-SKILL-STUDY-REEVALUATION-PLAN.md"
PH = "post hoc: PR-0.5"


def att(label: str) -> str:
    """The attribution every carried ruling text ends with, as v1.2's "(ruling R4 of ..., post hoc: PR-0.5)"."""
    return f"(ruling {label} of {T}, {PH})"


PROTECT = re.compile(r"rulings? [QS]\d+(?: and [QS]\d+)? of 2026-12-10T22:53:54Z, post hoc: PR-0\.5")


def wrap(text: str, first: str = "    ", rest: str = "    ", width: int = 118) -> str:
    """Wrap one paragraph as v1.2 wraps (about 118 columns), never inside a ruling's attribution."""
    protected = PROTECT.sub(lambda m: m.group(0).replace(" ", NBSP), text)
    lines = textwrap.wrap(protected, width=width, initial_indent=first, subsequent_indent=rest, break_long_words=False, break_on_hyphens=False)
    return "\n".join(lines).replace(NBSP, " ")


# ---------------------------------------------------------------------------------------------------------------------
# The carried words. Q1 to Q6, S2, S9 (C4-5) and S10: the candidate-A "Text:" of the frozen RULINGS_NEEDED.txt; S1, S3,
# S4, S5, S6, S8 and S9 (P4-5 (g)): the candidate texts of the frozen proposed_prereg_note_part4.txt; the next step: the
# log row's own words. check_fidelity() derives each from the files themselves and requires it in the draft.
# ---------------------------------------------------------------------------------------------------------------------
Q1 = ("A statistic computed over a cross-section that mixes individual stocks with portfolios, funds or indexes takes the "
      "farthest class any of its members would take (class 2 within a factor 2, class 3 within a factor 4); class 0 or 1 "
      "holds only for a cross-section shown to be individual stocks of that class's universe")
Q2 = (", the constant being the one a no-skill model fitted to the training data forecasts (the training mean's sign; for "
      "a direction target, its majority class); a printed share of the evaluation rows in that class is its hit rate")
Q3 = ("A source's headline specification is its headline at every horizon it reports; the same standing compares a value "
      "with a value, an (O1) bound with a bound, and a headline with a headline, whatever their kind")
Q4 = ("For an odd number of specifications, or a statistic PR-2.3 maps to itself, the median's value is the same in either "
      "order; an even-count median of another statistic needs each specification's value")
Q5A = ("A revised (current-vintage) value of an input is not shown available at forecast time unless the source shows the "
       "vintage used; a filter, screen or normalization estimated over the sample is an estimate")
Q5_JOIN = "the input depends on"  # replaces the Text's "under (ii)": v1.2's R7 sentence does not number its conditions
Q5B = "except an affine rescaling that a regression with an intercept leaves without effect on its forecasts"
Q5 = Q5A + " " + Q5_JOIN + ", " + Q5B
Q6 = ("Class 1's \"all US stocks\" is the broad universe itself (all listed stocks, CRSP's universe, or a broad index's "
      "full membership over time); a chosen subset is individual stocks of any universe (class 2), and a subset chosen on "
      "later data is graded by S3 as well")
S1 = ("A rule fixed before the evaluation data, with no parameter estimated or chosen on them, evaluated on them, is an "
      "out-of-sample evaluation")
S2 = ("A horizon the source never states is not shown within a factor 4 of a grid horizon; the source is cataloged with "
      "its claims and does not bear on E5 or PES")
S3 = "a stock's, a portfolio's or an index's return, its direction, or its price at a future date"
S4 = "H in sessions, an intraday horizon divided by the market's regular session length"
S5 = "the round of the earliest round query that returned it"
S5_JOIN = "A record belongs to "  # P3-8's own words ("A record belongs to the round of the query that first found it")
S6 = "ound n + 1 snowballs from every source cataloged from round n's records"  # "R" capitalized in place
S6_DERIVED = ", a review or survey backward only"  # p4-d's own description; S6's question: "(a review backward only)"
S8 = "an equity return target shown by the source"
S9G = "an addition belongs to the round of the earliest round query that returned the record it was cataloged from"
S9C = ("A record kept at title level is assessed when a full-text decision resolves it as the same report as a cataloged "
       "source, with or without a file of its own")
S10 = ("A keyword-filtered forward set counts toward completeness within its filters only with the count of all its "
       "citers logged at the time of its query")
NEXT = ("one more budgeted part (about 4 hours: round 5's seeds and the kept records that can bear on E5 or PES first); "
        "then L5's pre-registration proceeds whatever the rule's state, with the coverage reported as a limit")
NEXT_AMENDS = "which amends the ruling of " + T_SCOPE + " that L5's pre-registration waits for the scoped snowballing"

DEP22 = (
    "(22) line L1 runs one more budgeted part after its part 4 (about 4 hours: round 5's seeds and the kept records that "
    "can bear on E5 or PES first), and L5's pre-registration then proceeds whatever the stopping rule's state, with the "
    "coverage reported as a limit (PR-5.6), where the plan's Part 6 has snowballing stop when that rule is met; post hoc "
    f"(the Overtoad's ruling of {T})."
)
BEARS_NEW = (
    "reports its own out-of-sample evaluation of forecasts of " + S8 + " (" + S3 + "; rulings S3 and S8 of " + T + ", "
    + PH + ") at a horizon within a factor 4 of a grid horizon (PR-2.2; " + S4 + ": " + att("S4")[1:-1] + "), whether "
    "or not PR-2.3"
)
NEXT_BULLET = (
    "Line L1's next step, after its part 4: " + NEXT + " (the Overtoad's ruling of " + T + ", " + NEXT_AMENDS + "; "
    + PH + "; PR-0.7 (22))."
)

ADAPT_PREFIX = "the locator prefix of the Text (where to place it, not words to carry) dropped"

# (id, section, old, new, ruling, post hoc, notes)
CHANGES: list[tuple[str, str, str, str, str, str, str]] = [
    (
        "C01", "Header: version line",
        "**Version**: v1.2 -- the Phase-1 pre-registration of record: v1.1 (v1.0, after review round 1 (three lanes) and a second look (two lanes), pushed 2026-12-03, amended by the Overtoad's rulings of 2026-12-04T01:35:00Z, 07:21:04Z and 2026-12-05T10:01:10Z and checked by a one-lane fidelity review, pushed 2026-12-07) amended by the Overtoad's rulings of 2026-12-08T04:30:09Z (R1 to R12, and PR-5.6's stopping rule scoped), verbatim in the log (Part 10), and checked by a one-lane fidelity review; it binds from its push (PR-0.3, PR-0.5).",
        "**Version**: v1.3 -- the Phase-1 pre-registration of record: v1.2 (v1.1 (v1.0, after review round 1 (three lanes) and a second look (two lanes), pushed 2026-12-03, amended by the Overtoad's rulings of 2026-12-04T01:35:00Z, 07:21:04Z and 2026-12-05T10:01:10Z and checked by a one-lane fidelity review, pushed 2026-12-07) amended by the Overtoad's rulings of 2026-12-08T04:30:09Z (R1 to R12, and PR-5.6's stopping rule scoped) and checked by a one-lane fidelity review, pushed 2026-12-10) amended by the Overtoad's rulings of " + T + " (items Q1 to Q6 and S1 to S10 of the candidate texts ruled on, and line L1's next step), verbatim in the log (Part 10), and checked by a one-lane fidelity review; it binds from its push (PR-0.3, PR-0.5).",
        "Brief item 5 (the version line); PR-0.5 (a change after the push is a new version)", "no (records the version)",
        "v1.2's own description is nested as v1.2 nested v1.1's (pushed 2026-12-10: the log's \"2026-12-10 (push)\" row; juniper-ml#2927). "
        "\"items ... of the candidate texts ruled on\" names the labels apart from the plan's Part 13 questions (C03). The rest of the line "
        "(PR-1.3 ratified; each post hoc change labeled where made) stays true and is unchanged.",
    ),
    (
        "C02", "Header: sha256 line",
        "in the plan's v0.8 and in the arc's running log (`tmp/reeval/RUNNING_LOG.md`). v1.0's sha256 was `" + V10_SHA256 + "`, and v1.1's `" + V11_SHA256 + "`.",
        "in the plan's v0.9 and in the arc's running log (`tmp/reeval/RUNNING_LOG.md`). v1.0's sha256 was `" + V10_SHA256 + "`, v1.1's `" + V11_SHA256 + "`, and v1.2's `" + V12_SHA256 + "`.",
        "Brief item 5 (v1.3's own sha256 cannot appear in its bytes: where it is recorded, with the plan's v0.9; v1.2's beside v1.1's and v1.0's)", "no",
        "\"recorded outside them as v1.0's was\", the sidecar and \"this version's row of the log\" kept: still true.",
    ),
    (
        "C03", "Header: owner rulings",
        "The rulings of 2026-12-04, 2026-12-05 and 2026-12-08 that this version carries are verbatim in the log, `preregistration_phase1_log.md` (Part 10), and the candidate texts ruled on at 2026-12-08T04:30:09Z, whose words it carries, in `" + REEVAL + "/validation/prereg-v1_2-rulings/RULINGS_NEEDED.txt`.",
        "The rulings of 2026-12-04, 2026-12-05, 2026-12-08 and 2026-12-10 that this version carries are verbatim in the log, `preregistration_phase1_log.md` (Part 10), and the candidate texts ruled on at 2026-12-08T04:30:09Z and " + T + ", whose words it carries, in `" + REEVAL + "/validation/prereg-v1_2-rulings/RULINGS_NEEDED.txt` and in `" + RULINGS_REL + "` (its items Q1 to Q6 and S1 to S10, labels distinct from the plan's Part 13 questions and from PR-5.2's grades S1 to S5), with part 4's texts for S1 to S10 beside it in `proposed_prereg_note_part4.txt`.",
        "Brief item 5 (the owner-rulings line, 2026-12-10 added); names where Q1 to Q6's and S1 to S10's words come from", "no",
        "DERIVED (for the fidelity review): the clause \"labels distinct from the plan's Part 13 questions and from PR-5.2's grades S1 to S5\". "
        "\"Q6\" names the use-case ruling throughout this file (PR-1.3's table) and S1 to S5 are PR-5.2's grades; every carried text below "
        "is attributed \"ruling Qn (or Sn) of " + T + "\", as v1.2 attributed \"ruling R2 of 2026-12-08T04:30:09Z\" beside the R2 statistic.",
    ),
    (
        "C04", "PR-0.7 (new departure (22))",
        "    \"when two rounds add no eligible source\"; post hoc (the Overtoad's ruling of 2026-12-08T04:30:09Z).\n",
        "    \"when two rounds add no eligible source\"; post hoc (the Overtoad's ruling of 2026-12-08T04:30:09Z);\n" + wrap(DEP22, "  - ", "    ") + "\n",
        "Line L1's next step (" + T + ", \"Bounded part 5, then L5\"): departs from the plan's Part 6 (brief item 4)", "yes (" + PH + ")",
        "DERIVED (no candidate text exists for this ruling): the departure in (21)'s style, its words the log row's (\"one more budgeted part (about 4 hours: "
        "round 5's seeds and the kept records that can bear on E5 or PES first); then L5's pre-registration proceeds whatever the rule's state, with the "
        "coverage reported as a limit\"); \"line L1 runs ... after its part 4\" from the row's title and its \"after part 4 reported PR-5.6 NOT MET\"; "
        "\"the stopping rule's\" names the row's \"the rule\". The plan's text is described, not quoted, so (22) holds against the plan of record (v0.5, "
        "\"Snowballing stops when two rounds add no eligible source\") and against v0.8's Part 6, aligned to (21) (V12-6: PR-0.7 quotes the plan before "
        "its alignment). (21)'s closing period becomes a semicolon. Every other ruling was checked against the plan (CHANGES.md, \"Departures\"): none departs.",
    ),
    (
        "C05", "PR-2.2, eligible effects (Q4, after R5)",
        "    PR-2.3 first, with its sign (ruling R5 of 2026-12-08T04:30:09Z, post hoc: PR-0.5).\n",
        "    PR-2.3 first, with its sign (ruling R5 of 2026-12-08T04:30:09Z, post hoc: PR-0.5).\n" + wrap(Q4 + " " + att("Q4") + ".") + "\n",
        "Q4 (" + T + ", \"Confirm all four\"): candidate A", "yes (" + PH + ")",
        "ADAPTATION: " + ADAPT_PREFIX + " (\"PR-2.2 (R5): \"); first letter capitalized; placed after R5's sentence, whose scope it states.",
    ),
    (
        "C06", "PR-2.2, eligible effects (Q3, after R4)",
        "    (ruling R4 of 2026-12-08T04:30:09Z, post hoc: PR-0.5).\n",
        "    (ruling R4 of 2026-12-08T04:30:09Z, post hoc: PR-0.5).\n" + wrap(Q3 + " " + att("Q3") + ".") + "\n",
        "Q3 (" + T + ", \"Confirm all four\"): candidate A (p4-f with F4-4)", "yes (" + PH + ")",
        "ADAPTATION: " + ADAPT_PREFIX + " (\"PR-2.2 (R4): \"); first letter capitalized; placed after R4's sentence, whose \"same standing\" it states. "
        "AMBIGUITY (for the fidelity review): \"whatever their kind\" means PR-2.3's population or fitted kind (the item: \"Kind separates nothing either way "
        "(every mapped value is of fitted kind)\"; p4-f), while PR-2.2 also says \"kind\" for the signal kind of \"(h, kind)\"; carried as ruled.",
    ),
    (
        "C07", "PR-2.2, setting distance (Q1)",
        "    within a factor 4 (beyond it an effect is catalogued, not used). Other asset classes never enter.\n",
        "    within a factor 4 (beyond it an effect is catalogued, not used). Other asset classes never enter.\n" + wrap(Q1 + " " + att("Q1") + ".") + "\n",
        "Q1 (" + T + ", \"Adopt both A\"): candidate A (F4-3, C4-3)", "yes (" + PH + ")",
        "ADAPTATION: " + ADAPT_PREFIX + " (\"PR-2.2: \"); first letter capitalized; placed after the class list it applies to. No conflict with the classes: "
        "funds and indexes are class 2 within a factor 2 and class 3 within a factor 4 by v1.2's own list, so the farthest member decides as the Text says.",
    ),
    (
        "C08", "PR-2.2, setting distance (Q6)",
        att("Q1") + ".\n",
        att("Q1") + ".\n" + wrap(Q6 + " " + att("Q6") + ".") + "\n",
        "Q6 (" + T + ", \"Confirm all four\"): candidate A (C4-3)", "yes (" + PH + ")",
        "ADAPTATION: " + ADAPT_PREFIX + " (\"PR-2.2: \"); first letter capitalized; the Text's inner quotation marks ('all US stocks', single because the "
        "whole Text is quoted in RULINGS_NEEDED.txt) become double, as this file quotes terms. AMBIGUITY (for the fidelity review): read alone, \"a chosen "
        "subset is individual stocks of any universe (class 2)\" would also cover a chosen subset shown to be US large-capitalization stocks, which v1.2's "
        "class 0 (or class 1's developed-market large-capitalization branch) places nearer; read in its place it concerns sets coded as class 1's "
        "\"all US stocks\", which is what the item asks (\"Is universe type 'all US stocks' (class 1) kept for the broad universe itself, never a chosen "
        "subset?\") and C4-3 proposed; not reconciled.",
    ),
    (
        "C09", "PR-2.3, a directional hit rate (Q2)",
        "    (then p - p0 + 1/2 is mapped, an approximation stated with the value); otherwise it is not mapped: on the study's\n",
        wrap("(then p - p0 + 1/2 is mapped, an approximation stated with the value)" + Q2 + " " + att("Q2") + "; otherwise it is not mapped: on the study's") + "\n",
        "Q2 (" + T + ", \"Adopt both A\"): candidate A (F4-1, C4-11)", "yes (" + PH + ")",
        "ADAPTATION: the Text's \"PR-2.3: ... or reports its constant forecast's hit rate p0 on the same rows\" elides v1.2's sentence up to those words, which "
        "stay; its new words (from \", the constant being\") follow v1.2's parenthesis \"(then p - p0 + 1/2 is mapped, an approximation stated with the value)\", "
        "which keeps completing the condition it belongs to; the Text's final period becomes the attribution, and v1.2's \"; otherwise it is not mapped\" "
        "continues the sentence. v1.2's words after the span are unchanged.",
    ),
    (
        "C10", "PR-5.1, eligibility (S1)",
        "  never for E5 or PES.\n- **PR-5.2 RQ9's screen.**",
        "  never for E5 or PES.\n" + wrap(S1 + " " + att("S1") + ".", "  ", "  ") + "\n- **PR-5.2 RQ9's screen.**",
        "S1 (" + T + ", \"Adopt all recommended\"): p4-i's candidate text (the item's \"Texts: proposed_prereg_note.txt, p4-i\")", "yes (" + PH + ")",
        "ADAPTATION: first letter capitalized; placed at the end of PR-5.1, whose \"Only sources with an out-of-sample evaluation bear on E5 or PES\" it reads "
        "(p4-i: \"PR-5.1 and P4-5 (a) 4\"), on its own line so that v1.2's lines stay byte-identical (the line holding that sentence also holds v1.2's "
        "British \"catalogued\", which a split would re-emit). The item's other text (its negation, candidate B) was not adopted.",
    ),
    (
        "C11", "PR-5.2, S2 (Q5, after R7)",
        "    one-period lag alone shows neither; not shown is UNCLEAR (ruling R7 of 2026-12-08T04:30:09Z, post hoc: PR-0.5).\n",
        "    one-period lag alone shows neither; not shown is UNCLEAR (ruling R7 of 2026-12-08T04:30:09Z, post hoc: PR-0.5).\n" + wrap(Q5 + " " + att("Q5") + ".") + "\n",
        "Q5 (" + T + ", \"Confirm all four\"): candidate A's Text (R7's clarification); the regrades themselves are applications of v1.2's words", "yes (" + PH + ")",
        "ADAPTATION: " + ADAPT_PREFIX + " (\"PR-5.2, S2 (R7): \"); first letter capitalized; the Text's \"is an estimate under (ii)\" becomes \"is an estimate "
        "the input depends on\": v1.2's R7 sentence does not number its two conditions (protocol_part4.md P4-4's R7 does: (i) the time stamp, (ii) any estimate "
        "the input depends on), and in PR-5.2 \"(i)\" already names ruling (i) of 2026-12-05T10:01:10Z, so \"(ii)\" would point nowhere or at a ruling; "
        "\"an estimate the input depends on\" names R7's second condition in v1.2's own words (\"any estimate it depends on\"). Nothing else in Q5 needs text "
        "(CHANGES.md, \"Q5's other parts\").",
    ),
    (
        "C12", "PR-5.6, bearing (S3, S4, S8)",
        "    reports its own out-of-sample evaluation of forecasts of an equity return target (a stock's, a portfolio's or an\n"
        "    index's return, or its direction) at a horizon within a factor 4 of a grid horizon (PR-2.2), whether or not PR-2.3\n",
        wrap(BEARS_NEW) + "\n",
        "S3 (p4-a), S4 (p4-b) and S8 (p4-h) (" + T + ", \"Adopt all recommended\"): their candidate texts", "yes (" + PH + ")",
        "ADAPTATION: S8's \"an equity return target shown by the source\" and S3's \"an equity return target (a stock's, a portfolio's or an index's return, "
        "its direction, or its price at a future date)\" both replace v1.2's \"an equity return target (a stock's, a portfolio's or an index's return, or its "
        "direction)\" and are merged into one phrase; one attribution (\"rulings S3 and S8\") inside S3's parenthesis; S4's \"H in sessions, an intraday "
        "horizon divided by the market's regular session length\" joins v1.2's \"(PR-2.2)\" after a semicolon, with its attribution after a colon. The two "
        "lines are rewrapped; v1.2's other words in them unchanged. AMBIGUITY: S3's Text says \"its price at a future date\"; p4-a's description also names "
        "\"a high or a low over a window\" (wang2024lmu); whether a window's high or low is \"its price at a future date\" is a reading for part 5's protocol. "
        "S4 is placed in PR-5.6 only (the item is \"for the stopping rule's accounting only\"); PR-2.2's classes take H in sessions (PR-1.2a) without "
        "stating the intraday conversion.",
    ),
    (
        "C13", "PR-5.6, bearing (S2)",
        "    statistics PR-2.3 does not map, so every addition is flagged under this definition before its round is counted;\n",
        "    statistics PR-2.3 does not map, so every addition is flagged under this definition before its round is counted.\n" + wrap(S2 + " " + att("S2") + ";") + "\n",
        "S2 (" + T + ", \"Adopt all recommended\"): candidate A's Text (p4-j with C4-7)", "yes (" + PH + ")",
        "ADAPTATION: " + ADAPT_PREFIX + " (\"PR-5.6: \"); first letter capitalized; placed at the end of the bearing sub-bullet (after the first sentence, "
        "it would change the referent of v1.2's next \"It is line L1's protocol's rule\"); v1.2's \"counted;\" ends with a period and the sub-bullet's "
        "\";\" moves to the end.",
    ),
    (
        "C14", "PR-5.6, complete: a round's seeds (S6)",
        "    budget-coded (E-PRIORITY or E-BUDGET) or kept and never sought (P3-8);\n",
        "    budget-coded (E-PRIORITY or E-BUDGET) or kept and never sought (P3-8).\n" + wrap("R" + S6 + S6_DERIVED + " " + att("S6") + ";") + "\n",
        "S6 (" + T + ", \"Adopt all recommended\"): p4-d's candidate text for P3-8", "yes (" + PH + ")",
        "ADAPTATION: first letter capitalized; placed where v1.2 carried P3-8's reading of a round's seeds (the \"Complete\" sub-bullet: \"the round's seeds "
        "as line L1's part-3 protocol defines them ... P3-8\"); v1.2's \"(P3-8);\" ends with a period and the sub-bullet's \";\" moves to the end of the "
        "chain (C14 to C17). DERIVED: \"" + S6_DERIVED.lstrip(", ") + "\", from the item itself (its question: \"Is every eligible addition of round n a "
        "seed of round n + 1 in both directions (a review backward only)?\"; p4-d: \"in both directions (a review or survey backward only, P3-7)\"), which "
        "the candidate text omits; part 4's counts of seeds not run (50, 109 and 17) read it so (the L1 note's Part 1.3), and v1.2's \"each reference and "
        "each citer\" would otherwise ask a review seed's citers too. \"In both directions\" is v1.2's already (\"each reference and each citer\").",
    ),
    (
        "C15", "PR-5.6, complete: a record's round (S5)",
        att("S6") + ";\n",
        att("S6") + ".\n" + wrap(S5_JOIN + S5 + " " + att("S5") + ";") + "\n",
        "S5 (" + T + ", \"Adopt all recommended\"): p4-c's candidate text for P3-8", "yes (" + PH + ")",
        "ADAPTATION: the candidate text is a noun phrase replacing P3-8's \"the round of the query that first found it\"; v1.2 does not carry P3-8's "
        "sentence, so its own opening words, \"A record belongs to\", join the phrase.",
    ),
    (
        "C16", "PR-5.6, complete: an addition's round (S9, P4-5 (g))",
        att("S5") + ";\n",
        att("S5") + ".\n" + wrap(S9G[0].upper() + S9G[1:] + " " + att("S9") + ";") + "\n",
        "S9 (" + T + ", \"Adopt all recommended\"): the build's first post hoc correction after the forks, P4-5 (g)'s candidate text for P3-8 "
        "(proposed_prereg_note_part4.txt's second post hoc paragraph)", "yes (" + PH + ")",
        "ADAPTATION: first letter capitalized.",
    ),
    (
        "C17", "PR-5.6, complete: a record resolved as a cataloged report (S9, C4-5)",
        att("S9") + ";\n",
        att("S9") + ".\n" + wrap(S9C + " " + att("S9") + ";") + "\n",
        "S9 (" + T + ", \"Adopt all recommended\"): \"Text for C4-5 (A)\"", "yes (" + PH + ")",
        "ADAPTATION: " + ADAPT_PREFIX + " (\"PR-5.6 (P4-5 (c)): \"); first letter capitalized. S9's other corrections (twelve key pairs of one report read "
        "as one; screened citers as distinct ids; a logged query with no hit not unscreened) carry no text: v1.2's words already hold them (CHANGES.md, "
        "\"Already v1.2's\").",
    ),
    (
        "C18", "PR-5.6, complete within its stated keyword filters (S10)",
        "    unscreened (P3-8; line L1's note, Part 1.3);\n",
        "    unscreened (P3-8; line L1's note, Part 1.3).\n" + wrap(S10 + " " + att("S10") + ";") + "\n",
        "S10 (" + T + ", \"Adopt all recommended\"): candidate A's Text (C4-6)", "yes (" + PH + ")",
        "ADAPTATION: " + ADAPT_PREFIX + " (\"PR-5.6: \"); first letter capitalized; v1.2's \"Part 1.3);\" ends with a period and the sub-bullet's \";\" moves "
        "to the end. No conflict with v1.2's \"the citers outside the filter left unscreened\": they stay unscreened, and their count is logged.",
    ),
    (
        "C19", "PR-5.6, line L1's next step (new sub-bullet)",
        "    its round's completeness unchanged.\n",
        "    its round's completeness unchanged;\n" + wrap(NEXT_BULLET, "  - ", "    ") + "\n",
        "Line L1's next step (" + T + ", \"Bounded part 5, then L5\"; it amends the ruling of " + T_SCOPE + " that L5's pre-registration waits for the "
        "scoped snowballing)", "yes (" + PH + ")",
        "DERIVED (no candidate text exists): the ruling's words are the log row's, verbatim (\"" + NEXT + "\"); the label \"Line L1's next step, after its "
        "part 4\" is the row's title and its \"after part 4 reported PR-5.6 NOT MET\"; \"" + NEXT_AMENDS + "\" is the row's own parenthesis. No sentence of "
        "v1.2 makes L5's pre-registration wait for PR-5.6's rule or for the snowballing (searched: \"wait\", \"snowball\", \"stopping rule\", \"L5's "
        "pre-registration\", \"in hand\"; lane V12's V12-8: v1.2 carried the scoping ruling's scope, not its sequencing), so nothing is amended and the "
        "ruling is stated where the rule is (PR-5.6), as the orchestrator's running log reads it (\"a post hoc PR-5.6 amendment\"). v1.2's last sub-bullet "
        "ends with \";\" instead of \".\", the new one being last.",
    ),
]

# ---------------------------------------------------------------------------------------------------------------------
# The plan's v0.9 changes forced by v1.3: (id, section, old, new, reason). Fill-ins the orchestrator makes at landing.
# ---------------------------------------------------------------------------------------------------------------------
FILL_DATE = "{DATE}"
FILL_SHA = "{V1_3_SHA256}"
FILL_RECORD = "{V1_3_RECORD}"
PART_14_8 = (
    "### 14.8 The Phase-1 pre-registration v1.3 (v0.9, " + FILL_DATE + ")\n\n"
    + wrap(
        "`reports/2026-12-03_lmu-skill-reevaluation/preregistration_phase1.md` v1.3, sha256 `" + FILL_SHA + "`, after a one-lane "
        "fidelity review (`" + FILL_RECORD + "`), replaces v1.2 (sha256 `" + V12_SHA256 + "`, Part 14.7), frozen as "
        "`reports/2026-12-03_lmu-skill-reevaluation/validation/frozen/prereg_v1_2.md`. It carries the Overtoad's rulings of "
        + T + " logged in `reports/2026-12-03_lmu-skill-reevaluation/preregistration_phase1_log.md`, asked after line L1's "
        "part 4 and its result review with the candidate texts whose words it carries "
        "(`reports/2026-12-03_lmu-skill-reevaluation/validation/prereg-v1_3-rulings/RULINGS_NEEDED.txt`, its items Q1 to Q6 "
        "and S1 to S10, with part 4's texts for S1 to S10 beside it in `proposed_prereg_note_part4.txt`): before any PES value, "
        "a statistic over a cross-section that mixes individual stocks with portfolios, funds or indexes placed in the "
        "farthest class any of its members would take (Q1) and a hit rate's p0 taken from the constant a no-skill model "
        "fitted to the training data forecasts (Q2); line L1's part-4 review readings confirmed (a source's headline "
        "specification its headline at every horizon it reports, with R4's same standing stated, Q3; R5 needing each "
        "specification's value only for an even-count median of a statistic not mapped to itself, Q4; revised values and "
        "sample-wide filters under R7, Q5; class 1's \"all US stocks\" the broad universe itself, Q6); the stopping rule's "
        "accounting (S1 to S10: a rule fixed before the evaluation data an out-of-sample evaluation; a horizon never stated "
        "not shown within a factor 4; a future price a return target; an intraday horizon in sessions; a record's round, a "
        "round's seeds and an addition's round; assets not named not shown to bear; a record resolved in full text as a "
        "cataloged report assessed; a keyword-filtered set's count of all its citers logged; S7's reading and two of the "
        "build's corrections are v1.2's words already); and line L1's next step, one more budgeted part, after which L5's "
        "pre-registration proceeds whatever the stopping rule's state, with the coverage reported as a limit (it amends the "
        "ruling of " + T_SCOPE + " that L5's pre-registration waits for the scoped snowballing, whose sequencing Part 14.7 "
        "records). Each is labeled post hoc where its PR-0.5 requires; none moves a number. It adds one departure from this "
        "plan, twenty-two in all (its PR-0.7 (22)): line L1's next step, where Part 6 had snowballing stop when its stopping "
        "rule is met (Part 6 now says so). Its PR-0.7 (1) to (17) stay aligned by reference only, as Part 14.6 records; (18) "
        "to (22) are aligned in the body. Its Part 9 is unchanged. The scripts that held v1.2's sha256 hold v1.3's from the "
        "same pull request.", "", "")
    + "\n"
)
P6_OLD = "keyword filters (the pre-registration's PR-5.6 and PR-0.7 (21)). The evidence matrix has a setting-distance column, so no monthly or index-level result\n"
P6_NEW = (
    "keyword filters (the pre-registration's PR-5.6 and PR-0.7 (21)); line L1 runs one more budgeted part after its part 4\n"
    "(about 4 hours: round 5's seeds and the kept records that can bear on E5 or PES first), and L5's pre-registration then\n"
    "proceeds whatever the rule's state, with the coverage reported as a limit (the pre-registration's PR-5.6 and\n"
    "PR-0.7 (22)). The evidence matrix has a setting-distance column, so no monthly or index-level result\n"
)
PLAN_CHANGES: list[tuple[str, str, str, str, str]] = [
    ("P01", "Status line (the version)", "**Status**: v0.8 -- the design of record", "**Status**: v0.9 -- the design of record",
     "v1.3 is recorded in a new Part 14.8 (as v1.2 moved the plan to v0.8)"),
    ("P02", "Status line (the pre-registration's versions)",
     "its v1.1, which carries the Overtoad's rulings of 2026-12-04 and 2026-12-05, recorded (Part 14.6) and its v1.2, which carries the Overtoad's rulings of 2026-12-08, recorded (Part 14.7).",
     "its v1.1, which carries the Overtoad's rulings of 2026-12-04 and 2026-12-05, recorded (Part 14.6), its v1.2, which carries the Overtoad's rulings of 2026-12-08, recorded (Part 14.7) and its v1.3, which carries the Overtoad's rulings of 2026-12-10, recorded (Part 14.8).",
     "v1.3 recorded (brief: the status line, v0.9, Part 14.8)"),
    ("P03", "Status line (line L1's parts with results: stale since juniper-ml#2928)",
     "L1's parts 1 to 3 (Part 6; #2776, #2909, #2924)",
     "L1's parts 1 to 4 (Part 6; #2776, #2909, #2924, #2928)",
     "Brief: v0.8's status line says line L1's parts 1 to 3 have results; part 4 landed in juniper-ml#2928 (squash 18dd2202, merged "
     "2026-12-10T19:40:00Z: the running log, tmp/reeval/RUNNING_LOG.md; COMMON_RULES_S7.md), the L1 note v0.10. Part 6 is line L1's Part (checked "
     "against the plan's headings: 5 L0, 5A LD, 6 L1, 7 L2, 8 L3, 9 L4, 10 L5, 11 S)."),
    ("P04", "Status line (not yet run)",
     "Not yet run: LD's re-selection under the pre-registration's PR-4.6, L1's part 4, L2's part B,",
     "Not yet run: LD's re-selection under the pre-registration's PR-4.6, L1's bounded part 5, L2's part B,",
     "Part 4 has run (P03); the next step the ruling of " + T + " sets (one more budgeted part of line L1) takes its place, named as the "
     "handoff names it (\"L1 part 5, bounded\"). If part 5 has landed before v1.3's push, the orchestrator moves it to P03's list instead."),
    ("P05", "Part 6, search protocol (the stopping rule, aligned to PR-0.7 (22))", P6_OLD, P6_NEW,
     "The new departure (22), aligned in the body as v0.8 aligned Part 6 to (21) (its sentence cites \"PR-5.6 and PR-0.7 (21)\" the same way); the "
     "words are the log row's (DERIVED, as in the pre-registration's C19)."),
    ("P06", "Part 14.8 (new: v1.3 recorded)",
     "that held v1.1's sha256 hold v1.2's from the same pull request.\n\n---\n\n## Appendix A",
     "that held v1.1's sha256 hold v1.2's from the same pull request.\n\n" + PART_14_8 + "\n---\n\n## Appendix A",
     "Brief: a new Part 14.8 recording v1.3 in Part 14.7's style, with its new departure and the scripts' move; fill-ins at landing: "
     + FILL_DATE + ", " + FILL_SHA + ", " + FILL_RECORD + " (for example reports/2026-12-03_lmu-skill-reevaluation/validation/prereg_v1_3_record.md). "
     "\"frozen as validation/frozen/prereg_v1_2.md\" follows v1.1's freezing (the orchestrator confirms the path)."),
]

LOG_ROW_TEXT = (
    "| {DATE} (push) | v1.3 | **v1.3 pushed** as a signed commit after a one-lane fidelity review (`{V1_3_RECORD}`, its files in "
    "`{V1_3_REVIEW_DIR}`); sha256 `{V1_3_SHA256}`, which replaces v1.2's in `preregistration_phase1.sha256` (v1.2's stays in "
    "this log's v1.2 row; v1.2 is frozen as `validation/frozen/prereg_v1_2.md`). It carries every ruling of " + T + " "
    "(PR-0.5), each in the rule it names, in the words of the candidate texts ruled on (`validation/prereg-v1_3-rulings/RULINGS_NEEDED.txt` "
    "and, for S1 to S10, part 4's texts beside it, `validation/prereg-v1_3-rulings/proposed_prereg_note_part4.txt`): PR-2.2 places a "
    "statistic computed over a cross-section that mixes individual stocks with portfolios, funds or indexes in the farthest class any of its "
    "members would take (Q1), makes a source's headline specification its headline at every horizon it reports, R4's same standing comparing a "
    "value with a value, an (O1) bound with a bound and a headline with a headline, whatever their kind (Q3), needs each specification's value "
    "only for an even-count median of a statistic PR-2.3 does not map to itself (Q4) and keeps class 1's \"all US stocks\" for the broad "
    "universe itself (Q6); PR-2.3 takes a hit rate's p0 from the constant a no-skill model fitted to the training data forecasts, a printed "
    "share of the evaluation rows in that class being its hit rate (Q2); PR-5.2's S2 reads a revised (current-vintage) value as not shown "
    "available without the vintage used, and a filter, screen or normalization estimated over the sample as an estimate the input depends on, "
    "an affine rescaling that a regression with an intercept leaves without effect excepted (Q5: R7's clarification; the review's regrades "
    "stand as applications of v1.2's words); PR-5.1 makes a rule fixed before the evaluation data, with no parameter estimated or chosen on "
    "them, an out-of-sample evaluation (S1); PR-5.6's bearing needs an equity return target shown by the source (S8), counts its price at a "
    "future date as one (S3), takes an intraday horizon in sessions (S4) and lets no source whose horizon is never stated bear (S2); its "
    "completeness snowballs round n + 1 from every source cataloged from round n's records, a review or survey backward only (S6), places a "
    "record in the round of the earliest round query that returned it (S5) and an addition in that of the record it was cataloged from "
    "(S9), assesses a record that a full-text decision resolves as the same report as a cataloged source (S9, the review's C4-5) and counts a "
    "keyword-filtered forward set toward completeness within its filters only with its count of all citers logged (S10); S7's reading and two "
    "of the build's corrections (twelve key pairs of one report read as one, a logged query with no hit not unscreened) carry no text, "
    "v1.2's words holding them; and line L1's next step: one more budgeted part (about 4 hours: round 5's seeds and the kept records that "
    "can bear on E5 or PES first), after which L5's pre-registration proceeds whatever the stopping rule's state, with the coverage reported "
    "as a limit, amending the ruling of " + T_SCOPE + " that L5's pre-registration waits for the scoped snowballing (no candidate text "
    "covers it: its words are its row's). PR-0.7 gains (22). Part 9 is unchanged (its carry item C3-16 stays true: Fons et al.'s and Lin et "
    "al.'s own-ticker values, now in those pools, are among those it covers, and no cell's state moves through it). No number moves. Each is "
    "labeled post hoc where PR-0.5 requires. The scripts that held v1.2's sha256 ({N_SCRIPTS}, re-grepped at landing) hold v1.3's from the "
    "same pull request (PR-0.3), and each one's own check accepts v1.3 and refuses v1.2, but one, which records the pre-registration without "
    "enforcing it, records the mismatch (`{V1_3_REVIEW_DIR}landing/prove_checks.json`); part 4's five scripts of 2026-12-10 hold no "
    "sha256: four check it through `util/ad-hoc/2026-12-03_lmu_reeval_l1_common.py`'s `check_prereg`, and the fifth, the library "
    "`util/ad-hoc/2026-12-10_lmu_reeval_l1_part4_common.py`, is imported only by scripts that do; the outputs they wrote before it keep the sha256 they "
    "recorded, as computed (PR-8.1). | Read before it: everything the v1.2 row lists; line L1's part 4 (juniper-ml#2928), its catalog and "
    "its counts as delivered and as edited by its result review (`l1/determinability.json`, `review4_counts_both_ways`: PES determinable in "
    "17 of 24 cells either way, a different 17; the stopping rule NOT MET either way, rounds 1 to 4 adding 60, 172, 104 and 5 eligible "
    "sources, 57, 144, 102 and 4 of them bearing on E5 or PES, with 4,545 kept records never sought as edited and 4,551 as delivered), the "
    "review's findings (lanes F4 and C4, `validation/l1-review-p4/`) and the scenarios behind each candidate (counts, and single-source "
    "values: Zhang's R2 under each p0, 0.028192 as edited and 0.047989 as delivered, and the +0.0027 a no-skill always-down forecast would "
    "map to; whether Feng et al.'s and Wolff and Echterling's one-sided lower bounds lie above 0 (Feng et al.'s t of 1.2 gives one that does "
    "not, Wolff and Echterling's does); and, again, R5's three medians in both orders; no median across sources and no SESOI comparison). No "
    "PES value or E5 verdict had been computed, and no study cell beyond those the v1.1 row lists. {PART5_STATUS} |"
)


def sha256_bytes(data: bytes) -> str:
    return hashlib.sha256(data).hexdigest()


def norm(text: str) -> str:
    return re.sub(r"\s+", " ", text.replace(NBSP, " ")).strip()


def cell(text: str) -> str:
    """One markdown table cell: whitespace runs (newlines included) collapsed, pipes escaped."""
    return norm(text).replace("|", "\\|")


def quoted_after(block: str, marker: str) -> str:
    """The double-quoted text that follows `marker` in `block`, whitespace-normalized."""
    i = block.find(marker)
    if i < 0:
        raise SystemExit(f"marker not found: {marker!r}")
    start = block.find('"', i + len(marker))
    end = block.find('"', start + 1)
    if start < 0 or end < 0:
        raise SystemExit(f"no quoted text after {marker!r}")
    return norm(block[start + 1:end])


def item_block(text: str, label: str) -> str:
    """One item of RULINGS_NEEDED.txt (from "Q1." or "S9." to the next item or section rule)."""
    m = re.search(r"(?m)^" + re.escape(label) + r"\. ", text)
    if not m:
        raise SystemExit(f"item {label} not found")
    rest = text[m.end():]
    n = re.search(r"(?m)^(?:[QS]\d+\. |=+$|FOR L5'S)", rest)
    return text[m.start(): m.end() + (n.start() if n else len(rest))]


def p4_block(text: str, label: str) -> str:
    m = re.search(r"\(" + re.escape(label) + r"[,)]", text)
    if not m:
        raise SystemExit(f"part-4 reading {label} not found")
    rest = text[m.end():]
    n = re.search(r"\n \((?:p4-[a-j]|post hoc)", rest)
    return text[m.start(): m.end() + (n.start() if n else len(rest))]


def strip_prefix(text: str, prefix: str) -> str:
    if not text.startswith(prefix):
        raise SystemExit(f"Text does not start with {prefix!r}: {text[:70]!r}")
    return text[len(prefix):]


def cap(s: str) -> str:
    return s[0].upper() + s[1:]


def derive_expected() -> dict[str, list[str]]:
    """Each ruling's words from the frozen files, with only CHANGES.md's adaptations applied."""
    rn = RULINGS.read_text(encoding="utf-8")
    p4 = P4NOTE.read_text(encoding="utf-8")
    log = LOG.read_text(encoding="utf-8")
    f: dict[str, list[str]] = {}

    def text_a(label: str, marker: str = "Text: ") -> str:
        block = item_block(rn, label)
        a = block.find("\n A ")
        return quoted_after(block[a:] if a >= 0 else block, marker)

    q1 = strip_prefix(text_a("Q1"), "PR-2.2: ")
    f["Q1"] = [cap(q1.rstrip("."))]
    q2 = strip_prefix(text_a("Q2"), "PR-2.3: ... or reports its constant forecast's hit rate p0 on the same rows")
    f["Q2"] = [q2.rstrip(".")]
    f["Q3"] = [cap(strip_prefix(text_a("Q3"), "PR-2.2 (R4): ").rstrip("."))]
    f["Q4"] = [cap(strip_prefix(text_a("Q4"), "PR-2.2 (R5): ").rstrip("."))]
    q5 = strip_prefix(text_a("Q5"), "PR-5.2, S2 (R7): ").rstrip(".")
    before, after = q5.split(" under (ii), ", 1)
    f["Q5"] = [cap(before), after]
    q6 = strip_prefix(text_a("Q6"), "PR-2.2: ").rstrip(".").replace("'all US stocks'", "\"all US stocks\"")
    f["Q6"] = [cap(q6)]
    s2block = item_block(rn, "S2")
    f["S2"] = [cap(strip_prefix(quoted_after(s2block, "Text (A): "), "PR-5.6: ").rstrip("."))]
    s9block = item_block(rn, "S9")
    c45 = strip_prefix(quoted_after(s9block, "Text for C4-5 (A): "), "PR-5.6 (P4-5 (c)): ").rstrip(".")
    s10block = item_block(rn, "S10")
    f["S10"] = [cap(strip_prefix(quoted_after(s10block, "Text: "), "PR-5.6: ").rstrip("."))]
    # Part 4's candidate texts.
    pa = quoted_after(p4_block(p4, "p4-a"), "Candidate text for PR-5.6: ")
    if not pa.startswith("an equity return target (") or not pa.endswith(")"):
        raise SystemExit(f"p4-a's text is not as expected: {pa!r}")
    f["S3"] = [pa[len("an equity return target ("):-1]]
    f["S4"] = [quoted_after(p4_block(p4, "p4-b"), "Candidate text: ")]
    f["S5"] = [quoted_after(p4_block(p4, "p4-c"), "Candidate text for P3-8: ")]
    f["S6"] = [quoted_after(p4_block(p4, "p4-d"), "Candidate text for P3-8: ")[1:]]  # "round" capitalized in place
    f["S8"] = [quoted_after(p4_block(p4, "p4-h"), "Candidate text: ")]
    f["S1"] = [cap(quoted_after(p4_block(p4, "p4-i"), "Candidate text: "))]
    second = p4.find("(post hoc, PR-0.5, after the forks had reported")
    if second < 0:
        raise SystemExit("the second post hoc paragraph of proposed_prereg_note_part4.txt not found")
    s9g = quoted_after(p4[second:], "Candidate text\n     for P3-8: ") if "Candidate text\n     for P3-8: " in p4[second:] else quoted_after(p4[second:], "for P3-8: ")
    f["S9"] = [cap(s9g), cap(c45)]
    # The next step: the log row's own words.
    row = [ln for ln in log.splitlines() if ln.startswith("| " + T) and "next step ruled" in ln]
    if len(row) != 1:
        raise SystemExit(f"expected one next-step row of {T}, found {len(row)}")
    words = re.search(r"\"Bounded part 5, then L5 \(Recommended\)\": (.+?)\. The text changes in v1\.3\.", row[0])
    if not words:
        raise SystemExit("the next-step row's words not found")
    f["NEXT"] = [norm(words.group(1))]
    amends = re.search(r"; (it amends the ruling of .+?snowballing)\)", row[0])
    if not amends:
        raise SystemExit("the next-step row's 'it amends' clause not found")
    f["NEXT"].append(norm(amends.group(1)).replace("it amends", "which amends"))
    return f


MINE = {
    "Q1": [Q1], "Q2": [Q2], "Q3": [Q3], "Q4": [Q4], "Q5": [Q5A, Q5B], "Q6": [Q6], "S1": [S1], "S2": [S2], "S3": [S3],
    "S4": [S4], "S5": [S5], "S6": [S6], "S8": [S8], "S9": [S9G[0].upper() + S9G[1:], S9C], "S10": [S10], "NEXT": [NEXT, NEXT_AMENDS],
}
ATTRIB = {
    "Q1": "ruling Q1 of " + T, "Q2": "ruling Q2 of " + T, "Q3": "ruling Q3 of " + T, "Q4": "ruling Q4 of " + T,
    "Q5": "ruling Q5 of " + T, "Q6": "ruling Q6 of " + T, "S1": "ruling S1 of " + T, "S2": "ruling S2 of " + T,
    "S3": "rulings S3 and S8 of " + T, "S4": "ruling S4 of " + T, "S5": "ruling S5 of " + T, "S6": "ruling S6 of " + T,
    "S8": "rulings S3 and S8 of " + T, "S9": "ruling S9 of " + T, "S10": "ruling S10 of " + T,
    "NEXT": "the Overtoad's ruling of " + T + ", " + NEXT_AMENDS,
}


def numbers(text: str) -> collections.Counter:
    return collections.Counter(re.findall(r"\d+(?:\.\d+)?", text))


def apply_changes(base: str, changes: list[tuple], label: str) -> str:
    text = base
    for change in changes:
        cid, old, new = change[0], change[2], change[3]
        count = text.count(old)
        if count != 1:
            raise SystemExit(f"{label} {cid}: the old text occurs {count} times, not once: {old[:90]!r}")
        text = text.replace(old, new, 1)
    back = text
    for change in reversed(changes):
        cid, old, new = change[0], change[2], change[3]
        if back.count(new) != 1:
            raise SystemExit(f"{label} {cid}: the new text occurs {back.count(new)} times: cannot invert")
        back = back.replace(new, old, 1)
    if back != base:
        raise SystemExit(f"{label}: undoing the change list does not give the base back byte for byte")
    return text


SECTIONS = [
    ("Header", ["C01", "C02", "C03"], "version bookkeeping (brief item 5)"),
    ("PR-0.7", ["C04"], "departure (22), line L1's next step (brief item 4)"),
    ("PR-2.2", ["C05", "C06", "C07", "C08"], "Q4, Q3, Q1, Q6"),
    ("PR-2.3", ["C09"], "Q2"),
    ("PR-5.1", ["C10"], "S1"),
    ("PR-5.2", ["C11"], "Q5 (R7's clarification)"),
    ("PR-5.6", ["C12", "C13", "C14", "C15", "C16", "C17", "C18", "C19"], "S3, S4 and S8 (one span), S2, S6, S5, S9 (P4-5 (g)), S9 (C4-5), S10, line L1's next step"),
    ("Part 9", [], "unchanged (brief item 6: C3-16 stays true)"),
]

DEPARTURES = [
    ("Q1", "Part 1.2: \"the setting-distance order\" the pre-registration fixes (PR-0.7 (5): setting classes are the pre-registration's own)", "no"),
    ("Q2", "Part 10, T3.5: \"the return's sign, scored by hit rate against the majority class with its own test, not by R2\"; Part 1.2: \"each metric's mapping to daily single-stock R2\"", "no: T3.5 scores L5's own forecasts, and its \"majority class\" agrees; PR-2.3's mappings are the pre-registration's own (PR-0.7 (5))"),
    ("Q3", "none (PES and its counted effect are the pre-registration's own: PR-0.7 (3), (5))", "no"),
    ("Q4", "none (as Q3)", "no"),
    ("Q5", "Part 6's screen items (\"look-ahead, survivorship, tuning on the test period, costs ignored, the number of trials\")", "no: revised values and sample-wide filters are look-ahead"),
    ("Q6", "Part 1.2's setting-distance order (as Q1)", "no"),
    ("S1", "Part 6: \"Eligibility is fixed before searching: the setting ..., the evidence types admitted, and a methodological screen\"; Part 1.2's E5 row (\"out-of-sample nulls\")", "no: the plan does not define an out-of-sample evaluation; S1 reads PR-5.1's words (post hoc, as v1.1's (m) and v1.2's bearing were, with no departure)"),
    ("S2", "Part 6's eligibility (\"the setting (asset class, horizon, universe, period)\")", "no: a horizon never stated is not shown within the setting"),
    ("S3", "Part 6's RQ4 and Part 1.2's E5 row (returns)", "no: a future price of an equity whose current price is known is a return target"),
    ("S4", "PR-1.2a's sessions; Part 10's T3.5 (a month of 22 days: PR-0.7 (1) already)", "no"),
    ("S5, S6, S9", "Part 6: \"Backward and forward snowballing by Wohlin's procedure\"; its stopping rule as v0.8 aligned it to (21)", "no: they say which round a record, an addition and a seed belong to, which the plan leaves to the pre-registration"),
    ("S7", "none (no text)", "no"),
    ("S8", "as S3", "no"),
    ("S10", "Part 6: \"each round complete or complete within its stated keyword filters\" (as aligned to (21))", "no: it states when a filtered set counts toward \"complete within its filters\", which the plan leaves to PR-5.6"),
    ("Line L1's next step", "Part 6: \"Snowballing stops when two consecutive rounds add no eligible source bearing on E5 or PES, each round complete or complete within its stated keyword filters (the pre-registration's PR-5.6 and PR-0.7 (21))\" (v0.5: \"Snowballing stops when two rounds add no eligible source.\"); Part 4.2's phases (L1 in Phase 1; L2, then L5's pre-registration, in Phase 2); Part 10: \"L5's own file is written in Phase 2, with those results in hand\"", "YES against Part 6: line L1 ends its search after one budgeted part whatever the rule's state, where Part 6 stops snowballing when the rule is met: PR-0.7 (22) (C04) and Part 6 aligned in v0.9 (plan_v0_9.md, P05). Part 4.2 and Part 10 are not contradicted: L5's pre-registration still follows line L1 (after its part 5) and L2, with L1's results in hand. JUDGMENT for the fidelity review: the plan never makes L5's pre-registration wait for the rule (V12-8), so a reader may count a budget stop as no difference; then (22), P05 and Part 14.8's departure sentence drop together."),
]


def write_changes_md(num_report: dict, fidelity: dict, spelling: str) -> None:
    lines = [
        "# Pre-registration v1.3 DRAFT -- every change from v1.2",
        "",
        "Written 2026-12-11 by the v1.3 drafter, lane D3 (brief `tmp/reeval/briefs/PREREG_V1_3_DRAFT.md`). v1.2 is",
        f"`{REEVAL}/preregistration_phase1.md`, sha256 `{V12_SHA256}` (frozen copy:",
        "`tmp/reeval/v1_3/frozen/prereg_v1_2.md`). The draft is `tmp/reeval/v1_3/preregistration_phase1_v1_3_DRAFT.md`; its",
        "exact byte diff from v1.2 is `tmp/reeval/v1_3/v1_2_to_v1_3_DRAFT.diff`.",
        "",
        "**How the draft was made, and what proves it.** `tmp/reeval/v1_3/build_draft.py` holds every change below as data (old",
        "text, new text, ruling, post hoc label, notes), requires each old text to occur exactly once, applies them in order,",
        "then undoes them in reverse order and requires the result to equal v1.2 byte for byte: no byte outside the listed",
        "spans moved, so v1.2's British spellings outside them are untouched (`build_report.json`: `inversion_gives_v1_2`).",
        "It derives each ruling's words from the frozen files themselves (`RULINGS_NEEDED.txt`, sha256 `" + RULINGS_SHA256[:16] + "...`;",
        "`proposed_prereg_note_part4.txt`, `" + P4NOTE_SHA256[:16] + "...`; the log, `" + LOG_SHA256[:16] + "...`), applies only the",
        "adaptations listed below, and requires each in the draft, attributed, and absent from v1.2 (`fidelity_self_check`:",
        f"{len(fidelity)} rulings, {sum(len(v) for v in fidelity.values())} fragments, all found). It requires every number of every old span to survive in its",
        "new span (`numbers_check`). The plan's changes are applied to the frozen plan v0.8 the same way (`plan_v0_9.md`).",
        spelling,
        "",
        "**Rulings carried** (verbatim in `" + LOG_REL + "`, the four rows of " + T + "; the words of",
        "Q1 to Q6, S2, S9's C4-5 and S10 from `" + RULINGS_REL + "`, those of S1, S3 to S6, S8 and S9's P4-5 (g)",
        "from `" + P4NOTE_REL + "`): Q1 and Q2 (\"Adopt both A\"), Q3 to Q6 (\"Confirm all four\"), S1 to S10 (\"Adopt",
        "all recommended\") and line L1's next step (\"Bounded part 5, then L5\"). All post hoc (PR-0.5): asked after line L1's",
        "part-4 counts were read. Nothing else that changes a rule is in v1.3: the header's bookkeeping (C01 to C03) and the",
        "departure the next step makes (C04) are what the brief asks for.",
        "",
        "**Documents cited below by role** (each role names one file):",
        "",
        "- \"the log\": `" + LOG_REL + "`; \"RULINGS_NEEDED.txt\": `" + RULINGS_REL + "`; \"the part-4 texts\":",
        "  `" + P4NOTE_REL + "` (p4-a to p4-j and the build's post hoc corrections);",
        "- \"the plan\": `" + PLAN_REL + "` (v0.8, sha256 `" + PLAN_SHA256[:16] + "...`; its changes: `tmp/reeval/v1_3/plan_v0_9.md`);",
        "- \"the L1 note\": `" + NOTE_L1 + "` (v0.10);",
        "- \"protocol_part3.md\" (P3-1 to P3-9) and \"protocol_part4.md\" (P4-1 to P4-8): `" + REEVAL + "/l1/protocol_part3.md`,",
        "  `" + REEVAL + "/l1/protocol_part4.md`;",
        "- \"lanes F4 and C4\": `" + REEVAL + "/validation/l1-review-p4/lane-F4/findings.txt` and `.../lane-C4/findings.txt`;",
        "- \"lane V12\" (V12-n): `" + REEVAL + "/validation/prereg-v1_2-review/lane-V12/findings.txt`;",
        "- \"the handoff\": `prompts/thread-handoff_automated-prompts/HANDOFF_2026-12-10_lmu-reeval-s6-prereg-v1-2-and-l1p4-landed-rulings-logged-prereg-v1-3-next.md`.",
        "",
        "## Changes by section and ruling",
        "",
        "| Section | Changes | Count | What |",
        "| --- | --- | --- | --- |",
    ]
    for sec, ids, what in SECTIONS:
        lines.append(f"| {sec} | {', '.join(ids) if ids else 'none'} | {len(ids)} | {cell(what)} |")
    lines += [f"| All | C01 to C19 | {len(CHANGES)} | Q1 to Q6 each carried once; S1 to S6, S8 and S10 once each, S9 twice (P4-5 (g), C4-5), S7 none (already v1.2's); the next step once (and its departure) |", ""]
    lines += ["By ruling: Q1 C07; Q2 C09; Q3 C06; Q4 C05; Q5 C11; Q6 C08; S1 C10; S2 C13; S3, S4 and S8 C12; S5 C15; S6 C14; S7 none;",
              "S9 C16 and C17; S10 C18; line L1's next step C19 and C04; bookkeeping C01 to C03.", ""]
    lines += ["## The change table", "", "| Id | Section | Old text (v1.2) | New text (v1.3 draft) | Ruling | Post hoc | Adaptation, reconciliation or DERIVED notes |", "| --- | --- | --- | --- | --- | --- | --- |"]
    for cid, section, old, new, ruling, post_hoc, notes in CHANGES:
        lines.append(f"| {cid} | {cell(section)} | {cell(old)} | {cell(new)} | {cell(ruling)} | {cell(post_hoc)} | {cell(notes)} |")
    lines += [
        "",
        "## Adaptations (every one; each only what joining needs)",
        "",
        "- **Locator prefixes dropped** (C05, C06, C07, C08, C11, C13, C17, C18): each Text opens with where it goes (\"PR-2.2: \",",
        "  \"PR-2.2 (R4): \", \"PR-2.2 (R5): \", \"PR-5.2, S2 (R7): \", \"PR-5.6: \", \"PR-5.6 (P4-5 (c)): \"); the prefix is placement, not",
        "  words to carry.",
        "- **First letters capitalized** where a text starts a sentence (Q1, Q3 to Q6, S1, S2, S6, S9's two, S10); final periods",
        "  replaced by each placement's attribution, \"(ruling Qn of " + T + ", post hoc: PR-0.5)\" (Sn likewise), then the",
        "  bullet's own punctuation.",
        "- **Q2's elision** (C09): the Text's \"...\" stands for v1.2's sentence up to \"or reports its constant forecast's hit rate p0",
        "  on the same rows\", which stays; the new words follow v1.2's parenthesis \"(then p - p0 + 1/2 is mapped, an approximation",
        "  stated with the value)\", which keeps completing its condition, and v1.2's \"; otherwise it is not mapped\" continues.",
        "- **Q5's \"(ii)\"** (C11): \"is an estimate under (ii)\" becomes \"is an estimate the input depends on\" (v1.2's R7 sentence has",
        "  no (i) and (ii); in PR-5.2 \"(i)\" names ruling (i) of 2026-12-05T10:01:10Z; the words are R7's own, \"any estimate it depends",
        "  on\").",
        "- **Q6's quotation marks** (C08): 'all US stocks' becomes \"all US stocks\" (single only because the Text was itself quoted).",
        "- **S3 and S8 merged** (C12): both candidate texts replace v1.2's \"an equity return target (a stock's, a portfolio's or an",
        "  index's return, or its direction)\"; together, \"an equity return target shown by the source (a stock's, a portfolio's or",
        "  an index's return, its direction, or its price at a future date; ...)\", one attribution naming both. S4 joins \"(PR-2.2)\".",
        "- **S5's joining words** (C15): \"A record belongs to\", P3-8's own opening of the sentence p4-c amends.",
        "- **Placement for byte identity** (C10, C13): S1 at the end of PR-5.1 and S2 at the end of the bearing sub-bullet, on their",
        "  own lines (C10: the line holding \"Only sources with an out-of-sample evaluation bear on E5 or PES\" also holds v1.2's British",
        "  \"catalogued\"; C13: after the first sentence, S2 would change the referent of v1.2's \"It is line L1's protocol's rule\").",
        "- **Bullet punctuation** (C04, C13, C14 to C19): where a carried sentence follows a bullet or item that ended with \";\" (or",
        "  \".\" for a last item), that mark became \".\" (or \";\") and the item's own closing mark moved to the end of the added text.",
        "",
        "## DERIVED texts (no candidate text; for the fidelity review)",
        "",
        "1. **C19, line L1's next step** (PR-5.6, new last sub-bullet): \"" + NEXT_BULLET + "\" Its ruling words are the log row's,",
        "   verbatim; the label is the row's title (\"Line L1's next step ruled\") with \"after its part 4\" from the row (\"after part 4",
        "   reported PR-5.6 NOT MET\"); the amending clause is the row's own parenthesis (\"it amends\" read as \"which amends\").",
        "2. **C04, departure (22)**: \"" + DEP22 + "\" The row's words, in (21)'s form; \"the stopping rule's\" for the row's \"the rule's\".",
        "3. **C14, S6's \"" + S6_DERIVED.lstrip(", ") + "\"**: from the item's question (\"in both directions (a review backward only)\") and p4-d's",
        "   own description (\"in both directions (a review or survey backward only, P3-7)\"), which its candidate text omits. Part 5",
        "   needs it to count seeds as part 4 did (50, 109 and 17 not run: the L1 note's Part 1.3, \"a review backward only\"). With it,",
        "   v1.2's \"every candidate of each of its seeds (each reference and each citer ...)\" reads as the general rule and S6's clause",
        "   as the specific one for a review seed (AMBIGUITY 6 below).",
        "4. **C03's clause** \"labels distinct from the plan's Part 13 questions and from PR-5.2's grades S1 to S5\" (header only).",
        "",
        "## Already v1.2's (no change; each decided from v1.2's words)",
        "",
        "- **S7 (p4-e)**, a forward set's screened citers counted as distinct OpenAlex ids over its pages: v1.2's \"Complete within its",
        "  stated keyword filters\" takes a filtered set's candidates to be \"the citers that match the filter its logged query states,",
        "  every one of them screened at title level\". A citer is one work, one OpenAlex id; counting distinct ids is how \"every one of",
        "  them\" is checked when pages overlap. The first trial build's merged-record count was an implementation error against those",
        "  words, which S9's candidate A calls the build's corrections making \"the count follow protocol_part4.md's text, which did",
        "  not change\" (protocol_part4.md P4-5 (c): \"every citer its query reports\"; P4-5 (h): \"the set's pages deduplicated\").",
        "- **S9's key aliases**, twelve key pairs of one report read as one: v1.2's completeness counts records (\"every record kept at",
        "  title level has been assessed ...\", \"no record being left ... kept and never sought\"), and S5's text (C15) puts each",
        "  record in one round; one report kept under two keys is one record kept twice, so the aliases make the count follow those",
        "  words. A report kept twice whose one key a full-text decision resolved is C4-5's case (C17).",
        "- **S9's no-hit query**, a logged forward query that returned no citer not counted unscreened: v1.2's \"every candidate of",
        "  each of its seeds ... has been screened\"; a query with no citer leaves no candidate unscreened.",
        "",
        "## Reconciliations",
        "",
        "None was needed. Each carried text was read against v1.2's text beside it: Q1's farthest class agrees with v1.2's class list",
        "(funds and indexes class 2 within a factor 2, class 3 within a factor 4); Q2 says which constant v1.2's \"its constant",
        "forecast\" is; Q3 states R4's \"same standing\" and agrees with \"One effect per source per (h, k): the source's headline",
        "out-of-sample specification\"; Q4 states when R5's order matters; Q5 extends R7's two conditions; Q6 narrows class 1's \"all",
        "US stocks\" (AMBIGUITY 2); S1 reads PR-5.1's \"out-of-sample evaluation\"; S2, S3, S4 and S8 refine the bearing definition;",
        "S5, S6 and S9 say where records, additions and seeds belong (S6's DERIVED clause: AMBIGUITY 6); C4-5's \"assessed\" agrees with",
        "v1.2's \"assessed in full text (cataloged, or excluded with a full-text code)\" (FT-DUP and FT-SUPERSEDED are full-text codes);",
        "S10 keeps \"the citers outside the filter left unscreened\" and adds their logged count; the next step leaves PR-5.6's rule as",
        "it is and says only that L5's pre-registration does not wait for it (no v1.2 sentence said it did).",
        "",
        "## The next-step ruling against v1.2 (brief item 3)",
        "",
        "No sentence of v1.2 makes L5's pre-registration wait for PR-5.6's rule or for the snowballing. Searched in the frozen v1.2:",
        "\"wait\" (no hit), \"snowball\" (PR-0.7 (21) and PR-5.6's rule only: when snowballing stops, not what waits for it), \"stopping",
        "rule\" (Part 9's Monte Carlo \"stopping rule\" only), every \"L5's pre-registration\" (PR-0.2, PR-0.7 (20), PR-1.3, PR-2.1, PR-3.1,",
        "PR-3.2, Part 9) and \"in hand\" (PR-0.2's \"written with LD, L0, L1 and L2 in hand\", which line L1's results after its part 5",
        "satisfy, the coverage reported as a limit). Lane V12's V12-8 found the same on v1.2's draft: v1.2 and plan v0.8 carried the",
        "2026-12-08 ruling's scope, not its sequencing, which only the log row and the handoff carried (and plan v0.8's Part 14.7:",
        "\"with line L1's part 4 snowballing under it before L5's pre-registration is written\", a record that stays true). So C19",
        "states the ruling where the rule is, and nothing is amended.",
        "",
        "## Q5's other parts (brief item 1)",
        "",
        "Q5's candidate A confirms the regrades as applications of v1.2's words, and only R7's clarification carries text (C11):",
        "Liu's, Scholz's and Cakmakli and van Dijk's S2 UNCLEAR rest on R7's \"a stated one-period lag alone shows neither; not shown",
        "is UNCLEAR\" (Cakmakli and van Dijk's whole-sample outlier screen and revised panel on the clarification itself); Stockformer's",
        "S1 FAIL on PR-5.2's S1, \"the evaluation period follows the estimation and model-selection period ..., with no tuning on it\",",
        "and \"S1 grades how a specification's architecture and settings were chosen\" (its input factors screened on a period it calls",
        "its test set); its S2 UNCLEAR on R7's \"any estimate it depends on ... uses data before the forecast date\" (a correlation",
        "matrix whose window is not stated); Fons et al.'s and Lin et al.'s own-past models in the own-ticker kind on PR-2.2's \"a",
        "specification enters every kind its predictors belong to\". None needs words v1.2 lacks.",
        "",
        "## Part 9 (brief item 6)",
        "",
        "Unchanged. Its carry item C3-16 (\"which value an own-ticker median takes for an effect whose mapped R2 is that of the",
        "cross-sectionally demeaned target, Wong et al.'s and Wolff and Echterling's among them ...; no cell's state moves through",
        "it\") stays true after RULINGS_NEEDED.txt's last paragraph (\"C3-16, unchanged\") and Q5's kinds: the own-ticker cells now hold",
        "such values from Fons et al.'s hit rate on an above-median target, STRATA's and Lin et al.'s rank ICs, Wong et al.'s IC and",
        "Wolff and Echterling's accuracy, and \"among them\" lists examples, not all; multiplying a value by the idiosyncratic share",
        "(a positive factor) changes no cell's state, which counts effects and groups; its citation (the L1 note's Part 5) still",
        "holds the passage (line 2391 of v0.10). \"Carried by v1.2\" is history, as \"Added by v1.1\" is. The next step's \"coverage",
        "reported as a limit\" is not added to Part 9 (AMBIGUITY 5).",
        "",
        "## Ambiguities the rulings leave (for the fidelity review)",
        "",
        "1. **Q3's \"whatever their kind\"** (C06): the item means PR-2.3's population or fitted kind (\"Kind separates nothing either",
        "   way (every mapped value is of fitted kind)\"; p4-f), while PR-2.2 also says \"kind\" for the signal kind (\"(h, kind)\",",
        "   \"each signal kind k\"). Carried verbatim; the fidelity review may add \"(PR-2.3)\".",
        "2. **Q6's \"a chosen subset\"** (C08): read alone it would also place a chosen subset shown to be US large-capitalization",
        "   stocks in class 2, where v1.2's class 0 (or class 1's developed-market large-capitalization branch) is nearer; read in",
        "   its place it concerns sets coded as class 1's \"all US stocks\", as the item and C4-3 ask. Not reconciled.",
        "3. **Labels** (C03): \"ruling Q1 ... Q6 of " + T + "\" beside the plan's Part 13 Q1 to Q7 (\"Q6\" is the use-case ruling",
        "   PR-1.3 carries), and \"ruling S1 ... S10 of " + T + "\" beside PR-5.2's grades S1 to S5 and the synthesis S. The time",
        "   stamp separates them, as it separated v1.2's \"ruling R2 of 2026-12-08T04:30:09Z\" from the R2 statistic; C03 names the",
        "   labels apart.",
        "4. **S3's \"its price at a future date\"** (C12): p4-a's description also names \"a high or a low over a window\"",
        "   (wang2024lmu's target: the next 20 days' high and low prices); whether that is \"its price at a future date\" is a reading",
        "   for part 5's protocol. **S4** is placed in PR-5.6 only (\"for the stopping rule's accounting only\"); PR-2.2's classes take",
        "   H in sessions (PR-1.2a) without stating the intraday conversion.",
        "5. **The next step's \"with the coverage reported as a limit\"** (C19): who reports it (line L1's note, L5's pre-registration,",
        "   S) the ruling does not say; Part 9 is not changed (brief item 6), so L5's pre-registration lists it only if the review",
        "   reads the ruling as requiring it there.",
        "6. **S6's DERIVED \"a review or survey backward only\"** (C14) beside v1.2's \"each reference and each citer\" of every seed: the",
        "   specific clause is read as limiting the general one for a review seed; the review may prefer a reconciling clause in",
        "   v1.2's sentence instead.",
        "7. **Departure (22)** (C04): a judgment (\"Departures\" below); if the review reads a budget stop as no difference from the",
        "   plan, (22), the plan's P05 and Part 14.8's departure sentence drop together.",
        "8. **PR-5.6's \"marks 5 of the round's 17 additions\"** (v1.2, unchanged): it describes part 3's `bears_on_e5` flag on part 3's",
        "   17 round-3 additions; after part 4 round 3 holds 104 eligible additions (`prisma.json`, `stopping_rule.rounds`), and part",
        "   3's flag, kept as a record, still marks 5 of those 17 (the L1 note's Part 1.3). No ruling touches it; no number moved.",
        "",
        "## Departures from the plan (PR-0.7), checked ruling by ruling against plan v0.8",
        "",
        "| Ruling | Plan text checked | Departs? |",
        "| --- | --- | --- |",
    ]
    for rid, plan_text, verdict in DEPARTURES:
        lines.append(f"| {rid} | {cell(plan_text)} | {cell(verdict)} |")
    lines += [
        "",
        "## Numbers (brief item 7)",
        "",
        "No ruling moves a number. `build_draft.py` requires every number of each old span to survive in its new span; the only",
        "number an old span loses is C02's plan version (v0.8 to v0.9, bookkeeping). Numbers the new spans add are dates and times",
        "of rulings, rule, item and departure numbers (PR-0.5, PR-2.2, PR-2.3, PR-5.6, Q1 to Q6, S1 to S10, (22)), v1.2's sha256,",
        "and, in carried texts, the ruled texts' own numbers: Q1's classes and factors (class 2 within a factor 2, class 3 within a",
        "factor 4: v1.2's own tolerances), Q6's class 1 and class 2, S2's \"factor 4\" (PR-2.2's), and the next step's \"about 4 hours\"",
        "and \"round 5\" (the row's). None restates or changes a v1.2 value. v1.2's PR-5.6 quotes no per-round count of the rule's",
        "state; its \"5 of the round's 17 additions\" lies outside every changed span (AMBIGUITY 8). (`build_report.json`,",
        "`numbers_check`.)",
        "",
        "## Considered and left unchanged",
        "",
        "- The header's \"Plan of record ... (v0.5)\": left as v1.1 and v1.2 left it (V12-6: PR-0.7 quotes the plan before its",
        "  alignment; (22) describes the plan's Part 6 in words true of v0.5 and of v0.8).",
        "- The header's **Review record** line (round 1 only), as v1.1's and v1.2's reviews left it.",
        "- PR-0.2's \"written with LD, L0, L1 and L2 in hand\": true after line L1's part 5 (the next step).",
        "- PR-0.3's and PR-8.1's \"the sha256 of the version it was written against\": no ruling touches them.",
        "- PR-5.4 and PR-5.5: unchanged; Q1 to Q4 and Q6 change what PR-5.4 reads through PR-2.2 and PR-2.3, not its text.",
        "- Part 9's \"Added by v1.1\" and \"Carried by v1.2\" paragraphs: history, kept (Part 9 above).",
        "- PR-5.6's rule sentence and (21): unchanged; the next step leaves the rule as it is.",
        "",
        "## Landing collateral (V12-7's lesson: present-tense version statements the prefix finders miss)",
        "",
        "- The scripts: `tmp/reeval/v1_3/script_constants.txt` (the 14 that hold v1.2's sha256, their PREREG_SHA256 and",
        "  PREREG_VERSION lines and every line naming v1.2 or v1.1 as the version they check; part 4's five 2026-12-10 scripts and",
        "  the build, each line naming v1.2 classified HISTORICAL or PRESENT).",
        "- The notes and the evidence directory: `tmp/reeval/v1_3/version_mentions.txt` (every line naming v1.2, or \"the",
        "  pre-registration's current version\", classified PRESENT or HISTORICAL with new text for each PRESENT line).",
        "",
        "## Per-ruling fidelity records",
        "",
        "`build_report.json` holds, per change, the numbers lost (none but C02's v0.8) and added, and, per ruling, each carried",
        "fragment with whether it is in the draft, attributed, and absent from v1.2:",
        "",
        "| Ruling | Fragments | In the draft, attributed, new |",
        "| --- | --- | --- |",
    ]
    for rid, items in fidelity.items():
        ok = all(x["in_draft"] and x["attributed"] and not x["in_v1_2"] for x in items)
        lines.append(f"| {rid} | {len(items)} | {'yes' if ok else 'NO'} |")
    lost = {c: v["lost"] for c, v in num_report.items() if v["lost"]}
    lines += ["", f"Numbers lost per change: {json.dumps(lost)}.", ""]
    CHANGES_MD.write_text("\n".join(lines), encoding="utf-8")


def main() -> int:
    for path, want in ((V12, V12_SHA256), (RULINGS, RULINGS_SHA256), (P4NOTE, P4NOTE_SHA256), (LOG, LOG_SHA256), (PLAN, PLAN_SHA256)):
        got = sha256_bytes(path.read_bytes())
        if got != want:
            raise SystemExit(f"{path} has sha256 {got}, not {want}: refusing")
    v12 = V12.read_text(encoding="utf-8")
    draft = apply_changes(v12, CHANGES, "pre-registration")

    # Fidelity self-check: every ruling's words, derived from the frozen files, are in the draft, attributed, and new.
    expected = derive_expected()
    for rid, mine in MINE.items():
        for fr in mine:
            if norm(fr) not in [norm(x) for x in expected[rid]]:
                raise SystemExit(f"{rid}: the builder's constant differs from the text derived from the frozen files: {fr[:80]!r} not in {expected[rid]!r}")
    ndraft = norm(draft)
    nv12 = norm(v12)
    fidelity = {}
    for rid, items in expected.items():
        fidelity[rid] = [{"fragment": fr, "in_draft": norm(fr) in ndraft, "in_v1_2": norm(fr) in nv12, "attributed": norm(ATTRIB[rid]) in ndraft} for fr in items]
    if not all(x["in_draft"] and x["attributed"] and not x["in_v1_2"] for v in fidelity.values() for x in v):
        raise SystemExit(f"fidelity self-check failed: {json.dumps(fidelity, indent=1)[:3000]}")

    # Numbers check: no number in any changed span moves; the version labels are bookkeeping and listed apart.
    bookkeeping = {"C02": {"0.8": 1}}
    num_report = {}
    moved = []
    for cid, _sec, old, new, *_ in CHANGES:
        n_old, n_new = numbers(old), numbers(new)
        lost = {k: v - n_new.get(k, 0) for k, v in n_old.items() if v > n_new.get(k, 0)}
        lost_unexplained = {k: v for k, v in lost.items() if k not in bookkeeping.get(cid, {})}
        added = {k: v - n_old.get(k, 0) for k, v in n_new.items() if v > n_old.get(k, 0)}
        num_report[cid] = {"lost": lost, "lost_unexplained": lost_unexplained, "added": dict(sorted(added.items()))}
        if lost_unexplained:
            moved.append(cid)
    if moved:
        raise SystemExit(f"a number moved in {moved}: {json.dumps({c: num_report[c] for c in moved})}")

    # A markdown table cell never contains a newline: every table row of the draft is one line.
    for i, line in enumerate(draft.splitlines(), 1):
        if line.startswith("|") and not line.rstrip().endswith("|"):
            raise SystemExit(f"draft line {i}: a table row does not end on its own line")
    # Parentheses balance inside every new span (a carried text joined mid-sentence must not leave one open).
    for cid, _sec, old, new, *_ in CHANGES:
        if (new.count("(") - new.count(")")) != (old.count("(") - old.count(")")):
            raise SystemExit(f"{cid}: the new span changes the parenthesis balance")

    OUT.write_text(draft, encoding="utf-8")
    diff_lines = list(difflib.unified_diff(v12.splitlines(keepends=True), draft.splitlines(keepends=True), "preregistration_phase1.md (v1.2, sha256 0058f770...)", "preregistration_phase1_v1_3_DRAFT.md", n=1))
    DIFF.write_text("".join(diff_lines), encoding="utf-8")

    # The plan.
    plan = PLAN.read_text(encoding="utf-8")
    plan_applied = apply_changes(plan, PLAN_CHANGES, "plan")
    PLAN_APPLIED.write_text(plan_applied, encoding="utf-8")
    plan_md = [
        "# Plan v0.9: the changes pre-registration v1.3 forces (draft, lane D3)",
        "",
        "Written by the v1.3 drafter (brief `tmp/reeval/briefs/PREREG_V1_3_DRAFT.md`) by `tmp/reeval/v1_3/build_draft.py`. The",
        "plan is `" + PLAN_REL + "`, v0.8, sha256 `" + PLAN_SHA256 + "`",
        "(frozen copy `tmp/reeval/v1_3/frozen/plan_v0_8.md`). Each old text below occurs exactly once in v0.8 (the builder stops",
        "otherwise); the changes apply in order (P01 to P04 on the status line, P05 in Part 6, P06 after Part 14.7), and undoing",
        "them gives v0.8 back byte for byte (`build_report.json`, `plan`). `plan_v0_9_APPLIED.md` is v0.8 with them applied, the",
        "fill-ins unfilled: `" + FILL_DATE + "` (the landing date), `" + FILL_SHA + "` (v1.3's sha256) and `" + FILL_RECORD + "` (the",
        "fidelity review's record, for example `reports/2026-12-03_lmu-skill-reevaluation/validation/prereg_v1_3_record.md`). The",
        "plan's Part numbering was checked first: Parts 1 to 13 with 5A, Part 14.1 to 14.7, Appendix A; Part 6 is line L1's, Part 10",
        "line L5's, Part 4.2 the phases. Nothing else in the plan changes.",
        "",
    ]
    for pid, section, old, new, reason in PLAN_CHANGES:
        plan_md += [f"## {pid} -- {section}", "", f"Why: {reason}", "", "Old (v0.8):", "", "```text", old.rstrip("\n"), "```", "", "New (v0.9):", "", "```text", new.rstrip("\n"), "```", ""]
    plan_md += [
        "## Considered and left unchanged",
        "",
        "- Part 4.2's phases (\"L2 practices + gaps -> L5 pre-registration (after L2's test rulings)\", L1 in Phase 1): the next step",
        "  keeps L5's pre-registration after line L1 (after its part 5) and after L2's test rulings; no departure, no change.",
        "- Part 10's \"L5's own file is written in Phase 2, with those results in hand\": line L1's results are in hand after part 5,",
        "  the coverage reported as a limit; unchanged.",
        "- Part 1.2's \"computed by that rule from L1's catalog and recorded in L5's pre-registration before any T1.2 result is",
        "  read\" and its E5 row: Q1 to Q6 and S1 to S10 refine the pre-registration's own rules (PR-0.7 (3), (5)); unchanged.",
        "- Part 6's eligibility and claim discipline: S1 to S10 read PR-5.1 and PR-5.6, which the plan defers to; unchanged.",
        "- Part 14.7 (\"with line L1's part 4 snowballing under it before L5's pre-registration is written\"): the record of v1.2 and of",
        "  the 2026-12-08 ruling's sequencing, true as written; Part 14.8 records that the 2026-12-10 ruling amends it.",
        "- Part 10's T3.5 (\"scored by hit rate against the majority class\"): L5's own forecasts, consistent with Q2; unchanged.",
        "- Part 13 (Q1 to Q7): the rulings of 2026-12-10 resolve none of its questions (their items Q1 to Q6 are another list).",
        "- Part 14.6 and 14.7: records of v1.1 and v1.2, kept as written.",
        "",
    ]
    PLAN_MD.write_text("\n".join(plan_md), encoding="utf-8")

    LOG_ROW.write_text(
        "Draft of the log's push row for v1.3 (reports/2026-12-03_lmu-skill-reevaluation/preregistration_phase1_log.md), in the\n"
        "style of v1.2's \"2026-12-10 (push)\" row. Fill-ins: {DATE}, {V1_3_SHA256}, {N_SCRIPTS} (14 expected: script_constants.txt),\n"
        "{V1_3_RECORD} and {V1_3_REVIEW_DIR} (for example validation/prereg_v1_3_record.md and validation/prereg-v1_3-review/),\n"
        "and {PART5_STATUS}: whether line L1's part 5 started before the push, for example \"Line L1's part 5 had not started when\n"
        "v1.3 was pushed.\" or, as v1.2's row has it, \"Line L1's part 5 started at <UTC> under v1.3 as installed in the worktree at\n"
        "<UTC>, before this push; ...\". The row is one line (a markdown table cell never contains a newline). Every count and value\n"
        "it names was checked against its file (CHECKS below).\n\n" + LOG_ROW_TEXT + "\n\n"
        "CHECKS (each claim of the row, and where it was verified, 2026-12-11):\n"
        "- the carried rulings, item by item: CHANGES.md's table (C05 to C19) and the four rows of " + T + " in the log;\n"
        "- \"PES determinable in 17 of 24 cells either way, a different 17\": l1/determinability.json, review4_counts_both_ways.determinable_cells\n"
        "  {as_delivered 17, as_edited 17}; RULINGS_NEEDED.txt's opening paragraph (\"also 17 determinable, a different 17\");\n"
        "- \"rounds 1 to 4 adding 60, 172, 104 and 5 eligible sources, 57, 144, 102 and 4 of them bearing on E5 or PES\" and\n"
        "  \"4,545 ... as edited and 4,551 as delivered\": l1/determinability.json, review4_counts_both_ways.stopping_rule_both_ways\n"
        "  (as_delivered and as_edited: the same additions; kept_never_sought 4551 and 4545); l1/prisma.json, stopping_rule.summary;\n"
        "- \"NOT MET either way\": the same, state NOT MET in both; the log's next-step row (\"after part 4 reported PR-5.6 NOT MET\");\n"
        "- Zhang's R2 \"0.028192 as edited and 0.047989 as delivered\" and \"+0.0027\": RULINGS_NEEDED.txt, Q2 (A, B and A's Why);\n"
        "- Feng et al.'s \"t of 1.2\" with a lower bound not above 0 and Wolff and Echterling's above 0: RULINGS_NEEDED.txt's opening\n"
        "  paragraph (\"h 3, 5 and 10 one value (Wolff and Echterling), its lower bound above 0\") and Q1's D (\"Feng et al.'s t of 1.2,\n"
        "  its one-sided lower bound not above 0: C4-13\"); the log rows of " + T + " (\"whether Feng et al.'s and Wolff and Echterling's\n"
        "  one-sided lower bounds lie above 0\");\n"
        "- \"R5's three medians in both orders\": RULINGS_NEEDED.txt, Q4 (Pallavi's, Upadhyay's and Becker and Leschinski's), as v1.2's row;\n"
        "- \"no study cell beyond those the v1.1 row lists\": tmp/reeval/RUNNING_LOG.md from v1.2's merge (2026-12-10T15:53:23Z) to\n"
        "  session 7's start lists only line L1's part 4 (literature), its two review lanes and editor, the rulings and the handoff;\n"
        "- \"part 4's five scripts of 2026-12-10 hold no sha256: four check it through ... check_prereg, and the fifth ... is imported\n"
        "  only by scripts that do\": a grep of the five (part4_edits, part4_tools, review4_edits and review4_scenarios call\n"
        "  C.check_prereg(), C being l1_common loaded by path; part4_common, a library, calls none and is imported by the build and\n"
        "  those tools); COMMON_RULES_S7.md; script_constants.txt (part B);\n"
        "- \"PR-0.7 gains (22)\", \"Part 9 is unchanged\", \"No number moves\": CHANGES.md and build_report.json;\n"
        "- the C3-16 sentence: CHANGES.md, \"Part 9\" (RULINGS_NEEDED.txt's last paragraph lists the own-ticker values).\n",
        encoding="utf-8",
    )

    # new_text.txt: every new or changed line (the draft's added diff lines, the plan's new texts, the log row, the scripts'
    # new texts and the version mentions' new texts), for the spelling check.
    added = [ln[1:].rstrip("\n") for ln in diff_lines if ln.startswith("+") and not ln.startswith("+++")]
    script_new = []
    if SCRIPT_EDITS.is_file():
        se = json.loads(SCRIPT_EDITS.read_text(encoding="utf-8"))
        script_new = [f"{e['path']}: {e['new']}" for e in se.get("edits", []) if e.get("new")]
    mention_new = []
    if MENTIONS.is_file():
        mj = json.loads(MENTIONS.read_text(encoding="utf-8"))
        mention_new = [f"{m['path']}:{m['line']}: {m['new']}" for m in mj.get("mentions", []) if m.get("new")]
    nt = ["# new_text.txt -- every new or changed line (v1.3 draft, plan v0.9 changes, log row, script texts, version-mention texts)", "", "## The draft's added lines (diff from v1.2)", ""]
    nt += added + ["", "## The plan's new texts", ""]
    for pid, _s, old, new, _r in PLAN_CHANGES:
        old_lines = set(old.splitlines())
        nt += [f"[{pid}]"] + [ln for ln in new.splitlines() if ln not in old_lines] + [""]
    nt += ["## The log row", "", LOG_ROW_TEXT, "", "## The scripts' new texts (script_constants.txt)", ""] + script_new
    nt += ["", "## The version mentions' new texts (version_mentions.txt)", ""] + mention_new + [""]
    NEW_TEXT.write_text("\n".join(nt), encoding="utf-8")

    spell_path = HERE / "spelling_check.txt"
    if spell_path.is_file():
        spelling = "The American-spelling check on `new_text.txt` (`spelling_check.txt`, with a control that finds four British forms) reports " + spell_path.read_text(encoding="utf-8").strip().splitlines()[-1].strip() + "."
    else:
        spelling = "The American-spelling check runs on `new_text.txt` after this build (`spelling_check.txt`)."
    write_changes_md(num_report, fidelity, spelling)

    draft_sha = sha256_bytes(OUT.read_bytes())
    report = {
        "generated_utc": time.strftime("%Y-%m-%dT%H:%M:%SZ", time.gmtime()),
        "script": {"path": "tmp/reeval/v1_3/build_draft.py", "sha256": sha256_bytes(Path(__file__).read_bytes())},
        "inputs": {"v1_2": V12_SHA256, "rulings_needed": RULINGS_SHA256, "proposed_prereg_note_part4": P4NOTE_SHA256, "log": LOG_SHA256, "plan_v0_8": PLAN_SHA256},
        "draft": {"path": "tmp/reeval/v1_3/preregistration_phase1_v1_3_DRAFT.md", "sha256": draft_sha, "lines": draft.count("\n"), "note": "a DRAFT: v1.3's sha256 is fixed only after the fidelity review"},
        "changes": len(CHANGES),
        "inversion_gives_v1_2": True,
        "fidelity_self_check": fidelity,
        "numbers_check": {"moved": moved, "bookkeeping_allowed": bookkeeping, "per_change": num_report},
        "plan": {"changes": len(PLAN_CHANGES), "inversion_gives_v0_8": True, "applied_sha256": sha256_bytes(PLAN_APPLIED.read_bytes())},
        "diff_added_lines": len(added),
        "python": sys.version,
    }
    REPORT.write_text(json.dumps(report, indent=1, ensure_ascii=False) + "\n", encoding="utf-8")
    print(json.dumps({"changes": len(CHANGES), "inversion": True, "fidelity": "ok", "rulings": len(fidelity), "numbers_moved": moved, "plan_changes": len(PLAN_CHANGES), "draft_sha256": draft_sha, "lines": draft.count("\n")}))
    return 0


if __name__ == "__main__":
    sys.exit(main())
