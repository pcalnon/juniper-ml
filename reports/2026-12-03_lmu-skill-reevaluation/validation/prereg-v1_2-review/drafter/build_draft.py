#!/usr/bin/env python3
"""Build the Phase-1 pre-registration's v1.2 DRAFT from v1.1 by exact, listed replacements, and the plan's v0.8 changes.

Project: juniper-ml
Sub-Project: LMU skill-study reevaluation arc -- Phase-1 pre-registration v1.2 (draft), lane D
Application: scratch builder for the v1.2 drafter (tmp/reeval/v1_2/; not a util/ script)
Author: Paul Calnon
Version: 0.1.0
License: MIT License
Created: 2026-12-09
Status: DRAFT scratch, written under the brief tmp/reeval/briefs/PREREG_V1_2_DRAFT.md
Retire when: RETAINED (the change list is the record of what v1.2 moves)
Related: tmp/reeval/v1_2/frozen/ (v1.1 705b5d9e..., its log, RULINGS_NEEDED.txt 7c92da9b..., plan v0.7 d0f17770...),
         tmp/reeval/v1_1/build_draft.py (the model), tmp/reeval/v1_2/script_constants.py (script_edits.json)

Every change is (id, section, old, new, ruling, post hoc, notes). Each `old` must occur exactly once in the text it is
applied to; changes apply in order. The builder then undoes every change in reverse order and requires the result to
equal v1.1 byte for byte, which proves that no byte outside the listed spans moved (v1.1's British spellings outside
them included). It also checks, from the frozen RULINGS_NEEDED.txt itself, that each ruling's candidate-A "Text:"
appears in the draft word for word, up to the adaptations CHANGES.md records (fidelity self-check), and that no number
in any changed span moves (numbers check). The plan's changes are applied to the frozen plan v0.7 the same way.

Outputs (this directory): preregistration_phase1_v1_2_DRAFT.md, v1_1_to_v1_2_DRAFT.diff, CHANGES.md, plan_v0_8.md,
plan_v0_8_APPLIED.md (the plan with the changes applied, placeholders unfilled), log_row.txt, new_text.txt (every new
or changed line, for the spelling check), build_report.json.

    PYTHONDONTWRITEBYTECODE=1 /opt/miniforge3/envs/JuniperCascor1/bin/python -B tmp/reeval/v1_2/build_draft.py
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
V11 = FROZEN / "preregistration_phase1_v1_1.md"
V11_SHA256 = "705b5d9e6f39e8851c62e477bc611dd331ff22108c1301ffb6090b83b13bcf2d"
RULINGS = FROZEN / "RULINGS_NEEDED.txt"
RULINGS_SHA256 = "7c92da9b0a423412f64891a3c846e2bfcd722b26c978c1634ce3104597574319"
LOG = FROZEN / "preregistration_phase1_log.md"
LOG_SHA256 = "bc4e77f4141cfc358595f5dd2cae18c8f8a1b33c2a04eaf82a76a7b520b208c9"
PLAN = FROZEN / "plan_v0_7.md"
PLAN_SHA256 = "d0f177702bff6f0f91e8943bc229b2ed778936a3577445b7cf3b1e1dec52258b"
SCRIPT_EDITS = HERE / "script_edits.json"

OUT = HERE / "preregistration_phase1_v1_2_DRAFT.md"
DIFF = HERE / "v1_1_to_v1_2_DRAFT.diff"
CHANGES_MD = HERE / "CHANGES.md"
PLAN_MD = HERE / "plan_v0_8.md"
PLAN_APPLIED = HERE / "plan_v0_8_APPLIED.md"
LOG_ROW = HERE / "log_row.txt"
NEW_TEXT = HERE / "new_text.txt"
REPORT = HERE / "build_report.json"

T = "2026-12-08T04:30:09Z"
NBSP = " "
NOTE_L1 = "notes/JUNIPER_2026-12-03_JUNIPER-RECURRENCE_LMU-AND-EQUITIES-FORECASTING-LITERATURE-REVIEW.md"
NOTE_L4 = "notes/JUNIPER_2026-12-07_JUNIPER-RECURRENCE_LMU-KNOWN-GOOD-IMPLEMENTATION-COMPARISON.md"
REEVAL = "reports/2026-12-03_lmu-skill-reevaluation"


def att(n: int) -> str:
    """The attribution every carried ruling text ends with."""
    return f"(ruling R{n} of {T}, post hoc: PR-0.5)"


def wrap(text: str, first: str = "    ", rest: str = "    ", width: int = 118) -> str:
    """Wrap one paragraph as v1.1 wraps (about 118 columns), never inside a ruling's attribution."""
    protected = re.sub(r"ruling R\d+ of 2026-12-08T04:30:09Z, post hoc: PR-0\.5", lambda m: m.group(0).replace(" ", NBSP), text)
    lines = textwrap.wrap(protected, width=width, initial_indent=first, subsequent_indent=rest, break_long_words=False, break_on_hyphens=False)
    return "\n".join(lines).replace(NBSP, " ")


# The carried words, each a ruling's candidate-A "Text:" (frozen RULINGS_NEEDED.txt) as placed; check_fidelity()
# derives each from the file itself and requires it in the draft.
R9 = "A source that registers several primary hypotheses and names none as its headline counts the median over them; a hypothesis it later reports as replicated is not thereby its headline"
R5 = "A source's median over its reported specifications is taken over the specifications' R2 values, each mapped by PR-2.3 first, with its sign"
R4 = "Among a source's effects at (h, kind) of the same standing and class, the one whose own horizon H is nearest h (the smallest max(H/h, h/H)) counts; a remaining tie goes to the effect the catalog lists first"
R11 = "A headline that is the best of the reported specifications on the evaluation results is widened unless the source shows it fixed before its test"
R3 = "or computed from the R2 values against a common benchmark that the source reports for the model and for the historical mean on the same rows, from which the ratio of mean squared errors follows exactly"
R12A = "where the source reports the historical mean to be the worse benchmark on the rows of the counted effect"
R12B = "a statement about another sample, or a reason given for using a zero benchmark, does not cover them"
R2B = "S1 grades how a specification's architecture and settings were chosen; a later release date alone is not a failure"
R7 = "An input is shown available at forecast time only if its time stamp precedes the forecast time and any estimate it depends on (a principal component, a fitted conditional variance) uses data before the forecast date; a stated one-period lag alone shows neither; not shown is UNCLEAR"
R1 = "Where PR-2.2 counts the median over a source's reported specifications, S2 grades every specification the median is taken over, and the worst grade (FAIL over UNCLEAR over PASS) is the unit's"
R6 = "A sentiment lexicon or other scoring rule built by others from text is a pretrained model: PASS only if it was published, or its corpus ends, before the evaluation period begins; UNCLEAR if neither is stated"
R2A = "For a pretrained model re-trained or re-issued at dates inside the evaluation period, the cut-off is read per forecast: each forecast's model state must have a stated cut-off before that forecast's target window"
R8 = "Individual stocks a source names without a stated ex-ante selection rule, listed at its writing and evaluated over an earlier period, are survivors used back in time: FAIL. A set drawn from a stated source without a stated rule, its members not named, is UNCLEAR"
R10 = "A copy at a location OpenAlex or RePEc lists, or on an author's own page, is an admitted route even when it reposts a publisher's PDF; its host, the host's owner and any download stamp are recorded with the entry"

# Reconciliations (each the smallest text that makes a ruling and the v1.1 text beside it both hold).
REC_R11 = ", so that, without that showing, it is read as a headline chosen after the results were seen"
REC_R2 = ", so that for such a model ruling (i) reads each forecast's target window in place of the evaluation period"

