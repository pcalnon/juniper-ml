#!/usr/bin/env python3
"""A rename and a binary overwrite must stay visible in ``local_main_sync`` status.

``landing_effects`` asks git for a name-status and a numstat with ``--no-renames``, then pairs
records two fields at a time. A rename is three fields (the score, the old path, the new path).
Without ``--no-renames`` the next file's status is paired with the new path, so a repair report
can hide the file that would actually be overwritten. A binary file's numstat is ``-`` rather
than a number; dropping that count reports ``+? -?`` and no longer says how the upstream file
would be replaced.

The suite in ``tests/test_local_main_sync.py`` only adds, deletes and modifies text, so neither
mistake fails it. These two cases do. Production behavior is unchanged.
"""

from __future__ import annotations

import os
import subprocess
import sys
import tempfile
import unittest
from pathlib import Path

REPO_ROOT = Path(__file__).resolve().parents[1]
TOOL = REPO_ROOT / "util" / "local_main_sync.py"
BYPASS = {"JUNIPER_ALLOW_COMMIT_ON_MAIN": "1"}


class GitWorld(unittest.TestCase):
    """A bare origin, a seed that plays GitHub, and the work checkout under test."""

    def setUp(self) -> None:
        tmp = tempfile.TemporaryDirectory(prefix="local-main-rename-")
        self.addCleanup(tmp.cleanup)
        self.root = Path(tmp.name).resolve()
        self.env = {key: value for key, value in os.environ.items() if not key.startswith("GIT_") and key != "JUNIPER_ALLOW_COMMIT_ON_MAIN"}
        self.env.update({"GIT_CONFIG_GLOBAL": os.devnull, "GIT_CONFIG_NOSYSTEM": "1", "GIT_CEILING_DIRECTORIES": str(self.root.parent), "GIT_TERMINAL_PROMPT": "0", "HOME": str(self.root), "LC_ALL": "C"})
        self.origin, self.seed, self.work = self.root / "origin.git", self.root / "seed", self.root / "work"
        self.git(self.root, "init", "-q", "--bare", "-b", "main", str(self.origin))
        self.git(self.root, "clone", "-q", str(self.origin), str(self.seed))
        self.identify(self.seed)
        self.write(self.seed, "README.md", "seed\n")
        self.commit_all(self.seed, "seed")
        self.git(self.seed, "push", "-q", "origin", "HEAD:main")
        self.git(self.root, "clone", "-q", str(self.origin), str(self.work))
        self.identify(self.work)
        # Rename detection stays on, so a diff that drops --no-renames really does see a rename.
        self.git(self.work, "config", "diff.renames", "true")

    def git(self, cwd: Path, *args: str, check: bool = True, extra: dict | None = None) -> subprocess.CompletedProcess:
        env = dict(self.env, **(extra or {}))
        proc = subprocess.run(["git", *args], cwd=cwd, env=env, capture_output=True, text=True)
        if check and proc.returncode != 0:
            self.fail(f"git {' '.join(args)} in {cwd} failed ({proc.returncode}): {proc.stderr}")
        return proc

    def identify(self, repo: Path) -> None:
        self.git(repo, "config", "user.name", "Test")
        self.git(repo, "config", "user.email", "test@example.invalid")
        self.git(repo, "config", "commit.gpgsign", "false")

    def write(self, repo: Path, name: str, text: str) -> None:
        path = repo / name
        path.parent.mkdir(parents=True, exist_ok=True)
        path.write_text(text)

    def write_bytes(self, repo: Path, name: str, data: bytes) -> None:
        path = repo / name
        path.parent.mkdir(parents=True, exist_ok=True)
        path.write_bytes(data)

    def commit_all(self, repo: Path, message: str, extra: dict | None = None) -> None:
        self.git(repo, "add", "-A")
        self.git(repo, "commit", "-q", "-m", message, extra=extra)

    def sha(self, repo: Path, ref: str) -> str:
        return self.git(repo, "rev-parse", ref).stdout.strip()

    def push_main(self) -> str:
        self.git(self.seed, "push", "-q", "origin", "HEAD:main")
        return self.sha(self.seed, "HEAD")

    def tool(self, *args: str) -> subprocess.CompletedProcess:
        return subprocess.run([sys.executable, str(TOOL), "--repo", str(self.work), *args], cwd=self.root, env=self.env, capture_output=True, text=True)

    def assert_tool(self, proc: subprocess.CompletedProcess, code: int) -> None:
        self.assertEqual(proc.returncode, code, f"exit {proc.returncode}\nstdout:\n{proc.stdout}\nstderr:\n{proc.stderr}")


class RenameAndBinaryReportTests(GitWorld):
    def test_a_rename_is_a_delete_and_an_add_and_the_next_file_keeps_its_counts(self) -> None:
        self.write(self.seed, "old-name.txt", "same line\n")
        self.write(self.seed, "keep.txt", "one\n")
        self.commit_all(self.seed, "add the files a local rename must not hide (#9)")
        upstream = self.push_main()
        self.git(self.work, "pull", "-q", "origin")
        self.git(self.work, "mv", "old-name.txt", "new-name.txt")
        self.write(self.work, "keep.txt", "one\ntwo\n")
        self.commit_all(self.work, "rename old-name and extend keep", extra=BYPASS)

        proc = self.tool("status")
        self.assert_tool(proc, 1)
        self.assertIn("delete   old-name.txt  (1 line(s))", proc.stdout)
        self.assertIn("add      new-name.txt  (+1 -0)", proc.stdout)
        self.assertIn("modify   keep.txt  (+1 -0)", proc.stdout)
        self.assertIn(f"last changed on origin/main by {upstream[:7]}", proc.stdout)
        self.assertIn("2 of these file(s) hold work already on origin/main", proc.stdout)
        self.assertNotIn("old-name.txt => new-name.txt", proc.stdout)
        self.assertNotIn("modify   old-name.txt", proc.stdout)

    def test_a_binary_overwrite_keeps_gits_dash_counts_and_names_the_upstream_commit(self) -> None:
        self.write_bytes(self.seed, "data.bin", b"upstream\x00v1")
        self.commit_all(self.seed, "add the binary a local copy would replace (#10)")
        upstream = self.push_main()
        self.git(self.work, "pull", "-q", "origin")
        self.write_bytes(self.work, "data.bin", b"local\x00v2")
        self.commit_all(self.work, "replace the binary", extra=BYPASS)

        proc = self.tool("status")
        self.assert_tool(proc, 1)
        self.assertIn("modify   data.bin  (+- --)", proc.stdout)
        self.assertIn(f"last changed on origin/main by {upstream[:7]}", proc.stdout)
        self.assertIn("1 of these file(s) hold work already on origin/main: landing the local commits would undo or overwrite it.", proc.stdout)
        self.assertNotIn("+? -?", proc.stdout)


if __name__ == "__main__":
    unittest.main()
