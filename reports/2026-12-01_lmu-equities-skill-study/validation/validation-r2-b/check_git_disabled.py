#!/usr/bin/env python3
"""Round-2 lane b: prove that under pyharness.bash the harness's _git_head returns None (git cannot reach any repo).
Probes THIS worktree only (allowed: read-only git in this worktree)."""
import subprocess
import sys

worktree = sys.argv[1]
r = subprocess.run(["git", "-C", worktree, "rev-parse", "HEAD"], capture_output=True, text=True)
print("returncode", r.returncode, "stderr", r.stderr.strip()[:120])
