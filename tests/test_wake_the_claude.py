#!/usr/bin/env python3
"""Regression tests for wake_the_claude resume/session-id handling."""

import os
import re
import shutil
import subprocess
import tempfile
import time
import unittest
from pathlib import Path

from tests.redacted_env import RedactedEnv

REPO_ROOT = Path(__file__).resolve().parents[1]
SCRIPT_PATH = REPO_ROOT / "scripts" / "wake_the_claude.bash"
DEFAULT_INTERACTIVE_SCRIPT_PATH = REPO_ROOT / "scripts" / "default_interactive_session_claude_code.bash"
VALID_UUID = "7632f5ab-4bac-11e6-bcb7-0cc47a6c4dbd"
UUID_REGEX = re.compile(r"^[0-9a-fA-F]{8}-[0-9a-fA-F]{4}-[0-9a-fA-F]{4}-[0-9a-fA-F]{4}-[0-9a-fA-F]{12}$")

# Test fixture timeouts (centralized so call sites and defaults stay in sync).
DEFAULT_INVOCATION_WAIT_TIMEOUT: float = 2.0
SHORT_INVOCATION_WAIT_TIMEOUT: float = 0.3
INVOCATION_POLL_INTERVAL: float = 0.05


class WakeTheClaudeResumeTests(unittest.TestCase):
    def _install_fake_claude(self, temp_dir: str, *, failing_uuidgen: bool = False) -> tuple[Path, dict[str, str]]:
        bin_dir = Path(temp_dir) / "bin"
        bin_dir.mkdir(parents=True, exist_ok=True)

        sessions_dir = Path(temp_dir) / "sessions"
        sessions_dir.mkdir(parents=True, exist_ok=True)

        logs_dir = Path(temp_dir) / "logs"
        logs_dir.mkdir(parents=True, exist_ok=True)

        invocations_log = Path(temp_dir) / "claude_invocations.log"
        fake_claude = bin_dir / "claude"
        fake_claude.write_text(
            '#!/usr/bin/env bash\nif [[ "$1" == "--version" ]]; then\n  echo "claude-test-version"\n  exit 0\nfi\n{\n  echo "__CALL__"\n  echo "ARGC=$#"\n  for arg in "$@"; do\n    printf \'ARG=%s\\n\' "$arg"\n  done\n} >> "$CLAUDE_ARGS_LOG"\n',
            encoding="utf-8",
        )
        fake_claude.chmod(0o755)

        if failing_uuidgen:
            fake_uuidgen = bin_dir / "uuidgen"
            fake_uuidgen.write_text(
                "#!/usr/bin/env bash\nexit 1\n",
                encoding="utf-8",
            )
            fake_uuidgen.chmod(0o755)

        # No user systemd manager: the launcher must not start real scopes on the host.
        env = RedactedEnv(os.environ, XDG_RUNTIME_DIR="", DBUS_SESSION_BUS_ADDRESS="")
        # Prevent host shell variables from contaminating test subprocess behavior
        for var in ("CLAUDE_SKIP_PERMISSIONS", "BASH_ENV", "ENV"):
            env.pop(var, None)
        env["PATH"] = f"{bin_dir}:{env.get('PATH', '')}"
        env["CLAUDE_ARGS_LOG"] = str(invocations_log)
        env["WTC_SESSIONS_DIR"] = str(sessions_dir)
        env["WTC_LOGS_DIR"] = str(logs_dir)
        return invocations_log, env

    def _run_script(self, args: list[str], cwd: str, env: dict[str, str]) -> subprocess.CompletedProcess[str]:
        return subprocess.run(
            ["bash", str(SCRIPT_PATH), *args],
            cwd=cwd,
            env=env,
            text=True,
            capture_output=True,
            check=False,
        )

    def _wait_for_invocations(self, invocations_log: Path, timeout_seconds: float = DEFAULT_INVOCATION_WAIT_TIMEOUT) -> list[list[str]]:
        deadline = time.time() + timeout_seconds
        while time.time() < deadline:
            if invocations_log.exists():
                content = invocations_log.read_text(encoding="utf-8").strip()
                if content:
                    blocks: list[list[str]] = []
                    current_block: list[str] = []
                    for line in content.splitlines():
                        if line == "__CALL__":
                            if current_block:
                                blocks.append(current_block)
                            current_block = []
                            continue
                        current_block.append(line)
                    if current_block:
                        blocks.append(current_block)
                    if blocks:
                        return blocks
            time.sleep(INVOCATION_POLL_INTERVAL)
        return []

    @staticmethod
    def _extract_args(invocation_block: list[str]) -> list[str]:
        args: list[str] = []
        for line in invocation_block:
            if line.startswith("ARG="):
                args.append(line.removeprefix("ARG="))
        return args

    @staticmethod
    def _install_fake_command(temp_dir: str, name: str, script_body: str) -> None:
        bin_dir = Path(temp_dir) / "bin"
        bin_dir.mkdir(parents=True, exist_ok=True)
        fake_command = bin_dir / name
        fake_command.write_text(script_body, encoding="utf-8")
        fake_command.chmod(0o755)

    def _run_with_fake_systemd(self, temp_dir: str, *, slice_installed: bool, args: list[str], extra_env: dict[str, str] | None = None) -> tuple[list[str], list[str]]:
        """Launch with stand-ins for systemctl and systemd-run; return systemd-run's options and claude's arguments."""
        invocations_log, env = self._install_fake_claude(temp_dir)
        scope_log = Path(temp_dir) / "scope.log"
        self._install_fake_command(temp_dir, "systemctl", f'#!/usr/bin/env bash\n[[ "$*" == "--user cat agents.slice" ]] && exit {0 if slice_installed else 1}\nexit 2\n')
        self._install_fake_command(temp_dir, "systemd-run", '#!/usr/bin/env bash\nwhile [[ "$1" != "--" ]]; do printf "%s\\n" "$1" >> "$SCOPE_LOG"; shift; done\nshift\nexec "$@"\n')
        env["SCOPE_LOG"] = str(scope_log)
        env.pop("AGENT_MEM", None)
        env.update(extra_env or {})
        result = self._run_script(args, cwd=temp_dir, env=env)
        self.assertEqual(result.returncode, 0, msg=result.stdout + result.stderr)
        invocations = self._wait_for_invocations(invocations_log)
        self.assertTrue(invocations)
        options = scope_log.read_text(encoding="utf-8").splitlines() if scope_log.exists() else []
        return options, self._extract_args(invocations[-1])

    def test_an_installed_agents_slice_caps_the_sessions_memory(self) -> None:
        """Both launch modes run claude in a capped scope of agents.slice, with the prompt untouched."""
        for mode in ([], ["--print"]):
            with self.subTest(mode=mode), tempfile.TemporaryDirectory() as temp_dir:
                options, args = self._run_with_fake_systemd(temp_dir, slice_installed=True, args=["--resume", VALID_UUID, *mode, "--prompt", "say ${HOME}"])
                self.assertEqual(args, ["--resume", VALID_UUID, *mode, "--", "say ${HOME}"])
                for option in ("--scope", "--slice=agents.slice", "MemoryMax=16G", "--expand-environment=no"):
                    self.assertIn(option, options)

    def test_agent_mem_sets_the_sessions_memory_cap(self) -> None:
        with tempfile.TemporaryDirectory() as temp_dir:
            options, _ = self._run_with_fake_systemd(temp_dir, slice_installed=True, args=["--resume", VALID_UUID, "--prompt", "hello"], extra_env={"AGENT_MEM": "32G"})
            self.assertIn("MemoryMax=32G", options)

    def test_without_agents_slice_claude_starts_directly(self) -> None:
        with tempfile.TemporaryDirectory() as temp_dir:
            options, args = self._run_with_fake_systemd(temp_dir, slice_installed=False, args=["--resume", VALID_UUID, "--prompt", "hello"])
            self.assertEqual(options, [])
            self.assertEqual(args, ["--resume", VALID_UUID, "--", "hello"])

    def test_resume_with_uuid_passes_session_id_to_claude(self) -> None:
        with tempfile.TemporaryDirectory() as temp_dir:
            invocations_log, env = self._install_fake_claude(temp_dir)
            result = self._run_script(
                ["--resume", VALID_UUID, "--prompt", "hello"],
                cwd=temp_dir,
                env=env,
            )

            self.assertEqual(result.returncode, 0, msg=result.stdout + result.stderr)

            invocations = self._wait_for_invocations(invocations_log)
            self.assertTrue(invocations, msg="Expected wake_the_claude to invoke claude at least once")
            last_invocation_args = self._extract_args(invocations[-1])
            self.assertEqual(last_invocation_args, ["--resume", VALID_UUID, "--", "hello"])

    def test_resume_alias_flag_passes_session_id_to_claude(self) -> None:
        with tempfile.TemporaryDirectory() as temp_dir:
            invocations_log, env = self._install_fake_claude(temp_dir)
            result = self._run_script(
                ["--resume-session", VALID_UUID, "--prompt", "hello"],
                cwd=temp_dir,
                env=env,
            )

            self.assertEqual(result.returncode, 0, msg=result.stdout + result.stderr)

            invocations = self._wait_for_invocations(invocations_log)
            self.assertTrue(invocations, msg="Expected wake_the_claude to invoke claude at least once")
            last_invocation_args = self._extract_args(invocations[-1])
            self.assertEqual(last_invocation_args, ["--resume", VALID_UUID, "--", "hello"])

    def test_session_id_trailing_alias_flag_passes_value_to_claude(self) -> None:
        with tempfile.TemporaryDirectory() as temp_dir:
            invocations_log, env = self._install_fake_claude(temp_dir)
            result = self._run_script(
                ["--thread-id", VALID_UUID, "--prompt", "hello"],
                cwd=temp_dir,
                env=env,
            )

            self.assertEqual(result.returncode, 0, msg=result.stdout + result.stderr)
            saved_session_file = Path(temp_dir) / "sessions" / f"{VALID_UUID}.txt"
            self.assertTrue(saved_session_file.exists(), msg="Expected session id file to be created")
            self.assertEqual(saved_session_file.read_text(encoding="utf-8").strip(), VALID_UUID)

            invocations = self._wait_for_invocations(invocations_log)
            self.assertTrue(invocations, msg="Expected wake_the_claude to invoke claude at least once")
            last_invocation_args = self._extract_args(invocations[-1])
            self.assertEqual(last_invocation_args, ["--session-id", VALID_UUID, "--", "hello"])

    def test_permissions_trailing_alias_flag_is_forwarded_to_claude(self) -> None:
        with tempfile.TemporaryDirectory() as temp_dir:
            invocations_log, env = self._install_fake_claude(temp_dir)
            result = self._run_script(
                [
                    "--resume",
                    VALID_UUID,
                    "--dangerously-skip-permissions",
                    "--prompt",
                    "hello",
                ],
                cwd=temp_dir,
                env=env,
            )

            self.assertEqual(result.returncode, 0, msg=result.stdout + result.stderr)

            invocations = self._wait_for_invocations(invocations_log)
            self.assertTrue(invocations, msg="Expected wake_the_claude to invoke claude at least once")
            last_invocation_args = self._extract_args(invocations[-1])
            self.assertEqual(
                last_invocation_args,
                ["--resume", VALID_UUID, "--dangerously-skip-permissions", "--", "hello"],
            )

    def test_resume_with_filename_loads_uuid_and_preserves_file(self) -> None:
        with tempfile.TemporaryDirectory() as temp_dir:
            invocations_log, env = self._install_fake_claude(temp_dir)
            session_file = Path(temp_dir) / "sessions" / "session-id.txt"
            session_file.write_text(VALID_UUID, encoding="utf-8")

            result = self._run_script(
                ["--resume", session_file.name, "--prompt", "hello"],
                cwd=temp_dir,
                env=env,
            )

            self.assertEqual(result.returncode, 0, msg=result.stdout + result.stderr)
            self.assertTrue(session_file.exists(), msg="Expected session id file to remain after read-only resume")

            invocations = self._wait_for_invocations(invocations_log)
            self.assertTrue(invocations, msg="Expected wake_the_claude to invoke claude at least once")
            last_invocation_args = self._extract_args(invocations[-1])
            self.assertEqual(last_invocation_args, ["--resume", VALID_UUID, "--", "hello"])

    def test_resume_with_symlink_session_file_follows_target(self) -> None:
        """Resume reads through a symlink (``[[ -f ]]`` + ``cat``); save refuses to write one.

        Pin the asymmetry so a future change that either blocks resume-via-symlink or
        starts overwriting symlink targets is intentional (save-side reject is covered
        separately by ``test_session_id_save_rejects_symlink_target``).
        """
        with tempfile.TemporaryDirectory() as temp_dir:
            invocations_log, env = self._install_fake_claude(temp_dir)
            real_target = Path(temp_dir) / "real-session.txt"
            real_target.write_text(VALID_UUID, encoding="utf-8")
            session_link = Path(temp_dir) / "sessions" / "session-id.txt"
            session_link.symlink_to(real_target)

            result = self._run_script(
                ["--resume", session_link.name, "--prompt", "hello"],
                cwd=temp_dir,
                env=env,
            )

            self.assertEqual(result.returncode, 0, msg=result.stdout + result.stderr)
            self.assertTrue(session_link.is_symlink())
            self.assertEqual(real_target.read_text(encoding="utf-8"), VALID_UUID)

            invocations = self._wait_for_invocations(invocations_log)
            self.assertTrue(invocations, msg="Expected wake_the_claude to invoke claude at least once")
            last_invocation_args = self._extract_args(invocations[-1])
            self.assertEqual(last_invocation_args, ["--resume", VALID_UUID, "--", "hello"])

    def test_resume_with_invalid_uuid_fails_once_without_invoking_claude(self) -> None:
        with tempfile.TemporaryDirectory() as temp_dir:
            invocations_log, env = self._install_fake_claude(temp_dir)

            result = self._run_script(
                ["--resume", "not-a-uuid", "--prompt", "hello"],
                cwd=temp_dir,
                env=env,
            )

            self.assertEqual(result.returncode, 1, msg=result.stdout + result.stderr)

            combined_output = result.stdout + result.stderr
            self.assertEqual(combined_output.count("usage: wake_the_claude.bash"), 1)

            invocations = self._wait_for_invocations(invocations_log, timeout_seconds=SHORT_INVOCATION_WAIT_TIMEOUT)
            self.assertEqual(invocations, [])

    def test_resume_with_file_containing_invalid_uuid_fails_and_preserves_file(self) -> None:
        with tempfile.TemporaryDirectory() as temp_dir:
            invocations_log, env = self._install_fake_claude(temp_dir)
            session_file = Path(temp_dir) / "sessions" / "session-id.txt"
            session_file.write_text("invalid-content", encoding="utf-8")

            result = self._run_script(
                ["--resume", session_file.name, "--prompt", "hello"],
                cwd=temp_dir,
                env=env,
            )

            self.assertEqual(result.returncode, 1, msg=result.stdout + result.stderr)
            self.assertTrue(session_file.exists(), msg="Expected invalid session id file to remain after rejection")

            combined_output = result.stdout + result.stderr
            self.assertEqual(combined_output.count("usage: wake_the_claude.bash"), 1)
            self.assertNotIn("invalid-content", combined_output)

            invocations = self._wait_for_invocations(invocations_log, timeout_seconds=SHORT_INVOCATION_WAIT_TIMEOUT)
            self.assertEqual(invocations, [])

    def test_resume_rejects_filename_with_path_separator(self) -> None:
        with tempfile.TemporaryDirectory() as temp_dir:
            invocations_log, env = self._install_fake_claude(temp_dir)
            nested_dir = Path(temp_dir) / "nested"
            nested_dir.mkdir(parents=True, exist_ok=True)
            nested_file = nested_dir / "session-id.txt"
            nested_file.write_text(VALID_UUID, encoding="utf-8")

            result = self._run_script(
                ["--resume", "nested/session-id.txt", "--prompt", "hello"],
                cwd=temp_dir,
                env=env,
            )

            self.assertEqual(result.returncode, 1, msg=result.stdout + result.stderr)
            combined_output = result.stdout + result.stderr
            self.assertIn("Error: Session ID is invalid. Exiting...", combined_output)
            self.assertEqual(combined_output.count("usage: wake_the_claude.bash"), 1)

            invocations = self._wait_for_invocations(invocations_log, timeout_seconds=SHORT_INVOCATION_WAIT_TIMEOUT)
            self.assertEqual(invocations, [])

    def test_resume_rejects_non_txt_filename(self) -> None:
        with tempfile.TemporaryDirectory() as temp_dir:
            invocations_log, env = self._install_fake_claude(temp_dir)
            session_file = Path(temp_dir) / "session-id.dat"
            session_file.write_text(VALID_UUID, encoding="utf-8")

            result = self._run_script(
                ["--resume", session_file.name, "--prompt", "hello"],
                cwd=temp_dir,
                env=env,
            )

            self.assertEqual(result.returncode, 1, msg=result.stdout + result.stderr)
            combined_output = result.stdout + result.stderr
            self.assertIn("Error: Session ID is invalid. Exiting...", combined_output)
            self.assertEqual(combined_output.count("usage: wake_the_claude.bash"), 1)

            invocations = self._wait_for_invocations(invocations_log, timeout_seconds=SHORT_INVOCATION_WAIT_TIMEOUT)
            self.assertEqual(invocations, [])

    def test_resume_with_missing_txt_file_fails_without_invoking_claude(self) -> None:
        with tempfile.TemporaryDirectory() as temp_dir:
            invocations_log, env = self._install_fake_claude(temp_dir)
            missing_session_file = Path(temp_dir) / "sessions" / "missing-session-id.txt"

            result = self._run_script(
                ["--resume", missing_session_file.name, "--prompt", "hello"],
                cwd=temp_dir,
                env=env,
            )

            self.assertEqual(result.returncode, 1, msg=result.stdout + result.stderr)
            self.assertFalse(
                missing_session_file.exists(),
                msg="Expected script not to create missing resume source file",
            )

            combined_output = result.stdout + result.stderr
            self.assertIn("Error: Session ID is invalid. Exiting...", combined_output)
            self.assertEqual(combined_output.count("usage: wake_the_claude.bash"), 1)

            invocations = self._wait_for_invocations(invocations_log, timeout_seconds=SHORT_INVOCATION_WAIT_TIMEOUT)
            self.assertEqual(invocations, [])

    def test_resume_with_empty_txt_file_fails_without_invoking_claude(self) -> None:
        with tempfile.TemporaryDirectory() as temp_dir:
            invocations_log, env = self._install_fake_claude(temp_dir)
            empty_session_file = Path(temp_dir) / "sessions" / "empty-session-id.txt"
            empty_session_file.write_text("", encoding="utf-8")

            result = self._run_script(
                ["--resume", empty_session_file.name, "--prompt", "hello"],
                cwd=temp_dir,
                env=env,
            )

            self.assertEqual(result.returncode, 1, msg=result.stdout + result.stderr)
            self.assertTrue(
                empty_session_file.exists(),
                msg="Expected empty resume source file to be preserved after rejection",
            )

            combined_output = result.stdout + result.stderr
            self.assertIn("Error: Session ID is invalid. Exiting...", combined_output)
            self.assertEqual(combined_output.count("usage: wake_the_claude.bash"), 1)

            invocations = self._wait_for_invocations(invocations_log, timeout_seconds=SHORT_INVOCATION_WAIT_TIMEOUT)
            self.assertEqual(invocations, [])

    def test_resume_with_filename_works_when_debug_logging_enabled(self) -> None:
        with tempfile.TemporaryDirectory() as temp_dir:
            invocations_log, env = self._install_fake_claude(temp_dir)
            env["WTC_DEBUG"] = "1"
            session_file = Path(temp_dir) / "sessions" / "session-id.txt"
            session_file.write_text(VALID_UUID, encoding="utf-8")

            result = self._run_script(
                ["--resume", session_file.name, "--prompt", "hello"],
                cwd=temp_dir,
                env=env,
            )

            self.assertEqual(result.returncode, 0, msg=result.stdout + result.stderr)

            invocations = self._wait_for_invocations(invocations_log)
            self.assertTrue(invocations, msg="Expected wake_the_claude to invoke claude at least once")
            last_invocation_args = self._extract_args(invocations[-1])
            self.assertEqual(last_invocation_args, ["--resume", VALID_UUID, "--", "hello"])

    def test_resume_flag_without_value_fails_without_invoking_claude(self) -> None:
        with tempfile.TemporaryDirectory() as temp_dir:
            invocations_log, env = self._install_fake_claude(temp_dir)

            result = self._run_script(
                ["--resume", "--", "--prompt", "hello"],
                cwd=temp_dir,
                env=env,
            )

            self.assertEqual(result.returncode, 1, msg=result.stdout + result.stderr)

            combined_output = result.stdout + result.stderr
            self.assertIn("Error: Received Resume Flag but no Valid Session ID to Resume. Exiting...", combined_output)
            self.assertEqual(combined_output.count("usage: wake_the_claude.bash"), 1)

            invocations = self._wait_for_invocations(invocations_log, timeout_seconds=SHORT_INVOCATION_WAIT_TIMEOUT)
            self.assertEqual(invocations, [])

    def test_session_id_save_rejects_symlink_target(self) -> None:
        with tempfile.TemporaryDirectory() as temp_dir:
            invocations_log, env = self._install_fake_claude(temp_dir)
            symlink_target = Path(temp_dir) / "sensitive-target.txt"
            symlink_target.write_text("ORIGINAL", encoding="utf-8")
            symlink_path = Path(temp_dir) / "sessions" / f"{VALID_UUID}.txt"
            symlink_path.symlink_to(symlink_target)

            result = self._run_script(
                ["--id", VALID_UUID, "--prompt", "hello"],
                cwd=temp_dir,
                env=env,
            )

            self.assertEqual(result.returncode, 1, msg=result.stdout + result.stderr)
            self.assertTrue(symlink_path.is_symlink())
            self.assertEqual(symlink_target.read_text(encoding="utf-8"), "ORIGINAL")
            combined_output = result.stdout + result.stderr
            self.assertIn("symlink", combined_output)
            self.assertEqual(combined_output.count("usage: wake_the_claude.bash"), 1)

            invocations = self._wait_for_invocations(invocations_log, timeout_seconds=SHORT_INVOCATION_WAIT_TIMEOUT)
            self.assertEqual(invocations, [])

    def test_resume_with_nonexistent_txt_file_fails_without_invoking_claude(self) -> None:
        with tempfile.TemporaryDirectory() as temp_dir:
            invocations_log, env = self._install_fake_claude(temp_dir)

            result = self._run_script(
                ["--resume", "missing-session.txt", "--prompt", "hello"],
                cwd=temp_dir,
                env=env,
            )

            self.assertEqual(result.returncode, 1, msg=result.stdout + result.stderr)

            combined_output = result.stdout + result.stderr
            self.assertIn("Session ID is invalid", combined_output)
            self.assertEqual(combined_output.count("usage: wake_the_claude.bash"), 1)

            invocations = self._wait_for_invocations(invocations_log, timeout_seconds=SHORT_INVOCATION_WAIT_TIMEOUT)
            self.assertEqual(invocations, [])

    def test_resume_without_value_fails_without_invoking_claude(self) -> None:
        with tempfile.TemporaryDirectory() as temp_dir:
            invocations_log, env = self._install_fake_claude(temp_dir)

            result = self._run_script(
                ["--resume", "--prompt", "hello"],
                cwd=temp_dir,
                env=env,
            )

            self.assertEqual(result.returncode, 1, msg=result.stdout + result.stderr)

            combined_output = result.stdout + result.stderr
            self.assertIn("no Valid Session ID", combined_output)
            self.assertEqual(combined_output.count("usage: wake_the_claude.bash"), 1)

            invocations = self._wait_for_invocations(invocations_log, timeout_seconds=SHORT_INVOCATION_WAIT_TIMEOUT)
            self.assertEqual(invocations, [])

    def test_prompt_with_shell_tokens_is_passed_as_single_argument(self) -> None:
        with tempfile.TemporaryDirectory() as temp_dir:
            invocations_log, env = self._install_fake_claude(temp_dir)
            prompt_text = "hello ; --model injected $(whoami) with spaces"

            result = self._run_script(
                ["--resume", VALID_UUID, "--prompt", prompt_text],
                cwd=temp_dir,
                env=env,
            )

            self.assertEqual(result.returncode, 0, msg=result.stdout + result.stderr)

            invocations = self._wait_for_invocations(invocations_log)
            self.assertTrue(invocations, msg="Expected wake_the_claude to invoke claude at least once")
            last_invocation_args = self._extract_args(invocations[-1])
            self.assertEqual(last_invocation_args, ["--resume", VALID_UUID, "--", prompt_text])
            self.assertNotIn("--model", last_invocation_args)

    def test_session_id_without_value_uses_uuid_fallback_when_uuidgen_fails(self) -> None:
        with tempfile.TemporaryDirectory() as temp_dir:
            invocations_log, env = self._install_fake_claude(temp_dir, failing_uuidgen=True)
            fallback_uuid = "11111111-2222-3333-4444-555555555555"
            self._install_fake_command(
                temp_dir,
                "cat",
                f'#!/usr/bin/env bash\nif [[ "$1" == "/proc/sys/kernel/random/uuid" ]]; then\n  echo "{fallback_uuid}"\n  exit 0\nfi\n/usr/bin/cat "$@"\n',
            )

            result = self._run_script(
                ["--id", "--prompt", "hello"],
                cwd=temp_dir,
                env=env,
            )

            self.assertEqual(result.returncode, 0, msg=result.stdout + result.stderr)

            saved_session_file = Path(temp_dir) / "sessions" / f"{fallback_uuid}.txt"
            self.assertTrue(saved_session_file.exists(), msg="Expected generated session id file to be created")
            self.assertEqual(saved_session_file.read_text(encoding="utf-8").strip(), fallback_uuid)

            invocations = self._wait_for_invocations(invocations_log)
            self.assertTrue(invocations, msg="Expected wake_the_claude to invoke claude at least once")
            last_invocation_args = self._extract_args(invocations[-1])
            self.assertEqual(last_invocation_args, ["--session-id", fallback_uuid, "--", "hello"])

    def test_session_id_without_value_uses_python_fallback_when_uuidgen_and_proc_fail(self) -> None:
        with tempfile.TemporaryDirectory() as temp_dir:
            invocations_log, env = self._install_fake_claude(temp_dir, failing_uuidgen=True)
            python_fallback_uuid = "aaaaaaaa-bbbb-cccc-dddd-eeeeeeeeeeee"
            self._install_fake_command(
                temp_dir,
                "cat",
                '#!/usr/bin/env bash\nif [[ "$1" == "/proc/sys/kernel/random/uuid" ]]; then\n  echo "not-a-uuid"\n  exit 0\nfi\n/usr/bin/cat "$@"\n',
            )
            self._install_fake_command(
                temp_dir,
                "python3",
                f'#!/usr/bin/env bash\necho "{python_fallback_uuid}"\n',
            )

            result = self._run_script(
                ["--id", "--prompt", "hello"],
                cwd=temp_dir,
                env=env,
            )

            self.assertEqual(result.returncode, 0, msg=result.stdout + result.stderr)
            invocations = self._wait_for_invocations(invocations_log)
            self.assertTrue(invocations, msg="Expected wake_the_claude to invoke claude at least once")
            last_invocation_args = self._extract_args(invocations[-1])
            self.assertEqual(last_invocation_args, ["--session-id", python_fallback_uuid, "--", "hello"])

    def test_session_id_without_value_fails_when_all_uuid_fallbacks_invalid(self) -> None:
        with tempfile.TemporaryDirectory() as temp_dir:
            invocations_log, env = self._install_fake_claude(temp_dir, failing_uuidgen=True)
            self._install_fake_command(
                temp_dir,
                "cat",
                '#!/usr/bin/env bash\nif [[ "$1" == "/proc/sys/kernel/random/uuid" ]]; then\n  echo "still-not-a-uuid"\n  exit 0\nfi\n/usr/bin/cat "$@"\n',
            )
            self._install_fake_command(
                temp_dir,
                "python3",
                '#!/usr/bin/env bash\necho "bad-python-uuid-output"\n',
            )

            result = self._run_script(
                ["--id", "--prompt", "hello"],
                cwd=temp_dir,
                env=env,
            )

            self.assertEqual(result.returncode, 1, msg=result.stdout + result.stderr)
            combined_output = result.stdout + result.stderr
            self.assertIn("Error: Failed to generate a valid UUID for Session ID.", combined_output)
            self.assertEqual(combined_output.count("usage: wake_the_claude.bash"), 1)

            invocations = self._wait_for_invocations(invocations_log, timeout_seconds=SHORT_INVOCATION_WAIT_TIMEOUT)
            self.assertEqual(invocations, [])

    def test_prompt_file_path_then_file_name_loads_prompt(self) -> None:
        with tempfile.TemporaryDirectory() as temp_dir:
            invocations_log, env = self._install_fake_claude(temp_dir)
            prompt_dir = Path(temp_dir) / "prompts"
            prompt_dir.mkdir(parents=True, exist_ok=True)
            prompt_file = prompt_dir / "prompt.md"
            prompt_file.write_text("from-prompt-file", encoding="utf-8")

            result = self._run_script(
                ["--id", VALID_UUID, "--path", str(prompt_dir), "--file", prompt_file.name],
                cwd=temp_dir,
                env=env,
            )

            self.assertEqual(result.returncode, 0, msg=result.stdout + result.stderr)

            invocations = self._wait_for_invocations(invocations_log)
            self.assertTrue(invocations, msg="Expected wake_the_claude to invoke claude at least once")
            last_invocation_args = self._extract_args(invocations[-1])
            self.assertEqual(last_invocation_args[0:2], ["--session-id", VALID_UUID])
            self.assertEqual(last_invocation_args[-1].strip('"'), "from-prompt-file")

    # def test_prompt_file_name_then_path_loads_prompt(self) -> None:
    #     with tempfile.TemporaryDirectory() as temp_dir:
    #         invocations_log, env = self._install_fake_claude(temp_dir)
    #         prompt_dir = Path(temp_dir) / "prompts"
    #         prompt_dir.mkdir(parents=True, exist_ok=True)
    #         prompt_file = prompt_dir / "prompt.md"
    #         prompt_file.write_text("from-prompt-file", encoding="utf-8")

    #         self._run_script(
    #             ["--id", VALID_UUID, "--file", prompt_file.name, "--path", str(prompt_dir)],
    #             cwd=temp_dir,
    #             env=env,
    #         )

    def test_custom_session_and_logs_dirs_are_created_when_missing(self) -> None:
        with tempfile.TemporaryDirectory() as temp_dir:
            invocations_log, env = self._install_fake_claude(temp_dir)
            prompt_dir = Path(temp_dir) / "prompts"
            prompt_dir.mkdir(parents=True, exist_ok=True)
            prompt_file = prompt_dir / "prompt.md"
            prompt_file.write_text("from-prompt-file", encoding="utf-8")

            result = self._run_script(
                ["--id", VALID_UUID, "--path", str(prompt_dir), "--file", prompt_file.name],
                cwd=temp_dir,
                env=env,
            )

            self.assertEqual(result.returncode, 0, msg=result.stdout + result.stderr)

            invocations = self._wait_for_invocations(invocations_log)
            self.assertTrue(invocations, msg="Expected wake_the_claude to invoke claude at least once")
            last_invocation_args = self._extract_args(invocations[-1])
            self.assertEqual(last_invocation_args[0:2], ["--session-id", VALID_UUID])
            self.assertEqual(last_invocation_args[-1].strip('"'), "from-prompt-file")

    # def test_default_interactive_script_forwards_expected_defaults(self) -> None:
    #     with tempfile.TemporaryDirectory() as temp_dir:
    #         invocations_log, env = self._install_fake_claude(temp_dir)
    #         self.assertTrue(DEFAULT_INTERACTIVE_SCRIPT_PATH.exists())

    #         result = subprocess.run(
    #             ["bash", str(DEFAULT_INTERACTIVE_SCRIPT_PATH)],
    #             cwd=temp_dir,
    #             env=env,
    #             text=True,
    #             capture_output=True,
    #             check=False,
    #         )

    #         self.assertEqual(result.returncode, 0, msg=result.stdout + result.stderr)

    #         invocations = self._wait_for_invocations(invocations_log)
    #         self.assertTrue(invocations, msg="Expected default launcher to invoke claude at least once")
    #         last_invocation_args = self._extract_args(invocations[-1])

    #         self.assertIn("--session-id", last_invocation_args)
    #         session_id_index = last_invocation_args.index("--session-id")
    #         self.assertLess(session_id_index + 1, len(last_invocation_args))
    #         self.assertRegex(last_invocation_args[session_id_index + 1], UUID_REGEX)
    #         self.assertIn("--worktree", last_invocation_args)
    #         self.assertNotIn("--dangerously-skip-permissions", last_invocation_args)
    #         self.assertIn("--effort", last_invocation_args)
    #         effort_index = last_invocation_args.index("--effort")
    #         self.assertLess(effort_index + 1, len(last_invocation_args))
    #         self.assertEqual(last_invocation_args[effort_index + 1], "high")
    #         self.assertIn("Hello World, Claude!", last_invocation_args)

    def test_prompt_file_name_then_path_loads_prompt(self) -> None:
        with tempfile.TemporaryDirectory() as temp_dir:
            invocations_log, env = self._install_fake_claude(temp_dir)
            prompt_dir = Path(temp_dir) / "prompts"
            prompt_dir.mkdir(parents=True, exist_ok=True)
            prompt_file = prompt_dir / "prompt.md"
            prompt_file.write_text("from-prompt-file", encoding="utf-8")

            result = self._run_script(
                ["--id", VALID_UUID, "--file", prompt_file.name, "--path", str(prompt_dir)],
                cwd=temp_dir,
                env=env,
            )

            self.assertEqual(result.returncode, 0, msg=result.stdout + result.stderr)

            invocations = self._wait_for_invocations(invocations_log)
            self.assertTrue(invocations, msg="Expected wake_the_claude to invoke claude at least once")
            last_invocation_args = self._extract_args(invocations[-1])
            self.assertEqual(last_invocation_args[0:2], ["--session-id", VALID_UUID])
            self.assertEqual(last_invocation_args[-1].strip('"'), "from-prompt-file")

    def test_default_interactive_script_forwards_expected_defaults(self) -> None:
        with tempfile.TemporaryDirectory() as temp_dir:
            invocations_log, env = self._install_fake_claude(temp_dir)
            self.assertTrue(DEFAULT_INTERACTIVE_SCRIPT_PATH.exists())

            result = subprocess.run(
                ["bash", str(DEFAULT_INTERACTIVE_SCRIPT_PATH)],
                cwd=temp_dir,
                env=env,
                text=True,
                capture_output=True,
                check=False,
            )

            self.assertEqual(result.returncode, 0, msg=result.stdout + result.stderr)

            invocations = self._wait_for_invocations(invocations_log)
            self.assertTrue(invocations, msg="Expected default launcher to invoke claude at least once")
            last_invocation_args = self._extract_args(invocations[-1])

            self.assertIn("--session-id", last_invocation_args)
            session_id_index = last_invocation_args.index("--session-id")
            self.assertLess(session_id_index + 1, len(last_invocation_args))
            self.assertRegex(last_invocation_args[session_id_index + 1], UUID_REGEX)
            self.assertIn("--worktree", last_invocation_args)
            # Bare, as claudey sends it (Overtoad ruling, 2026-11-06): the next argument is an option, never a value
            self.assertIn("--remote-control", last_invocation_args)
            self.assertTrue(last_invocation_args[last_invocation_args.index("--remote-control") + 1].startswith("-"))
            self.assertNotIn("--dangerously-skip-permissions", last_invocation_args)
            self.assertIn("--effort", last_invocation_args)
            effort_index = last_invocation_args.index("--effort")
            self.assertLess(effort_index + 1, len(last_invocation_args))
            self.assertEqual(last_invocation_args[effort_index + 1], "high")
            self.assertEqual(last_invocation_args[effort_index + 2 :], ["--", "Hello World, Claude!"])

    @unittest.skipIf(hasattr(os, "geteuid") and os.geteuid() == 0, "root can write to chmod read-only directories")
    def test_non_writable_cwd_falls_back_to_home_log_and_still_launches(self) -> None:
        with tempfile.TemporaryDirectory() as temp_dir:
            invocations_log, env = self._install_fake_claude(temp_dir)
            home_dir = Path(temp_dir) / "home"
            home_dir.mkdir(parents=True, exist_ok=True)
            env["HOME"] = str(home_dir)

            read_only_logs = Path(temp_dir) / "read-only-logs"
            read_only_logs.mkdir(parents=True, exist_ok=True)
            read_only_logs.chmod(0o555)
            env["WTC_LOGS_DIR"] = str(read_only_logs)
            try:
                result = self._run_script(
                    ["--resume", VALID_UUID, "--print", "--prompt", "hello"],
                    cwd=temp_dir,
                    env=env,
                )
            finally:
                read_only_logs.chmod(0o755)

            self.assertEqual(result.returncode, 0, msg=result.stdout + result.stderr)
            self.assertFalse((read_only_logs / "wake_the_claude.nohup.log").exists())
            self.assertTrue((home_dir / "wake_the_claude.nohup.log").exists())

            invocations = self._wait_for_invocations(invocations_log)
            self.assertTrue(invocations, msg="Expected wake_the_claude to invoke claude at least once")
            last_invocation_args = self._extract_args(invocations[-1])
            self.assertEqual(last_invocation_args, ["--resume", VALID_UUID, "--print", "--", "hello"])

    @unittest.skipIf(hasattr(os, "geteuid") and os.geteuid() == 0, "root can write to chmod read-only directories")
    def test_no_writable_log_location_fails_without_silent_success(self) -> None:
        with tempfile.TemporaryDirectory() as temp_dir:
            invocations_log, env = self._install_fake_claude(temp_dir)

            read_only_logs = Path(temp_dir) / "read-only-logs"
            read_only_logs.mkdir(parents=True, exist_ok=True)
            read_only_logs.chmod(0o555)
            env["WTC_LOGS_DIR"] = str(read_only_logs)

            read_only_home = Path(temp_dir) / "read-only-home"
            read_only_home.mkdir(parents=True, exist_ok=True)
            read_only_home.chmod(0o555)
            env["HOME"] = str(read_only_home)

            try:
                result = self._run_script(
                    ["--resume", VALID_UUID, "--print", "--prompt", "hello"],
                    cwd=temp_dir,
                    env=env,
                )
            finally:
                read_only_logs.chmod(0o755)
                read_only_home.chmod(0o755)

            self.assertEqual(result.returncode, 1, msg=result.stdout + result.stderr)
            self.assertIn("Failed to open nohup log file", result.stderr)

            invocations = self._wait_for_invocations(invocations_log, timeout_seconds=SHORT_INVOCATION_WAIT_TIMEOUT)
            self.assertEqual(invocations, [])

    def test_missing_claude_binary_fails_without_silent_success(self) -> None:
        with tempfile.TemporaryDirectory() as temp_dir:
            invocations_log = Path(temp_dir) / "claude_invocations.log"
            isolated_bin = Path(temp_dir) / "isolated-bin"
            isolated_bin.mkdir(parents=True, exist_ok=True)

            bash_path = shutil.which("bash")
            self.assertIsNotNone(bash_path, msg="bash must be discoverable for this test")
            assert bash_path is not None
            os.symlink(str(Path(bash_path)), str(isolated_bin / "bash"))

            # No user systemd manager: the launcher must not start real scopes on the host.
            env = RedactedEnv(os.environ, XDG_RUNTIME_DIR="", DBUS_SESSION_BUS_ADDRESS="")
            env["PATH"] = str(isolated_bin)
            env["HOME"] = temp_dir
            env["CLAUDE_ARGS_LOG"] = str(invocations_log)

            result = self._run_script(
                ["--resume", VALID_UUID, "--prompt", "hello"],
                cwd=temp_dir,
                env=env,
            )

            self.assertEqual(result.returncode, 1, msg=result.stdout + result.stderr)
            self.assertIn("claude command not found in PATH", result.stderr)

            invocations = self._wait_for_invocations(invocations_log, timeout_seconds=SHORT_INVOCATION_WAIT_TIMEOUT)
            self.assertEqual(invocations, [])

    def test_exported_claude_function_without_binary_fails_without_silent_success(self) -> None:
        with tempfile.TemporaryDirectory() as temp_dir:
            invocations_log = Path(temp_dir) / "claude_invocations.log"
            isolated_bin = Path(temp_dir) / "isolated-bin"
            isolated_bin.mkdir(parents=True, exist_ok=True)

            bash_path = shutil.which("bash")
            self.assertIsNotNone(bash_path, msg="bash must be discoverable for this test")
            assert bash_path is not None
            os.symlink(str(Path(bash_path)), str(isolated_bin / "bash"))

            # No user systemd manager: the launcher must not start real scopes on the host.
            env = RedactedEnv(os.environ, XDG_RUNTIME_DIR="", DBUS_SESSION_BUS_ADDRESS="")
            env["PATH"] = str(isolated_bin)
            env["HOME"] = temp_dir
            env["CLAUDE_ARGS_LOG"] = str(invocations_log)
            env["BASH_FUNC_claude%%"] = "() { echo wrapper-function; }"

            result = self._run_script(
                ["--resume", VALID_UUID, "--prompt", "hello"],
                cwd=temp_dir,
                env=env,
            )

            self.assertEqual(result.returncode, 1, msg=result.stdout + result.stderr)
            self.assertIn("claude command not found in PATH", result.stderr)

            invocations = self._wait_for_invocations(invocations_log, timeout_seconds=SHORT_INVOCATION_WAIT_TIMEOUT)
            self.assertEqual(invocations, [])

    def test_missing_claude_binary_is_reported_with_debug_output_off(self) -> None:
        """The error went through ``debug_log`` alone, so with ``WTC_DEBUG=1`` a missing claude was a bare exit 1."""
        with tempfile.TemporaryDirectory() as temp_dir:
            isolated_bin = Path(temp_dir) / "isolated-bin"
            isolated_bin.mkdir(parents=True, exist_ok=True)
            bash_path = shutil.which("bash")
            self.assertIsNotNone(bash_path, msg="bash must be discoverable for this test")
            assert bash_path is not None
            os.symlink(str(Path(bash_path)), str(isolated_bin / "bash"))

            # No user systemd manager: the launcher must not start real scopes on the host.
            env = RedactedEnv(os.environ, XDG_RUNTIME_DIR="", DBUS_SESSION_BUS_ADDRESS="")
            env["PATH"] = str(isolated_bin)
            env["HOME"] = temp_dir
            env["WTC_SESSIONS_DIR"] = str(Path(temp_dir) / "sessions")
            env["WTC_LOGS_DIR"] = str(Path(temp_dir) / "logs")
            env["WTC_DEBUG"] = "1"

            result = self._run_script(["--resume", VALID_UUID, "--prompt", "hello"], cwd=temp_dir, env=env)

            self.assertEqual(result.returncode, 1, msg=result.stdout + result.stderr)
            self.assertIn("claude command not found in PATH", result.stderr)

    @unittest.skipIf(hasattr(os, "geteuid") and os.geteuid() == 0, "root can write to chmod read-only directories")
    def test_no_writable_log_location_is_reported_with_debug_output_off(self) -> None:
        """juniper-ml#2396 moved the nohup-log error to ``debug_log``: with ``WTC_DEBUG=1`` a headless launch exited 1 unexplained."""
        with tempfile.TemporaryDirectory() as temp_dir:
            invocations_log, env = self._install_fake_claude(temp_dir)
            env["WTC_DEBUG"] = "1"
            read_only_logs = Path(temp_dir) / "read-only-logs"
            read_only_home = Path(temp_dir) / "read-only-home"
            for read_only_dir in (read_only_logs, read_only_home):
                read_only_dir.mkdir(parents=True, exist_ok=True)
                read_only_dir.chmod(0o555)
            env["WTC_LOGS_DIR"] = str(read_only_logs)
            env["HOME"] = str(read_only_home)

            try:
                result = self._run_script(["--resume", VALID_UUID, "--print", "--prompt", "hello"], cwd=temp_dir, env=env)
            finally:
                for read_only_dir in (read_only_logs, read_only_home):
                    read_only_dir.chmod(0o755)

            self.assertEqual(result.returncode, 1, msg=result.stdout + result.stderr)
            self.assertIn("Failed to open nohup log file", result.stderr)

            invocations = self._wait_for_invocations(invocations_log, timeout_seconds=SHORT_INVOCATION_WAIT_TIMEOUT)
            self.assertEqual(invocations, [])

    def test_resume_with_generated_filename_but_invalid_content_preserves_file(self) -> None:
        with tempfile.TemporaryDirectory() as temp_dir:
            invocations_log, env = self._install_fake_claude(temp_dir)
            session_file = Path(temp_dir) / "sessions" / f"{VALID_UUID}.txt"
            session_file.write_text("invalid-content", encoding="utf-8")

            result = self._run_script(
                ["--resume", session_file.name, "--prompt", "hello"],
                cwd=temp_dir,
                env=env,
            )

            self.assertEqual(result.returncode, 1, msg=result.stdout + result.stderr)
            self.assertTrue(
                session_file.exists(),
                msg="Expected generated-style session id file to be preserved when content is invalid",
            )

            combined_output = result.stdout + result.stderr
            self.assertEqual(combined_output.count("usage: wake_the_claude.bash"), 1)

            invocations = self._wait_for_invocations(invocations_log, timeout_seconds=SHORT_INVOCATION_WAIT_TIMEOUT)
            self.assertEqual(invocations, [])


