#!/usr/bin/env python3
# Archived 2026-11-15: Phase 16 review, round 35, Lane 16P-R35B (adversarial on round 35's pre-launch pass and round 34's standing changes: the re-pointed cite and its like, the pre-launch conclusion, what the pass recorded, the landing's figures, the record's account of itself and the lines it moved, then h1025's landing, the G-TMP step, step 2's pin, O13, C6, item 37, the recipe, the G5 account, whether round 34 got answered, its record and what lands next) (lane 'b').
# Its own probe, copied from the lane's scratch path 'fork1/f1_cites.py'; content unchanged below this header.
# Paths and ports inside are the lane's own. Archived by util/ad-hoc/2026-10-24_archive_phase16_lane_probes.py.
"""Fork F1 (Lane 16P-R35B): collect the line cites of the stack script, the reaper and the leg launcher in
h1025's step 2, the ledger's item 29 and the parent's O13 (all at 9645cbbc), and test each against the
f694a450 -> 187e3258 line map built by ``f1_linemap.py`` (``out_linemap_full.json``).

Attribution is heuristic: within one bullet (a run of lines up to the next line that starts a list item), a bare
`` `:N` `` or `` `:N-M` `` goes to the file named most recently before it ("isolated_stack.bash", "the stack",
"reap_pytest_orphans.bash", "the reaper", "canopy_verify_instance.bash", "the launcher"); any other file name
("x.py", "y.bash", "z.md", "a.yaml") resets the attribution, so its cites are skipped. ``file:N`` forms attribute
directly. Each hit is printed with its source line, so the attribution can be read by hand.
"""
import json
import re
from pathlib import Path

HERE = Path(__file__).resolve().parent
SRC = HERE.parent / "src"
RANGES = [("h1025", SRC / "h1025_9645.md", 459, 716), ("ledger", SRC / "ledger_9645.md", 18392, 18602), ("parent", SRC / "parent_9645.md", 547, 738)]
MAPS = {f: {int(k): v for k, v in m.items()} for f, m in json.loads((HERE / "out_linemap_full.json").read_text()).items()}
NAMES = [
    (re.compile(r"isolated_stack\.bash|\bthe stack(?: script)?'s\b|\bthe stack\b"), "stack"),
    (re.compile(r"reap_pytest_orphans\.bash|\bthe reaper's\b|\bthe reaper\b|`main`'s reaper|reaper's"), "reaper"),
    (re.compile(r"canopy_verify_instance\.bash|\bthe launcher's\b|\bthe launcher\b|launcher's"), "launcher"),
]
OTHER = re.compile(r"[\w./-]+\.(?:py|bash|sh|md|yaml|yml|toml|json|log|txt)\b")
CITE = re.compile(r"`(?:([\w./-]+\.(?:bash|py)))?:(\d+)(?:-(\d+))?`")

hits = []
for name, path, lo, hi in RANGES:
    lines = path.read_text().splitlines()
    cur = None
    for no in range(lo, hi + 1):
        text = lines[no - 1]
        if re.match(r"\s*(?:-|\d+\.)\s", text):
            cur = None
        # walk the line left to right, updating the attribution as names appear
        events = []
        for rx, f in NAMES:
            for m in rx.finditer(text):
                events.append((m.start(), "name", f))
        for m in OTHER.finditer(text):
            fname = m.group(0)
            if not any(k in fname for k in ("isolated_stack.bash", "reap_pytest_orphans.bash", "canopy_verify_instance.bash")):
                events.append((m.start(), "other", fname))
        for m in CITE.finditer(text):
            events.append((m.start(), "cite", m))
        events.sort(key=lambda e: (e[0], 0 if e[1] != "cite" else 1))
        for pos, kind, val in events:
            if kind == "name":
                cur = val
            elif kind == "other":
                cur = None
            else:
                m = val
                f = None
                if m.group(1):
                    fn = m.group(1)
                    f = "stack" if "isolated_stack" in fn else "reaper" if "reap_pytest" in fn else "launcher" if "canopy_verify_instance" in fn else None
                else:
                    f = cur
                if f is None:
                    continue
                a = int(m.group(2))
                b = int(m.group(3) or a)
                if a < 30 and b < 30:  # a port-like or tiny number: skip nothing, but flag
                    pass
                hits.append((name, no, f, a, b, text.strip()[:160]))

seen = {}
for name, no, f, a, b, ctx in hits:
    seen.setdefault((f, a, b), []).append(f"{name}:{no}")
print(f"{len(hits)} cites, {len(seen)} distinct (file, range)")
for (f, a, b), where in sorted(seen.items()):
    m = MAPS[f]
    imgs = [m.get(i) for i in range(a, b + 1)]
    shifts = sorted({(v - i) for i, v in zip(range(a, b + 1), imgs) if v is not None})
    unm = [i for i, v in zip(range(a, b + 1), imgs) if v is None]
    print(f"{f:8s} :{a}-{b} -> shifts {shifts} unmapped {unm} at {', '.join(where[:6])}{' …' if len(where) > 6 else ''}")
(HERE / "out_cites_hits.txt").write_text("".join(f"{n}:{no} {f} :{a}-{b} | {ctx}\n" for n, no, f, a, b, ctx in hits))
