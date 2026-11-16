# Archived 2026-11-16: Phase 16 review, round 36, Lane 16P-R36A (replay and re-derivation, on b35c3e5e, of round 36's pre-launch pass, its replay, builder check, values, four gate runs, the slip's and the clause's evidence, record and figures, then of round 35's pass, its replay, the tools fork's move, the three forks and the edits after them, values, five gate runs and the size prediction, build, windows, records, lane o's archive, banners and figures) (lane 'a').
# Its own probe, copied from the lane's scratch path 'f2/f2_archcmp.py'; content unchanged below this header.
# Paths and ports inside are the lane's own. Archived by util/ad-hoc/2026-10-24_archive_phase16_lane_probes.py.
"""Fork F2 of Lane 16P-R36A (round 36): compare round 35's archived lane-o scripts with their sources.

For each file <arch root>/util/ad-hoc/2026-11-15_phase16_r35_o_<name>, its body is the text after the archiver's
three header lines (and after a fourth line, if it starts "# CodeQL fixes by", which the fixer adds). Compare the body
with tmp/phase16-round35/o/<name> (if present) and, for r35_rd_* / r35_ft_* / r35_fc_*, with the fork's own source in
orch/fork_rd/rd_*, orch/fork_tools/ft_*, orch/fork_check/fc_*. For a file whose body differs, compare the pre-fix copy
(orch/pre_codeql_o/ or orch/pre_codeql_fc/, the same archived name) body with the source too. Read-only.

Usage: python3 -B f2_archcmp.py <arch root> <round-35 tmp dir>
"""

import sys
from pathlib import Path

PREFIX = "2026-11-15_phase16_r35_o_"
FORK = {"r35_rd_": ("orch/fork_rd", "rd_"), "r35_ft_": ("orch/fork_tools", "ft_"), "r35_fc_": ("orch/fork_check", "fc_")}


def body_of(path):
    lines = path.read_text(encoding="utf-8").split("\n")
    rest = lines[3:]
    codeql = bool(rest) and rest[0].startswith("# CodeQL fixes by")
    if codeql:
        rest = rest[1:]
    return "\n".join(rest), codeql, lines[:3]


def main():
    arch, r35 = Path(sys.argv[1]) / "util/ad-hoc", Path(sys.argv[2])
    for f in sorted(arch.glob(PREFIX + "*")):
        name = f.name[len(PREFIX):]
        body, codeql, head = body_of(f)
        out = [name, f"codeql_line={codeql}"]
        o_src = r35 / "o" / name
        if o_src.is_file():
            out.append(f"o/:{'same' if o_src.read_text(encoding='utf-8') == body else 'DIFF'}")
        else:
            out.append("o/:absent")
        for pre, (sub, fpre) in FORK.items():
            if name.startswith(pre):
                fsrc = r35 / sub / (fpre + name[len(pre):])
                if fsrc.is_file():
                    out.append(f"fork:{'same' if fsrc.read_text(encoding='utf-8') == body else 'DIFF'}")
                else:
                    out.append(f"fork:absent({fsrc.name})")
                for pdir in ("orch/pre_codeql_o", "orch/pre_codeql_fc"):
                    p = r35 / pdir / f.name
                    if p.is_file():
                        pbody, pcq, _ = body_of(p)
                        out.append(f"{pdir}:{'same' if fsrc.is_file() and pbody == fsrc.read_text(encoding='utf-8') else 'DIFF'}(codeql_line={pcq})")
        if not any(name.startswith(p) for p in FORK):
            p = r35 / "orch/pre_codeql_o" / f.name
            if p.is_file() and codeql:
                pbody, pcq, _ = body_of(p)
                out.append(f"pre_codeql_o:{'same' if o_src.is_file() and pbody == o_src.read_text(encoding='utf-8') else 'DIFF'}")
        out.append("hdr3=" + head[2][:60])
        print("  ".join(out))


if __name__ == "__main__":
    main()
