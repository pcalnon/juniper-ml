#!/usr/bin/env python3
"""Prototype of the code-based line check (orchestrator plan §12.8): rules that read a task, its diff and the base file, replayed over recorded units.

Project:     juniper-ml
Sub-Project: orchestrator (O8, the adversarial checker's code path)
Author:      Paul Calnon (authored via Amp)
Created:     2026-12-28
Status:      ad-hoc, diagnostic (a design prototype; the built check belongs in juniper-orchestrator)
Retire when: RETAINED -- ad-hoc scripts are kept as provenance of record
Related:     notes/JUNIPER_2026-12-16_JUNIPER-ECOSYSTEM_ORCHESTRATOR-AGENT-DESIGN-AND-DEVELOPMENT-PLAN.md §9.17, §9.18, §12.8;
             reports/orchestrator-o8a-checker-replay-2026-12-27/units.tsv; juniper-orchestrator util/orchestrator/role_run.py

Two rounds of local models as the adversarial checker named 16 of 39 known defects between them (§9.18). This script
measures what code can name on the same 100 units, with no model. Each rule below reads the task's words, the diff a
recorded attempt applied, and the target file at the attempt's base commit (`git show`), which a model's unit never
held. A rule reports a finding with the task's words it rests on and the diff line it points at.

The rules were written with the 39 defects in view, so the counts this prints are a fit to these units, not a
forecast: §12.8 says how the built check is to be measured on attempts it has not seen.

It opens the orchestrator database read-only, runs `git show` in the target checkout, and writes only the files
named by --ledger and --json.

Usage: python3 util/ad-hoc/2026-12-28_orch_o8_line_check_prototype.py --units UNITS.tsv [--repo DIR] [--ledger FILE] [--json FILE] [--show ATTEMPT ...]
"""

import argparse
import collections
import csv
import json
import pathlib
import re
import sqlite3
import subprocess
import sys

HERE = pathlib.Path(__file__).resolve()
ORCHESTRATOR = pathlib.Path.home() / "Development/python/Juniper/juniper-orchestrator"
sys.path.insert(0, str(ORCHESTRATOR / "util"))
from orchestrator import role_run  # noqa: E402

STATE_DB = pathlib.Path.home() / ".local/state/juniper/orchestrator/state.db"
MIN_LOCATED = 20  # a quote shorter than this is not looked for in the file: it would be found anywhere
STOP = set("a an and are as at be both but by each every for from in into is it its of on one or that the their them then there this those to was were which with keep keeping kept rest item line lines comment caution".split())
URL = re.compile(r"https?://[^\s)>\]]+")
PYLIT = r'r?"(?:[^"\\\n]|\\.)*"'
NAMED_LINE = re.compile(r"The one line to change is line (\d+) of (\S+), which reads exactly:\n\n(.*)\n\nCopy that whole line")


def parse_diff(diff: str) -> list[dict]:
    """Per file: its path and its removed, added and context lines with their line numbers."""
    files, cur, old, new = [], None, 0, 0
    for line in diff.splitlines():
        if line.startswith("--- "):
            continue
        if line.startswith("+++ "):
            cur = {"path": line[6:] if line.startswith("+++ b/") else line[4:], "removed": [], "added": [], "context": []}
            files.append(cur)
            continue
        m = re.match(r"@@ -(\d+)(?:,\d+)? \+(\d+)", line)
        if m:
            old, new = int(m[1]), int(m[2])
            continue
        if cur is None:
            continue
        if line[:1] == "-":
            cur["removed"].append((old, line[1:]))
            old += 1
        elif line[:1] == "+":
            cur["added"].append((new, line[1:]))
            new += 1
        else:
            cur["context"].append((old, new, line[1:]))
            old, new = old + 1, new + 1
    return files


def squash(text: str) -> str:
    return re.sub(r"\s+", " ", text).strip()