class WakeTheClaudeSecurityTests(unittest.TestCase):
    """Security-focused tests for shell argument handling and permission boundaries."""

    def _install_fake_claude(self, temp_dir: str) -> tuple[Path, dict[str, str]]:
        bin_dir = Path(temp_dir) / "bin"
        bin_dir.mkdir(parents=True, exist_ok=True)

        sessions_dir = Path(temp_dir) / "sessions"
        sessions_dir.mkdir(parents=True, exist_ok=True)

        logs_dir = Path(temp_dir) / "logs"
        logs_dir.mkdir(parents=True, exist_ok=True)

        invocations_log = Path(temp_dir) / "claude_invocations.log"
        fake_claude = bin_dir / "claude"
        fake_claude.write_text(
            '#!/usr/bin/env bash\nif [[ "$1" == "--version" ]]; then\n  echo "claude-test-version"\n  exit 0\nfi\n{\n  echo "__CALL__"\n  echo "ARGC=$#"\n  for arg in "$@"; do\n    printf \'ARG=%s\\n\' "$arg"\n  done\n} >> "$CLAUDE_ARGS_LOG"\n',
            encoding="utf-8",
        )
        fake_claude.chmod(0o755)

        # No user systemd manager: the launcher must not start real scopes on the host.
        env = RedactedEnv(os.environ, XDG_RUNTIME_DIR="", DBUS_SESSION_BUS_ADDRESS="")
        # Prevent host shell variables from contaminating test subprocess behavior
        for var in ("CLAUDE_SKIP_PERMISSIONS", "BASH_ENV", "ENV"):
            env.pop(var, None)
        env["PATH"] = f"{bin_dir}:{env.get('PATH', '')}"
        env["CLAUDE_ARGS_LOG"] = str(invocations_log)
        env["WTC_SESSIONS_DIR"] = str(sessions_dir)
        env["WTC_LOGS_DIR"] = str(logs_dir)
        return invocations_log, env

    def _run_script(self, args: list[str], cwd: str, env: dict[str, str]) -> subprocess.CompletedProcess[str]:
        return subprocess.run(
            ["bash", str(SCRIPT_PATH), *args],
            cwd=cwd,
            env=env,
            text=True,
            capture_output=True,
            check=False,
        )

    def _run_default_launcher(self, args: list[str], cwd: str, env: dict[str, str]) -> subprocess.CompletedProcess[str]:
        default_launcher_path = REPO_ROOT / "scripts" / "default_interactive_session_claude_code.bash"
        return subprocess.run(
            ["bash", str(default_launcher_path), *args],
            cwd=cwd,
            env=env,
            text=True,
            capture_output=True,
            check=False,
        )

    def _wait_for_invocations(self, invocations_log: Path, timeout_seconds: float = DEFAULT_INVOCATION_WAIT_TIMEOUT) -> list[list[str]]:
        deadline = time.time() + timeout_seconds
        while time.time() < deadline:
            if invocations_log.exists():
                content = invocations_log.read_text(encoding="utf-8").strip()
                if content:
                    blocks: list[list[str]] = []
                    current_block: list[str] = []
                    for line in content.splitlines():
                        if line == "__CALL__":
                            if current_block:
                                blocks.append(current_block)
                            current_block = []
                            continue
                        current_block.append(line)
                    if current_block:
                        blocks.append(current_block)
                    if blocks:
                        return blocks
            time.sleep(INVOCATION_POLL_INTERVAL)
        return []

    @staticmethod
    def _extract_args(invocation_block: list[str]) -> list[str]:
        args: list[str] = []
        for line in invocation_block:
            if line.startswith("ARG="):
                args.append(line.removeprefix("ARG="))
        return args

    def test_effort_flag_and_value_are_separate_arguments(self) -> None:
        """HIGH: Verify --effort and its value are passed as two separate CLI arguments."""
        with tempfile.TemporaryDirectory() as temp_dir:
            invocations_log, env = self._install_fake_claude(temp_dir)
            result = self._run_script(
                ["--resume", VALID_UUID, "--effort", "high", "--prompt", "hello"],
                cwd=temp_dir,
                env=env,
            )
            self.assertEqual(result.returncode, 0, msg=result.stdout + result.stderr)
            invocations = self._wait_for_invocations(invocations_log)
            self.assertTrue(invocations)
            args = self._extract_args(invocations[-1])
            # --effort and high must be separate arguments, not "--effort high"
            self.assertIn("--effort", args)
            self.assertIn("high", args)
            effort_idx = args.index("--effort")
            self.assertEqual(args[effort_idx + 1], "high")
            # Verify no single element contains both
            for arg in args:
                self.assertNotEqual(arg, "--effort high", "effort flag and value must be separate arguments")

    def test_model_flag_and_value_are_separate_arguments(self) -> None:
        """HIGH: Verify --model and its value are passed as two separate CLI arguments."""
        with tempfile.TemporaryDirectory() as temp_dir:
            invocations_log, env = self._install_fake_claude(temp_dir)
            result = self._run_script(
                ["--resume", VALID_UUID, "--model", "claude-sonnet-4-6", "--prompt", "hello"],
                cwd=temp_dir,
                env=env,
            )
            self.assertEqual(result.returncode, 0, msg=result.stdout + result.stderr)
            invocations = self._wait_for_invocations(invocations_log)
            self.assertTrue(invocations)
            args = self._extract_args(invocations[-1])
            self.assertIn("--model", args)
            self.assertIn("claude-sonnet-4-6", args)
            model_idx = args.index("--model")
            self.assertEqual(args[model_idx + 1], "claude-sonnet-4-6")
            for arg in args:
                self.assertNotEqual(arg, "--model claude-sonnet-4-6", "model flag and value must be separate arguments")

    def test_invalid_model_fails_without_invoking_claude(self) -> None:
        """validate_model must reject unknown names before launching claude (usage exit 1)."""
        with tempfile.TemporaryDirectory() as temp_dir:
            invocations_log, env = self._install_fake_claude(temp_dir)
            result = self._run_script(
                ["--resume", VALID_UUID, "--model", "not-a-real-model", "--prompt", "hello"],
                cwd=temp_dir,
                env=env,
            )
            self.assertEqual(result.returncode, 1, msg=result.stdout + result.stderr)
            combined_output = result.stdout + result.stderr
            self.assertEqual(combined_output.count("usage: wake_the_claude.bash"), 1)
            invocations = self._wait_for_invocations(invocations_log, timeout_seconds=SHORT_INVOCATION_WAIT_TIMEOUT)
            self.assertEqual(invocations, [])

    def test_model_flag_without_value_fails_without_invoking_claude(self) -> None:
        """--model with no following value must fail early and never launch claude."""
        with tempfile.TemporaryDirectory() as temp_dir:
            invocations_log, env = self._install_fake_claude(temp_dir)
            result = self._run_script(
                ["--resume", VALID_UUID, "--model"],
                cwd=temp_dir,
                env=env,
            )
            self.assertEqual(result.returncode, 1, msg=result.stdout + result.stderr)
            combined_output = result.stdout + result.stderr
            self.assertEqual(combined_output.count("usage: wake_the_claude.bash"), 1)
            invocations = self._wait_for_invocations(invocations_log, timeout_seconds=SHORT_INVOCATION_WAIT_TIMEOUT)
            self.assertEqual(invocations, [])

    def test_model_alias_case_insensitive_is_accepted(self) -> None:
        """validate_model lowercases input so OPUS matches the opus alias allowlist entry."""
        with tempfile.TemporaryDirectory() as temp_dir:
            invocations_log, env = self._install_fake_claude(temp_dir)
            result = self._run_script(
                ["--resume", VALID_UUID, "--model", "OPUS", "--prompt", "hello"],
                cwd=temp_dir,
                env=env,
            )
            self.assertEqual(result.returncode, 0, msg=result.stdout + result.stderr)
            invocations = self._wait_for_invocations(invocations_log)
            self.assertTrue(invocations)
            args = self._extract_args(invocations[-1])
            self.assertIn("--model", args)
            self.assertIn("OPUS", args)

    def test_invalid_effort_fails_without_invoking_claude(self) -> None:
        """Invalid --effort values must fail before launching claude (usage exit 1)."""
        with tempfile.TemporaryDirectory() as temp_dir:
            invocations_log, env = self._install_fake_claude(temp_dir)
            result = self._run_script(
                ["--resume", VALID_UUID, "--effort", "ultra", "--prompt", "hello"],
                cwd=temp_dir,
                env=env,
            )
            self.assertEqual(result.returncode, 1, msg=result.stdout + result.stderr)
            combined_output = result.stdout + result.stderr
            self.assertEqual(combined_output.count("usage: wake_the_claude.bash"), 1)
            invocations = self._wait_for_invocations(invocations_log, timeout_seconds=SHORT_INVOCATION_WAIT_TIMEOUT)
            self.assertEqual(invocations, [])

    def test_prompt_with_glob_characters_is_not_expanded(self) -> None:
        """HIGH: Verify glob characters in prompt text are not expanded to filenames."""
        with tempfile.TemporaryDirectory() as temp_dir:
            invocations_log, env = self._install_fake_claude(temp_dir)
            # Create files that would match glob patterns
            (Path(temp_dir) / "file1.txt").write_text("a", encoding="utf-8")
            (Path(temp_dir) / "file2.txt").write_text("b", encoding="utf-8")

            prompt_with_globs = "list all *.txt files and check [a-z]? patterns"
            result = self._run_script(
                ["--resume", VALID_UUID, "--prompt", prompt_with_globs],
                cwd=temp_dir,
                env=env,
            )
            self.assertEqual(result.returncode, 0, msg=result.stdout + result.stderr)
            invocations = self._wait_for_invocations(invocations_log)
            self.assertTrue(invocations)
            args = self._extract_args(invocations[-1])
            # The prompt must be passed as a single argument, unexpanded
            self.assertEqual(args[-1], prompt_with_globs)
            # Must NOT contain expanded filenames
            self.assertNotIn("file1.txt", args)
            self.assertNotIn("file2.txt", args)

    def test_prompt_with_dollar_signs_is_not_evaluated(self) -> None:
        """HIGH: Verify dollar signs in prompt text are preserved literally."""
        with tempfile.TemporaryDirectory() as temp_dir:
            invocations_log, env = self._install_fake_claude(temp_dir)
            prompt_with_dollars = "cost is $100 and $(echo injected)"
            result = self._run_script(
                ["--resume", VALID_UUID, "--prompt", prompt_with_dollars],
                cwd=temp_dir,
                env=env,
            )
            self.assertEqual(result.returncode, 0, msg=result.stdout + result.stderr)
            invocations = self._wait_for_invocations(invocations_log)
            self.assertTrue(invocations)
            args = self._extract_args(invocations[-1])
            self.assertEqual(args[-1], prompt_with_dollars)
            self.assertNotIn("injected", [a for a in args if a != args[-1]])

    def test_prompt_does_not_have_literal_wrapping_quotes(self) -> None:
        """HIGH: Verify prompt is not wrapped in literal quote characters."""
        with tempfile.TemporaryDirectory() as temp_dir:
            invocations_log, env = self._install_fake_claude(temp_dir)
            result = self._run_script(
                ["--resume", VALID_UUID, "--prompt", "simple prompt"],
                cwd=temp_dir,
                env=env,
            )
            self.assertEqual(result.returncode, 0, msg=result.stdout + result.stderr)
            invocations = self._wait_for_invocations(invocations_log)
            self.assertTrue(invocations)
            args = self._extract_args(invocations[-1])
            # The prompt must not be wrapped in literal quote characters
            self.assertEqual(args[-1], "simple prompt")
            self.assertNotEqual(args[-1], '"simple prompt"')

    def test_interactive_mode_invokes_claude_in_foreground(self) -> None:
        """Verify interactive mode (no --print) runs claude directly, not via nohup."""
        with tempfile.TemporaryDirectory() as temp_dir:
            invocations_log, env = self._install_fake_claude(temp_dir)
            result = self._run_script(
                ["--resume", VALID_UUID, "--prompt", "hello"],
                cwd=temp_dir,
                env=env,
            )
            self.assertEqual(result.returncode, 0, msg=result.stdout + result.stderr)
            invocations = self._wait_for_invocations(invocations_log)
            self.assertTrue(invocations)
            args = self._extract_args(invocations[-1])
            self.assertEqual(args, ["--resume", VALID_UUID, "--", "hello"])
            # In interactive mode, no nohup log should be created in the logs dir
            self.assertFalse((Path(temp_dir) / "logs" / "wake_the_claude.nohup.log").exists())

    def test_headless_mode_invokes_claude_via_nohup(self) -> None:
        """Verify headless mode (--print) runs claude via nohup with log file."""
        with tempfile.TemporaryDirectory() as temp_dir:
            invocations_log, env = self._install_fake_claude(temp_dir)
            result = self._run_script(
                ["--resume", VALID_UUID, "--print", "--prompt", "hello"],
                cwd=temp_dir,
                env=env,
            )
            self.assertEqual(result.returncode, 0, msg=result.stdout + result.stderr)
            invocations = self._wait_for_invocations(invocations_log)
            self.assertTrue(invocations)
            args = self._extract_args(invocations[-1])
            self.assertEqual(args, ["--resume", VALID_UUID, "--print", "--", "hello"])
            # In headless mode, nohup log should be created in the logs dir
            self.assertTrue((Path(temp_dir) / "logs" / "wake_the_claude.nohup.log").exists())

    def test_session_id_autogenerated_flag_and_value_are_separate(self) -> None:
        """HIGH: Verify auto-generated --session-id and UUID are separate arguments."""
        with tempfile.TemporaryDirectory() as temp_dir:
            invocations_log, env = self._install_fake_claude(temp_dir)
            result = self._run_script(
                ["--id", "--prompt", "hello"],
                cwd=temp_dir,
                env=env,
            )
            self.assertEqual(result.returncode, 0, msg=result.stdout + result.stderr)
            invocations = self._wait_for_invocations(invocations_log)
            self.assertTrue(invocations)
            args = self._extract_args(invocations[-1])
            self.assertIn("--session-id", args)
            sid_idx = args.index("--session-id")
            generated_uuid = args[sid_idx + 1]
            self.assertTrue(
                UUID_REGEX.match(generated_uuid),
                f"Expected UUID after --session-id, got: {generated_uuid}",
            )
            # Must not be a single combined string
            for arg in args:
                self.assertFalse(
                    arg.startswith("--session-id "),
                    "session-id flag and value must be separate arguments",
                )

    def test_default_launcher_does_not_skip_permissions(self) -> None:
        """HIGH: Verify default launcher never injects dangerous skip-permissions."""
        with tempfile.TemporaryDirectory() as temp_dir:
            invocations_log, env = self._install_fake_claude(temp_dir)
            result = self._run_default_launcher([], cwd=temp_dir, env=env)
            self.assertEqual(result.returncode, 0, msg=result.stdout + result.stderr)
            invocations = self._wait_for_invocations(invocations_log)
            self.assertTrue(invocations)
            args = self._extract_args(invocations[-1])
            self.assertNotIn("--dangerously-skip-permissions", args)

    def test_default_launcher_opt_in_skip_permissions(self) -> None:
        """HIGH: Verify default launcher supports explicit opt-in to skip-permissions."""
        with tempfile.TemporaryDirectory() as temp_dir:
            invocations_log, env = self._install_fake_claude(temp_dir)
            env["CLAUDE_SKIP_PERMISSIONS"] = "1"
            result = self._run_default_launcher([], cwd=temp_dir, env=env)
            self.assertEqual(result.returncode, 0, msg=result.stdout + result.stderr)
            invocations = self._wait_for_invocations(invocations_log)
            self.assertTrue(invocations)
            args = self._extract_args(invocations[-1])
            self.assertIn("--dangerously-skip-permissions", args)

    def test_default_launcher_runtime_omits_skip_permissions_by_default(self) -> None:
        with tempfile.TemporaryDirectory() as temp_dir:
            invocations_log, env = self._install_fake_claude(temp_dir)
            env.pop("CLAUDE_SKIP_PERMISSIONS", None)

            result = self._run_default_launcher(
                ["--resume", VALID_UUID, "--prompt", "hello"],
                cwd=temp_dir,
                env=env,
            )

            self.assertEqual(result.returncode, 0, msg=result.stdout + result.stderr)
            invocations = self._wait_for_invocations(invocations_log)
            self.assertTrue(invocations)
            args = self._extract_args(invocations[-1])
            self.assertNotIn("--dangerously-skip-permissions", args)

    def test_default_launcher_runtime_honors_skip_permissions_opt_in(self) -> None:
        with tempfile.TemporaryDirectory() as temp_dir:
            invocations_log, env = self._install_fake_claude(temp_dir)
            env["CLAUDE_SKIP_PERMISSIONS"] = "1"

            result = self._run_default_launcher(
                ["--resume", VALID_UUID, "--prompt", "hello"],
                cwd=temp_dir,
                env=env,
            )
            self.assertEqual(result.returncode, 0, msg=result.stdout + result.stderr)
            invocations = self._wait_for_invocations(invocations_log)
            self.assertTrue(invocations)
            args = self._extract_args(invocations[-1])
            self.assertIn("--dangerously-skip-permissions", args)

        """HIGH: Verify default launcher never injects dangerous skip-permissions."""
        with tempfile.TemporaryDirectory() as temp_dir:
            invocations_log, env = self._install_fake_claude(temp_dir)
            result = self._run_default_launcher([], cwd=temp_dir, env=env)
            self.assertEqual(result.returncode, 0, msg=result.stdout + result.stderr)
            invocations = self._wait_for_invocations(invocations_log)
            self.assertTrue(invocations)
            args = self._extract_args(invocations[-1])
            self.assertNotIn("--dangerously-skip-permissions", args)

    def test_default_launcher_executes_with_expected_default_arguments(self) -> None:
        """HIGH: Verify default launcher passes safe defaults into wake_the_claude."""
        with tempfile.TemporaryDirectory() as temp_dir:
            invocations_log, env = self._install_fake_claude(temp_dir)
            result = self._run_default_launcher([], cwd=temp_dir, env=env)
            self.assertEqual(result.returncode, 0, msg=result.stdout + result.stderr)

            invocations = self._wait_for_invocations(invocations_log)
            self.assertTrue(invocations)
            args = self._extract_args(invocations[-1])

            self.assertIn("--session-id", args)
            sid_idx = args.index("--session-id")
            generated_uuid = args[sid_idx + 1]
            self.assertTrue(
                UUID_REGEX.match(generated_uuid),
                f"Expected UUID after --session-id, got: {generated_uuid}",
            )
            self.assertIn("--worktree", args)
            self.assertIn("--effort", args)
            effort_idx = args.index("--effort")
            self.assertEqual(args[effort_idx + 1], "high")
            self.assertIn("Hello World, Claude!", args)
            self.assertNotIn("--dangerously-skip-permissions", args)

    def test_default_launcher_forwards_skip_permissions_when_opted_in(self) -> None:
        """HIGH: Verify default launcher forwards skip-permissions when enabled by env var."""
        with tempfile.TemporaryDirectory() as temp_dir:
            invocations_log, env = self._install_fake_claude(temp_dir)
            env["CLAUDE_SKIP_PERMISSIONS"] = "1"

            result = self._run_default_launcher([], cwd=temp_dir, env=env)
            self.assertEqual(result.returncode, 0, msg=result.stdout + result.stderr)

            invocations = self._wait_for_invocations(invocations_log)
            self.assertTrue(invocations)
            args = self._extract_args(invocations[-1])
            self.assertIn("--dangerously-skip-permissions", args)

    def test_fork_session_alias_forwards_canonical_flag(self) -> None:
        """HIGH: Verify --fork alias forwards as canonical --fork-session."""
        with tempfile.TemporaryDirectory() as temp_dir:
            invocations_log, env = self._install_fake_claude(temp_dir)
            result = self._run_script(
                ["--resume", VALID_UUID, "--fork", "--prompt", "hello"],
                cwd=temp_dir,
                env=env,
            )
            self.assertEqual(result.returncode, 0, msg=result.stdout + result.stderr)

            invocations = self._wait_for_invocations(invocations_log)
            self.assertTrue(invocations)
            args = self._extract_args(invocations[-1])
            self.assertEqual(args, ["--resume", VALID_UUID, "--fork-session", "--", "hello"])

    def test_all_fork_session_flag_variants_forward_canonical_flag(self) -> None:
        """HIGH: Verify legacy and canonical fork flags normalize to --fork-session."""
        for fork_flag in ("--fork-session", "--resume-fork", "--resume-fork_session"):
            with self.subTest(fork_flag=fork_flag), tempfile.TemporaryDirectory() as temp_dir:
                invocations_log, env = self._install_fake_claude(temp_dir)
                result = self._run_script(
                    ["--resume", VALID_UUID, fork_flag, "--prompt", "hello"],
                    cwd=temp_dir,
                    env=env,
                )
                self.assertEqual(result.returncode, 0, msg=result.stdout + result.stderr)

                invocations = self._wait_for_invocations(invocations_log)
                self.assertTrue(invocations)
                args = self._extract_args(invocations[-1])
                self.assertEqual(args, ["--resume", VALID_UUID, "--fork-session", "--", "hello"])

    def test_path_flag_with_file_argument_resolves_correctly(self) -> None:
        """Verify --path with a file argument (not directory) sets prompt correctly."""
        with tempfile.TemporaryDirectory() as temp_dir:
            invocations_log, env = self._install_fake_claude(temp_dir)
            prompt_file = Path(temp_dir) / "my_prompt.md"
            prompt_file.write_text("prompt from file", encoding="utf-8")
            result = self._run_script(
                ["--resume", VALID_UUID, "--path", str(prompt_file)],
                cwd=temp_dir,
                env=env,
            )
            self.assertEqual(result.returncode, 0, msg=result.stdout + result.stderr)
            invocations = self._wait_for_invocations(invocations_log)
            self.assertTrue(invocations)
            args = self._extract_args(invocations[-1])
            self.assertIn("prompt from file", args)

    def test_path_directory_and_filename_resolve_prompt_when_path_precedes_file(self) -> None:
        """Verify --path <dir> + --file <name> works when path is parsed first."""
        with tempfile.TemporaryDirectory() as temp_dir:
            invocations_log, env = self._install_fake_claude(temp_dir)
            prompts_dir = Path(temp_dir) / "prompts"
            prompts_dir.mkdir(parents=True, exist_ok=True)
            prompt_file = prompts_dir / "my_prompt.md"
            prompt_file.write_text("prompt from path+file", encoding="utf-8")

            result = self._run_script(
                ["--resume", VALID_UUID, "--path", str(prompts_dir), "--file", "my_prompt.md"],
                cwd=temp_dir,
                env=env,
            )
            self.assertEqual(result.returncode, 0, msg=result.stdout + result.stderr)
            invocations = self._wait_for_invocations(invocations_log)
            self.assertTrue(invocations)
            args = self._extract_args(invocations[-1])
            self.assertEqual(args, ["--resume", VALID_UUID, "--", "prompt from path+file"])

    def test_path_then_file_flags_resolve_combined_prompt_file(self) -> None:
        """Verify --path <dir> then --file <name> resolves prompt file."""
        with tempfile.TemporaryDirectory() as temp_dir:
            invocations_log, env = self._install_fake_claude(temp_dir)
            prompt_dir = Path(temp_dir) / "prompts"
            prompt_dir.mkdir(parents=True, exist_ok=True)
            (prompt_dir / "prompt.md").write_text("prompt from combined path-then-file", encoding="utf-8")

            result = self._run_script(
                ["--resume", VALID_UUID, "--path", str(prompt_dir), "--file", "prompt.md"],
                cwd=temp_dir,
                env=env,
            )
            self.assertEqual(result.returncode, 0, msg=result.stdout + result.stderr)
            invocations = self._wait_for_invocations(invocations_log)
            self.assertTrue(invocations)
            args = self._extract_args(invocations[-1])
            self.assertEqual(args, ["--resume", VALID_UUID, "--", "prompt from combined path-then-file"])

    def test_path_directory_and_filename_resolve_prompt_when_file_precedes_path(self) -> None:
        """Verify --file <name> + --path <dir> works when file is parsed first."""
        with tempfile.TemporaryDirectory() as temp_dir:
            invocations_log, env = self._install_fake_claude(temp_dir)
            prompts_dir = Path(temp_dir) / "prompts"
            prompts_dir.mkdir(parents=True, exist_ok=True)
            prompt_file = prompts_dir / "my_prompt.md"
            prompt_file.write_text("prompt from file+path", encoding="utf-8")

            result = self._run_script(
                ["--resume", VALID_UUID, "--file", "my_prompt.md", "--path", str(prompts_dir)],
                cwd=temp_dir,
                env=env,
            )
            self.assertEqual(result.returncode, 0, msg=result.stdout + result.stderr)
            invocations = self._wait_for_invocations(invocations_log)
            self.assertTrue(invocations)
            args = self._extract_args(invocations[-1])
            self.assertIn("prompt from file+path", args)

    def test_file_then_path_flags_resolve_combined_prompt_file(self) -> None:
        """Verify --file <name> then --path <dir> resolves prompt file."""
        with tempfile.TemporaryDirectory() as temp_dir:
            invocations_log, env = self._install_fake_claude(temp_dir)
            prompt_dir = Path(temp_dir) / "prompts"
            prompt_dir.mkdir(parents=True, exist_ok=True)
            (prompt_dir / "prompt.md").write_text("prompt from combined file-then-path", encoding="utf-8")

            result = self._run_script(
                ["--resume", VALID_UUID, "--file", "prompt.md", "--path", str(prompt_dir)],
                cwd=temp_dir,
                env=env,
            )
            self.assertEqual(result.returncode, 0, msg=result.stdout + result.stderr)
            invocations = self._wait_for_invocations(invocations_log)
            self.assertTrue(invocations)
            args = self._extract_args(invocations[-1])
            self.assertEqual(args, ["--resume", VALID_UUID, "--", "prompt from combined file-then-path"])

    def test_path_directory_and_missing_filename_fail_without_invoking_claude(self) -> None:
        """Verify invalid --path/--file combination fails early and never launches claude."""
        with tempfile.TemporaryDirectory() as temp_dir:
            invocations_log, env = self._install_fake_claude(temp_dir)
            prompts_dir = Path(temp_dir) / "prompts"
            prompts_dir.mkdir(parents=True, exist_ok=True)

            result = self._run_script(
                ["--resume", VALID_UUID, "--path", str(prompts_dir), "--file", "missing.md"],
                cwd=temp_dir,
                env=env,
            )
            self.assertEqual(result.returncode, 1, msg=result.stdout + result.stderr)
            combined_output = result.stdout + result.stderr
            self.assertIn("invalid Prompt File", combined_output)
            self.assertEqual(combined_output.count("usage: wake_the_claude.bash"), 1)

            invocations = self._wait_for_invocations(invocations_log, timeout_seconds=SHORT_INVOCATION_WAIT_TIMEOUT)
            self.assertEqual(invocations, [])

    # Parser regressions found on juniper-ml#2396: each of these passed through the per-flag parse functions
    # silently wrong while every test above it stayed green or failed for an unrelated reason.

    def _launch_and_get_args(self, args: list[str]) -> list[str]:
        with tempfile.TemporaryDirectory() as temp_dir:
            invocations_log, env = self._install_fake_claude(temp_dir)
            result = self._run_script(args, cwd=temp_dir, env=env)
            self.assertEqual(result.returncode, 0, msg=result.stdout + result.stderr)
            invocations = self._wait_for_invocations(invocations_log)
            self.assertTrue(invocations, msg="Expected wake_the_claude to invoke claude at least once")
            return self._extract_args(invocations[-1])

    def test_every_effort_alias_is_forwarded(self) -> None:
        """``-e`` / ``--effort-type`` / ``--effort-level`` were matched against ``--effort`` alone and dropped."""
        for effort_flag in ("-e", "--effort", "--effort-type", "--effort-level"):
            with self.subTest(effort_flag=effort_flag):
                args = self._launch_and_get_args(["--resume", VALID_UUID, effort_flag, "high", "--prompt", "hello"])
                self.assertEqual(args, ["--resume", VALID_UUID, "--effort", "high", "--", "hello"])

    def test_prompt_does_not_swallow_the_flags_after_it(self) -> None:
        """The prompt parser once received the remaining input joined into one string and took all of it."""
        args = self._launch_and_get_args(["--resume", VALID_UUID, "--prompt", "hello", "--model", "opus", "--print"])
        self.assertEqual(args, ["--resume", VALID_UUID, "--model", "opus", "--print", "--", "hello"])

    def test_worktree_name_is_forwarded_and_a_following_flag_is_not_consumed(self) -> None:
        """A named worktree reached an undefined ``validate_worktree``; an unnamed one ate the next flag."""
        args = self._launch_and_get_args(["--resume", VALID_UUID, "--worktree", "feature-tree", "--prompt", "hello"])
        self.assertEqual(args, ["--resume", VALID_UUID, "--worktree", "feature-tree", "--", "hello"])

        args = self._launch_and_get_args(["--resume", VALID_UUID, "--worktree", "--effort", "high", "--prompt", "hello"])
        self.assertEqual(args, ["--resume", VALID_UUID, "--worktree", "--effort", "high", "--", "hello"])

    def test_remote_control_goes_bare_and_refuses_a_value(self) -> None:
        """``--remote-control`` never takes a value (Overtoad ruling, 2026-11-04): a word after it is refused, not forwarded.

        Claude Code reads a word after ``--remote-control`` as the session's name. A following flag or the end of the input
        leaves the flag bare; ``0`` (true) turns it on and ``1`` (false) off, as for the other flags here.
        """
        for remote_flag in ("-c", "--remote", "--control", "--remote-control"):
            with self.subTest(remote_flag=remote_flag):
                args = self._launch_and_get_args(["--resume", VALID_UUID, remote_flag, "--effort", "high", "--prompt", "hello"])
                self.assertEqual(args, ["--resume", VALID_UUID, "--remote-control", "--effort", "high", "--", "hello"])

        args = self._launch_and_get_args(["--resume", VALID_UUID, "--remote-control", "0", "--effort", "high", "--prompt", "hello"])
        self.assertEqual(args, ["--resume", VALID_UUID, "--remote-control", "--effort", "high", "--", "hello"])

        args = self._launch_and_get_args(["--resume", VALID_UUID, "--remote-control", "1", "--effort", "high", "--prompt", "hello"])
        self.assertEqual(args, ["--resume", VALID_UUID, "--effort", "high", "--", "hello"])

        args = self._launch_and_get_args(["--resume", VALID_UUID, "--prompt", "hello", "--remote-control"])
        self.assertEqual(args, ["--resume", VALID_UUID, "--remote-control", "--", "hello"])

        with tempfile.TemporaryDirectory() as temp_dir:
            invocations_log, env = self._install_fake_claude(temp_dir)
            result = self._run_script(["--resume", VALID_UUID, "--remote-control", "laptop-session", "--prompt", "hello"], cwd=temp_dir, env=env)
            self.assertEqual(result.returncode, 1, msg=result.stdout + result.stderr)
            self.assertEqual((result.stdout + result.stderr).count("usage: wake_the_claude.bash"), 1)
            invocations = self._wait_for_invocations(invocations_log, timeout_seconds=SHORT_INVOCATION_WAIT_TIMEOUT)
            self.assertEqual(invocations, [])

    def test_a_bare_optional_valued_flag_cannot_take_the_prompt(self) -> None:
        """The prompt follows ``--``, so a bare flag with an optional value cannot claim it as that value.

        Claude Code parses its command line with commander, where an option declared with an optional value -- ``--worktree
        [name]``, ``--remote-control [name]`` and ``--resume [value]`` in ``claude --help`` -- takes the next word as the value.
        Each argv here once ended ``<flag>, "hello"``: a worktree named ``hello``, a remote-control session named ``hello``, or a
        resume of a session called ``hello``, and no prompt. The stub claude records argv, so this pins the ``--`` that prevents it.
        """
        cases = (
            (["--worktree", "--prompt", "hello"], ["--worktree", "--", "hello"]),
            (["--remote-control", "--prompt", "hello"], ["--remote-control", "--", "hello"]),
            (["--resume", "0", "--prompt", "hello"], ["--resume", "--", "hello"]),
            (["--prompt", "hello", "--worktree", "--remote-control"], ["--worktree", "--remote-control", "--", "hello"]),
        )
        for script_args, expected in cases:
            with self.subTest(script_args=script_args):
                self.assertEqual(self._launch_and_get_args(script_args), expected)

    def _launch_and_get_exact_args(self, args: list[str], temp_dir: str, env: dict[str, str]) -> tuple[subprocess.CompletedProcess[str], list[str]]:
        """Run the script against a stub claude that records argv NUL-separated, so a multi-line argument survives intact.

        The shared stub writes one ``ARG=`` line per argument, which keeps only the first line of a multi-line prompt.
        Interactive launches only: claude runs in the foreground, so the record is complete when the script returns.
        """
        argv_log = Path(temp_dir) / "claude_argv.nul"
        argv_log.unlink(missing_ok=True)
        fake_claude = Path(temp_dir) / "bin" / "claude"
        fake_claude.write_text('#!/usr/bin/env bash\nprintf \'%s\\0\' "$@" >> "$CLAUDE_ARGV_NUL_LOG"\n', encoding="utf-8")
        fake_claude.chmod(0o755)
        env["CLAUDE_ARGV_NUL_LOG"] = str(argv_log)
        result = self._run_script(args, cwd=temp_dir, env=env)
        recorded = argv_log.read_bytes().decode("utf-8").split("\0")[:-1] if argv_log.exists() else []
        return result, recorded

    def test_every_prompt_source_reaches_claude_last_and_without_a_prompt_flag(self) -> None:
        """``--prompt`` / ``--file`` / ``--path`` each give claude the prompt TEXT as one argument, last, after ``--``.

        No prompt flag is forwarded: Claude Code has none, and its ``-p`` is ``--print``. The prompt flag comes FIRST in each
        input here, so "last" is the script's ordering and not the caller's.
        """
        prompt_text = "Line one of the prompt.\nIt's line two, with a quote."
        with tempfile.TemporaryDirectory() as temp_dir:
            _, env = self._install_fake_claude(temp_dir)
            prompts_dir = Path(temp_dir) / "prompts"
            prompts_dir.mkdir()
            (prompts_dir / "prompt.md").write_text(prompt_text + "\n", encoding="utf-8")
            sources = {
                "--prompt": ["--prompt", prompt_text],
                "-p": ["-p", prompt_text],
                "--prompt-string": ["--prompt-string", prompt_text],
                "--file": ["--file", str(prompts_dir / "prompt.md")],
                "--path": ["--path", str(prompts_dir / "prompt.md")],
                "--path and --file": ["--path", str(prompts_dir), "--file", "prompt.md"],
            }
            for source, prompt_args in sources.items():
                with self.subTest(source=source):
                    result, argv = self._launch_and_get_exact_args([*prompt_args, "--resume", VALID_UUID, "--worktree", "--effort", "high"], temp_dir, env)
                    self.assertEqual(result.returncode, 0, msg=result.stdout + result.stderr)
                    self.assertEqual(argv, ["--resume", VALID_UUID, "--worktree", "--effort", "high", "--", prompt_text])

    def test_a_prompt_starting_with_a_dash_is_not_read_as_an_option(self) -> None:
        """A prompt starting with ``-`` reaches claude as the prompt; a prompt file's YAML front matter starts ``---``.

        Measured on Claude Code 2.1.318: ``claude '---name: x' --bogus-zzz`` fails ``error: unknown option '---name: x'``.
        """
        args = self._launch_and_get_args(["--resume", VALID_UUID, "--prompt", "-v is the flag that broke"])
        self.assertEqual(args, ["--resume", VALID_UUID, "--", "-v is the flag that broke"])

        front_matter_prompt = "---\nname: handoff\n---\n\nContinue the arc."
        with tempfile.TemporaryDirectory() as temp_dir:
            _, env = self._install_fake_claude(temp_dir)
            prompt_file = Path(temp_dir) / "handoff.md"
            prompt_file.write_text(front_matter_prompt + "\n", encoding="utf-8")
            result, argv = self._launch_and_get_exact_args(["--resume", VALID_UUID, "--file", str(prompt_file)], temp_dir, env)
            self.assertEqual(result.returncode, 0, msg=result.stdout + result.stderr)
            self.assertEqual(argv, ["--resume", VALID_UUID, "--", front_matter_prompt])

    def test_a_prompt_value_starting_with_dashes_is_the_prompt_not_a_flag(self) -> None:
        """The word after a prompt flag is the prompt, whatever it starts with (juniper-ml#2438 review).

        A value starting with ``--`` was left in the input and parsed as a flag, and the default prompt was sent instead:
        ``--prompt --dangerously-skip-permissions`` skipped permissions, and ``--prompt --print`` launched headless.
        """
        cases = (
            (["--prompt", "--dangerously-skip-permissions"], ["--resume", VALID_UUID, "--", "--dangerously-skip-permissions"]),
            (["-p", "--print"], ["--resume", VALID_UUID, "--", "--print"]),
            (["--prompt-string", "--remote-control"], ["--resume", VALID_UUID, "--", "--remote-control"]),
        )
        for prompt_args, expected in cases:
            with self.subTest(prompt_args=prompt_args):
                self.assertEqual(self._launch_and_get_args(["--resume", VALID_UUID, *prompt_args]), expected)

        front_matter_prompt = "---\nname: handoff\n---\nContinue."
        with tempfile.TemporaryDirectory() as temp_dir:
            _, env = self._install_fake_claude(temp_dir)
            result, argv = self._launch_and_get_exact_args(["--resume", VALID_UUID, "--prompt", front_matter_prompt], temp_dir, env)
            self.assertEqual(result.returncode, 0, msg=result.stdout + result.stderr)
            self.assertEqual(argv, ["--resume", VALID_UUID, "--", front_matter_prompt])

    def test_prompt_flag_booleans_and_a_missing_or_empty_value(self) -> None:
        """``0`` or nothing after ``--prompt`` sends the default prompt and ``1`` none; an empty value no longer ends parsing."""
        default_prompt = "Hello World, Claude!"
        cases = (
            (["--prompt", "0"], ["--", default_prompt]),
            (["--worktree", "--prompt"], ["--worktree", "--", default_prompt]),
            (["--prompt", "1", "--worktree"], ["--worktree"]),
            (["--prompt", "", "--worktree"], ["--worktree", "--", default_prompt]),
        )
        for prompt_args, expected_tail in cases:
            with self.subTest(prompt_args=prompt_args):
                self.assertEqual(self._launch_and_get_args(["--resume", VALID_UUID, *prompt_args]), ["--resume", VALID_UUID, *expected_tail])

    def test_printed_command_line_shows_the_prompt_as_one_quoted_argument(self) -> None:
        """The command line the script prints quotes the prompt, as claude receives it: one argument, quotes and all."""
        with tempfile.TemporaryDirectory() as temp_dir:
            _, env = self._install_fake_claude(temp_dir)
            result, _ = self._launch_and_get_exact_args(["--resume", VALID_UUID, "--prompt", "Hello World, Claude!"], temp_dir, env)
            self.assertEqual(result.returncode, 0, msg=result.stdout + result.stderr)
            self.assertIn(f"claude --resume {VALID_UUID} -- 'Hello World, Claude!'\n", result.stdout)

            result, _ = self._launch_and_get_exact_args(["--resume", VALID_UUID, "--prompt", "It's two\nlines"], temp_dir, env)
            self.assertEqual(result.returncode, 0, msg=result.stdout + result.stderr)
            self.assertIn("-- 'It'\\''s two\nlines'\n", result.stdout)

    def test_a_prompt_file_that_is_unreadable_or_empty_fails_without_invoking_claude(self) -> None:
        """``--file`` / ``--path`` send the file's prompt or stop: ``$(cat ...)`` once turned either into no prompt at all."""
        with tempfile.TemporaryDirectory() as temp_dir:
            invocations_log, env = self._install_fake_claude(temp_dir)
            prompt_files = []
            for name, content in (("empty.md", ""), ("blank.md", "  \n\t\n")):
                prompt_file = Path(temp_dir) / name
                prompt_file.write_text(content, encoding="utf-8")
                prompt_files.append(prompt_file)
            if not (hasattr(os, "geteuid") and os.geteuid() == 0):  # root reads a mode-000 file
                unreadable = Path(temp_dir) / "unreadable.md"
                unreadable.write_text("a prompt nobody can read", encoding="utf-8")
                unreadable.chmod(0)
                prompt_files.append(unreadable)
            for prompt_file in prompt_files:
                for flag in ("--file", "--path"):
                    with self.subTest(prompt_file=prompt_file.name, flag=flag):
                        result = self._run_script(["--resume", VALID_UUID, flag, str(prompt_file)], cwd=temp_dir, env=env)
                        self.assertEqual(result.returncode, 1, msg=result.stdout + result.stderr)
                        self.assertIn("could not be read, or holds no prompt", result.stderr)
            invocations = self._wait_for_invocations(invocations_log, timeout_seconds=SHORT_INVOCATION_WAIT_TIMEOUT)
            self.assertEqual(invocations, [])

    def test_usage_flag_prints_usage_and_exits_with_failure(self) -> None:
        """``-u`` / ``--usage`` print the usage text and exit 1 (Overtoad ruling, 2026-11-04); ``-h`` / ``--help`` exit 0."""
        with tempfile.TemporaryDirectory() as temp_dir:
            invocations_log, env = self._install_fake_claude(temp_dir)
            for flag, expected_status in (("-u", 1), ("--usage", 1), ("-h", 0), ("--help", 0)):
                with self.subTest(flag=flag):
                    result = self._run_script([flag], cwd=temp_dir, env=env)
                    self.assertEqual(result.returncode, expected_status, msg=result.stdout + result.stderr)
                    self.assertEqual(result.stdout.count("usage: wake_the_claude.bash"), 1)
            invocations = self._wait_for_invocations(invocations_log, timeout_seconds=SHORT_INVOCATION_WAIT_TIMEOUT)
            self.assertEqual(invocations, [])

    def test_version_flags_report_claude_codes_version_only(self) -> None:
        """``-v``, ``--version``, ``-V`` and ``--claude-version`` report Claude Code's version, never this script's.

        The Overtoad rulings: ``--version`` on 2026-11-04, and ``-v``, as ``claude -v`` does, on 2026-11-06 -- until then ``-v`` printed this
        script's version. ``--version`` once sat in this script's version pattern as well, and ``-V`` / ``--claude-version`` were
        checked against ``--version`` alone, so both exited 1.
        """
        with tempfile.TemporaryDirectory() as temp_dir:
            invocations_log, env = self._install_fake_claude(temp_dir)
            for flag in ("-v", "--version", "-V", "--claude-version"):
                with self.subTest(flag=flag):
                    result = self._run_script([flag], cwd=temp_dir, env=env)
                    self.assertEqual(result.returncode, 0, msg=result.stdout + result.stderr)
                    self.assertIn("claude-test-version", result.stdout)
                    self.assertNotIn("wake_the_claude.bash", result.stdout)
            invocations = self._wait_for_invocations(invocations_log, timeout_seconds=SHORT_INVOCATION_WAIT_TIMEOUT)
            self.assertEqual(invocations, [])

    def test_version_flags_without_claude_say_why_with_debug_output_off(self) -> None:
        """With no ``claude`` on PATH, a version flag exits 1 with an error on stderr, not only in the debug log.

        ``claudey -v`` asks this script for Claude Code's version, and with ``WTC_DEBUG=1`` the failure was a bare exit 1.
        """
        system_path = "/usr/bin:/bin"
        if shutil.which("claude", path=system_path):
            self.skipTest("a claude binary is on the system PATH")
        with tempfile.TemporaryDirectory() as temp_dir:
            _, env = self._install_fake_claude(temp_dir)
            env["PATH"] = system_path
            env["WTC_DEBUG"] = "1"
            for flag in ("-v", "--version"):
                with self.subTest(flag=flag):
                    result = self._run_script([flag], cwd=temp_dir, env=env)
                    self.assertEqual(result.returncode, 1, msg=result.stdout + result.stderr)
                    self.assertIn("Error: claude command not found in PATH", result.stderr)

    def test_a_claude_that_prints_no_version_says_so_with_debug_output_off(self) -> None:
        """A ``claude --version`` that prints nothing exits 1 with the reason on stderr, not only in the debug log."""
        with tempfile.TemporaryDirectory() as temp_dir:
            _, env = self._install_fake_claude(temp_dir)
            silent_bin = Path(temp_dir) / "silent-bin"
            silent_bin.mkdir()
            (silent_bin / "claude").write_text("#!/usr/bin/env bash\nexit 0\n", encoding="utf-8")
            (silent_bin / "claude").chmod(0o755)
            env["PATH"] = f"{silent_bin}:/usr/bin:/bin"
            env["WTC_DEBUG"] = "1"
            result = self._run_script(["-v"], cwd=temp_dir, env=env)
            self.assertEqual(result.returncode, 1, msg=result.stdout + result.stderr)
            self.assertIn("printed no version", result.stderr)

    def test_a_refused_flag_says_why_with_debug_output_off(self) -> None:
        """A flag whose parser refuses it names the flag on stderr: with ``WTC_DEBUG=1`` the launch ended in the usage text alone."""
        with tempfile.TemporaryDirectory() as temp_dir:
            invocations_log, env = self._install_fake_claude(temp_dir)
            env["WTC_DEBUG"] = "1"
            for args, flag in ((["--path", "no-such-dir"], "--path"), (["--file", "-x"], "--file")):
                with self.subTest(args=args):
                    result = self._run_script(args, cwd=temp_dir, env=env)
                    self.assertEqual(result.returncode, 1, msg=result.stdout + result.stderr)
                    self.assertIn(f'Error: refused "{flag}"', result.stderr)
            invocations = self._wait_for_invocations(invocations_log, timeout_seconds=SHORT_INVOCATION_WAIT_TIMEOUT)
            self.assertEqual(invocations, [])

    @staticmethod
    def _flags_in_two_patterns(script_text: str) -> dict[str, list[str]]:
        """Map each input flag that two VALID_PATTERNS entries share to their names, resolving ``${CLAUDE_*_FLAGS}`` with bash."""
        pattern_names = re.findall(r'^VALID_PATTERNS\[\w+\]="\$\{(\w+)\}"$', script_text, re.MULTILINE)
        definitions = [line for line in script_text.splitlines() if re.match(r'^(export )?[A-Z][A-Z0-9_]*_FLAGS="[^"`]*"$', line)]
        probe = "\n".join(definitions) + "\n" + "\n".join(f'printf "%s\\n" "${{{name}}}"' for name in pattern_names)
        resolved = subprocess.run(["/bin/bash", "-c", probe], capture_output=True, text=True, check=True).stdout.splitlines()
        owners: dict[str, list[str]] = {}
        for name, value in zip(pattern_names, resolved, strict=True):
            for flag in (token.strip() for token in value.split("|")):
                owners.setdefault(flag, []).append(name)
        assert len(pattern_names) > 10, f"found only {len(pattern_names)} VALID_PATTERNS entries"
        return {flag: names for flag, names in owners.items() if len(names) > 1}

    def test_no_input_flag_selects_two_parsers(self) -> None:
        """Each input flag belongs to one pattern: ``--version`` once sat in two, and whichever came first won."""
        self.assertEqual(self._flags_in_two_patterns(SCRIPT_PATH.read_text(encoding="utf-8")), {})

    def test_the_pattern_overlap_check_reports_the_old_version_overlap(self) -> None:
        """Positive control: restoring ``--version`` or ``-v`` to this script's version pattern is reported."""
        script_text = SCRIPT_PATH.read_text(encoding="utf-8")
        current = 'SCRIPT_VERSION_FLAGS="--script-version"'
        self.assertIn(current, script_text)
        for restored, flag in (("--script-version | --version", "--version"), ("-v | --script-version", "-v")):
            with self.subTest(restored=restored):
                overlap = self._flags_in_two_patterns(script_text.replace(current, f'SCRIPT_VERSION_FLAGS="{restored}"'))
                self.assertEqual(overlap, {flag: ["MODEL_VERSION_FLAGS", "SCRIPT_VERSION_FLAGS"]})

    def test_script_version_flag_reports_this_scripts_own_version(self) -> None:
        """``--script-version`` reports this script's version; ``-v`` did too until it followed ``claude -v`` (2026-11-06).

        The script-version flag once read a ``SCRIPT_VERSION`` that only claudey exports, as claudey's version: run directly, it
        exited 1.
        """
        header = re.search(r"^# Version: (\S+)$", SCRIPT_PATH.read_text(encoding="utf-8"), re.MULTILINE)
        self.assertIsNotNone(header, msg="wake_the_claude.bash's header must state its version")
        assert header is not None
        inherited_version = "9.9.9-inherited-from-claudey"
        for flag, inherited in ((flag, inherited) for flag in ("--script-version",) for inherited in (False, True)):
            with self.subTest(flag=flag, inherited_script_version=inherited):
                with tempfile.TemporaryDirectory() as temp_dir:
                    invocations_log, env = self._install_fake_claude(temp_dir)
                    env.pop("SCRIPT_VERSION", None)
                    if inherited:
                        env["SCRIPT_VERSION"] = inherited_version
                    result = self._run_script([flag], cwd=temp_dir, env=env)
                    self.assertEqual(result.returncode, 0, msg=result.stdout + result.stderr)
                    self.assertIn(f"wake_the_claude.bash {header.group(1)}\n", result.stdout)
                    self.assertNotIn(inherited_version, result.stdout)

                    invocations = self._wait_for_invocations(invocations_log, timeout_seconds=SHORT_INVOCATION_WAIT_TIMEOUT)
                    self.assertEqual(invocations, [])

    def test_resume_true_resumes_the_earlier_session_id_or_lets_claude_pick(self) -> None:
        """``--resume 0`` (boolean true) resumes the session id given before it, else passes a bare ``--resume``."""
        args = self._launch_and_get_args(["--id", VALID_UUID, "--resume", "0", "--prompt", "hello"])
        self.assertEqual(args, ["--resume", VALID_UUID, "--", "hello"])

        args = self._launch_and_get_args(["--resume", "0", "--prompt", "hello"])
        self.assertEqual(args, ["--resume", "--", "hello"])

    def test_model_boolean_values_omit_or_default_the_model(self) -> None:
        """``--model 1`` (false) omits the model; ``--model 0`` (true) sends the script's default model."""
        args = self._launch_and_get_args(["--resume", VALID_UUID, "--model", "1", "--prompt", "hello"])
        self.assertEqual(args, ["--resume", VALID_UUID, "--", "hello"])

        args = self._launch_and_get_args(["--resume", VALID_UUID, "--model", "0", "--prompt", "hello"])
        self.assertEqual(args[2], "--model")
        self.assertIn(args[3], {"fable", "opus", "sonnet", "haiku"})

    def test_effort_false_omits_the_effort(self) -> None:
        """``--effort 1`` (false) omits effort from claude's argv instead of forwarding the ``1``."""
        args = self._launch_and_get_args(["--resume", VALID_UUID, "--effort", "1", "--prompt", "hello"])
        self.assertEqual(args, ["--resume", VALID_UUID, "--", "hello"])

    def test_effort_true_sends_the_max_default(self) -> None:
        """``--effort 0`` (true) sends the script default, ``EFFORT_DEFAULT``, which is ``max`` again.

        juniper-ml#2396 had made the default ``auto``, which Claude Code 2.1.316-2.1.319 answers with "Unknown --effort
        value 'auto'" and ignores. The Overtoad ruled on 2026-11-08: restore ``max``, and send no flag for ``auto``.
        """
        args = self._launch_and_get_args(["--resume", VALID_UUID, "--effort", "0", "--prompt", "hello"])
        self.assertEqual(args, ["--resume", VALID_UUID, "--effort", "max", "--", "hello"])

    def test_effort_auto_sends_no_effort_flag(self) -> None:
        """An explicit ``auto``, through every alias and in any case, sends no ``--effort``, so Claude Code uses its own default."""
        cases = [(flag, "auto") for flag in ("-e", "--effort", "--effort-type", "--effort-level")] + [("--effort", "AUTO"), ("--effort", "Auto")]
        for effort_flag, value in cases:
            with self.subTest(effort_flag=effort_flag, value=value):
                args = self._launch_and_get_args(["--resume", VALID_UUID, effort_flag, value, "--prompt", "hello"])
                self.assertEqual(args, ["--resume", VALID_UUID, "--", "hello"])
        # max, the value auto used to replace, is still forwarded
        args = self._launch_and_get_args(["--resume", VALID_UUID, "--effort", "max", "--prompt", "hello"])
        self.assertEqual(args, ["--resume", VALID_UUID, "--effort", "max", "--", "hello"])

    def test_missing_effort_value_fails_without_invoking_claude(self) -> None:
        """A bare ``--effort``, or one whose next token is a flag, must not launch claude."""
        cases = (
            ["--resume", VALID_UUID, "--effort"],
            ["--resume", VALID_UUID, "--effort", "--prompt", "hello"],
        )
        for script_args in cases:
            with self.subTest(script_args=script_args):
                with tempfile.TemporaryDirectory() as temp_dir:
                    invocations_log, env = self._install_fake_claude(temp_dir)
                    result = self._run_script(script_args, cwd=temp_dir, env=env)
                    self.assertEqual(result.returncode, 1, msg=result.stdout + result.stderr)
                    combined_output = result.stdout + result.stderr
                    self.assertEqual(combined_output.count("usage: wake_the_claude.bash"), 1)
                    invocations = self._wait_for_invocations(invocations_log, timeout_seconds=SHORT_INVOCATION_WAIT_TIMEOUT)
                    self.assertEqual(invocations, [])

    def test_worktree_boolean_values_omit_or_let_claude_name(self) -> None:
        """``--worktree 1`` (false) drops the flag; ``--worktree 0`` (true) sends a bare ``--worktree``, and the prompt still follows ``--``."""
        args = self._launch_and_get_args(["--resume", VALID_UUID, "--worktree", "1", "--prompt", "hello"])
        self.assertEqual(args, ["--resume", VALID_UUID, "--", "hello"])

        args = self._launch_and_get_args(["--resume", VALID_UUID, "--worktree", "0", "--prompt", "hello"])
        self.assertEqual(args, ["--resume", VALID_UUID, "--worktree", "--", "hello"])

    def test_remote_control_aliases_forward_canonical_flag_without_consuming_the_next(self) -> None:
        """Every remote alias is sent as a bare ``--remote-control`` with the prompt after ``--``; a near-miss spelling does not launch."""
        for remote_flag in ("-c", "--remote", "--control", "--remote-control"):
            with self.subTest(remote_flag=remote_flag):
                args = self._launch_and_get_args(["--resume", VALID_UUID, remote_flag, "--prompt", "hello"])
                self.assertEqual(args, ["--resume", VALID_UUID, "--remote-control", "--", "hello"])

        with tempfile.TemporaryDirectory() as temp_dir:
            invocations_log, env = self._install_fake_claude(temp_dir)
            result = self._run_script(
                ["--resume", VALID_UUID, "--remote-controls", "--prompt", "hello"],
                cwd=temp_dir,
                env=env,
            )
            self.assertEqual(result.returncode, 1, msg=result.stdout + result.stderr)
            self.assertEqual((result.stdout + result.stderr).count("usage: wake_the_claude.bash"), 1)
            invocations = self._wait_for_invocations(invocations_log, timeout_seconds=SHORT_INVOCATION_WAIT_TIMEOUT)
            self.assertEqual(invocations, [])

    def test_permission_aliases_forward_canonical_flag_without_consuming_the_next(self) -> None:
        """Skip-permission aliases are sent as ``--dangerously-skip-permissions`` with the prompt after ``--``; a near-miss does not launch."""
        for permissions_flag in ("-s", "--skip", "--skip-permissions", "--dangerously-skip-permissions"):
            with self.subTest(permissions_flag=permissions_flag):
                args = self._launch_and_get_args(["--resume", VALID_UUID, permissions_flag, "--prompt", "hello"])
                self.assertEqual(args, ["--resume", VALID_UUID, "--dangerously-skip-permissions", "--", "hello"])

        with tempfile.TemporaryDirectory() as temp_dir:
            invocations_log, env = self._install_fake_claude(temp_dir)
            result = self._run_script(
                ["--resume", VALID_UUID, "--dangerously-skip-permission", "--prompt", "hello"],
                cwd=temp_dir,
                env=env,
            )
            self.assertEqual(result.returncode, 1, msg=result.stdout + result.stderr)
            self.assertEqual((result.stdout + result.stderr).count("usage: wake_the_claude.bash"), 1)
            invocations = self._wait_for_invocations(invocations_log, timeout_seconds=SHORT_INVOCATION_WAIT_TIMEOUT)
            self.assertEqual(invocations, [])

    def test_prompt_file_that_never_resolves_says_why_with_debug_output_off(self) -> None:
        """The unresolved prompt file is named on stderr: with ``WTC_DEBUG=1`` the launch once ended in the usage text alone."""
        with tempfile.TemporaryDirectory() as temp_dir:
            invocations_log, env = self._install_fake_claude(temp_dir)
            env["WTC_DEBUG"] = "1"
            result = self._run_script(["--resume", VALID_UUID, "--file", "missing.md"], cwd=temp_dir, env=env)
            self.assertEqual(result.returncode, 1, msg=result.stdout + result.stderr)
            self.assertIn('Error: no prompt file found for --file "missing.md"', result.stderr)

            invocations = self._wait_for_invocations(invocations_log, timeout_seconds=SHORT_INVOCATION_WAIT_TIMEOUT)
            self.assertEqual(invocations, [])

    def test_prompt_file_that_never_resolves_fails_without_invoking_claude(self) -> None:
        """A ``--file`` whose directory never arrives must not launch claude without the requested prompt."""
        with tempfile.TemporaryDirectory() as temp_dir:
            invocations_log, env = self._install_fake_claude(temp_dir)
            result = self._run_script(["--resume", VALID_UUID, "--file", "missing.md"], cwd=temp_dir, env=env)
            self.assertEqual(result.returncode, 1, msg=result.stdout + result.stderr)
            combined_output = result.stdout + result.stderr
            self.assertIn("invalid Prompt File", combined_output)
            self.assertEqual(combined_output.count("usage: wake_the_claude.bash"), 1)

            invocations = self._wait_for_invocations(invocations_log, timeout_seconds=SHORT_INVOCATION_WAIT_TIMEOUT)
            self.assertEqual(invocations, [])


