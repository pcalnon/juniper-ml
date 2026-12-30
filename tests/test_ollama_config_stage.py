#!/usr/bin/env python3
"""Tests for the Ollama unit write (install_ollama_verified.bash --config-only) and verify_ollama.bash's KV check.

Project:     juniper-ml
Sub-Project: local LLM hosting (Ollama)
Author:      Paul Calnon (authored via Cursor; re-derived in the flood-5 carrier)
Created:     2026-12-18
Related:     notes/JUNIPER_2026-12-15_JUNIPER-ECOSYSTEM_OLLAMA-LOCAL-LLM-INSTALL-AND-INTEGRATION-PLAN.md (§3.3, §4, §5.6);
             juniper-ml#2977 (stage the unit, then sudo install that file)

`--config-only` writes the systemd unit and the Juniper drop-in. Under Ubuntu 26.04's sudo-rs,
`sudo install /dev/stdin` failed when sudo had to prompt, so the script stages each file under the
checkout's tmp/ and installs that path. `--dry-run` prints the same text and calls no sudo, and a failed
install stops before the service is reloaded or restarted. verify_ollama.bash passes its KV check only
when both OLLAMA_FLASH_ATTENTION=1 and OLLAMA_KV_CACHE_TYPE=q8_0 are in the unit's environment.

sudo and systemctl are stand-ins first on PATH, and each test asserts the stand-in is the one PATH
resolves. The install script runs from a copy inside a throwaway git repository, so its stage directory
is that repository's tmp/, never a real checkout's. No sudo, systemd, Ollama, GPU or network.
"""

import json
import os
import re
import shutil
import stat
import subprocess
import tempfile
import unittest
from pathlib import Path

REPO = Path(__file__).resolve().parents[1]
INSTALL = REPO / "util" / "ollama" / "install_ollama_verified.bash"
REPO_TMP = REPO / "util" / "juniper_repo_tmp.bash"
VERIFY = REPO / "util" / "ollama" / "verify_ollama.bash"
# The stubbed binary and API answer the version verify_ollama.bash pins, so an upgrade moves one pin.
PINNED = re.search(r'^EXPECTED_VERSION="([^"]+)"$', VERIFY.read_text(encoding="utf-8"), re.M).group(1)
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
if os.environ.get("SUDO_EXIT", "0") != "0" and argv[:1] == ["install"] and "-d" not in argv:
    raise SystemExit(int(os.environ["SUDO_EXIT"]))
raise SystemExit(0)
"""

CURL_STUB = """#!/bin/bash
printf '%s\\n' '{"version":"PINNED"}'
""".replace("PINNED", PINNED)

OLLAMA_STUB = """#!/bin/bash
printf '%s\\n' 'ollama version is PINNED'
""".replace("PINNED", PINNED)

SYSTEMCTL_STUB = """#!/bin/bash
printf '%s\\n' "$*" >> "$SYSTEMCTL_LOG"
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
        tmp = tempfile.TemporaryDirectory()
        self.addCleanup(tmp.cleanup)
        root = Path(tmp.name)
        self.stub = root / SENTINEL
        self.stub.mkdir()
        _executable(self.stub / "sudo", SUDO_STUB)
        self.log = root / "sudo.log"
        self.checkout = root / "checkout"
        (self.checkout / "util" / "ollama").mkdir(parents=True)
        shutil.copy2(INSTALL, self.checkout / "util" / "ollama" / INSTALL.name)
        shutil.copy2(REPO_TMP, self.checkout / "util" / REPO_TMP.name)
        self.home = root / "home"
        self.home.mkdir()
        self.base_env = {"PATH": f"{self.stub}{os.pathsep}/usr/bin{os.pathsep}/bin", "LANG": "C", "HOME": str(self.home), "GIT_CONFIG_NOSYSTEM": "1", "SUDO_LOG": str(self.log)}
        subprocess.run(["git", "init", "-q", str(self.checkout)], check=True, env=self.base_env, capture_output=True)
        self.stage = self.checkout / "tmp" / "ollama" / "staged-config"
        self.assertEqual(shutil.which("sudo", path=self.base_env["PATH"]), str(self.stub / "sudo"))

    def _config(self, *args: str, **extra: str) -> subprocess.CompletedProcess[str]:
        self.log.write_text("")
        env = dict(self.base_env, **extra)
        return subprocess.run(["bash", str(self.checkout / "util" / "ollama" / INSTALL.name), *args], capture_output=True, text=True, env=env, timeout=20, check=False)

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
            self.assertNotIn(SENTINEL, source.read_text())
        unit = (self.stage / "ollama.service").read_text()
        dropin = (self.stage / "10-juniper.conf").read_text()
        self.assertIn(FIXED_PATH, unit)
        self.assertNotIn("OLLAMA_KV_CACHE_TYPE", unit)
        self.assertIn(FLASH, dropin)
        self.assertIn(KV, dropin)
        directory = [argv for argv in self._calls() if argv[:1] == ["install"] and "-d" in argv]
        self.assertEqual([argv[-1] for argv in directory], [DROPIN_DIR])
        self.assertEqual(self._calls()[-3:], [["systemctl", "daemon-reload"], ["systemctl", "enable", "ollama"], ["systemctl", "restart", "ollama"]])

    def test_dry_run_prints_the_settings_and_does_not_call_sudo(self):
        proc = self._config("--config-only", "--dry-run")
        self.assertEqual(proc.returncode, 0, proc.stderr)
        self.assertEqual(self._calls(), [])
        self.assertFalse(self.stage.exists())
        self.assertIn(f"[dry-run] write {UNIT}:", proc.stdout)
        self.assertIn(f"[dry-run] write {DROPIN}:", proc.stdout)
        self.assertIn(FIXED_PATH, proc.stdout)
        self.assertIn(FLASH, proc.stdout)
        self.assertIn(KV, proc.stdout)
        self.assertIn("[dry-run] sudo systemctl restart ollama", proc.stdout)
        self.assertNotIn(SENTINEL, proc.stdout)

    def test_a_failed_install_does_not_reload_or_restart_the_service(self):
        proc = self._config("--config-only", SUDO_EXIT="1")
        self.assertNotEqual(proc.returncode, 0)
        calls = self._calls()
        self.assertEqual(calls, [["install", "-o0", "-g0", "-m644", str(self.stage / "ollama.service"), UNIT]])
        self.assertFalse((self.stage / "10-juniper.conf").exists())


