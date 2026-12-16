#!/usr/bin/env python3
"""Tests for util/ollama/check_host_record.py against the committed conf/hosts/yamaguchi/ollama.yaml.

Project:     juniper-ml
Sub-Project: local LLM hosting (Ollama)
Author:      Paul Calnon (authored via Amp)
Created:     2026-12-16
Related:     notes/JUNIPER_2026-12-15_JUNIPER-ECOSYSTEM_OLLAMA-LOCAL-LLM-INSTALL-AND-INTEGRATION-PLAN.md (§3.4)

Facts that match the record pass every condition. Each test then changes one fact the way the host could
really drift and asserts that exactly the matching condition fails, so a check that passes everything, or
fails the wrong thing, is caught. No Ollama, GPU or systemd needed.
"""

import copy
import importlib.util
import sys
import tempfile
import unittest
from pathlib import Path

REPO = Path(__file__).resolve().parents[1]
RECORD = REPO / "conf" / "hosts" / "yamaguchi" / "ollama.yaml"
_spec = importlib.util.spec_from_file_location("check_host_record", REPO / "util" / "ollama" / "check_host_record.py")
chk = importlib.util.module_from_spec(_spec)
sys.modules["check_host_record"] = chk
_spec.loader.exec_module(chk)

INSTALL_DIR = "/home/someone/.local/share/mcp-servers/juniper-local-llm"


def matching_facts(record):
    """The live facts of a host that matches the record exactly (aliases tagged as the server reports them)."""
    tags = dict(record["models"])
    tags.update({f"{alias}:latest": record["models"][target] for alias, target in record["aliases"].items()})
    entry = {"command": "/usr/bin/python3", "args": [f"{INSTALL_DIR}/mcp_server.py"], "env": {"JUNIPER_LOCAL_LLM_MODEL": record["mcp"]["model"]}}
    return {
        "host": record["host"],
        "identity": dict(record["identity"]),
        "version": record["ollama"]["version"],
        "service_environment": {k: str(v) for k, v in record["ollama"]["service_environment"].items()},
        "protect_system": record["ollama"]["protect_system"],
        "tags": tags,
        "mcp_files": {name: ("abc", "abc") for name in record["mcp"]["files"]},
        "registrations": {tool: copy.deepcopy(entry) for tool in record["mcp"]["registrations"]},
        "install_dir": INSTALL_DIR,
    }


class HostRecordTests(unittest.TestCase):
    def setUp(self):
        self.record = chk.load_record(RECORD)
        self.facts = matching_facts(self.record)

    def failures(self):
        conditions, identity_ok = chk.evaluate(self.record, self.facts)
        return [name for name, ok, _ in conditions if not ok], identity_ok

    def test_a_matching_host_passes_every_condition(self):
        self.assertEqual(self.failures(), ([], True))

    def test_each_drift_fails_only_its_condition(self):
        cases = {
            "ollama version": lambda f: f.update(version="0.41.0"),
            "service environment": lambda f: f["service_environment"].update(OLLAMA_HOST="0.0.0.0:11434"),
            "ProtectSystem": lambda f: f.update(protect_system="no"),
            "model qwen3:8b": lambda f: f["tags"].pop("qwen3:8b"),
            "alias juniper-local-fast:latest -> qwen2.5-coder:7b": lambda f: f["tags"].update({"juniper-local-fast:latest": self.record["models"]["gpt-oss:20b"]}),
            "no unrecorded models": lambda f: f["tags"].update({"llama9:70b": "f" * 64}),
            "MCP triage.py installed copy": lambda f: f["mcp_files"].update({"triage.py": ("old", "new")}),
            "MCP registered in cursor": lambda f: f["registrations"]["cursor"]["env"].update(JUNIPER_LOCAL_LLM_MODEL="qwen3:8b"),
            "MCP registered in amp": lambda f: f["registrations"].update(amp=None),
        }
        for condition, drift in cases.items():
            with self.subTest(condition=condition):
                self.facts = matching_facts(self.record)
                drift(self.facts)
                self.assertEqual(self.failures(), ([condition], True))

    def test_an_added_or_a_missing_environment_key_is_drift(self):
        self.facts["service_environment"]["OLLAMA_ORIGINS"] = "*"
        self.assertEqual(self.failures(), (["service environment"], True))
        self.facts = matching_facts(self.record)
        self.facts["service_environment"].pop("OLLAMA_KV_CACHE_TYPE")
        self.assertEqual(self.failures(), (["service environment"], True))

    def test_a_different_machine_is_not_evaluated(self):
        self.facts["identity"]["gpu_memory_mib"] = 12288
        failed, identity_ok = self.failures()
        self.assertEqual((failed, identity_ok), (["identity"], False))
        self.facts = matching_facts(self.record)
        self.facts["host"] = "turing"
        self.assertEqual(self.failures(), (["host"], False))

    def test_an_alias_to_an_unrecorded_model_is_an_invalid_record(self):
        text = RECORD.read_text().replace("juniper-local-fast: qwen2.5-coder:7b", "juniper-local-fast: qwen9:1b")
        with tempfile.TemporaryDirectory() as tmp:
            bad = Path(tmp) / "ollama.yaml"
            bad.write_text(text)
            with self.assertRaises(chk.RecordError):
                chk.load_record(bad)


if __name__ == "__main__":
    unittest.main()
