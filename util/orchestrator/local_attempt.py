"""Run one local-model attempt at a task in a sandbox: pack, prompt, apply the edits, run the gates, record.

Project:     juniper-ml
Sub-Project: orchestrator
Author:      Paul Calnon (authored via Amp)
Created:     2026-12-17
Status:      permanent utility (phase O2)
Related:     notes/JUNIPER_2026-12-16_JUNIPER-ECOSYSTEM_ORCHESTRATOR-AGENT-DESIGN-AND-DEVELOPMENT-PLAN.md (§4.5, §5.2, §6.2, §6.3);
             util/orchestrator/sandbox.py, context_pack.py, gates.py; tests/test_orchestrator.py

The model answers with edit blocks, not a unified diff: a 7B model cannot reproduce hunk headers for a 1.6 MB file,
but it can copy a few lines exactly. Each block is

    FILE: docs/REFERENCE.md
    <<<<<<< SEARCH
    lines copied exactly from the file (without the pack's `N: ` line numbers)
    =======
    the replacement lines
    >>>>>>> REPLACE

An empty SEARCH creates a new file. A block whose SEARCH text is not found exactly once, or whose file is outside
the task's files, makes the reply malformed: nothing is applied and the attempt fails (§4.5 counts it toward
escalation). The Ollama call runs in this process, outside the sandbox, which has no network; only the gates run
inside it.

Results (the pack, the prompt's token counts, the raw reply, the diff and every gate log) are written under the
primary checkout's tmp/orchestrator/attempts/<id>/ and the verdicts into the attempts table. The sandbox is removed
afterwards unless `keep` is set. A task under a hard exclusion is refused: no local model works on it, even in shadow.
"""

from __future__ import annotations

import hashlib
import json
import re
import subprocess
import time
import urllib.request
from pathlib import Path

from orchestrator import context_pack, db, gates, sandbox

OLLAMA = "http://127.0.0.1:11434"
OUTPUT_TOKENS = 4096

INSTRUCTIONS = """
# How to answer

Reply with one or more edit blocks and nothing else. Each block:

FILE: <path relative to the repository root, one of the files in scope>
<<<<<<< SEARCH
<lines copied exactly from the file, without the `N: ` line-number prefixes shown in the excerpts>
=======
<the lines that replace them>
>>>>>>> REPLACE

The SEARCH text must appear exactly once in the file: copy one to five whole lines, enough to be unique, never a
`...` marker or a whole excerpt. To add lines, SEARCH for the line they follow and repeat it at the top of the
replacement. Leave SEARCH empty only to create a new file. Keep each block small and use as few blocks as the task needs. After the blocks you may add one line starting `NOTE:` to propose a
memory entry or flag a doubt.

Example: to add a bullet after the line `- old entry` in notes/x.md, the whole reply is

FILE: notes/x.md
<<<<<<< SEARCH
- old entry
=======
- old entry
- new entry
>>>>>>> REPLACE
"""


def user_message(task: dict) -> str:
    """The instructions, then the task again: a small model follows what it read last, which would otherwise be
    the excerpts it then copies back."""
    return f"{INSTRUCTIONS}\n# Your task\n\n{task.get('title', '')}: {task.get('description') or ''}\nFiles you may change: {', '.join(task.get('files') or [])}\n\nReply now with edit blocks only.\n"

BLOCK = re.compile(r"^FILE:\s*(?P<file>\S+)\s*\n<<<<<<< SEARCH\n(?P<search>.*?)^=======\n(?P<replace>.*?)^>>>>>>> REPLACE\s*$", re.S | re.M)
NUMBERED = re.compile(r"^\d+: ?")


class AttemptError(Exception):
    pass


def ollama_chat(model: str, system: str, user: str, num_ctx: int, timeout: float) -> dict:
    body = {"model": model, "stream": False, "messages": [{"role": "system", "content": system}, {"role": "user", "content": user}], "options": {"num_ctx": num_ctx, "temperature": 0.2, "num_predict": OUTPUT_TOKENS}}
    req = urllib.request.Request(f"{OLLAMA}/api/chat", data=json.dumps(body).encode(), headers={"Content-Type": "application/json"})
    with urllib.request.urlopen(req, timeout=timeout) as resp:  # nosec B310 -- fixed loopback URL
        return json.loads(resp.read())


