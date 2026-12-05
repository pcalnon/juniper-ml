# Archived 2026-10-26: Phase 16 review, round 10, Lane 16P-R10B (adversarial on round 9's changes: the leg restart, what ends the /tmp writes, the reaper check, the G-TMP landing step and O13) (lane 'b').
# Its own probe, copied from the lane's scratch path 'probes/p02_gtmp_exposure.py'; content unchanged below this header.
# Paths and ports inside are the lane's own. Archived by util/ad-hoc/2026-10-24_archive_phase16_lane_probes.py.
# CodeQL fixes by util/ad-hoc/2026-10-24_phase16_probes_codeql_fixes.py: 1 open() closed.
"""G-TMP exposure of this branch, per commit, re-derived without running juniper-ml#2360's checker.

The pattern, pragma, scope directories and suffixes are re-typed from #2360's util/tmp_path_literal_check.py:98-101
at head e331326e (read, not imported or executed). For each tar (a `git archive` of the scope directories at one
commit) it counts each in-scope regular file's literal lines, as the checker's literal_lines() does, and compares
them with #2360's committed baseline (parsed as JSON data).

Usage: python3 -I p02_gtmp_exposure.py <baseline.json> <label>=<tar> [<label>=<tar> ...]
Lane 16P-R10B, round 10 of Phase 16's review.
"""

import json
import re
import sys
import tarfile


# Helpers added by util/ad-hoc/2026-10-24_phase16_probes_codeql_fixes.py: each opens its file in a with block.
def _p16_read(*args, **kwargs):
    with open(*args, **kwargs) as fh:
        return fh.read()


PATTERN = re.compile(r"(?<![\w.~$})\]/])/(?:var/|private/)?tmp(?![\w-])")
PRAGMA = "tmp-path-literal: allow"
SCOPE_DIRS = ("util", "scripts", "tests", "conf", ".claude", "juniper-ci-tools", "juniper-config-tools", "juniper-doc-tools", "juniper-model-core", "juniper-observability", "juniper-service-core")
SCOPE_SUFFIXES = (".bash", ".sh", ".py", ".yml", ".yaml", ".toml", ".service", ".timer")


def in_scope(rel):
    parts = rel.split("/")
    return len(parts) > 1 and parts[0] in SCOPE_DIRS and rel.endswith(SCOPE_SUFFIXES)


def literal_lines(data):
    found = []
    for number, raw in enumerate(data.split(b"\n"), 1):
        if b"tmp" not in raw:
            continue
        text = raw.decode("utf-8", "replace")
        if PATTERN.search(text) and PRAGMA not in text:
            found.append((number, text.strip()))
    return found


def group(rel):
    name = rel.rsplit("/", 1)[-1]
    if re.match(r"2026-10-2\d_phase16_ledger_round\d+_corrections\.py$", name):
        return "round passes"
    if re.match(r"2026-10-2\d_phase16_r\d+_[ab]_", name):
        return "Phase 16 round probes"
    if re.match(r"2026-10-10_", name):
        return "2026-10-10 files"
    return "other"


def counts(tar_path):
    out = {}
    with tarfile.open(tar_path) as tf:
        for m in tf.getmembers():
            if not m.isreg():
                continue
            rel = m.name
            if not in_scope(rel):
                continue
            hits = literal_lines(tf.extractfile(m).read())
            if hits:
                out[rel] = len(hits)
    return out


def main():
    baseline = json.loads(_p16_read(sys.argv[1], encoding="utf-8"))["files"]
    print(f"baseline: {len(baseline)} files, {sum(baseline.values())} lines")
    results = {}
    for arg in sys.argv[2:]:
        label, tar_path = arg.split("=", 1)
        c = counts(tar_path)
        results[label] = c
        over = {rel: n for rel, n in c.items() if n > baseline.get(rel, 0)}
        unlisted = {rel: n for rel, n in over.items() if rel not in baseline}
        print(f"\n== {label}: {len(c)} in-scope files hold {sum(c.values())} literal lines")
        print(f"   over the baseline: {len(over)} files, {sum(over.values())} lines ({sum(n - baseline.get(r, 0) for r, n in over.items())} above allowance); unlisted among them: {len(unlisted)} files, {sum(unlisted.values())} lines")
        dirs = sorted({rel.rsplit('/', 1)[0] for rel in over})
        print(f"   directories of the over files: {dirs}")
        groups = {}
        for rel, n in over.items():
            g = group(rel)
            groups.setdefault(g, [0, 0])
            groups[g][0] += 1
            groups[g][1] += n
        for g, (nf, nl) in sorted(groups.items()):
            print(f"   {g}: {nf} files, {nl} lines")
        others = sorted(rel for rel in over if group(rel) == "other")
        for rel in others:
            print(f"     other: {rel} {over[rel]} (baseline {baseline.get(rel, 0)})")
        listed_over = sorted(rel for rel in over if rel in baseline)
        for rel in listed_over:
            print(f"     listed but over: {rel} {c[rel]} > {baseline[rel]}")
    labels = list(results)
    if len(labels) >= 2:
        a, b = labels[-2], labels[-1]
        new = {rel: n for rel, n in results[b].items() if results[a].get(rel, 0) != n}
        print(f"\n== changed counts {a} -> {b}: {len(new)} files")
        for rel in sorted(new):
            print(f"   {rel}: {results[a].get(rel, 0)} -> {results[b][rel]} ({group(rel)})")


if __name__ == "__main__":
    main()
