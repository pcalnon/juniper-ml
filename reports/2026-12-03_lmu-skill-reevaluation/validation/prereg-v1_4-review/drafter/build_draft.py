#!/usr/bin/env python3
"""Build the Phase-1 pre-registration's v1.4 DRAFT from v1.3 by exact, listed replacements, and the plan's v0.10 changes.

Project: juniper-ml
Sub-Project: LMU skill-study reevaluation arc -- Phase-1 pre-registration v1.4 (draft), lane D4
Application: scratch builder for the v1.4 drafter (tmp/reeval/v1_4/; not a util/ script)
Author: Paul Calnon
Version: 0.1.0
License: MIT License
Created: 2026-12-12
Status: DRAFT scratch, written under the brief tmp/reeval/briefs/PREREG_V1_4_DRAFT.md
Retire when: RETAINED (the change list is the record of what v1.4 moves)
Related: tmp/reeval/v1_4/frozen/ (v1.3 05304d7e..., its log af2fe356..., RULINGS_NEEDED.txt ddd307fd...,
         proposed_prereg_note_part5.txt ce04d7bd..., plan v0.9 c96f244e...), tmp/reeval/v1_3/build_draft.py (the model),
         tmp/reeval/v1_4/script_constants.py (script_edits.json), tmp/reeval/v1_4/version_mentions.py

Every change is (id, section, old, new, ruling, post hoc, notes). Each `old` must occur exactly once in the text it is
applied to; changes apply in order. The builder then undoes every change in reverse order and requires the result to
equal v1.3 byte for byte, which proves that no byte outside the listed spans moved (v1.3's British spellings outside
them included). It also checks, from the frozen RULINGS_NEEDED.txt and the log themselves, that each ruling's chosen
candidate text appears in the draft word for word up to the adaptations and reconciliations CHANGES.md records,
attributed and absent from v1.3 (fidelity self-check), that the log's rows name the candidates carried (choice check),
and that no number of any changed span moves (numbers check). The plan's changes are applied to the frozen plan v0.9
the same way.

Outputs (this directory): preregistration_phase1_v1_4_DRAFT.md, v1_3_to_v1_4_DRAFT.diff, CHANGES.md, plan_v0_10.md,
plan_v0_10_APPLIED.md (the plan with the changes applied, fill-ins unfilled), log_row.txt, new_text.txt (every new or
changed line, for the spelling check), build_report.json.

    PYTHONDONTWRITEBYTECODE=1 /opt/miniforge3/envs/JuniperCascor1/bin/python -B tmp/reeval/v1_4/build_draft.py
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
V13 = FROZEN / "prereg_v1_3.md"
V13_SHA256 = "05304d7e9b6e471806c21810c4016af0f034219266483d5d8620d4faf69c859b"
V12_SHA256 = "0058f7707d827d9c2897017e100d0f00a71f18707eb19877bc15fc1926800fb7"
V11_SHA256 = "705b5d9e6f39e8851c62e477bc611dd331ff22108c1301ffb6090b83b13bcf2d"
V10_SHA256 = "8f1612320afbaa089b0b53ef1fe1ab3e5683ddc86a1236b2d9f50483c57e44ba"
RULINGS = FROZEN / "RULINGS_NEEDED.txt"
RULINGS_SHA256 = "ddd307fd75fee6dfd3317cea3d3d032335d229a13cca2e381de19e8fca2c7913"
P5NOTE = FROZEN / "proposed_prereg_note_part5.txt"
P5NOTE_SHA256 = "ce04d7bd04fb42c4ae39d5a0a9ee2426914d7f93fa95e007f9d7416bcfad4f67"
LOG = FROZEN / "prereg_log.md"
LOG_SHA256 = "af2fe356ce3b4d42421497234d11cadebdc681814e16a89af28491bacfcd8de2"
PLAN = FROZEN / "plan_v0_9.md"
PLAN_SHA256 = "c96f244e8146a53c977b43f8f263aa5163613671ab7a86c934c074a40a19ac27"
SCRIPT_EDITS = HERE / "script_edits.json"
MENTIONS = HERE / "version_mentions.json"

OUT = HERE / "preregistration_phase1_v1_4_DRAFT.md"
DIFF = HERE / "v1_3_to_v1_4_DRAFT.diff"
CHANGES_MD = HERE / "CHANGES.md"
PLAN_MD = HERE / "plan_v0_10.md"
PLAN_APPLIED = HERE / "plan_v0_10_APPLIED.md"
LOG_ROW = HERE / "log_row.txt"
NEW_TEXT = HERE / "new_text.txt"
REPORT = HERE / "build_report.json"

T = "2026-12-11T22:32:51Z"
T_V13 = "2026-12-10T22:53:54Z"
T_R12 = "2026-12-08T04:30:09Z"
NBSP = "\u00a0"
NOTE_L1 = "notes/JUNIPER_2026-12-03_JUNIPER-RECURRENCE_LMU-AND-EQUITIES-FORECASTING-LITERATURE-REVIEW.md"
REEVAL = "reports/2026-12-03_lmu-skill-reevaluation"
RULINGS_REL = REEVAL + "/validation/prereg-v1_4-rulings/RULINGS_NEEDED.txt"
P5NOTE_REL = REEVAL + "/validation/prereg-v1_4-rulings/proposed_prereg_note_part5.txt"
LOG_REL = REEVAL + "/preregistration_phase1_log.md"
PLAN_REL = "notes/JUNIPER_2026-12-03_JUNIPER-RECURRENCE_LMU-SKILL-STUDY-REEVALUATION-PLAN.md"
PH = "post hoc: PR-0.5"


def att(label: str) -> str:
    """The attribution every carried ruling text ends with, as v1.3's "(ruling Q2 of ..., post hoc: PR-0.5)"."""
    return f"(ruling {label} of {T}, {PH})"


PROTECT = re.compile(r"rulings? [A-Z]\d+(?: and [A-Z]\d+)? of 2026-12-1[01]T\d\d:\d\d:\d\dZ, post hoc: PR-0\.5")


def wrap(text: str, first: str = "    ", rest: str = "    ", width: int = 118) -> str:
    """Wrap one paragraph as v1.3 wraps (about 118 columns), never inside a ruling's attribution."""
    protected = PROTECT.sub(lambda m: m.group(0).replace(" ", NBSP), text)
    lines = textwrap.wrap(protected, width=width, initial_indent=first, subsequent_indent=rest, break_long_words=False, break_on_hyphens=False)
    return "\n".join(lines).replace(NBSP, " ")


# ---------------------------------------------------------------------------------------------------------------------
# The carried words: the chosen candidates' texts in the frozen RULINGS_NEEDED.txt (R1 B, R2 B, R3 A, R4 B, A1 A, A2 A).
# derive_expected() derives each from the file itself and requires it in the draft. A3 to A5 have no text.
# ---------------------------------------------------------------------------------------------------------------------
R1 = ("a ticker's own past predicting its return is own-ticker whatever the instrument (a stock, an index, a fund), and an "
      "index's own past is market-wide as well")
R2A = "The membership of the cross-section a predictor is computed from is not an estimate"
R2_JOIN = "the input depends on"  # replaces the Text's "under R7 (ii)": v1.3's R7 sentence does not number its conditions
R2_RECON = "however chosen"  # RECONCILIATION with Q5's "a filter, screen or normalization estimated over the sample"
R2 = R2A + " " + R2_JOIN + ", " + R2_RECON
R3 = ("Where the source shows neither the training data's mean sign nor its majority class, no constant forecast's hit rate "
      "is p0 and the hit rate is not mapped")
R4_RECON = "Class 0's stocks are"  # RECONCILIATION: replaces the Text's "class 0 is" (v1.3's class 0 keeps its other words)
R4B = ("a large-capitalization index's full membership over time or the broad universe's large-capitalization segment; a "
       "chosen subset of them is individual stocks of any universe (class 2")
R4 = R4_RECON + " " + R4B
A1 = (", or by a metadata query before its round is called complete, both times recorded and the outside count labeled "
      "an approximation")
A2 = "A rule whose parameters the source does not state is not shown fixed before the evaluation data"

KINDS_OLD = "  another on a date; market-wide, predictors of the market's or an index's return; a specification enters every kind\n"
KINDS_NEW = wrap("another on a date; market-wide, predictors of the market's or an index's return; " + R1 + " " + att("R1")
                 + "; a specification enters every kind", "  ", "  ") + "\n"
R4_SENTENCE = R4 + "; " + att("R4")[1:] + "."
HIT_OLD = "    times SESOI_U2,1;\n"
HIT_NEW = "    times SESOI_U2,1.\n" + wrap(R3 + " " + att("R3") + ";") + "\n"
S10_OLD = "    logged at the time of its query (ruling S10 of 2026-12-10T22:53:54Z, post hoc: PR-0.5);\n"
S10_NEW = wrap("logged at the time of its query (ruling S10 of 2026-12-10T22:53:54Z, post hoc: PR-0.5)" + A1 + " " + att("A1") + ";") + "\n"

ADAPT_PREFIX = "the locator prefix of the Text (where to place it, not words to carry) dropped"

