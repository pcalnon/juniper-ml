#!/usr/bin/env python3
# Archived 2026-10-28: Phase 16 review, round 14, Lane 16P-R14B (adversarial on round 13's changes: the G-TMP step's signed path through a DIRTY #2360, the log copies, the trio's run directory per command and 8211, canopy#776) (lane 'b').
# Its own probe, copied from the lane's scratch path 'p01_three_commit_files.py'; content unchanged below this header.
# Paths and ports inside are the lane's own. Archived by util/ad-hoc/2026-10-24_archive_phase16_lane_probes.py.
# CodeQL fixes by util/ad-hoc/2026-10-24_phase16_probes_codeql_fixes.py: 0 open() closed; renamed: out_m -> _out_m, rc_m -> _rc_m.
"""Lane 16P-R14B probe p01: model h1025's three-commit path through a DIRTY #2360, file by file.

Inputs (in ``mt/``, extracted with ``git show``): ``pr_<f>`` (#2360's head ``96c54b9f``), ``base_<f>``
(the merge base ``ff6cc37d``) and ``main_<f>`` (``main`` at ``9b1f4db7``), plus ``diff3_<f>`` from
``git merge-file -p --diff3 -L pr -L base -L main pr base main`` for the three conflicted files.

1. Commit 1's file: #2360's text with every conflict's "pr" section replaced by its "base" section.
2. The update-branch merge: ``git merge-file -p`` of (commit 1's file, base, main); exit 0 = clean.
3. Commit 3's file: the merge with #2360's conflicted lines put back beside main's (after them), and the
   AGENTS.md suite count set to the number of unittest invocations in the final ci.yml regression step.
4. The union resolution of the original conflict (pr section, then main section), and a comparison.

Writes ``t1_<f>``, ``t2_<f>``, ``t3_<f>`` and ``union_<f>`` in ``mt/`` and prints a summary. Runs no git
command that writes anything but ``git merge-file -p`` (stdout only).
"""

import re
import subprocess
import sys
from pathlib import Path

MT = Path(__file__).resolve().parent / "mt"
FILES = {"ci": "ci.yml", "AGENTS": "AGENTS.md", "REFERENCE": "REFERENCE.md"}


def parse_diff3(text):
    """Return a list of segments: ("ctx", lines) or ("conf", pr_lines, base_lines, main_lines)."""
    segs = []
    lines = text.splitlines(keepends=True)
    i = 0
    ctx = []
    while i < len(lines):
        ln = lines[i]
        if ln.startswith("<<<<<<< pr"):
            if ctx:
                segs.append(("ctx", ctx))
                ctx = []
            pr, base, main = [], [], []
            i += 1
            while not lines[i].startswith("||||||| base"):
                pr.append(lines[i])
                i += 1
            i += 1
            while not lines[i].startswith("======="):
                base.append(lines[i])
                i += 1
            i += 1
            while not lines[i].startswith(">>>>>>> main"):
                main.append(lines[i])
                i += 1
            segs.append(("conf", pr, base, main))
        else:
            ctx.append(ln)
        i += 1
    if ctx:
        segs.append(("ctx", ctx))
    return segs


def build(segs, pick):
    out = []
    for s in segs:
        if s[0] == "ctx":
            out.extend(s[1])
        else:
            out.extend(pick(s[1], s[2], s[3]))
    return "".join(out)


def merge_file(ours, base, theirs):
    proc = subprocess.run(["git", "merge-file", "-p", str(ours), str(base), str(theirs)], capture_output=True, text=True, check=False)
    return proc.returncode, proc.stdout


def unittest_count(ci_text):
    """Count `-m unittest` invocations in the regression step (non-comment lines), as the wiring test reads it."""
    pat = re.compile(r"(?<![A-Za-z0-9_./-])tests/(test_[A-Za-z0-9_]+\.py)\b")
    m = re.search(r"- name: Run Python regression tests\n(.*?)\n      - name: ", ci_text, re.S)
    body = m.group(1) if m else ""
    found = []
    for raw in body.splitlines():
        line = raw.strip()
        if not line or line.startswith("#"):
            continue
        line = re.split(r"\s#", line, maxsplit=1)[0]
        if "-m unittest" not in line:
            continue
        found.extend(pat.findall(line))
    return found


def ref_list(ref_text):
    pat = re.compile(r"(?<![A-Za-z0-9_./-])tests/(test_[A-Za-z0-9_]+\.py)\b")
    found = []
    for raw in ref_text.splitlines():
        line = raw.strip()
        if not line or line.startswith("#"):
            continue
        line = re.split(r"\s#", line, maxsplit=1)[0]
        if "-m unittest" not in line:
            continue
        found.extend(pat.findall(line))
    return found


