# Archived 2026-11-09: Phase 16 review, round 32, Lane 16P-R32A (replay and re-derivation of round 31's generated pass, its builder, test and template, the fork's drafts, its filled and wrapped texts, records, archive section, probes, lane o, its hand-archived gate script, and the seven banners) (lane 'a').
# Its own probe, copied from the lane's scratch path 'f_probes/rebuild_check.py'; content unchanged below this header.
# Paths and ports inside are the lane's own. Archived by util/ad-hoc/2026-10-24_archive_phase16_lane_probes.py.
"""Rebuild each archived round-31 probe from its lane source under the archiver's header and compare (Lane 16P-R32A fork).

For each archived file util/ad-hoc/2026-11-08_phase16_r31_<lane>_*.py in an extracted 1067347f tree:
  - parse the header (optional shebang; an optional G5 tool marker line; the archiver's three lines), recover the
    lane's scratch path from line "copied from the lane's scratch path '<rel>'";
  - check the target name is 2026-11-08_phase16_r31_<lane>_<rel with / -> _>;
  - check line 1 of the header is "# Archived 2026-11-08: Phase 16 review, round 31, <label> (lane '<lane>')." and the
    third names the archiver;
  - rebuild shebang + header + source body from the lane's directory and compare with the archived bytes, and with the
    pre-fix copy where one exists (orch/pre_codeql/ for lanes a and b, orch/pre_codeql_o/ for o).
Also lists the lane's .py files that were not archived.

Usage: python3 -B rebuild_check.py <util/ad-hoc dir at 1067347f> <lane> <lane src dir> <pre-fix dir> [<g5 before copy>]
"""

import sys
from pathlib import Path

ARCHIVER = "util/ad-hoc/2026-10-24_archive_phase16_lane_probes.py"
G5_PREFIX = "# Rewritten 2026-10-24 for gate G5 (decision D12) by util/ad-hoc/2026-10-24_phase16_home_path_literal_rewrite.py"


def parse(text):
    lines = text.split("\n")
    i = 0
    shebang = ""
    g5 = None
    if lines[0].startswith("#!"):
        shebang = lines[0] + "\n"
        i = 1
    if lines[i].startswith(G5_PREFIX):
        g5 = lines[i]
        i += 1
    h = lines[i : i + 3]
    body = "\n".join(lines[i + 3 :])
    return shebang, g5, h, body


def main():
    adhoc, lane, src, pre = Path(sys.argv[1]), sys.argv[2], Path(sys.argv[3]), Path(sys.argv[4])
    g5_before = Path(sys.argv[5]) if len(sys.argv) > 5 else None
    files = sorted(adhoc.glob(f"2026-11-08_phase16_r31_{lane}_*.py"))
    seen = set()
    labels = set()
    n_same = 0
    for f in files:
        text = f.read_text(encoding="utf-8")
        shebang, g5, h, body = parse(text)
        if not h[0].startswith("# Archived 2026-11-08: Phase 16 review, round 31, ") or not h[0].endswith(f" (lane '{lane}')."):
            print("BAD-H1", f.name, h[0][:120])
        label = h[0][len("# Archived 2026-11-08: Phase 16 review, round 31, ") : -len(f" (lane '{lane}').")]
        labels.add(label)
        pre_tag = "# Its own probe, copied from the lane's scratch path '"
        if not h[1].startswith(pre_tag) or not h[1].endswith("'; content unchanged below this header."):
            print("BAD-H2", f.name, h[1][:120])
            continue
        rel = h[1][len(pre_tag) : -len("'; content unchanged below this header.")]
        seen.add(rel)
        if h[2] != f"# Paths and ports inside are the lane's own. Archived by {ARCHIVER}.":
            print("BAD-H3", f.name, h[2][:160])
        want_name = f"2026-11-08_phase16_r31_{lane}_{rel.replace('/', '_')}"
        if f.name != want_name:
            print("BAD-NAME", f.name, want_name)
        s = (src / rel).read_text(encoding="utf-8")
        sb = ""
        sbody = s
        if s.startswith("#!"):
            first, _, sbody = s.partition("\n")
            sb = first + "\n"
        rebuilt = sb + "\n".join(h) + "\n" + sbody
        archived_wo_g5 = shebang + "\n".join(h) + "\n" + body
        same = rebuilt == archived_wo_g5 and g5 is None
        prefix = pre / f.name
        pre_note = ""
        if prefix.exists():
            pre_same = prefix.read_text(encoding="utf-8") == rebuilt
            pre_note = f" pre-fix copy == rebuilt: {pre_same}; pre-fix == archived: {prefix.read_text(encoding='utf-8') == text}"
        if same:
            n_same += 1
            if prefix.exists() and prefix.read_text(encoding="utf-8") != text:
                print("PREFIX-DIFFERS-BUT-ARCHIVED-SAME?", f.name)
        else:
            extra = ""
            if g5 is not None:
                extra = " [G5 marker line present]"
                if g5_before is not None:
                    gb = g5_before.read_text(encoding="utf-8")
                    extra += f"; g5-before == rebuilt: {gb == rebuilt}"
            print(f"DIFFERS {f.name}: rebuilt != archived{extra}{pre_note}")
    print(f"lane {lane}: archived {len(files)}, identical to rebuild {n_same}, labels {len(labels)}")
    for lb in sorted(labels):
        print(f"   label ({len(lb)} chars): {lb[:200]}{'...' if len(lb) > 200 else ''}")
    srcs = sorted(p.relative_to(src).as_posix() for p in src.rglob("*.py") if "__pycache__" not in p.parts)
    missing = [r for r in srcs if r not in seen]
    print(f"lane {lane}: source .py files {len(srcs)}, not archived {len(missing)}")
    return missing


if __name__ == "__main__":
    m = main()
    out = Path(sys.argv[0]).with_name(f"not_archived_{sys.argv[2]}.txt")
    out.write_text("".join(r + "\n" for r in m), encoding="utf-8")
