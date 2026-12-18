#!/usr/bin/env python3
"""Tests for util/local_llm/: the triage rules and the MCP server's protocol and refusals.

Project:     juniper-ml
Sub-Project: local LLM routing
Author:      Paul Calnon (authored via Amp)
Created:     2026-12-16
Related:     notes/JUNIPER_2026-12-15_JUNIPER-ECOSYSTEM_OLLAMA-LOCAL-LLM-INSTALL-AND-INTEGRATION-PLAN.md (§6)

Triage decides what a weaker local model may touch, so each hazard rule is pinned from both sides: a
task that names the hazard goes to the cloud, and a near-miss wording that does not name it stays local.
The server tests run the real script over stdio and return before any request reaches Ollama (the server
points at a closed port). The draft-guard tests call tool_draft with the model and the VRAM reading
replaced, so they need no model and no GPU either.
"""

import json
import os
import socket
import subprocess
import sys
import tempfile
import unittest
from pathlib import Path
from unittest.mock import patch

REPO = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(REPO / "util" / "local_llm"))
import mcp_server  # noqa: E402
from triage import triage  # noqa: E402

from tests.redacted_env import RedactedEnv  # noqa: E402

SERVER = REPO / "util" / "local_llm" / "mcp_server.py"


class TriageTests(unittest.TestCase):
    def tier(self, description, **kwargs):
        return triage(description, **kwargs)["tier"]

    def test_one_shot_drafts_stay_local(self):
        self.assertEqual(self.tier("Add a docstring to parse_env", one_shot=True), "L0")
        self.assertEqual(self.tier("Summarize this CI log", one_shot=True), "L0")

    def test_hazard_wording_goes_to_cloud_and_near_misses_do_not(self):
        pairs = [
            ("Add a docstring to the commit signing helper", "Add a docstring to the design helper"),
            ("Draft the release notes for 0.12.0", "Draft a summary of the relevant notes"),
            ("Write a commit message, then git push it", "Write a commit message for this pushd fix"),
            ("Explain how SOPS decrypts the env file", "Explain how the parser decodes the file"),
            ("Summarize why the api key check fails", "Summarize the tokens/s numbers in this log"),
            ("Explain the orphan reaper's predicate", "Explain the repair loop's predicate"),
            ("Summarize what max_epochs changes", "Summarize what max_retries changes"),
            ("Explain the required status checks on main", "Explain the status checks in this test"),
        ]
        for hazard, near_miss in pairs:
            with self.subTest(hazard=hazard):
                result = triage(hazard, one_shot=True)
                self.assertEqual(result["tier"], "L2")
                self.assertTrue(any(r.startswith("hard exclusion") for r in result["reasons"]))
            with self.subTest(near_miss=near_miss):
                self.assertEqual(self.tier(near_miss, one_shot=True), "L0")

    def test_hazard_paths_go_to_cloud_even_with_a_dot_slash_prefix(self):
        for path in (".github/workflows/ci.yml", "./.github/workflows/ci.yml", ".env.secrets", "pyproject.toml", "juniper-doc-tools/pyproject.toml", "util/release_train/detect.py"):
            with self.subTest(path=path):
                self.assertEqual(self.tier("Add a docstring", files=[path], one_shot=True), "L2")
        self.assertEqual(self.tier("Add a docstring", files=["util/run_tests.py"], one_shot=True), "L0")

    def test_scope_limits(self):
        self.assertEqual(self.tier("Add a docstring", repos=["juniper-ml", "juniper-data"], one_shot=True), "L2")
        self.assertEqual(self.tier("Add a docstring", repos=["juniper-ml", "juniper-ml"], one_shot=True), "L0")
        self.assertEqual(self.tier("Add a docstring", files=["a.py", "b.py"], one_shot=True), "L2")
        self.assertEqual(self.tier("Fix the off-by-one in the parser", files=["a.py", "b.py", "c.py"], mechanical_check=True), "L1")
        self.assertEqual(self.tier("Fix the off-by-one in the parser", files=["a.py", "b.py", "c.py", "d.py"], mechanical_check=True), "L2")
        self.assertEqual(self.tier("Fix the off-by-one in the parser", files=["a.py"]), "L2")

    def test_unknown_means_cloud(self):
        self.assertEqual(self.tier("", one_shot=True), "L2")
        self.assertEqual(self.tier("Redesign the scheduler", one_shot=True), "L2")

    def test_a_draft_topic_without_the_one_shot_flag_stays_cloud(self):
        self.assertEqual(self.tier("Add a docstring to parse_env"), "L2")
        self.assertEqual(self.tier("Add a docstring to parse_env", one_shot=True), "L0")

    def test_a_mechanical_check_with_no_files_stays_cloud(self):
        self.assertEqual(self.tier("Fix the off-by-one in the parser", mechanical_check=True), "L2")
        self.assertEqual(self.tier("Fix the off-by-one in the parser", files=["a.py"], mechanical_check=True), "L1")

    def test_a_mechanical_check_does_not_override_a_hard_exclusion(self):
        self.assertEqual(self.tier("Fix the off-by-one in max_epochs", files=["a.py"], mechanical_check=True), "L2")

    def test_output_epochs_is_an_exclusion(self):
        self.assertEqual(self.tier("Summarize output_epochs", one_shot=True), "L2")
        self.assertEqual(self.tier("Summarize the output format", one_shot=True), "L0")

    def test_kill_workers_is_an_exclusion(self):
        self.assertEqual(self.tier("Explain KILL_WORKERS", one_shot=True), "L2")
        self.assertEqual(self.tier("Explain the killer_feature flag", one_shot=True), "L0")

    def test_ci_skip_is_an_exclusion(self):
        self.assertEqual(self.tier("Explain the CI-SKIP marker", one_shot=True), "L2")
        self.assertEqual(self.tier("Summarize the skip list", one_shot=True), "L0")

    def test_skip_ci_is_an_exclusion(self):
        self.assertEqual(self.tier("Explain how to skip CI here", one_shot=True), "L2")
        self.assertEqual(self.tier("Summarize the skip list", one_shot=True), "L0")

    def test_a_force_push_is_an_exclusion(self):
        self.assertEqual(self.tier("Write a commit message for this force push fix", one_shot=True), "L2")
        self.assertEqual(self.tier("Write a commit message for the force of habit", one_shot=True), "L0")

    def test_reset_hard_is_an_exclusion(self):
        self.assertEqual(self.tier("Explain the reset --hard recovery", one_shot=True), "L2")
        self.assertEqual(self.tier("Explain the reset helper", one_shot=True), "L0")

    def test_a_repeated_dot_slash_prefix_does_not_hide_a_hazard_path(self):
        self.assertEqual(self.tier("Add a docstring", files=["././.github/workflows/ci.yml"], one_shot=True), "L2")
        self.assertEqual(self.tier("Add a docstring", files=["././util/run_tests.py"], one_shot=True), "L0")


