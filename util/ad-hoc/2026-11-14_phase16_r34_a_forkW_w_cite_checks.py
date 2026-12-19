#!/usr/bin/env python3
# Archived 2026-11-14: Phase 16 review, round 34, Lane 16P-R34A (replay and re-derivation, on 1e5ac104, of round 34's pre-launch pass, its build, builder check, fork drafts and orchestrator edits, fill, windows, record and banner on main, then of round 33's pass, builder, test, template, fills, records, archive section, probes, lane o, gate script and six banners) (lane 'a').
# Its own probe, copied from the lane's scratch path 'forkW/w_cite_checks.py'; content unchanged below this header.
# Paths and ports inside are the lane's own. Archived by util/ad-hoc/2026-10-24_archive_phase16_lane_probes.py.
"""Fork W of Lane 16P-R34A: check the file-line cites round 33's record and archive section make, at 4963cb52.

1. ci.yml:2229 at 4bae7520 and a03680c8: the line, the step's name above it and the job it is in.
2. round 33's lane-a probes a_fill_check :11-12 and a_move_check :10 (G-TMP lines, "as archived"): the lines, and
   whether main's pattern (read from the lane's copy of main's checker at 187e3258) matches them.
3. the archive record's "marker line added at its :4" for a_reflogs.
4. round 32's builder's :54 (the hand break Lane 16P-R33A's NIT 2 names): the archived file's :54 and :57, and the
   scratch source's :54.
5. the round-33 report archive's lines over 512.
6. the ledger's :16690 and :17001-17042 at 36ef1019: round 32's windows there (from round 32's kept spec, each
   block's new text located in 36ef1019's ledger; the widest line of the block that holds :16690).
7. line cites in the pass file's own docstring and block comments.
usage: w_cite_checks.py <lane scratch> <tmp dir holding phase16-round32 and phase16-round33>
"""
import re
import sys
from pathlib import Path

LANE, TMP = Path(sys.argv[1]), Path(sys.argv[2])
R49, R36 = LANE / "ref_4963", LANE / "ref_36ef"
HERE = Path(__file__).resolve().parent


def L(path):
    return Path(path).read_text(encoding="utf-8").split("\n")


print("== 1. ci.yml:2229")
for rev in ("4bae7520", "a03680c8"):
    c = L(HERE / "in" / f"ci_yml_at_{rev}.txt")
    step = next(k for k in range(2228, 0, -1) if c[k].lstrip().startswith("- name:"))
    job = next(k for k in range(2228, 0, -1) if re.match(r"^  [A-Za-z0-9_-]+:\s*$", c[k]))
    jname = next((c[k].strip() for k in range(job, job + 6) if c[k].strip().startswith("name:")), "?")
    print(f"  {rev} :2229 {c[2228].strip()!r}; step at :{step + 1} {c[step].strip()!r}; job at :{job + 1} {c[job].strip()!r} {jname!r}")

print("== 2. a_fill_check :11-12, a_move_check :10 (4963cb52)")
chk = (LANE / "main187e_tmp_path_literal_check.py.txt").read_text(encoding="utf-8")
pat = re.search(r'^PATTERN = re\.compile\(r"(.*)"\)$', chk, re.M).group(1)
PATTERN = re.compile(pat)
for name, want in (("2026-11-09_phase16_r33_a_fill_check.py", (11, 12)), ("2026-11-09_phase16_r33_a_move_check.py", (10,))):
    f = L(R49 / "util" / "ad-hoc" / name)
    hits = [k + 1 for k, ln in enumerate(f) if PATTERN.search(ln) and "tmp-path-literal: allow" not in ln]
    print(f"  {name}: lines main's pattern matches: {hits}; cited {list(want)}")
    for k in want:
        print(f"    :{k} {f[k - 1][:150]}")

print("== 3. a_reflogs :4 (4963cb52)")
f = L(R49 / "util" / "ad-hoc" / "2026-11-09_phase16_r33_a_reflogs.py")
for k in range(1, 8):
    print(f"    :{k} {f[k - 1][:170]}")

print("== 4. round 32's builder :54")
arch = L(R49 / "util" / "ad-hoc" / "2026-11-09_phase16_r32_o_r32_spec_build.py")
srcp = TMP / "phase16-round32" / "o" / "r32_spec_build.py"
for label, f, ks in (("archived", arch, (53, 54, 55, 56, 57, 58)), ("scratch source", L(srcp) if srcp.exists() else [], (50, 51, 52, 53, 54, 55))):
    for k in ks:
        if k <= len(f):
            print(f"    {label} :{k} ({len(f[k - 1])}) {f[k - 1][:125]}")
    print("    --")

print("== 5. the round-33 report archive's lines over 512 (4963cb52)")
f = L(R49 / "reports" / "e2e-canopy-2026-09-02" / "consensus" / "2026-11-09_validator_reports_phase16_port_round33.md")
print("   ", [(k + 1, len(ln)) for k, ln in enumerate(f) if len(ln) > 512], f"of {len(f) - 1} lines")

print("== 6. round 32's windows in 36ef1019's ledger")
led = (R36 / "notes" / "JUNIPER_2026-08-09_JUNIPER-CANOPY_E2E-VALIDATION-EVIDENCE.md").read_text(encoding="utf-8")
spec = (TMP / "phase16-round32" / "orch" / "r32_spec.txt").read_text(encoding="utf-8").split("\n")
blocks, cur = [], None
for ln in spec:
    if ln.startswith("@@ "):
        cur = {"head": ln, "new": [], "side": None}
        blocks.append(cur)
    elif cur is not None:
        if ln == "<<<":
            cur["side"] = "old"
        elif ln == ">>>":
            cur["side"] = "new"
        elif cur["side"] == "new" and not ln.startswith("{{+ "):
            cur["new"].append(ln)
if blocks and blocks[-1]["new"] and blocks[-1]["new"][-1] == "":
    blocks[-1]["new"].pop()
spans = []
for b in blocks:
    if " LEDGER " not in b["head"] or not b["new"]:
        continue
    sub = "\n".join(b["new"])
    if led.count(sub) == 1:
        s = led[: led.index(sub)].count("\n") + 1
        spans.append((s, s + len(b["new"]) - 1, max(len(x) for x in b["new"]), b["head"][:90]))
spans.sort()
for s, e, w, h in spans:
    mark = " <== holds :16690" if s <= 16690 <= e else (" <== :17001-17042" if (s, e) == (17001, 17042) else "")
    print(f"    :{s}-{e} widest {w} {h}{mark}")
for (s1, e1, _w1, _h1), (s2, e2, _w2, _h2) in zip(spans, spans[1:]):
    if s2 <= e1 + 1:
        print(f"    TOUCH/OVERLAP at 36ef1019: :{s1}-{e1} and :{s2}-{e2}")

print("== 7. line cites in the pass's docstring and block comments (4963cb52)")
p = L(R49 / "util" / "ad-hoc" / "2026-11-09_phase16_ledger_round33_corrections.py")
end_doc = next(k for k, ln in enumerate(p) if k > 10 and ln.strip() == '"""')
CITE = re.compile(r"`{1,2}:(\d+)(?:-(\d+))?`{1,2}|\S+\.(?:py|md|yml|bash):\d+|\blines? \d+")
for k, ln in enumerate(p):
    if k <= end_doc or ln.startswith("    # ===="):
        for m in CITE.finditer(ln):
            print(f"    pass :{k + 1} {m.group(0)} | {ln[max(0, m.start() - 70):m.end() + 40]}")