V13_LINE6 = (
    "**Version**: v1.3 -- the Phase-1 pre-registration of record: v1.2 (v1.1 (v1.0, after review round 1 (three lanes) and a second look "
    "(two lanes), pushed 2026-12-03, amended by the Overtoad's rulings of 2026-12-04T01:35:00Z, 07:21:04Z and 2026-12-05T10:01:10Z and "
    "checked by a one-lane fidelity review, pushed 2026-12-07) amended by the Overtoad's rulings of 2026-12-08T04:30:09Z (R1 to R12, and "
    "PR-5.6's stopping rule scoped) and checked by a one-lane fidelity review, pushed 2026-12-10) amended by the Overtoad's rulings of "
    "2026-12-10T22:53:54Z (items Q1 to Q6 and S1 to S10 of the candidate texts ruled on, and line L1's next step), verbatim in the log "
    "(Part 10), and checked by a one-lane fidelity review; it binds from its push (PR-0.3, PR-0.5)."
)
V14_LINE6 = (
    "**Version**: v1.4 -- the Phase-1 pre-registration of record: v1.3 (v1.2 (v1.1 (v1.0, after review round 1 (three lanes) and a second "
    "look (two lanes), pushed 2026-12-03, amended by the Overtoad's rulings of 2026-12-04T01:35:00Z, 07:21:04Z and 2026-12-05T10:01:10Z "
    "and checked by a one-lane fidelity review, pushed 2026-12-07) amended by the Overtoad's rulings of 2026-12-08T04:30:09Z (R1 to R12, "
    "and PR-5.6's stopping rule scoped) and checked by a one-lane fidelity review, pushed 2026-12-10) amended by the Overtoad's rulings of "
    "2026-12-10T22:53:54Z (items Q1 to Q6 and S1 to S10 of the candidate texts ruled on, and line L1's next step) and checked by a "
    "one-lane fidelity review, pushed 2026-12-11) amended by the Overtoad's rulings of " + T + " (items R1 to R4 and A1 to A5 of the "
    "candidate texts ruled on), verbatim in the log (Part 10), and checked by a one-lane fidelity review; it binds from its push "
    "(PR-0.3, PR-0.5)."
)
OWNER_OLD = (
    "The rulings of 2026-12-04, 2026-12-05, 2026-12-08 and 2026-12-10 that this version carries are verbatim in the log, "
    "`preregistration_phase1_log.md` (Part 10), and the candidate texts ruled on at 2026-12-08T04:30:09Z and 2026-12-10T22:53:54Z, whose "
    "words it carries, in `" + REEVAL + "/validation/prereg-v1_2-rulings/RULINGS_NEEDED.txt` and in `" + REEVAL
    + "/validation/prereg-v1_3-rulings/RULINGS_NEEDED.txt` (its items Q1 to Q6 and S1 to S10, labels distinct from the plan's Part 13 "
    "questions and from PR-5.2's grades S1 to S5), with part 4's texts for S1 to S10 beside it in `proposed_prereg_note_part4.txt`."
)
OWNER_LABELS = "labels distinct from the rulings R1 to R12 of " + T_R12  # DERIVED
OWNER_NEW = (
    "The rulings of 2026-12-04, 2026-12-05, 2026-12-08, 2026-12-10 and 2026-12-11 that this version carries are verbatim in the log, "
    "`preregistration_phase1_log.md` (Part 10), and the candidate texts ruled on at 2026-12-08T04:30:09Z, 2026-12-10T22:53:54Z and " + T
    + ", whose words it carries, in `" + REEVAL + "/validation/prereg-v1_2-rulings/RULINGS_NEEDED.txt`, in `" + REEVAL
    + "/validation/prereg-v1_3-rulings/RULINGS_NEEDED.txt` (its items Q1 to Q6 and S1 to S10, labels distinct from the plan's Part 13 "
    "questions and from PR-5.2's grades S1 to S5), with part 4's texts for S1 to S10 beside it in `proposed_prereg_note_part4.txt`, and in `"
    + RULINGS_REL + "` (its items R1 to R4 and A1 to A5, " + OWNER_LABELS + ")."
)

# (id, section, old, new, ruling, post hoc, notes)
CHANGES: list[tuple[str, str, str, str, str, str, str]] = [
    (
        "C01", "Header: version line", V13_LINE6, V14_LINE6,
        "Brief item 4 (the version line); PR-0.5 (a change after the push is a new version)", "no (records the version)",
        "v1.3's own description is nested as v1.3 nested v1.2's (pushed 2026-12-11: the log's \"2026-12-11 (push)\" row; juniper-ml#2934, merged "
        "2026-12-11T13:32:13Z). \"items R1 to R4 and A1 to A5 of the candidate texts ruled on\" follows v1.3's \"items Q1 to Q6 and S1 to S10 of the "
        "candidate texts ruled on\"; the time stamp and C03's clause tell these R1 to R4 from v1.2's R1 to R12 named in the same line. The rest of "
        "the line (PR-1.3 ratified; each post hoc change labeled where made) stays true and is unchanged.",
    ),
    (
        "C02", "Header: sha256 line",
        "in the plan's v0.9 and in the arc's running log (`tmp/reeval/RUNNING_LOG.md`). v1.0's sha256 was `" + V10_SHA256 + "`, v1.1's `"
        + V11_SHA256 + "`, and v1.2's `" + V12_SHA256 + "`.",
        "in the plan's v0.10 and in the arc's running log (`tmp/reeval/RUNNING_LOG.md`). v1.0's sha256 was `" + V10_SHA256 + "`, v1.1's `"
        + V11_SHA256 + "`, v1.2's `" + V12_SHA256 + "`, and v1.3's `" + V13_SHA256 + "`.",
        "Brief item 4 (v1.4's own sha256 cannot appear in its bytes: where it is recorded, with the plan's v0.10; v1.3's beside v1.2's, v1.1's and "
        "v1.0's)", "no",
        "\"recorded outside them as v1.0's was\", the sidecar and \"this version's row of the log\" kept: still true.",
    ),
    (
        "C03", "Header: owner rulings", OWNER_OLD, OWNER_NEW,
        "Brief item 4 (the owner-rulings line, 2026-12-11 added); names where R1 to R4's and A1 and A2's words come from", "no",
        "DERIVED (for the fidelity review): the clause \"" + OWNER_LABELS + "\", in v1.3's style (its clause telling Q1 to Q6 and S1 to S10 apart "
        "from the plan's Part 13 and PR-5.2's grades). PR-2.2 now holds both \"(ruling R4 of " + T_R12 + ", ...)\" (the nearest-horizon tie-break) "
        "and \"(...; ruling R4 of " + T + ", ...)\" (class 0), and PR-5.2 both \"ruling R2 of " + T_R12 + "\" and \"ruling R2 of " + T + "\": the "
        "time stamp separates each pair, as COMMON_RULES_S8.md asks (\"Cite each with its time\"). proposed_prereg_note_part5.txt is not named "
        "here: v1.4 carries none of its words (A1's text is RULINGS_NEEDED.txt's candidate A, ending \"both times recorded and the outside count "
        "labeled an approximation\", where p5-a's ends \"with both times recorded\"), and the A5 readings it records carry no text.",
    ),
    (
        "C04", "PR-2.2, the signal kinds (R1)", KINDS_OLD, KINDS_NEW,
        "R1 of " + T + " (\"Both B (as delivered)\"): candidate B's Text", "yes (" + PH + ")",
        "ADAPTATION: " + ADAPT_PREFIX + " (\"PR-2.2: \"); the Text's final period becomes the attribution; joined into the kinds' parenthesis as a "
        "semicolon-separated clause right after the market-wide definition (where v1.3 defines the kinds: brief item 1), before v1.3's \"a "
        "specification enters every kind its predictors belong to\", of which R1's \"as well\" is an instance; first letter kept lower case "
        "(mid-list). Line 426 is rewrapped into three lines; v1.3's words in it are unchanged and it holds no British form. No reconciliation: "
        "v1.3's own-ticker definition already says \"a ticker's own past predicting its return\" (not \"a stock's\"), the words candidate B reads "
        "(\"PR-2.2's 'a ticker's own past'\"), and its market-wide definition (\"predictors of the market's or an index's return\") holds an "
        "index's own past. protocol.md section 1's narrower \"a stock's own past\" yields to the pre-registration by its own clause (\"where it "
        "seems to differ, the pre-registration governs\"). Each kind's floor (T1.2's single-ticker in-span arm for own-ticker) is unchanged "
        "(AMBIGUITY 2).",
    ),
    (
        "C05", "PR-2.2, setting distance (R4, after Q6's sentence)",
        "    later data is graded by S3 as well (ruling Q6 of 2026-12-10T22:53:54Z, post hoc: PR-0.5).\n",
        "    later data is graded by S3 as well (ruling Q6 of 2026-12-10T22:53:54Z, post hoc: PR-0.5).\n" + wrap(R4_SENTENCE) + "\n",
        "R4 of " + T + " (\"R3 A, R4 B\"): candidate B's Text", "yes (" + PH + ")",
        "RECONCILIATION: the Text's \"class 0 is\" becomes \"Class 0's stocks are\": read literally, \"class 0 is a large-capitalization index's full "
        "membership over time or the broad universe's large-capitalization segment\" would be a second definition of class 0 beside v1.3's \"class "
        "0, individual US large-capitalisation stocks at a horizon within a factor 2 of h, sample overlapping 2005 to 2026\", dropping its US, "
        "horizon and sample conditions; saying which stocks are class 0's makes both hold (class 0's stocks are US large caps by v1.3's words, and "
        "of those only the two sets R4 names; the horizon and sample conditions stand). ADAPTATIONS: " + ADAPT_PREFIX + " (\"PR-2.2: \"); the "
        "Text's \"(class 2)\" and the attribution share one parenthesis, \"(class 2; ruling R4 of " + T + ", post hoc: PR-0.5)\", as v1.3 joined "
        "\"(fitted or population: PR-2.3; ruling Q3 of ...)\"; placed after Q6's sentence (\"where its Q6 sentence on a chosen subset sits\": "
        "brief item 1), which gives \"the broad universe\" its referent (Q6: class 1's \"all US stocks\" is \"the broad universe itself\"), on its "
        "own lines (the class list's lines, which hold v1.3's British \"capitalisation\", are not touched). No conflict with Q6's sentence, whose \"a chosen "
        "subset is individual stocks of any universe (class 2)\" R4 extends to class 0, or with Q1's \"class 0 or 1 holds only for a cross-section "
        "shown to be individual stocks of that class's universe\" (class 0's universe is now R4's two sets). NOT CARRIED: \"like entries coded "
        "alike\" (the log row's words, the item's \"Either way, code like entries alike\"): candidate B's Text does not carry it (brief item 1); a "
        "rule reaches every entry it describes, and the coding of like entries is the catalog re-edit's (handoff item 1 (b)).",
    ),
    (
        "C06", "PR-2.3, a directional hit rate (R3)", HIT_OLD, HIT_NEW,
        "R3 of " + T + " (\"R3 A, R4 B\"): candidate A's Text", "yes (" + PH + ")",
        "ADAPTATION: " + ADAPT_PREFIX + " (\"PR-2.3 (Q2): \"); first letter capitalized; a new sentence at the end of the hit-rate item, beside "
        "Q2's text (brief item 1): v1.3's \"; otherwise it is not mapped: on the study's drifting target ... forty times SESOI_U2,1\" ends with a "
        "period and the item's \";\" moves to the end of the new sentence. Placed after the item's example, not after Q2's attribution: there, "
        "v1.3's next words \"otherwise it is not mapped\" would follow R3's \"where ... the hit rate is not mapped\" and read as its \"otherwise\", "
        "where they answer the item's \"only if\". The Text's own words (\"no constant forecast's hit rate is p0\") keep it to Q2's p0 route, the "
        "locator's \"(Q2)\" (AMBIGUITY 1: a hit rate on a target the source demeaned needs no p0). No reconciliation: v1.3's Q2 text makes p0 the "
        "hit rate of \"the constant a no-skill model fitted to the training data forecasts\" and ends \"otherwise it is not mapped\" (the item's own "
        "reason); R3 says what follows when the source shows neither the training sign nor the majority class.",
    ),
    (
        "C07", "PR-5.1, eligibility (A2, after S1)",
        "  out-of-sample evaluation (ruling S1 of 2026-12-10T22:53:54Z, post hoc: PR-0.5).\n- **PR-5.2 RQ9's screen.**",
        "  out-of-sample evaluation (ruling S1 of 2026-12-10T22:53:54Z, post hoc: PR-0.5).\n" + wrap(A2 + " " + att("A2") + ".", "  ", "  ")
        + "\n- **PR-5.2 RQ9's screen.**",
        "A2 of " + T + " (\"Adopt all recommended\"): candidate A's text", "yes (" + PH + ")",
        "ADAPTATION: " + ADAPT_PREFIX + " (\"PR-5.1 (S1): \"); first letter capitalized; placed after ruling S1's sentence, which it reads (the "
        "locator's \"(S1)\"; v1.3 carries S1 in PR-5.1: brief item 2), on its own lines. No conflict: S1 makes \"a rule fixed before the evaluation "
        "data, with no parameter estimated or chosen on them\" an out-of-sample evaluation; A2 says when that fixing is not shown. \"S1\" here is "
        "ruling S1 of " + T_V13 + ", not PR-5.2's grade S1.",
    ),
    (
        "C08", "PR-5.2, S2 (R2, after Q5)",
        "    (ruling Q5 of 2026-12-10T22:53:54Z, post hoc: PR-0.5).\n",
        "    (ruling Q5 of 2026-12-10T22:53:54Z, post hoc: PR-0.5).\n" + wrap(R2 + " " + att("R2") + ".") + "\n",
        "R2 of " + T + " (\"Both B (as delivered)\"): candidate B's Text", "yes (" + PH + ")",
        "ADAPTATION: " + ADAPT_PREFIX + " (\"PR-5.2, S2: \"); first letter capitalized; the Text's \"is not an estimate under R7 (ii)\" becomes \"is "
        "not an estimate the input depends on\", as v1.3 adapted Q5's \"under (ii)\" (its C11): v1.3's R7 sentence numbers no conditions "
        "(protocol_part4.md P4-4 does: (ii), any estimate the input depends on), and \"R7\" bare would read as R7 of 2026-12-11 or of 2026-12-08; "
        "\"the input\" is the predictor, as S2 calls what it grades, and the words mirror Q5's \"an estimate the input depends on\". Placed beside "
        "Q5's text (brief item 1). RECONCILIATION: \", however chosen\" added. Q5 makes \"a filter, screen or normalization estimated over the "
        "sample\" an estimate the input depends on, and protocol_part5.md P5-1 reads that screen as including \"a universe screen on a "
        "sample-wide statistic\" (RULINGS_NEEDED.txt R2's A: the reason it graded Babiak et al. and Almeida et al. UNCLEAR); a membership chosen by "
        "such a screen would then be an estimate by Q5 and not one by R2. Candidate B's own reason decides the overlap (\"a predictor's "
        "cross-section membership is graded nowhere (S3 grades the evaluated universe, an index here)\"), so the two words make R2 the specific "
        "rule beside Q5's general one, as Q5's affine exception is; Q5 keeps every filter, screen or normalization of an input's values.",
    ),
    (
        "C09", "PR-5.6, complete within its stated keyword filters (A1, joined to S10)", S10_OLD, S10_NEW,
        "A1 of " + T + " (\"Adopt all recommended\"): candidate A's text", "yes (" + PH + ")",
        "ADAPTATION: the Text begins \"PR-5.6 (S10): ... logged at the time of its query,\": its ellipsis stands for v1.3's S10 sentence up to "
        "those words, which stay, with S10's attribution after them; A1's new words (from \", or by a metadata query\") follow S10's attribution "
        "and end with A1's own; the sub-bullet's \";\" stays at the end. Line 858 is rewrapped into two lines (no British form in it). No "
        "conflict with v1.3's \"the citers outside the filter left unscreened\": they stay unscreened, their count may now be taken by a later "
        "metadata query, both times recorded.",
    ),
]