def parse_edits(reply: str) -> list[dict]:
    """The reply's edit blocks; raise AttemptError when it holds none."""
    reply = reply.replace("\r\n", "\n")
    reply = re.sub(r"^```[\w-]*\n|^```\s*$", "", reply, flags=re.M)
    edits = [{"file": m["file"].strip("`"), "search": m["search"], "replace": m["replace"]} for m in BLOCK.finditer(reply)]
    if not edits:
        raise AttemptError("no edit blocks in the reply")
    for i, e in enumerate(edits, 1):
        # A block missing its closing marker makes the non-greedy match run on into the next block, so the
        # replacement carries the next block's markers. Measured 2026-12-17 (probe 1, qwen3:8b): the merged text
        # passed P3 and P4, because pre-commit's check-merge-conflict only looks during a merge.
        stray = re.search(r"^(FILE:|<<<<<<<|=======|>>>>>>>)", e["search"] + e["replace"], flags=re.M)
        if stray:
            raise AttemptError(f"block {i}: its text holds a block marker ({stray.group(1)!r}): a block is missing its end")
        lines = e["search"].splitlines(keepends=True)
        if lines and all(NUMBERED.match(line) for line in lines):
            e["search"] = "".join(NUMBERED.sub("", line, count=1) for line in lines)
    return edits


def apply_edits(checkout: Path, edits: list[dict], allowed: list[str]) -> list[str]:
    """Apply every edit or none; return the files changed. Raise AttemptError naming the first bad block."""
    staged: dict[str, str] = {}
    for i, e in enumerate(edits, 1):
        rel = e["file"]
        if rel not in allowed:
            raise AttemptError(f"block {i}: {rel} is not one of the task's files {allowed}")
        path = Path(checkout) / rel
        current = staged.get(rel)
        if current is None:
            current = path.read_text(encoding="utf-8") if path.is_file() else None
        if e["search"] == "":
            if current is not None:
                raise AttemptError(f"block {i}: empty SEARCH but {rel} exists")
            staged[rel] = e["replace"]
            continue
        if current is None:
            raise AttemptError(f"block {i}: {rel} does not exist")
        count = current.count(e["search"])
        if count != 1:
            raise AttemptError(f"block {i}: SEARCH text found {count} times in {rel}, want exactly 1")
        staged[rel] = current.replace(e["search"], e["replace"], 1)
    for rel, text in staged.items():
        path = Path(checkout) / rel
        path.parent.mkdir(parents=True, exist_ok=True)
        path.write_text(text, encoding="utf-8")
    return sorted(staged)


def results_root(repo: Path) -> Path:
    return sandbox.primary_checkout(repo) / "tmp" / "orchestrator"


def memory_dir(primary: Path) -> Path:
    """Claude Code's memory directory for a primary checkout, which the context pack draws entries from."""
    return Path.home() / ".claude" / "projects" / str(primary).replace("/", "-") / "memory"


def refuse_reason(triage: dict | None) -> str | None:
    if triage is None:
        return "the task has not been triaged"
    if triage["hard_exclusions"]:
        return "the task is under a hard exclusion: " + "; ".join(triage["hard_exclusions"])
    return None


