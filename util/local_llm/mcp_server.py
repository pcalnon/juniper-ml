#!/usr/bin/env python3
"""MCP server that hands bounded drafting jobs to the local Ollama model (plan §6.2, route B).

Project:     juniper-ml
Sub-Project: local LLM routing
Author:      Paul Calnon (authored via Amp)
Created:     2026-12-16
Status:      permanent utility
Related:     notes/JUNIPER_2026-12-15_JUNIPER-ECOSYSTEM_OLLAMA-LOCAL-LLM-INSTALL-AND-INTEGRATION-PLAN.md (§6);
             util/local_llm/triage.py; tests/test_local_llm.py

A cloud agent (Claude Code, Amp or Cursor) stays in charge and calls these tools for one-shot jobs:
  local_llm_draft   draft code, tests, a docstring, a commit message, a summary or an explanation
  local_llm_triage  classify a task L0 / L1 / L2 with util/local_llm/triage.py
  local_llm_status  the server, the configured model, whether it is loaded, and free GPU memory

The local model never writes a file or runs a command: its draft comes back as text for the cloud agent
to review. local_llm_draft refuses a task that triage puts under a hard exclusion, and refuses when the
model is not loaded and the GPU lacks room for it (a cascor training run may hold it), so the caller does
the job itself instead of waiting on a CPU-bound model.

Standard library only, so any Python >= 3.10 can launch it: MCP's stdio transport is newline-delimited
JSON-RPC 2.0. Configuration, by environment:
  JUNIPER_LOCAL_LLM_MODEL  model or alias to call (default juniper-local-fast)
  OLLAMA_HOST              server URL (default http://127.0.0.1:11434)
  JUNIPER_LOCAL_LLM_LOG    log file (default ~/.local/state/juniper/local_llm/calls.jsonl)
Each draft and each refusal is logged there, one JSON row. The default sits outside every checkout because
the harnesses launch an installed copy (util/local_llm/install_mcp.bash) that belongs to no checkout.

Install and register with Claude Code, Amp and Cursor: bash util/local_llm/install_mcp.bash
"""

from __future__ import annotations

import datetime
import json
import os
import subprocess
import sys
import time
import urllib.error
import urllib.request
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
from triage import triage  # noqa: E402

SERVER_NAME = "juniper-local-llm"
SERVER_VERSION = "0.1.0"
PROTOCOL_VERSIONS = ("2025-06-18", "2025-03-26", "2024-11-05")
MODEL = os.environ.get("JUNIPER_LOCAL_LLM_MODEL", "juniper-local-fast")
HOST = os.environ.get("OLLAMA_HOST", "http://127.0.0.1:11434")
if not HOST.startswith("http"):
    HOST = "http://" + HOST
# The benchmark (plan §5) measured qwen2.5-coder:7b falling from ~70 to ~4 tokens/s once a 32k
# context spilled off the GPU, so drafts stay at or below 16k.
MAX_CTX = 16384
MIN_FREE_VRAM_MIB = 5500

TASK_PROMPTS = {
    "code": "Write the requested code. Reply with one fenced code block and nothing else.",
    "tests": "Write unit tests for the given code with the unittest module. Cover normal cases, boundaries and error cases. Reply with one fenced code block.",
    "docstring": "Add or improve docstrings in the given code without changing its behaviour. Reply with the full revised code in one fenced code block.",
    "commit_message": "Write a git commit message for the given diff: an imperative subject of at most 72 characters with no trailing period, a blank line, then a short body saying why. Reply with the message only.",
    "summarize": "Summarize the given text for an engineer. Lead with the most important fact, such as the failing test and its file and line. Be brief.",
    "explain": "Explain what the given code or diff does and any risk you see, briefly and concretely.",
    "other": "Do the requested job concisely.",
}

