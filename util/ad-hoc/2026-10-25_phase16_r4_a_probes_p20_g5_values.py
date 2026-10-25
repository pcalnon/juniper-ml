# Archived 2026-10-25: Phase 16 review, round 4, Lane 16P-R4A (replay and re-derivation of round 3's pass and tools) (lane 'a').
# Its own probe, copied from the lane's tmpfs scratch path 'probes/p20_g5_values.py'; content unchanged below this header.
# Paths and ports inside are the lane's own. Archived by util/ad-hoc/2026-10-24_archive_phase16_lane_probes.py.
"""Lane 16P-R4A probe p20: evaluate, on this host, each of the 77 rewritten home-path assignments in the 70 G5-marked
probes at 45f3281f against its original (from the rewrite's own reverse()), and require equality: a str form must give
the identical string, a Path form an equal Path. Only the right-hand side is evaluated, in a namespace holding only Path
and str (the expressions are a string literal, Path("..."), str(Path.home()) + "...", or Path.home() / "...")."""
import importlib.util
from pathlib import Path

LANE = Path("/tmp/claude-1000/-home-pcalnon-Development-python-Juniper-juniper-ml/537acbf9-3e35-4f0c-987e-c0012459ad15/scratchpad/lane16PR4A")
T45 = LANE / "trees" / "t_45f3281f" / "util" / "ad-hoc"
spec = importlib.util.spec_from_file_location("g5", LANE / "objs" / "g5_rewrite.py")
g5 = importlib.util.module_from_spec(spec)
spec.loader.exec_module(g5)
NS = {"Path": Path, "str": str, "__builtins__": {}}
n = ok = 0
rests = []
for p in sorted(T45.glob("2026-10-10_phase12_r*_*.py")):
    t = p.read_text(encoding="utf-8")
    if g5.MARKER not in t:
        continue
    for ln in t.splitlines():
        for rx, kind in ((g5.REV_STR, "str"), (g5.REV_PATH, "Path")):
            m = rx.match(ln)
            if not m:
                continue
            orig_line = g5.reverse(ln + "\n").rstrip("\n")
            rhs_new = ln[len(m["lead"]):len(ln) - len(m["tail"])]
            m0 = (g5.STR_FORM if kind == "str" else g5.PATH_FORM).match(orig_line)
            rhs_old = orig_line[len(m0["lead"]):len(orig_line) - len(m0["tail"])]
            a, b = eval(rhs_old, NS), eval(rhs_new, NS)  # nosec B307 - literal path expressions from our own extraction
            n += 1
            same = (a == b) and (type(a) is type(b))
            ok += same
            if kind == "Path":
                rests.append(m["rest"])
            if not same:
                print("DIFFERS:", p.name, rhs_old, "->", rhs_new)
print(f"assignments evaluated: {n}; equal (value and type): {ok}")
print("Path-form remainders:", rests, "| any starting with '/':", any(r.startswith("/") for r in rests))
print("Path.home() here is the needle's directory:", str(Path.home()) == g5.NEEDLE)