# ---------------------------------------------------------------------------------------------------------------------
# The plan's v0.10 changes forced by v1.4: (id, section, old, new, reason). Fill-ins the orchestrator makes at landing.
# ---------------------------------------------------------------------------------------------------------------------
FILL_DATE = "{DATE}"
FILL_SHA = "{V1_4_SHA256}"
FILL_RECORD = "{V1_4_RECORD}"
PART_14_9 = (
    "### 14.9 The Phase-1 pre-registration v1.4 (v0.10, " + FILL_DATE + ")\n\n"
    + wrap(
        "`reports/2026-12-03_lmu-skill-reevaluation/preregistration_phase1.md` v1.4, sha256 `" + FILL_SHA + "`, after a one-lane "
        "fidelity review (`" + FILL_RECORD + "`), replaces v1.3 (sha256 `" + V13_SHA256 + "`, Part 14.8), frozen as "
        "`reports/2026-12-03_lmu-skill-reevaluation/validation/frozen/prereg_v1_3.md`. It carries the Overtoad's rulings of "
        + T + " logged in `reports/2026-12-03_lmu-skill-reevaluation/preregistration_phase1_log.md`, asked after line L1's "
        "part 5 and its result review with the candidate texts whose words it carries "
        "(`reports/2026-12-03_lmu-skill-reevaluation/validation/prereg-v1_4-rulings/RULINGS_NEEDED.txt`, its items R1 to R4 "
        "and A1 to A5, not the pre-registration's rulings R1 to R12 of " + T_R12 + "): before any PES value, a ticker's own "
        "past predicting its return own-ticker whatever the instrument, an index's own past market-wide as well (R1), and the "
        "membership of the cross-section a predictor is computed from no estimate the input depends on (R2); before any E5 "
        "verdict too, a hit rate not mapped where the source shows neither the training data's mean sign nor its majority "
        "class (R3), and class 0's stocks a large-capitalization index's full membership over time or the broad universe's "
        "large-capitalization segment, a chosen subset of them individual stocks of any universe (R4); and the stopping "
        "rule's accounting (A1, a keyword-filtered set's count of all its citers taken by a later metadata query, both times "
        "recorded and the outside count an approximation; A2, a rule whose parameters the source does not state not shown "
        "fixed before the evaluation data; A3 to A5 carry no text, the ruling giving them none). R1, R2 and R4 differ from "
        "line L1's part-5 result review's edits, so line L1's catalog is re-edited to the rulings under v1.4 (C5-1 with F5-14 "
        "and F5-5 undone, and R4 applied where F5-2 kept class 0). Each is labeled post hoc where its PR-0.5 requires; none "
        "moves a number. It adds no departure from this plan (twenty-two in all, as Part 14.8 records). Its Part 9 is "
        "unchanged. The scripts that held v1.3's sha256 hold v1.4's from the same pull request.", "", "")
    + "\n"
)
PLAN_CHANGES: list[tuple[str, str, str, str, str]] = [
    ("P01", "Status line (the version)", "**Status**: v0.9 -- the design of record", "**Status**: v0.10 -- the design of record",
     "v1.4 is recorded in a new Part 14.9 (as v1.3 moved the plan to v0.9)"),
    ("P02", "Status line (the pre-registration's versions)",
     "its v1.2, which carries the Overtoad's rulings of 2026-12-08, recorded (Part 14.7) and its v1.3, which carries the Overtoad's rulings of 2026-12-10, recorded (Part 14.8).",
     "its v1.2, which carries the Overtoad's rulings of 2026-12-08, recorded (Part 14.7), its v1.3, which carries the Overtoad's rulings of 2026-12-10, recorded (Part 14.8) and its v1.4, which carries the Overtoad's rulings of 2026-12-11, recorded (Part 14.9).",
     "v1.4 recorded (brief: the status line, v0.10, Part 14.9)"),
    ("P03", "Status line (line L1's parts with results: stale since juniper-ml#2936)",
     "L1's parts 1 to 4 (Part 6; #2776, #2909, #2924, #2928)",
     "L1's parts 1 to 5 (Part 6; #2776, #2909, #2924, #2928, #2936; part 5, the bounded one, ended with the pre-registration's PR-5.6 NOT MET and the coverage stated as a limit, the L1 note v0.12)",
     "Brief: v0.9's status line lists line L1's bounded part 5 as not yet run, but part 5 landed in juniper-ml#2936 (squash 7a0eeec5, merged "
     "2026-12-11T17:05:22Z: the session-7 handoff's Done table; the running log), the L1 note v0.12, PR-5.6 NOT MET, the coverage a limit "
     "(l1/prisma.json, coverage_limit_part5); the evidence README indexes it (its l1/ section, lines 142 to 159). Part 6 is line L1's Part "
     "(checked against the plan's headings: 5 L0, 5A LD, 6 L1, 7 L2, 8 L3, 9 L4, 10 L5, 11 S; 14.1 to 14.8, then 14.9)."),
    ("P04", "Status line (not yet run)",
     "Not yet run: LD's re-selection under the pre-registration's PR-4.6, L1's bounded part 5, L2's part B,",
     "Not yet run: LD's re-selection under the pre-registration's PR-4.6, L1's catalog re-edited to the pre-registration's v1.4, L2's part B,",
     "Part 5 has run (P03); the step the rulings of " + T + " set for line L1 (its catalog re-edited to them under v1.4: the session-7 "
     "handoff's item 1 (b)) takes its place. If the re-edit has landed before v1.4's push, the orchestrator moves it to P03's list instead."),
    ("P05", "Part 14.9 (new: v1.4 recorded)",
     "unchanged. The scripts that held v1.2's sha256 hold v1.3's from the same pull request.\n\n---\n\n## Appendix A",
     "unchanged. The scripts that held v1.2's sha256 hold v1.3's from the same pull request.\n\n" + PART_14_9 + "\n---\n\n## Appendix A",
     "Brief: a new Part 14.9 recording v1.4 in Part 14.8's style (no new departure; the scripts holding v1.3's sha256 hold v1.4's from the "
     "same pull request; line L1's catalog to be re-edited to the rulings under v1.4); fill-ins at landing: " + FILL_DATE + ", " + FILL_SHA
     + ", " + FILL_RECORD + " (for example reports/2026-12-03_lmu-skill-reevaluation/validation/prereg_v1_4_record.md). \"frozen as "
     "validation/frozen/prereg_v1_3.md\" follows v1.2's and v1.3's freezing (the orchestrator confirms the path)."),
]

