#!/usr/bin/env python3
# Archived 2026-10-25 (under round 1's date prefix): Phase 16 review, round 2, Lane 16P-R2A (replay and re-derivation of round 1's pass) (lane 'a').
# Its own probe, copied from the lane's tmpfs scratch path 'g5cq/check_g5.py'; content unchanged below this header.
# Paths and ports inside are the lane's own. Archived by util/ad-hoc/2026-10-24_archive_phase16_lane_probes.py.
"""Lane 16P-R2A (fork g5cq): verify the G5 rewrite of the 70 archived 2026-10-10 probes.

For every phase12_r* probe modified between 3050eaec and 486e05ba:
  - reverse(486 blob) == 3050 blob, byte for byte
  - rewrite(3050 blob) == 486 blob, byte for byte (forward direction)
  - the only changed lines are rewritten assignments plus the added import
  - each rewritten constant, evaluated on this host, equals the original literal's value
Also sweeps all 486e05ba util/ad-hoc files for the needle.
"""
import difflib
import importlib.util
import sys
from pathlib import Path

BASE = Path("/tmp/claude-1000/-home-pcalnon-Development-python-Juniper-juniper-ml/b153cc3a-46db-4512-b6c0-d953d1375d00/scratchpad/lane16PR2A/g5cq")
spec = importlib.util.spec_from_file_location("rw", BASE / "rewrite.py")
rw = importlib.util.module_from_spec(spec)
sys.modules["rw"] = rw
spec.loader.exec_module(rw)

names = []
for line in (BASE / "namestatus.txt").read_text().splitlines():
    st, path = line.split("\t", 1)
    if "2026-10-10_phase12_r" in path:
        assert st == "M", line
        names.append(path)
print("modified phase12_r* probes:", len(names))

n_rev_ok = n_fwd_ok = 0
assign_changes = 0
import_added = 0
files_with_import = []
per_file_counts = {}
other_line_changes = []
value_mismatch = []
str_form = path_form = 0
for p in names:
    old = (BASE / "t3050" / p).read_bytes()
    new = (BASE / "t486" / p).read_bytes()
    old_t = old.decode("utf-8")
    new_t = new.decode("utf-8")
    if rw.reverse(new_t).encode("utf-8") == old:
        n_rev_ok += 1
    else:
        print("REVERSE MISMATCH", p)
    fwd, changes = rw.rewrite(old_t)
    if fwd.encode("utf-8") == new:
        n_fwd_ok += 1
    else:
        print("FORWARD MISMATCH", p)
    # line diff
    ol = old_t.splitlines(keepends=True)
    nl = new_t.splitlines(keepends=True)
    sm = difflib.SequenceMatcher(a=ol, b=nl, autojunk=False)
    cnt = 0
    for tag, i1, i2, j1, j2 in sm.get_opcodes():
        if tag == "equal":
            continue
        if tag == "insert":
            for ln in nl[j1:j2]:
                if ln == rw.ADDED:
                    import_added += 1
                    files_with_import.append(p)
                else:
                    other_line_changes.append((p, "insert", ln))
            continue
        if tag == "delete":
            for ln in ol[i1:i2]:
                other_line_changes.append((p, "delete", ln))
            continue
        # replace: pair up
        olds = ol[i1:i2]
        news = [x for x in nl[j1:j2] if x != rw.ADDED]
        for x in nl[j1:j2]:
            if x == rw.ADDED:
                import_added += 1
                files_with_import.append(p)
        if len(olds) != len(news):
            other_line_changes.append((p, "replace-unbalanced", olds, news))
            continue
        for a, b in zip(olds, news):
            ab = a.rstrip("\n")
            bb = b.rstrip("\n")
            ms = rw.STR_FORM.match(ab)
            mp = rw.PATH_FORM.match(ab)
            rs = rw.REV_STR.match(bb)
            rp = rw.REV_PATH.match(bb)
            if ms and rs:
                str_form += 1
                cnt += 1
                orig_val = rw.NEEDLE + "/" + ms["rest"]
                new_val = str(Path.home() / rs["rest"])
                if orig_val != new_val or ms["lead"] != rs["lead"] or ms["tail"] != rs["tail"]:
                    value_mismatch.append((p, ab, bb, orig_val, new_val))
            elif mp and rp:
                path_form += 1
                cnt += 1
                orig_val = Path(rw.NEEDLE + "/" + mp["rest"])
                new_val = Path.home() / rp["rest"]
                if orig_val != new_val or str(orig_val) != str(new_val) or mp["lead"] != rp["lead"] or mp["tail"] != rp["tail"]:
                    value_mismatch.append((p, ab, bb, orig_val, new_val))
            else:
                other_line_changes.append((p, "replace", ab, bb))
    assign_changes += cnt
    per_file_counts[p] = cnt