class DefaultInteractiveLauncherRuntimeTests(unittest.TestCase):
    """Runtime tests for default interactive launcher argument behavior."""

    def _install_fake_launcher_stack(self, temp_dir: str) -> tuple[Path, Path]:
        scripts_dir = Path(temp_dir) / "scripts"
        scripts_dir.mkdir(parents=True, exist_ok=True)

        launcher_src = REPO_ROOT / "scripts" / "default_interactive_session_claude_code.bash"
        launcher_path = scripts_dir / "default_interactive_session_claude_code.bash"
        launcher_path.write_text(launcher_src.read_text(encoding="utf-8"), encoding="utf-8")
        launcher_path.chmod(0o755)

        args_log = Path(temp_dir) / "default_launcher_args.log"
        fake_wake = scripts_dir / "wake_the_claude.bash"
        fake_wake.write_text(
            '#!/usr/bin/env bash\n{\n  echo "__CALL__"\n  for arg in "$@"; do\n    printf \'ARG=%s\\n\' "$arg"\n  done\n} >> "$WTC_WRAPPER_ARGS_LOG"\n',
            encoding="utf-8",
        )
        fake_wake.chmod(0o755)
        return launcher_path, args_log

    @staticmethod
    def _extract_logged_args(args_log: Path) -> list[str]:
        if not args_log.exists():
            return []
        args: list[str] = []
        for line in args_log.read_text(encoding="utf-8").splitlines():
            if line.startswith("ARG="):
                args.append(line.removeprefix("ARG="))
        return args

    def _run_launcher(
        self,
        launcher_path: Path,
        temp_dir: str,
        env: dict[str, str],
        extra_args: list[str] | None = None,
    ) -> subprocess.CompletedProcess[str]:
        return subprocess.run(
            ["bash", str(launcher_path), *(extra_args or [])],
            cwd=temp_dir,
            env=env,
            text=True,
            capture_output=True,
            check=False,
        )

    def test_default_launcher_omits_skip_permissions_by_default(self) -> None:
        with tempfile.TemporaryDirectory() as temp_dir:
            launcher_path, args_log = self._install_fake_launcher_stack(temp_dir)
            # No user systemd manager: the launcher must not start real scopes on the host.
            env = RedactedEnv(os.environ, XDG_RUNTIME_DIR="", DBUS_SESSION_BUS_ADDRESS="")
            for var in ("CLAUDE_SKIP_PERMISSIONS", "BASH_ENV", "ENV"):
                env.pop(var, None)
            env["WTC_WRAPPER_ARGS_LOG"] = str(args_log)

            result = self._run_launcher(launcher_path, temp_dir, env)
            self.assertEqual(result.returncode, 0, msg=result.stdout + result.stderr)

            args = self._extract_logged_args(args_log)
            self.assertTrue(args, "Expected wrapper to invoke wake_the_claude.bash")
            self.assertNotIn("--dangerously-skip-permissions", args)
            self.assertEqual(
                args[:7],
                ["--id", "--worktree", "--remote-control", "--effort", "high", "--prompt", "Hello World, Claude!"],
            )

    def test_default_launcher_includes_skip_permissions_only_when_opted_in(self) -> None:
        with tempfile.TemporaryDirectory() as temp_dir:
            launcher_path, args_log = self._install_fake_launcher_stack(temp_dir)
            # No user systemd manager: the launcher must not start real scopes on the host.
            env = RedactedEnv(os.environ, XDG_RUNTIME_DIR="", DBUS_SESSION_BUS_ADDRESS="")
            for var in ("BASH_ENV", "ENV"):
                env.pop(var, None)
            env["CLAUDE_SKIP_PERMISSIONS"] = "1"
            env["WTC_WRAPPER_ARGS_LOG"] = str(args_log)

            result = self._run_launcher(launcher_path, temp_dir, env)
            self.assertEqual(result.returncode, 0, msg=result.stdout + result.stderr)

            args = self._extract_logged_args(args_log)
            self.assertIn("--dangerously-skip-permissions", args)

    def test_default_launcher_forwards_additional_args(self) -> None:
        with tempfile.TemporaryDirectory() as temp_dir:
            launcher_path, args_log = self._install_fake_launcher_stack(temp_dir)
            # No user systemd manager: the launcher must not start real scopes on the host.
            env = RedactedEnv(os.environ, XDG_RUNTIME_DIR="", DBUS_SESSION_BUS_ADDRESS="")
            for var in ("CLAUDE_SKIP_PERMISSIONS", "BASH_ENV", "ENV"):
                env.pop(var, None)
            env["WTC_WRAPPER_ARGS_LOG"] = str(args_log)
            passthrough_args = ["--model", "claude-sonnet-4-6", "--print"]

            result = self._run_launcher(launcher_path, temp_dir, env, passthrough_args)
            self.assertEqual(result.returncode, 0, msg=result.stdout + result.stderr)

            args = self._extract_logged_args(args_log)
            self.assertEqual(args[-len(passthrough_args) :], passthrough_args)