SCOPE_HEAD = (
    "add no eligible source bearing on E5 or PES, each round complete or complete within its stated keyword filters "
    f"(the Overtoad's ruling of {T}, which scopes the rule; post hoc: PR-0.5; PR-0.7 (21)):"
)
SCOPE_BEARS = (
    "Bearing on E5 or PES: an eligible source bears on E5 or PES when PR-5.1 lets it bear on them, that is when it "
    "reports its own out-of-sample evaluation of forecasts of an equity return target (a stock's, a portfolio's or an "
    "index's return, or its direction) at a horizon within a factor 4 of a grid horizon (PR-2.2), whether or not PR-2.3 "
    "maps its statistic or PR-5.2's screen passes it; a source whose out-of-sample effects are all on volatility (E5 and "
    "PES concern return targets: PR-2.2, PR-5.4) or on another asset class does not. This is the catalog's `bears_on_e5` "
    f"flag that line L1's part 3 counted toward the rule (`{NOTE_L1}`, Part 1.3; `{REEVAL}/l1/prisma.json`, "
    "`stopping_rule`), as line L1's protocol defines it from PR-5.1: \"only equity sources (stocks, portfolios, indexes) "
    f"with an out-of-sample evaluation\" (`{REEVAL}/l1/protocol.md`, section 1);"
)
SCOPE_COMPLETE = (
    "Complete: a round counts toward the rule only when it is complete or complete within its stated keyword filters. "
    "It is complete when every candidate of each of its seeds (each reference and each citer; the round's seeds as line "
    f"L1's part-3 protocol defines them: `{REEVAL}/l1/protocol_part3.md`, P3-8) has been screened at title level, and "
    "every record kept at title level has been assessed in full text (cataloged, or excluded with a full-text code) or "
    "logged as not retrievable with the routes tried, no record being left budget-coded (E-PRIORITY or E-BUDGET) or kept "
    "and never sought (P3-8);"
)
SCOPE_FILTERS = (
    "Complete within its stated keyword filters: a round meets the test above with each keyword-filtered forward set's "
    "candidates taken to be the citers that match the filter its logged query states, every one of them screened at "
    "title level (a first page or a most-cited subset of them does not suffice), and the citers outside the filter left "
    "unscreened (P3-8; line L1's note, Part 1.3);"
)
SCOPE_REVIEWS = (
    "Reviews and surveys: a review or survey, coded discovery only (PR-5.1, ruling (m)), never counts toward the rule, "
    "whether it is cataloged or coded discovery only at title level and whatever another screen coded the same record: "
    "it bears on E5 or PES only through the primary sources it finds, which count when they are cataloged, and a record "
    "coded discovery only at title level is not kept for full text, so it leaves its round's completeness unchanged."
)
CARRY = (
    "Carried by v1.2 for L5's pre-registration to fix, as carry items and not rulings (each found after the results it "
    "comes from had been read; neither changes a rule here): which value an own-ticker median takes for an effect whose "
    "mapped R2 is that of the cross-sectionally demeaned target, Wong et al.'s and Wolff and Echterling's among them, the "
    "value as mapped or that value multiplied by the target's idiosyncratic share, as PR-2.3 multiplies it before it "
    f"meets a raw-return SESOI (line L1's part-3 result review, C3-16: `{NOTE_L1}`, Part 5; no cell's state moves "
    "through it); and, for T1.1, line L4's finding that Figure 3's rising error is the paper code's read misalignment, "
    "so that a comparison of a fitted readout with the analytic decoder with C4's calibration reads each delay at its "
    "sample's center (rho = (s + 0.5)/theta under equation (4)'s drive, (s - 0.5)/theta under the model's), theta = "
    f"T + 0.5 with rho = s/T being aligned at delay T alone (`{NOTE_L4}`, Parts 6 and 11)."
)

DEP21 = (
    "(21) snowballing stops after two rounds that add no eligible source bearing on E5 or PES, each round complete or "
    "complete within its stated keyword filters (PR-5.6), where the plan's Part 6 has snowballing stop \"when two rounds "
    f"add no eligible source\"; post hoc (the Overtoad's ruling of {T})."
)

PH = "post hoc: PR-0.5"
ADAPT_PREFIX = "the locator prefix of the Text (where to place it, not words to carry) dropped"

