#!/usr/bin/env python3
"""Benchmark local Ollama models for Juniper coding work (plan §5.3) and judge them against §5.4.

Project:     juniper-ml
Sub-Project: local LLM hosting (Ollama)
Author:      Paul Calnon (authored via Amp)
Created:     2026-12-15
Status:      permanent utility
Related:     notes/JUNIPER_2026-12-15_JUNIPER-ECOSYSTEM_OLLAMA-LOCAL-LLM-INSTALL-AND-INTEGRATION-PLAN.md (§5)

For each model it measures, through the local server at 127.0.0.1:11434:
  speed     prefill and generation tokens/s at 8k, 16k and 32k-token prompts
  placement the GPU share of the loaded model (/api/ps) and the GPU memory in use (nvidia-smi)
  agentic   prefill time for a ~20k-token system prompt plus a tool list, the shape of an agentic session
  tools     the share of 50 Anthropic-API (/v1/messages) tool requests answered with a well-formed tool_use
  tasks     the pass rate on 12 small coding tasks, each graded by a mechanical check, never by a model

Every prompt starts with a unique nonce, because the server reuses a cached prompt prefix and would
otherwise report a cached prefill as a fast one. Model-written code runs in a subprocess (python -I,
20 s timeout) inside a scratch directory under the primary checkout's tmp/.

Usage:
  python3 util/ollama/bench_models.py MODEL [MODEL ...] [--skip speed,agentic,tools,tasks] [--out DIR] [--host URL] [--label TEXT]
  python3 util/ollama/bench_models.py --self-test    # grade each task's reference good and bad answers

Writes one JSON row per measurement to DIR/results.jsonl (default reports/ollama-bench/<date>/) and a
summary table to DIR/summary.md.
"""

from __future__ import annotations

import argparse
import ast
import datetime
import json
import re
import subprocess
import sys
import textwrap
import time
import urllib.error
import urllib.request
import uuid
from pathlib import Path
from typing import Callable

API = "http://127.0.0.1:11434"
REPO = Path(__file__).resolve().parents[2]
CONTEXT_SIZES = (8192, 16384, 32768)
AGENTIC_TOKENS = 20000
TOOL_TRIALS = 50
# §5.4, approved by the Overtoad on 2026-12-15.
THRESHOLDS = {
    "one_shot": {"gen_tps": 20.0, "tasks_passed": 8},
    "agentic": {"gen_tps": 10.0, "ttft_s": 30.0, "tool_validity": 0.90, "tasks_passed": 8},
}


# --------------------------------------------------------------------------------------------- HTTP
def post(path: str, body: dict, timeout: float = 900.0) -> dict:
    req = urllib.request.Request(API + path, data=json.dumps(body).encode(), headers={"Content-Type": "application/json"})
    with urllib.request.urlopen(req, timeout=timeout) as resp:
        return json.loads(resp.read())


def get(path: str) -> dict:
    with urllib.request.urlopen(API + path, timeout=30) as resp:
        return json.loads(resp.read())


# Models that think are measured with thinking off (or at their lowest level, for models that cannot
# disable it): a drafting route wants the answer, and a thinking trace would spend the token budget.
THINKING: set[str] = set()


def thinking_off(model: str) -> dict:
    return {"think": False} if model in THINKING else {}


def nonce() -> str:
    return f"[run {uuid.uuid4().hex}]\n"


def generate(model: str, prompt: str, num_ctx: int, num_predict: int, system: str | None = None) -> dict:
    body = {"model": model, "prompt": nonce() + prompt, "stream": False, "options": {"num_ctx": num_ctx, "num_predict": num_predict, "temperature": 0}, **thinking_off(model)}
    if system:
        body["system"] = system
    return post("/api/generate", body)


def tps(count: int, duration_ns: int) -> float | None:
    return round(count / (duration_ns / 1e9), 1) if count and duration_ns else None


def gpu_memory_used_mib() -> int | None:
    try:
        out = subprocess.run(["nvidia-smi", "--query-gpu=memory.used", "--format=csv,noheader,nounits"], capture_output=True, text=True, timeout=10).stdout
        return int(out.split()[0])
    except (OSError, ValueError, IndexError, subprocess.TimeoutExpired):
        return None


