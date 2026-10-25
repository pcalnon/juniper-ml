#!/usr/bin/env python3
# Archived 2026-10-25: Phase 16 review, round 3, Lane 16P-R3A (replay and re-derivation of round 2's pass and tools) (lane 'a').
# Its own probe, copied from the lane's tmpfs scratch path 'cq/refusal_tests.py'; content unchanged below this header.
# Paths and ports inside are the lane's own. Archived by util/ad-hoc/2026-10-24_archive_phase16_lane_probes.py.
"""Drive the freeze's CodeQL fixer on scratch copies: which open() forms does it refuse, and are its fixes faithful?

Each case is one probe in its own round (the fixer stops at its first refusal), in a scratch copy of util/ad-hoc
holding only the fixer and the prescreen. For each case: the fixer's exit code and verdict, and for a written fix,
the original and the fixed probe both run on the same input file, comparing exit code, stdout and stderr.

Usage: refusal_tests.py <freeze_adhoc> <work_dir>
"""
import shutil
import subprocess
import sys
from pathlib import Path

adhoc, work = Path(sys.argv[1]), Path(sys.argv[2])
if work.exists():
    shutil.rmtree(work)
work.mkdir(parents=True)
for n in ("2026-10-24_phase16_probes_codeql_fixes.py", "2026-10-05_codeql_python_prescreen.py"):
    shutil.copy2(adhoc / n, work / n)
data = work / "input.txt"
data.write_text("alpha\nbeta\ngamma\n", encoding="utf-8")
jdata = work / "input.json"
jdata.write_text('{"k": [1, 2, 3]}\n', encoding="utf-8")

HDR = "# Archived (test)\n# Paths and ports inside are the lane's own. (test)\n"
CASES = [
    # (id, body, expect: "refuse" or "fix", input path)
    ("R1_f_then_read", "import sys\nf = open(sys.argv[1])\nprint(f.read())\n", "refuse", data),
    ("R2_readline", "import sys\nx = open(sys.argv[1]).readline()\nprint(x)\n", "refuse", data),
    ("R3_readlines", "import sys\nx = open(sys.argv[1]).readlines()\nprint(x)\n", "refuse", data),
    ("R4_next", "import sys\nx = next(open(sys.argv[1]))\nprint(x)\n", "refuse", data),
    ("R5_json_load_kw", "import json\nimport sys\nd = json.load(open(sys.argv[1]), object_hook=dict)\nprint(d)\n", "refuse", jdata),
    ("R6_dump_into_open_w", "import json\nimport sys\njson.dump({}, open(sys.argv[1] + '.out', 'w'))\nprint('ok')\n", "refuse", data),
    ("R7_for_in_readlines", "import sys\nfor line in open(sys.argv[1]).readlines():\n    print(line.strip())\n", "refuse?", data),
    ("R8_for_in_read_n", "import sys\nfor c in open(sys.argv[1]).read(5):\n    print(c)\n", "refuse?", data),
    ("R9_for_in_readline", "import sys\nfor c in open(sys.argv[1]).readline():\n    print(c)\n", "refuse?", data),
    ("F1_read", "import sys\nt = open(sys.argv[1]).read()\nprint(t)\n", "fix", data),
    ("F2_json_load", "import json\nimport sys\nd = json.load(open(sys.argv[1]))\nprint(d)\n", "fix", jdata),
    ("F3_write", "import sys\nopen(sys.argv[1] + '.w', 'w').write('hi')\nprint(open(sys.argv[1] + '.w').read())\n", "fix", data),
    ("F4_for", "import sys\nfor line in open(sys.argv[1]):\n    print(line.strip())\n", "fix", data),
    ("F5_comprehension", "import sys\nrows = [ln.strip() for ln in open(sys.argv[1])]\nprint(rows)\n", "fix", data),
    ("F6_enumerate", "import sys\nfor i, ln in enumerate(open(sys.argv[1])):\n    print(i, ln.strip())\n", "fix", data),
    ("F7_enumerate_start", "import sys\nfor i, ln in enumerate(open(sys.argv[1]), 1):\n    print(i, ln.strip())\n", "fix", data),
    ("F8_genexp_sum", "import sys\nn = sum(1 for _ in open(sys.argv[1]))\nprint(n)\n", "fix", data),
    ("F9_membership", "import sys\nprint('beta\\n' in open(sys.argv[1]))\n", "fix", data),
]


def run(path, inp):
    r = subprocess.run([sys.executable, "-I", "-B", str(path), str(inp)], capture_output=True, text=True, cwd=str(work), check=False)
    return r.returncode, r.stdout, r.stderr.strip().splitlines()[-1] if r.stderr.strip() else ""


for k, (cid, body, expect, inp) in enumerate(CASES):
    rnd = f"rT{k:02d}"
    p = work / f"2026-10-24_phase16_{rnd}_{cid}.py"
    original = HDR + body
    p.write_text(original, encoding="utf-8")
    orig_copy = work / f"orig_{cid}.py"
    orig_copy.write_text(original, encoding="utf-8")
    r = subprocess.run([sys.executable, "-I", "-B", str(work / "2026-10-24_phase16_probes_codeql_fixes.py"), "--round", rnd], capture_output=True, text=True, cwd=str(work), check=False, env={"TMPDIR": str(work), "PATH": "/usr/bin:/bin"})
    verdict = "REFUSED" if r.returncode == 2 else ("FIXED" if r.returncode == 0 and p.read_text(encoding="utf-8") != original else f"exit {r.returncode}")
    line = f"{cid:<22} expect {expect:<8} -> {verdict:<8}"
    if verdict == "FIXED":
        fixed_lines = [ln for ln in p.read_text(encoding="utf-8").splitlines() if "_p16_" in ln and not ln.startswith(("def ", "    ", "#"))]
        a = run(orig_copy, inp)
        b = run(p, inp)
        line += f" | {fixed_lines[-1].strip()[:60]:<60} | runs {'SAME' if a == b else 'DIFFER'}"
        if a != b:
            line += f" orig={a[0]},{a[1][:40]!r},{a[2][:60]!r} fixed={b[0]},{b[1][:40]!r},{b[2][:80]!r}"
    elif verdict == "REFUSED":
        line += " | " + r.stdout.strip().splitlines()[-1][:110]
    else:
        line += " | " + (r.stdout + r.stderr).strip().replace("\n", " / ")[:200]
    print(line)
