#!/usr/bin/env python3
# Archived 2026-10-24: Phase 16 review, round 1, Lane 16P-C (records, consistency, conventions and hygiene) (lane 'c').
# Its own probe, copied from the lane's tmpfs scratch path 'check4_refs.py'; content unchanged below this header.
# Paths and ports inside are the lane's own. Archived by util/ad-hoc/2026-10-24_archive_phase16_lane_probes.py.
# CodeQL fixes by util/ad-hoc/2026-10-24_phase16_probes_codeql_fixes.py: 4 open() closed, 0 unused import(s), 0 unread global(s) renamed.
"""Lane 16P-C item 4: list every commit-like hex token and every path-like backticked token in Phase 16,
the eight edits and the phase16-port README, and check juniper-ml paths against the 3050eaec tree listing.

Usage: check4_refs.py <ledger_freeze.md> <ledger_diff.txt> <README.md> <tree_3050eaec.txt>
"""
import re
import sys
from collections import Counter, defaultdict


# Helpers added by util/ad-hoc/2026-10-24_phase16_probes_codeql_fixes.py: each opens its file in a with block.
def _p16_lines(*args, **kwargs):
    with open(*args, **kwargs) as fh:
        return fh.readlines()

def _p16_read(*args, **kwargs):
    with open(*args, **kwargs) as fh:
        return fh.read()


ledger, diff, readme, tree = sys.argv[1:5]
text = _p16_read(ledger, encoding="utf-8")
p16 = text[text.index("## Phase 16 "):]
edits = []
in_p16 = False
for line in _p16_lines(diff, encoding="utf-8"):
    if line.startswith("@@") and "+13337,920" in line:
        in_p16 = True
    if in_p16:
        continue
    if line.startswith("+") and not line.startswith("+++"):
        edits.append(line[1:].rstrip("\n"))
rd = _p16_read(readme, encoding="utf-8")
src = {"P16": p16, "EDITS": "\n".join(edits), "README": rd}
paths = set()
for line in _p16_lines(tree, encoding="utf-8"):
    paths.add(line.rstrip("\n").split("\t", 1)[1])

# commit-like tokens: 7-40 hex chars with at least one digit and one letter, as a whole word
hexes = defaultdict(Counter)
for name, s in src.items():
    for m in re.finditer(r"(?<![\w/.-])([0-9a-f]{7,40})(?![\w-])", s):
        tok = m.group(1)
        if re.search(r"[a-f]", tok) and re.search(r"[0-9]", tok):
            hexes[tok][name] += 1
print("== commit-like tokens")
for tok, c in sorted(hexes.items()):
    print(f"  {tok:<12} {dict(c)}")

# backticked tokens that look like paths
print("== backticked path-like tokens")
seen = defaultdict(set)
for name, s in src.items():
    for m in re.finditer(r"`([^`\n]+)`", s):
        tok = m.group(1).strip()
        if re.search(r"\.(py|md|bash|sh|json|jsonl|txt|yaml|yml|js|toml)\b", tok) or tok.startswith(("util/", "reports/", "notes/", "prompts/", "src/", "docs/", "conf/")):
            seen[tok].add(name)
for tok in sorted(seen):
    # strip line suffix
    base = re.sub(r":\d+(?:-\d+)?$", "", tok)
    status = ""
    if base.startswith(("util/", "reports/", "notes/", "prompts/")):
        if "{" in base or "*" in base or "…" in base:
            status = "PATTERN"
        elif base.rstrip("/") in paths or any(p.startswith(base.rstrip("/") + "/") for p in paths):
            status = "OK@3050eaec"
        else:
            status = "MISSING@3050eaec"
    elif re.match(r"^(\d{4}-\d{2}-\d{2}_|…_|HANDOFF_|JUNIPER_|lane|f058-|phase12_)", base):
        hits = [p for p in paths if p.endswith("/" + base) or p.split("/")[-1] == base]
        if "…" in base or "{" in base or "*" in base:
            pat = re.escape(base).replace("…", ".*").replace(r"\*", ".*")
            pat = re.sub(r"\\\{[^}]*\\\}", ".*", pat)
            hits = [p for p in paths if re.search(pat + "$", p)]
            status = f"PATTERN matches {len(hits)}"
        else:
            status = f"basename hits {len(hits)}: {hits[:2]}"
    else:
        status = "(canopy or other)"
    print(f"  {sorted(seen[tok])} {tok}  -> {status}")