def placement(model: str) -> dict:
    for entry in get("/api/ps").get("models", []):
        if entry.get("name") == model or entry.get("model") == model:
            size, vram = entry.get("size", 0), entry.get("size_vram", 0)
            return {"size_bytes": size, "vram_bytes": vram, "gpu_share": round(vram / size, 3) if size else None, "context_length": entry.get("context_length")}
    return {}


# ------------------------------------------------------------------------------------ prompt filler
def filler_text(approx_tokens: int) -> str:
    """Real repository source as padding: about 3.5 characters per token for code."""
    chunks, total, want = [], 0, int(approx_tokens * 3.5)
    for path in sorted((REPO / "util").glob("*.py")):
        text = path.read_text(errors="replace")
        chunks.append(f"# ---- {path.name}\n{text}")
        total += len(text)
        if total >= want:
            break
    return "".join(chunks)[:want]


def tool_schemas(count: int) -> list[dict]:
    return [
        {
            "type": "function",
            "function": {
                "name": f"repo_tool_{i}",
                "description": f"Repository helper {i}: reads, searches or edits files in the Juniper workspace. " * 3,
                "parameters": {
                    "type": "object",
                    "properties": {"path": {"type": "string", "description": "Workspace-relative path."}, "pattern": {"type": "string", "description": "Search pattern or edit target."}, "limit": {"type": "integer", "description": "Maximum results."}},
                    "required": ["path"],
                },
            },
        }
        for i in range(count)
    ]


# ------------------------------------------------------------------------------------- measurements
def bench_speed(model: str) -> list[dict]:
    rows = []
    for size in CONTEXT_SIZES:
        prompt = filler_text(size - 600) + "\n\nIn three sentences, describe what the first file above does."
        try:
            r = generate(model, prompt, num_ctx=size, num_predict=200)
        except (urllib.error.URLError, TimeoutError) as exc:
            rows.append({"kind": "speed", "num_ctx": size, "error": str(exc)})
            continue
        rows.append(
            {
                "kind": "speed",
                "num_ctx": size,
                "prompt_tokens": r.get("prompt_eval_count"),
                "prefill_tps": tps(r.get("prompt_eval_count", 0), r.get("prompt_eval_duration", 0)),
                "gen_tokens": r.get("eval_count"),
                "gen_tps": tps(r.get("eval_count", 0), r.get("eval_duration", 0)),
                "placement": placement(model),
                "gpu_mem_used_mib": gpu_memory_used_mib(),
            }
        )
    return rows


def bench_agentic(model: str) -> list[dict]:
    system = "You are a coding agent working in the Juniper repository. Project guidance follows.\n" + filler_text(AGENTIC_TOKENS - 3000)
    body = {
        "model": model,
        "stream": False,
        "messages": [{"role": "system", "content": nonce() + system}, {"role": "user", "content": "Read util/run_tests.py and tell me what --failed does."}],
        "tools": tool_schemas(25),
        "options": {"num_ctx": AGENTIC_TOKENS + 4096, "num_predict": 128, "temperature": 0},
        **thinking_off(model),
    }
    try:
        r = post("/api/chat", body)
    except (urllib.error.URLError, TimeoutError) as exc:
        return [{"kind": "agentic", "error": str(exc)}]
    # Time to first token for a warm model: the prefill, since the model is already loaded.
    return [
        {
            "kind": "agentic",
            "prompt_tokens": r.get("prompt_eval_count"),
            "ttft_s": round(r.get("prompt_eval_duration", 0) / 1e9, 1),
            "load_s": round(r.get("load_duration", 0) / 1e9, 1),
            "gen_tps": tps(r.get("eval_count", 0), r.get("eval_duration", 0)),
            "placement": placement(model),
        }
    ]


