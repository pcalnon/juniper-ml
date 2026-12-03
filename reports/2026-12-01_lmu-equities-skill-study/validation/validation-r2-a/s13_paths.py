"""Every file the note cites must exist: extract backticked path-like tokens and resolve them against the repo root, the
evidence directory, its validation/ and validation-lane*/ subdirectories and the Juniper ecosystem root (round-2 lane a)."""

import glob
import itertools
import os
import re

from vlib import NOTE, REP, WT

ECO = "/home/pcalnon/Development/python/Juniper"
text = open(NOTE).read()
tokens = sorted(set(re.findall(r"`([^`\s]+)`", text)))


def expand_braces(tok):
    m = re.search(r"\{([^}]*)\}", tok)
    if not m:
        return [tok]
    out = []
    for alt in m.group(1).split(","):
        out.extend(expand_braces(tok[: m.start()] + alt + tok[m.end():]))
    return out


def candidates(tok):
    bases = [WT, REP, os.path.join(REP, "validation"), os.path.join(REP, "results"), os.path.join(REP, "grids"), os.path.join(REP, "service"), os.path.join(REP, "probes"), ECO,
             os.path.join(WT, "util", "ad-hoc"), os.path.join(WT, "util", "experiments", "suites", "lmu-equities")]
    bases += sorted(glob.glob(os.path.join(REP, "validation", "validation-lane*")))
    return [os.path.join(b, tok) for b in bases]


looks_like_path = re.compile(r"(/|\.(py|json|jsonl|gz|md|yaml|txt|png|bash|log)$)")
missing, found = [], 0
for tok in tokens:
    if not looks_like_path.search(tok) or tok.startswith(("http", "--", "$")):
        continue
    for t in expand_braces(tok):
        t2 = t.rstrip("/")
        if "..." in t2 or "<" in t2:
            # "..._plots.py" style shorthands: resolve by suffix in util/ad-hoc
            if t2.startswith("..._"):
                hits = glob.glob(os.path.join(WT, "util", "ad-hoc", "*" + t2[3:]))
                (missing.append((tok, t)) if not hits else None)
                found += bool(hits)
            elif t2.startswith(".../"):
                roots = [os.path.join(ECO, "juniper-recurrence", "juniper-recurrence-model", "juniper_recurrence_model"),
                         os.path.join(ECO, "juniper-recurrence", "juniper-recurrence", "juniper_recurrence"),
                         os.path.join(WT, "util", "experiments", "suites", "lmu-equities")]
                hits = [os.path.join(r, t2[4:]) for r in roots if os.path.exists(os.path.join(r, t2[4:]))]
                print(f"  '...' shorthand {t2!r} -> {hits}")
                (missing.append((tok, t)) if not hits else None)
                found += bool(hits)
            continue
        if "*" in t2:
            hits = list(itertools.chain.from_iterable(glob.glob(c) for c in candidates(t2)))
        else:
            hits = [c for c in candidates(t2) if os.path.exists(c)]
        if hits:
            found += 1
        else:
            missing.append((tok, t))
print(f"path-like tokens resolved: {found}; unresolved: {len(missing)}")
for tok, t in missing:
    print(f"  UNRESOLVED: {tok!r} -> {t!r}")

# plain (non-backticked) references to files in the evidence tree, e.g. "s04_power.out"
for name in ("s04_power.out", "s06_power_shrunk.out", "s06_power_shrunk.py", "t03_proto_identity.py", "t13_panel_guards.py", "t07_out.txt"):
    hits = glob.glob(os.path.join(REP, "**", name), recursive=True)
    print(f"  {name}: {[os.path.relpath(h, REP) for h in hits]}")
# the harcot base config line cited in C.3
hc = os.path.join(ECO, "juniper-harcot", "conf", "base", "recurrence-equities.yaml")
if os.path.exists(hc):
    lines = open(hc).read().splitlines()
    print(f"  juniper-harcot/conf/base/recurrence-equities.yaml line 35: {lines[34]!r}; lines with 'ridge': {[(i + 1, l.strip()) for i, l in enumerate(lines) if 'ridge' in l]}")
else:
    print("  juniper-harcot/conf/base/recurrence-equities.yaml: MISSING")
