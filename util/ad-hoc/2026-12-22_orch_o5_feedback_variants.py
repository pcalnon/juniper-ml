"""Which form of self-checking feedback makes a local model change a malformed reply (orchestrator phase O5)?

Project:     juniper-ml
Sub-Project: orchestrator
Author:      Paul Calnon (authored via Amp)
Created:     2026-12-22
Status:      ad-hoc (phase O5 measurement)
Related:     util/orchestrator/local_attempt.py;
             notes/JUNIPER_2026-12-16_JUNIPER-ECOSYSTEM_ORCHESTRATOR-AGENT-DESIGN-AND-DEVELOPMENT-PLAN.md §9.5

Replays a recorded attempt's first round (its pack.txt, round-1/reply.txt and round-1/feedback.txt) against Ollama
under each variant, several times, and counts the second replies that apply cleanly to the base commit's files.

    python3 util/ad-hoc/2026-12-22_orch_o5_feedback_variants.py ATTEMPT_DIR --model M --base REV --task-db DB \
        --arc row1 --seq 8 [--repeats 3]

Variants: `history` (the shipped loop: the reply as an assistant turn, then the feedback, temperature 0.2),
`history-warm` (the same at 0.7), and `fresh` (no assistant turn: one user message holding the task, the failed
reply quoted and the feedback, temperature 0.2). Reads only; writes nothing but its report on stdout.
"""

import argparse
import json
import subprocess
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parents[1]))
from orchestrator import context_pack, db, local_attempt  # noqa: E402


def chat(model, messages, temperature):
    import urllib.request

    num_ctx = sum(context_pack.tokens(m["content"]) for m in messages) + local_attempt.OUTPUT_TOKENS + 512
    body = {"model": model, "stream": False, "messages": messages, "options": {"num_ctx": num_ctx, "temperature": temperature, "num_predict": local_attempt.OUTPUT_TOKENS}}
    req = urllib.request.Request(f"{local_attempt.OLLAMA}/api/chat", data=json.dumps(body).encode(), headers={"Content-Type": "application/json"})
    with urllib.request.urlopen(req, timeout=900) as resp:  # nosec B310 -- fixed loopback URL
        return json.loads(resp.read())


def judge(reply: str, repo: Path, base: str, files: list[str]) -> str:
    try:
        edits = local_attempt.parse_edits(reply)
    except local_attempt.AttemptError as exc:
        return f"malformed: {exc}"
    for i, e in enumerate(edits, 1):
        if e["file"] not in files:
            return f"malformed: block {i}: {e['file']} not in scope"
        text = subprocess.run(["git", "-C", str(repo), "show", f"{base}:{e['file']}"], capture_output=True, text=True).stdout
        if e["search"] and text.count(e["search"]) != 1:
            return f"malformed: block {i}: found {text.count(e['search'])} times"
    return f"applies ({len(edits)} block(s))"


def main() -> int:
    ap = argparse.ArgumentParser()
    ap.add_argument("attempt_dir", type=Path)
    ap.add_argument("--model", required=True)
    ap.add_argument("--base", required=True)
    ap.add_argument("--task-db", required=True)
    ap.add_argument("--arc", required=True)
    ap.add_argument("--seq", type=int, required=True)
    ap.add_argument("--repo", type=Path, default=Path.cwd())
    ap.add_argument("--repeats", type=int, default=3)
    args = ap.parse_args()
    conn = db.connect(args.task_db)
    arc = db.get_arc(conn, args.arc)
    row = conn.execute("SELECT * FROM tasks WHERE arc_id = ? AND seq = ?", (arc["id"], args.seq)).fetchone()
    task = db.task_input(row)
    pack = (args.attempt_dir / "pack.txt").read_text()
    first = (args.attempt_dir / "round-1" / "reply.txt").read_text()
    feedback = (args.attempt_dir / "round-1" / "feedback.txt").read_text()
    user = local_attempt.user_message(task)
    history = [{"role": "system", "content": pack}, {"role": "user", "content": user}, {"role": "assistant", "content": first}, {"role": "user", "content": feedback}]
    fresh = [{"role": "system", "content": pack}, {"role": "user", "content": f"{user}\nA previous reply to this task failed. It was:\n\n{first}\n\n{feedback}"}]
    variants = {"history": (history, 0.2), "history-warm": (history, 0.7), "fresh": (fresh, 0.2)}
    for name, (messages, temperature) in variants.items():
        for n in range(args.repeats):
            reply = (chat(args.model, messages, temperature).get("message") or {}).get("content") or ""
            print(f"{name} #{n + 1}: same={reply.strip() == first.strip()} {judge(reply, args.repo, args.base, task['files'])}", flush=True)
    return 0


if __name__ == "__main__":
    sys.exit(main())