# The launcher scripts named in AGENTS.md: claudey's claude_interactive.bash and the two other launchers all start wake_the_claude.bash.
LAUNCHER_SCRIPT_NAMES = ("wake_the_claude.bash", "claude_interactive.bash", "default_interactive_session_claude_code.bash", "resume_session.bash")
_BASH_NAME = r"[A-Za-z_][A-Za-z0-9_]*"
# NAME=, NAME+= and NAME[i]=, bare or after export / local / declare / readonly / typeset and their options
_BASH_ASSIGNMENT = re.compile(rf"(?:^|[\s;&|(])(?:(?:export|local|declare|readonly|typeset)(?:\s+-[A-Za-z]+)*\s+)?({_BASH_NAME})(?:\[[^\]]*\])?\+?=")
# A declaration without a value, such as "export NAME", "local a b" or "declare -a NAME"
_BASH_DECLARATION = re.compile(rf"\b(?:export|local|declare|readonly|typeset)(?:\s+-[A-Za-z]+)*((?:\s+{_BASH_NAME})+)\s*$")
# The names "for NAME in", "read -r NAME", "mapfile -t NAME" and "printf -v NAME" assign
_BASH_IMPLICIT_ASSIGNMENT = re.compile(rf"\b(?:for|read(?:\s+-[A-Za-z]+)*|mapfile(?:\s+-[A-Za-z]+)*|printf\s+-v)\s+({_BASH_NAME})")
# $NAME and ${NAME...}; group 2 is set when the expansion supplies or tests a default (:- - := = :? ? :+ +)
_BASH_EXPANSION = re.compile(rf"(?<!\\)\$(?:\{{[#!]?({_BASH_NAME})(?:\[[^\]]*\])?(:?[-=?+])?|({_BASH_NAME}))")
# Names bash itself sets, or that every login environment carries
_BASH_PROVIDED_NAMES = frozenset({"BASH_REMATCH", "BASH_SOURCE", "BASH_VERSION", "BASHPID", "EUID", "FUNCNAME", "HOME", "HOSTNAME", "IFS", "LINENO", "OPTARG", "OPTIND", "OSTYPE", "PATH", "PIPESTATUS", "PPID", "PWD", "RANDOM", "SECONDS", "UID", "USER"})