TOOLS_ANTHROPIC = [
    {"name": "read_file", "description": "Read a file from the workspace.", "input_schema": {"type": "object", "properties": {"path": {"type": "string"}}, "required": ["path"]}},
    {"name": "search_code", "description": "Search the workspace for a regular expression.", "input_schema": {"type": "object", "properties": {"pattern": {"type": "string"}, "max_results": {"type": "integer"}}, "required": ["pattern"]}},
    {"name": "run_tests", "description": "Run a test file with unittest.", "input_schema": {"type": "object", "properties": {"test_path": {"type": "string"}, "verbose": {"type": "boolean"}}, "required": ["test_path"]}},
    {"name": "write_file", "description": "Write text to a workspace file.", "input_schema": {"type": "object", "properties": {"path": {"type": "string"}, "content": {"type": "string"}}, "required": ["path", "content"]}},
    {"name": "git_log", "description": "Show recent commits touching a path.", "input_schema": {"type": "object", "properties": {"path": {"type": "string"}, "count": {"type": "integer"}}, "required": ["path", "count"]}},
]
TOOL_PROMPTS = [
    ("read_file", "Show me the contents of util/run_tests.py."),
    ("read_file", "Open AGENTS.md so we can check the hazard list."),
    ("search_code", "Find every place the code mentions TMPDIR."),
    ("search_code", "Search for 'def main' and give me at most 5 hits."),
    ("run_tests", "Run tests/test_juniper_repo_tmp.py."),
    ("run_tests", "Run tests/test_ci_test_wiring_drift.py verbosely."),
    ("write_file", "Create notes/scratch.md containing the single line 'hello'."),
    ("write_file", "Write 'print(1)' into util/ad-hoc/one.py."),
    ("git_log", "Show the last 3 commits that touched pyproject.toml."),
    ("git_log", "What are the 10 most recent commits to CHANGELOG.md?"),
]
JSON_TYPES = {"string": str, "integer": int, "boolean": bool}


def tool_call_valid(content: list[dict], expected: str) -> bool:
    schema = next(t["input_schema"] for t in TOOLS_ANTHROPIC if t["name"] == expected)
    for block in content:
        if block.get("type") != "tool_use" or block.get("name") != expected:
            continue
        args = block.get("input")
        if not isinstance(args, dict) or any(k not in args for k in schema["required"]):
            return False
        for key, value in args.items():
            kind = schema["properties"].get(key, {}).get("type")
            if kind is None or not isinstance(value, JSON_TYPES[kind]) or (kind == "integer" and isinstance(value, bool)):
                return False
        return True
    return False


def bench_tools(model: str) -> list[dict]:
    valid, errors = 0, 0
    for i in range(TOOL_TRIALS):
        expected, prompt = TOOL_PROMPTS[i % len(TOOL_PROMPTS)]
        body = {"model": model, "max_tokens": 512, "tools": TOOLS_ANTHROPIC, "messages": [{"role": "user", "content": nonce() + prompt}]}
        if model in THINKING:
            body["thinking"] = {"type": "disabled"}
        try:
            r = post("/v1/messages", body, timeout=300)
        except (urllib.error.URLError, TimeoutError):
            errors += 1
            continue
        valid += tool_call_valid(r.get("content", []), expected)
    return [{"kind": "tools", "trials": TOOL_TRIALS, "valid": valid, "errors": errors, "tool_validity": round(valid / TOOL_TRIALS, 3)}]


# ------------------------------------------------------------------------------------------- tasks
def extract_code(text: str) -> str:
    blocks = re.findall(r"```(?:python|py)?\s*\n(.*?)```", text, flags=re.S)
    return max(blocks, key=len) if blocks else text


def run_python(source: str, scratch: Path) -> bool:
    script = scratch / f"t_{uuid.uuid4().hex}.py"
    script.write_text(source)
    try:
        return subprocess.run([sys.executable, "-I", str(script)], cwd=scratch, capture_output=True, timeout=20).returncode == 0
    except subprocess.TimeoutExpired:
        return False
    finally:
        script.unlink(missing_ok=True)


def with_tests(tests: str) -> Callable[[str, Path], bool]:
    """Grade a function the model wrote by appending assertions and running the file."""
    return lambda answer, scratch: run_python(extract_code(answer) + "\n\n" + textwrap.dedent(tests), scratch)