def closed_port() -> int:
    with socket.socket() as sock:
        sock.bind(("127.0.0.1", 0))
        return sock.getsockname()[1]


class McpServerTests(unittest.TestCase):
    def setUp(self):
        self.log_dir = tempfile.TemporaryDirectory()
        self.addCleanup(self.log_dir.cleanup)
        self.log = Path(self.log_dir.name) / "calls.jsonl"

    def converse(self, *messages):
        env = RedactedEnv(os.environ, OLLAMA_HOST=f"http://127.0.0.1:{closed_port()}", JUNIPER_LOCAL_LLM_MODEL="test-model", JUNIPER_LOCAL_LLM_LOG=str(self.log))
        stdin = "".join(json.dumps(m) + "\n" for m in messages)
        out = subprocess.run([sys.executable, str(SERVER)], input=stdin, capture_output=True, text=True, timeout=60, env=env, check=True).stdout
        return {r["id"]: r for r in map(json.loads, out.splitlines())}

    def call(self, name, arguments, msg_id=3):
        return self.converse({"jsonrpc": "2.0", "id": msg_id, "method": "tools/call", "params": {"name": name, "arguments": arguments}})[msg_id]["result"]

    def raw(self, stdin, log=None):
        env = RedactedEnv(os.environ, OLLAMA_HOST=f"http://127.0.0.1:{closed_port()}", JUNIPER_LOCAL_LLM_MODEL="test-model", JUNIPER_LOCAL_LLM_LOG=str(log or self.log))
        proc = subprocess.run([sys.executable, str(SERVER)], input=stdin, capture_output=True, text=True, timeout=60, env=env, check=True)
        return proc.stdout, proc.stderr

    def test_handshake_lists_the_three_tools(self):
        replies = self.converse(
            {"jsonrpc": "2.0", "id": 1, "method": "initialize", "params": {"protocolVersion": "2025-03-26", "capabilities": {}, "clientInfo": {"name": "t", "version": "0"}}},
            {"jsonrpc": "2.0", "method": "notifications/initialized"},
            {"jsonrpc": "2.0", "id": 2, "method": "tools/list"},
            {"jsonrpc": "2.0", "id": 4, "method": "no/such/method"},
        )
        self.assertEqual(sorted(replies), [1, 2, 4])  # the notification gets no reply
        self.assertEqual(replies[1]["result"]["protocolVersion"], "2025-03-26")
        self.assertEqual({t["name"] for t in replies[2]["result"]["tools"]}, {"local_llm_draft", "local_llm_triage", "local_llm_status"})
        self.assertEqual(replies[4]["error"]["code"], -32601)

    def test_draft_refuses_a_hazard_before_contacting_the_model(self):
        result = self.call("local_llm_draft", {"task": "docstring", "instructions": "Document the GPG signing helper"})
        self.assertTrue(result["isError"])
        self.assertIn("commit signing", result["content"][0]["text"])
        self.assertNotIn("unavailable", result["content"][0]["text"])
        self.assertIn("hard exclusion: commit signing", self.log.read_text())

    def test_draft_falls_back_to_the_cloud_when_ollama_is_unreachable(self):
        result = self.call("local_llm_draft", {"task": "docstring", "instructions": "Document parse_env", "input": "def parse_env(t): ..."})
        self.assertTrue(result["isError"])
        self.assertIn("Do this job with the cloud model", result["content"][0]["text"])

    def test_triage_tool_returns_the_tier(self):
        result = self.call("local_llm_triage", {"description": "Fix the CI workflow cache key", "files": [".github/workflows/ci.yml"]})
        self.assertFalse(result["isError"])
        self.assertEqual(json.loads(result["content"][0]["text"])["tier"], "L2")

    def test_draft_refuses_a_secret_path_before_contacting_the_model(self):
        result = self.call("local_llm_draft", {"task": "docstring", "instructions": "Document parse_env", "files": [".env.secrets"]})
        self.assertTrue(result["isError"])
        self.assertIn(".env.secrets", result["content"][0]["text"])
        self.assertNotIn("unavailable", result["content"][0]["text"])

    def test_an_unknown_task_is_refused_before_the_model(self):
        result = self.call("local_llm_draft", {"task": "shell", "instructions": "Document parse_env"})
        self.assertTrue(result["isError"])
        self.assertIn("Unknown task", result["content"][0]["text"])
        self.assertNotIn("unavailable", result["content"][0]["text"])

    def test_the_triage_tool_does_not_assume_one_shot(self):
        plain = self.call("local_llm_triage", {"description": "Add a docstring to parse_env"})
        self.assertEqual(json.loads(plain["content"][0]["text"])["tier"], "L2")
        shot = self.call("local_llm_triage", {"description": "Add a docstring to parse_env", "one_shot": True})
        self.assertEqual(json.loads(shot["content"][0]["text"])["tier"], "L0")

    def test_the_triage_tool_honors_a_mechanical_check(self):
        checked = self.call("local_llm_triage", {"description": "Fix the off-by-one in the parser", "files": ["a.py"], "mechanical_check": True})
        self.assertEqual(json.loads(checked["content"][0]["text"])["tier"], "L1")

    def test_status_says_when_ollama_is_unreachable(self):
        result = self.call("local_llm_status", {})
        self.assertTrue(result["isError"])
        self.assertIn("not reachable", result["content"][0]["text"])

    def test_an_unknown_protocol_version_falls_back(self):
        replies = self.converse({"jsonrpc": "2.0", "id": 1, "method": "initialize", "params": {"protocolVersion": "1999-01-01"}})
        self.assertEqual(replies[1]["result"]["protocolVersion"], "2025-06-18")

    def test_ping_gets_an_empty_result(self):
        replies = self.converse({"jsonrpc": "2.0", "id": 2, "method": "ping"})
        self.assertEqual(replies[2]["result"], {})

    def test_an_unknown_tool_is_rejected(self):
        replies = self.converse({"jsonrpc": "2.0", "id": 3, "method": "tools/call", "params": {"name": "local_llm_shell", "arguments": {}}})
        self.assertEqual(replies[3]["error"]["code"], -32602)

    def test_a_bad_line_is_a_parse_error_and_the_next_call_still_runs(self):
        stdout, _stderr = self.raw("\n{not json}\n" + json.dumps({"jsonrpc": "2.0", "id": 7, "method": "ping"}) + "\n")
        rows = [json.loads(line) for line in stdout.splitlines()]
        self.assertEqual(rows[0]["error"]["code"], -32700)
        self.assertIsNone(rows[0]["id"])
        self.assertEqual((rows[1]["id"], rows[1]["result"]), (7, {}))

    def test_a_log_that_cannot_be_written_still_returns_the_refusal(self):
        blocker = Path(self.log_dir.name) / "blocked"
        blocker.write_text("x")
        message = {"jsonrpc": "2.0", "id": 1, "method": "tools/call", "params": {"name": "local_llm_draft", "arguments": {"task": "docstring", "instructions": "Document the GPG signing helper"}}}
        stdout, stderr = self.raw(json.dumps(message) + "\n", log=blocker / "calls.jsonl")
        result = json.loads(stdout)["result"]
        self.assertTrue(result["isError"])
        self.assertIn("Refused", result["content"][0]["text"])
        self.assertIn("cannot write", stderr)


