"""Mutants of O5's self-checking loop (local_attempt.py, probe.py) and scope gate (gates.py); each must fail the suite.

Project:     juniper-ml
Sub-Project: orchestrator
Author:      Paul Calnon (authored via Amp)
Created:     2026-12-22
Status:      ad-hoc (phase O5 validation)
Related:     tests/test_orchestrator.py; notes/JUNIPER_2026-12-16_JUNIPER-ECOSYSTEM_ORCHESTRATOR-AGENT-DESIGN-AND-DEVELOPMENT-PLAN.md §9.5

Run from a worktree root with TMPDIR set. Restores each file after its mutant.
"""
import subprocess
import sys
from pathlib import Path

LA, PR, GA = Path("util/orchestrator/local_attempt.py"), Path("util/orchestrator/probe.py"), Path("util/orchestrator/gates.py")
TESTS = ["tests.test_orchestrator.AttemptAndProbeTests", "tests.test_orchestrator.GateTests"]
MUTANTS = [
    ("no reset between rounds", LA, "                reset(box, base_sha)\n", "                pass\n"),
    ("verdict from the first round", LA, 'result["rounds"][-1].items()', 'result["rounds"][0].items()'),
    ("counts lost on a later error", LA, 'counts = result["ollama"] = {', 'counts = {'),
    ("every gate fed back", LA, '        if v["status"] == "fail":\n', '        if True:\n'),
    ("probe self-checks", PR, "rounds=1, ", ""),
    ("reply not in the history", LA, '{"role": "assistant", "content": content}, ', ""),
    ("one round fewer", LA, "range(1, rounds + 1)", "range(1, rounds)"),
    ("feedback without the reason", LA, "applied: {reason.rstrip()}{cut}", "applied:{cut}"),
    ("a passing round does not stop", LA, "if passed or n == rounds:", "if n == rounds:"),
    ("no quote of the file's own text", LA, "    near = nearest(text, search)\n", "    near = None\n"),
    ("a period after the quote", LA, "{reason.rstrip()}{cut}", "{reason.rstrip()}.{cut}"),
    ("no line-number hint", LA, "    if numbered:\n", "    if False:\n"),
    ("scope not judged", GA, '        "scope": scope(task, spec, files),\n', ""),
    ("optional files ignored", GA, 'if f not in optional]', ']'),
    ("a directory entry matches as a bare prefix", GA, 'path.startswith(entry))', 'path.startswith(entry.rstrip("/")))'),
    ("a directory entry never matches", GA, ' or (entry.endswith("/") and path.startswith(entry))', ''),
    ("a read-only edit not judged", GA, '    if edited:\n', '    if False:\n'),
    ("a read-only edit judged by exact name only", GA, 'any(_covers(f, c) for f in optional)', 'c in optional'),
    ("only the first problem reported", GA, '    if edited:\n', '    elif edited:\n'),
    ("a task of read-only files only is skipped", GA, 'if not wanted and not optional:', 'if not wanted:'),
    ("the prompt offers read-only files for change", LA, 'if f not in read_only]', ']'),
    ("a scope pass counts as partway", PR, ' if name != "scope"', ''),
    ("scope does not name the file", GA, ": {', '.join(untouched)}", ""),
]
survived = []
for name, path, old, new in MUTANTS:
    text = path.read_text()
    assert text.count(old) == 1, name
    path.write_text(text.replace(old, new))
    try:
        r = subprocess.run([sys.executable, "-m", "unittest", *TESTS], capture_output=True, text=True)
    finally:
        path.write_text(text)
    print(f"{'killed' if r.returncode else 'SURVIVED'}: {name}")
    if not r.returncode:
        survived.append(name)
sys.exit(1 if survived else 0)
