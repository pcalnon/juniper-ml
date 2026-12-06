# Archived 2026-10-25: Phase 16 review, round 4, Lane 16P-R4A (replay and re-derivation of round 3's pass and tools) (lane 'a').
# Its own probe, copied from the lane's tmpfs scratch path 'probes/p17_fixer_v2_and_forms_in_probes.py'; content unchanged below this header.
# Paths and ports inside are the lane's own. Archived by util/ad-hoc/2026-10-24_archive_phase16_lane_probes.py.
"""Lane 16P-R4A probe p17:
A. The fixer at 5b6fdb57 (its second version) on `for x in open(A).readlines():`, `.read(5)` and `.readline()` in a
   for loop: does it write, do its own gates (compile, prescreen silent) pass, and does the result then crash where the
   original ran? (The ledger: "Its second still did so ... turning working code into a crash that its own gates passed".)
B. "no archived probe has that form": in every Phase 16 round probe at 45f3281f, every `_p16_lines(` call followed by
   '.' or '[' (a crash the fixer could have introduced), and in every probe's lane source (read-only, old scratch), every
   iterated `open(...)` with an attribute or subscript on the call.
"""
import re
import shutil
import subprocess
import sys
from pathlib import Path

LANE = Path("/tmp/claude-1000/-home-pcalnon-Development-python-Juniper-juniper-ml/537acbf9-3e35-4f0c-987e-c0012459ad15/scratchpad/lane16PR4A")
OLD = Path("/tmp/claude-1000/-home-pcalnon-Development-python-Juniper-juniper-ml/b153cc3a-46db-4512-b6c0-d953d1375d00/scratchpad")
T5B = LANE / "trees" / "t_5b6fdb57" / "util" / "ad-hoc"
T45 = LANE / "trees" / "t_45f3281f" / "util" / "ad-hoc"
W = LANE / "work" / "fixer_v2"
if W.exists():
    shutil.rmtree(W)
W.mkdir(parents=True)
for n in ["2026-10-24_phase16_probes_codeql_fixes.py", "2026-10-05_codeql_python_prescreen.py"]:
    shutil.copy2(T5B / n, W / n)
DATA = W / "data.txt"
DATA.write_text("alpha\nbeta\ngamma\n", encoding="utf-8")
D = repr(str(DATA))
HEADER = ("# Archived 2026-10-24: Phase 16 review, round 9, Lane TEST (lane 'a').\n"
          "# Its own probe, copied from the lane's tmpfs scratch path 'probes/t.py'; content unchanged below this header.\n"
          "# Paths and ports inside are the lane's own. Archived by util/ad-hoc/2026-10-24_archive_phase16_lane_probes.py.\n")
CASES = {"readlines": f"for x in open({D}).readlines():\n", "read5": f"for x in open({D}).read(5):\n", "readline": f"for x in open({D}).readline():\n"}
print("A. the fixer at 5b6fdb57:")
for k, (name, loop) in enumerate(CASES.items()):
    rnd = f"tv{k}"
    body = "import sys\nprint(sys.version_info[0] > 0)\n" + loop + "    print(repr(x))\n"
    p = W / f"2026-10-24_phase16_{rnd}_t.py"
    p.write_text(HEADER + body, encoding="utf-8")
    o = W / f"orig_{rnd}.py"
    o.write_text(HEADER + body, encoding="utf-8")
    before = subprocess.run([sys.executable, "-I", str(o)], capture_output=True, text=True)
    fx = subprocess.run([sys.executable, "-I", str(W / "2026-10-24_phase16_probes_codeql_fixes.py"), "--round", rnd], capture_output=True, text=True, cwd=W)
    after = subprocess.run([sys.executable, "-I", str(p)], capture_output=True, text=True)
    line = next((ln for ln in p.read_text(encoding="utf-8").splitlines() if ln.startswith("for x in")), "")
    err = (after.stderr.strip().splitlines() or [""])[-1]
    print(f"   {name:10s} original exit {before.returncode}; fixer exit {fx.returncode} ({fx.stdout.strip().splitlines()[-1][:60]}); now: {line[:50]!r}; fixed exit {after.returncode} {err[:80]}")

print("B. the archived round probes and their sources:")
bad_fixed = []
for p in sorted(T45.glob("2026-10-2[0-9]_phase16_r[123]_*.py")):
    for i, ln in enumerate(p.read_text(encoding="utf-8").splitlines(), 1):
        for m in re.finditer(r"_p16_lines\(", ln):
            # find the matching paren
            depth, j = 0, m.end() - 1
            while j < len(ln):
                if ln[j] == "(":
                    depth += 1
                elif ln[j] == ")":
                    depth -= 1
                    if depth == 0:
                        break
                j += 1
            after = ln[j + 1:].lstrip()
            if after.startswith((".", "[")):
                bad_fixed.append((p.name, i, ln.strip()[:100]))
n_calls = sum(len(re.findall(r"(?<![\w.])_p16_lines\((?!\*)", p.read_text(encoding="utf-8"))) for p in T45.glob("2026-10-2[0-9]_phase16_r[123]_*.py"))
print(f"   _p16_lines call sites (not the helper's own def body): {n_calls}; followed by '.' or '[': {len(bad_fixed)} {bad_fixed[:3]}")
LANEDIR = {("1", "a"): "lane16PA", ("1", "b"): "lane16PB", ("1", "c"): "lane16PC", ("2", "a"): "lane16PR2A", ("2", "b"): "lane16PR2B", ("3", "a"): "lane16PR3A", ("3", "b"): "lane16PR3B"}
src_hits = []
n_src = 0
for p in sorted(T45.glob("2026-10-2[0-9]_phase16_r[123]_*.py")):
    head = "\n".join(p.read_text(encoding="utf-8").splitlines()[:5])
    rnd, lane = re.match(r"2026-10-2\d_phase16_r(\d)_([abc])_", p.name).groups()
    rel = re.search(r"scratch path '([^']+)'", head).group(1)
    src = (OLD / LANEDIR[(rnd, lane)] / rel).read_text(encoding="utf-8")
    n_src += 1
    for i, ln in enumerate(src.splitlines(), 1):
        for m in re.finditer(r"(?<![\w.])open\(", ln):
            depth, j = 0, m.end() - 1
            while j < len(ln):
                if ln[j] == "(":
                    depth += 1
                elif ln[j] == ")":
                    depth -= 1
                    if depth == 0:
                        break
                j += 1
            before, after = ln[:m.start()], ln[j + 1:]
            iterated = before.rstrip().endswith(" in") or before.endswith("enumerate(")
            if iterated and after.lstrip().startswith((".", "[")) and not before.lstrip().startswith("with "):
                src_hits.append((p.name, i, ln.strip()[:100]))
print(f"   lane sources read: {n_src}; iterated open() with an attribute or subscript: {len(src_hits)}")
for h in src_hits[:10]:
    print("     ", h)