# (id, section, old, new, ruling, post hoc, notes)
CHANGES: list[tuple[str, str, str, str, str, str, str]] = [
    (
        "C01", "Header: version line",
        "**Version**: v1.1 -- the Phase-1 pre-registration of record: v1.0 (after review round 1 (three lanes) and a second look (two lanes), pushed 2026-12-03) amended by the Overtoad's rulings of 2026-12-04T01:35:00Z, 07:21:04Z and 2026-12-05T10:01:10Z, verbatim in the log (Part 10), and checked by a one-lane fidelity review; it binds from its push (PR-0.3, PR-0.5).",
        "**Version**: v1.2 -- the Phase-1 pre-registration of record: v1.1 (v1.0, after review round 1 (three lanes) and a second look (two lanes), pushed 2026-12-03, amended by the Overtoad's rulings of 2026-12-04T01:35:00Z, 07:21:04Z and 2026-12-05T10:01:10Z and checked by a one-lane fidelity review, pushed 2026-12-07) amended by the Overtoad's rulings of " + T + " (R1 to R12, and PR-5.6's stopping rule scoped), verbatim in the log (Part 10), and checked by a one-lane fidelity review; it binds from its push (PR-0.3, PR-0.5).",
        "Brief item 5 (the version line); PR-0.5 (a change after the push is a new version)", "no (records the version)",
        "The rest of the line (PR-1.3 ratified; each post hoc change labeled where made) stays true and is unchanged.",
    ),
    (
        "C02", "Header: sha256 line",
        "in the plan's v0.7 and in the arc's running log (`tmp/reeval/RUNNING_LOG.md`). v1.0's sha256 was `8f1612320afbaa089b0b53ef1fe1ab3e5683ddc86a1236b2d9f50483c57e44ba`.",
        "in the plan's v0.8 and in the arc's running log (`tmp/reeval/RUNNING_LOG.md`). v1.0's sha256 was `8f1612320afbaa089b0b53ef1fe1ab3e5683ddc86a1236b2d9f50483c57e44ba`, and v1.1's `" + V11_SHA256 + "`.",
        "Brief item 5 (v1.2's own sha256 cannot appear in its bytes: where it is recorded, with the plan's v0.8; v1.1's beside v1.0's)", "no",
        "\"recorded outside them as v1.0's was\" kept: still true, and the brief asks only for v1.1's value beside v1.0's.",
    ),
    (
        "C03", "Header: owner rulings",
        "The rulings of 2026-12-04 and 2026-12-05 that this version carries are verbatim in the log, `preregistration_phase1_log.md` (Part 10).",
        "The rulings of 2026-12-04, 2026-12-05 and 2026-12-08 that this version carries are verbatim in the log, `preregistration_phase1_log.md` (Part 10), and the candidate texts ruled on at " + T + ", whose words it carries, in `" + REEVAL + "/validation/prereg-v1_2-rulings/RULINGS_NEEDED.txt`.",
        "Brief item 5 (the owner-rulings line, 2026-12-08 added); names where R1 to R12's words come from", "no",
        "R1 to R12 are named only by that file and the log; the header now points at both.",
    ),
    (
        "C04", "PR-0.7 (new departure (21))",
        "    most conservative, or a stationary block bootstrap\"; post hoc (the Overtoad's ruling of 2026-12-05T10:01:10Z).\n",
        "    most conservative, or a stationary block bootstrap\"; post hoc (the Overtoad's ruling of 2026-12-05T10:01:10Z);\n" + wrap(DEP21, "  - ", "    ") + "\n",
        "Brief item 4; the scoped stopping rule (" + T + ") departs from the plan's Part 6 (\"Snowballing stops when two rounds add no eligible source.\")", "yes",
        "(20)'s closing period becomes a semicolon. Every other ruling was checked against the plan (CHANGES.md, \"Departures\"): none departs.",
    ),
    (
        "C05", "PR-2.2, eligible effects (R9)",
        "    specification, or the median over its reported specifications if it names no headline. A headline chosen among\n",
        "    specification, or the median over its reported specifications if it names no headline.\n" + wrap(R9 + " " + att(9) + ".") + "\n    A headline chosen among\n",
        "R9 (" + T + ", \"Confirm all four\"): candidate A", "yes (" + PH + ")",
        "ADAPTATION: " + ADAPT_PREFIX + " (\"PR-2.2: \"); first letter capitalized to start a sentence; placed after the sentence it specifies (the median where a source names no headline). "
        + "Each R sentence starts its own line, so v1.1's \"A headline chosen among\" moves to the next line (no word changes). "
        + "AMBIGUITY (for the fidelity review): \"the median over them\" (the registered hypotheses) beside v1.1's \"the median over its reported specifications\": "
        + "they coincide in the case ruled (Upadhyay's daily hypotheses H9 and H11 are its daily specifications); R9 is read as the special case.",
    ),
    (
        "C06", "PR-2.2, eligible effects (R5)",
        att(9) + ".\n    A headline chosen among\n",
        att(9) + ".\n" + wrap(R5 + " " + att(5) + ".") + "\n    A headline chosen among\n",
        "R5 (" + T + ", \"Adopt all six A\"): candidate A", "yes (" + PH + ")",
        "ADAPTATION: " + ADAPT_PREFIX + " (\"PR-2.2: \"); first letter capitalized. No conflict with PR-2.3's \"(mean IC)^2 ..., never the mean of IC^2\", which averages one specification's ICs over dates, not specifications.",
    ),
    (
        "C07", "PR-2.2, eligible effects (R4)",
        att(5) + ".\n    A headline chosen among\n",
        att(5) + ".\n" + wrap(R4 + " " + att(4) + ".") + "\n    A headline chosen among\n",
        "R4 (" + T + ", \"Adopt all six A\"): candidate A", "yes (" + PH + ")",
        "ADAPTATION: " + ADAPT_PREFIX + " (\"PR-2.2: \"); first letter capitalized. Carried verbatim: \"(h, kind)\" beside v1.1's \"(h, k)\". AMBIGUITY: \"of the same standing\" is not a v1.1 term (protocol_part3.md P3-1's order: a value mapped by PR-2.3, then an (O1) bound, then the headline, then the nearest class, then catalog order); left as ruled.",
    ),
    (
        "C08", "PR-2.2, eligible effects (R11; reconciled with ruling (g))",
        "    winner's curse that PES's median avoids across sources.\n",
        "    winner's curse that PES's median avoids across sources.\n" + wrap(R11 + " " + att(11) + REC_R11 + ".") + "\n",
        "R11 (" + T + ", \"A for both\"): candidate A", "yes (" + PH + ")",
        "ADAPTATION: " + ADAPT_PREFIX + " (\"PR-2.2: \"); first letter capitalized. RECONCILIATION with ruling (g) of 2026-12-05T10:01:10Z, which the log words "
        + "\"PR-2.2 widens only a headline the source chose after seeing its evaluation results\": the clause \"" + REC_R11.lstrip(", ") + "\" makes R11's best-of headline "
        + "(not shown fixed before its test) a case of (g)'s \"chosen after the results were seen\", so both hold; it is protocol_part3.md P3-2's own reading "
        + "(\"the headline is the maximum over its reported specifications ...\"; \"Neither shown: widened when the headline is also the best\").",
    ),
    (
        "C09", "PR-2.3, R2 against the historical mean (R3, with ruling (h))",
        "    historical mean on the same rows, R2 = 1 - MSE_model / MSE_mean (the Overtoad's ruling of 2026-12-05T10:01:10Z; post hoc: PR-0.5);\n",
        "    historical mean on the same rows, R2 = 1 - MSE_model / MSE_mean (the Overtoad's ruling of 2026-12-05T10:01:10Z; post hoc: PR-0.5),\n" + wrap(R3 + " " + att(3) + ";") + "\n",
        "R3 (" + T + ", \"Adopt all six A\"): candidate A", "yes (" + PH + ")",
        "ADAPTATION: the Text's \"PR-2.3, ruling (h): ...\" elides v1.1's (h) clause, which stays; the carried words follow it after a comma (v1.1's \";\" moves to the end). AMBIGUITY: candidate A's answer and the log say \"labeled computed\"; the Text does not; v1.2 carries the Text (the clause's own word \"computed\" marks the value), and the fidelity review may add the label.",
    ),
    (
        "C10", "PR-2.3, R2 against a zero forecast (R12, with ruling (O1))",
        "    on the same rows: a lower bound on the R2 against the historical mean (the mean's larger squared error makes that\n",
        wrap("on the rows of the counted effect (" + R12B + "; ruling R12 of " + T + ", post hoc: PR-0.5): a lower bound on the R2 against the historical mean (the mean's larger squared error makes that") + "\n",
        "R12 (" + T + ", \"A for both\"): candidate A", "yes (" + PH + ")",
        "ADAPTATION: the Text replaces (O1)'s \"on the same rows\" with \"on the rows of the counted effect\" (its \"...\" elides the clause's start, which stays); its \"; a statement ... does not cover them\" is set in parentheses with the attribution so that it joins before the colon that introduces the bound. v1.1's following words are rewrapped inside the span, unchanged.",
    ),
    (
        "C11", "PR-5.2, S1 (R2, second sentence)",
        "    tuning on it;\n",
        "    tuning on it.\n" + wrap(R2B + " " + att(2) + ";") + "\n",
        "R2 (" + T + ", \"Adopt all six A\"): candidate A, its second sentence (S1)", "yes (" + PH + ")",
        "ADAPTATION: R2's Text holds an S2 sentence and an S1 sentence; each is placed in the grade it names (the S2 sentence at C15). v1.1's \"tuning on it;\" ends with a period so that the carried sentence starts a new one; the bullet's \";\" moves to the end.",
    ),
    (
        "C12", "PR-5.2, S2 (R7)",
        "the cut-off is undisclosed: the Overtoad's ruling of 2026-12-05T10:01:10Z,\n    post hoc, PR-0.5);\n",
        "the cut-off is undisclosed: the Overtoad's ruling of 2026-12-05T10:01:10Z,\n    post hoc, PR-0.5).\n" + wrap(R7 + " " + att(7) + ";") + "\n",
        "R7 (" + T + ", \"Confirm all four\"): candidate A", "yes (" + PH + ")",
        "ADAPTATION: " + ADAPT_PREFIX + " (\"PR-5.2, S2: \"); first letter capitalized; v1.1's S2 parenthesis now ends a sentence (\").\") and the bullet's \";\" moves to the end of the S2 chain (C12 to C15).",
    ),
    (
        "C13", "PR-5.2, S2 (R1)",
        att(7) + ";\n",
        att(7) + ".\n" + wrap(R1 + " " + att(1) + ";") + "\n",
        "R1 (" + T + ", \"Adopt all six A\"): candidate A", "yes (" + PH + ")",
        "ADAPTATION: " + ADAPT_PREFIX + " (\"PR-5.2, S2: \"); first letter capitalized. AMBIGUITY: \"the unit's\" names protocol_part3.md P3-1's unit (one counted specification and the claim its effect rests on), a term v1.1 does not define; carried as ruled.",
    ),
    (
        "C14", "PR-5.2, S2 (R6, with ruling (i))",
        att(1) + ";\n",
        att(1) + ".\n" + wrap(R6 + " " + att(6) + ";") + "\n",
        "R6 (" + T + ", \"Adopt all six A\"): candidate A", "yes (" + PH + ")",
        "ADAPTATION: " + ADAPT_PREFIX + " (\"PR-5.2, S2 with ruling (i): \"); first letter capitalized. No reconciliation needed: R6 states PASS and UNCLEAR for a lexicon, and ruling (i)'s FAIL (training data reaching into the evaluation period) still applies where a stated corpus end is in it.",
    ),
    (
        "C15", "PR-5.2, S2 (R2, first sentence; reconciled with ruling (i))",
        att(6) + ";\n",
        att(6) + ".\n" + wrap(R2A + " " + att(2) + REC_R2 + ";") + "\n",
        "R2 (" + T + ", \"Adopt all six A\"): candidate A, its first sentence (S2)", "yes (" + PH + ")",
        "ADAPTATION: " + ADAPT_PREFIX + " (\"PR-5.2, S2 with ruling (i): \"); first letter capitalized. RECONCILIATION with ruling (i) of 2026-12-05T10:01:10Z (v1.1: \"PASS only where they provably end before the evaluation period begins ..., FAIL where they reach into it\"): a re-issued model's later states train on data inside the evaluation period, which (i) read whole-period fails and R2 passes per forecast; the clause \"" + REC_R2.lstrip(", ") + "\" makes (i) read per forecast for such a model, so both hold.",
    ),
    (
        "C16", "PR-5.2, S3 (R8)",
        "  - S3: survivorship handled (a universe fixed ex ante, or delistings included);\n",
        "  - S3: survivorship handled (a universe fixed ex ante, or delistings included).\n" + wrap(R8 + " " + att(8) + ";") + "\n",
        "R8 (" + T + ", \"Confirm all four\"): candidate A", "yes (" + PH + ")",
        "ADAPTATION: " + ADAPT_PREFIX + " (\"PR-5.2, S3: \"); first letter capitalized; v1.1's \"included);\" ends with a period and the bullet's \";\" moves to the end; the Text's two sentences kept as two.",
    ),
    (
        "C17", "PR-5.6, claim discipline (R10)",
        "  UNVERIFIED and cannot enter S. The search log carries PRISMA 2020 counts; snowballing stops after two rounds that\n",
        "  UNVERIFIED and cannot enter S.\n" + wrap(R10 + " " + att(10) + ".", "  ", "  ") + "\n  The search log carries PRISMA 2020 counts; snowballing stops after two rounds that\n",
        "R10 (" + T + ", \"Confirm all four\"): candidate A", "yes (" + PH + ")",
        "ADAPTATION: " + ADAPT_PREFIX + " (\"Claim discipline (PR-5.6): \"); first letter capitalized; placed after the claim-discipline clauses, before the search log's sentence, which keeps its words on its own line. AMBIGUITY: \"admitted route\" is not a v1.1 term (read: a location a raw fetch, PR-5.6's first clause, may be made from); carried as ruled.",
    ),
    (
        "C18", "PR-5.6, the stopping rule (scoped) with its definitions",
        "  The search log carries PRISMA 2020 counts; snowballing stops after two rounds that\n  add no eligible source.\n",
        "  The search log carries PRISMA 2020 counts; snowballing stops after two rounds that\n" + wrap(SCOPE_HEAD, "  ", "  ") + "\n"
        + wrap(SCOPE_BEARS, "  - ", "    ") + "\n" + wrap(SCOPE_COMPLETE, "  - ", "    ") + "\n"
        + wrap(SCOPE_FILTERS, "  - ", "    ") + "\n" + wrap(SCOPE_REVIEWS, "  - ", "    ") + "\n",
        "PR-5.6's stopping rule scoped (" + T + ", \"Scope rule, part 4 first\"): only additions that bear on E5 or PES count, and a round complete within its stated keyword filters counts toward the rule (answers part 3's p3-e)", "yes (" + PH + ")",
        "The ruling's words are the log's (no candidate Text exists for it). ADAPTATION: \"each round complete or complete within its stated keyword filters\": "
        + "the ruling's answer to p3-e presupposes that only complete rounds count (protocol_part3.md P3-8; without it \"a round complete within its filters counts\" would say nothing); "
        + "v1.1's \"two rounds\" is kept, not P3-8's \"two consecutive complete rounds\" (no ruling adds \"consecutive\": AMBIGUITY for the fidelity review). "
        + "DEFINITIONS (brief item 2): \"bears on E5 or PES\" as part 3 counted it (the catalog's bears_on_e5 flag: the L1 note's Part 1.3 table and "
        + "prisma.json's stopping_rule.rounds.additions_bearing_on_e5_or_pes, built by util/ad-hoc/2026-12-03_lmu_reeval_l1_build.py rounds_accounting()), "
        + "defined by l1/protocol.md section 1 from PR-5.1, with the return-target and factor-4 limits PR-2.2 and PR-5.4 already impose (as the flags' own reasons apply them); "
        + "\"complete within its stated keyword filters\" from P3-8 and the L1 note's Part 1.3 (\"matching less screened\"). "
        + "READING FOR THE ORCHESTRATOR TO CONFIRM: the last sub-bullet (reviews and surveys) settles p3-d's and p3-h's effect on the rule (CHANGES.md, \"p3-d and p3-h\"). "
        + "P3-8's \"always said so\" (a round's state reported as within its filters) is not carried: it is not part of the ruling.",
    ),
    (
        "C19", "Part 9 (two carry items for L5's pre-registration)",
        "ALIGNMENT is E1's), reported beside it and deciding no share. PR-6.6 and PR-7.5 stand.\n",
        "ALIGNMENT is E1's), reported beside it and deciding no share. PR-6.6 and PR-7.5 stand.\n\n" + wrap(CARRY, "", "") + "\n",
        "Brief item 6: the two items the handoff's item 3 names for L5 that v1.1's Part 9 lacks (C3-16: RULINGS_NEEDED.txt's last paragraph; L4's T1.1 item: tmp/reeval/l4/editor/PROPOSED_ISSUE_COMMENTS_corrections.txt, item 2)", "no (carry items, not rulings)",
        "Checked first: v1.1's Part 9 names \"the PES_h,k values (PR-2.2, from L1's catalogue)\" and \"the known outcomes and tolerances of tier 1 and tier 2\" but neither which value an own-ticker median takes for a cross-sectionally demeaned R2 nor T1.1's read at the sample's center. Sources cited are landed notes (the L1 note's Part 5, the L4 note's Parts 6 and 11), not scratch paths.",
    ),
]