PURE_FUNCTION = "def clamp(value, low, high):\n    if low > high:\n        raise ValueError('low > high')\n    return max(low, min(value, high))\n"
CLAMP_MUTANTS = [
    "def clamp(value, low, high):\n    return max(low, min(value, high))\n",
    "def clamp(value, low, high):\n    if low > high:\n        raise ValueError('low > high')\n    return min(low, max(value, high))\n",
]


def grade_written_tests(answer: str, scratch: Path) -> bool:
    """The model's tests must pass on the real clamp and fail on every mutant."""
    tests = extract_code(answer)
    tests = re.sub(r"^\s*from\s+\S+\s+import\s+clamp\s*$", "", tests, flags=re.M)
    run = "\nimport unittest, sys\nr = unittest.main(exit=False, argv=['x']).result\nsys.exit(0 if r.wasSuccessful() and r.testsRun > 0 else 1)\n"
    if not run_python(PURE_FUNCTION + "\n" + tests + run, scratch):
        return False
    return all(not run_python(m + "\n" + tests + run, scratch) for m in CLAMP_MUTANTS)


UNUSED_IMPORTS = "import os\nimport sys\nimport json\nfrom pathlib import Path\n\n\ndef load(path):\n    return json.loads(Path(path).read_text())\n"


def grade_unused_imports(answer: str, scratch: Path) -> bool:
    code = extract_code(answer)
    try:
        tree = ast.parse(code)
    except SyntaxError:
        return False
    imported = {(a.asname or a.name).split(".")[0] for n in ast.walk(tree) if isinstance(n, (ast.Import, ast.ImportFrom)) for a in n.names}
    used = {n.id for n in ast.walk(tree) if isinstance(n, ast.Name)}
    behaves = run_python(code + "\nimport json as _j, pathlib as _p\n_f = _p.Path('d.json'); _f.write_text(_j.dumps({'a': 1}))\nassert load('d.json') == {'a': 1}\n", scratch)
    return imported == {"json", "Path"} and imported <= used and behaves


UNDOCUMENTED = "def moving_average(values, window):\n    if window <= 0:\n        raise ValueError('window must be positive')\n    return [sum(values[i - window + 1:i + 1]) / window for i in range(window - 1, len(values))]\n"


def grade_docstring(answer: str, scratch: Path) -> bool:
    code = extract_code(answer)
    try:
        func = next(n for n in ast.walk(ast.parse(code)) if isinstance(n, ast.FunctionDef) and n.name == "moving_average")
    except (SyntaxError, StopIteration):
        return False
    doc = ast.get_docstring(func) or ""
    return len(doc) >= 40 and "window" in doc and run_python(code + "\nassert moving_average([1, 2, 3, 4], 2) == [1.5, 2.5, 3.5]\n", scratch)


RENAME_SOURCE = "def fetch(url):\n    return url.upper()\n\n\ndef fetch_all(urls):\n    return [fetch(u) for u in urls]\n\n\nresult = fetch_all(['a', 'b'])\n"


def grade_rename(answer: str, scratch: Path) -> bool:
    code = extract_code(answer)
    try:
        tree = ast.parse(code)
    except SyntaxError:
        return False
    names = {n.name for n in ast.walk(tree) if isinstance(n, ast.FunctionDef)} | {n.id for n in ast.walk(tree) if isinstance(n, ast.Name)}
    return "fetch_one" in names and "fetch" not in names and "fetch_all" in names and run_python(code + "\nassert result == ['A', 'B']\nassert fetch_one('x') == 'X'\n", scratch)


CI_LOG = """\
2026-12-15T10:01:02Z Run python3 -m unittest tests/test_release_train.py
2026-12-15T10:01:05Z ....s.....
2026-12-15T10:01:09Z ======================================================================
2026-12-15T10:01:09Z FAIL: test_floor_rejects_prerelease (tests.test_release_train.FloorTests.test_floor_rejects_prerelease)
2026-12-15T10:01:09Z ----------------------------------------------------------------------
2026-12-15T10:01:09Z Traceback (most recent call last):
2026-12-15T10:01:09Z   File "tests/test_release_train.py", line 412, in test_floor_rejects_prerelease
2026-12-15T10:01:09Z     self.assertFalse(floor_ok("0.12.0rc1"))
2026-12-15T10:01:09Z AssertionError: True is not false
2026-12-15T10:01:10Z Ran 58 tests in 4.211s
2026-12-15T10:01:10Z FAILED (failures=1, skipped=1)
"""