A3_A5_REASON = "none is needed by a later part: line L1's searching is closed and its catalog keeps A3 to A5 as edited"
LOG_ROW_TEXT = (
    "| {DATE} (push) | v1.4 | **v1.4 pushed** as a signed commit after a one-lane fidelity review (`{V1_4_RECORD}`, its files in "
    "`{V1_4_REVIEW_DIR}`); sha256 `{V1_4_SHA256}`, which replaces v1.3's in `preregistration_phase1.sha256` (v1.3's stays in "
    "this log's v1.3 row; v1.3 is frozen as `validation/frozen/prereg_v1_3.md`). It carries every ruling of " + T + " "
    "(PR-0.5), each in the rule it names, in the words of the candidate texts ruled on (`validation/prereg-v1_4-rulings/RULINGS_NEEDED.txt`: "
    "R1's, R2's and R4's candidate B, R3's, A1's and A2's candidate A): PR-2.2 makes a ticker's own past predicting its return own-ticker "
    "whatever the instrument (a stock, an index, a fund), an index's own past market-wide as well (R1), and class 0's stocks a "
    "large-capitalization index's full membership over time or the broad universe's large-capitalization segment, a chosen subset of them "
    "individual stocks of any universe, class 2 (R4; its candidate text carries no clause on like entries, a rule reaching every entry it "
    "describes); PR-2.3 takes no constant forecast's hit rate as p0, and maps no hit rate against one, where the source shows neither the "
    "training data's mean sign nor its majority class (R3); PR-5.2's S2 reads the membership of the cross-section a predictor is computed from, however "
    "chosen, as no estimate the input depends on (R2: R7's second condition); PR-5.1 reads a rule whose parameters the source does not state "
    "as not shown fixed before the evaluation data (A2); and PR-5.6 lets a keyword-filtered forward set count toward completeness within its "
    "filters with the count of all its citers logged by a metadata query before its round is called complete, both times recorded and the "
    "outside count labeled an approximation (A1); A3 to A5 carry no text, the ruling giving them none (" + A3_A5_REASON + "). Two "
    "reconciliations make the carried texts and v1.3's hold together: R4's \"class 0 is\" reads \"Class 0's stocks are\" (class 0 keeps v1.3's "
    "US, horizon and sample conditions), and R2's sentence adds \"however chosen\" beside Q5's filter, screen or normalization estimated over "
    "the sample. PR-0.7 is unchanged: no ruling departs from the plan (its v0.9, checked ruling by ruling). Part 9 is unchanged (its carry "
    "item C3-16 stays true after R1 and R4: own-ticker cells still hold cross-sectionally demeaned R2 values, and no cell's state moves "
    "through the choice it carries). No number moves. Each is labeled post hoc where PR-0.5 requires. The scripts that held "
    "v1.3's sha256 ({N_SCRIPTS}, re-grepped at landing) hold v1.4's from the same pull request (PR-0.3), and each one's own check accepts v1.4 "
    "and refuses v1.3, but one, which records the pre-registration without enforcing it, records the mismatch "
    "(`{V1_4_REVIEW_DIR}landing/prove_checks.json`); the 14 change in 14 sha256 constants, 11 version constants, 12 header and comment lines "
    "that name the version (the two that list the departures keep (22) as their last) and two refusal texts that named v1.3; part 4's five scripts of "
    "2026-12-10 and part 5's five line-L1 scripts of 2026-12-11 hold no sha256: eight call "
    "`util/ad-hoc/2026-12-03_lmu_reeval_l1_common.py`'s `check_prereg`, part 4's library `util/ad-hoc/2026-12-10_lmu_reeval_l1_part4_common.py` "
    "is imported only by scripts that do, and part 5's snapshot builder runs line L1's build in process, which does; the outputs they wrote "
    "before it keep the sha256 they recorded, as computed (PR-8.1); line L1's build labels its outputs through the version constant, and its "
    "one output label naming v1.3's S10 and one docstring (`{V1_4_REVIEW_DIR}drafter/script_constants.txt`, part B) are left to the catalog's re-edit, which rebuilds "
    "the outputs under v1.4. | Read before it: everything the v1.3 row lists; line L1's part 5 "
    "(juniper-ml#2936), its catalog and its counts as delivered and as edited by its result review (`l1/determinability.json`, "
    "`review5_counts_both_ways`: PES determinable in 24 of 24 cells as delivered and 20 as edited; the stopping rule NOT MET either way, "
    "rounds 1 to 5 adding 68, 280, 167, 90 and 68 eligible sources as delivered, 63, 243, 138, 66 and 45 of them bearing on E5 or PES, and 68, "
    "279, 167, 90 and 68 as edited, 63, 242, 138, 66 and 45 bearing, with 6,890 kept records never sought either way; the coverage limit, "
    "`l1/prisma.json`, `coverage_limit_part5`: 2,599 records coded at title level without being read, 48 kept records retrieved and not "
    "assessed and 847 reports not retrieved), the review's findings (lanes F5 and C5, `validation/l1-review-p5/`) and the scenarios behind "
    "each candidate (counts, and single-source values: Ito et al.'s R2 of 0.000344 under R3's B, and whether Wolff and Echterling's one-sided "
    "lower bound lies above 0; no median across sources and no SESOI comparison); and session 8's read-only probes of the rulings' reach "
    "through the build's own functions (`tmp/reeval/s8/r1_scope_probe.json` and `tmp/reeval/s8/r1_r4_scope_probe2.out`; counts: at part 5's "
    "scope PES determinable in 24 of 24 cells and PR-5.4 holding one value at h 1 and 2 (Fons et al.); R1's text reaching eight index "
    "effects of parts 3 and 4 coded market-wide only, which, coded alike, move no cell's state and no PR-5.4 row). No PES value or E5 verdict "
    "had been computed, and no study cell beyond those the v1.1 row lists. {REEDIT_STATUS} |"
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
    """One item of RULINGS_NEEDED.txt (from "R1." or "A2." to the next item or section rule)."""
    m = re.search(r"(?m)^" + re.escape(label) + r"\. ", text)
    if not m:
        raise SystemExit(f"item {label} not found")
    rest = text[m.end():]
    n = re.search(r"(?m)^(?:[RA]\d+\. |=+$)", rest)
    return text[m.start(): m.end() + (n.start() if n else len(rest))]


def strip_prefix(text: str, prefix: str) -> str:
    if not text.startswith(prefix):
        raise SystemExit(f"Text does not start with {prefix!r}: {text[:70]!r}")
    return text[len(prefix):]


def cap(s: str) -> str:
    return s[0].upper() + s[1:]


def candidate_text(rn: str, label: str, letter: str, marker: str) -> str:
    """The chosen candidate's quoted text: the first `marker` after the candidate's own line in the item."""
    block = item_block(rn, label)
    starts = [m.start() for m in re.finditer(r"(?m)^ " + letter + r" ", block)]
    if label.startswith("A"):
        starts = [block.find("A (recommended")] if letter == "A" else [block.find(" B ")]
    if not starts or starts[0] < 0:
        raise SystemExit(f"{label}: candidate {letter} not found")
    return quoted_after(block[starts[0]:], marker)


def derive_expected() -> dict[str, list[str]]:
    """Each ruling's words from the frozen RULINGS_NEEDED.txt, with only CHANGES.md's adaptations and reconciliations applied."""
    rn = RULINGS.read_text(encoding="utf-8")
    f: dict[str, list[str]] = {}
    r1 = strip_prefix(candidate_text(rn, "R1", "B", "Text: "), "PR-2.2: ").rstrip(".")
    f["R1"] = [r1]
    r2 = strip_prefix(candidate_text(rn, "R2", "B", "Text: "), "PR-5.2, S2: ").rstrip(".")
    before, after = r2.split(" under R7 (ii)", 1)
    if after:
        raise SystemExit(f"R2's Text has words after 'under R7 (ii)': {after!r}")
    f["R2"] = [cap(before)]
    r3 = strip_prefix(candidate_text(rn, "R3", "A", "Text: "), "PR-2.3 (Q2): ").rstrip(".")
    f["R3"] = [cap(r3)]
    r4 = strip_prefix(candidate_text(rn, "R4", "B", "Text: "), "PR-2.2: ").rstrip(".")
    r4 = strip_prefix(r4, "class 0 is ")
    if not r4.endswith("(class 2)"):
        raise SystemExit(f"R4's Text does not end with '(class 2)': {r4[-40:]!r}")
    f["R4"] = [r4[:-1]]  # its closing parenthesis is shared with the attribution
    a1 = strip_prefix(candidate_text(rn, "A1", "A", "text: "), "PR-5.6 (S10): ... logged at the time of its query").rstrip(".")
    f["A1"] = [a1]
    a2 = strip_prefix(candidate_text(rn, "A2", "A", "text: "), "PR-5.1 (S1): ").rstrip(".")
    f["A2"] = [cap(a2)]
    # A3 to A5 carry no text: confirm the item says so.
    for label, phrase in (("A3", "No text needed under A"), ("A4", "No ruling is needed"), ("A5", "confirm as fixed")):
        if phrase not in norm(item_block(rn, label)):
            raise SystemExit(f"{label}: expected {phrase!r} in the item")
    return f


MINE = {"R1": [R1], "R2": [R2A], "R3": [R3], "R4": [R4B], "A1": [A1], "A2": [A2]}
ATTRIB = {k: "ruling " + k + " of " + T for k in MINE}
RECON = {"R2": [R2_JOIN + ", " + R2_RECON], "R4": [R4_RECON]}

# The candidate each ruling chose, as the log's rows of T name it.
CHOICES = [
    ("R1 and R2", "the Overtoad chose \"Both B (as delivered)\""),
    ("R3 and R4", "the Overtoad chose \"R3 A, R4 B\""),
    ("A1 to A5", "the Overtoad chose \"Adopt all recommended (Recommended)\""),
]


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
    ("Header", ["C01", "C02", "C03"], "version bookkeeping (brief item 4)"),
    ("PR-0.7", [], "unchanged: no ruling departs from the plan v0.9 (brief item 3; the departures table below)"),
    ("PR-2.2", ["C04", "C05"], "R1 (the kinds), R4 (class 0)"),
    ("PR-2.3", ["C06"], "R3"),
    ("PR-5.1", ["C07"], "A2"),
    ("PR-5.2", ["C08"], "R2"),
    ("PR-5.6", ["C09"], "A1 (joined to S10)"),
    ("Part 9", [], "unchanged (brief item 5: C3-16 and T1.1's item stay true)"),
]