def main():
    report = {}
    for key, name in FILES.items():
        segs = parse_diff3((MT / f"diff3_{name}").read_text(encoding="utf-8"))
        confs = [s for s in segs if s[0] == "conf"]
        t1 = build(segs, lambda pr, base, main: base)
        (MT / f"t1_{name}").write_text(t1, encoding="utf-8")
        union = build(segs, lambda pr, base, main: main + pr)
        (MT / f"union_{name}").write_text(union, encoding="utf-8")
        rc, t2 = merge_file(MT / f"t1_{name}", MT / f"base_{name}", MT / f"main_{name}")
        (MT / f"t2_{name}").write_text(t2, encoding="utf-8")
        report[name] = {"conflicts": len(confs), "t2_clean": rc == 0, "t1_eq_pr": t1 == (MT / f"pr_{name}").read_text(encoding="utf-8"), "t2_eq_main": t2 == (MT / f"main_{name}").read_text(encoding="utf-8")}
        for j, (_k, pr, base, main_) in enumerate(confs):
            report[name][f"conf{j}"] = {"pr_lines": len(pr), "base_lines": len(base), "main_lines": len(main_), "base_text": "".join(base)[:120]}
    # Commit 3: restore #2360's lines beside main's in ci.yml and REFERENCE.md (main's first, then #2360's).
    pr_ci = (MT / "pr_ci.yml").read_text(encoding="utf-8")
    main_ci = (MT / "main_ci.yml").read_text(encoding="utf-8")
    base_ci = (MT / "base_ci.yml").read_text(encoding="utf-8")
    t2_ci = (MT / "t2_ci.yml").read_text(encoding="utf-8")
    segs_ci = parse_diff3((MT / "diff3_ci.yml").read_text(encoding="utf-8"))
    conf_ci = [s for s in segs_ci if s[0] == "conf"][0]
    main_block = "".join(conf_ci[3])
    pr_block = "".join(conf_ci[1])
    assert t2_ci.count(main_block) == 1
    t3_ci = t2_ci.replace(main_block, main_block + pr_block, 1)
    (MT / "t3_ci.yml").write_text(t3_ci, encoding="utf-8")
    t2_ref = (MT / "t2_REFERENCE.md").read_text(encoding="utf-8")
    segs_ref = parse_diff3((MT / "diff3_REFERENCE.md").read_text(encoding="utf-8"))
    conf_ref = [s for s in segs_ref if s[0] == "conf"][0]
    mref = "".join(conf_ref[3])
    pref = "".join(conf_ref[1])
    assert t2_ref.count(mref) == 1
    t3_ref = t2_ref.replace(mref, mref + pref, 1)
    (MT / "t3_REFERENCE.md").write_text(t3_ref, encoding="utf-8")
    n_t3 = len(unittest_count(t3_ci))
    t2_ag = (MT / "t2_AGENTS.md").read_text(encoding="utf-8")
    old = "the full ordered list of 226 `python3 -m unittest`"
    assert t2_ag.count(old) == 1, t2_ag.count(old)
    t3_ag = t2_ag.replace(old, f"the full ordered list of {n_t3} `python3 -m unittest`", 1)
    (MT / "t3_AGENTS.md").write_text(t3_ag, encoding="utf-8")
    union_ag = (MT / "union_AGENTS.md").read_text(encoding="utf-8")
    print("per-file:", report)
    print("unittest invocations: base", len(unittest_count(base_ci)), "pr", len(unittest_count(pr_ci)), "main", len(unittest_count(main_ci)), "t1", len(unittest_count((MT / "t1_ci.yml").read_text(encoding="utf-8"))), "t2", len(unittest_count(t2_ci)), "t3", n_t3)
    print("REFERENCE list: base", len(ref_list((MT / "base_REFERENCE.md").read_text(encoding="utf-8"))), "pr", len(ref_list((MT / "pr_REFERENCE.md").read_text(encoding="utf-8"))), "main", len(ref_list((MT / "main_REFERENCE.md").read_text(encoding="utf-8"))), "t2", len(ref_list(t2_ref)), "t3", len(ref_list(t3_ref)))
    print("t3 ci list == t3 ref list (as sets):", set(unittest_count(t3_ci)) == set(ref_list(t3_ref)), "| same order:", unittest_count(t3_ci) == ref_list(t3_ref))
    print("t3 ci dupes:", sorted({s for s in unittest_count(t3_ci) if unittest_count(t3_ci).count(s) > 1}))
    print("t3_ci == union_ci:", t3_ci == (MT / "union_ci.yml").read_text(encoding="utf-8"))
    print("t3_ref == union_ref:", t3_ref == (MT / "union_REFERENCE.md").read_text(encoding="utf-8"))
    # AGENTS.md: the union keeps both count lines; compare t3 with main+pr except the count line.
    print("t3_AGENTS count line:", [l for l in t3_ag.splitlines() if "full ordered list of" in l])
    print("union_AGENTS count lines:", [l for l in union_ag.splitlines() if "full ordered list of" in l])
    # Every main change (base->main) and every pr change (base->pr) present in t3: check via merge of t3 against each side.
    for name in FILES.values():
        t3p = MT / f"t3_{name}"
        _rc_m, _out_m = merge_file(MT / f"main_{name}", MT / f"base_{name}", t3p)
        # If t3 contains all of main's changes, merging main into t3 over base yields t3 unchanged.
        rc_mm, out_mm = merge_file(t3p, MT / f"base_{name}", MT / f"main_{name}")
        rc_pp, out_pp = merge_file(t3p, MT / f"base_{name}", MT / f"pr_{name}")
        t3 = t3p.read_text(encoding="utf-8")
        print(f"{name}: merge(t3, base, main) clean={rc_mm == 0} unchanged={out_mm == t3} | merge(t3, base, pr) clean={rc_pp == 0} unchanged={out_pp == t3}")
    return 0


if __name__ == "__main__":
    sys.exit(main())
