# Archived 2026-11-04: Phase 16 review, round 27, Lane 16P-R27A (replay and re-derivation of round 26's generated pass, its builder, test and template, its wrapped texts, records, archive section, probes, lane o, its two hand-archived gate scripts and banners) (lane 'a').
# Its own probe, copied from the lane's scratch path 'rebuild_check.py'; content unchanged below this header.
# Paths and ports inside are the lane's own. Archived by util/ad-hoc/2026-10-24_archive_phase16_lane_probes.py.
"""Lane 16P-R27A: rebuild round 26's archived probes and lane-o scripts from their sources under the archiver's header.

For each archived file under arch/util/ad-hoc/ (bec1f529's copies):
  - read its header's label (line 1 of the header) and its scratch path (line 2), rebuild shebang + header + body
    from the source file, and compare with the pre-CodeQL-fix copy and with the archived file;
  - list which files differ from their pre-fix copy, and how (unified diff line count);
  - for lane o, compare with its first archive (o_archive_first/archived/): which lines differ.
Usage: python3 rebuild_check.py
"""
import difflib
import re
from pathlib import Path

HERE = Path(__file__).resolve().parent
TMP = HERE.parent.parent  # .../tmp
R26 = TMP / "phase16-round26"
ARCH = HERE / "arch/util/ad-hoc"
SRC = {"a": R26 / "lane16PR26A", "b": R26 / "lane16PR26B", "o": R26 / "o"}
PRE = {"a": R26 / "orch/pre_codeql", "b": R26 / "orch/pre_codeql", "o": R26 / "orch/pre_codeql_o"}
FIRST_O = R26 / "orch/o_archive_first/archived"
FIRST_O_PRE = R26 / "orch/o_archive_first/pre_codeql_o"
H1 = re.compile(r"^# Archived (\S+): Phase 16 review, round (\d+), (.*) \(lane '(\w)'\)\.$")
H2 = re.compile(r"^# Its own probe, copied from the lane's scratch path '(.*)'; content unchanged below this header\.$")
H3 = "# Paths and ports inside are the lane's own. Archived by util/ad-hoc/2026-10-24_archive_phase16_lane_probes.py."


def header(date, rnd, lane, label, rel):
    return (
        f"# Archived {date}: Phase 16 review, round {rnd}, {label} (lane '{lane}').\n"
        f"# Its own probe, copied from the lane's scratch path '{rel}'; content unchanged below this header.\n"
        f"{H3}\n"
    )


def ndiff(a, b):
    return [ln for ln in difflib.unified_diff(a.split("\n"), b.split("\n"), lineterm="", n=0) if ln[:1] in "+-" and not ln.startswith(("+++", "---"))]


def main():
    labels = {}
    for f in sorted(ARCH.glob("2026-11-04_phase16_r26_*.py")):
        text = f.read_text(encoding="utf-8")
        lines = text.split("\n")
        off = 1 if lines[0].startswith("#!") else 0
        m1, m2 = H1.match(lines[off]), H2.match(lines[off + 1])
        if not (m1 and m2 and lines[off + 2] == H3):
            print(f"HEADER? {f.name}")
            continue
        date, rnd, label, lane = m1.groups()
        labels.setdefault(lane, set()).add(label)
        rel = m2.group(1)
        src = SRC[lane] / rel
        body = src.read_text(encoding="utf-8")
        shebang = ""
        if body.startswith("#!"):
            first, _, body = body.partition("\n")
            shebang = first + "\n"
        rebuilt = shebang + header(date, rnd, lane, label, rel) + body
        pre = PRE[lane] / f.name
        pre_text = pre.read_text(encoding="utf-8") if pre.exists() else None
        name_ok = f.name == f"2026-11-04_phase16_r26_{lane}_{rel.replace('/', '_')}"
        res = []
        res.append("rebuilt==pre" if pre_text == rebuilt else ("NO PRE COPY" if pre_text is None else "rebuilt!=pre"))
        if text == rebuilt:
            res.append("archived==rebuilt")
        else:
            d = ndiff(rebuilt, text)
            res.append(f"archived differs from rebuilt by {len(d)} diff lines")
        if pre_text is not None and pre_text != text:
            res.append(f"fixed: {len(ndiff(pre_text, text))} diff lines")
        if lane == "o":
            first = FIRST_O / f.name
            if first.exists():
                ft = first.read_text(encoding="utf-8").split("\n")
                at = text.split("\n")
                diffl = [i + 1 for i in range(max(len(ft), len(at))) if (ft[i] if i < len(ft) else None) != (at[i] if i < len(at) else None)]
                res.append(f"vs first archive: lines differ {diffl} (first-archive header line {len(ft[off])} chars; now {len(at[off])})")
            else:
                res.append("NO FIRST ARCHIVE")
            fp = FIRST_O_PRE / f.name
            if fp.exists():
                res.append("first pre==first-archive-pre-fix-rebuilt-with-old-label?" if False else "")
        print(f"{lane} {f.name[23:]:40s} name_ok={name_ok} src={src.relative_to(TMP)} | {'; '.join(r for r in res if r)}")
    for lane, ls in labels.items():
        for lb in ls:
            print(f"label {lane}: {len(lb)} chars")


if __name__ == "__main__":
    main()
