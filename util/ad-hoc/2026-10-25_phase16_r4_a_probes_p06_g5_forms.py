# Archived 2026-10-25: Phase 16 review, round 4, Lane 16P-R4A (replay and re-derivation of round 3's pass and tools) (lane 'a').
# Its own probe, copied from the lane's tmpfs scratch path 'probes/p06_g5_forms.py'; content unchanged below this header.
# Paths and ports inside are the lane's own. Archived by util/ad-hoc/2026-10-24_archive_phase16_lane_probes.py.
"""Lane 16P-R4A probe p06: re-derive the G5 rewrite's figures that round 3's pass adds to the ledger.

Claims (ledger 45f3281f, Who and from what; Instruments):
  - 70 probes rewritten; "a marker line to each of the 70 and `from pathlib import Path` to 48 of them";
  - "74 of the 77 assignments as `str(Path.home()) + "/REST"` ... and the other 3, `Path(...)` constants, as
    `Path.home() / "REST"`";
  - the 2026-10-10 header "still reads 'unmodified' (53) or 'modified 2026-10-10 only for CodeQL' (17)";
  - "the marker carries the script's date, 2026-10-24".
Also: --reverse of each of the 70 equals its blob at 3050eaec; the rewrite of 3050eaec's text equals 45f3281f's;
no other file under util/ad-hoc at 45f3281f carries the marker or the needle in an assignment.
The rewrite module is loaded from the freeze's copy (objs/g5_rewrite.py).
"""
import importlib.util
import re
from pathlib import Path

LANE = Path("/tmp/claude-1000/-home-pcalnon-Development-python-Juniper-juniper-ml/537acbf9-3e35-4f0c-987e-c0012459ad15/scratchpad/lane16PR4A")
T45 = LANE / "trees" / "t_45f3281f" / "util" / "ad-hoc"
T30 = LANE / "trees" / "t_3050eaec" / "util" / "ad-hoc"
T5B = LANE / "trees" / "t_5b6fdb57" / "util" / "ad-hoc"
T48 = LANE / "trees" / "t_486e05ba" / "util" / "ad-hoc"

spec = importlib.util.spec_from_file_location("g5", LANE / "objs" / "g5_rewrite.py")
g5 = importlib.util.module_from_spec(spec)
spec.loader.exec_module(g5)

marked = sorted(p for p in T45.glob("*.py") if g5.MARKER in p.read_text(encoding="utf-8"))
print("files carrying the marker:", len(marked))
print("  all named 2026-10-10_phase12_r*_*.py:", all(re.match(r"2026-10-10_phase12_r[0-9]", p.name) for p in marked))

n_str = n_path = n_added = 0
marker_line = {"1": 0, "2": 0}
hdr = {"unmodified": 0, "codeql": 0, "other": 0}
rev_ok = rewrite_ok = 0
rev_bad, rw_bad = [], []
same_5b = same_48 = 0
marker_dates = set()
for p in marked:
    t = p.read_text(encoding="utf-8")
    lines = t.splitlines(keepends=True)
    s = sum(1 for ln in lines if g5.REV_STR.match(ln.rstrip("\n")))
    q = sum(1 for ln in lines if g5.REV_PATH.match(ln.rstrip("\n")))
    n_str += s
    n_path += q
    n_added += sum(1 for ln in lines if ln == g5.ADDED)
    idx = next(i for i, ln in enumerate(lines) if ln == g5.MARKER)
    marker_line[str(idx + 1)] = marker_line.get(str(idx + 1), 0) + 1
    for m in re.finditer(r"# Rewritten (\d{4}-\d\d-\d\d)", t):
        marker_dates.add(m.group(1))
    head = "".join(lines[:8])
    if "modified 2026-10-10 only for CodeQL" in head:
        hdr["codeql"] += 1
    elif "unmodified" in head:
        hdr["unmodified"] += 1
    else:
        hdr["other"] += 1
    orig = (T30 / p.name).read_text(encoding="utf-8")
    if g5.reverse(t) == orig:
        rev_ok += 1
    else:
        rev_bad.append(p.name)
    new, _ = g5.rewrite(orig)
    if new == t:
        rewrite_ok += 1
    else:
        rw_bad.append(p.name)
    if (T5B / p.name).read_text(encoding="utf-8") == t:
        same_5b += 1
    if (T48 / p.name).exists() and (T48 / p.name).read_text(encoding="utf-8") == t:
        same_48 += 1

print("rewritten str-form assignments:", n_str, "| Path-form:", n_path, "| total:", n_str + n_path)
print("files with the added import line:", n_added)
print("marker position (line number -> files):", marker_line)
print("2026-10-10 header kinds:", hdr)
print("marker dates seen:", sorted(marker_dates))
print("--reverse == 3050eaec blob:", rev_ok, "of", len(marked), rev_bad[:5])
print("rewrite(3050eaec blob) == 45f3281f:", rewrite_ok, "of", len(marked), rw_bad[:5])
print("45f3281f == 5b6fdb57 for these files:", same_5b, "| == 486e05ba:", same_48)

# Any needle left anywhere in util/ad-hoc at 45f3281f? (by line, needle assembled at run time)
needle = g5.NEEDLE
left = []
for p in sorted(T45.rglob("*")):
    if p.is_file():
        try:
            txt = p.read_text(encoding="utf-8")
        except UnicodeDecodeError:
            continue
        k = sum(1 for ln in txt.splitlines() if needle in ln)
        if k:
            left.append((p.relative_to(T45).as_posix(), k))
print("files under util/ad-hoc at 45f3281f still holding the needle:", len(left))
for name, k in left[:40]:
    print("   ", name, k)
