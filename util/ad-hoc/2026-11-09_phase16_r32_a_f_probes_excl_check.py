# Archived 2026-11-09: Phase 16 review, round 32, Lane 16P-R32A (replay and re-derivation of round 31's generated pass, its builder, test and template, the fork's drafts, its filled and wrapped texts, records, archive section, probes, lane o, its hand-archived gate script, and the seven banners) (lane 'a').
# Its own probe, copied from the lane's scratch path 'f_probes/excl_check.py'; content unchanged below this header.
# Paths and ports inside are the lane's own. Archived by util/ad-hoc/2026-10-24_archive_phase16_lane_probes.py.
"""Compare the lanes' non-archived .py files with the archive run's EXCLUDED and COPY lines, and re-apply the archive
section's exclude globs to the lanes' .py files (Lane 16P-R32A fork, item 4 / 6).

Usage: python3 -B excl_check.py <archive run output> <not_archived_a.txt> <not_archived_b.txt> <lane a dir> <lane b dir>
"""

import fnmatch
import sys
from pathlib import Path

# The archive section's excludes (probe_archive_runs.md, Round 31, "Excludes"), as written there.
EXCL_A_GLOBS = ["replay/*", "frozen/*", "buildroot/*", "moveroot/*", "testroot/*", "testroot_mut/*", "fillroot/*", "triage/*", "f_facts/counts/*", "f_facts/arch/*", "f_probes/ext/*", "f_probes/pyc/*", "f_probes/sc/*", "__pycache__/*"]
EXCL_A_FILES = ["pass_r30.py", "pass_r29.py", "arch_build_pass.py", "arch_fill_facts.py", "arch_gen.py", "arch_move_tools.py", "arch_spec_build.py", "arch_test_builder.py", "arch_wrap_q.py", "fill_body.py", "block_words.py", "show.py", "para_sweep.py", "short_lines.py", "g5_rewrite_tool.py", "r29_win_check_archived.py", "r29_a_reflogs_archived.py", "rebuild92_archived.py"] + [f"builders/r{n}.py" for n in (22, 24, 25, 26, 27, 28, 29, 30)] + ["f_probes/remake/r30_spec_build.py", "f_probes/remake/r30_wrap_q.py"]
EXCL_B_GLOBS = ["count/*", "x36/*", "tools/*", "__pycache__/*"]


def main():
    run, na, nb, da, db = sys.argv[1:6]
    excluded, copies, archive = {"a": set(), "b": set()}, {"a": set(), "b": set()}, {"a": set(), "b": set()}
    for ln in Path(run).read_text(encoding="utf-8").splitlines():
        for tag, bucket in (("EXCLUDED", excluded), ("COPY (left out)", copies), ("ARCHIVE", archive)):
            if ln.startswith(tag):
                rest = ln[len(tag) :].strip()
                lane, _, rel = rest.partition(": ")
                if tag == "ARCHIVE":
                    rel = rel.split(" -> ")[0]
                bucket.setdefault(lane, set()).add(rel)
        if ln.startswith("TOTAL"):
            print("run:", ln)
    nota = set(Path(na).read_text(encoding="utf-8").split())
    notb = set(Path(nb).read_text(encoding="utf-8").split())
    for lane, nots in (("a", nota), ("b", notb)):
        e, c = excluded.get(lane, set()), copies.get(lane, set())
        print(f"lane {lane}: excluded {len(e)}, copies {len(c)}, archived {len(archive.get(lane, set()))}; not archived (mine) {len(nots)}; equal to excl+copies: {nots == (e | c)}")
        if nots != (e | c):
            print("   mine - run:", sorted(nots - (e | c))[:20])
            print("   run - mine:", sorted((e | c) - nots)[:20])
        for x in sorted(c):
            print("   COPY", lane, x)
    # re-apply the section's globs to the lanes' .py files
    for lane, d, globs, files in (("a", da, EXCL_A_GLOBS, EXCL_A_FILES), ("b", db, EXCL_B_GLOBS, [])):
        rels = sorted(p.relative_to(d).as_posix() for p in Path(d).rglob("*.py") if "__pycache__" not in p.parts)
        hit = {r for r in rels if any(fnmatch.fnmatch(r, g) for g in globs + files)}
        unused = [g for g in globs + files if not any(fnmatch.fnmatch(r, g) for r in rels)]
        print(f"lane {lane}: section's excludes match {len(hit)} files; run's EXCLUDED {len(excluded.get(lane, set()))}; equal: {hit == excluded.get(lane, set())}; patterns matching nothing: {unused}")
        if hit != excluded.get(lane, set()):
            print("   section - run:", sorted(hit - excluded.get(lane, set()))[:20])
            print("   run - section:", sorted(excluded.get(lane, set()) - hit)[:20])


if __name__ == "__main__":
    main()
