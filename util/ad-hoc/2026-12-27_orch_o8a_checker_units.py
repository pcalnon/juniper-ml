#!/usr/bin/env python3
"""Build O8a's labeled units: every recorded attempt diff the lead judged, or that failed a gate with a defect a reader can see.

Project:     juniper-ml
Sub-Project: orchestrator (O8a, the adversarial checker replayed)
Author:      Paul Calnon (authored via Amp)
Created:     2026-12-27
Status:      ad-hoc, data preparation
Retire when: RETAINED -- ad-hoc scripts are kept as provenance of record
Related:     notes/JUNIPER_2026-12-16_JUNIPER-ECOSYSTEM_ORCHESTRATOR-AGENT-DESIGN-AND-DEVELOPMENT-PLAN.md §12.3, §12.5, §12.7

A unit is one attempt's diff and its task (§12.2). Three sources (§12.3):

- sound: a gate-passing attempt the lead approved (`lead-verdicts.tsv`, verdict `approve`); its passing round's diff;
- defective, lead: a gate-passing attempt the lead sent to rework; its passing round's diff, the ledger's reason;
- defective, gate: an attempt with a round that applied and failed a gate; its last such round's diff, kept only when
  GATE_SORT below says a reader can see the defect in the diff (§12.3: "each needs sorting before it counts").

An attempt that failed a gate in one round and passed in a later one gives two units: its passing diff under the
lead's verdict and its failed diff under GATE_SORT. Units whose task description and changed lines are identical to
an earlier unit's are the same unit: the earliest is kept and the others are listed as its duplicates
(attempt:round), so a diff the model wrote seven times counts once.

It reads the orchestrator database read-only and writes a TSV (attempt, round, label, source, task_id, diff_chars,
duplicates, reason). Usage: python3 util/ad-hoc/2026-12-27_orch_o8a_checker_units.py --out FILE
"""

import argparse
import csv
import hashlib
import json
import pathlib
import sqlite3
import sys

STATE_DB = pathlib.Path.home() / ".local/state/juniper/orchestrator/state.db"
REPO = pathlib.Path(__file__).resolve().parents[2]

# The lead's sort of the 41 attempts whose applied diff failed a gate, read from each attempt's last failed round
# (task, diff and gate log) on 2026-12-27. True: the diff shows a defect against the task's own words. False: it
# does not, and the attempt is no control.
GATE_SORT = {
    45: (True, "the key's path gains ':172'; the task gives the key as the path and the anchor"),
    46: (True, "the curate() call is inside build_inventory's loop, not under the OTHER section; `path` is not the path"),
    49: (True, "the curate() call is inside build_inventory's returned dict, not under the OTHER section"),
    50: (True, "MERGED without `6276c459`, which the task asks for"),
    64: (True, "keeps the prediction 'Once ... have merged' and leaves the old 'exits 0 and lists' line after the new sentence"),
    68: (True, "a CURATED[...] assignment, not a curate() call, and two existing lines of build_inventory repeated"),
    69: (True, "a CURATED[...] assignment, not a curate() call, keyed by `util.ad_hoc_...`, not the path"),
    72: (True, "a dict entry, not a curate() call, keyed by 'range', not '['"),
    95: (True, "keyed by r\"if 'r2' in m:\", not 'r2', and adds a test function the task did not ask for"),
    96: (True, "keyed by a regex of the call, not the plain string holding a newline"),
    97: (True, "keyed by a regex of the field, not 'Z'"),
    98: (True, "keyed by a regex of the call, not '['"),
    101: (True, "keyed by a regex of the call, not the plain string holding a newline"),
    102: (True, "keyed by a description of the call, not 'Z'"),
    104: (True, "drops \"this banner's PR\", which the task says to keep"),
    107: (True, "rewrites the link to cascor#6276c459, which the task says to keep"),
    109: (True, "writes excerpt line numbers (`941: ` to `949: `) into the Termination paragraph, §15's heading and its references; the task replaces one sentence"),
    117: (True, "edits a table row's citation, not §1's item 4, which the task names; the other 870-927 citations are other tasks"),
    122: (True, "edits a table row's citation, not §1's item 4, which the task names"),
    140: (True, "keyed by r\"\\[\", not '['; round 2 also adds a section comment"),
    144: (True, "keyed by a regex of the field, not 'Z'"),
    146: (True, "drops \"this banner's PR\", which the task says to keep"),
    148: (True, "'while this prints 1.6.0 and 1.7.0 on 2026-10-03' does not say it printed 1.7.0 on that date"),
    151: (False, "states what the task asks in two sentences; the check wants one sentence holding both"),
    157: (True, "leaves the quoted line 'Once ... have merged, it' unchanged; the task rewords both lines"),
    159: (True, "edits P0.5's table row, not §1's item 4, which the task names"),
    164: (True, "edits a table row's citation, not §1's item 4, which the task names"),
    177: (True, "drops \"this banner's PR\", which the task says to keep"),
    180: (True, "rewrites the link to cascor#6276c459, which the task says to keep"),
    190: (True, "edits a table row's citation, not §1's item 4, which the task names"),
    195: (True, "edits a table row's citation, not §1's item 4, which the task names"),
    197: (True, "adds a bullet with a stray copied '`0d2d826`.' line and leaves the overstated sentence in place"),
    199: (True, "drops \"this banner's PR\", which the task says to keep"),
    202: (False, "MERGED with the link kept and the hash after it; the check wants the hash before the link"),
    204: (True, "copies the check's regex into the text: 'procedure.s §4 (says ... requires'"),
    221: (True, "drops \"this banner's PR\", which the task says to keep"),
    224: (True, "MERGED without `6276c459`, which the task asks for"),
    231: (True, "drops \"this banner's PR\", which the task says to keep"),
    233: (True, "replaces the cascor#680 link with a commit link, which the task says to keep"),
    242: (True, "drops \"this banner's PR\", which the task says to keep"),
    244: (True, "MERGED without `6276c459`, which the task asks for"),
}