TOOLS = [
    {
        "name": "local_llm_draft",
        "description": (
            "Hand a bounded, one-shot drafting job to the local model on this workstation instead of spending cloud-model tokens: "
            "code for one function, unit tests, docstrings, a commit message, a log summary, or an explanation. The result is an "
            "unreviewed draft from a small model: check it before using it. Refused for anything touching signing, releases, pushes, "
            "secrets, CI workflows or other hazards, and when the GPU is busy; then do the job yourself."
        ),
        "inputSchema": {
            "type": "object",
            "properties": {
                "task": {"type": "string", "enum": sorted(TASK_PROMPTS), "description": "The kind of job."},
                "instructions": {"type": "string", "description": "What to produce, stated fully: the model has no other context."},
                "input": {"type": "string", "description": "The code, diff, or log the job is about."},
                "files": {"type": "array", "items": {"type": "string"}, "description": "Repository paths the job concerns, for the hazard check."},
            },
            "required": ["task", "instructions"],
        },
    },
    {
        "name": "local_llm_triage",
        "description": "Classify a task: L0 (local one-shot draft), L1 (local session with cloud review) or L2 (cloud), with the reasons. Deterministic; hazards always come back L2.",
        "inputSchema": {
            "type": "object",
            "properties": {
                "description": {"type": "string"},
                "files": {"type": "array", "items": {"type": "string"}},
                "repos": {"type": "array", "items": {"type": "string"}},
                "one_shot": {"type": "boolean", "description": "The job is a draft the local model returns as text, writing nothing."},
                "mechanical_check": {"type": "boolean", "description": "A test, linter or exact check can grade the result."},
            },
            "required": ["description"],
        },
    },
    {
        "name": "local_llm_status",
        "description": "Report the local Ollama server version, the configured model, whether it is loaded, and free GPU memory.",
        "inputSchema": {"type": "object", "properties": {}},
    },
]


# --------------------------------------------------------------------------------------------- Ollama
def ollama(path: str, body: dict | None = None, timeout: float = 600.0) -> dict:
    data = json.dumps(body).encode() if body is not None else None
    req = urllib.request.Request(HOST + path, data=data, headers={"Content-Type": "application/json"})
    with urllib.request.urlopen(req, timeout=timeout) as resp:
        return json.loads(resp.read())


def free_vram_mib() -> int | None:
    try:
        out = subprocess.run(["nvidia-smi", "--query-gpu=memory.free", "--format=csv,noheader,nounits"], capture_output=True, text=True, timeout=10).stdout
        return int(out.split()[0])
    except (OSError, ValueError, IndexError, subprocess.TimeoutExpired):
        return None


def model_loaded() -> bool:
    models = ollama("/api/ps", timeout=10).get("models", [])
    names = {m.get("name") for m in models} | {m.get("model") for m in models}
    return MODEL in names or f"{MODEL}:latest" in names


def log_call(row: dict) -> None:
    default = Path.home() / ".local" / "state" / "juniper" / "local_llm" / "calls.jsonl"
    log_file = Path(os.environ.get("JUNIPER_LOCAL_LLM_LOG") or default)
    row["at"] = datetime.datetime.now(datetime.timezone.utc).isoformat(timespec="seconds")
    try:
        log_file.parent.mkdir(parents=True, exist_ok=True)
        with log_file.open("a") as fh:
            fh.write(json.dumps(row) + "\n")
    except OSError as exc:
        # A failed log write must not fail the tool call. Report it on stderr, which MCP clients
        # keep as the server's log; stdout carries the protocol.
        print(f"{SERVER_NAME}: cannot write {log_file}: {exc}", file=sys.stderr)


# ---------------------------------------------------------------------------------------------- tools
def tool_status(_: dict) -> tuple[str, bool]:
    try:
        version = ollama("/api/version", timeout=10).get("version")
        loaded = model_loaded()
    except (urllib.error.URLError, TimeoutError, OSError) as exc:
        return f"Ollama is not reachable at {HOST}: {exc}", True
    return json.dumps({"ollama": version, "host": HOST, "model": MODEL, "model_loaded": loaded, "free_vram_mib": free_vram_mib()}, indent=2), False


def tool_triage(args: dict) -> tuple[str, bool]:
    result = triage(args.get("description", ""), args.get("files"), args.get("repos"), bool(args.get("one_shot")), bool(args.get("mechanical_check")))
    return json.dumps(result, indent=2), False