def run(conn, cfg: dict, task_row, model: str, repo: Path, juniper: Path, base: str = "HEAD", kind: str = "shadow", probe_id: int | None = None, memory_dir: Path | None = None, sandbox_root: Path | None = None, results: Path | None = None, chat=ollama_chat, runner=None, tools: dict | None = None, timeout: float = 900, keep: bool = False) -> dict:
    """Run one attempt end to end and return its recorded result."""
    reason = refuse_reason(db.latest_triage(conn, task_row["id"]))
    if reason:
        raise AttemptError(f"refused: {reason}")
    task = {**db.task_input(task_row), "gates": json.loads(task_row["gates"])}
    gates.check_spec(task["gates"], f"task {task_row['seq']}")
    repo = Path(repo).resolve()
    root = Path(sandbox_root or sandbox.default_root(repo)).resolve()
    base_sha = subprocess_sha(repo, base)
    box = sandbox.create(repo, f"t{task_row['seq']}-{model}", base_sha, root)
    attempt_id = db.start_attempt(conn, task_row["id"], kind, model, base_sha, str(box), probe_id)
    out = Path(results or results_root(repo)) / "attempts" / str(attempt_id)
    out.mkdir(parents=True, exist_ok=True)
    result: dict = {"model": model, "base_sha": base_sha}
    state, passed = "failed", False
    try:
        problems = sandbox.verify(box, root)
        if problems:
            raise AttemptError("refused: not a sandbox: " + "; ".join(problems))
        tier = (db.latest_triage(conn, task_row["id"]) or {}).get("shadow_tier") or "T1"
        budget = cfg["tiers"]["tiers"][tier].get("context_budget_tokens") or cfg["tiers"]["tiers"]["T1"]["context_budget_tokens"]
        repo_name = sandbox.primary_checkout(repo).name
        pack = context_pack.build(task, repo_name, juniper, box, budget, tier, model, memory_dir, out.parent.parent / "packs")
        (out / "pack.txt").write_text(pack["text"], encoding="utf-8")
        result["pack"] = {k: pack[k] for k in ("tokens", "budget", "key", "hazards", "memory", "excerpts", "cached")}
        started = time.monotonic()
        user = user_message(task)
        reply = chat(model, pack["text"], user, pack["tokens"] + context_pack.tokens(user) + OUTPUT_TOKENS + 512, timeout)
        result["model_seconds"] = round(time.monotonic() - started, 1)
        content = (reply.get("message") or {}).get("content") or ""
        (out / "reply.txt").write_text(content, encoding="utf-8")
        result["ollama"] = {k: reply.get(k) for k in ("prompt_eval_count", "eval_count", "load_duration", "total_duration")}
        result["truncated"] = (reply.get("eval_count") or 0) >= OUTPUT_TOKENS
        result["note"] = next((line[5:].strip() for line in content.splitlines() if line.startswith("NOTE:")), None)
        try:
            result["applied"] = apply_edits(box, parse_edits(content), task["files"])
        except AttemptError as exc:
            result["malformed"] = str(exc)
            state = "malformed"
            return result
        run_in_box = runner or sandbox.run
        verdicts = gates.run_gates(box, base_sha, task, cfg, run_in_box, tools)
        diff = subprocess_out(box, "diff", "--cached", base_sha)
        (out / "attempt.diff").write_text(diff, encoding="utf-8")
        for name, v in verdicts["gates"].items():
            (out / f"{name}.log").write_text(v["log"], encoding="utf-8")
        result["diff_sha"] = hashlib.sha256(diff.encode()).hexdigest()[:16]
        result["gates"] = {name: {"status": v["status"], "reason": v["reason"]} for name, v in verdicts["gates"].items()}
        result["changed"] = verdicts["changed"]
        passed = verdicts["passed"]
        state = "passed" if passed else "failed"
        return result
    except (AttemptError, context_pack.PackError, sandbox.SandboxError, OSError, ValueError) as exc:
        result["error"] = str(exc)
        state = "error"
        return result
    finally:
        (out / "result.json").write_text(json.dumps(result, indent=2), encoding="utf-8")
        db.finish_attempt(conn, attempt_id, state, passed if state in ("passed", "failed") else False, result, str(out))
        result.update({"attempt_id": attempt_id, "state": state, "passed": passed, "results_dir": str(out), "sandbox": str(box)})
        if not keep:
            sandbox.remove(box, root)


def subprocess_out(cwd: Path, *args: str) -> str:
    return subprocess.run(["git", "-C", str(cwd), *args], capture_output=True, text=True, check=True).stdout


def subprocess_sha(repo: Path, rev: str) -> str:
    return subprocess_out(repo, "rev-parse", "--verify", f"{rev}^{{commit}}").strip()