# The plan's v0.8 changes forced by v1.2: (id, section, old, new, reason). Placeholders the orchestrator fills at landing.
FILL_DATE = "{DATE}"
FILL_SHA = "{V1_2_SHA256}"
FILL_RECORD = "{V1_2_RECORD}"
PART_14_7 = (
    "### 14.7 The Phase-1 pre-registration v1.2 (v0.8, " + FILL_DATE + ")\n\n"
    + wrap(
        "`reports/2026-12-03_lmu-skill-reevaluation/preregistration_phase1.md` v1.2, sha256 `" + FILL_SHA + "`, after a one-lane "
        "fidelity review (`" + FILL_RECORD + "`), replaces v1.1 (sha256 `" + V11_SHA256 + "`, Part 14.6), frozen as "
        "`reports/2026-12-03_lmu-skill-reevaluation/validation/frozen/prereg_v1_1.md`. It carries the Overtoad's rulings of "
        + T + " logged in `reports/2026-12-03_lmu-skill-reevaluation/preregistration_phase1_log.md`, asked after line L1's "
        "part 3 with the candidate texts whose words it carries "
        "(`reports/2026-12-03_lmu-skill-reevaluation/validation/prereg-v1_2-rulings/RULINGS_NEEDED.txt`): before any PES "
        "value, S2 graded over every specification a source's median is taken over (R1), a pretrained model re-trained "
        "inside the evaluation period read per forecast, with S1 grading how a specification's architecture and settings "
        "were chosen (R2), an R2 against the historical mean computed from R2 values against a common benchmark (R3), the "
        "nearest-horizon tie-break among a source's effects (R4), the median taken over mapped values (R5) and a sentiment "
        "lexicon graded as a pretrained model (R6); line L1's part-3 regrades confirmed (an input shown available at "
        "forecast time only by its time stamp and its estimation window, R7; hand-named current large caps as survivors, "
        "R8; the median over a source's registered hypotheses, R9), with reposted copies admitted and their provenance "
        "recorded (R10); before any E5 verdict, a headline that is the best of the reported specifications widened unless "
        "shown fixed before its test (R11) and an (O1) bound only on the rows of the counted effect (R12); and PR-5.6's "
        "stopping rule scoped to additions that bear on E5 or PES, a round complete within its stated keyword filters "
        "counting toward it. Each is labeled post hoc where its PR-0.5 requires; none moves a number. It adds one "
        "departure from this plan, twenty-one in all (its PR-0.7 (21)): the stopping rule, where Part 6 had snowballing "
        "stop when two rounds add no eligible source (Part 6 now says so). Its PR-0.7 (1) to (17) stay aligned by "
        "reference only, as Part 14.6 records; (18) to (21) are aligned in the body. Its Part 9 also carries two items for "
        "L5's pre-registration, neither a ruling: which value an own-ticker median takes for a cross-sectionally demeaned "
        "R2 (line L1's C3-16) and T1.1's read at each delay's sample center (line L4). The scripts that held v1.1's sha256 "
        "hold v1.2's from the same pull request.", "", "")
    + "\n"
)
N01_NEW = (
    "Of Parts 5 to 11, these lines have results on main, each indexed in `reports/2026-12-03_lmu-skill-reevaluation/README.md`: "
    "L0 (Part 5; juniper-ml#2778), LD (Part 5A; #2775), L1's parts 1 to 3 (Part 6; #2776, #2909, #2924), L2's part A "
    "(Part 7; #2912), L3 (Part 8; #2774, figure V4 #2785) and L4's reference environments and its comparisons C1 to C4 and "
    "C6 (Part 9; #2787, #2923). Not yet run: LD's re-selection under the pre-registration's PR-4.6, L1's part 4, L2's part B, "
    "L3's V7, L4's C5, L5 (Part 10) and S (Part 11)."
)
PLAN_CHANGES: list[tuple[str, str, str, str, str]] = [
    ("P01", "Status line (the version)", "**Status**: v0.7 -- the design of record", "**Status**: v0.8 -- the design of record",
     "v1.2 is recorded in a new Part 14.7 (as v1.1 moved the plan to v0.7)"),
    ("P02", "Status line (the pre-registration's versions)",
     "the Phase-1 pre-registration v1.0 recorded (Part 14.5) and its v1.1, which carries the Overtoad's rulings of 2026-12-04 and 2026-12-05, recorded (Part 14.6).",
     "the Phase-1 pre-registration v1.0 recorded (Part 14.5), its v1.1, which carries the Overtoad's rulings of 2026-12-04 and 2026-12-05, recorded (Part 14.6) and its v1.2, which carries the Overtoad's rulings of 2026-12-08, recorded (Part 14.7).",
     "v1.2 recorded (brief: the status line, v0.8, Part 14.7)"),
    ("P03", "Status line (finding N01: the stale sentence)", "Nothing in Parts 5 to 11 has been executed.", N01_NEW,
     "Finding N01 (`reports/2026-12-03_lmu-skill-reevaluation/validation/prereg_v1_1_record.md`, section 4; item 4 of "
     + "`prompts/thread-handoff_automated-prompts/HANDOFF_2026-12-08_lmu-reeval-s5-l4-l1p3-landed-rulings-logged-prereg-v1-2-next.md`): "
     + "the sentence is false since Phase 1's lines ran. Sources: the line sections of the evidence README, "
     + "`reports/2026-12-03_lmu-skill-reevaluation/README.md`, and each line's landing pull request (the log of commits to its "
     + "`reports/2026-12-03_lmu-skill-reevaluation/` subdirectory, read-only); the Part numbers checked against the plan's headings "
     + "(5 L0, 5A LD, 6 L1, 7 L2, 8 L3, 9 L4, 10 L5, 11 S)."),
    ("P04", "Part 6, search protocol (the stopping rule, aligned to PR-0.7 (21))",
     "Snowballing stops when two\nrounds add no eligible source.",
     "Snowballing stops when two\nrounds add no eligible source bearing on E5 or PES, each round complete or complete within its stated keyword\nfilters (the pre-registration's PR-5.6 and PR-0.7 (21)).",
     "The new departure (21), aligned in the body as v1.1's (18) to (20) were (Part 6's screen sentence cites \"PR-5.2 and PR-0.7 (18)\" the same way)"),
    ("P05", "Part 14.7 (new: v1.2 recorded)",
     "sha256 hold v1.1's from the same pull request.\n\n---\n\n## Appendix A",
     "sha256 hold v1.1's from the same pull request.\n\n" + PART_14_7 + "\n---\n\n## Appendix A",
     "Brief: a new Part 14.7 recording v1.2 in Part 14.6's style, with its new departure and the scripts' move; fill-ins at landing: " + FILL_DATE + ", " + FILL_SHA + ", " + FILL_RECORD),
]

