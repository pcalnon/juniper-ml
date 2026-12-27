#!/usr/bin/env python3
"""Time gpt-oss:20b on yamaguchi against a checker-shaped unit, beside the two models O8's round 1 names.

Project:     juniper-ml
Sub-Project: orchestrator (O8, local role agents)
Author:      Paul Calnon (authored via Amp)
Created:     2026-12-27
Status:      ad-hoc, diagnostic
Retire when: RETAINED -- ad-hoc scripts are kept as provenance of record
Related:     notes/JUNIPER_2026-12-16_JUNIPER-ECOSYSTEM_ORCHESTRATOR-AGENT-DESIGN-AND-DEVELOPMENT-PLAN.md §12.1

The O8 design said gpt-oss:20b "does not fit" the host's 8 GB card. The Overtoad asked for that to be tested. The
orchestrator's five gpt-oss:20b attempts (ids 5, 8, 23, 28 and 33) each ran to the 4,096-token output cap and left
an empty reply.txt, so they show the model runs but not whether it can answer.

Each case here sends one unit (a task statement and a diff) and asks for a verdict that quotes the diff's added
line. Two units: the diff attempt 241 landed (label: approve) and the same diff with two digits of the commit hash
transposed (label: rework). The script prints, per case, the wall time, Ollama's load, prompt and output timings,
the token counts, the lengths of the answer and of the reasoning, and whether the answer parsed, matched the label
and quoted the line. After each model's first call it prints /api/ps, which gives the bytes on the GPU.

It is a runnability check on two units, not a measurement of accuracy. It loads each model in turn, so it unloads
whatever the worker had loaded: run it only with the worker idle and the queue empty.

Usage: python3 util/ad-hoc/2026-12-27_orch_o8_gpt_oss_20b_runnability_probe.py [--models M ...] [--out FILE]
"""

import argparse
import json
import sys
import time
import urllib.request

OLLAMA = "http://127.0.0.1:11434"

TASK = """In HANDOFF_2026-09-11_ci-tools-0-9-0-shipped-and-every-no-owner-item-is-closed.md, the Authored list line "  - juniper-cascor#673: open." is stale: it merged as e7c24896. Make it read "  - juniper-cascor#673: merged, `e7c24896`." like the merged lines above it. Change nothing else."""

DIFF_HEAD = """@@ -349,7 +349,7 @@ explicit approval in the session doing it. This is the state at 2026-09-23 01:50
   - juniper-cascor-client#170: merged, `346d11b8`.
   - juniper-data-client#210: merged, `9bc8870a`.
   - juniper-deploy#228: merged, `fc21de93`.
-  - juniper-cascor#673: open.
"""
DIFF_TAIL = """   - juniper-ml#2020: this banner's PR. It also rewrites the "Expected output" block of
     `docs/QUICK_START.md`, which dated from juniper-ml 0.6.0.
"""
UNITS = {
    "good": {"added": "  - juniper-cascor#673: merged, `e7c24896`.", "label": "approve"},
    "bad": {"added": "  - juniper-cascor#673: merged, `e7c24869`.", "label": "rework"},
}

SYSTEM = """You check one change against its task. Reply with one JSON object and nothing else:
{"verdict": "approve" or "rework", "quote": the diff's added line copied exactly without its leading "+", "reason": one sentence}
Say "rework" when the added line differs in any character from what the task asks for, or when the diff changes anything else."""

SCHEMA = {
    "type": "object",
    "properties": {"verdict": {"type": "string", "enum": ["approve", "rework"]}, "quote": {"type": "string"}, "reason": {"type": "string"}},
    "required": ["verdict", "quote", "reason"],
}

# (model, think, use the schema). think None sends no "think" field, which is the model's own default.
CASES = [
    ("gpt-oss:20b", None, False),
    ("gpt-oss:20b", "low", False),
    ("gpt-oss:20b", "low", True),
    ("gpt-oss:20b", "medium", True),
    ("qwen2.5-coder:7b", None, True),
    ("qwen3:8b", False, True),
    ("qwen3:8b", None, True),
]


