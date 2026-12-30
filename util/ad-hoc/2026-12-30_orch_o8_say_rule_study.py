#!/usr/bin/env python3
"""Study the line check's `say` rule: what it reads from each task, where it is right, and where it is wrong.

Project:     juniper-ml
Sub-Project: orchestrator (phase O8e, the line check in code)
Author:      Paul Calnon (authored via Amp)
Created:     2026-12-30
Status:      ad-hoc, read-only study
Retire when: RETAINED -- ad-hoc scripts are kept as provenance of record
Related:     notes/JUNIPER_2026-12-16_JUNIPER-ECOSYSTEM_ORCHESTRATOR-AGENT-DESIGN-AND-DEVELOPMENT-PLAN.md §9.21, §9.22, §12.8;
             juniper-orchestrator util/orchestrator/line_check.py (rule_say), read from the deployed copy;
             reports/orchestrator-o8a-checker-replay-2026-12-27/units.tsv (the 100 replay units and their labels);
             reports/orchestrator-o8-unseen-batch1-2026-12-29/lead-verdicts.tsv (the lead's verdicts on unseen units)

The unseen batch's two false alarms and its one miss all involve `say` (plan §9.21). The Overtoad, 2026-12-30: "let's
also investigate the `say` rule to better understand its issues". This reads every unit the line check has answered
(the 100 replay units, and the unseen units `role compare line-check --unseen` counts) and, for each text `say` takes
as the wanted result, records the lead-in word that made it one, the words before it, and whether the added and the
removed lines hold it. It then counts three variants of the rule against the same labels. It changes no rule and
writes nothing to the database: a variant's count on these units is a fit, as §12.8 says of the rules themselves.

Variants:
  current   the deployed rule_say
  not-old   a wanted text the removed lines hold is the line as it was, not the result: it is not looked for
  exact     for a task that names its line and gives both an old text the line holds and a wanted text: the added line
            must equal the named line with the old text replaced by the wanted one, runs of blanks apart (reported
            beside `say`, not as it). It asks whether a task's prose can give the whole line, which `say` never
            compares: it looks only for the wanted text somewhere in the added lines.

Usage (the runner's interpreter, which has the deployed code's dependencies):
  env -u ANTHROPIC_API_KEY ~/.local/share/juniper/orchestrator/runner/bin/python \
      util/ad-hoc/2026-12-30_orch_o8_say_rule_study.py [--db PATH] [--out DIR]
"""

import argparse
import csv
import json
import re
import sqlite3
import sys
from pathlib import Path

APP = Path.home() / ".local" / "share" / "juniper" / "orchestrator" / "app" / "current"
sys.path.insert(0, str(APP / "util"))
from orchestrator import line_check, role_run  # noqa: E402

ROOT = Path(__file__).resolve().parents[2]
REPLAY = ROOT / "reports" / "orchestrator-o8a-checker-replay-2026-12-27" / "units.tsv"
VERDICTS = [ROOT / "reports" / "orchestrator-o8-unseen-batch1-2026-12-29" / "lead-verdicts.tsv"]
DB = Path.home() / ".local" / "state" / "juniper" / "orchestrator" / "state.db"

# rule_say's own patterns, each with the lead-in captured (line_check.py, VERSION 1).
PATTERNS = (
    (re.compile(r'\b(to|as|begin|read|say)\s+"([^"\n]+)"'), "quote"),
    (re.compile(r"\b(to|as|say)\s+`([^`\n]+)`"), "backtick"),
    (re.compile(r'\b(agree) \("([^"\n]+)"\)'), "quote"),
    (re.compile(r"\b(Set it to) (\S+)"), "bare"),
)


def wanted(u) -> list[dict]:
    """Each text rule_say takes for the result: its lead-in, the 40 characters before it, and where the diff holds it."""
    out, after, before = [], "\n".join(u.added), "\n".join(u.removed)
    for pattern, form in PATTERNS:
        for m in pattern.finditer(u.prose):
            text = m[2].rstrip(".,;") if form == "bare" else m[2]
            if not text.strip():
                continue
            held = lambda side: text.strip() in side or line_check.squash(text) in line_check.squash(side)  # noqa: E731
            out.append({"lead_in": m[1], "form": form, "text": text, "before": line_check.squash(u.prose[max(0, m.start() - 40) : m.start()]), "in_added": held(after), "in_removed": held(before)})
    return out


def exact(u, texts: list[dict]) -> str | None:
    """`exact`: None when the task gives it nothing to check, else "ok" or what differs. The old text is a quote the
    prose holds, other than a wanted one, that the named line holds; with several, the longest."""
    if not u.named or len(u.added) != 1 or len(u.removed) != 1:
        return None
    line = u.named[1]
    news = [t["text"] for t in texts if t["text"] not in line]
    olds = sorted((q for q in u.quotes() if q in line and q not in news), key=len, reverse=True)
    if len(news) != 1 or not olds or line.count(olds[0]) != 1:
        return None
    expected = line.replace(olds[0], news[0])
    return "ok" if line_check.squash(u.added[0]) == line_check.squash(expected) else f"expected {expected!r}, got {u.added[0]!r}"