REPLY = {"message": {"content": "draft"}, "eval_count": 1, "prompt_eval_count": 1}


class DraftGuardTests(unittest.TestCase):
    def setUp(self):
        self.log_dir = tempfile.TemporaryDirectory()
        self.addCleanup(self.log_dir.cleanup)
        env = patch.dict(os.environ, {"JUNIPER_LOCAL_LLM_LOG": str(Path(self.log_dir.name) / "calls.jsonl")})
        env.start()
        self.addCleanup(env.stop)

    def draft(self, **kwargs):
        args = {"task": "docstring", "instructions": "Document parse_env"}
        args.update(kwargs)
        return mcp_server.tool_draft(args)

    def test_a_gpu_below_5500_mib_is_refused_before_the_model_loads(self):
        with patch.object(mcp_server, "model_loaded", return_value=False), patch.object(mcp_server, "free_vram_mib", return_value=5499), patch.object(mcp_server, "ollama") as ollama:
            text, is_error = self.draft()
        self.assertTrue(is_error)
        self.assertIn("5499 MiB", text)
        self.assertIn("not loaded", text)
        ollama.assert_not_called()

    def test_exactly_5500_mib_free_still_calls_the_model(self):
        with patch.object(mcp_server, "model_loaded", return_value=False), patch.object(mcp_server, "free_vram_mib", return_value=5500), patch.object(mcp_server, "ollama", return_value=REPLY) as ollama:
            text, is_error = self.draft()
        self.assertFalse(is_error)
        self.assertIn("Unreviewed draft", text)
        self.assertEqual(ollama.call_args.args[0], "/api/chat")

    def test_an_unreadable_vram_reading_still_calls_the_model(self):
        with patch.object(mcp_server, "model_loaded", return_value=False), patch.object(mcp_server, "free_vram_mib", return_value=None), patch.object(mcp_server, "ollama", return_value=REPLY) as ollama:
            _text, is_error = self.draft()
        self.assertFalse(is_error)
        ollama.assert_called_once()

    def test_a_loaded_model_is_called_even_when_free_vram_is_low(self):
        with patch.object(mcp_server, "model_loaded", return_value=True), patch.object(mcp_server, "free_vram_mib", return_value=100), patch.object(mcp_server, "ollama", return_value=REPLY) as ollama:
            _text, is_error = self.draft()
        self.assertFalse(is_error)
        self.assertEqual(ollama.call_args.args[0], "/api/chat")

    def test_a_short_prompt_uses_the_context_floor(self):
        self.assertEqual(self.contexts(), [4096])

    def test_a_middle_prompt_uses_the_scaled_context(self):
        self.assertEqual(self.contexts("x" * 9000), [5057])

    def test_a_long_prompt_stays_at_the_context_cap(self):
        self.assertEqual(self.contexts("x" * 50000), [16384])

    def contexts(self, source=""):
        seen = []

        def fake(path, body, timeout=600.0):
            seen.append(body["options"]["num_ctx"])
            return REPLY

        with patch.object(mcp_server, "model_loaded", return_value=True), patch.object(mcp_server, "ollama", side_effect=fake):
            self.draft(input=source)
        return seen


if __name__ == "__main__":
    unittest.main()