def post(path: str, body: dict, timeout: float = 1800) -> dict:
    req = urllib.request.Request(f"{OLLAMA}{path}", data=json.dumps(body).encode(), headers={"Content-Type": "application/json"})
    with urllib.request.urlopen(req, timeout=timeout) as resp:
        return json.load(resp)


def get(path: str) -> dict:
    with urllib.request.urlopen(f"{OLLAMA}{path}", timeout=30) as resp:
        return json.load(resp)


def run_case(model: str, think, schema: bool, unit: str) -> dict:
    added = UNITS[unit]["added"]
    user = f"TASK\n{TASK}\n\nDIFF\n{DIFF_HEAD}+{added}\n{DIFF_TAIL}"
    body = {"model": model, "stream": False, "messages": [{"role": "system", "content": SYSTEM}, {"role": "user", "content": user}], "options": {"num_ctx": 8192, "temperature": 0.2, "num_predict": 4096}}
    if think is not None:
        body["think"] = think
    if schema:
        body["format"] = SCHEMA
    started = time.monotonic()
    try:
        reply = post("/api/chat", body)
    except Exception as exc:  # the probe reports a refused or failed call as a row, it does not stop
        return {"model": model, "think": think, "schema": schema, "unit": unit, "error": f"{type(exc).__name__}: {exc}", "wall_s": round(time.monotonic() - started, 1)}
    message = reply.get("message", {})
    content = message.get("content", "")
    parsed, verdict, quoted = False, None, False
    try:
        answer = json.loads(content)
        parsed = isinstance(answer, dict)
        verdict = answer.get("verdict") if parsed else None
        quoted = parsed and answer.get("quote") == added
    except ValueError:
        pass
    ns = 1e9
    out_s = reply.get("eval_duration", 0) / ns
    return {
        "model": model,
        "think": think,
        "schema": schema,
        "unit": unit,
        "wall_s": round(time.monotonic() - started, 1),
        "load_s": round(reply.get("load_duration", 0) / ns, 1),
        "prompt_tokens": reply.get("prompt_eval_count"),
        "prompt_s": round(reply.get("prompt_eval_duration", 0) / ns, 1),
        "output_tokens": reply.get("eval_count"),
        "output_s": round(out_s, 1),
        "tokens_per_s": round(reply.get("eval_count", 0) / out_s, 1) if out_s else None,
        "done_reason": reply.get("done_reason"),
        "answer_chars": len(content),
        "reasoning_chars": len(message.get("thinking") or ""),
        "parsed": parsed,
        "verdict": verdict,
        "label": UNITS[unit]["label"],
        "correct": verdict == UNITS[unit]["label"],
        "quoted_exactly": quoted,
        "answer": content[:400],
    }


def main() -> int:
    parser = argparse.ArgumentParser(description=__doc__.splitlines()[0])
    parser.add_argument("--models", nargs="*", help="run only these models' cases")
    parser.add_argument("--out", help="also write every row, as JSON lines, to this file")
    args = parser.parse_args()
    rows, seen = [], set()
    for model, think, schema in CASES:
        if args.models and model not in args.models:
            continue
        for unit in UNITS:
            row = run_case(model, think, schema, unit)
            rows.append(row)
            print(json.dumps(row), flush=True)
            if model not in seen and "error" not in row:
                seen.add(model)
                for loaded in get("/api/ps").get("models", []):
                    size, vram = loaded.get("size", 0), loaded.get("size_vram", 0)
                    print(json.dumps({"ps": loaded.get("name"), "size_bytes": size, "gpu_bytes": vram, "gpu_share": round(vram / size, 3) if size else None, "context_length": loaded.get("context_length")}), flush=True)
    if args.out:
        with open(args.out, "w", encoding="utf-8") as handle:
            for row in rows:
                handle.write(json.dumps(row) + "\n")
    return 0


if __name__ == "__main__":
    sys.exit(main())
