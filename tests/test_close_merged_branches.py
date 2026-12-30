#!/usr/bin/env python3
"""util/close_merged_branches.py, run as a command on throwaway repositories with a fake ``gh`` on PATH.

Project:     Juniper
Sub-Project: juniper-ml
Application: regression tests
Author:      Paul Calnon
License:     MIT License

The tool deletes branches in bulk, so most cases here are near misses: a branch that looks merged by a common test
and is not (another indentation, other binary content, another file mode, a commit added after the merge), or one that
has landed and must still be kept. Same fixture and git isolation as ``tests/test_local_main_sync.py``. Commits are
dated 2026-01-01 and reflogs are off, so a branch is idle unless a test says otherwise.
"""

from __future__ import annotations

import json
import subprocess
import sys
import unittest
from pathlib import Path

from tests.test_local_main_sync import GitWorld

TOOL = Path(__file__).resolve().parent.parent / "util" / "close_merged_branches.py"
OLD = "2026-01-01T00:00:00Z"
FAKE_GH = """#!/bin/sh
case "$1" in
    repo) echo '{"isArchived": false}' ;;
    pr) [ -f "$GH_FAIL" ] && { echo "HTTP 502" >&2; exit 1; }; cat "$GH_PRS" ;;
esac
"""


class CloseMergedBranchesTest(GitWorld):
    def setUp(self) -> None:
        super().setUp()
        self.repo = self.root / "juniper-ml"
        self.work.rename(self.repo)
        self.work = self.repo
        self.git(self.work, "config", "core.logAllRefUpdates", "false")
        # Any attempt to sign fails, as it would with no key to touch.
        self.git(self.work, "config", "tag.gpgSign", "true")
        self.git(self.work, "config", "gpg.program", "/bin/false")
        fake = self.root / "bin" / "gh"
        fake.parent.mkdir()
        fake.write_text(FAKE_GH)
        fake.chmod(0o755)
        self.prs: list[dict] = []
        self.env.update(PATH=f"{fake.parent}:{self.env['PATH']}", GH_PRS=str(self.root / "prs.json"), GH_FAIL=str(self.root / "gh-fails"), GIT_COMMITTER_DATE=OLD, GIT_AUTHOR_DATE=OLD)
        self.land("base.txt", "base\n", "an old commit for branches to start at")
        self.git(self.work, "pull", "-q", "--ff-only", "origin", "main")

    # --- helpers -----------------------------------------------------------------------------------------------

    def branch(self, name: str, *files: tuple[str, str], mode: int = 0o644) -> str:
        """A branch off local main with one commit per file; the checkout ends on main."""
        self.git(self.work, "switch", "-q", "-c", name, "main")
        for path, text in files:
            self.write(self.work, path, text)
            (self.work / path).chmod(mode)
            self.commit_all(self.work, f"{name}: {path}")
        self.git(self.work, "switch", "-q", "main")
        return self.sha(self.work, name)

    def pr(self, name: str, tip: str, state: str = "MERGED", merge: str | None = None, base: str = "main") -> None:
        self.prs.append({"number": len(self.prs) + 101, "state": state, "headRefName": name, "headRefOid": tip, "baseRefName": base, "mergeCommit": {"oid": merge} if merge else None})

    def close(self, *args: str, code: int = 0) -> str:
        Path(self.env["GH_PRS"]).write_text(json.dumps(self.prs))
        proc = subprocess.run([sys.executable, str(TOOL), "--root", str(self.root), *args], cwd=self.root, env=self.env, capture_output=True, text=True)
        self.assert_tool(proc, code)
        return proc.stdout

    def refs(self, prefix: str) -> dict[str, str]:
        lines = self.git(self.work, "for-each-ref", "--format=%(refname) %(objectname) %(*objectname)", prefix).stdout.splitlines()
        return {line.split()[0].removeprefix(prefix): line.split()[-1] for line in lines}

    def assert_closed(self, name: str, tip: str, proof: str) -> None:
        out = self.close("--apply")
        self.assertIn(f"  closed {name}  ({proof}", out)
        self.assertNotIn(name, self.refs("refs/heads/"))
        self.assertEqual(self.refs("refs/tags/archive/branch/"), {f"{name}--{tip[:8]}": tip})

    def assert_kept(self, name: str, tip: str, reason: str, code: int = 0) -> None:
        out = self.close("--apply", code=code)
        self.assertRegex(out, rf"(keep  |FAILED) {name}  \({reason}")
        self.assertEqual(self.refs("refs/heads/")[name], tip)
        self.assertEqual(self.refs("refs/tags/"), {})

    # --- what counts as landed ---------------------------------------------------------------------------------

    def test_ancestor(self) -> None:
        tip = self.branch("fix/a", ("a.txt", "a\n"))
        self.git(self.work, "push", "-q", "origin", "fix/a:main")
        self.assert_closed("fix/a", tip, "ancestor")

    def test_squash_merge_since_edited_on_main(self) -> None:
        tip = self.branch("fix/a", ("a.txt", "a\n"), ("b.txt", "b\n"))
        self.write(self.seed, "b.txt", "b\n")
        self.land("a.txt", "a\n", "squash")
        self.land("a.txt", "rewritten\n", "later edit")
        self.assert_closed("fix/a", tip, "same patch")

    def test_nothing_to_add(self) -> None:
        tip = self.branch("fix/a", ("a.txt", "a\n"), ("b.txt", "b\n"))
        self.land("a.txt", "a\n", "one half")
        self.land("b.txt", "b\n", "other half")
        self.assert_closed("fix/a", tip, "nothing to add")

    def test_merged_head(self) -> None:
        tip = self.branch("fix/a", ("README.md", "from the branch\n"))
        self.land("README.md", "combined at the merge\n", "merge")
        self.pr("fix/a", tip)
        self.assert_closed("fix/a", tip, "merged head, #101")

    def test_same_files_at_the_merge_commit(self) -> None:
        """The pull request's commits were re-created through the API, and the squash also carries another file."""
        tip = self.branch("fix/a", ("a.txt", "a\n"))
        self.write(self.seed, "changelog.txt", "added in review\n")
        merge = self.land("a.txt", "a\n", "squash")
        self.land("a.txt", "rewritten\n", "later edit")
        self.pr("fix/a", "0" * 40, merge=merge)
        self.assert_closed("fix/a", tip, "same files, #101")

    # --- near misses -------------------------------------------------------------------------------------------

    def test_commit_added_after_the_merge_is_not_landed(self) -> None:
        self.branch("fix/a", ("a.txt", "a\n"))
        merge = self.land("a.txt", "a\n", "squash")
        self.pr("fix/a", self.sha(self.work, "fix/a"), merge=merge)
        self.git(self.work, "switch", "-q", "fix/a")
        self.write(self.work, "late.txt", "never landed\n")
        self.commit_all(self.work, "late")
        self.git(self.work, "switch", "-q", "main")
        self.assert_kept("fix/a", self.sha(self.work, "fix/a"), "not proven")

    def test_another_indentation_is_not_landed(self) -> None:
        tip = self.branch("fix/a", ("a.py", "if x:\n    y()\nz()\n"))
        self.land("a.py", "if x:\n    y()\n    z()\n", "indented")
        self.assertTrue(self.git(self.work, "fetch", "-q", "origin") and self.git(self.work, "cherry", "origin/main", "fix/a").stdout.startswith("- "), "git cherry calls this landed")
        self.assert_kept("fix/a", tip, "not proven")

    def test_other_binary_content_is_not_landed(self) -> None:
        tip = self.branch("fix/a", ("a.bin", "\0one"))
        self.land("a.bin", "\0two", "another binary")
        self.assert_kept("fix/a", tip, "not proven")

    def test_another_file_mode_is_not_landed(self) -> None:
        tip = self.branch("fix/a", ("a.sh", "true\n"), mode=0o755)
        self.land("a.sh", "true\n", "not executable")
        self.assert_kept("fix/a", tip, "not proven")

    def test_merged_into_another_branch_is_not_landed(self) -> None:
        tip = self.branch("fix/a", ("a.txt", "a\n"))
        self.pr("fix/a", tip, base="feature/stack")
        self.assert_kept("fix/a", tip, "not proven")

    # --- landed, and still kept --------------------------------------------------------------------------------

    def test_branch_in_a_worktree_is_kept(self) -> None:
        tip = self.branch("fix/a")
        self.git(self.work, "worktree", "add", "-q", str(self.root / "wt"), "fix/a")
        self.assert_kept("fix/a", tip, "checked out in .*wt; landed: ancestor")

    def test_open_pull_request_is_kept(self) -> None:
        tip = self.branch("fix/a")
        self.pr("fix/a", "0" * 40, state="OPEN")
        self.assert_kept("fix/a", tip, "pull request #101 is open")

    def test_backup_branch_is_kept(self) -> None:
        self.assert_kept("backup/main-x", self.branch("backup/main-x"), "a recovery branch")

    def test_new_branch_with_no_commits_is_kept(self) -> None:
        """Its tip is old; only its reflog says the branch was made just now."""
        self.git(self.work, "config", "core.logAllRefUpdates", "true")
        del self.env["GIT_COMMITTER_DATE"]
        self.git(self.work, "branch", "fix/new", "main")
        self.assert_kept("fix/new", self.sha(self.work, "main"), "moved 0.0 days ago")
        self.assertIn("  closed fix/new", self.close("--apply", "--min-idle-days", "0"))

    # --- closing -----------------------------------------------------------------------------------------------

    def test_report_changes_nothing(self) -> None:
        self.branch("fix/a")
        self.branch("work/sorts-after-main")
        before = self.refs("refs/")
        out = self.close()
        self.assertIn("  close  work/sorts-after-main  (ancestor)", out)
        self.assertIn("  close  fix/a  (ancestor)", out)
        self.assertIn("Report only", out)
        self.assertEqual(self.refs("refs/"), before)

    def test_tag_records_the_close_and_restores_the_branch(self) -> None:
        tip = self.branch("fix/a", ("README.md", "from the branch\n"))
        self.pr("fix/a", tip)
        self.git(self.work, "push", "-q", "-u", "origin", "fix/a")
        self.assert_closed("fix/a", tip, "merged head, #101")
        tag = f"archive/branch/fix/a--{tip[:8]}"
        message = self.git(self.work, "tag", "-l", "--format=%(contents)", tag).stdout
        for line in ("Closed local branch fix/a", "Proof: merged head", "Pull request: #101", "Upstream: origin/fix/a"):
            self.assertIn(line, message)
        self.assertEqual(self.git(self.origin, "tag").stdout, "", "the tag was pushed")
        self.git(self.work, "branch", "fix/a", tag)
        self.assertEqual(self.sha(self.work, "fix/a"), tip)
        self.assertIn("  closed fix/a", self.close("--apply"))  # the tag it left the first time is reused

    def test_branch_being_rebased_is_kept(self) -> None:
        """git worktree list calls the worktree detached, so only git branch -D knows; the tag is taken back."""
        tip = self.branch("fix/a", ("README.md", "from the branch\n"))
        self.pr("fix/a", tip)
        self.land("README.md", "conflict\n", "merge")
        self.git(self.work, "fetch", "-q", "origin")
        self.git(self.work, "worktree", "add", "-q", str(self.root / "wt"), "fix/a")
        self.assertNotEqual(self.git(self.root / "wt", "rebase", "origin/main", check=False).returncode, 0)
        self.assert_kept("fix/a", tip, "error: cannot delete branch", code=1)

    def test_branch_that_moves_while_it_is_closed_is_restored(self) -> None:
        self.branch("fix/a")
        late = self.git(self.work, "commit-tree", "-p", "main", "-m", "late", "main^{tree}").stdout.strip()
        hook = self.work / ".git" / "hooks" / "reference-transaction"
        hook.write_text(f'#!/bin/sh\n[ "$1" = committed ] && grep -q refs/tags/ && git update-ref refs/heads/fix/a {late}\nexit 0\n')
        hook.chmod(0o755)
        self.assertIn(f"FAILED fix/a  (it moved during the run; restored at {late[:8]})", self.close("--apply", code=1))
        self.assertEqual(self.sha(self.work, "fix/a"), late)

    def test_no_delete_without_the_tag(self) -> None:
        tip = self.branch("fix/a")
        hook = self.work / ".git" / "hooks" / "reference-transaction"
        hook.write_text('#!/bin/sh\n[ "$1" = prepared ] && grep -q refs/tags/ && exit 1\nexit 0\n')
        hook.chmod(0o755)
        self.assert_kept("fix/a", tip, "the tag .* could not be created", code=1)

    # --- several repositories ----------------------------------------------------------------------------------

    def test_all_repos_goes_on_past_one_it_cannot_judge(self) -> None:
        self.branch("fix/a")
        broken = self.root / "juniper-broken"
        self.git(self.root, "init", "-q", str(broken))
        self.git(self.work, "worktree", "add", "-q", "--detach", str(self.root / "juniper-linked"))
        out = self.close("--all-repos", "--apply", code=1)
        self.assertRegex(out, r"juniper-broken +SKIPPED")
        self.assertIn("  closed fix/a", out)
        self.assertNotIn("juniper-linked", out)

    def test_failed_pull_request_lookup_skips_the_repository(self) -> None:
        self.branch("fix/a")
        Path(self.env["GH_FAIL"]).touch()
        self.assertIn("SKIPPED: gh pr list failed: HTTP 502", self.close("--apply", code=1))
        self.assertIn("fix/a", self.refs("refs/heads/"))

    def test_unknown_repository_is_a_usage_error(self) -> None:
        self.close("--repo", "nope", code=2)


if __name__ == "__main__":
    unittest.main()
