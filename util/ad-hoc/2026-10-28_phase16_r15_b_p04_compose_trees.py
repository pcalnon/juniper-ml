#!/usr/bin/env python3
# Archived 2026-10-28: Phase 16 review, round 15, Lane 16P-R15B (adversarial on round 14's changes: the baseline last under the armed auto-merge, the drivers' defaults, the trio's log copy, the ageing of the system temp directory, a restarted leg's log) (lane 'b').
# Its own probe, copied from the lane's scratch path 'p04_compose_trees.py'; content unchanged below this header.
# Paths and ports inside are the lane's own. Archived by util/ad-hoc/2026-10-24_archive_phase16_lane_probes.py.
"""Lane 16P-R15B probe p04: compose the in-scope file lists of #2360's heads once Phase 16 is on main, and list the blobs to dump.

Inputs (mt/): lstree_T2conf.txt (git merge-tree --write-tree 96c54b9f c5350c98, conflicted in three out-of-scope
files), lstree_mainP.txt (merge-tree c5350c98 216b4985, clean: main with the Phase 16 freeze), lstree_c535.txt,
lstree_96c5.txt, lstree_ff6c.txt, branch_paths.txt (git diff --name-only f694a450 216b4985), pr2360_paths.txt.

Writes mt/T_inscope.txt (mode oid path for the composed tree's G-TMP scope), mt/M_inscope.txt (the same for #2360
merged with main alone, no Phase 16), and mt/inscope_oids.txt (every distinct blob id among them, for
`git cat-file --batch`). Prints the overlaps that would break the composition.
"""

import sys
from pathlib import Path

HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE))
from catbatch import read_lstree  # noqa: E402

SCOPE_DIRS = ("util", "scripts", "tests", "conf", ".claude", "juniper-ci-tools", "juniper-config-tools", "juniper-doc-tools", "juniper-model-core", "juniper-observability", "juniper-service-core")
SCOPE_SUFFIXES = (".bash", ".sh", ".py", ".yml", ".yaml", ".toml", ".service", ".timer")


def in_scope(rel):
    parts = rel.split("/")
    return len(parts) > 1 and parts[0] in SCOPE_DIRS and rel.endswith(SCOPE_SUFFIXES)


def main():
    mt = HERE / "mt"
    t2 = read_lstree(mt / "lstree_T2conf.txt")
    mp = read_lstree(mt / "lstree_mainP.txt")
    c535 = read_lstree(mt / "lstree_c535.txt")
    branch = set((mt / "branch_paths.txt").read_text().split())
    pr = set((mt / "pr2360_paths.txt").read_text().split())
    print("branch paths:", len(branch), "#2360 paths:", len(pr), "shared:", sorted(branch & pr))
    # Phase 16's own changes, as main' holds them: paths where main' differs from c5350c98.
    p16_changed = {p for p in set(mp) | set(c535) if mp.get(p) != c535.get(p)}
    print("main' differs from c5350c98 in", len(p16_changed), "paths; of them not in the branch diff:", sorted(p16_changed - branch)[:5])
    deleted = sorted(p for p in p16_changed if p not in mp)
    print("Phase 16 deletes:", deleted)
    composed = dict(t2)
    for p in p16_changed:
        if p in mp:
            composed[p] = mp[p]
        else:
            composed.pop(p, None)
    # Symlinks (mode 120000) are skipped by the checker.
    def scope_rows(tree):
        return sorted((p, m, o) for p, (m, o) in tree.items() if in_scope(p) and m != "120000")

    t_rows = scope_rows(composed)
    m_rows = scope_rows(t2)
    (mt / "T_inscope.txt").write_text("".join(f"{m} {o} {p}\n" for p, m, o in t_rows))
    (mt / "M_inscope.txt").write_text("".join(f"{m} {o} {p}\n" for p, m, o in m_rows))
    oids = sorted({o for _p, _m, o in t_rows} | {o for _p, _m, o in m_rows})
    (mt / "inscope_oids.txt").write_text("".join(o + "\n" for o in oids))
    print("in-scope files: with Phase 16", len(t_rows), "; #2360 with main alone", len(m_rows), "; distinct blobs", len(oids))
    return 0


if __name__ == "__main__":
    sys.exit(main())