DEPARTURES = [
    ("R1", "Part 1.2: PES values \"one per signal kind, cross-sectional and market-wide: Part 10\"; Part 10: each floor \"compared with the SESOI "
     "of its own kind (cross-sectional or market-wide; Part 1.2)\"; Part 6: \"The evidence matrix has a setting-distance column, so no monthly or "
     "index-level result reaches the daily single-stock setting unmarked\"",
     "no: the own-ticker kind is the pre-registration's own third kind (PR-0.7 (5)) and its pooled-arm reading is PR-0.7 (3)'s; R1 says which "
     "effects enter it. An index's effect keeps its setting class (class 2 or 3: PR-2.2), so it is marked, never read as daily single-stock "
     "evidence (classes 0 and 1)."),
    ("R2", "Part 6: \"a methodological screen (look-ahead, survivorship, tuning on the test period, costs ignored, the number of trials) that each "
     "return or volatility effect a source reports passes before it bears on E5 (graded per claim: the pre-registration's PR-5.2 and PR-0.7 "
     "(18))\"; RQ9's list",
     "no (JUDGMENT for the fidelity review): the plan names the screen's items and leaves their grading to the pre-registration's PR-5.2; R2 "
     "reads what PR-5.2's S2 (point-in-time inputs, R7's estimate) counts as an estimate an input depends on, and S3 still grades the evaluated "
     "universe's survivorship. A reader who takes the plan's \"look-ahead\" or \"survivorship\" to require a predictor's cross-section to be "
     "shown point in time would count a difference; then a departure (23) would list it."),
    ("R3", "Part 1.2: \"each metric's mapping to daily single-stock R2\"; Part 10, T3.5: \"the return's sign, scored by hit rate against the "
     "majority class with its own test, not by R2\"",
     "no: PR-2.3's mappings are the pre-registration's own (PR-0.7 (5)); T3.5 scores L5's own forecasts, whose majority class it states."),
    ("R4", "Part 1.2: \"the setting-distance order\" the pre-registration fixes; its E5 row: \"next-day single-stock returns of large "
     "capitalization stocks\"",
     "no: the classes are the pre-registration's own (PR-0.7 (5)); a chosen subset placed farther keeps \"nearer first\"; the E5 row names the "
     "target setting, not a class."),
    ("A1", "Part 6: \"each round complete or complete within its stated keyword filters (the pre-registration's PR-5.6 and PR-0.7 (21))\"",
     "no: when a filtered set counts toward completeness within its filters is PR-5.6's, to which the plan defers."),
    ("A2", "Part 6: \"Eligibility is fixed before searching: the setting ..., the evidence types admitted, and a methodological screen\"; Part "
     "1.2's E5 row (\"out-of-sample nulls\")",
     "no: the plan does not define an out-of-sample evaluation; A2 reads PR-5.1's ruling S1 (no departure in v1.3 either)."),
    ("A3", "Part 6's eligibility (\"the setting (asset class, horizon, universe, period)\")", "no (no text)."),
    ("A4", "Part 6: \"The log records each query, engine, date, hits screened and entries kept ...\"",
     "no (no text): a title coded unread is not counted as screened, as the plan's \"hits screened\" reads."),
    ("A5", "none (no text; part 5's readings stand as fixed in its protocol and catalog)", "no."),
    ("All", "Part 4.2's phases; Part 10's \"L5's own file is written in Phase 2, with those results in hand\"; Part 13; Part 6's stopping rule "
     "as aligned to PR-0.7 (21) and (22); Part 5 (L0), searched for signal kinds and setting classes (it states neither)",
     "no: no ruling changes when L5's pre-registration is written or what Part 6's stopping rule says, and the plan states the kinds and "
     "classes nowhere but Part 1.2's and Part 10's two-kind sentences (R1's row)."),
]


