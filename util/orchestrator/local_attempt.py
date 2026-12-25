"""Run one local-model attempt at a task in a sandbox: pack, prompt, apply the edits, run the gates, record.

Project:     juniper-ml
Sub-Project: orchestrator
Author:      Paul Calnon (authored via Amp)
Created:     2026-12-17
Status:      permanent utility (phases O2, O5 and O6)
Related:     notes/JUNIPER_2026-12-16_JUNIPER-ECOSYSTEM_ORCHESTRATOR-AGENT-DESIGN-AND-DEVELOPMENT-PLAN.md (§4.5, §5.2, §6.2, §6.3, §9.5);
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

Self-checking (§11.2 item 2, phase O5): an attempt runs up to `rounds` rounds, by default gates.yaml's
`retry.max_local_attempts`. When a round's reply is malformed or fails a gate, the same model gets its reply back
with the reason (the parse error, or each failed gate's reason and log), in the same conversation, and answers
again. Before each later round the sandbox is reset to the base commit, so the pack's excerpts stay true and every
reply is a whole answer, never a patch on a patch. Errors that are not the model's (Ollama down, a pack or sandbox
fault) end the attempt at once. The attempt is recorded once, with every round.

Results (the pack, and per round the raw reply, the feedback sent, the diff and every gate log) are written under
the primary checkout's tmp/orchestrator/attempts/<id>/ (round-<n>/ for each round) and the verdicts into the
attempts table. The sandbox is removed afterwards unless `keep` is set. A task under a hard exclusion is refused:
no local model works on it, even in shadow.

Live attempts (phase O6, §6.3): when the task's triage routed it live to a certified model and that model makes the
attempt, the attempt is of kind 'live'. It still runs in a sandbox, and nothing from it is pushed: a pass leaves
the task `review`, its diff under the results directory for the lead to land (apply it in a worktree, commit it
signed, and `report` the task done, which queues the worker's run of its check). A failed or malformed live attempt
escalates the task to the shadow_route's tier with a new triage (§4.5) and leaves it `escalated`; an error, which
is not the model's, leaves it as it was. Before a live attempt starts, the certification is read again: a model
that has failed gates.yaml's decertify_failures_in_last_10 of its last 10 live attempts in the category since its
certification is refused, and a re-triage routes the task to the cloud. Under a certification that requires
`names-line`, a live attempt is also refused when the line the task names is not that line at the base.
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
from orchestrator import triage as triage_mod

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
    read_only = list((task.get("gates") or {}).get("optional_files", []))
    change = [f for f in task.get("files") or [] if f not in read_only]
    reads = f"\nFiles to read but not change (the scope check fails any edit to them): {', '.join(read_only)}" if read_only else ""
    return f"{INSTRUCTIONS}\n# Your task\n\n{task.get('title', '')}: {task.get('description') or ''}\nFiles you must change, each of them: {', '.join(change)}{reads}\n\nReply now with edit blocks only.\n"

BLOCK = re.compile(r"^FILE:\s*(?P<file>\S+)\s*\n<<<<<<< SEARCH\n(?P<search>.*?)^=======\n(?P<replace>.*?)^>>>>>>> REPLACE\s*$", re.S | re.M)
NUMBERED = re.compile(r"^\d+: ?")


class AttemptError(Exception):
    pass


FEEDBACK_LOG_CHARS = 3000  # the tail of each failed gate's log that goes back to the model


def ollama_chat(model: str, messages: list[dict], num_ctx: int, timeout: float) -> dict:
    body = {"model": model, "stream": False, "messages": messages, "options": {"num_ctx": num_ctx, "temperature": 0.2, "num_predict": OUTPUT_TOKENS}}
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
        numbered_search = bool(lines) and all(NUMBERED.match(line) for line in lines)
        if numbered_search:
            e["search"] = "".join(NUMBERED.sub("", line, count=1) for line in lines)
        # A REPLACE copied from the excerpts carries their line numbers too, and they would be written into the file.
        # Measured 2026-12-24 (shadow round 3, attempt 182): a numbered SEARCH was stripped, its numbered REPLACE was
        # not, and the result passed every gate. Strip them only alongside a stripped SEARCH, from every line; refuse
        # any other REPLACE that carries them.
        rlines = e["replace"].splitlines(keepends=True)
        numbered = [line for line in rlines if NUMBERED.match(line)]
        if numbered_search and rlines and len(numbered) == len(rlines):
            e["replace"] = "".join(NUMBERED.sub("", line, count=1) for line in rlines)
        elif numbered and (numbered_search or len(numbered) == len(rlines)):
            raise AttemptError(f"block {i}: {len(numbered)} of its {len(rlines)} REPLACE lines start with an excerpt's line number (`{NUMBERED.match(numbered[0]).group(0).strip()}`), which would be written into the file")
    return edits


def nearest(text: str, search: str) -> str | None:
    """The file's own lines around where a SEARCH the file lacks most likely meant: its longest line, stripped of an
    excerpt's line number, that matches exactly one line of the file."""
    rows = text.splitlines()
    wanted = (NUMBERED.sub("", line, count=1).strip() for line in search.splitlines())
    for want in sorted({w for w in wanted if w not in ("", "...", "…")}, key=len, reverse=True):
        hits = [i for i, row in enumerate(rows) if row.strip() == want]
        if len(hits) == 1:
            return "\n".join(rows[max(0, hits[0] - 1) : hits[0] + 2])
    return None