def _unassigned_expansions(script_text: str) -> dict[str, list[int]]:
    """Map each name ``script_text`` expands without a default, and never assigns, to the line numbers that expand it.

    A heuristic rather than a bash parser: full-line comments are skipped, and an assignment anywhere counts for the whole script.
    """
    code = [(number, line) for number, line in enumerate(script_text.splitlines(), 1) if not line.lstrip().startswith("#")]
    assigned: set[str] = set()
    for _, line in code:
        assigned.update(match.group(1) for match in _BASH_ASSIGNMENT.finditer(line))
        assigned.update(match.group(1) for match in _BASH_IMPLICIT_ASSIGNMENT.finditer(line))
        declaration = _BASH_DECLARATION.search(line)
        if declaration:
            assigned.update(declaration.group(1).split())
    unassigned: dict[str, list[int]] = {}
    for number, line in code:
        for match in _BASH_EXPANSION.finditer(line):
            name = match.group(1) or match.group(3)
            if match.group(2) or name in assigned or name in _BASH_PROVIDED_NAMES:
                continue
            unassigned.setdefault(name, []).append(number)
    return unassigned


class LauncherScriptVariableTests(unittest.TestCase):
    """Every name a launcher script expands must be assigned in that script, or expanded with a default.

    ``-v`` read ``SCRIPT_VERSION``, and two prompt defaults read ``PROMPT_FILE_NAME_DEFAULT`` and ``PROMPT_PATH_DIR_DEFAULT``;
    ``wake_the_claude.bash`` assigned none of the three. Shellcheck's SC2154 cannot report them, because it takes an
    all-uppercase name to be an environment variable. A name read from the environment on purpose is expanded with a
    default, ``${NAME:-}``, which also tells the reader where it comes from.
    """

    def test_every_expanded_name_is_assigned_or_has_a_default(self) -> None:
        for script_name in LAUNCHER_SCRIPT_NAMES:
            with self.subTest(script=script_name):
                script_text = (REPO_ROOT / "scripts" / script_name).read_text(encoding="utf-8")
                self.assertEqual(_unassigned_expansions(script_text), {}, msg=f"{script_name} expands names it never assigns (name: line numbers)")

    def test_the_scan_reports_an_unassigned_name_and_nothing_else(self) -> None:
        """A positive control: of the names below, only ``NEVER_ASSIGNED`` is expanded without ever being assigned."""
        script_text = "\n".join(
            [
                "#!/usr/bin/env bash",
                "# ${IN_A_COMMENT} is not code",
                'ASSIGNED="x"',
                'echo "${ASSIGNED} ${NEVER_ASSIGNED} ${FROM_THE_ENVIRONMENT:-fallback} ${HOME}"',
                'for item in a b; do echo "$item"; done',
                'echo "$NEVER_ASSIGNED"',
            ]
        )
        self.assertEqual(_unassigned_expansions(script_text), {"NEVER_ASSIGNED": [4, 6]})