class Unit:
    """One task, the diff an attempt applied for it, and the target file as the attempt found it."""

    def __init__(self, unit: dict, files: list[str], repo: pathlib.Path):
        self.task = role_run.task_text(unit)
        self.description = unit["description"]
        self.files = files
        self.target = files[0] if files else None
        self.diff = parse_diff(unit["diff"])
        self.own = next((f for f in self.diff if f["path"] == self.target), {"path": self.target, "removed": [], "added": [], "context": []})
        shown = subprocess.run(["git", "-C", str(repo), "show", f"{unit['base_sha']}:{self.target}"], capture_output=True, text=True, check=False)
        self.base = shown.stdout.splitlines() if shown.returncode == 0 else []
        named = NAMED_LINE.search(self.description)
        self.named = (int(named[1]), named[3]) if named else None
        self.prose = self.description[: named.start()] if named else self.description  # the instruction, without the named-line block
        self.insert = re.search(r"\b[Aa]dd an? (?:(\w+)\(\) call|(\w+) entry)", self.prose)
        self.removed = [t for _, t in self.own["removed"]]
        self.added = [t for _, t in self.own["added"]]

    def quotes(self) -> list[str]:
        """The prose's double-quoted texts. Quotes inside a quote split it into pieces, which are still pieces of the quoted text."""
        return [q for q in re.findall(r'"([^"\n]+)"', self.prose) if q.strip()]

    def locate(self, quote: str) -> list[tuple[int, int]]:
        """The (first, last) line numbers of each place the base file holds `quote`, across line breaks."""
        want = squash(quote)
        if len(want) < MIN_LOCATED or not self.base:
            return []
        starts, parts, at = [], [], 0
        for n, line in enumerate(self.base, 1):
            piece = squash(line)
            if piece:
                starts.append((at, n))
                parts.append(piece)
                at += len(piece) + 1
        text, spans, i = " ".join(parts), [], -1
        while (i := text.find(want, i + 1)) >= 0:
            first = max(n for a, n in starts if a <= i)
            last = max(n for a, n in starts if a <= i + len(want) - 1)
            spans.append((first, last))
        return spans

    def target_spans(self) -> list[tuple[int, int]]:
        """The lines the task points at: its named line, else every place the file holds one of its quotes."""
        if self.named:
            return [(self.named[0], self.named[0])]
        return [span for q in self.quotes() for span in self.locate(q)]


def finding(rule: str, instruction: str, diff_line: str, why: str) -> dict:
    return {"rule": rule, "instruction": instruction, "diff_line": diff_line, "why": why}


# Each rule returns None when the unit gives it nothing to check, else its findings (an empty list: checked, clean).


def rule_file(u: Unit) -> list[dict] | None:
    """The change writes a file other than the one the task edits."""
    return [finding("file", u.target or "", (f["added"] or f["removed"])[0][1], f"the change writes {f['path']}, and the task edits {u.target}") for f in u.diff if f["path"] != u.target and (f["added"] or f["removed"])]


def rule_residue(u: Unit) -> list[dict] | None:
    """An added line begins with an excerpt's line number, which no removed line did."""
    if not u.added or any(re.match(r"\d+: ?", t) for t in u.removed):
        return None
    return [finding("residue", "", t, "the added line begins with an excerpt line number") for t in u.added if re.match(r"\d{1,5}: ?\S|\d{1,5}: ?$", t)][:1]


def rule_place(u: Unit) -> list[dict] | None:
    """An edit task quotes the text to change. The change must touch it, and must not remove lines outside it."""
    spans = [] if u.insert else u.target_spans()
    if not spans:
        return None
    inside = lambda n: any(a <= n <= b for a, b in spans)  # noqa: E731
    touched = [n for n, _ in u.own["removed"] if inside(n)]
    out = []
    if not touched:
        line = (u.own["removed"] or u.own["added"] or [(0, "")])[0][1]
        out.append(finding("place", "", line, f"the task quotes text at line(s) {', '.join(f'{a}-{b}' if a != b else str(a) for a, b in sorted(set(spans)))} of the file, and the change removes none of it"))
    outside = [(n, t) for n, t in u.own["removed"] if not inside(n)]
    if touched and outside:
        out.append(finding("extent", "Change nothing else", outside[0][1], f"the change also removes {len(outside)} line(s) the task does not quote, first line {outside[0][0]}"))
    return out


def rule_untouched(u: Unit) -> list[dict] | None:
    """The task quotes a whole line of the file as text to change, and the change leaves that line as it was."""
    if u.insert or u.named or not u.own["removed"]:
        return None
    whole = [(q, a) for q in u.quotes() for a, b in u.locate(q) if a == b and squash(u.base[a - 1]) == squash(q)]
    if not whole:
        return None
    removed = {n for n, _ in u.own["removed"]}
    return [finding("untouched", q, u.base[a - 1], f"the task quotes line {a} whole as text to change, and the change leaves it") for q, a in whole if a not in removed]


