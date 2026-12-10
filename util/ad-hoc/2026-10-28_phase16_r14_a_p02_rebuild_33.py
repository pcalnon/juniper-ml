#!/usr/bin/env python3
# Archived 2026-10-28: Phase 16 review, round 14, Lane 16P-R14A (replay and re-derivation of round 13's pass, records, probes, the G5 tool's three new refusals and the archive of round 12's rebuild check) (lane 'a').
# Its own probe, copied from the lane's scratch path 'p02_rebuild_33.py'; content unchanged below this header.
# Paths and ports inside are the lane's own. Archived by util/ad-hoc/2026-10-24_archive_phase16_lane_probes.py.
"""Lane 16P-R14A p02: rebuild round 13's 33 new archived files from their sources and compare with c5bb0300's.

For each ``util/ad-hoc/2026-10-28_phase16_r1[23]_*.py`` in ext/c5bb0300 (an extraction of ``git archive c5bb0300``):
read its archive header (label, lane, round, the scratch path), find its source in round 13's (or round 12's)
gitignored scratch, rebuild ``shebang + header(...) + body`` with the archiver's own ``header()`` (imported from
c5bb0300's copy), write the rebuilds under rebuild/util/ad-hoc/ beside copies of c5bb0300's CodeQL fixer and
prescreen, run the fixer there (``--round r13`` and ``--round r12``), and compare each result byte for byte with the
archived file. Also reports each source's mtime against the archive runs' outputs, and whether any source holds the
G5 needle. Run with TMPDIR set to a repository tmp/ (the fixer calls mktemp -d).
"""

import importlib.util
import os
import re
import shutil
import subprocess
import sys
from pathlib import Path

HERE = Path(__file__).resolve().parent
WT = HERE.parents[2]
EXT = HERE / "ext" / "c5bb0300" / "util" / "ad-hoc"
R13 = WT / "tmp" / "phase16-round13"
R12 = WT / "tmp" / "phase16-round12"
SRC = {("13", "a"): R13 / "lane16PR13A", ("13", "b"): R13 / "lane16PR13B", ("13", "o"): R13 / "orch", ("12", "o"): R12 / "orch"}
RUNS = {("13", "a"): R13 / "r13_archive_run.txt", ("13", "b"): R13 / "r13_archive_run.txt", ("13", "o"): R13 / "o" / "r13_archive_run.txt", ("12", "o"): R13 / "o12" / "r12_archive_run.txt"}
OUT = HERE / "rebuild" / "util" / "ad-hoc"
H1 = re.compile(r"^# Archived (?P<date>\S+): Phase 16 review, round (?P<round>\d+), (?P<label>.*) \(lane '(?P<lane>\w)'\)\.$")
H2 = re.compile(r"^# Its own probe, copied from the lane's (?:tmpfs )?scratch path '(?P<rel>[^']+)'; content unchanged below this header\.$")
NEEDLE = "/home/" + "pcalnon"


def load_archiver():
    spec = importlib.util.spec_from_file_location("archiver", EXT / "2026-10-24_archive_phase16_lane_probes.py")
    mod = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(mod)
    return mod


def main():
    arch = load_archiver()
    files = sorted(EXT.glob("2026-10-28_phase16_r1[23]_*.py"))
    print("archived files:", len(files))
    if OUT.exists():
        shutil.rmtree(OUT)
    OUT.mkdir(parents=True)
    for tool in ("2026-10-24_phase16_probes_codeql_fixes.py", "2026-10-05_codeql_python_prescreen.py"):
        shutil.copyfile(EXT / tool, OUT / tool)
    meta = {}
    for f in files:
        lines = f.read_text(encoding="utf-8").splitlines()
        k = 1 if lines[0].startswith("#!") else 0
        m1, m2 = H1.match(lines[k]), H2.match(lines[k + 1])
        if not (m1 and m2):
            print("HEADER?", f.name)
            continue
        key = (m1["round"], m1["lane"])
        src = SRC[key] / m2["rel"]
        want = f"{m1['date']}_phase16_r{m1['round']}_{m1['lane']}_{m2['rel'].replace('/', '_')}"
        if want != f.name:
            print("NAME MISMATCH", f.name, want)
        text = src.read_bytes().decode("utf-8", errors="replace")
        body, shebang = text, ""
        if body.startswith("#!"):
            first, _, body = body.partition("\n")
            shebang = first + "\n"
        rebuilt = shebang + arch.header(m1["date"], int(m1["round"]), m1["lane"], m1["label"], m2["rel"]) + body
        (OUT / f.name).write_text(rebuilt, encoding="utf-8")
        run_mtime = RUNS[key].stat().st_mtime
        meta[f.name] = (src, src.stat().st_mtime <= run_mtime, NEEDLE in text)
    env = dict(os.environ)
    for rnd in ("r13", "r12"):
        r = subprocess.run([sys.executable, "-B", str(OUT / "2026-10-24_phase16_probes_codeql_fixes.py"), "--round", rnd], capture_output=True, text=True, env=env)
        print(f"fixer --round {rnd}: rc {r.returncode}:", (r.stdout + r.stderr).strip().replace("\n", " | ")[:400])
    same = 0
    for f in files:
        got = (OUT / f.name).read_bytes()
        exp = f.read_bytes()
        src, older, needle = meta[f.name]
        ok = got == exp
        same += ok
        print(f"{'IDENTICAL' if ok else 'DIFFERS  '} src-older-than-run={older} needle-in-src={needle} {f.name}")
    print(f"{same} of {len(files)} identical after rebuild + fixer")
    # Compile each archived file.
    bad = 0
    for f in files:
        try:
            compile(f.read_text(encoding="utf-8"), str(f), "exec")
        except SyntaxError as e:
            bad += 1
            print("COMPILE FAIL", f.name, e)
    print(f"compile: {len(files) - bad} of {len(files)} compile")


if __name__ == "__main__":
    main()