def write_changes_md(num_report: dict, fidelity: dict, spelling: str) -> None:
    lines = [
        "# Pre-registration v1.4 DRAFT -- every change from v1.3",
        "",
        "Written 2026-12-12 by the v1.4 drafter, lane D4 (brief `tmp/reeval/briefs/PREREG_V1_4_DRAFT.md`). v1.3 is",
        f"`{REEVAL}/preregistration_phase1.md`, sha256 `{V13_SHA256}` (frozen copy:",
        "`tmp/reeval/v1_4/frozen/prereg_v1_3.md`). The draft is `tmp/reeval/v1_4/preregistration_phase1_v1_4_DRAFT.md`; its",
        "exact byte diff from v1.3 is `tmp/reeval/v1_4/v1_3_to_v1_4_DRAFT.diff`.",
        "",
        "**How the draft was made, and what proves it.** `tmp/reeval/v1_4/build_draft.py` holds every change below as data (old",
        "text, new text, ruling, post hoc label, notes), requires each old text to occur exactly once, applies them in order,",
        "then undoes them in reverse order and requires the result to equal v1.3 byte for byte: no byte outside the listed",
        "spans moved, so v1.3's British spellings outside them are untouched (`build_report.json`: `inversion_gives_v1_3`).",
        "It derives each ruling's words from the frozen `RULINGS_NEEDED.txt` itself (sha256 `" + RULINGS_SHA256[:16] + "...`: R1's,",
        "R2's and R4's candidate B, R3's, A1's and A2's candidate A), applies only the adaptations and reconciliations listed",
        "below, and requires each in the draft, attributed, and absent from v1.3 (`fidelity_self_check`: " + str(len(fidelity)) + " rulings, "
        + str(sum(len(v) for v in fidelity.values())) + " fragments,",
        "all found). It checks that the log's rows of " + T + " name those candidates (`choice_check`), that A3 to",
        "A5's items carry no text, and that every number of every old span survives in its new span (`numbers_check`). The",
        "plan's changes are applied to the frozen plan v0.9 the same way (`plan_v0_10.md`).",
        spelling,
        "",
        "**Rulings carried** (verbatim in `" + LOG_REL + "`, the three rows of " + T + "; the words",
        "from `" + RULINGS_REL + "`): R1 and R2 (\"Both B (as delivered)\"), R3 and R4 (\"R3 A, R4 B\") and A1 to A5",
        "(\"Adopt all recommended (Recommended)\"; its option text: \"the texts for A1 and A2 go into pre-registration v1.4\", the",
        "session-7 handoff's Done table). All post hoc (PR-0.5): asked after line L1's part-5 counts were read. These R1 to R4",
        "are neither v1.2's rulings R1 to R12 nor the adjacent R1 to R5 arc's items (COMMON_RULES_S8.md); each is cited with",
        "its time. Nothing else that changes a rule is in v1.4: the header's bookkeeping (C01 to C03) is what the brief asks for.",
        "",
        "**Documents cited below by role** (each role names one file):",
        "",
        "- \"the log\": `" + LOG_REL + "`; \"RULINGS_NEEDED.txt\": `" + RULINGS_REL + "`; \"the part-5 texts\":",
        "  `" + P5NOTE_REL + "` (p5-a to p5-l and part 5's post hoc corrections);",
        "- \"the plan\": `" + PLAN_REL + "` (v0.9, sha256 `" + PLAN_SHA256[:16] + "...`; its changes: `tmp/reeval/v1_4/plan_v0_10.md`);",
        "- \"the L1 note\": `" + NOTE_L1 + "` (v0.12);",
        "- \"protocol.md\" (section 1, the kinds and classes) and \"protocol_part5.md\" (P5-1 to P5-8): `" + REEVAL + "/l1/protocol.md`,",
        "  `" + REEVAL + "/l1/protocol_part5.md`;",
        "- \"lanes F5 and C5\": `" + REEVAL + "/validation/l1-review-p5/lane-F5/findings.txt` and `.../lane-C5/findings.txt`;",
        "- \"lane V13\" (V13-n): `" + REEVAL + "/validation/prereg-v1_3-review/lane-V13/findings.txt`;",
        "- \"the handoff\": `prompts/thread-handoff_automated-prompts/HANDOFF_2026-12-11_lmu-reeval-s7-prereg-v1-3-and-l1p5-landed-rulings-logged-prereg-v1-4-and-catalog-reedit-next.md`.",
        "",
        "## Changes by section and ruling",
        "",
        "| Section | Changes | Count | What |",
        "| --- | --- | --- | --- |",
    ]
    for sec, ids, what in SECTIONS:
        lines.append(f"| {sec} | {', '.join(ids) if ids else 'none'} | {len(ids)} | {cell(what)} |")
    lines += [f"| All | C01 to C09 | {len(CHANGES)} | R1 to R4, A1 and A2 each carried once; A3 to A5 none (no text: below); bookkeeping 3 |", ""]
    lines += ["By ruling: R1 C04; R2 C08; R3 C06; R4 C05; A1 C09; A2 C07; A3, A4 and A5 none; bookkeeping C01 to C03.", ""]
    lines += ["## The change table", "", "| Id | Section | Old text (v1.3) | New text (v1.4 draft) | Ruling | Post hoc | Adaptation, reconciliation or DERIVED notes |", "| --- | --- | --- | --- | --- | --- | --- |"]
    for cid, section, old, new, ruling, post_hoc, notes in CHANGES:
        lines.append(f"| {cid} | {cell(section)} | {cell(old)} | {cell(new)} | {cell(ruling)} | {cell(post_hoc)} | {cell(notes)} |")
    lines += [
        "",
        "## Adaptations (every one; each only what joining needs)",
        "",
        "- **Locator prefixes dropped** (C04 to C08): each Text opens with where it goes (\"PR-2.2: \", \"PR-2.3 (Q2): \", \"PR-5.1 (S1): \",",
        "  \"PR-5.2, S2: \"); the prefix is placement, not words to carry. Placement keeps each locator's scope: R3 beside Q2's text, A2 after",
        "  ruling S1's sentence, R2 beside Q5's.",
        "- **First letters capitalized** where a text starts a sentence (R2, R3, A2); R1 joins a list mid-sentence and keeps its lower case.",
        "  Final periods replaced by each placement's attribution, \"(ruling Rn (or An) of " + T + ", post hoc: PR-0.5)\", then the",
        "  bullet's own punctuation.",
        "- **R1 joined into the kinds' parenthesis** (C04) as a semicolon-separated clause after the market-wide definition.",
        "- **R2's \"under R7 (ii)\"** (C08) becomes \"the input depends on\", as v1.3's C11 adapted Q5's \"under (ii)\" (v1.3's R7 sentence",
        "  numbers no conditions; \"R7\" bare would be ambiguous between 2026-12-08's and 2026-12-11's labels).",
        "- **R4's \"(class 2)\" shares the attribution's parenthesis** (C05), \"(class 2; ruling R4 of ...)\", as V13-2a joined Q3's pointer.",
        "- **A1's ellipsis** (C09): v1.3's S10 sentence up to \"logged at the time of its query\" stays, with S10's attribution; A1's new",
        "  words follow it.",
        "- **R3's place** (C06): a new sentence after the hit-rate item's example (v1.3's \"times SESOI_U2,1;\" becomes \"... .\" and the",
        "  item's \";\" moves to the end), so that v1.3's \"otherwise it is not mapped\" keeps answering its \"only if\".",
        "- **Placement for byte identity** (C05, C07, C08): R4, A2 and R2 on their own lines after the sentence they follow; C04 and C09",
        "  rewrap one line each (lines 426 and 858 of v1.3), neither holding a British form.",
        "",
        "## Reconciliations (each the smallest that makes both texts hold; for the fidelity review)",
        "",
        "1. **R4 against v1.3's class 0** (C05): \"class 0 is\" becomes \"Class 0's stocks are\". Literally, R4's Text would define class 0",
        "   a second time, without v1.3's \"US\", \"at a horizon within a factor 2 of h\" and \"sample overlapping 2005 to 2026\"; read as",
        "   saying which stocks are class 0's, both hold. R4 against Q6's sentence: no conflict (R4 extends Q6's \"a chosen subset is",
        "   individual stocks of any universe (class 2)\" to class 0, as RULINGS_NEEDED.txt says of candidate B: \"it extends Q6 past its words\").",
        "2. **R2 against Q5** (C08): \", however chosen\". Q5's \"a filter, screen or normalization estimated over the sample is an",
        "   estimate the input depends on\", read with protocol_part5.md P5-1's \"a universe screen on a sample-wide statistic\", would",
        "   make a cross-section chosen by such a screen an estimate, which R2 denies; candidate B's reason (\"a predictor's",
        "   cross-section membership is graded nowhere\") decides the overlap for R2. Q5 keeps every filter, screen or normalization",
        "   of an input's values. Without the two words, a membership chosen by a sample-wide screen would be graded both ways.",
        "3. **R1 against v1.3's own-ticker definition**: none needed. v1.3 says \"a ticker's own past predicting its return\" (not \"a",
        "   stock's\", the brief's conditional); R1's B reads exactly those words. Only protocol.md section 1 says \"a stock's own past\",",
        "   and it yields to the pre-registration by its own precedence clause.",
        "",
        "## DERIVED texts (no candidate text; for the fidelity review)",
        "",
        "1. **C03's clause** \"" + OWNER_LABELS + "\" (header only), in v1.3's style (its C03 told Q1 to Q6 and S1 to S10 apart).",
        "",
        "No rule text is DERIVED: A3 to A5 need none (next section).",
        "",
        "## A3 to A5: no text (brief: \"check each against v1.3's words ... Expect none\")",
        "",
        "- **A3** (F5-11; the item: \"No text needed under A\"). Not v1.3's words: v1.3 never defines when a horizon is stated; its S2",
        "  sentence (PR-5.6) reaches only \"A horizon the source never states\". The reading that a single-step model applied recursively",
        "  over a path of stated length states its horizon is protocol_part5.md P5-2's S2 (\"A horizon is stated when the source states",
        "  the forecast's step in time ...\"; \"FT-HORIZON keeps its meaning: a stated horizon outside every grid horizon's factor-4",
        "  tolerance\"), which the item cites and the ruling confirms. No later part needs v1.4 to state it: the source bears on E5 or",
        "  PES under neither answer (\"Neither bears\"), so no PES cell, PR-5.4 row or rule of L5's depends on it; line L1's searching is",
        "  closed (v1.3's PR-0.7 (22); the handoff's Goal); and the catalog keeps it as edited (round 2's eligible additions 279). So no",
        "  text, and not \"already v1.3's\" (V13-3's lesson).",
        "- **A4** (C5-2; the item: \"No ruling is needed\"). v1.3's PR-5.6 asks that every candidate \"has been screened at title level\"",
        "  and, within keyword filters, \"every one of them screened at title level\"; its only keyword device is a forward set's logged",
        "  query filter, the citers outside it \"left unscreened\"; nothing in v1.3 counts a title coded by a keyword rule without being",
        "  read as screened. The item reads v1.3 so (\"they are not screened at title level (v1.3 PR-5.6)\"; C5-2 (b)), and the count in",
        "  the limit is the limit statement's (protocol_part5.md P5-7; `prisma.json`, `coverage_limit_part5`: 2,599). So already v1.3's",
        "  words, as the item and C5-2 read them (v1.3 does not define \"screened\": the reading rests on the word, flagged below). The",
        "  item's last sentence (a keyword triage in a later part would be a rule change) needs no text: PR-0.5 already makes a rule",
        "  change a new version, and no later part of line L1 is planned.",
        "- **A5** (\"confirm as fixed\"; the chosen option's text names A1's and A2's texts only). Each reading against v1.3's words:",
        "  p5-c (a cross-section whose members are not stated, coded by what the source states): v1.3's Q1 words (\"class 0 or 1 holds",
        "  only for a cross-section shown to be individual stocks of that class's universe\"); p5-d (Q5's sample-wide filter: FAIL where",
        "  shown on rows including the evaluation period, UNCLEAR where not shown, the affine exception): v1.3's Q5 and R7 words (\"not",
        "  shown is UNCLEAR\"; \"except an affine rescaling ...\"), FAIL as S2 grades an input shown not available (protocol.md section 2);",
        "  p5-f (\"the next period\" of data of unstated frequency) and p5-j (time steps of unstated unit): v1.3's S2 words (a horizon in",
        "  time never stated); p5-h (an overnight return, H = 0 sessions, FT-HORIZON): v1.3's S4 words (an intraday horizon divided by the",
        "  regular session length; a close-to-open span holds none of it); p5-i (a score that exactly rescales a mean rank correlation,",
        "  left unmapped): v1.3's PR-2.3 (\"closed-form identities only\", the forms listed; \"statistics without one of these forms ...:",
        "  not mapped\"); p5-b (Q6's broad universe: CRSP's universe with its share-code, exchange and data-availability filters; a size,",
        "  price, liquidity, history, survival, news or coverage screen, a vendor's or fixed list, or an unstated rule a chosen subset):",
        "  v1.3's Q6 words hold its core (\"CRSP's universe\"; \"a chosen subset is individual stocks of any universe\"), its finer list is",
        "  protocol_part5.md P5-1's and the catalog's coding (step 1), which A5 confirms, and no later part needs it stated (L5's",
        "  pre-registration reads the catalog's coding); p5-g (step 1 before the forks' decisions) and p5-l (the forks' readings in their",
        "  SUMMARY.txt files): records of part 5's procedure, no rule; the two post hoc integration corrections: the triage reader's column",
        "  (an implementation fix) and the kind labels outside PR-2.2's kinds (firm ratios on stocks to cross-sectional, other labels on",
        "  index or portfolio targets to market-wide: v1.3's kind definitions; \"own-index\" to own-ticker and market-wide: R1's text,",
        "  C04, which supersedes it, as A5 says). p5-a's and p5-b's own candidate texts (the part-5 texts) are not carried: A1's text is",
        "  RULINGS_NEEDED.txt's, and A5 adopts no text. Expected none; none found.",
        "",
        "## Part 9 (brief item 5)",
        "",
        "Unchanged. Its carry item C3-16 (\"which value an own-ticker median takes for an effect whose mapped R2 is that of the",
        "cross-sectionally demeaned target, Wong et al.'s and Wolff and Echterling's among them ...; no cell's state moves through it\")",
        "stays true after R1 to R4: R1 adds index time-series effects to own-ticker cells (an index's own-past R2 is not a",
        "cross-sectionally demeaned one, so C3-16's question neither widens nor narrows); R4 moves Kwiatkowski and Chudziak's median",
        "rank IC from class 0 to class 2 (it stays in the class-2 pools of the own-ticker and cross-sectional cells at h 1 and 2, still",
        "covered by \"among them\"); R2 and R3 touch no own-ticker value's reading; multiplying a value by the idiosyncratic share, a",
        "positive factor, still moves no cell's state. Its T1.1 item (line L4) is untouched. No ruling asks Part 9 for an item.",
        "",
        "## Ambiguities the rulings leave (for the fidelity review)",
        "",
        "1. **R3's scope** (C06): \"the hit rate is not mapped\" read alone would also reach a hit rate on a target the source demeaned",
        "   whose training sign is not shown, which v1.3's first route (\"only if the source demeaned it\") maps without p0. The Text's",
        "   locator \"(Q2)\" and its own \"no constant forecast's hit rate is p0\" confine it to Q2's p0 route, and the item asks only about",
        "   p0. The review may prefer an explicit scope (for example \"Under ruling Q2, where ...\").",
        "2. **R1 and the kinds' floors** (C04): R1 feeds index time-series effects into the kind whose floor is T1.2's single-ticker",
        "   in-span arm (candidate B's \"Why not first\"); v1.3's floor sentence is unchanged and the Overtoad chose B with that reason in",
        "   front of him. Also: R1's \"(a stock, an index, a fund)\" lists no portfolio; the item's question names \"an industry group's\",",
        "   and session 8 read \"an index's (a portfolio's) return\" as reached (COMMON_RULES_S8.md). \"whatever the instrument\" is read",
        "   to cover a portfolio's own past; the review may want that stated.",
        "3. **R2's reach** (C08): with \"however chosen\", a predictor's cross-section chosen by a sample-wide screen is not S2's matter;",
        "   the evaluated universe stays S3's. Where a predictor's cross-section is itself the evaluated universe (a cross-sectional",
        "   study), S3 grades its survivorship and R2 keeps it out of S2. The review may prefer R2 verbatim with the overlap left to Q5",
        "   (then Q5's \"screen\" would grade a sample-wide membership screen UNCLEAR or FAIL, against candidate B's reason).",
        "4. **R4's class 1 branch** (C05): v1.3's class 1 also names \"developed-market large capitalisation stocks\"; R4 places a chosen",
        "   subset of US large caps in class 2 by its own words (\"a chosen subset of them is individual stocks of any universe (class",
        "   2)\"), so that branch cannot take it; a chosen subset of non-US developed-market large caps is not addressed by any ruling.",
        "5. **Labels** (C03): \"ruling R1 ... R4 of " + T + "\" beside \"ruling R1 ... R12 of " + T_R12 + "\" in PR-2.2 and PR-5.2 (R4 and R2",
        "   twice each, R1 in both rules); the time stamp separates them, and C03's clause names the distinction. v1.3's bare",
        "   \"(rulings R1 and R5)\" in PR-2.2 (2026-12-08's, after \"ruling R9 of " + T_R12 + "\") now shares PR-2.2 with",
        "   \"ruling R1 of " + T + "\"; R5 has no namesake of 2026-12-11, so the pair still reads as 2026-12-08's (left as v1.3",
        "   has it: a time stamp there would change a line no ruling touches).",
        "6. **A4's \"screened\"**: v1.3 never defines title-level screening; \"already v1.3's words\" rests on the word's meaning (an",
        "   assessment of the title), as the item and C5-2 read it.",
        "7. **R2's departure judgment** (the departures table): if the review reads the plan's \"look-ahead\" or \"survivorship\" screen",
        "   item as requiring a predictor's cross-section to be shown point in time, a departure (23) would be needed.",
        "",
        "## Departures from the plan (PR-0.7), checked ruling by ruling against plan v0.9 (brief item 3)",
        "",
        "| Ruling | Plan text checked | Departs? |",
        "| --- | --- | --- |",
    ]
    for rid, plan_text, verdict in DEPARTURES:
        lines.append(f"| {rid} | {cell(plan_text)} | {cell(verdict)} |")
    lines += [
        "",
        "None departs; PR-0.7 keeps (1) to (22), and the plan's Part 6 needs no alignment.",
        "",
        "## Numbers (brief item 6)",
        "",
        "No ruling moves a number. `build_draft.py` requires every number of each old span to survive in its new span; the only",
        "number an old span loses is C02's plan version (v0.9 to v0.10, bookkeeping). Numbers the new spans add are dates and",
        "times of rulings, rule and item numbers (PR-0.5, R1 to R4, A1, A2), version numbers, v1.3's sha256 and, in carried",
        "texts, R4's \"class 0\" and \"class 2\" (v1.3's own classes) and R3's \"p0\". None restates or changes a v1.3 value.",
        "(`build_report.json`, `numbers_check`.)",
        "",
        "## Considered and left unchanged",
        "",
        "- Every sentence of v1.3 naming a version (searched: \"v1.\", \"v0.\", \"this version\", \"current version\", \"of record\"): lines 6,",
        "  7 and 13 change (C01 to C03); line 8 (\"Plan of record ... (v0.5)\") and line 14 (\"Review record\": round 1) stay as v1.1 to",
        "  v1.3 left them; every other hit names v1.0, v1.1, v1.2 or v0.1 as history (PR-0.3, PR-0.4, PR-1.3's v1.0 statistic, Part 9's",
        "  \"Added by v1.1\" and \"Carried by v1.2\").",
        "- PR-0.7: no new departure (above). PR-0.3's and PR-8.1's \"the sha256 of the version it was written against\": untouched.",
        "- PR-5.4 and PR-5.5: unchanged; R3 and R4 change what PR-5.4 reads (one value at h 1 and 2, by the items' counts) through",
        "  PR-2.2 and PR-2.3, not its text.",
        "- PR-5.6's other sentences (the bearing, S2's never-stated horizon, the rounds, the next step): unchanged; A3 to A5 need no",
        "  text.",
        "- Part 9: unchanged (above).",
        "",
        "## Landing collateral (V12-7's and V13-5's lesson: present-tense version statements the prefix finders miss)",
        "",
        "- The scripts: `tmp/reeval/v1_4/script_constants.txt` (the 14 that hold v1.3's sha256, their PREREG_SHA256 and",
        "  PREREG_VERSION lines and every line naming v1.3 as the version they check; part 4's and part 5's dated line-L1 scripts and",
        "  the build, each line naming v1.3 classified HISTORICAL or PRESENT).",
        "- The notes and the evidence directory: `tmp/reeval/v1_4/version_mentions.txt` (every line naming v1.3, or \"the",
        "  pre-registration's current version\", classified PRESENT or HISTORICAL with new text for each PRESENT line, and the",
        "  statements the rulings of " + T + " make stale).",
        "",
        "## Per-ruling fidelity records",
        "",
        "`build_report.json` holds, per change, the numbers lost (none but C02's v0.9) and added, and, per ruling, each carried",
        "fragment with whether it is in the draft, attributed, and absent from v1.3 (the reconciling words checked apart):",
        "",
        "| Ruling | Fragments | In the draft, attributed, new |",
        "| --- | --- | --- |",
    ]
    for rid, items in fidelity.items():
        ok = all(x["in_draft"] and x["attributed"] and not x["in_v1_3"] for x in items)
        lines.append(f"| {rid} | {len(items)} | {'yes' if ok else 'NO'} |")
    lost = {c: v["lost"] for c, v in num_report.items() if v["lost"]}
    lines += ["", f"Numbers lost per change: {json.dumps(lost)}.", ""]
    CHANGES_MD.write_text("\n".join(lines), encoding="utf-8")


