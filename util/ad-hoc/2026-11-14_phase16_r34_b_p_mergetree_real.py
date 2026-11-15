#!/usr/bin/env python3
# Archived 2026-11-14: Phase 16 review, round 34, Lane 16P-R34B (adversarial on round 34's pre-launch pass and round 33's standing changes: h1025's G-TMP step and landing, O13's extended and closed list, C6, the pull history, item 37, the Git state and the primary's scripts, the record, what the pass left untouched, the date rule, the ask sweep, the G5 account, the banners and the records) (lane 'b').
# Its own probe, copied from the lane's scratch path 'p_mergetree_real.py'; content unchanged below this header.
# Paths and ports inside are the lane's own. Archived by util/ad-hoc/2026-10-24_archive_phase16_lane_probes.py.
# CodeQL fixes by util/ad-hoc/2026-10-24_phase16_probes_codeql_fixes.py: 0 open() closed; renamed: text4 -> _text4.
"""Lane 16P-R34B probe: h1025's "if `main` moves" rule, tried with `git merge-tree` on real trees, in a scratch repository.

Usage (from the lane's scratch directory):
    python3 p_mergetree_real.py <objects dir of the juniper-ml repository> <checker.py> <regenerated baseline> <work dir>

Writes nothing in the juniper-ml repository: it makes a bare repository under <work dir> whose
`objects/info/alternates` names the juniper-ml object store (read-only borrow), and builds trees there with a
private index (`read-tree`, `hash-object -w`, `update-index --cacheinfo`, `write-tree`); `merge-tree --write-tree`
writes its result trees there too. No ref is created anywhere.

The PR's head after the landing's `update-branch` and its baseline commit is modelled as:
    tree(merge of OLD_MAIN and BRANCH) with conf/tmp_path_literal_baseline.json := the regenerated baseline
with merge base OLD_MAIN against a later `main`. Cases:
  S1  later main = origin/main as it really is (its baseline unchanged since OLD_MAIN)
  S2  later main with one baseline entry dropped next to a run of the branch's entries      (synthetic)
  S3  S2 after `main`'s copy of the baseline is put on the branch first (h1025's route)
  S4  later main with one baseline entry dropped far from the branch's entries              (synthetic)
"""
from __future__ import annotations

import importlib.util
import json
import os
import subprocess  # nosec B404 - git plumbing in a scratch repository
import sys
from pathlib import Path

OLD_MAIN = "c85c960c"
NEW_MAIN = "f9582a749d190a3242aae9cb16c521199bd53013"
BRANCH = "1e5ac104"
BASELINE = "conf/tmp_path_literal_baseline.json"


def load(path: str):
    spec = importlib.util.spec_from_file_location("gtmp_checker", path)
    mod = importlib.util.module_from_spec(spec)
    sys.modules["gtmp_checker"] = mod
    spec.loader.exec_module(mod)
    return mod


class Repo:
    def __init__(self, gitdir: Path, index: Path):
        self.gitdir = gitdir
        self.env = dict(os.environ)
        self.env["GIT_INDEX_FILE"] = str(index)
        self.index = index

    def git(self, *args: str, data: str | None = None) -> tuple[int, str, str]:
        r = subprocess.run(["git", f"--git-dir={self.gitdir}", *args], capture_output=True, text=True, check=False, env=self.env, input=data)  # nosec B603 B607
        return r.returncode, r.stdout.strip(), r.stderr.strip()

    def must(self, *args: str, data: str | None = None) -> str:
        code, out, err = self.git(*args, data=data)
        if code:
            raise SystemExit(f"git {' '.join(args[:3])} failed ({code}): {err}")
        return out

    def tree_with(self, treeish: str, blob: str | None) -> str:
        if self.index.exists():
            self.index.unlink()
        self.must("read-tree", treeish)
        if blob is not None:
            self.must("update-index", "--add", "--cacheinfo", f"100644,{blob},{BASELINE}")
        return self.must("write-tree")

    def blob(self, text: str) -> str:
        return self.must("hash-object", "-w", "--stdin", data=text)

    def show(self, spec: str) -> str:
        return self.must("cat-file", "blob", spec)

    def merge(self, base: str, ours: str, theirs: str) -> tuple[int, str]:
        code, out, _err = self.git("merge-tree", "--write-tree", "--name-only", f"--merge-base={base}", ours, theirs)
        return code, out


