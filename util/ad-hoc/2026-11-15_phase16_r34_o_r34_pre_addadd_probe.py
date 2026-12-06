# Archived 2026-11-15: Phase 16 review, round 34, The orchestrators of round 34 (the first launch's briefs; the pre-launch pass, its fork's probes, builder, banner and test, #2360's regression runner and the G-TMP count; the relaunch's brief builders; the archive of the reports and probes, their excludes compared by blob and by bytes, the CodeQL and G5 fixes; the pass's tools moved one round on with the builder test's T6, its fork's re-derivation and sweep, and the pass's build and banners) (lane 'o').
# Its own probe, copied from the lane's scratch path 'r34_pre_addadd_probe.py'; content unchanged below this header.
# Paths and ports inside are the lane's own. Archived by util/ad-hoc/2026-10-24_archive_phase16_lane_probes.py.
# CodeQL fixes by util/ad-hoc/2026-10-24_phase16_probes_codeql_fixes.py: 0 open() closed; renamed: base_has -> _base_has.
"""Round 34, pre-launch pass (the orchestrator's fork): does the relaunch handoff, which ``main`` holds since
juniper-ml#2543, merge when the branch adds it too? The landing pushes the branch onto a remote branch created at its
base ``f694a450`` and then merges ``main`` in by ``update-branch``; the base has no such file, so the two sides each ADD
it. This builds, with a private index file and plumbing only (``read-tree``, ``hash-object -w``, ``update-index
--cacheinfo``, ``write-tree``: objects, no ref, no working-tree file, never the worktree's own index), two trees from
``HEAD``'s: one with the handoff's bytes as ``main`` has them, one with a banner block inserted after its title, and
asks ``git merge-tree --write-tree --merge-base=<base>`` to merge each with ``main``'s tree. It prints each merge's exit
status and messages. Usage, from the juniper-ml worktree root:
    python3 -B tmp/phase16-round34/o/r34_pre_addadd_probe.py <handoff path> [base, default f694a450] [main, default origin/main]
"""

import os
import subprocess  # nosec B404 - runs git plumbing with fixed argv
import sys
from pathlib import Path

SCRATCH = Path("tmp/phase16-round34/orch/fork_pre/addadd")


def git(*args, env=None, data=None):
    r = subprocess.run(["git", *args], capture_output=True, text=True, check=False, env=env, input=data)  # nosec B603 B607 - fixed argv
    return r.returncode, r.stdout.strip(), r.stderr.strip()


def tree_with(env, path, blob):
    index = Path(env["GIT_INDEX_FILE"])
    if index.exists():
        index.unlink()
    for step in (("read-tree", "HEAD"), ("update-index", "--add", "--cacheinfo", f"100644,{blob},{path}")):
        code, _out, err = git(*step, env=env)
        if code:
            raise SystemExit(f"{step[0]} failed: {err}")
    code, out, err = git("write-tree", env=env)
    if code:
        raise SystemExit(f"write-tree failed: {err}")
    return out


def main():
    path = sys.argv[1]
    base = sys.argv[2] if len(sys.argv) > 2 else "f694a450"
    main_ref = sys.argv[3] if len(sys.argv) > 3 else "origin/main"
    SCRATCH.mkdir(parents=True, exist_ok=True)
    env = dict(os.environ)
    env["GIT_INDEX_FILE"] = str((SCRATCH / "private_index").resolve())
    text = Path(path).read_text(encoding="utf-8")
    _c, main_blob, _e = git("rev-parse", f"{main_ref}:{path}")
    _c, same_blob, _e = git("hash-object", "-w", "--stdin", data=text)
    head, _sep, rest = text.partition("\n")
    bannered = head + "\n\n> **SUPERSEDED** (a probe's stand-in banner).\n> Second line of the stand-in.\n" + rest
    _c, banner_blob, _e = git("hash-object", "-w", "--stdin", data=bannered)
    print(f"main's blob {main_blob[:8]}; the worktree copy's blob {same_blob[:8]} (equal: {main_blob == same_blob}); the bannered stand-in's blob {banner_blob[:8]}")
    _c, _base_has, _e = git("cat-file", "-e", f"{base}:{path}")
    print(f"the base {base} holds the path: {_c == 0}")
    _c, main_tree, _e = git("rev-parse", f"{main_ref}^{{tree}}")
    for label, blob in (("identical bytes", same_blob), ("bannered bytes", banner_blob)):
        tree = tree_with(env, path, blob)
        code, out, err = git("merge-tree", "--write-tree", "--name-only", f"--merge-base={base}", tree, main_tree)
        lines = out.splitlines()
        print(f"{label}: branch tree {tree[:8]} merged with {main_ref}'s tree {main_tree[:8]} over {base}: exit {code}; result tree {lines[0][:8] if lines else '-'}")
        for ln in lines[1:]:
            if ln.strip():
                print(f"    {ln[:200]}")
        if err:
            print(f"    stderr: {err[:200]}")


if __name__ == "__main__":
    main()