LOG_ROW_TEXT = (
    "| {DATE} (push) | v1.2 | **v1.2 pushed** as a signed commit after a one-lane fidelity review (`{V1_2_RECORD}`, its files in "
    "`{V1_2_REVIEW_DIR}`); sha256 `{V1_2_SHA256}`, which replaces v1.1's in `preregistration_phase1.sha256` (v1.1's stays in "
    "this log's v1.1 row; v1.1 is frozen as `validation/frozen/prereg_v1_1.md`). It carries every ruling of " + T + " "
    "(PR-0.5), each in the rule it names, in the words of the candidate texts ruled on (`validation/prereg-v1_2-rulings/RULINGS_NEEDED.txt`): "
    "PR-5.2's S2 grades every specification a median is taken over, the worst grade the unit's (R1); a pretrained model "
    "re-trained or re-issued inside the evaluation period is read per forecast, ruling (i) reading each forecast's target "
    "window for it, and S1 grades how a specification's architecture and settings were chosen (R2); PR-2.3's ruling (h) "
    "also maps an R2 computed from the R2 values against a common benchmark (R3); PR-2.2 breaks a tie by the nearest "
    "horizon, then catalog order (R4), takes a source's median over mapped values (R5) and counts the median over "
    "registered hypotheses where none is named the headline (R9); a sentiment lexicon is a pretrained model under S2 "
    "(R6); S2 needs an input's time stamp and estimation window shown, a stated one-period lag alone not showing either "
    "(R7); S3 fails hand-named survivors (R8); the claim discipline admits reposted copies with their provenance recorded "
    "(R10); PR-2.2 widens a best-of headline unless it is shown fixed before its test, read as chosen after the results "
    "were seen (R11); PR-2.3's (O1) bound needs the worse-benchmark report on the rows of the counted effect (R12); and "
    "PR-5.6's stopping rule counts only additions that bear on E5 or PES, each round complete or complete within its "
    "stated keyword filters, what bearing on E5 or PES and completeness within the filters mean stated (so a review or "
    "survey never counts toward it). PR-0.7 gains (21). "
    "Part 9 gains two carry items for L5's pre-registration, neither a ruling (C3-16; T1.1's read at each delay's sample "
    "center). No number moves. Each is labeled post hoc where PR-0.5 requires. The scripts that held v1.1's sha256 "
    "({N_SCRIPTS}, re-grepped at landing) hold v1.2's from the same pull request (PR-0.3), and each one's own check accepts "
    "v1.2 and refuses v1.1, but one, which records the pre-registration without enforcing it, records the mismatch "
    "(`{V1_2_REVIEW_DIR}landing/prove_checks.json`); two of their refusal texts now say the script \"checks\" the "
    "pre-registration (v1.1's pre-push finding P-5); the outputs they wrote before it keep the sha256 they recorded, as "
    "computed (PR-8.1). | Read before it: everything the v1.1 row lists; line L1's part 3, its catalog and its counts as "
    "delivered and as edited by its result review (juniper-ml#2924: `l1/determinability.json`, `review3_counts_both_ways`), "
    "the review's findings and the scenarios behind each candidate (counts only); and line L4's comparisons C1 to C4 and "
    "C6 with the reference K5 (juniper-ml#2923). No PES value or E5 verdict had been computed. |"
)


def sha256_bytes(data: bytes) -> str:
    return hashlib.sha256(data).hexdigest()


def norm(text: str) -> str:
    return re.sub(r"\s+", " ", text.replace(NBSP, " ")).strip()


def cell(text: str) -> str:
    """One markdown table cell: whitespace runs (newlines included) collapsed, pipes escaped."""
    return norm(text).replace("|", "\\|")


def parse_candidate_a(rulings: str) -> dict[str, str]:
    """Each item's candidate A "Text:" from the frozen RULINGS_NEEDED.txt, whitespace-normalized."""
    out = {}
    blocks = re.split(r"\n(?=R\d+\. )", rulings)
    for block in blocks:
        m = re.match(r"R(\d+)\. ", block)
        if not m:
            continue
        a = block.find("\n A ")
        if a < 0:
            raise SystemExit(f"R{m.group(1)}: no candidate A")
        t = block.find('Text: "', a)
        end = block.find('"\n', t + 7)
        if t < 0 or end < 0:
            raise SystemExit(f"R{m.group(1)}: no Text for candidate A")
        out["R" + m.group(1)] = norm(block[t + 7 : end])
    return out


def cap(s: str) -> str:
    return s[0].upper() + s[1:]


def expected_fragments(texts: dict[str, str]) -> dict[str, list[str]]:
    """Derive, from each Text, the words v1.2 must hold: locator prefix dropped, first letter capitalized, final period
    dropped (each placement adds its attribution); R2 split by grade; R3 and R12 after their elisions."""
    def strip(text: str, prefix: str) -> str:
        if not text.startswith(prefix):
            raise SystemExit(f"Text does not start with {prefix!r}: {text[:60]!r}")
        return text[len(prefix):]

    f = {}
    f["R1"] = [cap(strip(texts["R1"], "PR-5.2, S2: ").rstrip("."))]
    r2 = strip(texts["R2"], "PR-5.2, S2 with ruling (i): ")
    s2, s1 = r2.split(". S1 grades ", 1)
    f["R2"] = [cap(s2), ("S1 grades " + s1).rstrip(".")]
    f["R3"] = [strip(texts["R3"], "PR-2.3, ruling (h): ... ").rstrip(".")]
    f["R4"] = [cap(strip(texts["R4"], "PR-2.2: ").rstrip("."))]
    f["R5"] = [cap(strip(texts["R5"], "PR-2.2: ").rstrip("."))]
    f["R6"] = [cap(strip(texts["R6"], "PR-5.2, S2 with ruling (i): ").rstrip("."))]
    f["R7"] = [cap(strip(texts["R7"], "PR-5.2, S2: ").rstrip("."))]
    f["R8"] = [cap(strip(texts["R8"], "PR-5.2, S3: ").rstrip("."))]
    f["R9"] = [cap(strip(texts["R9"], "PR-2.2: ").rstrip("."))]
    f["R10"] = [cap(strip(texts["R10"], "Claim discipline (PR-5.6): ").rstrip("."))]
    f["R11"] = [cap(strip(texts["R11"], "PR-2.2: ").rstrip("."))]
    r12 = strip(texts["R12"], "PR-2.3, (O1): '... ")
    if not r12.endswith("'."):
        raise SystemExit("R12's Text does not end as expected")
    a, b = r12[:-2].split("; ", 1)
    f["R12"] = [a, b, a + " (" + b]
    return f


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
    ("PR-0.7", ["C04"], "departure (21), the scoped stopping rule (brief item 4)"),
    ("PR-2.2", ["C05", "C06", "C07", "C08"], "R9, R5, R4, R11"),
    ("PR-2.3", ["C09", "C10"], "R3 (with ruling (h)), R12 (with (O1))"),
    ("PR-5.2", ["C11", "C12", "C13", "C14", "C15", "C16"], "R2 (S1), R7, R1, R6, R2 (S2, with ruling (i)), R8"),
    ("PR-5.6", ["C17", "C18"], "R10 (claim discipline), the stopping rule scoped (with its definitions)"),
    ("Part 9", ["C19"], "two carry items for L5 (not rulings: brief item 6)"),
]

DEPARTURES = [
    ("R1", "Part 6's screen sentence and Part 1.2's E5 row (each effect passes RQ9's screen, graded per claim)", "no: it says how PR-5.2 grades a median's specifications, which the plan does not address"),
    ("R2", "Part 6's screen items (look-ahead; tuning on the test period)", "no: per-forecast cut-offs are the look-ahead test; S1 on how a specification was chosen is the tuning test"),
    ("R3", "none (the mappings are the pre-registration's own: PR-0.7 (5))", "no"),
    ("R4", "none (PES is the pre-registration's own: PR-0.7 (3), (5))", "no"),
    ("R5", "none (as R4)", "no"),
    ("R6", "Part 6's screen items (look-ahead)", "no"),
    ("R7", "Part 6's screen items (look-ahead)", "no"),
    ("R8", "Part 6's screen items (survivorship)", "no"),
    ("R9", "none (as R4)", "no"),
    ("R10", "Part 6's claim discipline: \"fetched raw: its bytes through curl or an API (arXiv, Crossref, the publisher), never through a tool that returns a model's answer\"", "no: a reposted copy fetched by curl is raw bytes; the parenthesis names APIs, not every admitted host"),
    ("R11", "none (PR-2.2's widening and PR-5.4 are the pre-registration's own)", "no"),
    ("R12", "none ((O1) is the pre-registration's own)", "no"),
    ("Stopping rule scoped", "Part 6: \"Snowballing stops when two rounds add no eligible source.\"", "YES: PR-0.7 (21) (C04); the plan's Part 6 aligned in its v0.8 (plan_v0_8.md, P04)"),
]