class VerifyKvTests(unittest.TestCase):
    def setUp(self):
        tmp = tempfile.TemporaryDirectory()
        self.addCleanup(tmp.cleanup)
        stub = Path(tmp.name) / "bin"
        stub.mkdir()
        for name, text in (("curl", CURL_STUB), ("ollama", OLLAMA_STUB), ("systemctl", SYSTEMCTL_STUB), ("ss", SS_STUB), ("journalctl", JOURNAL_STUB)):
            _executable(stub / name, text)
        self.path = f"{stub}{os.pathsep}/usr/bin{os.pathsep}/bin"
        self.systemctl_log = Path(tmp.name) / "systemctl.log"
        for name in ("systemctl", "curl", "ollama"):
            self.assertEqual(shutil.which(name, path=self.path), str(stub / name))

    def _verify(self, show_env: str) -> subprocess.CompletedProcess[str]:
        self.systemctl_log.write_text("")
        env = {"PATH": self.path, "LANG": "C", "OLLAMA_SHOW_ENV": show_env, "SYSTEMCTL_LOG": str(self.systemctl_log)}
        proc = subprocess.run(["bash", str(VERIFY)], capture_output=True, text=True, env=env, timeout=20, check=False)
        self.assertIn("show ollama -p Environment", self.systemctl_log.read_text())
        return proc

    def _environment(self, **settings: str) -> str:
        body = {"PATH": "/usr/local/bin:/usr/bin:/bin", "OLLAMA_HOST": "127.0.0.1:11434", "OLLAMA_NUM_PARALLEL": "1"}
        body.update(settings)
        return "Environment=" + " ".join(f"{key}={value}" for key, value in body.items())

    def test_both_settings_pass(self):
        proc = self._verify(self._environment(OLLAMA_FLASH_ATTENTION="1", OLLAMA_KV_CACHE_TYPE="q8_0"))
        self.assertEqual(proc.returncode, 0, proc.stdout + proc.stderr)
        self.assertEqual(_checks(proc.stdout)[KV_CHECK], "PASS")
        self.assertIn("All checks passed.", proc.stdout)

    def test_a_partial_setting_fails_only_the_kv_check(self):
        cases = {
            "flash off": {"OLLAMA_FLASH_ATTENTION": "0", "OLLAMA_KV_CACHE_TYPE": "q8_0"},
            "flash missing": {"OLLAMA_KV_CACHE_TYPE": "q8_0"},
            "q8 is not q8_0": {"OLLAMA_FLASH_ATTENTION": "1", "OLLAMA_KV_CACHE_TYPE": "q8"},
            "q8_0 outside the variable": {"OLLAMA_FLASH_ATTENTION": "1", "OLLAMA_KV_CACHE_TYPE": "f16", "NOTE": "q8_0"},
        }
        for name, settings in cases.items():
            with self.subTest(name=name):
                proc = self._verify(self._environment(**settings))
                self.assertEqual(proc.returncode, 1, proc.stdout)
                failed = [check for check, status in _checks(proc.stdout).items() if status == "FAIL"]
                self.assertEqual(failed, [KV_CHECK])


if __name__ == "__main__":
    unittest.main()
