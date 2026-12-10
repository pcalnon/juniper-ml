# Archived 2026-11-15: Phase 16 review, round 35, Lane 16P-R35B (adversarial on round 35's pre-launch pass and round 34's standing changes: the re-pointed cite and its like, the pre-launch conclusion, what the pass recorded, the landing's figures, the record's account of itself and the lines it moved, then h1025's landing, the G-TMP step, step 2's pin, O13, C6, item 37, the recipe, the G5 account, whether round 34 got answered, its record and what lands next) (lane 'b').
# Its own probe, copied from the lane's scratch path 'b_cite_scan.py'; content unchanged below this header.
# Paths and ports inside are the lane's own. Archived by util/ad-hoc/2026-10-24_archive_phase16_lane_probes.py.
# CodeQL fixes by util/ad-hoc/2026-10-24_phase16_probes_codeql_fixes.py: 0 open() closed; renamed: last -> _last, st -> _st.
"""Lane 16P-R35B item 2: every cite of a scratch output in the tracked text at 9645cbbc whose file changed after the
line citing it was committed (blame for the five multi-edited files; the add commit for each other file).

Prints, per flagged cite: the file, the line, the line's commit time, the resolved path, its mtime and size. Prints no
line text that holds '@'. Usage: python3 -B b_cite_scan.py <lane_dir> <worktree_root>
"""

import os
import re
import sys
from datetime import datetime, timezone
from pathlib import Path

LANE = Path(sys.argv[1])
W = Path(sys.argv[2])
TREE = LANE / "tree_9645"

BLAMED = {
    "notes/JUNIPER_2026-08-09_JUNIPER-CANOPY_E2E-VALIDATION-EVIDENCE.md": LANE / "blame_ledger.txt",
    "prompts/thread-handoff_automated-prompts/HANDOFF_2026-10-25_canopy-phase16-linux-host-checks-recorded-items-35-37-next.md": LANE / "blame_h1025.txt",
    "prompts/thread-handoff_automated-prompts/HANDOFF_2026-10-03_canopy-consolidated.md": LANE / "blame_parent.txt",
    "reports/e2e-canopy-2026-09-02/drafts/phase16_pr_body_draft.md": LANE / "blame_prbody.txt",
    "reports/e2e-canopy-2026-09-02/phase16-port/probe_archive_runs.md": LANE / "blame_probe_archive.txt",
}


def parse_blame(p):
    """Return list of (commit_time, text) per final line, from git blame --porcelain."""
    ctime = {}
    out = []
    cur = None
    lines = p.read_text(encoding="utf-8", errors="replace").split("\n")
    i = 0
    hdr = re.compile(r"^([0-9a-f]{40}) (\d+) (\d+)(?: (\d+))?$")
    while i < len(lines):
        m = hdr.match(lines[i])
        if m:
            cur = m.group(1)
            i += 1
            while i < len(lines) and not lines[i].startswith("\t"):
                if lines[i].startswith("committer-time "):
                    ctime[cur] = int(lines[i].split()[1])
                i += 1
            if i < len(lines):
                out.append((ctime.get(cur), cur[:8], lines[i][1:]))
        i += 1
    return out


def add_times(logp):
    """Earliest (add) and latest commit time per path, from git log --name-status."""
    first, last = {}, {}
    t = None
    for ln in logp.read_text(encoding="utf-8").split("\n"):
        if ln.startswith("C "):
            parts = ln.split()
            t = (int(parts[2]), parts[1][:8])
            continue
        if not ln.strip():
            continue
        _st, _, path = ln.partition("\t")
        if path:
            # log is newest first: the last seen is the oldest
            first[path] = t
            last.setdefault(path, t)
    return first, last


def expand(s):
    m = re.search(r"\{([^{}]*)\}", s)
    if not m:
        return [s]
    res = []
    for alt in m.group(1).split(","):
        res.extend(expand(s[: m.start()] + alt + s[m.end():]))
    return res