def main() -> int:
    for path, want in ((V13, V13_SHA256), (RULINGS, RULINGS_SHA256), (P5NOTE, P5NOTE_SHA256), (LOG, LOG_SHA256), (PLAN, PLAN_SHA256)):
        got = sha256_bytes(path.read_bytes())
        if got != want:
            raise SystemExit(f"{path} has sha256 {got}, not {want}: refusing")
    v13 = V13.read_text(encoding="utf-8")
    draft = apply_changes(v13, CHANGES, "pre-registration")

    # Choice check: the log's rows of T name the candidates carried.
    log = LOG.read_text(encoding="utf-8")
    rows = [ln for ln in log.splitlines() if ln.startswith("| " + T + " | v1.3 |")]
    if len(rows) != 3:
        raise SystemExit(f"expected three log rows of {T}, found {len(rows)}")
    choice = {}
    for items, phrase in CHOICES:
        choice[items] = any(phrase in r for r in rows)
        if not choice[items]:
            raise SystemExit(f"the log's rows of {T} do not say {phrase!r}")
    if "the texts for A1 and A2" in log:
        raise SystemExit("unexpected: the log row quotes the option text (check the handoff instead)")

    # Fidelity self-check: every ruling's words, derived from the frozen file, are in the draft, attributed, and new.
    expected = derive_expected()
    for rid, mine in MINE.items():
        for fr in mine:
            if norm(fr) not in [norm(x) for x in expected[rid]]:
                raise SystemExit(f"{rid}: the builder's constant differs from the text derived from the frozen file: {fr[:80]!r} not in {expected[rid]!r}")
    ndraft = norm(draft)
    nv13 = norm(v13)
    fidelity = {}
    for rid, items in expected.items():
        fidelity[rid] = [{"fragment": fr, "in_draft": norm(fr) in ndraft, "in_v1_3": norm(fr) in nv13, "attributed": norm(ATTRIB[rid]) in ndraft} for fr in items]
        for rec in RECON.get(rid, []):
            fidelity[rid].append({"fragment": rec, "kind": "reconciliation or join (CHANGES.md)", "in_draft": norm(rec) in ndraft, "in_v1_3": norm(rec) in nv13, "attributed": norm(ATTRIB[rid]) in ndraft})
    if not all(x["in_draft"] and x["attributed"] for v in fidelity.values() for x in v):
        raise SystemExit(f"fidelity self-check failed: {json.dumps(fidelity, indent=1)[:3000]}")
    if any(x["in_v1_3"] for v in fidelity.values() for x in v if "kind" not in x):
        raise SystemExit("a carried fragment is already in v1.3")
    # Each carried sentence sits next to its join: R4's reconciliation precedes its words; A1 follows S10's attribution.
    for whole in (R4_RECON + " " + R4B + "; " + ATTRIB["R4"], "logged at the time of its query (ruling S10 of 2026-12-10T22:53:54Z, post hoc: PR-0.5)" + A1 + " (" + ATTRIB["A1"],
                  R2A + " " + R2_JOIN + ", " + R2_RECON + " (" + ATTRIB["R2"], R1 + " (" + ATTRIB["R1"]):
        if norm(whole) not in ndraft:
            raise SystemExit(f"a carried sentence is not whole in the draft: {whole[:90]!r}")

    # Numbers check: no number in any changed span moves; the version labels are bookkeeping and listed apart.
    bookkeeping = {"C02": {"0.9": 1}}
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
    # No line of the draft is longer than v1.3's longest wrapped body line, except the header lines v1.3 also keeps whole.
    # A body line the changes wrote longer than 120 columns (v1.3 keeps its header lines and table rows whole).
    v13_lines = set(v13.splitlines())
    long_lines = [ln for ln in draft.splitlines() if len(ln) > 120 and ln not in v13_lines and not ln.startswith(("**", "|", "#"))]
    long_v13 = sum(1 for ln in v13.splitlines() if len(ln) > 120 and not ln.startswith(("**", "|", "#")))

    OUT.write_text(draft, encoding="utf-8")
    diff_lines = list(difflib.unified_diff(v13.splitlines(keepends=True), draft.splitlines(keepends=True), "preregistration_phase1.md (v1.3, sha256 05304d7e...)", "preregistration_phase1_v1_4_DRAFT.md", n=1))
    DIFF.write_text("".join(diff_lines), encoding="utf-8")

    # The plan.
    plan = PLAN.read_text(encoding="utf-8")
    plan_applied = apply_changes(plan, PLAN_CHANGES, "plan")
    PLAN_APPLIED.write_text(plan_applied, encoding="utf-8")
    plan_md = [
        "# Plan v0.10: the changes pre-registration v1.4 forces (draft, lane D4)",
        "",
        "Written by the v1.4 drafter (brief `tmp/reeval/briefs/PREREG_V1_4_DRAFT.md`) by `tmp/reeval/v1_4/build_draft.py`. The",
        "plan is `" + PLAN_REL + "`, v0.9, sha256 `" + PLAN_SHA256 + "`",
        "(frozen copy `tmp/reeval/v1_4/frozen/plan_v0_9.md`). Each old text below occurs exactly once in v0.9 (the builder stops",
        "otherwise); the changes apply in order (P01 to P04 on the status line, P05 after Part 14.8), and undoing them gives v0.9",
        "back byte for byte (`build_report.json`, `plan`). `plan_v0_10_APPLIED.md` is v0.9 with them applied, the fill-ins",
        "unfilled: `" + FILL_DATE + "` (the landing date), `" + FILL_SHA + "` (v1.4's sha256) and `" + FILL_RECORD + "` (the fidelity",
        "review's record, for example `reports/2026-12-03_lmu-skill-reevaluation/validation/prereg_v1_4_record.md`). The plan's",
        "Part numbering was checked first: Parts 1 to 13 with 5A, Part 14.1 to 14.8, Appendix A; Part 6 is line L1's, Part 10",
        "line L5's, Part 4.2 the phases. No ruling departs from the plan, so Part 6 needs no alignment (v1.3's P05 aligned it to",
        "PR-0.7 (22); v1.4 adds no departure). Nothing else in the plan changes.",
        "",
    ]
    for pid, section, old, new, reason in PLAN_CHANGES:
        plan_md += [f"## {pid} -- {section}", "", f"Why: {reason}", "", "Old (v0.9):", "", "```text", old.rstrip("\n"), "```", "", "New (v0.10):", "", "```text", new.rstrip("\n"), "```", ""]
    plan_md += [
        "## Considered and left unchanged (every plan sentence checked against R1 to R4 and A1 to A5)",
        "",
        "- Part 1.2's \"one per signal kind, cross-sectional and market-wide\" and Part 10's \"the SESOI of its own kind (cross-sectional",
        "  or market-wide; Part 1.2)\": the own-ticker kind R1 reads is the pre-registration's own third kind (its PR-0.7 (5), (3)).",
        "- Part 6's \"no monthly or index-level result reaches the daily single-stock setting unmarked\": under R1 an index's effect",
        "  enters the own-ticker kind marked by its setting class (class 2 or 3), never read as single-stock evidence.",
        "- Part 6's screen items (\"look-ahead, survivorship, ...\") and RQ9: R2 reads the pre-registration's S2, which the plan",
        "  defers to (\"graded per claim: the pre-registration's PR-5.2\"); a judgment the fidelity review may revisit (CHANGES.md).",
        "- Part 10's T3.5 (\"scored by hit rate against the majority class\"): L5's own forecasts, consistent with R3.",
        "- Part 1.2's E5 row (\"next-day single-stock returns of large capitalization stocks\") and its \"setting-distance order\":",
        "  R4 refines the pre-registration's own classes.",
        "- Part 6's stopping rule and eligibility (aligned to PR-0.7 (21) and (22)): A1 and A2 read PR-5.6 and PR-5.1, which the",
        "  plan defers to; Part 6's sentence on line L1's one more budgeted part stays true (it states the rule; part 5 has run).",
        "- Part 4.2's phases and Part 10's \"L5's own file is written in Phase 2, with those results in hand\": unchanged by any ruling.",
        "- Part 13 (Q1 to Q7): the rulings of " + T + " resolve none of its questions (their items R1 to R4 and A1 to A5 are another",
        "  list).",
        "- Parts 14.6 to 14.8: records of v1.1 to v1.3, kept as written (14.8's \"hold v1.3's from the same pull request\" dates the",
        "  move by its pull request, as 14.7's did; 14.9 records the next).",
        "",
    ]
    PLAN_MD.write_text("\n".join(plan_md), encoding="utf-8")

    LOG_ROW.write_text(
        "Draft of the log's push row for v1.4 (reports/2026-12-03_lmu-skill-reevaluation/preregistration_phase1_log.md), in the\n"
        "style of v1.3's \"2026-12-11 (push)\" row. Fill-ins: {DATE}, {V1_4_SHA256}, {N_SCRIPTS} (14 expected: script_constants.txt),\n"
        "{V1_4_RECORD} and {V1_4_REVIEW_DIR} (for example validation/prereg_v1_4_record.md and validation/prereg-v1_4-review/),\n"
        "and {REEDIT_STATUS}: whether line L1's catalog re-edit started before the push, for example \"Line L1's catalog re-edit had\n"
        "not started when v1.4 was pushed.\" or \"Line L1's catalog re-edit started at <UTC> under v1.4 as installed in the worktree at\n"
        "<UTC>, before this push; ...\". The row is one line (a markdown table cell never contains a newline). If the fidelity review\n"
        "changes a carried text or adds a departure (23), the clauses naming it change with it. Every count and value it names was\n"
        "checked against its file (CHECKS below).\n\n" + LOG_ROW_TEXT + "\n\n"
        "CHECKS (each claim of the row, and where it was verified, 2026-12-12):\n"
        "- the carried rulings and their candidates: CHANGES.md's table (C04 to C09); the log's three rows of " + T + " (\"Both B (as\n"
        "  delivered)\", \"R3 A, R4 B\", \"Adopt all recommended (Recommended)\"; build_report.json choice_check); the handoff's Done table for the\n"
        "  option text (\"the texts for A1 and A2 go into pre-registration v1.4\");\n"
        "- the two reconciliations and A3 to A5's no text: CHANGES.md (\"Reconciliations\", \"A3 to A5: no text\");\n"
        "- \"PR-0.7 is unchanged\": CHANGES.md's departures table (plan v0.9, ruling by ruling); \"Part 9 is unchanged\" and the C3-16\n"
        "  clause: CHANGES.md, \"Part 9\"; \"No number moves\": build_report.json numbers_check;\n"
        "- the scripts: 14 hold v1.3's sha256 (a grep of util/ad-hoc/*.py, util/*.py, tests/*.py and scripts/ on 2026-12-12); 14 sha256 constants,\n"
        "  11 version constants, 12 header and comment lines and 2 refusal texts (script_constants.txt part A; the two departure-listing headers\n"
        "  add no departure); \"eight call check_prereg\": part4_edits, part4_tools, review4_edits, review4_scenarios, part5_edits, part5_tools,\n"
        "  review5_edits and review5_scenarios each call it (a grep); part4_common calls none and is imported by the build and the tools;\n"
        "  part5_snapshot_build runs util/ad-hoc/2026-12-03_lmu_reeval_l1_build.py in process (its main), which calls it; the build labels its\n"
        "  outputs through C.PREREG_VERSION (16 uses; part 5's C5-8);\n"
        "- \"24 of 24 cells as delivered and 20 as edited\": l1/determinability.json, review5_counts_both_ways.determinable_cells {as_delivered 24,\n"
        "  as_edited 20};\n"
        "- the per-round additions and bearing counts both ways and \"6,890 kept records never sought either way\": the same, stopping_rule_both_ways\n"
        "  (as_delivered: 68, 280, 167, 90, 68 eligible; 63, 243, 138, 66, 45 bearing; as_edited: 68, 279, 167, 90, 68; 63, 242, 138, 66, 45;\n"
        "  kept_never_sought 6890 both; state NOT MET both); RULINGS_NEEDED.txt's accounting paragraph (as edited);\n"
        "- \"2,599 ..., 48 ... and 847\": l1/prisma.json, stopping_rule.coverage_limit_part5 (records_coded_unread_not_screened 2599,\n"
        "  kept_retrieved_not_assessed 48, reports_sought_not_retrieved 847);\n"
        "- Ito et al.'s \"R2 of 0.000344 under R3's B\" and Wolff and Echterling's lower bound: RULINGS_NEEDED.txt (R3's \"Ito et al.: R2\n"
        "  0.000344\"; the as-edited paragraph's \"its one-sided lower bound above 0\"); the log rows of " + T + " name both;\n"
        "- session 8's probes: tmp/reeval/s8/r1_scope_probe.json (a: 24 of 24 determinable; PR-5.4 h 1 and 2 \"values 1 (fons-lstm-hit-1d ...)\")\n"
        "  and the eight effect ids among its parts1_4_candidates, each in parts 3 or 4 and kinds [\"market-wide\"]; its upper bound (b) keeps every\n"
        "  own-ticker cell at class 2, and an index effect (class 2 or 3) never enters PR-5.4 (classes 0 or 1); COMMON_RULES_S8.md states the\n"
        "  eight. Read for counts and ids only, never a value. The orchestrator keeps, edits or drops this clause;\n"
        "- \"no study cell beyond those the v1.1 row lists\": tmp/reeval/RUNNING_LOG.md from v1.3's merge (2026-12-11T13:32:54Z) to session 8's\n"
        "  start lists line L1's part 5 (literature), its two review lanes and editor, the rulings, the handoff and its validation, and session\n"
        "  8's literature probes only.\n",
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
        for m in mj.get("mentions", []):
            for p in m.get("pairs", []) + m.get("landing_extension", []):
                mention_new.append(f"{m['path']}:{m['line']}: {p['new']}")
        for s in mj.get("stale", []):
            for p in s.get("pairs", []):
                mention_new.append(f"{s['path']}:{s['line']} (stale): {p['new']}")
    nt = ["# new_text.txt -- every new or changed line (v1.4 draft, plan v0.10 changes, log row, script texts, version-mention texts)", "", "## The draft's added lines (diff from v1.3)", ""]
    nt += added + ["", "## The plan's new texts", ""]
    for pid, _s, old, new, _r in PLAN_CHANGES:
        old_lines = set(old.splitlines())
        nt += [f"[{pid}]"] + [ln for ln in new.splitlines() if ln not in old_lines] + [""]
    nt += ["## The log row", "", LOG_ROW_TEXT, "", "## The scripts' new texts (script_constants.txt)", ""] + script_new
    nt += ["", "## The version mentions' new texts (version_mentions.txt)", ""] + mention_new + [""]
    NEW_TEXT.write_text("\n".join(nt), encoding="utf-8")

    spell_path = HERE / "spelling_check.txt"
    sp_lines = spell_path.read_text(encoding="utf-8").splitlines() if spell_path.is_file() else []
    sp_at = [i for i, ln in enumerate(sp_lines) if ln.startswith("GATED tmp/reeval/v1_4/new_text.txt")]
    if sp_at and sp_at[0] + 1 < len(sp_lines):
        spelling = ("The American-spelling check on `new_text.txt` (`spelling_check.txt`, with a control that finds four British forms) "
                    "reports " + sp_lines[sp_at[0] + 1].strip() + " (gated; the files that quote v1.3's British text are listed there, not gated).")
    else:
        spelling = "The American-spelling check runs on `new_text.txt` after this build (`spelling_check.txt`)."
    write_changes_md(num_report, fidelity, spelling)

    draft_sha = sha256_bytes(OUT.read_bytes())
    report = {
        "generated_utc": time.strftime("%Y-%m-%dT%H:%M:%SZ", time.gmtime()),
        "script": {"path": "tmp/reeval/v1_4/build_draft.py", "sha256": sha256_bytes(Path(__file__).read_bytes())},
        "inputs": {"v1_3": V13_SHA256, "rulings_needed": RULINGS_SHA256, "proposed_prereg_note_part5": P5NOTE_SHA256, "log": LOG_SHA256, "plan_v0_9": PLAN_SHA256},
        "draft": {"path": "tmp/reeval/v1_4/preregistration_phase1_v1_4_DRAFT.md", "sha256": draft_sha, "lines": draft.count("\n"), "note": "a DRAFT: v1.4's sha256 is fixed only after the fidelity review"},
        "changes": len(CHANGES),
        "inversion_gives_v1_3": True,
        "choice_check": choice,
        "fidelity_self_check": fidelity,
        "numbers_check": {"moved": moved, "bookkeeping_allowed": bookkeeping, "per_change": num_report},
        "long_body_lines": {"new_lines_over_120": long_lines, "v1_3_body_lines_over_120": long_v13},
        "plan": {"changes": len(PLAN_CHANGES), "inversion_gives_v0_9": True, "applied_sha256": sha256_bytes(PLAN_APPLIED.read_bytes())},
        "diff_added_lines": len(added),
        "python": sys.version,
    }
    REPORT.write_text(json.dumps(report, indent=1, ensure_ascii=False) + "\n", encoding="utf-8")
    print(json.dumps({"changes": len(CHANGES), "inversion": True, "choice": choice, "fidelity": "ok", "rulings": len(fidelity), "numbers_moved": moved, "plan_changes": len(PLAN_CHANGES), "draft_sha256": draft_sha, "lines": draft.count("\n"), "long_new_body_lines": len(long_lines)}))
    return 0


if __name__ == "__main__":
    sys.exit(main())
