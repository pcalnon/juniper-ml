# Archived 2026-11-09: Phase 16 review, round 32, Lane 16P-R32A (replay and re-derivation of round 31's generated pass, its builder, test and template, the fork's drafts, its filled and wrapped texts, records, archive section, probes, lane o, its hand-archived gate script, and the seven banners) (lane 'a').
# Its own probe, copied from the lane's scratch path 'f_facts/new_tokens.py'; content unchanged below this header.
# Paths and ports inside are the lane's own. Archived by util/ad-hoc/2026-10-24_archive_phase16_lane_probes.py.
"""List the tokens (8-hex SHAs, HH:MM:SSZ times, #NNNN PR numbers, line cites :N or :N-M) that round 31's pass
introduces: present in a substitution's new string (or in R31_RECORD / R31_ARCHIVE) but absent from its old string
(Lane 16P-R32A, f_facts). Loads the pass by path; its main() is guarded.

Usage: python3 -B new_tokens.py <pass.py>
"""

import importlib.util
import re
import sys

PATS = {
    "sha": re.compile(r"`([0-9a-f]{8})`"),
    "time": re.compile(r"\b(\d{2}:\d{2}(?::\d{2})?Z)"),
    "pr": re.compile(r"(?:juniper-[a-z-]+|canopy|data)?#(\d{3,4})"),
    "cite": re.compile(r"`(:\d+(?:-\d+)?)`"),
}


def toks(s):
    out = {}
    for k, rx in PATS.items():
        out[k] = set(rx.findall(s))
    return out


def main():
    spec = importlib.util.spec_from_file_location("p31", sys.argv[1])
    m = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(m)
    names = {v: k for k, v in vars(m).items() if isinstance(v, str) and v.endswith(".md")}
    for i, (path, old, new) in enumerate(m.SUBS):
        to, tn = toks(old), toks(new)
        diff = {k: sorted(tn[k] - to[k]) for k in PATS}
        if any(diff.values()):
            print(f"SUB {i:2d} {names.get(path, path)}: " + "; ".join(f"{k} {v}" for k, v in diff.items() if v))
    for nm in ("R31_RECORD", "R31_ARCHIVE"):
        t = toks(getattr(m, nm))
        print(f"{nm}: " + "; ".join(f"{k} {sorted(v)}" for k, v in t.items() if v))


if __name__ == "__main__":
    main()