def search_hints(search: str, text: str = "") -> list[str]:
    """Why SEARCH text the file lacks was likely copied wrong, and the file's own text to copy instead. Measured
    2026-12-22 on row 1's task 8: qwen2.5-coder:7b and qwen3:8b, told only that a block was not found or what was wrong
    with it, sent the same reply again, nine times of nine at temperatures 0.2 and 0.7."""
    lines = search.splitlines()
    hints = []
    if any(line.strip() in ("...", "…") for line in lines):
        hints.append("it holds a `...` line, which marks text an excerpt left out, not text in the file")
    numbered = [line for line in lines if NUMBERED.match(line)]
    if numbered:
        hints.append(f"{len(numbered)} of its {len(lines)} lines {'starts' if len(numbered) == 1 else 'start'} with an excerpt's line number (`{NUMBERED.match(numbered[0]).group(0).strip()}`), which is not in the file")
    if len(lines) > 5:
        hints.append(f"it is {len(lines)} lines long, not one to five")
    near = nearest(text, search)
    if near is not None:
        hints.append(f"the file's own text there, to copy exactly, is:\n{near}\n")
    return hints


LOOSE_MIN_CHARS = 20  # a shorter fragment or sentence too easily matches once by chance
BLOCK_START = re.compile(r"(>\s*)*([-*+]\s|\d+[.)]\s|#|\||```|~~~|$)")  # a Markdown line that is not a paragraph's continuation


def loose_match(text: str, search: str, replace: str, rel: str) -> tuple[str, str] | None:
    """The text after one edit whose SEARCH the file lacks, by a rule accepted only where it matches exactly once:

    - fragment: a one-line SEARCH that is part of a line, replaced in place;
    - wrapped: in Markdown only, a one-line SEARCH that is a sentence the file wraps over two to five lines (runs of
      whitespace collapsed); the lines that hold it become one line, which renders the same in a paragraph.

    Both want a one-line REPLACE. Returns (rule, new text) or None. Measured 2026-12-23 on shadow round 2's 26
    all-malformed attempts (plan §9.7): these two rules rescued 10 that passed every gate and the lead approved, and
    a whitespace-insensitive rule's one rescue re-nested a bullet, so there is none."""
    want, new = search.rstrip("\n"), replace.rstrip("\n")
    if "\n" in want or "\n" in new or len(want.strip()) < LOOSE_MIN_CHARS:
        return None
    if text.count(want) == 1:
        return "fragment", text.replace(want, new, 1)
    if not rel.endswith(".md"):
        return None
    sentence = " ".join(want.split())
    rows = text.splitlines(keepends=True)
    flat = [" ".join(row.split()) for row in rows]
    # the runs of two to five lines that hold the sentence and would not without their first or their last line, and
    # whose later lines continue the first one's paragraph rather than start a list item, heading, table row or fence
    found = [(i, k) for k in range(2, 6) for i in range(len(rows) - k + 1) if sentence in " ".join(flat[i : i + k]) and sentence not in " ".join(flat[i : i + k - 1]) and sentence not in " ".join(flat[i + 1 : i + k]) and not any(BLOCK_START.match(f) for f in flat[i + 1 : i + k])]
    if len(found) != 1:
        return None
    i, k = found[0]
    indent = re.match(r"[ \t>]*", rows[i]).group(0)
    joined = indent + " ".join(flat[i : i + k]).replace(sentence, " ".join(new.split()), 1) + "\n"
    return "wrapped", "".join(rows[:i]) + joined + "".join(rows[i + k :])