TOK = re.compile(r"`([^`]+)`")
ROUND = re.compile(r"tmp/phase16-round(\d+)/")
EXT = re.compile(r"\.(txt|md|json|py|bash|tar|diff|jsonl)$")


def candidates(tok, rnd, ctxdir):
    tok = tok.strip().rstrip(".,;:)")
    if "…" in tok or "<" in tok or tok.startswith("util/") or tok.startswith("notes/") or tok.startswith("prompts/") or tok.startswith("reports/"):
        return []
    if not (EXT.search(tok) or tok.endswith("/")):
        return []
    if tok.startswith("~") or tok.startswith("/"):
        return []
    if tok.startswith("tmp/phase16-round"):
        return [W / tok]
    if rnd is None:
        m = re.match(r"r(\d\d)_", tok.split("/")[-1])
        if not m:
            return []
        rnd = m.group(1)
    base = W / f"tmp/phase16-round{rnd}"
    if tok.startswith("pass_facts/") or tok.startswith("fork_"):
        return [base / "orch" / tok]
    if "/" in tok:
        return [base / tok, base / "orch" / tok]
    m = re.match(r"r(\d\d)_", tok)
    if m:
        base = W / f"tmp/phase16-round{m.group(1)}"
    cands = []
    if ctxdir:
        cands.append(W / ctxdir / tok)
    cands += [base / "orch" / tok, base / "orch" / "pass_facts" / tok, base / "o" / tok, base / tok]
    return cands


def scan(name, rows):
    rnd = None
    ctxdir = None
    for ln, (ct, sha, text) in enumerate(rows, 1):
        if not text.strip():
            rnd, ctxdir = None, None
        for m in ROUND.finditer(text):
            rnd = m.group(1)
        for sm in TOK.finditer(text):
            span = sm.group(1)
            for tok in span.split():
                for e in expand(tok):
                    if e.startswith("tmp/phase16-round"):
                        d = e.rsplit("/", 1)[0]
                        ctxdir = d
                        mm = ROUND.match(e)
                        if mm:
                            rnd = mm.group(1)
                    cands = candidates(e, rnd, ctxdir)
                    hit = None
                    for c in cands:
                        if c.exists():
                            hit = c
                            break
                    if hit is None:
                        continue
                    st = hit.stat()
                    if ct is not None and st.st_mtime > ct + 1 and hit.is_file():
                        mt = datetime.fromtimestamp(st.st_mtime, timezone.utc).strftime("%Y-%m-%dT%H:%M:%SZ")
                        cts = datetime.fromtimestamp(ct, timezone.utc).strftime("%Y-%m-%dT%H:%M:%SZ")
                        rel = os.path.relpath(hit, W)
                        snip = text if "@" not in text else "(line holds @)"
                        yield (name, ln, sha, cts, rel, mt, st.st_size, snip.strip()[:150])


def main():
    first, _last = add_times(LANE / "git_log_ns.txt")
    out = []
    for rel, bp in BLAMED.items():
        rows = parse_blame(bp)
        out += list(scan(rel, rows))
    for p in sorted(TREE.rglob("*.md")):
        rel = str(p.relative_to(TREE))
        if rel in BLAMED:
            continue
        if not ("phase16" in rel or "lane16P" in rel or "canopy" in rel):
            continue
        t = first.get(rel)
        if t is None:
            continue
        rows = [(t[0], t[1], x) for x in p.read_text(encoding="utf-8", errors="replace").split("\n")]
        out += list(scan(rel, rows))
    seen = set()
    for r in out:
        key = (r[0], r[1], r[4])
        if key in seen:
            continue
        seen.add(key)
        print(f"{r[0].split('/')[-1]}:{r[1]} [{r[2]} {r[3]}] {r[4]} mtime={r[5]} size={r[6]}")
    print(f"{len(seen)} flagged cites")


if __name__ == "__main__":
    main()
