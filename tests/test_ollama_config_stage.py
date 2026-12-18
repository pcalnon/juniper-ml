#!/usr/bin/env python3
"""Tests for the Ollama unit write and the KV-cache verify check.

Project:     juniper-ml
Sub-Project: local LLM hosting (Ollama)
Author:      Paul Calnon (authored via Cursor)
Created:     2026-12-18
Related:     notes/JUNIPER_2026-12-15_JUNIPER-ECOSYSTEM_OLLAMA-LOCAL-LLM-INSTALL-AND-INTEGRATION-PLAN.md (§3.3);
             the #2977 fix: stage the unit, then sudo install that file

`install_ollama_verified.bash --config-only` writes the systemd unit and the Juniper drop-in.
On Ubuntu 26.04, `sudo install /dev/stdin` failed when sudo-rs had to prompt, so the script stages
the file under the repo tmp and installs that path. `--dry-run` prints the same text and must not
call sudo. A failed install must not restart the service.

`verify_ollama.bash` passes the KV check only when both OLLAMA_FLASH_ATTENTION=1 and
OLLAMA_KV_CACHE_TYPE=q8_0 are set. A stand-in systemctl supplies the environment line. No sudo,
systemd, Ollama, GPU or network.
"""

import json
import os
import shutil
import stat
import subprocess
import tempfile
import unittest
from pathlib import Path

REPO = Path(__file__).resolve().parents[1]
INSTALL = REPO / "util" / "ollama" / "install_ollama_verified.bash"
VERIFY = REPO / "util" / "ollama" / "verify_ollama.bash"
UNIT = "/etc/systemd/system/ollama.service"
DROPIN_DIR = "/etc/systemd/system/ollama.service.d"
DROPIN = f"{DROPIN_DIR}/10-juniper.conf"
FIXED_PATH = 'Environment="PATH=/usr/local/bin:/usr/bin:/bin"'
FLASH = 'Environment="OLLAMA_FLASH_ATTENTION=1"'
KV = 'Environment="OLLAMA_KV_CACHE_TYPE=q8_0"'
KV_CHECK = "flash attention and 8-bit KV cache set (--config-only)"
SENTINEL = "not-a-service-path"

SUDO_STUB = """#!/usr/bin/env python3
import json, os, sys
argv = sys.argv[1:]
with open(os.environ["SUDO_LOG"], "a", encoding="utf-8") as fh:
    fh.write(json.dumps(argv) + "\\n")
if os.environ.get("SUDO_FAIL_ALL") == "1":
    raise SystemExit(1)
if os.environ.get("SUDO_EXIT", "0") != "0" and argv[:1] == ["install"] and "-d" not in argv:
    raise SystemExit(int(os.environ["SUDO_EXIT"]))
raise SystemExit(0)
"""

CURL_STUB = """#!/bin/bash
printf '%s\\n' '{"version":"0.40.22"}'
"""

OLLAMA_STUB = """#!/bin/bash
printf '%s\\n' 'ollama version is 0.40.22'
"""

SYSTEMCTL_STUB = """#!/bin/bash
if [ "$1" = "is-active" ]; then printf '%s\\n' active; exit 0; fi
if [ "$1" = "show" ] && [[ "$*" == *ProtectSystem* ]]; then printf '%s\\n' strict; exit 0; fi
if [ "$1" = "show" ]; then printf '%s\\n' "$OLLAMA_SHOW_ENV"; exit 0; fi
exit 1
"""

SS_STUB = """#!/bin/bash
printf '%s\\n' 'LISTEN 0 128 127.0.0.1:11434 0.0.0.0:*'
"""

JOURNAL_STUB = """#!/bin/bash
printf '%s\\n' 'msg="inference compute" library=CUDA'
"""


def _executable(path: Path, text: str) -> None:
    path.write_text(text)
    path.chmod(path.stat().st_mode | stat.S_IEXEC)


def _checks(output: str) -> dict[str, str]:
    found = {}
    for line in output.splitlines():
        if line.startswith(("PASS  ", "FAIL  ", "WARN  ")):
            status, name = line.split("  ", 1)
            found[name] = status
    return found


