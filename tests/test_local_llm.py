#!/usr/bin/env python3
"""Tests for util/local_llm/: the triage rules and the MCP server's protocol and refusals.

Project:     juniper-ml
Sub-Project: local LLM routing
Author:      Paul Calnon (authored via Amp)
Created:     2026-12-16
Related:     notes/JUNIPER_2026-12-15_JUNIPER-ECOSYSTEM_OLLAMA-LOCAL-LLM-INSTALL-AND-INTEGRATION-PLAN.md (§6)

Triage decides what a weaker local model may touch, so each hazard rule is pinned from both sides: a
task that names the hazard goes to the cloud, and a near-miss wording that does not name it stays local.
The server tests run the real script over stdio. Every path they take returns before any request
reaches Ollama (the server points at a closed port), so they need no model and no GPU.
"""

import json
import os
import socket
import subprocess
import sys
import tempfile
import unittest
from pathlib import Path

REPO = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(REPO / "util" / "local_llm"))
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


if __name__ == "__main__":
    unittest.main()
