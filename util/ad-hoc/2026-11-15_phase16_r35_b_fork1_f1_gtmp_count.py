#!/usr/bin/env python3
# Archived 2026-11-15: Phase 16 review, round 35, Lane 16P-R35B (adversarial on round 35's pre-launch pass and round 34's standing changes: the re-pointed cite and its like, the pre-launch conclusion, what the pass recorded, the landing's figures, the record's account of itself and the lines it moved, then h1025's landing, the G-TMP step, step 2's pin, O13, C6, item 37, the recipe, the G5 account, whether round 34 got answered, its record and what lands next) (lane 'b').
# Its own probe, copied from the lane's scratch path 'fork1/f1_gtmp_count.py'; content unchanged below this header.
# Paths and ports inside are the lane's own. Archived by util/ad-hoc/2026-10-24_archive_phase16_lane_probes.py.
"""Fork F1 (Lane 16P-R35B): gate G-TMP's count on the branch's own files, by main's checker, on a scratch tree.

For each tag: splits ``batch_<tag>.bin`` (``git cat-file --batch`` of ``catin_<tag>.txt``) into
``tree_<tag>/<path>`` beside this script, then runs the COPY of main's checker
(``tmp_path_literal_check_main.py``, blob 13695754) with ``--root tree_<tag>`` and ``--baseline`` the copy of
main's baseline (``tmp_path_literal_baseline_main.json``, blob 372c6ce1), the branch's in-scope paths as FILE
arguments (the named-files mode, which needs no git: the checker's ``check``, ``:215-237``), and splits the FAIL
lines by the kinds round 35's ``o/r35_gtmp_branch_count.py`` uses. Nothing outside this directory is written.
"""
import re
import subprocess
import sys
from pathlib import Path

HERE = Path(__file__).resolve().parent


def split(tag):
    data = (HERE / f"batch_{tag}.bin").read_bytes()
    names = [ln.split(":", 1)[1] for ln in (HERE / f"catin_{tag}.txt").read_text().splitlines() if ln]
    root = HERE / f"tree_{tag}"
    pos = 0
    for name in names:
        nl = data.index(b"\n", pos)
        header = data[pos:nl].decode()
        _sha, typ, size = header.split()
        assert typ == "blob", header
        size = int(size)
        body = data[nl + 1 : nl + 1 + size]
        pos = nl + 1 + size + 1  # the trailing newline cat-file adds
        out = root / name
        out.parent.mkdir(parents=True, exist_ok=True)
        out.write_bytes(body)
    assert pos == len(data), (pos, len(data))
    return root, names


def main(tags):
    for tag in tags:
        root, names = split(tag)
        proc = subprocess.run([sys.executable, "-I", "-B", str(HERE / "tmp_path_literal_check_main.py"), "--root", str(root), "--baseline", str(HERE / "tmp_path_literal_baseline_main.json"), *[str(root / n) for n in names]], capture_output=True, text=True, check=False)
        fails = {}
        for line in proc.stdout.splitlines():
            m = re.match(r"FAIL  (\S+)  (\d+) literal lines; the baseline allows (\d+)", line)
            if m:
                fails[m.group(1)] = int(m.group(2))
        kinds = {"passes": [0, 0], "review scripts": [0, 0], "rest": [0, 0]}
        for rel, count in fails.items():
            name = rel.rsplit("/", 1)[-1]
            if re.search(r"_ledger_round\d+(?:_prelaunch)?_corrections\.py$", name):
                k = "passes"
            elif re.search(r"_phase16_r\d+_", name):
                k = "review scripts"
            else:
                k = "rest"
            kinds[k][0] += 1
            kinds[k][1] += count
        summary = [ln for ln in proc.stdout.splitlines() if ln.startswith("summary")]
        print(f"{tag}: exit {proc.returncode} {summary}; FAIL files {len(fails)}, lines {sum(fails.values())}; " + "; ".join(f"{k} {v[0]} files {v[1]} lines" for k, v in kinds.items()))
        (HERE / f"out_gtmp_fails_{tag}.txt").write_text("".join(f"{fails[r]:5d} {r}\n" for r in sorted(fails)))
        if proc.stderr.strip():
            print("stderr:", proc.stderr.strip()[:300])


if __name__ == "__main__":
    main(sys.argv[1:])