def main() -> int:
    objects, checker, regen_p, work = sys.argv[1:5]
    mod = load(checker)
    work = Path(work).resolve()
    work.mkdir(parents=True, exist_ok=True)
    gitdir = work / "mt.git"
    if not gitdir.exists():
        subprocess.run(["git", "init", "--bare", "--quiet", str(gitdir)], check=True)  # nosec B603 B607
        (gitdir / "objects" / "info").mkdir(parents=True, exist_ok=True)
        (gitdir / "objects" / "info" / "alternates").write_text(str(Path(objects).resolve()) + "\n", encoding="utf-8")
    repo = Repo(gitdir, work / "private_index")
    regen = Path(regen_p).read_text(encoding="utf-8")
    main_base = repo.show(f"{OLD_MAIN}:{BASELINE}")
    main_new = repo.show(f"{NEW_MAIN}:{BASELINE}") + "\n"
    main_base += "\n"
    print(f"main's baseline at {OLD_MAIN} and at {NEW_MAIN[:8]} are the same bytes: {main_base == main_new}")
    code, out = repo.merge("f694a450", f"{OLD_MAIN}^{{tree}}", f"{BRANCH}^{{tree}}")
    updated = out.splitlines()[0]
    print(f"update-branch at {OLD_MAIN}: merge-tree exit {code}, tree {updated[:8]}")
    ours = repo.tree_with(updated, repo.blob(regen))
    print(f"the PR's head with the regenerated baseline: tree {ours[:8]}")

    def report(label: str, base: str, a: str, b: str) -> str | None:
        code, out = repo.merge(base, a, b)
        lines = out.splitlines()
        tree = lines[0] if lines else "-"
        names = [ln for ln in lines[1:] if ln and not ln.startswith(("Auto-merging", "CONFLICT"))]
        msgs = [ln for ln in lines[1:] if ln.startswith("CONFLICT")]
        print(f"{label}: merge-tree exit {code} ({'clean' if code == 0 else 'CONFLICT'}); result tree {tree[:8]}; conflicted paths {names}; {msgs}")
        return tree if code == 0 else None

    # S1: the real later main
    t1 = report("S1 real later main", OLD_MAIN, ours, f"{NEW_MAIN}^{{tree}}")
    if t1:
        merged = repo.show(f"{t1}:{BASELINE}") + "\n"
        print(f"    merged baseline equals the regenerated one: {merged == regen}; entries {len(json.loads(merged)['files'])}")
        (work / "s1_result_tree.txt").write_text(t1 + "\n", encoding="utf-8")

    files = json.loads(main_new)["files"]
    ours_files = json.loads(regen)["files"]
    keys = sorted(ours_files)
    near = [keys[i + d] for i, k in enumerate(keys) if k not in files for d in (-1, 1) if 0 <= i + d < len(keys) and keys[i + d] in files]
    far = [k for k in sorted(files) if k not in near]
    near_k = sorted(set(near))[0]
    far_k = far[len(far) // 2]

    def later_main(drop: str) -> tuple[str, str]:
        d = dict(files)
        d.pop(drop)
        text = mod.render_baseline(d)
        return repo.tree_with(f"{NEW_MAIN}^{{tree}}", repo.blob(text)), text

    theirs2, text2 = later_main(near_k)
    print(f"S2 drops {near_k} from main's baseline (next to a run of the branch's entries)")
    report("S2 later main, near drop", OLD_MAIN, ours, theirs2)
    ours3 = repo.tree_with(ours, repo.blob(text2))
    t3 = report("S3 main's copy put on the branch first", OLD_MAIN, ours3, theirs2)
    if t3:
        merged = repo.show(f"{t3}:{BASELINE}") + "\n"
        got = json.loads(merged)["files"]
        print(f"    merged baseline equals main's copy: {merged == text2}; entries {len(got)}; the branch's files listed in it: {sum(1 for k in got if k not in files)}")
    theirs4, _text4 = later_main(far_k)
    print(f"S4 drops {far_k} from main's baseline (far from the branch's entries)")
    t4 = report("S4 later main, far drop", OLD_MAIN, ours, theirs4)
    if t4:
        merged = repo.show(f"{t4}:{BASELINE}") + "\n"
        got = json.loads(merged)["files"]
        print(f"    merged baseline: {len(got)} entries, rendered form {mod.render_baseline(got) == merged}, holds the dropped entry: {far_k in got}")
    return 0


if __name__ == "__main__":
    sys.exit(main())