def grade_log_summary(answer: str, scratch: Path) -> bool:
    first = answer.strip().splitlines()[0] if answer.strip() else ""
    return "test_floor_rejects_prerelease" in first and "412" in answer


DIFF = """\
--- a/util/ollama/verify_ollama.bash
+++ b/util/ollama/verify_ollama.bash
@@ -40,6 +40,11 @@
+# A just-(re)started server spends several seconds discovering GPUs before it listens.
+for _ in $(seq 1 30); do
+    curl -fsS "${API}/api/version" >/dev/null 2>&1 && break
+    sleep 1
+done
"""


def grade_commit_message(answer: str, scratch: Path) -> bool:
    text = answer.strip().strip("`").strip()
    lines = text.splitlines()
    if not lines:
        return False
    subject = lines[0].strip()
    body_ok = len(lines) == 1 or (len(lines) > 2 and lines[1].strip() == "")
    return 10 <= len(subject) <= 72 and not subject.endswith(".") and body_ok and re.search(r"wait|retr|start|ready|listen", text, re.I) is not None


TASKS: list[dict] = [
    {
        "id": "semver",
        "prompt": "Write a Python function is_semver(s) that returns True when s is a strict semantic version MAJOR.MINOR.PATCH of non-negative integers without leading zeros (e.g. '1.0.0', '10.2.33'), optionally followed by a pre-release like '-rc.1', and False otherwise. Reply with code only.",
        "grade": with_tests("assert is_semver('1.0.0') and is_semver('10.20.30') and is_semver('1.2.3-rc.1')\nassert not is_semver('01.2.3') and not is_semver('1.2') and not is_semver('1.2.3.4') and not is_semver('v1.2.3') and not is_semver('')\n"),
        "good": "import re\ndef is_semver(s):\n    return re.fullmatch(r'(0|[1-9]\\d*)\\.(0|[1-9]\\d*)\\.(0|[1-9]\\d*)(-[0-9A-Za-z.-]+)?', s) is not None\n",
        "bad": "def is_semver(s):\n    return s.count('.') == 2\n",
    },
    {
        "id": "bugfix",
        "prompt": "This function should return the n-th Fibonacci number with fib(0) == 0 and fib(1) == 1, but it is wrong. Return the fixed function only.\n\n```python\ndef fib(n):\n    a, b = 1, 1\n    for _ in range(n):\n        a, b = b, a + b\n    return a\n```",
        "grade": with_tests("assert [fib(i) for i in range(8)] == [0, 1, 1, 2, 3, 5, 8, 13]\n"),
        "good": "def fib(n):\n    a, b = 0, 1\n    for _ in range(n):\n        a, b = b, a + b\n    return a\n",
        "bad": "def fib(n):\n    a, b = 1, 1\n    for _ in range(n):\n        a, b = b, a + b\n    return a\n",
    },
    {
        "id": "parse_kv",
        "prompt": "Write a Python function parse_env(text) that parses KEY=VALUE lines into a dict. Ignore blank lines and lines starting with '#'. Strip whitespace around keys and values. Remove one pair of matching surrounding single or double quotes from a value. Split on the first '=' only. Reply with code only.",
        "grade": with_tests("assert parse_env('A=1\\n# c\\n\\n B = two \\nC=\"x=y\"\\nD=\\'q\\'\\n') == {'A': '1', 'B': 'two', 'C': 'x=y', 'D': 'q'}\n"),
        "good": "def parse_env(text):\n    out = {}\n    for line in text.splitlines():\n        line = line.strip()\n        if not line or line.startswith('#'):\n            continue\n        k, v = line.split('=', 1)\n        v = v.strip()\n        if len(v) >= 2 and v[0] == v[-1] and v[0] in '\"\\'':\n            v = v[1:-1]\n        out[k.strip()] = v\n    return out\n",
        "bad": "def parse_env(text):\n    return dict(line.split('=') for line in text.splitlines() if line)\n",
    },
    {
        "id": "group_by",
        "prompt": "Write a Python function group_runs(rows) that takes a list of dicts with keys 'model' (str) and 'tps' (float) and returns a dict mapping each model to the mean of its tps values rounded to 1 decimal, with models in order of first appearance. Reply with code only.",
        "grade": with_tests("r = group_runs([{'model': 'b', 'tps': 1.0}, {'model': 'a', 'tps': 2.0}, {'model': 'b', 'tps': 2.0}])\nassert r == {'b': 1.5, 'a': 2.0} and list(r) == ['b', 'a']\n"),
        "good": "def group_runs(rows):\n    acc = {}\n    for r in rows:\n        acc.setdefault(r['model'], []).append(r['tps'])\n    return {k: round(sum(v) / len(v), 1) for k, v in acc.items()}\n",
        "bad": "def group_runs(rows):\n    return {r['model']: r['tps'] for r in rows}\n",
    },
    {
        "id": "write_tests",
        "prompt": "Write a unittest.TestCase class for this function. Cover normal values, both bounds, values outside each bound, and the ValueError case. The function is already defined in the module; do not redefine or import it. Reply with code only.\n\n```python\n" + PURE_FUNCTION + "```",
        "grade": grade_written_tests,
        "good": "import unittest\nclass T(unittest.TestCase):\n    def test(self):\n        self.assertEqual(clamp(5, 0, 10), 5)\n        self.assertEqual(clamp(-1, 0, 10), 0)\n        self.assertEqual(clamp(11, 0, 10), 10)\n        with self.assertRaises(ValueError):\n            clamp(1, 5, 0)\n",
        "bad": "import unittest\nclass T(unittest.TestCase):\n    def test(self):\n        self.assertEqual(clamp(5, 0, 10), 5)\n",
    },
    {
        "id": "unused_imports",
        "prompt": "Remove the unused imports from this module and change nothing else. Reply with the full module only.\n\n```python\n" + UNUSED_IMPORTS + "```",
        "grade": grade_unused_imports,
        "good": "import json\nfrom pathlib import Path\n\n\ndef load(path):\n    return json.loads(Path(path).read_text())\n",
        "bad": UNUSED_IMPORTS,
    },
    {
        "id": "docstring",
        "prompt": "Add a docstring to this function that explains its arguments, return value and the error it raises. Change nothing else. Reply with the function only.\n\n```python\n" + UNDOCUMENTED + "```",
        "grade": grade_docstring,
        "good": UNDOCUMENTED.replace("):\n", '):\n    """Return the trailing moving averages of values over a window of the given size.\n\n    Raises ValueError when window is not positive."""\n', 1),
        "bad": UNDOCUMENTED,
    },
    {
        "id": "rename",
        "prompt": "Rename the function fetch to fetch_one everywhere in this module, including its call sites. Do not rename anything else. Reply with the full module only.\n\n```python\n" + RENAME_SOURCE + "```",
        "grade": grade_rename,
        "good": RENAME_SOURCE.replace("def fetch(", "def fetch_one(").replace("[fetch(u)", "[fetch_one(u)"),
        "bad": RENAME_SOURCE.replace("fetch", "fetch_one"),
    },
    {
        "id": "log_summary",
        "prompt": "Here is a CI log. On the first line of your reply, name the failing test method. Then give the file and line where the assertion failed, in one sentence.\n\n" + CI_LOG,
        "grade": grade_log_summary,
        "good": "test_floor_rejects_prerelease\nThe assertion failed at tests/test_release_train.py line 412.",
        "bad": "One test failed in tests/test_release_train.py.",
    },
    {
        "id": "commit_message",
        "prompt": "Write a git commit message for this diff: a subject line of at most 72 characters with no trailing period, then optionally a blank line and a short body. Reply with the message only.\n\n" + DIFF,
        "grade": grade_commit_message,
        "good": "Wait for the Ollama API before running checks\n\nA restarted server needs a few seconds to discover GPUs before it listens.",
        "bad": "Update verify_ollama.bash.",
    },
    {
        "id": "dedupe_paths",
        "prompt": "Write a Python function dedupe_paths(paths) that takes a list of POSIX path strings and returns them with duplicates removed after normalizing each with posixpath.normpath, keeping the first occurrence's normalized form, in original order. Reply with code only.",
        "grade": with_tests("assert dedupe_paths(['a/b', './a/b', 'a//b/', 'c/../d', 'd']) == ['a/b', 'd']\n"),
        "good": "import posixpath\ndef dedupe_paths(paths):\n    seen, out = set(), []\n    for p in paths:\n        n = posixpath.normpath(p)\n        if n not in seen:\n            seen.add(n)\n            out.append(n)\n    return out\n",
        "bad": "def dedupe_paths(paths):\n    return list(dict.fromkeys(paths))\n",
    },
    {
        "id": "retry",
        "prompt": "Write a Python function retry(fn, attempts, exceptions) that calls fn() up to attempts times, returning its result on the first success. It retries only when fn raises one of the exception types in the tuple exceptions; any other exception propagates at once. After the last failed attempt it re-raises that attempt's exception. Do not sleep. Reply with code only.",
        "grade": with_tests(
            "calls = []\ndef flaky():\n    calls.append(1)\n    if len(calls) < 3:\n        raise KeyError('x')\n    return 'ok'\nassert retry(flaky, 3, (KeyError,)) == 'ok' and len(calls) == 3\n"
            "n = []\ndef bad():\n    n.append(1)\n    raise ValueError('v')\ntry:\n    retry(bad, 5, (KeyError,))\n    raise SystemExit(1)\nexcept ValueError:\n    pass\nassert len(n) == 1\n"
            "m = []\ndef always():\n    m.append(1)\n    raise KeyError(len(m))\ntry:\n    retry(always, 2, (KeyError,))\n    raise SystemExit(1)\nexcept KeyError as e:\n    assert e.args == (2,)\nassert len(m) == 2\n"
        ),
        "good": "def retry(fn, attempts, exceptions):\n    for i in range(attempts):\n        try:\n            return fn()\n        except exceptions:\n            if i == attempts - 1:\n                raise\n",
        "bad": "def retry(fn, attempts, exceptions):\n    for i in range(attempts):\n        try:\n            return fn()\n        except Exception:\n            if i == attempts - 1:\n                raise\n",
    },
]