def write_changes_md(num_report: dict, fidelity: dict, spelling: str) -> None:
    lines = [
        "# Pre-registration v1.2 DRAFT -- every change from v1.1",
        "",
        "Written 2026-12-09 by the v1.2 drafter, lane D (brief `tmp/reeval/briefs/PREREG_V1_2_DRAFT.md`). v1.1 is",
        f"`{REEVAL}/preregistration_phase1.md`, sha256 `{V11_SHA256}` (frozen copy:",
        "`tmp/reeval/v1_2/frozen/preregistration_phase1_v1_1.md`). The draft is `tmp/reeval/v1_2/preregistration_phase1_v1_2_DRAFT.md`;",
        "its exact byte diff from v1.1 is `tmp/reeval/v1_2/v1_1_to_v1_2_DRAFT.diff`.",
        "",
        "**How the draft was made, and what proves it.** `tmp/reeval/v1_2/build_draft.py` holds every change below as data (old",
        "text, new text, ruling, post hoc label, notes), requires each old text to occur exactly once, applies them in order,",
        "then undoes them in reverse order and requires the result to equal v1.1 byte for byte: no byte outside the listed",
        "spans moved, so v1.1's British spellings outside them are untouched (`build_report.json`: `inversion_gives_v1_1`).",
        "It parses each item's candidate-A \"Text:\" from the frozen `RULINGS_NEEDED.txt` (sha256 `" + RULINGS_SHA256[:16] + "...`) and",
        "requires its words in the draft, with only the adaptations listed below, each with its attribution, and none of them",
        f"already in v1.1 (`fidelity_self_check`: R1 to R12, {sum(len(v) for v in fidelity.values())} fragments, all found). It requires every number of every old",
        "span to survive in its new span (`numbers_check`). The plan's changes are applied to the frozen plan v0.7 the same",
        "way (`plan_v0_8.md`). " + spelling,
        "",
        "**Rulings carried** (verbatim in `" + REEVAL + "/preregistration_phase1_log.md`, the four rows of " + T + "; the words",
        "of R1 to R12 from `" + REEVAL + "/validation/prereg-v1_2-rulings/RULINGS_NEEDED.txt`): R1 to R6 (\"Adopt all six A\"),",
        "R7 to R10 (\"Confirm all four\"), R11 and R12 (\"A for both\"), and PR-5.6's stopping rule scoped (\"Scope rule, part 4",
        "first\"). All post hoc (PR-0.5): asked after line L1's part-3 counts were read. Nothing else that changes a rule is in",
        "v1.2: the header's bookkeeping (C01 to C03), the departure the scoped rule makes (C04) and Part 9's two carry items",
        "(C19), which the brief asks for and which are not rules.",
        "",
        "**Documents cited below by role** (each role names one file):",
        "",
        "- \"the log\": `" + REEVAL + "/preregistration_phase1_log.md`; \"RULINGS_NEEDED.txt\": `" + REEVAL + "/validation/prereg-v1_2-rulings/RULINGS_NEEDED.txt`;",
        "- \"the plan\": `notes/JUNIPER_2026-12-03_JUNIPER-RECURRENCE_LMU-SKILL-STUDY-REEVALUATION-PLAN.md` (v0.7; its changes: `tmp/reeval/v1_2/plan_v0_8.md`);",
        "- \"the L1 note\": `" + NOTE_L1 + "` (v0.8); \"the L4 note\": `" + NOTE_L4 + "` (v0.2);",
        "- \"protocol.md\" and \"protocol_part3.md\" (P3-1 to P3-9): `" + REEVAL + "/l1/protocol.md` and `" + REEVAL + "/l1/protocol_part3.md`;",
        "- \"prisma.json\": `" + REEVAL + "/l1/prisma.json`; \"the catalog\": `" + REEVAL + "/l1/catalogue.json`;",
        "- \"the handoff\": `prompts/thread-handoff_automated-prompts/HANDOFF_2026-12-08_lmu-reeval-s5-l4-l1p3-landed-rulings-logged-prereg-v1-2-next.md`;",
        "- \"the proposed note\" (p3-a to p3-h): `tmp/reeval/l1/proposed_prereg_note.txt`, its part-3 section;",
        "- \"the v1.1 record\" (V11-n, N01): `" + REEVAL + "/validation/prereg_v1_1_record.md`; P-5: `" + REEVAL + "/validation/prereg-v1_1-review/prepush/findings.txt`.",
        "",
        "## Changes by section and ruling",
        "",
        "| Section | Changes | Count | What |",
        "| --- | --- | --- | --- |",
    ]
    for sec, ids, what in SECTIONS:
        lines.append(f"| {sec} | {', '.join(ids)} | {len(ids)} | {cell(what)} |")
    lines += [f"| All | C01 to C19 | {len(CHANGES)} | R1 to R12 each carried once (R2's two sentences in S1 and S2), the scoped rule once with its definitions |", ""]
    lines += ["## The change table", "", "| Id | Section | Old text (v1.1) | New text (v1.2 draft) | Ruling | Post hoc | Adaptation or reconciliation notes |", "| --- | --- | --- | --- | --- | --- | --- |"]
    for cid, section, old, new, ruling, post_hoc, notes in CHANGES:
        lines.append(f"| {cid} | {cell(section)} | {cell(old)} | {cell(new)} | {cell(ruling)} | {cell(post_hoc)} | {cell(notes)} |")
    lines += [
        "",
        "## Adaptations (every one; each only what joining needs)",
        "",
        "- **Locator prefixes dropped** (C05 to C17): each Text opens with where it goes (\"PR-2.2: \", \"PR-5.2, S2: \", \"PR-5.2, S2",
        "  with ruling (i): \", \"PR-5.2, S3: \", \"Claim discipline (PR-5.6): \", \"PR-2.3, ruling (h): \", \"PR-2.3, (O1): \"); the",
        "  prefix is placement, not words to carry.",
        "- **First letters capitalized** where a Text starts a sentence (R1, R2's S2 sentence, R4 to R11); final periods replaced",
        "  by each placement's attribution, \"(ruling Rn of " + T + ", post hoc: PR-0.5)\", then the bullet's own punctuation.",
        "- **Elisions** (R3, R12): the Text's \"...\" stands for v1.1's own clause, which stays. R3 joins it after a comma (v1.1's",
        "  \";\" moves to the end, C09); R12 replaces (O1)'s \"on the same rows\" and its \"; a statement ... does not cover them\" is",
        "  set in parentheses with the attribution, so that it joins before the colon introducing the bound (C10).",
        "- **Split** (R2): its S2 sentence goes in S2 (C15) and its S1 sentence in S1 (C11), each grade the one it names.",
        "- **Bullet punctuation** (C11, C12, C16): where a carried sentence follows a bullet that ended with \";\", that \";\" became",
        "  \".\" and the bullet's \";\" moved to the end of the added text. Each carried sentence starts its own line, so v1.1's",
        "  \"A headline chosen among\" (C05 to C07) and the search log's sentence (C17) move to their own lines, words unchanged;",
        "  C10 rewraps v1.1's words after the inserted clause, words unchanged.",
        "- **The scoped rule's \"complete\"** (C18): the ruling's answer to p3-e (\"a round complete within its stated keyword",
        "  filters\" counts) presupposes that only complete rounds count (protocol_part3.md P3-8); v1.1's rule did not say so,",
        "  and without it the ruling's clause would say nothing. \"Consecutive\" is not added (below).",
        "",
        "## Reconciliations (the smallest text that makes both rulings hold; listed for the fidelity review)",
        "",
        "1. **C08, R11 beside ruling (g).** The log words (g) as \"PR-2.2 widens only a headline the source chose after seeing",
        "   its evaluation results\", and v1.1 widens \"A headline chosen among several specifications after the source's",
        "   evaluation results were seen\"; R11 widens \"a headline that is the best of the reported specifications on the",
        "   evaluation results ... unless the source shows it fixed before its test\", which a source need not say it chose after.",
        "   Added after R11's attribution: \"" + REC_R11.lstrip(", ") + "\". R11's case becomes a case of (g)'s,",
        "   so (g)'s \"only\" holds; it is protocol_part3.md P3-2's own reading.",
        "2. **C15, R2 beside ruling (i).** v1.1 (ruling (i)): a pretrained model's training data pass \"only where they provably",
        "   end before the evaluation period begins ..., FAIL where they reach into it\". R2: a model re-trained or re-issued",
        "   inside the evaluation period is read per forecast, each state's cut-off before its forecast's target window. A later",
        "   state's training data reach into the evaluation period, so (i) read whole-period fails what R2 passes. Added after",
        "   R2's attribution: \"" + REC_R2.lstrip(", ") + "\".",
        "",
        "No other carried text contradicts v1.1: R6 states PASS and UNCLEAR for a lexicon and leaves (i)'s FAIL in force; R1",
        "says which specifications \"the counted specification\" of a median is; R5 orders map and median across specifications,",
        "where PR-2.3's \"(mean IC)^2 ..., never the mean of IC^2\" averages one specification over dates; R12 narrows (O1)'s rows.",
        "",
        "## p3-d and p3-h: READING FOR THE ORCHESTRATOR TO CONFIRM",
        "",
        "**Decision: the scoped rule settles both items' effect on the stopping rule, whatever each item's own answer; v1.2 says",
        "so as a consequence of the ruling (C18's last sub-bullet, \"Reviews and surveys\"); no SLOTS.md is written.**",
        "",
        "- p3-d asks whether a cataloged review or survey counts as an eligible addition (protocol_part3.md P3-8 counted it, with",
        "  the count without reviews beside). p3-h asks whether a record one screen codes D-REVIEW and another E-TYPE or E-DUP is",
        "  discovery only or excluded (part 3's build counted it discovery only, P3-7).",
        "- Under v1.2's definition (C18) only an addition that reports its own out-of-sample evaluation of equity-return",
        "  forecasts bears on E5 or PES. A review or survey has no such evaluation of its own: P3-7 recognizes one by \"a synthesis",
        "  or tally of other studies' results with no out-of-sample evaluation of its own\" (\"A study that evaluates models on",
        "  its own data is not a review\"), and v1.1's PR-5.1 (ruling (m)) says it \"bears on E5 or PES only through\" the primary",
        "  sources it finds. So neither a cataloged review (p3-d) nor a title-level D-REVIEW record (p3-h) can ever be an",
        "  addition the scoped rule counts.",
        "- Completeness is unmoved too: a cataloged review has been assessed in full text; a D-REVIEW record is \"neither kept",
        "  for full text as a source nor excluded on merit\" (P3-7), and E-TYPE and E-DUP are title-level exclusions, so under",
        "  either answer to p3-h the record is not one P3-8's completeness test needs assessed.",
        "- The landed catalog agrees: of its 193 sources, the 3 coded discovery only (buczynski2021, kong2026bias, rc2009) carry",
        "  `bears_on_e5` false and none carries P3-S2's second field `bears_on_e5_or_pes`; round 2's one review addition",
        "  (buczynski2021) is among its 79 eligible additions and not among its 50 bearing on E5 or PES",
        "  (`" + REEVAL + "/l1/prisma.json`, `stopping_rule.rounds`; census by `tmp/reeval/v1_2/analysis/bears_flag_census.py`).",
        "  P3-8's \"conservative bound\" (the rule's state also stated counting D-REVIEW records) therefore equals the main count",
        "  under the scoped rule.",
        "- Left untouched: p3-d's and p3-h's own answers (whether a review is an eligible source; which code a twice-coded record",
        "  keeps) still matter for the unscoped counts a report may show beside, and for seeding (P3-7: a review \"may seed",
        "  backward snowballing\"), which no ruling addresses; neither moves the stopping rule.",
        "",
        "## Ambiguities the rulings leave (for the fidelity review)",
        "",
        "1. **\"Bears on E5 or PES\" as the catalog sets it.** Part 3 counted the catalog's `bears_on_e5` flag (the L1 note's Part",
        "   1.3; prisma.json's `additions_bearing_on_e5_or_pes`, from the build's `rounds_accounting()`). The flags of rounds 1",
        "   and 2 follow protocol.md section 1 and PR-5.1: an equity-return source with an out-of-sample evaluation, mapped or",
        "   not (for example abhyankar2012 and liu2026candle, whose statistics PR-2.3 does not map, are true; sources whose",
        "   horizons lie beyond a factor 4 of every grid horizon are false). Round 3's 17 additions (P3-S2) carry two fields: `bears_on_e5` true for 5 and false for 12 whose",
        "   statistics do not map (for example kelly2026pit, kkx2019text, valeyre2024), and `bears_on_e5_or_pes` true for all 17,",
        "   one of them (gao2025lookahead) with no out-of-sample return evaluation. The landed count (3, 50 and 5 bearing, the log's",
        "   row of " + T + ") therefore mixes readings; under v1.2's definition round 3's would be larger, and under",
        "   P3-S2's second field 17 (3, 50, 17: `tmp/reeval/v1_2/analysis/bears_flag_census.out`). v1.2 states the definition (PR-5.1's, the",
        "   protocol's); line L1's part-4 build must re-derive the flag for every addition under it. A few round-1 and round-2",
        "   flags also exclude sources whose statistics compare only model variants with each other (chang2026debate,",
        "   chang2026hipes): whether such a comparison is an \"out-of-sample evaluation of forecasts\" is left to that build.",
        "   No rule's state changes: every round so far is incomplete, so the rule is NOT MET under any reading.",
        "2. **\"Consecutive\".** v1.1 and the plan say \"two rounds\"; protocol_part3.md P3-8 and the handoff say \"two consecutive",
        "   complete rounds\". No ruling adds \"consecutive\", so v1.2 keeps \"two rounds\" (each complete or complete within its",
        "   filters).",
        "3. **R1's \"the unit's\"** names P3-1's unit (one counted specification and the claim its effect rests on), undefined in",
        "   v1.1; carried as ruled.",
        "4. **R4's \"of the same standing\"** (P3-1's order: a value mapped by PR-2.3, then an (O1) bound, then the headline, then",
        "   the nearest class) is undefined in v1.1, and its \"(h, kind)\" stands beside v1.1's \"(h, k)\"; carried as ruled.",
        "5. **R3's label.** Candidate A's answer and the log say \"labeled computed\"; its Text does not. v1.2 carries the Text.",
        "6. **R9's \"the median over them\"** (the registered hypotheses) beside v1.1's \"the median over its reported",
        "   specifications\": the same set in the case ruled (Upadhyay's H9 and H11); R9 is read as the special case.",
        "7. **R10's \"admitted route\"** is undefined in v1.1 (read: a location a raw fetch, PR-5.6's first clause, may use).",
        "8. **Seeds.** The ruling scopes what counts toward the rule, not which sources seed the next round; v1.2 points at",
        "   P3-8 for the seeds (every source cataloged from the round's records, plus the plan's unreached roots).",
        "9. **The header's \"Plan of record ... (v0.5)\"** is left as v1.1 left it (the plan version the rules were ratified",
        "   with; the brief's item 5 does not name it); the fidelity review may prefer v0.8.",
        "10. **P3-8's \"always said so\"** (a round's state reported as within its filters) is not carried: it is no part of the",
        "   ruling; line L1's part-4 protocol can keep it.",
        "",
        "## Departures from the plan (PR-0.7), checked ruling by ruling against plan v0.7",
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
        "No ruling moves a number. `build_draft.py` requires every number of each old span to survive in its new span; the",
        "only number an old span loses is C02's plan version (v0.7 to v0.8, bookkeeping). Numbers the new spans add are dates",
        "and times of rulings, rule and ruling numbers (PR-0.5, PR-2.2, R1 to R12, (21)), v1.1's sha256, and, in new sentences,",
        "PR-2.2's own \"factor 4\" (C18) and the carry item's read offsets (\"(s + 0.5)/theta\", \"(s - 0.5)/theta\", \"T + 0.5\":",
        "the L4 note's, C19); none restates or changes a v1.1 value (`build_report.json`, `numbers_check`).",
        "",
        "## Considered and left unchanged",
        "",
        "- PR-0.3's and PR-8.1's \"the sha256 of the version it was written against\": no ruling touches them (P-5 concerns the",
        "  scripts' refusal texts, which `script_constants.txt` fixes).",
        "- The header's **Review record** line (round 1 only), as v1.1's review left it (V11-16(b)).",
        "- PR-5.1: unchanged; the scoped rule cites it. PR-5.4: unchanged; R11 and R12 change what its REFUTED condition reads",
        "  through PR-2.2 and PR-2.3, not its text.",
        "- Part 9's \"Added by v1.1, post hoc ...\" paragraph: history, kept; the carry items follow it.",
        "- p3-e: answered by the ruling itself (C18's \"Complete within its stated keyword filters\").",
        "",
        "## Per-change numbers and fidelity records",
        "",
        "`build_report.json` holds, per change, the numbers lost (none but C02's v0.7) and added, and, per ruling, each carried",
        "fragment with whether it is in the draft, attributed, and absent from v1.1:",
        "",
        "| Ruling | Fragments | In the draft, attributed, new |",
        "| --- | --- | --- |",
    ]
    for rid, items in fidelity.items():
        ok = all(x["in_draft"] and x["attributed"] and not x["in_v1_1"] for x in items)
        lines.append(f"| {rid} | {len(items)} | {'yes' if ok else 'NO'} |")
    lost = {c: v["lost"] for c, v in num_report.items() if v["lost"]}
    lines += ["", f"Numbers lost per change: {json.dumps(lost)}.", ""]
    CHANGES_MD.write_text("\n".join(lines), encoding="utf-8")