def rule_keep(u: Unit) -> list[dict] | None:
    """What the task says to keep, and every link, must survive from the removed lines into the added ones."""
    out, before, after = [], "\n".join(u.removed), "\n".join(u.added)
    if not u.removed or not (URL.search(before) or re.search(r"\b[Kk]eep(?:ing)?\b", u.prose)):
        return None
    lost = [url for url in URL.findall(before) if url not in after]
    if lost and not any(url in u.task for url in URL.findall(after) if url not in before):
        out.append(finding("keep-link", "", next(t for t in u.removed if lost[0] in t), f"the removed line's link {lost[0]} is not in the added lines"))
    for clause in re.findall(r"\b[Kk]eep(?:ing)?\b((?:[^.\n]|\.(?=\w))*)", u.prose):
        quoted = [q for q in re.findall(r'"([^"]+)"', clause) if q in before]
        gone = [q for q in quoted if q not in after]
        words = {w.strip("\"'`()[],;:.!?").lower() for w in re.sub(r'"[^"]+"', " ", clause).split()}
        words = {w for w in words if len(w) >= 3 and w not in STOP}
        has = lambda text, w: re.search(r"(?<![\w/])" + re.escape(w) + r"(?![\w/])", text, re.IGNORECASE)  # noqa: E731
        gone += sorted(w for w in words if has(before, w) and not has(after, w))
        if gone:
            out.append(finding("keep", "keep" + clause, u.removed[0], f"the task says to keep it, and the added lines drop {', '.join(repr(g) for g in gone)}"))
    return out


def rule_say(u: Unit) -> list[dict] | None:
    """A text the task gives for the result, in quotes or backticks after "to", "as", "say", "read" or "begin", must be in the added lines.

    Only an instruction's words count. "Path C writes `,mmm` milliseconds" explains in one task and is the wanted text
    in another ("... emits `,mmm` milliseconds. Rewrite the sentence to say that"): with "writes" and "emits" as
    lead-in words this rule named attempt 211's defect and raised two false alarms (attempts 187 and 247), so they are
    left out and 211 is a miss."""
    if u.insert:
        return None
    after, out = "\n".join(u.added), []
    wanted = re.findall(r'\b(?:to|as|begin|read|say)\s+"([^"\n]+)"', u.prose) + re.findall(r"\b(?:to|as|say)\s+`([^`\n]+)`", u.prose)
    wanted += re.findall(r'\bagree \("([^"\n]+)"\)', u.prose)
    wanted += [m.rstrip(".,;") for m in re.findall(r"\bSet it to (\S+)", u.prose)]
    if not wanted:
        return None
    for text in wanted:
        if text.strip() and text.strip() not in after and squash(text) not in squash(after):
            out.append(finding("say", text, (u.added or u.removed or [""])[0], f"the task gives {text!r} for the result, and no added line holds it"))
    return out


def rule_call(u: Unit) -> list[dict] | None:
    """An "Add a NAME() call" task adds one line, a NAME( call that sits beside another NAME( line, in the section and with the key the task names."""
    if not u.insert:
        return None
    out = []
    if u.removed or len(u.added) != 1:
        line = (u.added[1:] or u.removed or u.added or [""])[0]
        out.append(finding("one-line", u.insert[0], line, f"the task adds one line, and the change removes {len(u.removed)} and adds {len(u.added)}"))
    name = u.insert[1]
    if not name:
        return out
    calls = [(n, t) for n, t in u.own["added"] if re.match(rf"\s*{name}\(", t)]
    if not calls:
        return out + [finding("call", u.insert[0], (u.added or [""])[0], f"no added line is a {name}( call")]
    n, call = calls[0]
    beside = [t for _, new, t in u.own["context"] if new in (n - 1, n + 1)]
    section = re.search(r"under the (\w+) section", u.prose)
    if not call.startswith(f"{name}(") or not any(t.startswith(f"{name}(") for t in beside):
        out.append(finding("call", section[0] if section else u.insert[0], call, f"the added {name}( call is not at the file's top level beside another {name}( line"))
    elif section and not any(f'"{section[1]}"' in t for t in beside):
        out.append(finding("section", section[0], call, f"neither line beside the added call is a {section[1]} line"))
    key = re.search(rf"keyed by the path and ({PYLIT})", u.prose) or re.search(rf"Python literal is ({PYLIT})", u.prose)
    path = re.match(r"Line \d+ of (\S+)", u.prose)
    if path and f'"{path[1]}"' not in call:
        out.append(finding("key", path[1], call, f'the call does not hold the path "{path[1]}" as a string'))
    if key and not re.search(r"(?<![\w\"\\])" + re.escape(key[1]) + r"(?=\s*[,)])", call):
        out.append(finding("key", key[0], call, f"the call does not hold the key {key[1]} as the task writes it"))
    return out


