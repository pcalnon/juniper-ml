#!/usr/bin/env python3
# Archived 2026-11-14: Phase 16 review, round 34, Lane 16P-R34B (adversarial on round 34's pre-launch pass and round 33's standing changes: h1025's G-TMP step and landing, O13's extended and closed list, C6, the pull history, item 37, the Git state and the primary's scripts, the record, what the pass left untouched, the date rule, the ask sweep, the G5 account, the banners and the records) (lane 'b').
# Its own probe, copied from the lane's scratch path 'p_baseline_merge3.py'; content unchanged below this header.
# Paths and ports inside are the lane's own. Archived by util/ad-hoc/2026-10-24_archive_phase16_lane_probes.py.
"""Lane 16P-R34B probe: when can `update-branch` merge `main`'s G-TMP baseline with this branch's regenerated one?

Usage: p_baseline_merge3.py <base baseline (main's, at the commit the PR was last updated to)> <ours (regenerated on the merged tree)> <checker.py> <work dir>

File-level three-way merges with `git merge-file -p` (the same xdiff merge a path changed on both sides gets),
on scratch copies only. `theirs` is the base with one change, as a later `main` could make it:
  far-drop      an entry dropped that has an unchanged line between it and every inserted line of ours
  near-drop     an entry dropped that is next to an inserted line of ours
  near-lower    a count lowered on a line next to an inserted line of ours
  far-add       an entry added where ours inserts nothing nearby
  near-add      an entry added where ours inserts too (same gap)
Then the route h1025 gives for a conflict: ours := theirs (main's copy put on the branch), merged again.
Also prints how many of the base's entries lie next to a line ours inserts.
"""
from __future__ import annotations

import importlib.util
import json
import subprocess  # nosec B404 - git merge-file on scratch files only
import sys
from pathlib import Path


def load(path: str):
    spec = importlib.util.spec_from_file_location("gtmp_checker", path)
    mod = importlib.util.module_from_spec(spec)
    sys.modules["gtmp_checker"] = mod
    spec.loader.exec_module(mod)
    return mod


def merge(work: Path, name: str, ours: str, base: str, theirs: str) -> tuple[int, str]:
    d = work / name
    d.mkdir(parents=True, exist_ok=True)
    (d / "ours.json").write_text(ours, encoding="utf-8")
    (d / "base.json").write_text(base, encoding="utf-8")
    (d / "theirs.json").write_text(theirs, encoding="utf-8")
    r = subprocess.run(["git", "merge-file", "-p", str(d / "ours.json"), str(d / "base.json"), str(d / "theirs.json")], capture_output=True, text=True, check=False)  # nosec B603 B607
    (d / "merged.json").write_text(r.stdout, encoding="utf-8")
    return r.returncode, r.stdout


def main() -> int:
    base_p, ours_p, checker, work = sys.argv[1:5]
    mod = load(checker)
    work = Path(work)
    base = json.loads(Path(base_p).read_text(encoding="utf-8"))["files"]
    ours = json.loads(Path(ours_p).read_text(encoding="utf-8"))["files"]
    base_t = mod.render_baseline(base)
    ours_t = mod.render_baseline(ours)
    assert base_t == Path(base_p).read_text(encoding="utf-8"), "base is not in rendered form"
    assert ours_t == Path(ours_p).read_text(encoding="utf-8"), "ours is not in rendered form"
    keys = sorted(ours)
    inserted = [k for k in keys if k not in base]
    print(f"base: {len(base)} entries; ours: {len(ours)}; inserted by ours: {len(inserted)}; last entry of base: {sorted(base)[-1]}; of ours: {keys[-1]}")
    near = set()
    for i, k in enumerate(keys):
        if k in base:
            continue
        for j in (i - 1, i + 1):
            if 0 <= j < len(keys) and keys[j] in base:
                near.add(keys[j])
    far = [k for k in sorted(base) if k not in near]
    # "far" must have an unchanged line on both sides between it and any insertion: its own neighbours in ours are base entries
    really_far = []
    for k in far:
        i = keys.index(k)
        if all(0 <= j < len(keys) and keys[j] in base and keys[j] not in near for j in (i - 1, i + 1)):
            really_far.append(k)
    print(f"base entries next to a line ours inserts: {len(near)} of {len(base)}; with a clear unchanged line on each side: {len(really_far)}")
    blocks = 0
    prev_ins = False
    for k in keys:
        ins = k not in base
        if ins and not prev_ins:
            blocks += 1
        prev_ins = ins
    print(f"ours inserts its {len(inserted)} lines in {blocks} separate runs")

    def variant(change) -> str:
        d = dict(base)
        change(d)
        return mod.render_baseline(d)

    near_k = sorted(near)[len(near) // 2]
    far_k = really_far[len(really_far) // 2]
    lower_k = next((k for k in sorted(near) if base[k] > 1), None)
    cases = {
        "far-drop": variant(lambda d: d.pop(far_k)),
        "near-drop": variant(lambda d: d.pop(near_k)),
        "far-add": variant(lambda d: d.__setitem__(far_k + ".zz.py", 1)),
        "near-add": variant(lambda d: d.__setitem__(inserted[len(inserted) // 2] + ".zz.py", 1)),
    }
    if lower_k:
        cases["near-lower"] = variant(lambda d: d.__setitem__(lower_k, base[lower_k] - 1))
    print(f"far entry used: {far_k}; near entry used: {near_k}; lowered: {lower_k}")
    for name, theirs_t in cases.items():
        rc, out = merge(work, name, ours_t, base_t, theirs_t)
        ok = False
        note = ""
        if rc == 0:
            try:
                files = json.loads(out)["files"]
                ok = mod.render_baseline(files) == out
                note = f"merged file: {len(files)} entries, rendered form: {ok}"
            except ValueError as exc:
                note = f"merged file is not JSON: {exc}"
        else:
            note = f"{out.count('<<<<<<<')} conflict hunk(s)"
        print(f"{name:10s}: git merge-file exit {rc} ({'clean' if rc == 0 else 'CONFLICT' if rc > 0 else 'error'}); {note}")
        # the route for a conflict: main's copy put on the branch, then merged again
        rc2, out2 = merge(work, name + "_mains_copy_first", theirs_t, base_t, theirs_t)
        print(f"{'':10s}  after ours := theirs: exit {rc2}; equals theirs: {out2 == theirs_t}")
    return 0


if __name__ == "__main__":
    sys.exit(main())