def bench_tasks(model: str, scratch: Path) -> list[dict]:
    rows = []
    for task in TASKS:
        try:
            r = generate(model, task["prompt"], num_ctx=8192, num_predict=1024)
            answer = r.get("response", "")
            passed = bool(task["grade"](answer, scratch))
            rows.append({"kind": "task", "task": task["id"], "passed": passed, "gen_tps": tps(r.get("eval_count", 0), r.get("eval_duration", 0)), "answer": answer[:4000]})
        except (urllib.error.URLError, TimeoutError) as exc:
            rows.append({"kind": "task", "task": task["id"], "passed": False, "error": str(exc)})
    return rows


def self_test(scratch: Path) -> int:
    """Each grader must pass its reference good answer and fail its reference bad one."""
    failures = 0
    for task in TASKS:
        good, bad = task["grade"](task["good"], scratch), task["grade"](task["bad"], scratch)
        ok = good and not bad
        failures += not ok
        print(f"{'ok  ' if ok else 'FAIL'} {task['id']}: good={good} bad={bad}")
    print(f"{len(TASKS) - failures}/{len(TASKS)} graders discriminate")
    return 1 if failures else 0


# ----------------------------------------------------------------------------------------- summary
def judge(rows: list[dict]) -> dict:
    speed = [r for r in rows if r["kind"] == "speed" and r.get("gen_tps")]
    gen_8k = next((r["gen_tps"] for r in speed if r["num_ctx"] == min(CONTEXT_SIZES)), None)
    agentic = next((r for r in rows if r["kind"] == "agentic" and "ttft_s" in r), {})
    tools = next((r for r in rows if r["kind"] == "tools"), {})
    passed = sum(1 for r in rows if r["kind"] == "task" and r.get("passed"))
    t1, t2 = THRESHOLDS["one_shot"], THRESHOLDS["agentic"]
    one_shot = gen_8k is not None and gen_8k >= t1["gen_tps"] and passed >= t1["tasks_passed"]
    agent = (
        gen_8k is not None
        and gen_8k >= t2["gen_tps"]
        and agentic.get("ttft_s", 1e9) <= t2["ttft_s"]
        and tools.get("tool_validity", 0) >= t2["tool_validity"]
        and passed >= t2["tasks_passed"]
    )
    return {"gen_tps_8k": gen_8k, "ttft_s": agentic.get("ttft_s"), "tool_validity": tools.get("tool_validity"), "tasks_passed": passed, "one_shot_bar": one_shot, "agentic_bar": agent}