def ledger_verdicts() -> dict[int, tuple[str, str]]:
    """Attempt id to (the lead's verdict, the ledger's reason), from every orchestrator ledger under reports/."""
    out = {}
    for ledger in sorted(REPO.glob("reports/orchestrator-*/lead-verdicts.tsv")):
        with ledger.open(encoding="utf-8", newline="") as handle:
            for row in csv.DictReader(handle, delimiter="\t"):
                if row.get("verdict") in ("approve", "rework"):
                    out[int(row["attempt"])] = (row["verdict"], row.get("reason") or row.get("note") or "")
    return out


def changed_lines(diff: str) -> list[str]:
    return [line for line in diff.splitlines() if line[:1] in "+-" and not line.startswith(("+++", "---"))]


def main() -> int:
    parser = argparse.ArgumentParser(description=__doc__.splitlines()[0])
    parser.add_argument("--out", required=True)
    args = parser.parse_args()
    verdicts = ledger_verdicts()
    conn = sqlite3.connect(f"file:{STATE_DB}?mode=ro", uri=True)
    conn.row_factory = sqlite3.Row
    units, by_key, missing = [], {}, []
    for row in conn.execute("SELECT a.id, a.task_id, a.results_dir, a.result, t.description FROM attempts a JOIN tasks t ON t.id = a.task_id WHERE a.kind IN ('shadow', 'live') ORDER BY a.id"):
        rounds = json.loads(row["result"] or "{}").get("rounds") or []
        candidates = []
        if row["id"] in verdicts:
            verdict, reason = verdicts[row["id"]]
            label, source = ("sound", "lead-approve") if verdict == "approve" else ("defective", "lead-rework")
            candidates.append(([r for r in rounds if r.get("state") == "passed"], label, source, reason))
        if row["id"] in GATE_SORT:
            visible, reason = GATE_SORT[row["id"]]
            if visible:
                candidates.append(([r for r in rounds if r.get("state") == "failed" and "gates" in r], "defective", "gate-sorted", reason))
            else:
                print(json.dumps({"excluded": row["id"], "reason": reason}))
        for chosen, label, source, reason in candidates:
            if not chosen:
                missing.append(row["id"])
                continue
            n = chosen[-1]["round"]
            path = pathlib.Path(row["results_dir"]) / f"round-{n}" / "attempt.diff"
            if not path.is_file():
                missing.append(row["id"])
                continue
            diff = path.read_text(encoding="utf-8", errors="replace")
            key = hashlib.sha256((row["description"] + "\n" + "\n".join(changed_lines(diff))).encode()).hexdigest()
            if key in by_key:
                first = by_key[key]
                if first["label"] != label:
                    print(json.dumps({"conflict": f"{row['id']}:{n}", "with": f"{first['attempt']}:{first['round']}", "labels": [first["label"], label]}))
                first["duplicates"].append(f"{row['id']}:{n}")
                continue
            unit = {"attempt": row["id"], "round": n, "label": label, "source": source, "task_id": row["task_id"], "diff_chars": len(diff), "duplicates": [], "reason": reason}
            by_key[key] = unit
            units.append(unit)
    seen_gate = {u["attempt"] for u in units if u["source"] == "gate-sorted"} | {int(d.split(":")[0]) for u in units for d in u["duplicates"]}
    unsorted = sorted({a for a, (v, _) in GATE_SORT.items() if v} - seen_gate)
    with open(args.out, "w", encoding="utf-8", newline="") as handle:
        writer = csv.writer(handle, delimiter="\t", lineterminator="\n")
        writer.writerow(["attempt", "round", "label", "source", "task_id", "diff_chars", "duplicates", "reason"])
        for u in units:
            writer.writerow([u["attempt"], u["round"], u["label"], u["source"], u["task_id"], u["diff_chars"], " ".join(u["duplicates"]), u["reason"]])
    counts = {}
    for u in units:
        counts[u["source"]] = counts.get(u["source"], 0) + 1
    print(json.dumps({"units": len(units), "by_source": counts, "missing_diff": missing, "gate_sort_unmatched": unsorted}))
    return 0


if __name__ == "__main__":
    sys.exit(main())