def main() -> int:
    for path, want in ((V11, V11_SHA256), (RULINGS, RULINGS_SHA256), (LOG, LOG_SHA256), (PLAN, PLAN_SHA256)):
        got = sha256_bytes(path.read_bytes())
        if got != want:
            raise SystemExit(f"{path} has sha256 {got}, not {want}: refusing")
    v11 = V11.read_text(encoding="utf-8")
    draft = apply_changes(v11, CHANGES, "pre-registration")

    # Fidelity self-check: every ruling's carried words, derived from the frozen RULINGS_NEEDED.txt, are in the draft.
    texts = parse_candidate_a(RULINGS.read_text(encoding="utf-8"))
    if sorted(texts, key=lambda k: int(k[1:])) != [f"R{i}" for i in range(1, 13)]:
        raise SystemExit(f"expected candidate-A texts for R1 to R12, parsed {sorted(texts)}")
    frags = expected_fragments(texts)
    ndraft = norm(draft)
    nv11 = norm(v11)
    fidelity = {}
    for rid, items in frags.items():
        fidelity[rid] = [{"fragment": fr, "in_draft": fr in ndraft, "in_v1_1": fr in nv11, "attributed": ("ruling " + rid + " of " + T) in ndraft} for fr in items]
    placed = {"R2": [R2A, R2B], "R3": [R3], "R12": [R12A, R12B], "R1": [R1], "R4": [R4], "R5": [R5], "R6": [R6], "R7": [R7], "R8": [R8], "R9": [R9], "R10": [R10], "R11": [R11]}
    for rid, mine in placed.items():
        for fr in mine:
            if fr not in frags[rid]:
                raise SystemExit(f"{rid}: the builder's constant differs from the Text derived from RULINGS_NEEDED.txt: {fr[:70]!r}")
    if not all(x["in_draft"] and x["attributed"] and not x["in_v1_1"] for v in fidelity.values() for x in v):
        raise SystemExit(f"fidelity self-check failed: {json.dumps(fidelity, indent=1)[:2000]}")
    scope_words = ["add no eligible source bearing on E5 or PES", "complete within its stated keyword filters", "Overtoad's ruling of " + T + ", which scopes the rule"]
    scope_ok = {w: norm(w) in ndraft for w in scope_words}
    if not all(scope_ok.values()):
        raise SystemExit(f"the scoped rule's words are missing: {scope_ok}")

    # Numbers check: no number in any changed span moves (every number of the old text survives in the new text);
    # the version labels are bookkeeping and listed apart.
    bookkeeping = {"C01": {"1.1": 0}, "C02": {"0.7": 1}}
    num_report = {}
    moved = []
    for cid, _sec, old, new, *_ in CHANGES:
        n_old, n_new = numbers(old), numbers(new)
        lost = {k: v - n_new.get(k, 0) for k, v in n_old.items() if v > n_new.get(k, 0)}
        allowed = bookkeeping.get(cid, {})
        lost_unexplained = {k: v for k, v in lost.items() if k not in allowed}
        added = {k: v - n_old.get(k, 0) for k, v in n_new.items() if v > n_old.get(k, 0)}
        num_report[cid] = {"lost": lost, "lost_unexplained": lost_unexplained, "added": dict(sorted(added.items()))}
        if lost_unexplained:
            moved.append(cid)
    if moved:
        raise SystemExit(f"a number moved in {moved}: {json.dumps({c: num_report[c] for c in moved})}")

    # A markdown table cell never contains a newline: v1.2 adds no table row; check every table row is one line.
    for i, line in enumerate(draft.splitlines(), 1):
        if line.startswith("|") and not line.rstrip().endswith("|"):
            raise SystemExit(f"draft line {i}: a table row does not end on its own line")

    OUT.write_text(draft, encoding="utf-8")
    diff_lines = list(difflib.unified_diff(v11.splitlines(keepends=True), draft.splitlines(keepends=True), "preregistration_phase1.md (v1.1, sha256 705b5d9e...)", "preregistration_phase1_v1_2_DRAFT.md", n=1))
    DIFF.write_text("".join(diff_lines), encoding="utf-8")

    # The plan.
    plan = PLAN.read_text(encoding="utf-8")
    plan_applied = apply_changes(plan, PLAN_CHANGES, "plan")
    PLAN_APPLIED.write_text(plan_applied, encoding="utf-8")
    plan_md = [
        "# Plan v0.8: the changes pre-registration v1.2 forces (draft, lane D)",
        "",
        "Written by the v1.2 drafter (brief `tmp/reeval/briefs/PREREG_V1_2_DRAFT.md`) by `tmp/reeval/v1_2/build_draft.py`. The",
        "plan is `notes/JUNIPER_2026-12-03_JUNIPER-RECURRENCE_LMU-SKILL-STUDY-REEVALUATION-PLAN.md`, v0.7, sha256 `" + PLAN_SHA256 + "`",
        "(frozen copy `tmp/reeval/v1_2/frozen/plan_v0_7.md`). Each old text below occurs exactly once in v0.7; the changes",
        "apply in order (P01 to P03 on the status line, P04 in Part 6, P05 after Part 14.6), and undoing them gives v0.7 back",
        "byte for byte (`build_report.json`, `plan`). `plan_v0_8_APPLIED.md` is v0.7 with them applied, the fill-ins unfilled:",
        "`" + FILL_DATE + "` (the landing date), `" + FILL_SHA + "` (v1.2's sha256) and `" + FILL_RECORD + "` (the fidelity review's record,",
        "for example `reports/2026-12-03_lmu-skill-reevaluation/validation/prereg_v1_2_record.md`). Nothing else in the plan",
        "changes.",
        "",
    ]
    for pid, section, old, new, reason in PLAN_CHANGES:
        plan_md += [f"## {pid} -- {section}", "", f"Why: {reason}", "", "Old (v0.7):", "", "```text", old, "```", "", "New (v0.8):", "", "```text", new.rstrip("\n"), "```", ""]
    plan_md += [
        "## Considered and left unchanged",
        "",
        "- Part 6's claim discipline (\"its bytes through curl or an API (arXiv, Crossref, the publisher)\"): R10 admits a",
        "  reposted copy fetched raw by curl from a location OpenAlex or RePEc lists or an author's page; the parenthesis",
        "  names APIs, not an exhaustive list of hosts, so R10 does not depart from it.",
        "- Part 6's \"Surveys find primary sources; they are not the source of a primary result.\": agrees with ruling (m) and",
        "  with v1.2's reading that a review never counts toward the stopping rule.",
        "- Part 1.2's E5 row and Part 6's screen sentence (\"graded per claim: the pre-registration's PR-5.2 and PR-0.7 (18)\"):",
        "  R1, R2, R6, R7 and R8 refine how PR-5.2 grades; none contradicts the row or the sentence.",
        "- Part 4.1's L1 row (\"a search protocol with eligibility and a stopping rule\"): still true.",
        "- Part 3.3's row \"Figure 3 carries a one-step misalignment (L4: C4; L5: T1.1)\" (\"aligned: theta = T + 0.5\"): an",
        "  observation each owning line re-derives (Part 3.3's heading); line L4's corrected reading (aligned at delay T alone;",
        "  read each delay at its sample's center) reaches L5 through v1.2's Part 9 carry item, not a departure, so the",
        "  observation is left as written. The orchestrator may prefer a note there.",
        "- Part 13 (Q1 to Q7): the rulings of 2026-12-08 resolve none of its questions.",
        "- Part 14.6: the record of v1.1, kept as written.",
        "",
    ]
    PLAN_MD.write_text("\n".join(plan_md), encoding="utf-8")

    LOG_ROW.write_text(
        "Draft of the log's push row for v1.2 (reports/2026-12-03_lmu-skill-reevaluation/preregistration_phase1_log.md), in the\n"
        "style of v1.1's \"2026-12-07 (push)\" row. Fill-ins: {DATE}, {V1_2_SHA256}, {N_SCRIPTS} (14 expected),\n"
        "{V1_2_RECORD} and {V1_2_REVIEW_DIR} (for example validation/prereg_v1_2_record.md and validation/prereg-v1_2-review/).\n"
        "The row is one line (a markdown table cell never contains a newline).\n\n" + LOG_ROW_TEXT + "\n",
        encoding="utf-8",
    )

    # new_text.txt: every new or changed line (the draft's added diff lines, the plan's new texts, the log row and
    # the scripts' new texts), for the spelling check.
    added = [ln[1:].rstrip("\n") for ln in diff_lines if ln.startswith("+") and not ln.startswith("+++")]
    script_new = []
    if SCRIPT_EDITS.is_file():
        se = json.loads(SCRIPT_EDITS.read_text(encoding="utf-8"))
        script_new = [f"{s['path']}: {e['new']}" for s in se["scripts"] for e in s["edits"]]
    nt = ["# new_text.txt -- every new or changed line (v1.2 draft, plan v0.8 changes, log row, script texts)", "", "## The draft's added lines (diff from v1.1)", ""]
    nt += added + ["", "## The plan's new texts", ""]
    for pid, _s, _o, new, _r in PLAN_CHANGES:
        nt += [f"[{pid}]", new.rstrip("\n"), ""]
    nt += ["## The log row", "", LOG_ROW_TEXT, "", "## The scripts' new texts", ""] + script_new + [""]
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
        "script": {"path": "tmp/reeval/v1_2/build_draft.py", "sha256": sha256_bytes(Path(__file__).read_bytes())},
        "inputs": {"v1_1": V11_SHA256, "rulings_needed": RULINGS_SHA256, "log": LOG_SHA256, "plan_v0_7": PLAN_SHA256},
        "draft": {"path": "tmp/reeval/v1_2/preregistration_phase1_v1_2_DRAFT.md", "sha256": draft_sha, "lines": draft.count("\n"), "note": "a DRAFT: v1.2's sha256 is fixed only after the fidelity review"},
        "changes": len(CHANGES),
        "inversion_gives_v1_1": True,
        "fidelity_self_check": fidelity,
        "scope_words": scope_ok,
        "numbers_check": {"moved": moved, "bookkeeping_allowed": bookkeeping, "per_change": num_report},
        "plan": {"changes": len(PLAN_CHANGES), "inversion_gives_v0_7": True, "applied_sha256": sha256_bytes(PLAN_APPLIED.read_bytes())},
        "diff_added_lines": len(added),
        "python": sys.version,
    }
    REPORT.write_text(json.dumps(report, indent=1, ensure_ascii=False) + "\n", encoding="utf-8")
    print(json.dumps({"changes": len(CHANGES), "inversion": True, "fidelity": "ok", "numbers_moved": moved, "plan_changes": len(PLAN_CHANGES), "draft_sha256": draft_sha, "lines": draft.count("\n")}))
    return 0


if __name__ == "__main__":
    sys.exit(main())