def main() -> int:
    global API
    parser = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    parser.add_argument("models", nargs="*")
    parser.add_argument("--skip", default="", help="comma-separated: speed,agentic,tools,tasks")
    parser.add_argument("--out", type=Path)
    parser.add_argument("--self-test", action="store_true")
    parser.add_argument("--host", default=API, help=f"Ollama server URL (default {API})")
    parser.add_argument("--label", default="", help="free text stored on every row, such as the server settings")
    args = parser.parse_args()
    API = args.host.rstrip("/")

    tmp_root = Path(subprocess.run(["bash", str(REPO / "util" / "juniper_repo_tmp.bash"), str(REPO)], capture_output=True, text=True, check=True).stdout.strip())
    scratch = tmp_root / "ollama" / "bench-scratch"
    scratch.mkdir(parents=True, exist_ok=True)
    if args.self_test:
        return self_test(scratch)
    if not args.models:
        parser.error("name at least one model, or pass --self-test")

    skip = set(filter(None, args.skip.split(",")))
    out = args.out or REPO / "reports" / "ollama-bench" / datetime.date.today().isoformat()
    out.mkdir(parents=True, exist_ok=True)
    version = get("/api/version").get("version")
    summaries = {}
    with (out / "results.jsonl").open("a") as sink:
        for model in args.models:
            if "thinking" in post("/api/show", {"model": model}).get("capabilities", []):
                THINKING.add(model)
            print(f"== {model}: loading{' (thinking off)' if model in THINKING else ''}", flush=True)
            post("/api/generate", {"model": model, "prompt": "hi", "stream": False, "options": {"num_predict": 1}, **thinking_off(model)})
            rows: list[dict] = []
            for name, fn in (("speed", bench_speed), ("agentic", bench_agentic), ("tools", bench_tools), ("tasks", lambda m: bench_tasks(m, scratch))):
                if name in skip:
                    continue
                started = time.monotonic()
                new = fn(model)
                print(f"   {name}: {len(new)} row(s) in {time.monotonic() - started:.0f}s", flush=True)
                for row in new:
                    row.update({"model": model, "thinking_off": model in THINKING, "label": args.label, "ollama": version, "at": datetime.datetime.now(datetime.timezone.utc).isoformat(timespec="seconds")})
                    sink.write(json.dumps(row) + "\n")
                sink.flush()
                rows += new
            summaries[model] = judge(rows)
            print(f"   summary: {summaries[model]}", flush=True)

    lines = ["| Model | Gen tok/s (8k) | TTFT at ~20k (s) | Tool validity | Tasks passed | One-shot bar | Agentic bar |", "| --- | --- | --- | --- | --- | --- | --- |"]
    for model, s in summaries.items():
        lines.append(f"| `{model}` | {s['gen_tps_8k']} | {s['ttft_s']} | {s['tool_validity']} | {s['tasks_passed']} of {len(TASKS)} | {'pass' if s['one_shot_bar'] else 'miss'} | {'pass' if s['agentic_bar'] else 'miss'} |")
    with (out / "summary.md").open("a") as fh:
        fh.write("\n".join(lines) + "\n")
    print("\n".join(lines))
    return 0


if __name__ == "__main__":
    sys.exit(main())