print("reverse byte-identical:", n_rev_ok, "of", len(names))
print("forward byte-identical:", n_fwd_ok, "of", len(names))
print("assignment lines rewritten:", assign_changes, "(str form", str_form, ", Path form", path_form, ")")
print("import lines added:", import_added, "in", len(set(files_with_import)), "files")
from collections import Counter
print("per-file rewrite counts:", Counter(per_file_counts.values()))
print("other line changes:", len(other_line_changes))
for x in other_line_changes[:20]:
    print("  OTHER", x)
print("value mismatches:", len(value_mismatch))
for x in value_mismatch[:20]:
    print("  MISMATCH", x)
print("Path.home() on this host:", "matches needle" if str(Path.home()) == rw.NEEDLE else "DIFFERS")

# Does the ADDED import land after an import? And is Path used before the import line (top-level use above the import)?
for p in sorted(set(files_with_import)):
    t = (BASE / "t486" / p).read_text()
    lines = t.splitlines(keepends=True)
    idx = lines.index(rw.ADDED)
    first_use = min((i for i, ln in enumerate(lines) if "Path.home()" in ln), default=None)
    if first_use is not None and first_use < idx:
        print("  PATH USED BEFORE ADDED IMPORT", p, first_use + 1, idx + 1)
    # Is the added import inside an indented block / try / if? (column 0 guaranteed by ADDED text)
    prev = lines[idx - 1]
    if prev.startswith((" ", "\t")):
        print("  ADDED AFTER INDENTED LINE", p, repr(prev))

# Sweep for the needle in all util/ad-hoc at 486e05ba
hits = []
for f in sorted((BASE / "t486" / "util" / "ad-hoc").iterdir()):
    if f.is_file():
        try:
            t = f.read_text(encoding="utf-8")
        except UnicodeDecodeError:
            continue
        for i, ln in enumerate(t.splitlines(), 1):
            if rw.NEEDLE in ln:
                hits.append((f.name, i))
print("needle hits in util/ad-hoc at 486e05ba:", len(hits), "in", len({h[0] for h in hits}), "files")
from collections import defaultdict
byf = defaultdict(int)
for n, i in hits:
    byf[n] += 1
for n in sorted(byf):
    print("  ", n, byf[n])
# Of the 70, does any still hold the needle?
still = [p for p in names if rw.NEEDLE in (BASE / "t486" / p).read_text()]
print("of the 70, still holding the needle:", len(still))
# Any 2026-10-10_phase12_r* probe at 486e05ba (unmodified) holding the needle?
unmod = []
for f in sorted((BASE / "t486" / "util" / "ad-hoc").glob("2026-10-10_phase12_r*_*.py")):
    rel = "util/ad-hoc/" + f.name
    if rel not in names and rw.NEEDLE in f.read_text():
        unmod.append(rel)
print("unmodified phase12_r* probes holding the needle:", len(unmod), unmod[:5])
print("phase12_r*_*.py probes at 486e05ba total:", len(list((BASE / "t486" / "util" / "ad-hoc").glob("2026-10-10_phase12_r*_*.py"))))
print("phase12_r[0-9]*_*.py probes at 486e05ba total:", len(list((BASE / "t486" / "util" / "ad-hoc").glob("2026-10-10_phase12_r[0-9]*_*.py"))))