def apply_edits(checkout: Path, edits: list[dict], allowed: list[str]) -> list[str]:
    """Apply every edit or none; return the files changed. Raise AttemptError naming the first bad block. An edit
    applied by loose_match() gets its rule as `match`."""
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
        loose = loose_match(current, e["search"], e["replace"], rel) if count == 0 else None
        if loose is not None:
            e["match"], staged[rel] = loose
            continue
        if count != 1:
            hints = search_hints(e["search"], current) if count == 0 else ["add a line before or after it so it matches once; to change each copy, give each its own block"]
            raise AttemptError(f"block {i}: SEARCH text found {count} times in {rel}, want exactly 1" + "".join(f"; {h}" for h in hints))
        staged[rel] = current.replace(e["search"], e["replace"], 1)
    for rel, text in staged.items():
        path = Path(checkout) / rel
        path.parent.mkdir(parents=True, exist_ok=True)
        path.write_text(text, encoding="utf-8")
    return sorted(staged)


AGAIN = "Nothing of that reply is kept: the files are again exactly as the excerpts show. Reply with the complete edit blocks for the whole task, and nothing else."


def malformed_feedback(reason: str, truncated: bool) -> str:
    # No punctuation after the reason: it may end with the file's own lines, and a model copies a period too
    # (measured 2026-12-22, qwen2.5-coder:7b).
    cut = f"\nIt was cut off at {OUTPUT_TOKENS} tokens: use fewer, smaller blocks." if truncated else ""
    return f"Your reply could not be applied: {reason.rstrip()}{cut}\nCopy SEARCH lines exactly from the file: no `N: ` line numbers, no `...`, one to five whole lines that appear once. {AGAIN}\n"


def gate_feedback(verdicts: dict) -> str:
    parts = ["Your edits applied, but the checks failed:"]
    if verdicts.get("reason"):
        parts.append(f"- {verdicts['reason']}")
    for name, v in verdicts["gates"].items():
        if v["status"] == "fail":
            log = v["log"] if len(v["log"]) <= FEEDBACK_LOG_CHARS else "...\n" + v["log"][-FEEDBACK_LOG_CHARS:]
            parts.append(f"\n## {name}: {v['reason']}\n{log}")
    parts.append(f"\nFix what these checks report. {AGAIN}\n")
    return "\n".join(parts)


def reset(box: Path, base_sha: str) -> None:
    """Put the sandbox back at the base commit, its ignored files gone too except tmp/ (bubblewrap's TMPDIR). Runs on
    the host, which is safe because a sandboxed command cannot write the sandbox's .git (sandbox.py)."""
    subprocess_out(box, "reset", "-q", "--hard", base_sha)
    subprocess_out(box, "clean", "-q", "-ffdx", "-e", "/tmp/")  # the sandbox root's tmp/, as a gitignore pattern # tmp-path-literal: allow


def results_root(repo: Path) -> Path:
    return sandbox.primary_checkout(repo) / "tmp" / "orchestrator"


def memory_dir(primary: Path) -> Path:
    """Claude Code's memory directory for a primary checkout, which the context pack draws entries from."""
    return Path.home() / ".claude" / "projects" / str(primary).replace("/", "-") / "memory"


def live_refusal(conn, cfg: dict, task_row, model: str, tri: dict) -> str | None:
    """Why a live attempt may not start now, or None: the certification its triage relied on is gone, names
    another model, or has been lost since."""
    cert = triage_mod.certification(cfg, tri["route_tier"], task_row["category"])
    if cert is None or cert["model"] != model:
        return f"{tri['route_tier']} is no longer certified for category {task_row['category']} with {model}: re-triage the task"
    lost = triage_mod.decertified(db.live_record(conn, model, task_row["category"], cert["since"]), cfg)
    if lost:
        return f"{model} is de-certified for category {task_row['category']}: it {lost}; re-triage the task"
    short = triage_mod.unmet(cert, db.task_input(task_row))
    return f"the certification for category {task_row['category']} requires more: {short}; re-triage the task" if short else None


