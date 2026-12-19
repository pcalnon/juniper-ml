# Archived 2026-10-25: Phase 16 review, round 4, Lane 16P-R4A (replay and re-derivation of round 3's pass and tools) (lane 'a').
# Its own probe, copied from the lane's tmpfs scratch path 'probes/p09b_fixer_forms_with_import.py'; content unchanged below this header.
# Paths and ports inside are the lane's own. Archived by util/ad-hoc/2026-10-24_archive_phase16_lane_probes.py.
"""Lane 16P-R4A probe p09b: p09 corrected. Every case body now starts with a used top-level import, since the fixer
refuses a file with no import to place its helpers after; and every refusal's message is printed, so a REFUSE case
passes only if the open() rule refused it. Otherwise as p09:

Lane 16P-R4A probe p09: drive the freeze's CodeQL fixer end to end on scratch probes, one form per round name.

For each form a probe file named 2026-10-25_phase16_<round>_t.py is written beside copies of the fixer and the
prescreen (the fixer finds both through its own directory), with an archive-style header. The fixer is then run with
--round <round>. A form it claims to fix must be fixed, compile, leave the prescreen silent, and behave as the
original: same exit code, stdout and stderr. A form it must refuse must exit 2 with REFUSED and leave the file as it
was. The original of each probe is kept as orig_<round>.py for the comparison.
"""
import shutil
import subprocess
import sys
from pathlib import Path

LANE = Path("/tmp/claude-1000/-home-pcalnon-Development-python-Juniper-juniper-ml/537acbf9-3e35-4f0c-987e-c0012459ad15/scratchpad/lane16PR4A")
SRC = LANE / "trees" / "t_45f3281f" / "util" / "ad-hoc"
W = LANE / "work" / "fixer_forms_b"
if W.exists():
    shutil.rmtree(W)
W.mkdir(parents=True)
for n in ["2026-10-24_phase16_probes_codeql_fixes.py", "2026-10-05_codeql_python_prescreen.py"]:
    shutil.copy2(SRC / n, W / n)
FIXER = W / "2026-10-24_phase16_probes_codeql_fixes.py"
DATA = W / "data.txt"
DATA.write_text("alpha\nbeta\ngamma\n", encoding="utf-8")
JSON = W / "d.json"
JSON.write_text('{"k": [1, 2, 3]}', encoding="utf-8")
OUTF = W / "out.txt"

HEADER = (
    "# Archived 2026-10-25: Phase 16 review, round 9, Lane TEST (lane 'a').\n"
    "# Its own probe, copied from the lane's tmpfs scratch path 'probes/t.py'; content unchanged below this header.\n"
    "# Paths and ports inside are the lane's own. Archived by util/ad-hoc/2026-10-24_archive_phase16_lane_probes.py.\n"
)
D, J, O = repr(str(DATA)), repr(str(JSON)), repr(str(OUTF))

FIX = {
    "read": f"x = open({D}).read()\nprint(repr(x))\n",
    "jsonload": f"import json\nd = json.load(open({J}))\nprint(d)\n",
    "write": f"open({O}, 'w').write('hello')\nprint(len(open({O}).read()))\n",
    "forloop": f"for line in open({D}):\n    print(repr(line))\n",
    "comprehension": f"n = [ln.strip() for ln in open({D}, encoding='utf-8')]\nprint(n)\n",
    "enumerate": f"for i, ln in enumerate(open({D})):\n    print(i, repr(ln))\n",
    "enumerate_start": f"for i, ln in enumerate(open({D}), 1):\n    print(i, repr(ln))\n",
    "membership": f"print('beta\\n' in open({D}))\n",
    "unused_import_multi": "import sys, json, os\nprint(sys.version_info[0] > 0, os.sep)\n",
    "unused_import_own_line": "import os\nimport json\nimport sys\nprint(os.sep, sys.version_info[0] > 0)\n",
    "unused_global": "import sys\nvalue = 3\nleftover = value * 2\nprint(value, sys.version_info[0] > 0)\n",
    "unused_local_tuple": "import sys\ndef f():\n    mode, typ, blob = 1, 2, 3\n    return mode + blob\nprint(f(), sys.version_info[0] > 0)\n",
}
REFUSE = {
    "iter_readlines": f"for x in open({D}).readlines():\n    print(repr(x))\n",
    "iter_read5": f"for x in open({D}).read(5):\n    print(repr(x))\n",
    "iter_readline": f"for x in open({D}).readline():\n    print(repr(x))\n",
    "enum_readlines": f"for i, x in enumerate(open({D}).readlines()):\n    print(i, repr(x))\n",
    "iter_space_attr": f"for x in open({D}) .readlines():\n    print(repr(x))\n",
    "iter_subscript": f"for x in open({D})[1:]:\n    print(repr(x))\n",
    "handle": f"f = open({D})\nprint(f.read())\nf.close()\n",
}


def run(p):
    r = subprocess.run([sys.executable, "-I", str(p)], capture_output=True, text=True, cwd=W)
    return r.returncode, r.stdout, r.stderr


st = subprocess.run([sys.executable, "-I", str(FIXER), "--self-test"], capture_output=True, text=True, cwd=W)
print("SELF-TEST:", st.stdout.strip().splitlines()[-1], "| exit", st.returncode)
if st.returncode:
    print(st.stdout)

results = []
for kind, cases in (("FIX", FIX), ("REFUSE", REFUSE)):
    for k, (name, body) in enumerate(cases.items()):
        rnd = f"t{kind[0].lower()}{k:02d}"
        p = W / f"2026-10-25_phase16_{rnd}_t.py"
        if not body.startswith("import "):
            body = "import sys\nprint(sys.version_info[0] > 0)\n" + body
        text = HEADER + body
        p.write_text(text, encoding="utf-8")
        orig = W / f"orig_{rnd}.py"
        orig.write_text(text, encoding="utf-8")
        if OUTF.exists():
            OUTF.unlink()
        before = run(orig)
        r = subprocess.run([sys.executable, "-I", str(FIXER), "--round", rnd], capture_output=True, text=True, cwd=W)
        after_text = p.read_text(encoding="utf-8")
        changed = after_text != text
        if kind == "FIX":
            if OUTF.exists():
                OUTF.unlink()
            after = run(p)
            same = before == after
            hdr = [ln for ln in after_text.splitlines()[:6] if ln.startswith("# CodeQL fixes")]
            ok = r.returncode == 0 and changed and same
            results.append((ok, kind, name, r.returncode, changed, same))
            print(f"{'ok  ' if ok else 'FAIL'} FIX    {name:24s} fixer_exit={r.returncode} changed={changed} same_behaviour={same}")
            if hdr:
                print(f"       header: {hdr[0][len('# CodeQL fixes by util/ad-hoc/2026-10-24_phase16_probes_codeql_fixes.py: '):]}")
            if not same:
                print("       before:", before)
                print("       after: ", after)
            if r.returncode:
                print("       fixer said:", r.stdout.strip().replace("\n", " | ")[:300])
        else:
            msg = next((ln for ln in r.stdout.splitlines() if ln.startswith("REFUSED")), "")
            ok = r.returncode == 2 and "neither read, written, json-loaded nor iterated" in msg and not changed
            results.append((ok, kind, name, r.returncode, changed, None))
            print(f"{'ok  ' if ok else 'FAIL'} REFUSE {name:24s} fixer_exit={r.returncode} file_changed={changed} original_exit={before[0]}")
            print("       fixer said:", msg[:200])
print("SUMMARY:", sum(1 for x in results if x[0]), "of", len(results), "as required")
