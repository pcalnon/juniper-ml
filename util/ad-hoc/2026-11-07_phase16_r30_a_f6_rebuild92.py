# Archived 2026-11-07: Phase 16 review, round 30, Lane 16P-R30A (replay and re-derivation of round 29's generated pass, its builder, test and template, its filled and wrapped texts, records, archive section, probes, lane o, its hand-archived gate script and one-off, and banners) (lane 'a').
# Its own probe, copied from the lane's scratch path 'f6/rebuild92.py'; content unchanged below this header.
# Paths and ports inside are the lane's own. Archived by util/ad-hoc/2026-10-24_archive_phase16_lane_probes.py.
# CodeQL fixes by util/ad-hoc/2026-10-24_phase16_probes_codeql_fixes.py: 0 open() closed; renamed: rest -> _rest.
"""Rebuild each of round 29's 92 new archived .py files (extracted from 63129d40 into f6/arch/util/ad-hoc/) from its
source under the archiver's 3-line header, and diff each against the archived copy; for the files with recorded edits,
also diff the pre-fix copies (orch/pre_codeql/, orch/pre_codeql_o/) against the archived copies. Also compiles each
archived file in memory (no .pyc written) and checks each header's lane label, date, round and scratch path.

Usage (from the juniper-ml worktree root): python3 -I tmp/phase16-round30/lane16PR30A/f6/rebuild92.py
Writes diffs to tmp/phase16-round30/lane16PR30A/f6/diffs/.
"""

import difflib
import re
from pathlib import Path

F6 = Path("tmp/phase16-round30/lane16PR30A/f6")
ARCH = F6 / "arch/util/ad-hoc"
R29 = Path("tmp/phase16-round29")
OUT = F6 / "diffs"
ARCHIVER = "2026-10-24_archive_phase16_lane_probes.py"
LABELS = {
    "a": "Lane 16P-R29A (replay and re-derivation of round 28's generated pass, its builder, test and template, its filled and wrapped texts, records, archive section, probes, lane o, its hand-archived gate script and banners)",
    "b": "Lane 16P-R29B (adversarial on round 28's changes: O13 and C6 with v1.15.12 merged and the plan's arc told, h1025's step 7, round 27's and round 26's records as corrected, the nine pulls, the banners, the records and the landing)",
    "o": (R29 / "orch/r29_o_label.txt").read_text(encoding="utf-8").strip(),
}
SRC_DIRS = {"a": R29 / "lane16PR29A", "b": R29 / "lane16PR29B", "o": R29 / "o"}
DATES = {"a": "2026-11-06", "b": "2026-11-06", "o": "2026-11-07"}


def header(date, round_no, lane, label, rel):
    return (
        f"# Archived {date}: Phase 16 review, round {round_no}, {label} (lane '{lane}').\n"
        f"# Its own probe, copied from the lane's scratch path '{rel}'; content unchanged below this header.\n"
        f"# Paths and ports inside are the lane's own. Archived by util/ad-hoc/{ARCHIVER}.\n"
    )


def rebuild(src_text, date, rnd, lane, label, rel):
    body, shebang = src_text, ""
    if body.startswith("#!"):
        first, _, body = body.partition("\n")
        shebang = first + "\n"
    return shebang + header(date, rnd, lane, label, rel) + body


def udiff(a, b, na, nb):
    return "".join(difflib.unified_diff(a.splitlines(keepends=True), b.splitlines(keepends=True), na, nb, n=0))


def main():
    OUT.mkdir(parents=True, exist_ok=True)
    files = sorted(p for p in ARCH.iterdir() if p.suffix == ".py")
    print("archived .py files:", len(files))
    compiled = 0
    same, differ = [], []
    for p in files:
        text = p.read_text(encoding="utf-8")
        try:
            compile(text, str(p), "exec", dont_inherit=True)
            compiled += 1
        except SyntaxError as exc:
            print("COMPILE FAIL", p.name, exc)
        m = re.match(r"2026-11-0[67]_phase16_r(\d+)_([abo])_(.+)$", p.name)
        if not m:
            print("UNPARSED NAME", p.name)
            continue
        rnd, lane, _rest = m.groups()
        lines = text.split("\n")
        hdr = lines[1:4] if lines[0].startswith("#!") else lines[0:3]
        rel_m = re.search(r"scratch path '([^']+)'", hdr[1])
        rel = rel_m.group(1) if rel_m else None
        if p.name.endswith("r28_o_r28_main_3_edits.py"):
            src = Path("tmp/phase16-round28/orch/r28_main_3_edits.py")
            body = src.read_text(encoding="utf-8")
            arch_body = "\n".join(lines[3:]) if not lines[0].startswith("#!") else lines[0] + "\n" + "\n".join(lines[4:])
            print(f"ONE-OFF {p.name}: body below header == source: {arch_body == body}; header:")
            for h in hdr:
                print("   |", h[:400])
            continue
        if rel is None:
            print("NO REL", p.name)
            continue
        src = SRC_DIRS[lane] / rel
        if not src.exists():
            print("NO SOURCE", p.name, src)
            continue
        want = rebuild(src.read_text(encoding="utf-8"), DATES[lane], int(rnd), lane, LABELS[lane], rel)
        expect_name = f"{DATES[lane]}_phase16_r{rnd}_{lane}_{rel.replace('/', '_')}"
        if expect_name != p.name:
            print("NAME MISMATCH", p.name, expect_name)
        if want == text:
            same.append(p.name)
        else:
            d = udiff(want, text, f"rebuilt/{p.name}", f"archived/{p.name}")
            (OUT / f"{p.name}.diff").write_text(d, encoding="utf-8")
            plus = sum(1 for ln in d.splitlines() if ln.startswith("+") and not ln.startswith("+++"))
            minus = sum(1 for ln in d.splitlines() if ln.startswith("-") and not ln.startswith("---"))
            differ.append((p.name, minus, plus))
    print("compiled:", compiled, "of", len(files))
    print("rebuilt identical:", len(same))
    for name, minus, plus in differ:
        print(f"DIFFERS {name}: -{minus} +{plus}")
    # pre-fix copies against archived copies
    for pre_dir in (R29 / "orch/pre_codeql", R29 / "orch/pre_codeql_o"):
        pres = sorted(pre_dir.glob("*.py"))
        changed = []
        for pre in pres:
            arch = ARCH / pre.name
            if not arch.exists():
                print(f"{pre_dir.name}: no archived copy for {pre.name}")
                continue
            a, b = pre.read_text(encoding="utf-8"), arch.read_text(encoding="utf-8")
            if a != b:
                d = udiff(a, b, f"{pre_dir.name}/{pre.name}", f"archived/{pre.name}")
                (OUT / f"{pre_dir.name}__{pre.name}.diff").write_text(d, encoding="utf-8")
                changed.append(pre.name)
        print(f"{pre_dir.name}: {len(pres)} pre-fix copies; differ from archived: {len(changed)}: {[c.split('_r29_')[-1] for c in changed]}")


if __name__ == "__main__":
    main()
