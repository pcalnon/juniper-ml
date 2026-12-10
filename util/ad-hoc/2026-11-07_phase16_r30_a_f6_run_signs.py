# Archived 2026-11-07: Phase 16 review, round 30, Lane 16P-R30A (replay and re-derivation of round 29's generated pass, its builder, test and template, its filled and wrapped texts, records, archive section, probes, lane o, its hand-archived gate script and one-off, and banners) (lane 'a').
# Its own probe, copied from the lane's scratch path 'f6/run_signs.py'; content unchanged below this header.
# Paths and ports inside are the lane's own. Archived by util/ad-hoc/2026-10-24_archive_phase16_lane_probes.py.
"""For each of round 29's 42 lane-o scripts, look for a sign that it ran in round 29: an output file under
tmp/phase16-round29/ whose name carries the script's stem (r29_<stem>*), a mention of the script's name in another
round-29 script, output or text source (o/, orch/, the round's top level), or a mention in the record's sources.
Prints, per script, the matching file names (not their contents) and the number of files that mention it.

Usage (from the juniper-ml worktree root): python3 -I tmp/phase16-round30/lane16PR30A/f6/run_signs.py
"""

from pathlib import Path

R29 = Path("tmp/phase16-round29")
SKIP = {"lane16PR29A", "lane16PR29B", "pyc", "replay", "blobs", "listings", "lanes_as_r14"}


def main():
    scripts = sorted(p.stem for p in (R29 / "o").glob("r29_*.py"))
    files = []
    for p in R29.rglob("*"):
        rel = p.relative_to(R29)
        if not p.is_file() or rel.parts[0] in SKIP or "__pycache__" in rel.parts:
            continue
        if rel.parts[0] == "orch" and len(rel.parts) > 1 and rel.parts[1] in ("pre_codeql", "pre_codeql_o", "tree_c5e1", "listings", "lanes_as_r14"):
            continue
        if p.suffix not in (".txt", ".py", ".bash", ".md"):
            continue
        files.append(p)
    texts = {}
    for p in files:
        try:
            texts[p] = p.read_text(encoding="utf-8", errors="replace")
        except OSError:
            continue
    for stem in scripts:
        short = stem[len("r29_"):]
        outs = sorted(str(p.relative_to(R29)) for p in files if p.suffix != ".py" and p.stem.startswith(stem) and p.name != f"{stem}.py")
        mentions = sorted(str(p.relative_to(R29)) for p, t in texts.items() if f"{stem}.py" in t and p.name != f"{stem}.py")
        print(f"{short:22s} outputs={len(outs)} {outs[:4]}  mentioned-in={len(mentions)} {mentions[:5]}")


if __name__ == "__main__":
    main()