RULES = (rule_file, rule_residue, rule_place, rule_untouched, rule_keep, rule_say, rule_call)


def check(u: Unit) -> tuple[list[dict], list[str]]:
    """The unit's findings, and the names of the rules that had something to check."""
    results = [(rule.__name__.removeprefix("rule_"), rule(u)) for rule in RULES]
    return [f for _, found in results for f in found or []], [name for name, found in results if found is not None]


def main() -> int:
    ap = argparse.ArgumentParser(description=__doc__.splitlines()[0])
    ap.add_argument("--units", required=True, help="TSV with attempt, round, label and reason columns")
    ap.add_argument("--repo", default=str(HERE.parents[2]), help="the checkout the attempts' base commits are read from (default: this one)")
    ap.add_argument("--ledger", help="write one TSV row per unit")
    ap.add_argument("--json", help="write the tally as JSON")
    ap.add_argument("--show", type=int, nargs="*", default=[], help="print these attempts' findings in full")
    args = ap.parse_args()
    conn = sqlite3.connect(f"file:{STATE_DB}?mode=ro", uri=True)
    conn.row_factory = sqlite3.Row
    with open(args.units, newline="", encoding="utf-8") as fh:
        rows = list(csv.DictReader(fh, delimiter="\t"))
    ledger, per_rule = [], collections.defaultdict(lambda: {"sound": [], "defective": []})
    applied = collections.defaultdict(lambda: {"sound": 0, "defective": 0})
    for r in rows:
        unit = role_run.subject_unit(conn, int(r["attempt"]), int(r["round"]))
        files = json.loads(conn.execute("SELECT files FROM tasks WHERE id = ?", (unit["task_id"],)).fetchone()[0] or "[]")
        findings, checked = check(Unit(unit, files, pathlib.Path(args.repo)))
        for name in checked:
            applied[name][r["label"]] += 1
        for rule in sorted({f["rule"] for f in findings}):
            per_rule[rule][r["label"]].append(int(r["attempt"]))
        ledger.append({"attempt": int(r["attempt"]), "round": int(r["round"]), "label": r["label"], "source": r.get("source", ""), "task_id": unit["task_id"], "verdict": "finding" if findings else "no-finding", "rules": sorted({f["rule"] for f in findings}), "findings": findings, "reason": r.get("reason", "")})
    count = lambda label, verdict: sum(1 for e in ledger if e["label"] == label and e["verdict"] == verdict)  # noqa: E731
    tally = {"units": len(ledger), "defective": sum(1 for e in ledger if e["label"] == "defective"), "sound": sum(1 for e in ledger if e["label"] == "sound"), "defective_finding": count("defective", "finding"), "sound_finding": count("sound", "finding"), "per_rule": {k: v for k, v in sorted(per_rule.items())}, "applied": {k: v for k, v in sorted(applied.items())}}
    print(f"{tally['units']} unit(s): a finding on {tally['defective_finding']} of {tally['defective']} defective and on {tally['sound_finding']} of {tally['sound']} sound")
    for rule, hit in tally["per_rule"].items():
        print(f"  {rule:10} defective {len(hit['defective']):2} {hit['defective']}  sound {len(hit['sound'])} {hit['sound']}")
    print("  rule functions with something to check, on sound / defective units:", ", ".join(f"{k} {v['sound']}/{v['defective']}" for k, v in tally["applied"].items()))
    print("  defective without a finding:", [e["attempt"] for e in ledger if e["label"] == "defective" and e["verdict"] == "no-finding"])
    for e in ledger:
        if e["attempt"] in args.show:
            print(f"\nattempt {e['attempt']} round {e['round']} ({e['label']}): {e['reason']}")
            for f in e["findings"]:
                print(f"  [{f['rule']}] {f['why']}\n      line: {f['diff_line'][:200]}")
    if args.ledger:
        with open(args.ledger, "w", newline="", encoding="utf-8") as fh:
            w = csv.writer(fh, delimiter="\t", lineterminator="\n")
            w.writerow(["attempt", "round", "label", "source", "task_id", "verdict", "rules", "findings"])
            for e in ledger:
                w.writerow([e["attempt"], e["round"], e["label"], e["source"], e["task_id"], e["verdict"], " ".join(e["rules"]), json.dumps([{k: f[k] for k in ("rule", "why", "diff_line")} for f in e["findings"]], ensure_ascii=False)])
    if args.json:
        pathlib.Path(args.json).write_text(json.dumps(tally, indent=2) + "\n", encoding="utf-8")
    return 0


if __name__ == "__main__":
    sys.exit(main())
