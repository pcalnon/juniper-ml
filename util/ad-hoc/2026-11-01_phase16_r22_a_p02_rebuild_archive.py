# Archived 2026-11-01: Phase 16 review, round 22, Lane 16P-R22A (replay and re-derivation of round 21's generated pass, its fixed spec builder and template, its wrapped texts, records, probes, hand edit and banners) (lane 'a').
# Its own probe, copied from the lane's scratch path 'p02_rebuild_archive.py'; content unchanged below this header.
# Paths and ports inside are the lane's own. Archived by util/ad-hoc/2026-10-24_archive_phase16_lane_probes.py.
"""Lane 16P-R22A probe 02: rebuild round 21's 43 archived probes from their scratch sources.

For each archived file ``<date>_phase16_r21_<lane>_<rel>`` find its source (lane a: lane16PR21A/<rel>, lane b:
lane16PR21B/<rel>, lane o: o/<rel>), split the archived file into its comment header (the leading ``#`` lines before
the first non-comment line) and its body, and report whether the body equals the source; print a unified diff when
not. Also compile every archived file.

Usage: python3 p02_rebuild_archive.py <archived dir> <round-21 tmp dir> <out file>
"""

import difflib
import re
import sys
from pathlib import Path

PAT = re.compile(r"^(2026-\d\d-\d\d)_phase16_r21_([abo])_(.+)$")
SRC = {"a": "lane16PR21A", "b": "lane16PR21B", "o": "o"}


def main():
    arch, r21, out_path = Path(sys.argv[1]), Path(sys.argv[2]), Path(sys.argv[3])
    out = []
    counts = {}
    for p in sorted(arch.iterdir()):
        m = PAT.match(p.name)
        if not m:
            out.append(f"UNMATCHED {p.name}")
            continue
        date, lane, rel = m.groups()
        counts[lane] = counts.get(lane, 0) + 1
        text = p.read_text(encoding="utf-8")
        try:
            compile(text, str(p), "exec")
            comp = "compiles"
        except SyntaxError as e:
            comp = f"SYNTAX ERROR {e}"
        lines = text.split("\n")
        k = 0
        while k < len(lines) and lines[k].startswith("# "):
            k += 1
        header, body = lines[:k], "\n".join(lines[k:])
        src = r21 / SRC[lane] / rel
        if not src.exists():
            out.append(f"{p.name}: NO SOURCE at {src}")
            continue
        stext = src.read_text(encoding="utf-8")
        # the source's own leading comment lines would also be stripped above: compare against the source minus the
        # same number of lines only if the header we stripped is longer than the archiver's three
        hdr_ok = (
            len(header) >= 3
            and header[0].startswith(f"# Archived {date}: Phase 16 review, round 21, ")
            and header[0].endswith(f"(lane '{lane}').")
            and header[1] == f"# Its own probe, copied from the lane's scratch path '{rel}'; content unchanged below this header."
            and header[2] == "# Paths and ports inside are the lane's own. Archived by util/ad-hoc/2026-10-24_archive_phase16_lane_probes.py."
        )
        extra = header[3:]
        if body == stext:
            out.append(f"{p.name}: {comp}; header3={hdr_ok}; extra header lines {len(extra)}; body EQUALS source")
        else:
            # the source may itself start with '# ' comment lines that we stripped as header
            body2 = "\n".join(lines[3:])
            if body2 == stext:
                out.append(f"{p.name}: {comp}; header3={hdr_ok}; body (after 3 lines) EQUALS source (source starts with a comment)")
                continue
            out.append(f"{p.name}: {comp}; header3={hdr_ok}; extra header lines {len(extra)}; body DIFFERS")
            for e in extra:
                out.append(f"    EXTRA-HEADER: {e[:400]}")
            for d in difflib.unified_diff(stext.split("\n"), lines[k:], "source", "archived", n=0, lineterm=""):
                out.append(f"    {d[:300]}")
    out.append(f"COUNTS {counts}")
    out_path.write_text("\n".join(out) + "\n", encoding="utf-8")
    print(f"wrote {out_path}")


if __name__ == "__main__":
    main()
