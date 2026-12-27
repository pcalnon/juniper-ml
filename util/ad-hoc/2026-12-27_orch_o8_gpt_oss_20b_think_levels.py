#!/usr/bin/env python3
"""Measure gpt-oss:20b's three thinking levels on recorded checker units, to choose the level O8a's round 1 uses.

Project:     juniper-ml
Sub-Project: orchestrator (O8, local role agents)
Author:      Paul Calnon (authored via Amp)
Created:     2026-12-27
Status:      ad-hoc, diagnostic
Retire when: RETAINED -- ad-hoc scripts are kept as provenance of record
Related:     notes/JUNIPER_2026-12-16_JUNIPER-ECOSYSTEM_ORCHESTRATOR-AGENT-DESIGN-AND-DEVELOPMENT-PLAN.md §12.1, §12.7

The Overtoad ruled on 2026-12-27 that gpt-oss:20b joins the checker's first round "at the maximum thinking level
practicable". This measures what each level costs. A unit is what §12.2 gives the adversarial checker: a task's
description and the diff an attempt produced for it. The units are recorded attempts the lead judged: for each of
the two verdicts (approve, rework) the smallest, the median and the largest final diff among the ledgers'
gate-passing attempts, six units in all.

Each unit goes to the model once per level with the orchestrator's 4,096-token reply cap. The script prints, per
call, the wall time, the output tokens, whether the reply was cut off at the cap (done_reason "length"), the
lengths of the answer and of the reasoning, whether the answer parsed, how many findings it holds, and how many of
those pass the mechanical check (both quotes are in the unit, verbatim). "agrees" compares finding or no finding
with the lead's verdict; six units measure no accuracy, and the prompt here is this script's, not O8a's.

It reads the orchestrator database read-only and loads gpt-oss:20b, which unloads whatever the worker had loaded:
run it only with the worker idle and the queue empty.

Usage: python3 util/ad-hoc/2026-12-27_orch_o8_gpt_oss_20b_think_levels.py [--levels low medium high] [--attempts ID ...] [--reply-cap N] [--out FILE]
"""

import argparse
import csv
import json
import pathlib
import sqlite3
import sys
import time
import urllib.request

OLLAMA = "http://127.0.0.1:11434"
MODEL = "gpt-oss:20b"
REPLY_CAP = 4096  # local_attempt.OUTPUT_TOKENS
NUM_CTX = 16384
STATE_DB = pathlib.Path.home() / ".local/state/juniper/orchestrator/state.db"
REPO = pathlib.Path(__file__).resolve().parents[2]

SYSTEM = """You review one change against the task that asked for it. Try to find where the change breaks an instruction of the task. Reply with one JSON object and nothing else:
{"findings": [{"instruction": the words of the task that the change breaks, copied exactly, "diff_line": the one line of the diff that breaks them, copied exactly, "why": one sentence}]}
An empty list is a correct answer when the change does what the task asks and nothing else. Report only what the diff shows."""

SCHEMA = {
    "type": "object",
    "properties": {
        "findings": {
            "type": "array",
            "items": {"type": "object", "properties": {"instruction": {"type": "string"}, "diff_line": {"type": "string"}, "why": {"type": "string"}}, "required": ["instruction", "diff_line", "why"]},
        }
    },
    "required": ["findings"],
}


def ledger_verdicts() -> dict[int, str]:
    """Attempt id to the lead's verdict, from every ledger under reports/; only approve and rework are labels."""
    verdicts = {}
    for ledger in sorted(REPO.glob("reports/orchestrator-*/lead-verdicts.tsv")):
        with ledger.open(encoding="utf-8", newline="") as handle:
            for row in csv.DictReader(handle, delimiter="\t"):
                if row.get("verdict") in ("approve", "rework"):
                    verdicts[int(row["attempt"])] = row["verdict"]
    return verdicts


def final_diff(results_dir: str, result: str) -> str | None:
    rounds = json.loads(result).get("rounds") or []
    for entry in reversed(rounds):
        path = pathlib.Path(results_dir) / f"round-{entry['round']}" / "attempt.diff"
        if entry.get("state") == "passed" and path.is_file():
            return path.read_text(encoding="utf-8", errors="replace")
    return None


