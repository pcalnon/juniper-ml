# Archived 2026-11-09: Phase 16 review, round 33, The orchestrator of round 33 (its report and lane archives with their excludes, the excluded files compared by blob and by bytes, the G5 fixes with their reverse check, the primaries' reflogs and pull-actor probes, the open PRs' paths and #2360's conflicts with main, its tools moved one round on, its fork's re-derivation of round 33's findings, its citation sweep, its building of the round-33 pass and banner, and the gate script's hand archive) (lane 'o').
# Its own probe, copied from the lane's scratch path 'r33_pass_checks.py'; content unchanged below this header.
# Paths and ports inside are the lane's own. Archived by util/ad-hoc/2026-10-24_archive_phase16_lane_probes.py.
"""Round 28's pass: re-derive five facts its record states, each printed compactly. (1) What the CodeQL fixer changed
in each of round 28's seven fixed probes (pre-fix copy against the archived file); (2) the predecessor session's
SendMessage of about 10:58Z and what came back; (3) the round-27 reports-in handoff's Open PRs line; (4) the lines
of round 28's report archive over 512 characters; (5) whether round 27's kept ask sweeps and round 28's list the same
questions and answers. Usage, from the juniper-ml worktree root:
    python3 tmp/phase16-round33/o/r33_pass_checks.py
"""

import difflib
import json
import re
from pathlib import Path

PROJ = Path.home() / ".claude/projects/-home-pcalnon-Development-python-Juniper-juniper-ml"
PRED = PROJ / "4b76a357-19bf-45d3-a1b8-e27d34a55c12.jsonl"


def codeql():
    pre = Path("tmp/phase16-round33/orch/pre_codeql")
    for p in sorted(pre.glob("*.py")):
        arch = Path("util/ad-hoc") / p.name
        if not arch.exists():
            print(f"(1) {p.name}: no archived file")
            continue
        a = p.read_text(encoding="utf-8").splitlines()
        b = arch.read_text(encoding="utf-8").splitlines()
        if a == b:
            continue
        changed = [ln for ln in difflib.unified_diff(a, b, lineterm="", n=0) if ln[:1] in "+-" and not ln.startswith(("+++", "---"))]
        opens = sum(1 for ln in changed if ln.startswith("+") and "with open(" in ln)
        print(f"(1) {p.name}: {len(changed)} changed lines, +with open( {opens}")
        for ln in changed[:8]:
            print(f"      {ln[:150]}")


def predecessor_send():
    for n, line in enumerate(PRED.open(encoding="utf-8"), 1):
        rec = json.loads(line)
        ts = rec.get("timestamp", "")
        if not ("2026-11-06T10:50" <= ts <= "2026-11-06T11:20"):
            continue
        msg = rec.get("message")
        parts = msg.get("content") if isinstance(msg, dict) else None
        for part in parts if isinstance(parts, list) else []:
            if not isinstance(part, dict):
                continue
            if part.get("type") == "tool_use" and part.get("name") == "SendMessage":
                inp = part.get("input", {})
                print(f"(2) line {n} {ts} SendMessage to={inp.get('to')!r} summary={inp.get('summary')!r}")
            if part.get("type") == "tool_result":
                body = part.get("content")
                body = " ".join(x.get("text", "") for x in body if isinstance(x, dict)) if isinstance(body, list) else str(body)
                if "msg_id" in body or "Cross-session" in body or "held" in body.lower() and "message" in body.lower():
                    print(f"(2) line {n} {ts} result: {body[:260]}")
            if part.get("type") == "text" and ("expired" in part.get("text", "").lower() or "Cross-session delivery" in part.get("text", "")):
                print(f"(2) line {n} {ts} {rec.get('type')} text: {part.get('text', '')[:260]}")
        if isinstance(msg, dict) and isinstance(msg.get("content"), str) and ("Cross-session delivery" in msg["content"] or "expired" in msg["content"].lower()):
            print(f"(2) line {n} {ts} {rec.get('type')} str: {msg['content'][:260]}")


def r27rp_open_prs():
    p = Path("prompts/thread-handoff_automated-prompts/HANDOFF_2026-11-04_canopy-phase16-round27-reports-in-pass-next.md")
    for n, line in enumerate(p.read_text(encoding="utf-8").splitlines(), 1):
        if "Open PRs" in line or "Primaries and legs" in line:
            print(f"(3) r27rp:{n}: {line[:200]}")


def long_lines():
    p = Path("reports/e2e-canopy-2026-09-02/consensus/2026-11-06_validator_reports_phase16_port_round28.md")
    over = [(n, len(line)) for n, line in enumerate(p.read_text(encoding="utf-8").splitlines(), 1) if len(line) > 512]
    print(f"(4) round-28 report archive lines over 512: {over}")


def sweeps():
    def qs(path):
        text = Path(path).read_text(encoding="utf-8")
        return [re.sub(r"\(.*?\)", "", ln).strip() for ln in text.splitlines() if ln.startswith("=== ")]
    a = qs("tmp/phase16-round27/orch/r27_ask_sweep_after_answer.txt")
    b = qs("tmp/phase16-round33/orch/r33_ask_sweep.txt")
    c = qs("tmp/phase16-round33/orch/r33_ask_sweep_pass.txt")
    print(f"(5) questions: r27 after-answer {len(a)}, r28 10:17Z {len(b)}, r28 pass {len(c)}; equal (dirs ignored): {a == b == c}")
    ta = Path("tmp/phase16-round27/orch/r27_ask_sweep_after_answer.txt").read_text(encoding="utf-8")
    print(f"(5) r27 after-answer holds the 09:40:25Z answer: {'Four primaries only' in ta}")


def main():
    codeql()
    predecessor_send()
    r27rp_open_prs()
    long_lines()
    sweeps()


if __name__ == "__main__":
    main()