def tool_draft(args: dict) -> tuple[str, bool]:
    task = args.get("task", "other")
    if task not in TASK_PROMPTS:
        return f"Unknown task {task!r}; use one of {sorted(TASK_PROMPTS)}.", True
    instructions, source = args.get("instructions", ""), args.get("input", "")
    verdict = triage(instructions, args.get("files"), None, one_shot=True)
    hard = [r for r in verdict["reasons"] if r.startswith("hard exclusion")]
    if hard:
        log_call({"tool": "local_llm_draft", "task": task, "refused": hard})
        return "Refused: " + "; ".join(hard) + ". Do this job with the cloud model.", True
    try:
        if not model_loaded():
            free = free_vram_mib()
            if free is not None and free < MIN_FREE_VRAM_MIB:
                log_call({"tool": "local_llm_draft", "task": task, "refused": [f"GPU busy: {free} MiB free"]})
                return f"Refused: the GPU has {free} MiB free and the model is not loaded (a training run may hold it). Do this job with the cloud model.", True
        prompt = instructions + (f"\n\n```\n{source}\n```" if source else "")
        num_ctx = min(MAX_CTX, max(4096, int(len(prompt) / 3) + 2048))
        started = time.monotonic()
        reply = ollama("/api/chat", {"model": MODEL, "stream": False, "messages": [{"role": "system", "content": TASK_PROMPTS[task]}, {"role": "user", "content": prompt}], "options": {"num_ctx": num_ctx, "temperature": 0.2}})
    except (urllib.error.URLError, TimeoutError, OSError) as exc:
        log_call({"tool": "local_llm_draft", "task": task, "error": str(exc)})
        return f"Local model unavailable ({exc}). Do this job with the cloud model.", True
    elapsed = round(time.monotonic() - started, 1)
    text = reply.get("message", {}).get("content", "")
    tokens = reply.get("eval_count", 0)
    log_call({"tool": "local_llm_draft", "task": task, "model": MODEL, "prompt_tokens": reply.get("prompt_eval_count"), "output_tokens": tokens, "seconds": elapsed})
    header = f"[Unreviewed draft from local model {MODEL}: {tokens} tokens in {elapsed}s. Check it before use.]\n\n"
    return header + text, False


HANDLERS = {"local_llm_draft": tool_draft, "local_llm_triage": tool_triage, "local_llm_status": tool_status}


# ----------------------------------------------------------------------------------------- JSON-RPC
def handle(message: dict) -> dict | None:
    method, msg_id = message.get("method"), message.get("id")
    if msg_id is None:
        return None  # a notification, such as notifications/initialized
    if method == "initialize":
        asked = message.get("params", {}).get("protocolVersion")
        result = {"protocolVersion": asked if asked in PROTOCOL_VERSIONS else PROTOCOL_VERSIONS[0], "capabilities": {"tools": {}}, "serverInfo": {"name": SERVER_NAME, "version": SERVER_VERSION}}
    elif method == "ping":
        result = {}
    elif method == "tools/list":
        result = {"tools": TOOLS}
    elif method == "tools/call":
        params = message.get("params", {})
        handler = HANDLERS.get(params.get("name"))
        if handler is None:
            return {"jsonrpc": "2.0", "id": msg_id, "error": {"code": -32602, "message": f"unknown tool {params.get('name')!r}"}}
        text, is_error = handler(params.get("arguments") or {})
        result = {"content": [{"type": "text", "text": text}], "isError": is_error}
    else:
        return {"jsonrpc": "2.0", "id": msg_id, "error": {"code": -32601, "message": f"method not found: {method}"}}
    return {"jsonrpc": "2.0", "id": msg_id, "result": result}


def main() -> int:
    for line in sys.stdin:
        line = line.strip()
        if not line:
            continue
        try:
            message = json.loads(line)
        except json.JSONDecodeError:
            reply = {"jsonrpc": "2.0", "id": None, "error": {"code": -32700, "message": "parse error"}}
        else:
            reply = handle(message)
        if reply is not None:
            sys.stdout.write(json.dumps(reply) + "\n")
            sys.stdout.flush()
    return 0


if __name__ == "__main__":
    sys.exit(main())