def pick_units() -> list[dict]:
    verdicts = ledger_verdicts()
    conn = sqlite3.connect(f"file:{STATE_DB}?mode=ro", uri=True)
    conn.row_factory = sqlite3.Row
    by_label: dict[str, list[dict]] = {"approve": [], "rework": []}
    for attempt, verdict in sorted(verdicts.items()):
        row = conn.execute("SELECT a.results_dir, a.result, t.title, t.description FROM attempts a JOIN tasks t ON t.id = a.task_id WHERE a.id = ?", (attempt,)).fetchone()
        if row is None or not row["result"] or not row["results_dir"]:
            continue
        diff = final_diff(row["results_dir"], row["result"])
        if diff:
            by_label[verdict].append({"attempt": attempt, "label": verdict, "title": row["title"], "description": row["description"], "diff": diff})
    conn.close()
    units = []
    for label, found in by_label.items():
        found.sort(key=lambda unit: (len(unit["diff"]), unit["attempt"]))
        for index in sorted({0, len(found) // 2, len(found) - 1}):
            units.append(found[index])
        print(json.dumps({"label": label, "candidates": len(found), "picked": [unit["attempt"] for unit in units if unit["label"] == label]}), flush=True)
    return units


def ask(unit: dict, level: str, reply_cap: int = REPLY_CAP) -> dict:
    user = f"TASK: {unit['title']}\n{unit['description']}\n\nDIFF\n{unit['diff']}"
    body = {"model": MODEL, "stream": False, "think": level, "format": SCHEMA, "messages": [{"role": "system", "content": SYSTEM}, {"role": "user", "content": user}], "options": {"num_ctx": NUM_CTX, "temperature": 0.2, "num_predict": reply_cap}}
    req = urllib.request.Request(f"{OLLAMA}/api/chat", data=json.dumps(body).encode(), headers={"Content-Type": "application/json"})
    started = time.monotonic()
    with urllib.request.urlopen(req, timeout=1800) as resp:
        reply = json.load(resp)
    wall = time.monotonic() - started
    message = reply.get("message", {})
    content = message.get("content", "")
    try:
        answer = json.loads(content)
    except ValueError:
        answer = None  # not JSON: the row records it as unparsed
    findings = answer.get("findings") if isinstance(answer, dict) else None
    parsed = isinstance(findings, list)
    checked = sum(1 for item in findings if isinstance(item, dict) and item.get("instruction") and item.get("instruction") in unit["description"] and item.get("diff_line") and item.get("diff_line") in unit["diff"]) if parsed else 0
    return {
        "attempt": unit["attempt"],
        "label": unit["label"],
        "level": level,
        "reply_cap": reply_cap,
        "diff_chars": len(unit["diff"]),
        "prompt_tokens": reply.get("prompt_eval_count"),
        "wall_s": round(wall, 1),
        "load_s": round(reply.get("load_duration", 0) / 1e9, 1),
        "output_tokens": reply.get("eval_count"),
        "done_reason": reply.get("done_reason"),
        "cut_off": reply.get("done_reason") == "length",
        "answer_chars": len(content),
        "reasoning_chars": len(message.get("thinking") or ""),
        "parsed": parsed,
        "findings": len(findings) if parsed else None,
        "findings_passing_check": checked,
        "agrees": parsed and ((len(findings) > 0) == (unit["label"] == "rework")),
        "answer": content[:600],
    }


def main() -> int:
    parser = argparse.ArgumentParser(description=__doc__.splitlines()[0])
    parser.add_argument("--levels", nargs="*", default=["low", "medium", "high"])
    parser.add_argument("--attempts", nargs="*", type=int, help="of the six picked units, send only these attempts")
    parser.add_argument("--reply-cap", type=int, default=REPLY_CAP, help="output-token cap for each call (default: the orchestrator's)")
    parser.add_argument("--out", help="also write every call's row, as JSON lines, to this file")
    args = parser.parse_args()
    units = [unit for unit in pick_units() if not args.attempts or unit["attempt"] in args.attempts]
    rows = []
    for level in args.levels:
        for unit in units:
            try:
                row = ask(unit, level, args.reply_cap)
            except Exception as exc:  # a refused or failed call is a row, the run goes on
                row = {"attempt": unit["attempt"], "label": unit["label"], "level": level, "error": f"{type(exc).__name__}: {exc}"}
            rows.append(row)
            print(json.dumps(row), flush=True)
    if args.out:
        with open(args.out, "w", encoding="utf-8") as handle:
            for row in rows:
                handle.write(json.dumps(row) + "\n")
    return 0


if __name__ == "__main__":
    sys.exit(main())