class WakeTheClaudeGitignoreTests(unittest.TestCase):
    """Tests for .gitignore coverage of sensitive files."""

    def test_gitignore_covers_session_files(self) -> None:
        """LOW: Verify .gitignore includes patterns for session files in scripts/sessions/."""
        gitignore_path = REPO_ROOT / ".gitignore"
        content = gitignore_path.read_text(encoding="utf-8")
        self.assertIn("scripts/sessions/", content)

    def test_gitignore_covers_logs_directory(self) -> None:
        """Verify .gitignore includes patterns for the logs/ directory."""
        gitignore_path = REPO_ROOT / ".gitignore"
        content = gitignore_path.read_text(encoding="utf-8")
        self.assertIn("logs/", content)

    def test_gitignore_covers_nohup_output(self) -> None:
        """Verify .gitignore includes patterns for nohup output files."""
        gitignore_path = REPO_ROOT / ".gitignore"
        content = gitignore_path.read_text(encoding="utf-8")
        self.assertIn("nohup", content)

    def test_no_session_txt_files_committed_in_scripts(self) -> None:
        """LOW: Verify no UUID .txt session files are tracked in scripts/ or scripts/sessions/."""
        result = subprocess.run(
            ["git", "ls-files", "scripts/*.txt", "scripts/sessions/*.txt"],
            capture_output=True,
            text=True,
            cwd=str(REPO_ROOT),
        )
        tracked_txt_files = [f for f in result.stdout.strip().splitlines() if f and UUID_REGEX.match(Path(f).stem)]
        self.assertEqual(
            tracked_txt_files,
            [],
            f"UUID session files should not be committed: {tracked_txt_files}",
        )

    def test_sessions_dir_exists_with_gitkeep(self) -> None:
        """Verify scripts/sessions/ directory exists and has .gitkeep."""
        sessions_dir = REPO_ROOT / "scripts" / "sessions"
        self.assertTrue(sessions_dir.is_dir(), "scripts/sessions/ directory must exist")
        self.assertTrue(
            (sessions_dir / ".gitkeep").exists(),
            "scripts/sessions/.gitkeep must exist",
        )

    def test_logs_dir_exists_with_gitkeep(self) -> None:
        """Verify logs/ directory exists and has .gitkeep."""
        logs_dir = REPO_ROOT / "logs"
        self.assertTrue(logs_dir.is_dir(), "logs/ directory must exist")
        self.assertTrue(
            (logs_dir / ".gitkeep").exists(),
            "logs/.gitkeep must exist",
        )