class ConfigStageTests(unittest.TestCase):
    def setUp(self):
        self.tmp = tempfile.TemporaryDirectory()
        self.addCleanup(self.tmp.cleanup)
        self.stub = Path(self.tmp.name) / SENTINEL
        self.stub.mkdir()
        _executable(self.stub / "sudo", SUDO_STUB)
        self.log = Path(self.tmp.name) / "sudo.log"
        self.stage = self._repo_tmp() / "ollama" / "staged-config"
        self.addCleanup(self._clear_stage)
        self._clear_stage()

    def _repo_tmp(self) -> Path:
        proc = subprocess.run(["bash", str(REPO / "util" / "juniper_repo_tmp.bash"), str(INSTALL.parent)], check=True, capture_output=True, text=True)
        return Path(proc.stdout.strip())

    def _clear_stage(self):
        if self.stage.is_dir():
            shutil.rmtree(self.stage)

    def _env(self, **extra: str) -> dict[str, str]:
        env = {"PATH": f"{self.stub}{os.pathsep}/usr/bin{os.pathsep}/bin", "LANG": "C", "SUDO_LOG": str(self.log)}
        env.update(extra)
        return env

    def _config(self, *args: str, **extra: str) -> subprocess.CompletedProcess[str]:
        self.log.write_text("")
        return subprocess.run(["bash", str(INSTALL), *args], capture_output=True, text=True, env=self._env(**extra), timeout=20, check=False)

    def _calls(self) -> list[list[str]]:
        return [json.loads(line) for line in self.log.read_text().splitlines() if line]

    def _file_installs(self) -> list[list[str]]:
        return [argv for argv in self._calls() if argv[:1] == ["install"] and "-d" not in argv]

    def test_config_only_stages_the_unit_and_the_drop_in(self):
        proc = self._config("--config-only")
        self.assertEqual(proc.returncode, 0, proc.stderr)
        installs = self._file_installs()
        self.assertEqual([argv[-1] for argv in installs], [UNIT, DROPIN])
        for argv in installs:
            self.assertEqual(argv[:4], ["install", "-o0", "-g0", "-m644"])
            source = Path(argv[-2])
            self.assertEqual(source.parent, self.stage)
            self.assertTrue(source.is_file())
            self.assertNotIn("stdin", source.name)
            text = source.read_text()
            self.assertNotIn(SENTINEL, text)
        unit = (self.stage / "ollama.service").read_text()
        dropin = (self.stage / "10-juniper.conf").read_text()
        self.assertIn(FIXED_PATH, unit)
        self.assertNotIn("OLLAMA_KV_CACHE_TYPE", unit)
        self.assertIn(FLASH, dropin)
        self.assertIn(KV, dropin)
        self.assertIn(["systemctl", "restart", "ollama"], self._calls())
        directory = [argv for argv in self._calls() if argv[:1] == ["install"] and "-d" in argv]
        self.assertEqual([argv[-1] for argv in directory], [DROPIN_DIR])

    def test_dry_run_prints_the_settings_and_does_not_call_sudo(self):
        proc = self._config("--config-only", "--dry-run", SUDO_FAIL_ALL="1")
        self.assertEqual(proc.returncode, 0, proc.stderr)
        self.assertEqual(self._calls(), [])
        self.assertFalse((self.stage / "ollama.service").exists())
        self.assertIn(f"[dry-run] write {UNIT}:", proc.stdout)
        self.assertIn(FIXED_PATH, proc.stdout)
        self.assertIn(FLASH, proc.stdout)
        self.assertIn(KV, proc.stdout)
        self.assertNotIn(SENTINEL, proc.stdout)

    def test_a_failed_install_does_not_restart_the_service(self):
        proc = self._config("--config-only", SUDO_EXIT="1")
        self.assertNotEqual(proc.returncode, 0)
        self.assertNotIn(["systemctl", "restart", "ollama"], self._calls())
        self.assertNotIn(["systemctl", "daemon-reload"], self._calls())
        self.assertFalse((self.stage / "10-juniper.conf").exists())


class VerifyKvTests(unittest.TestCase):
    def setUp(self):
        self.tmp = tempfile.TemporaryDirectory()
        self.addCleanup(self.tmp.cleanup)
        stub = Path(self.tmp.name) / "bin"
        stub.mkdir()
        for name, text in (("curl", CURL_STUB), ("ollama", OLLAMA_STUB), ("systemctl", SYSTEMCTL_STUB), ("ss", SS_STUB), ("journalctl", JOURNAL_STUB)):
            _executable(stub / name, text)
        self.path = f"{stub}{os.pathsep}/usr/bin{os.pathsep}/bin"

    def _verify(self, show_env: str) -> subprocess.CompletedProcess[str]:
        env = {"PATH": self.path, "LANG": "C", "OLLAMA_SHOW_ENV": show_env}
        return subprocess.run(["bash", str(VERIFY)], capture_output=True, text=True, env=env, timeout=20, check=False)

    def _base(self, **settings: str) -> str:
        body = {"PATH": "/usr/local/bin:/usr/bin:/bin", "OLLAMA_NUM_PARALLEL": "1"}
        body.update(settings)
        return "Environment=" + " ".join(f"{key}={value}" for key, value in body.items())

    def test_both_settings_pass_and_a_neighboring_value_does_not_count(self):
        proc = self._verify(self._base(**{"OLLAMA_FLASH_ATTENTION": "1", "OLLAMA_KV_CACHE_TYPE": "q8_0", "OLLAMA_HOST": "127.0.0.1:11434"}))
        self.assertEqual(proc.returncode, 0, proc.stdout + proc.stderr)
        self.assertEqual(_checks(proc.stdout)[KV_CHECK], "PASS")
        self.assertIn("All checks passed.", proc.stdout)

    def test_a_partial_setting_fails_only_the_kv_check(self):
        cases = {
            "flash off": {"OLLAMA_FLASH_ATTENTION": "0", "OLLAMA_KV_CACHE_TYPE": "q8_0"},
            "q8 is not q8_0": {"OLLAMA_FLASH_ATTENTION": "1", "OLLAMA_KV_CACHE_TYPE": "q8"},
            "q8_0 is not the variable": {"OLLAMA_FLASH_ATTENTION": "1", "OLLAMA_KV_CACHE_TYPE": "f16", "q8_0": "noted"},
        }
        for name, settings in cases.items():
            with self.subTest(name=name):
                proc = self._verify(self._base(**settings))
                self.assertEqual(proc.returncode, 1, proc.stdout)
                failed = [check for check, status in _checks(proc.stdout).items() if status == "FAIL"]
                self.assertEqual(failed, [KV_CHECK])


if __name__ == "__main__":
    unittest.main()
