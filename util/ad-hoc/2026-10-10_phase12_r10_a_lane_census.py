# ---------------------------------------------------------------------------
# ARCHIVED VERBATIM, 2026-10-10: a probe from round 10 of the canopy E2E ledger's Phase 12 validation.
# Source: a tmpfs scratch directory, lane12R10A.q2NCDN/src/lane_census.py
# Written by Lane 12-R10A (measurement re-creation, on round 9's corrections), a review lane (a subagent), not by the orchestrator.
# Project: juniper-ml / Sub-Project: ad-hoc tooling / Author: Paul Calnon
# Retire when: RETAINED -- ad-hoc scripts are kept as provenance of record (owner policy 2026-08-25)
# Related: notes/JUNIPER_2026-08-09_JUNIPER-CANOPY_E2E-VALIDATION-EVIDENCE.md, Phase 12;
#   reports/e2e-canopy-2026-09-02/consensus/2026-10-10_validator_reports_phase12_round10.md
# Everything below this block is the lane's file, modified 2026-10-10 only for CodeQL (py/empty-except: an empty handler now says why it is empty),
# predicted before its PR by util/ad-hoc/2026-10-05_codeql_python_prescreen.py; what it computes is unchanged.
# The edits: util/ad-hoc/2026-10-10_phase12_probes_codeql_fixes.py.
# ---------------------------------------------------------------------------
"""Lane 12-R10A: census of the round-9 lanes' scratch files, against the archive list and both object stores.

Usage (cwd = the juniper-ml worktree): python3 -B lane_census.py <canopy-repo> <archiver.py> <laneA-dir> <laneB-dir>

Each regular file is classified: ARCHIVED (in the archiver's round-9 list), ML-BLOB / CANOPY-BLOB (its git blob hash
exists in that object store; read-only `git cat-file -e`), or UNKNOWN. UNKNOWN script files (.py .sh .bash .js .mjs
.ts, or a shebang) are printed by path; other UNKNOWN files are counted by extension only. Prints no file content.
"""

import ast
import subprocess
import sys
from collections import Counter
from pathlib import Path

SCRIPT_EXT = {".py", ".sh", ".bash", ".js", ".mjs", ".ts"}


def round9_list(archiver: Path):
    tree = ast.parse(archiver.read_text(encoding="utf-8"))
    for node in ast.walk(tree):
        if isinstance(node, ast.Assign) and any(isinstance(t, ast.Name) and t.id == "LANES" for t in node.targets):
            lanes = ast.literal_eval(node.value)
            return lanes[9]
    raise SystemExit("no LANES")


def hashes(paths):
    out = subprocess.run(["git", "hash-object", "--no-filters", "--stdin-paths"], input="\n".join(str(p) for p in paths) + "\n", capture_output=True, text=True, check=True).stdout.split()
    return dict(zip(paths, out))


def exists(repo_args, sha_list):
    # `git cat-file --batch-check` prints "<sha> missing" for absent objects.
    out = subprocess.run(["git", *repo_args, "cat-file", "--batch-check"], input="\n".join(sha_list) + "\n", capture_output=True, text=True, check=True).stdout.splitlines()
    return {line.split()[0]: not line.endswith("missing") for line in out}


def main():
    canopy, archiver, dirs = sys.argv[1], Path(sys.argv[2]), [Path(d) for d in sys.argv[3:]]
    lanes = round9_list(archiver)
    listed = {(Path(d).name, rel) for d, _label, rels in lanes.values() for rel in rels}
    files = [p for d in dirs for p in sorted(d.rglob("*")) if p.is_file() and not p.is_symlink()]
    h = hashes(files)
    shas = sorted(set(h.values()))
    ml = exists([], shas)
    cn = exists(["-C", canopy], shas)
    cls = Counter()
    unknown_scripts, unknown_other = [], Counter()
    for p in files:
        d = next(d for d in dirs if d in p.parents)
        rel = str(p.relative_to(d))
        if (d.name, rel) in listed:
            c = "ARCHIVED"
        elif ml.get(h[p]):
            c = "ML-BLOB"
        elif cn.get(h[p]):
            c = "CANOPY-BLOB"
        else:
            c = "UNKNOWN"
        cls[(d.name, c)] += 1
        if c == "UNKNOWN":
            is_script = p.suffix in SCRIPT_EXT
            if not is_script:
                try:
                    with open(p, "rb") as fh:
                        is_script = fh.read(2) == b"#!"
                except OSError:
                    pass  # an unreadable file keeps its suffix verdict
            if is_script:
                unknown_scripts.append(f"{d.name}/{rel}")
            else:
                unknown_other[(d.name, p.suffix or "(none)")] += 1
    for k in sorted(cls):
        print(k, cls[k])
    missing = sorted(f"{d}/{r}" for d, r in listed if not any(x.name == d and (x / r).is_file() for x in dirs))
    print("listed but absent:", missing)
    print("UNKNOWN script files:", len(unknown_scripts))
    for s in unknown_scripts:
        print("  ", s)
    print("UNKNOWN other files by extension:", dict(sorted(unknown_other.items())))


if __name__ == "__main__":
    main()
