"""Lane D validation: every backticked path-like token in the note / README resolves (repo root, evidence dir,
the ecosystem parent, or a suites dir).

argv: REPO_ROOT DOC [DOC ...]
"""
import glob
import os
import re
import sys

root = sys.argv[1]
ev = os.path.join(root, "reports", "2026-12-01_lmu-equities-skill-study")
eco = os.path.dirname(os.path.dirname(os.path.dirname(os.path.dirname(root))))  # .../Juniper
bases = [root, ev, eco, os.path.join(root, "util", "experiments", "suites", "lmu-equities"), os.path.join(root, "util", "ad-hoc")]
tok = re.compile(r"`([^`\s]+)`")
for doc in sys.argv[2:]:
    with open(doc) as fh:
        text = fh.read()
    print(f"== {os.path.relpath(doc, root)}")
    seen = set()
    for m in tok.finditer(text):
        t = m.group(1).rstrip(".,;:)")
        if t in seen:
            continue
        seen.add(t)
        if not re.search(r"\.(py|json|jsonl|gz|md|yaml|yml|png|log|bash|txt|csv)$|/$", t) and "/" not in t:
            continue
        if t.startswith(("$", "-")) or "://" in t:
            continue
        cands = [t] if t.startswith("/") else [os.path.join(b, t) for b in bases]
        hit = None
        for c in cands:
            if "*" in c or "<" in c:
                g = glob.glob(c.replace("<suite_id>", "*"))
                if g:
                    hit = f"glob:{len(g)}"
                    break
            elif os.path.exists(c):
                hit = os.path.relpath(c, root) if c.startswith(root) else c
                break
        if t.startswith(".../") or t.startswith("..._"):
            hit = hit or "ELIDED (not checkable)"
        print(f"  {'OK  ' if hit else 'MISS'} {t}" + ("" if hit else ""))