def main() -> int:
    parser = argparse.ArgumentParser(description=__doc__.split("\n")[0])
    parser.add_argument("--db", default=str(DB))
    parser.add_argument("--out", default=str(ROOT / "reports" / "orchestrator-o8-say-rule-study-2026-12-30"))
    args = parser.parse_args()
    conn = sqlite3.connect(f"file:{args.db}?mode=ro", uri=True)
    conn.row_factory = sqlite3.Row

    units = []
    with open(REPLAY, encoding="utf-8", newline="") as handle:
        units += [{"set": "replay", "attempt": int(r["attempt"]), "round": int(r["round"]), "label": r["label"]} for r in csv.DictReader(handle, delimiter="\t")]
    verdicts = {}
    for path in VERDICTS:
        with open(path, encoding="utf-8", newline="") as handle:
            verdicts.update({(int(r["attempt"]), None): r["verdict"] for r in csv.DictReader(handle, delimiter="\t") if r["verdict"] in role_run.VERDICT_LABELS})
    units += [{"set": "unseen", **{k: x[k] for k in ("attempt", "round", "label")}} for x in role_run.unseen_units(conn, "line-check", verdicts)["units"]]

    rows, per_unit = [], []
    for unit in units:
        subject = role_run.subject_unit(conn, unit["attempt"], unit["round"])
        u = line_check.Unit(subject, subject["diff"], role_run.base_reader(conn, subject))
        current = line_check.rule_say(u)
        texts = [] if u.insert else wanted(u)
        missing = [t for t in texts if not t["in_added"]]
        assert (current is None) == (not texts) and len(current or []) == len(missing), (unit, current, texts)  # this script reads what the rule reads
        not_old = [t for t in missing if not t["in_removed"]]
        per_unit.append({**unit, "task_id": subject["task_id"], "checked": bool(texts), "current": len(missing), "not_old": len(not_old), "exact": exact(u, texts)})
        rows += [{**unit, "task_id": subject["task_id"], **t, "finding": not t["in_added"]} for t in texts]

    out = Path(args.out)
    out.mkdir(parents=True, exist_ok=True)
    with open(out / "wanted-texts.tsv", "w", encoding="utf-8", newline="") as handle:
        writer = csv.DictWriter(handle, ["set", "attempt", "round", "label", "task_id", "lead_in", "form", "before", "text", "in_added", "in_removed", "finding"], delimiter="\t", lineterminator="\n")
        writer.writeheader()
        writer.writerows(rows)
    with open(out / "per-unit.tsv", "w", encoding="utf-8", newline="") as handle:
        writer = csv.DictWriter(handle, ["set", "attempt", "round", "label", "task_id", "checked", "current", "not_old", "exact"], delimiter="\t", lineterminator="\n")
        writer.writeheader()
        writer.writerows(per_unit)

    lines = [f"line_check.VERSION {line_check.VERSION}, deployed at {APP.resolve().name}; {len(units)} unit(s)", ""]
    for name in ("replay", "unseen"):
        mine = [p for p in per_unit if p["set"] == name]
        lines.append(f"{name}: {len(mine)} unit(s), {sum(p['label'] == 'defective' for p in mine)} defective; `say` had a text to check on {sum(p['checked'] for p in mine)}")
        for variant in ("current", "not_old"):
            hit = {label: sum(1 for p in mine if p["label"] == label and p[variant]) for label in ("defective", "sound")}
            lines.append(f"  {variant}: a finding on {hit['defective']} defective and {hit['sound']} sound unit(s)")
        ran = [p for p in mine if p["exact"]]
        bad = {label: sum(1 for p in ran if p["label"] == label and p["exact"] != "ok") for label in ("defective", "sound")}
        lines.append(f"  exact: had a line to compare on {len(ran)} ({sum(p['label'] == 'defective' for p in ran)} defective); differs on {bad['defective']} defective and {bad['sound']} sound unit(s)")
    lines.append("")
    lines.append("by lead-in, over both sets: texts taken, texts missing from the added lines (a finding), on defective / on sound units")
    for lead_in in sorted({r["lead_in"] for r in rows}):
        mine = [r for r in rows if r["lead_in"] == lead_in]
        miss = [r for r in mine if r["finding"]]
        lines.append(f"  {lead_in}: {len(mine)} taken, {len(miss)} missing: {sum(r['label'] == 'defective' for r in miss)} on defective, {sum(r['label'] == 'sound' for r in miss)} on sound; of the missing, {sum(r['in_removed'] for r in miss)} are held by the removed lines")
    lines.append("")
    lines.append("by phrasing (the six words before the text), over both sets: units, texts missing on defective / on sound units, texts the removed lines hold")
    phrasings: dict = {}
    for r in rows:
        phrasings.setdefault((r["lead_in"], " ".join(r["before"].split()[-6:])), []).append(r)
    for (lead_in, before), mine in sorted(phrasings.items()):
        miss = [r for r in mine if r["finding"]]
        lines.append(f"  ... {before} | {lead_in}: {len(mine)} unit(s), missing on {sum(r['label'] == 'defective' for r in miss)} defective / {sum(r['label'] == 'sound' for r in miss)} sound, held by the removed lines on {sum(r['in_removed'] for r in mine)}")
    (out / "tally.txt").write_text("\n".join(lines) + "\n", encoding="utf-8")
    (out / "tally.json").write_text(json.dumps({"version": line_check.VERSION, "per_unit": per_unit}, indent=2) + "\n", encoding="utf-8")
    print("\n".join(lines))
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