def stale_line(repo: Path, base_sha: str, task: dict) -> str | None:
    """Why the line a task names is not that line at `base_sha`, or None: a live attempt on a `names-line`
    certification must not start from a line number or text that has moved since the task was written."""
    path, number, text = triage_mod.named_line(task)
    try:
        lines = subprocess_out(repo, "show", f"{base_sha}:{path}").split("\n")
    except subprocess.CalledProcessError:
        return f"{path} does not exist at {base_sha[:9]}"
    if number > len(lines) or lines[number - 1] != text:
        return f"line {number} of {path} at {base_sha[:9]} is not the line the task quotes"
    return None


def refuse_reason(triage: dict | None) -> str | None:
    if triage is None:
        return "the task has not been triaged"
    if triage["hard_exclusions"]:
        return "the task is under a hard exclusion: " + "; ".join(triage["hard_exclusions"])
    return None


def run(conn, cfg: dict, task_row, model: str, repo: Path, juniper: Path, base: str = "HEAD", kind: str | None = None, probe_id: int | None = None, memory_dir: Path | None = None, sandbox_root: Path | None = None, results: Path | None = None, chat=ollama_chat, runner=None, tools: dict | None = None, timeout: float = 900, keep: bool = False, rounds: int | None = None) -> dict:
    """Run one attempt end to end, self-checking for up to `rounds` rounds, and return its recorded result. The
    result's top-level verdict fields are the last round's; `rounds` lists each round's. Without `kind`, the
    attempt is 'live' when the task's triage routed it live to `model`, and 'shadow' otherwise."""
    rounds = rounds or cfg["gates"]["retry"]["max_local_attempts"]
    tri = db.latest_triage(conn, task_row["id"])
    reason = refuse_reason(tri)
    if reason:
        raise AttemptError(f"refused: {reason}")
    kind = kind or ("live" if tri["mode"] == "live" and tri["model"] == model else "shadow")
    if kind == "live":
        reason = live_refusal(conn, cfg, task_row, model, tri)
        if reason:
            raise AttemptError(f"refused: {reason}")
    task = {**db.task_input(task_row), "gates": json.loads(task_row["gates"])}
    gates.check_spec(task["gates"], f"task {task_row['seq']}")
    repo = Path(repo).resolve()
    root = Path(sandbox_root or sandbox.default_root(repo)).resolve()
    base_sha = subprocess_sha(repo, base)
    if kind == "live" and "names-line" in (triage_mod.certification(cfg, tri["route_tier"], task_row["category"]) or {}).get("requires", []):
        reason = stale_line(repo, base_sha, task)
        if reason:
            raise AttemptError(f"refused: {reason}; correct the task and re-triage it")
    box = sandbox.create(repo, f"t{task_row['seq']}-{model}", base_sha, root)
    attempt_id = db.start_attempt(conn, task_row["id"], kind, model, base_sha, str(box), probe_id)
    out = Path(results or results_root(repo)) / "attempts" / str(attempt_id)
    out.mkdir(parents=True, exist_ok=True)
    result: dict = {"model": model, "base_sha": base_sha, "rounds": []}
    state, passed = "failed", False
    try:
        problems = sandbox.verify(box, root)
        if problems:
            raise AttemptError("refused: not a sandbox: " + "; ".join(problems))
        tier = tri.get("shadow_tier") or (tri["route_tier"] if kind == "live" else "T1")
        budget = cfg["tiers"]["tiers"][tier].get("context_budget_tokens") or cfg["tiers"]["tiers"]["T1"]["context_budget_tokens"]
        repo_name = sandbox.primary_checkout(repo).name
        pack = context_pack.build(task, repo_name, juniper, box, budget, tier, model, memory_dir, out.parent.parent / "packs")
        (out / "pack.txt").write_text(pack["text"], encoding="utf-8")
        result["pack"] = {k: pack[k] for k in ("tokens", "budget", "key", "hazards", "memory", "excerpts", "cached")}
        messages = [{"role": "system", "content": pack["text"]}, {"role": "user", "content": user_message(task)}]
        counts = result["ollama"] = {"prompt_eval_count": 0, "eval_count": 0, "load_duration": 0, "total_duration": 0}
        result["model_seconds"] = 0.0
        for n in range(1, rounds + 1):
            step: dict = {"round": n}
            result["rounds"].append(step)
            here = out / f"round-{n}"
            here.mkdir(exist_ok=True)
            if n > 1:
                reset(box, base_sha)
            started = time.monotonic()
            reply = chat(model, messages, sum(context_pack.tokens(m["content"]) for m in messages) + OUTPUT_TOKENS + 512, timeout)
            result["model_seconds"] = round(result["model_seconds"] + time.monotonic() - started, 1)
            content = (reply.get("message") or {}).get("content") or ""
            (here / "reply.txt").write_text(content, encoding="utf-8")
            for k in counts:
                counts[k] += reply.get(k) or 0
            step["eval_count"] = reply.get("eval_count")
            step["truncated"] = (reply.get("eval_count") or 0) >= OUTPUT_TOKENS
            step["note"] = next((line[5:].strip() for line in content.splitlines() if line.startswith("NOTE:")), None)
            try:
                edits = parse_edits(content)
                step["applied"] = apply_edits(box, edits, task["files"])
                if any("match" in e for e in edits):
                    step["loose_match"] = [e.get("match", "exact") for e in edits]
            except AttemptError as exc:
                step["malformed"] = str(exc)
                state, feedback = "malformed", malformed_feedback(str(exc), step["truncated"])
            else:
                verdicts = gates.run_gates(box, base_sha, task, cfg, runner or sandbox.run, tools)
                diff = subprocess_out(box, "diff", "--cached", base_sha)
                (here / "attempt.diff").write_text(diff, encoding="utf-8")
                for name, v in verdicts["gates"].items():
                    (here / f"{name}.log").write_text(v["log"], encoding="utf-8")
                step["diff_sha"] = hashlib.sha256(diff.encode()).hexdigest()[:16]
                step["gates"] = {name: {"status": v["status"], "reason": v["reason"]} for name, v in verdicts["gates"].items()}
                step["changed"] = verdicts["changed"]
                passed = verdicts["passed"]
                state = "passed" if passed else "failed"
                feedback = gate_feedback(verdicts)
            step["state"] = state
            if passed or n == rounds:
                break
            (here / "feedback.txt").write_text(feedback, encoding="utf-8")
            messages += [{"role": "assistant", "content": content}, {"role": "user", "content": feedback}]
        result.update({k: v for k, v in result["rounds"][-1].items() if k not in ("round", "state", "eval_count")})
        return result
    except (AttemptError, context_pack.PackError, sandbox.SandboxError, subprocess.CalledProcessError, OSError, ValueError) as exc:
        result["error"] = str(exc)
        state = "error"
        return result
    finally:
        (out / "result.json").write_text(json.dumps(result, indent=2), encoding="utf-8")
        db.finish_attempt(conn, attempt_id, state, passed if state in ("passed", "failed") else False, result, str(out))
        result.update({"attempt_id": attempt_id, "kind": kind, "state": state, "passed": passed, "results_dir": str(out), "sandbox": str(box)})
        if kind == "live" and state == "passed":
            db.set_task_state(conn, task_row["id"], "review")
        elif kind == "live" and state in ("failed", "malformed"):
            db.record_triage(conn, task_row["id"], triage_mod.escalate(tri, cfg, f"live attempt {attempt_id} by {model} was {state}"))
            db.set_task_state(conn, task_row["id"], "escalated")
        if not keep:
            sandbox.remove(box, root)


def subprocess_out(cwd: Path, *args: str) -> str:
    return subprocess.run(["git", "-C", str(cwd), *args], capture_output=True, text=True, check=True).stdout


def subprocess_sha(repo: Path, rev: str) -> str:
    return subprocess_out(repo, "rev-parse", "--verify", f"{rev}^{{commit}}").strip()