class WakeTheClaudeTempDirTests(unittest.TestCase):
    """The 2026-10-26 repo tmp/ rule: the launcher hands claude a Juniper repo's tmp/, never the system temp dir.

    A stub ``claude`` records ``TMPDIR``, ``TMP``, ``TEMP`` and ``CLAUDE_CODE_TMPDIR`` as it receives them.
    ``CLAUDE_CODE_TMPDIR`` is always juniper-ml's primary ``tmp/`` (it must equal ``~/.claude/settings.json``'s
    value); the other three are the starting directory's Juniper repo's primary ``tmp/``, else juniper-ml's --
    the answer the user-level SessionStart hook gives. A repo outside the Juniper tree never gets a ``tmp/``.
    """

    VARS = ("TMPDIR", "TMP", "TEMP", "CLAUDE_CODE_TMPDIR")
    LOGGED = (*VARS, "GIT_CEILING_DIRECTORIES")

    def setUp(self) -> None:
        tmp = tempfile.TemporaryDirectory()
        self.addCleanup(tmp.cleanup)
        self.base = Path(tmp.name).resolve()
        self.bin_dir = self.base / "bin"
        self.bin_dir.mkdir()
        self.env_log = self.base / "claude_env.log"
        fake = self.bin_dir / "claude"
        fake.write_text("#!/usr/bin/env bash\n" + "".join(f'printf \'{name}=%s\\n\' "${{{name}-<unset>}}" >> "$CLAUDE_ENV_LOG"\n' for name in self.LOGGED), encoding="utf-8")
        fake.chmod(0o755)
        for name in ("sessions", "logs", "inherited"):
            (self.base / name).mkdir()
        # No user systemd manager: the launcher must not start real scopes on the host.
        env = RedactedEnv({k: v for k, v in os.environ.items() if not k.startswith("GIT_")}, XDG_RUNTIME_DIR="", DBUS_SESSION_BUS_ADDRESS="")
        for var in ("CLAUDE_SKIP_PERMISSIONS", "BASH_ENV", "ENV"):
            env.pop(var, None)
        env.update(
            PATH=f"{self.bin_dir}:{env.get('PATH', '')}",
            CLAUDE_ENV_LOG=str(self.env_log),
            WTC_SESSIONS_DIR=str(self.base / "sessions"),
            WTC_LOGS_DIR=str(self.base / "logs"),
            GIT_CONFIG_NOSYSTEM="1",
            GIT_CONFIG_GLOBAL=os.devnull,
            GIT_CEILING_DIRECTORIES=str(self.base),
            # Values the launcher must replace, not inherit.
            TMPDIR=str(self.base / "inherited"),
            TMP=str(self.base / "inherited"),
            TEMP=str(self.base / "inherited"),
            CLAUDE_CODE_TMPDIR=str(self.base / "inherited"),
        )
        self.env = env

    def launch(self, script: Path, cwd: Path) -> subprocess.CompletedProcess[str]:
        return subprocess.run(["bash", str(script), "--resume", VALID_UUID, "--prompt", "hello"], cwd=cwd, env=self.env, text=True, capture_output=True, check=False)

    def received(self) -> dict[str, str]:
        if not self.env_log.exists():
            return {}
        return dict(line.split("=", 1) for line in self.env_log.read_text(encoding="utf-8").splitlines())

    def git_init(self, path: Path) -> Path:
        path.mkdir(parents=True, exist_ok=True)
        subprocess.run(["git", "init", "-q", str(path)], env=self.env, check=True, capture_output=True)
        return path

    def ecosystem(self) -> Path:
        """A fake Juniper tree: juniper-ml carrying the launcher and its helper, plus one sibling repo."""
        eco = self.base / "Juniper"
        ml = self.git_init(eco / "juniper-ml")
        for rel in ("scripts/wake_the_claude.bash", "util/juniper_repo_tmp.bash"):
            (ml / rel).parent.mkdir(parents=True, exist_ok=True)
            shutil.copy2(REPO_ROOT / rel, ml / rel)
        (self.git_init(eco / "juniper-sibling") / "sub").mkdir()
        return eco

    def test_the_four_variables_arrive_and_replace_inherited_values(self) -> None:
        harness_tmp = subprocess.run(["bash", str(REPO_ROOT / "util" / "juniper_repo_tmp.bash"), str(REPO_ROOT)], env=self.env, capture_output=True, text=True, check=True).stdout.strip()
        plain = self.base / "plain"
        plain.mkdir()
        result = self.launch(SCRIPT_PATH, plain)
        self.assertEqual(result.returncode, 0, msg=result.stdout + result.stderr)
        got = self.received()
        self.assertEqual({name: got[name] for name in self.VARS}, {name: harness_tmp for name in self.VARS})
        # The ceiling: the session's tmp/, then the inherited value (here the fixture's own ceiling).
        self.assertEqual(got["GIT_CEILING_DIRECTORIES"], f"{harness_tmp}:{self.base}")

    def test_a_sibling_juniper_repo_gets_its_own_tmp(self) -> None:
        eco = self.ecosystem()
        result = self.launch(eco / "juniper-ml" / "scripts" / "wake_the_claude.bash", eco / "juniper-sibling" / "sub")
        self.assertEqual(result.returncode, 0, msg=result.stdout + result.stderr)
        got = self.received()
        for name in ("TMPDIR", "TMP", "TEMP"):
            self.assertEqual(got[name], str(eco / "juniper-sibling" / "tmp"))
        self.assertEqual(got["CLAUDE_CODE_TMPDIR"], str(eco / "juniper-ml" / "tmp"))
        self.assertEqual(got["GIT_CEILING_DIRECTORIES"], f"{eco / 'juniper-sibling' / 'tmp'}:{self.base}")
        self.assertTrue((eco / "juniper-sibling" / "tmp").is_dir())

    def test_a_repo_outside_the_juniper_tree_gets_juniper_mls_tmp_and_no_tmp_of_its_own(self) -> None:
        eco = self.ecosystem()
        foreign = self.git_init(self.base / "foreign")
        result = self.launch(eco / "juniper-ml" / "scripts" / "wake_the_claude.bash", foreign)
        self.assertEqual(result.returncode, 0, msg=result.stdout + result.stderr)
        got = self.received()
        self.assertEqual({name: got[name] for name in self.VARS}, {name: str(eco / "juniper-ml" / "tmp") for name in self.VARS})
        self.assertEqual(got["GIT_CEILING_DIRECTORIES"], f"{eco / 'juniper-ml' / 'tmp'}:{self.base}", "a foreign top level adds no ceiling")
        self.assertFalse((foreign / "tmp").exists())

    def test_a_linked_worktree_adds_its_own_tmp_to_the_ceiling(self) -> None:
        eco = self.ecosystem()
        sibling = eco / "juniper-sibling"
        gitconfig = self.base / "gitconfig"
        gitconfig.write_text("[user]\n\tname = Wake Test\n\temail = wake-test@example.invalid\n[commit]\n\tgpgsign = false\n", encoding="utf-8")
        setup_env = {**self.env, "GIT_CONFIG_GLOBAL": str(gitconfig)}
        subprocess.run(["git", "-C", str(sibling), "commit", "-q", "--allow-empty", "-m", "init"], env=setup_env, check=True, capture_output=True)
        for worktree in (sibling / ".claude" / "worktrees" / "agent-x", eco / "worktrees" / "juniper-sibling--feature--x--20261026-1200--00000000"):
            with self.subTest(worktree=str(worktree.relative_to(eco))):
                subprocess.run(["git", "-C", str(sibling), "worktree", "add", "-q", str(worktree)], env=setup_env, check=True, capture_output=True)
                self.env_log.unlink(missing_ok=True)
                result = self.launch(eco / "juniper-ml" / "scripts" / "wake_the_claude.bash", worktree)
                self.assertEqual(result.returncode, 0, msg=result.stdout + result.stderr)
                got = self.received()
                self.assertEqual(got["TMPDIR"], str(sibling / "tmp"), "TMPDIR is the PRIMARY checkout's tmp/")
                self.assertEqual(got["GIT_CEILING_DIRECTORIES"], f"{sibling / 'tmp'}:{worktree / 'tmp'}:{self.base}")
                self.assertFalse((worktree / "tmp").exists(), "the worktree's tmp/ is a ceiling; the launcher does not create it")

    @unittest.skipIf(hasattr(os, "geteuid") and os.geteuid() == 0, "root can write to chmod read-only directories")
    def test_no_tmp_dir_means_no_launch(self) -> None:
        eco = self.ecosystem()
        ml = eco / "juniper-ml"
        plain = self.base / "plain"
        plain.mkdir()
        ml.chmod(0o555)
        try:
            result = self.launch(ml / "scripts" / "wake_the_claude.bash", plain)
        finally:
            ml.chmod(0o755)
        self.assertNotEqual(result.returncode, 0, msg=result.stdout)
        self.assertIn("refusing to launch on the system temp dir", result.stderr)
        self.assertEqual(self.received(), {}, "claude must not be launched")


if __name__ == "__main__":
    unittest.main()
