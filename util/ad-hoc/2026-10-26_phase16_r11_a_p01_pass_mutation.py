#!/usr/bin/env python3
# Archived 2026-10-26: Phase 16 review, round 11, Lane 16P-R11A (replay and re-derivation of round 10's pass, records, probes and docstring change) (lane 'a').
# Its own probe, copied from the lane's scratch path 'p01_pass_mutation.py'; content unchanged below this header.
# Paths and ports inside are the lane's own. Archived by util/ad-hoc/2026-10-24_archive_phase16_lane_probes.py.
"""Lane 16P-R11A probe 01: does round 10's pass stop before writing anything when a match is missing or doubled?

Run from this lane's scratch directory. ``mut/`` holds fresh ``0f552d03`` extractions of the pass's 7 files, and
``replay_pre_sha.txt`` holds the hashes taken after the replay tree's ``--check`` run (so equality with ``mut/``
shows ``--check`` wrote nothing). Two controls are then run on copies of ``mut/``: a file missing one substitution's
old string (the last one), and a file holding one old string twice; each must exit non-zero and leave every file as it
was.
"""

import hashlib
import shutil
import subprocess
import sys
from pathlib import Path

HERE = Path(__file__).resolve().parent
PASS = HERE / "pass_r10.py"
MUT = HERE / "mut"


def shas(root):
    out = {}
    for p in sorted(root.rglob("*")):
        if p.is_file() and p.suffix == ".md":
            out[str(p.relative_to(root))] = hashlib.sha256(p.read_bytes()).hexdigest()
    return out


def load_subs():
    ns = {"__name__": "pass_r10"}
    exec(compile(PASS.read_text(encoding="utf-8"), str(PASS), "exec"), ns)
    return ns["SUBS"]


def run_pass(root, *extra):
    shutil.copy(PASS, root / "util" / "ad-hoc" / "pass.py")
    r = subprocess.run([sys.executable, "util/ad-hoc/pass.py", *extra], cwd=root, capture_output=True, text=True)
    (root / "util" / "ad-hoc" / "pass.py").unlink()
    return r


def main():
    pre = {}
    for line in (HERE / "replay_pre_sha.txt").read_text().splitlines():
        h, p = line.split(None, 1)
        pre[p.strip()] = h
    got = shas(MUT)
    print("check-wrote-nothing:", pre == got, f"({len(got)} files)")

    subs = load_subs()
    # Control A: remove the LAST substitution's old string from its file.
    a = HERE / "mutA"
    if a.exists():
        shutil.rmtree(a)
    shutil.copytree(MUT, a)
    path, old, _new = subs[-1]
    f = a / path
    t = f.read_text(encoding="utf-8")
    assert t.count(old) == 1
    f.write_text(t.replace(old, old[:-1] + "#", 1), encoding="utf-8")
    before = shas(a)
    r = run_pass(a)
    after = shas(a)
    print("controlA (last sub missing): exit", r.returncode, "| files unchanged:", before == after, "|", (r.stderr or r.stdout).strip()[:160])

    # Control B: duplicate the FIRST substitution's old string in its file.
    b = HERE / "mutB"
    if b.exists():
        shutil.rmtree(b)
    shutil.copytree(MUT, b)
    path, old, _new = subs[0]
    f = b / path
    t = f.read_text(encoding="utf-8")
    f.write_text(t + "\n" + old + "\n", encoding="utf-8")
    before = shas(b)
    r = run_pass(b)
    after = shas(b)
    print("controlB (first sub doubled): exit", r.returncode, "| files unchanged:", before == after, "|", (r.stderr or r.stdout).strip()[:160])

    # Control C: --check on an unmutated copy writes nothing and exits 0.
    c = HERE / "mutC"
    if c.exists():
        shutil.rmtree(c)
    shutil.copytree(MUT, c)
    before = shas(c)
    r = run_pass(c, "--check")
    after = shas(c)
    print("controlC (--check clean): exit", r.returncode, "| files unchanged:", before == after, "|", r.stdout.strip()[:120])

    # Overlap census: does any substitution's old string also occur in an EARLIER substitution's new string?
    overl = []
    for k, (pk, ok, _nk) in enumerate(subs):
        for j in range(k):
            pj, _oj, nj = subs[j]
            if pj == pk and ok in nj:
                overl.append((j, k))
    print("old-in-earlier-new overlaps:", overl)
    per = {}
    for p, _o, _n in subs:
        per[p] = per.get(p, 0) + 1
    print("subs:", len(subs), {Path(k).name[:40]: v for k, v in per.items()})
    return 0


if __name__ == "__main__":
    sys.exit(main())
