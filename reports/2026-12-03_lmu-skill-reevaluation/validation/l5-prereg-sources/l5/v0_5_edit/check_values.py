#!/usr/bin/env python3
"""
Prove that every number VALUE_MAP.json maps is printed in the draft v0.5 candidate where it is mapped and equals its
values.json key under the stated rounding (none), and that no "[values lane]" marker is left.

Project: juniper-ml
Sub-Project: LMU skill-study reevaluation arc, line L5 (lane L5F9, session 14; this copy lane L5F11, session 16)
Author: Paul Calnon
Created: 2026-12-30 (a copy of tmp/reeval/l5/v0_4_edit/check_values.py, created 2026-12-27, with one family added)
Status: ad-hoc -- read-only check; prints counts, ids and pass/fail only (no value)
Retire when: RETAINED
Related: tmp/reeval/briefs/L5_V0_5_EDITOR.md; review round 1, lane V, V-4 (the family sesoi_u5_cells: the cells alone)

Usage: check_values.py [VALUE_MAP.json [values.json [candidate.md]]]   (defaults: the files beside this one and the run of
record's values.json). Its readers are written apart from print_values.py's: it re-parses each printed cell with
anchored patterns (so nothing unmapped can stand in a mapped cell), recomputes every range's least and greatest over the
units the row names, and recounts every derived count. Exit 0 only if every check passes. Paths derive from this file's
location.
"""

from __future__ import annotations

import hashlib
import json
import pathlib
import re
import sys

HERE = pathlib.Path(__file__).resolve().parent
VALUES_SHA256 = "26a49db335676e7253eb78adcc4696a79d99a12c848a67ea8ba60737cd4fc1c6"
HS = ["1", "2", "3", "5", "10", "21", "42", "63"]
NUM = r"-?[0-9][0-9.e+-]*"
ENTRY = re.compile(r"^(\S+) \(class (\d+), sign ([+-]\d+), mapped R2 (" + NUM + r")\)$")
PES = re.compile(r"^(\d+) \((\d+), (\d+)\); (" + NUM + r")(?:; as mapped (" + NUM + r"))?$")
RANGE = re.compile(r"^(" + NUM + r") to (" + NUM + r")$")


def get(d, key):
    o = d
    for k in key:
        o = o[k]
    return o


def family_values(d: dict, family: str, h: str) -> list[tuple[tuple, float]]:
    """Every (key, value) a row ranges over, read independently of print_values.py."""
    res = []
    if family in ("sesoi_u1", "sesoi_u5", "p_h_in_span"):
        src = "p_h" if family == "p_h_in_span" else family
        for k, v in d[src].items():
            parts = k.split("|")
            if family == "p_h_in_span":
                if len(parts) == 6 and parts[3] == "in_span" and parts[-1] == "h" + h:
                    res.append(((src, k, "p_h"), v["p_h"]))
            elif ("h" + h) in (parts[-1], parts[1] if len(parts) == 3 else None):
                res.append(((src, k), v))
    elif family == "sesoi_u5_cells":
        res = [(("sesoi_u5", k), v) for k, v in d["sesoi_u5"].items() if k.split("|")[-1] == "h" + h and len(k.split("|")) != 3]
    elif family == "m_h":
        res = [(("m_h", ds, h, "m_h"), byh[h]["m_h"]) for ds, byh in d["m_h"].items() if h in byh]
    elif family == "nf_h":
        res = [(("nf_h", ds, t, "by_part", p, "by_h", h, "nf"), pr["by_h"][h]["nf"]) for ds, byt in d["nf_h"].items() for t, r in byt.items() for p, pr in r["by_part"].items()]
    elif family in ("q", "m_u3"):
        for ds, byh in d[family].items():
            v = byh[h]
            res.append(((family, ds, h, "q") if family == "q" else (family, ds, h), v["q"] if family == "q" else v))
    return res


def derived(d: dict, name: str):
    if name == "q_units":
        return sum(len(b) for b in d["q"].values())
    if name == "q_units_weakly_identified":
        return sum(1 for b in d["q"].values() for r in b.values() if r["resolution"].startswith("weakly_identified"))
    if name == "nf_intervals":
        return sum(len(pr["by_h"]) for b in d["nf_h"].values() for r in b.values() for pr in r["by_part"].values())
    if name == "nf_intervals_withheld":
        return sum(1 for b in d["nf_h"].values() for r in b.values() for pr in r["by_part"].values() for x in pr["by_h"].values() if x["interval_withheld"] is True)
    if name == "own_row_tickers":
        return [t for t, r in d["nf_h"]["pooled_2015-2022_lb64"].items() if (r["pooled_fit"] or "").startswith("own_rows")]
    if name == "t33_statement_both":
        return list(d["lists_l5_2_7_t33_statement"].values())
    raise KeyError(name)


def main() -> int:
    args = sys.argv[1:]
    vmap_p = pathlib.Path(args[0]) if len(args) > 0 else HERE / "VALUE_MAP.json"
    vals_p = pathlib.Path(args[1]) if len(args) > 1 else HERE.parent / "values_run2" / "out" / "values.json"
    cand_p = pathlib.Path(args[2]) if len(args) > 2 else HERE / "l5_preregistration_DRAFT_v0_5_candidate.md"
    raw = vals_p.read_bytes()
    fails: list[str] = []
    if hashlib.sha256(raw).hexdigest() != VALUES_SHA256:
        fails.append("values.json sha256")
    d = json.loads(raw)
    with open(vmap_p, encoding="utf-8") as fh:
        vmap = json.load(fh)
    cand = cand_p.read_text(encoding="utf-8")
    lines = cand.split("\n")
    markers = cand.count("[values lane]")
    if markers:
        fails.append(f"{markers} [values lane] markers left")
    if VALUES_SHA256 not in cand:
        fails.append("values.json's sha256 not printed")
    covered: dict[tuple[str, int], set] = {}

    def cell(prefix: str, ci: int) -> str:
        hit = [ln for ln in lines if ln.startswith(prefix)]
        if len(hit) != 1:
            raise LookupError(f"row prefix found {len(hit)} times")
        cells = [c.strip() for c in hit[0].strip().strip("|").split("|")]
        return cells[ci]

    n_num = 0
    for e in vmap["entries"]:
        loc = e["locator"]
        try:
            val = get(d, e["key"]) if "derived" not in e else derived(d, e["derived"])
            if loc["type"] == "table_cell":
                txt = cell(loc["row_prefix"], loc["cell_index"])
                part = loc["part"]
                covered.setdefault((loc["row_prefix"], loc["cell_index"]), set()).add((part, loc.get("entry_index"), loc.get("field")))
                if part == "single":
                    printed = txt
                elif part in ("min", "max"):
                    m = RANGE.match(txt)
                    if not m:
                        raise ValueError("range cell does not parse")
                    printed = m.group(1) if part == "min" else m.group(2)
                    us = family_values(d, e["over"]["family"], e["over"]["h"])
                    if len(us) != e["over"]["units"] or any(v is None for _, v in us):
                        raise ValueError("unit count differs or a unit is withheld")
                    ext = min(v for _, v in us) if part == "min" else max(v for _, v in us)
                    if ext != val or tuple(e["key"]) not in {k for k, _ in us}:
                        raise ValueError("the mapped key is not the row's extreme")
                elif part in ("pes", "as_mapped"):
                    m = PES.match(txt)
                    if not m:
                        raise ValueError("PES cell does not parse")
                    kindcell = e["key"][1]
                    rec = d["pes"][kindcell]
                    if (int(m.group(1)), int(m.group(2)), int(m.group(3))) != (rec["class"], rec["effects"], rec["groups"]):
                        raise ValueError("printed counts differ from the record's")
                    if (m.group(5) is not None) != (kindcell in d["c3_16"]):
                        raise ValueError("as-mapped reading present where no C3-16 cell, or absent where one")
                    printed = m.group(4) if part == "pes" else m.group(5)
                elif part == "none":
                    printed = txt
                    if txt != "none detectable" or val != "none detectable":
                        raise ValueError("none-detectable cell differs")
                elif part == "entry":
                    ents = txt.split("; ")
                    m = ENTRY.match(ents[loc["entry_index"]])
                    if not m:
                        raise ValueError("list entry does not parse")
                    if len(ents) != len(get(d, e["key"][:2])):
                        raise ValueError("entry count differs")
                    printed = m.group({"effect": 1, "class": 2, "sign": 3, "mapped_r2": 4}[loc["field"]])
                else:
                    raise ValueError(part)
            elif loc["type"] == "text":
                if cand.count(loc["context"]) != 1:
                    raise LookupError(f"context found {cand.count(loc['context'])} times")
                if e["printed"] not in loc["context"]:
                    raise ValueError("printed text not in its context")
                printed = e["printed"]
            else:
                raise ValueError(loc["type"])
            if printed != e["printed"]:
                raise ValueError("printed text differs from the map")
            if isinstance(val, bool):
                raise ValueError("a boolean key")
            if isinstance(val, float):
                n_num += 1
                if float(printed) != val or printed != repr(val):
                    raise ValueError("not equal to the key's value as held")
            elif isinstance(val, int):
                if int(printed) != val:
                    raise ValueError("integer differs")
            elif isinstance(val, str):
                if printed != val:
                    raise ValueError("string differs")
            elif isinstance(val, list):
                if e["derived"] == "own_row_tickers":
                    names = re.split(r", | and ", printed)
                    if names != val:
                        raise ValueError("ticker list differs")
                elif e["derived"] == "t33_statement_both":
                    if len(set(val)) != 1 or printed != val[0]:
                        raise ValueError("statement differs")
            else:
                raise ValueError(type(val).__name__)
        except (LookupError, ValueError, KeyError, IndexError, TypeError) as exc:
            fails.append(f"{e['id']}: {exc}")
    # completeness: every cell of every mapped table row is covered as its form requires
    rows = {p for p, _ in covered}
    for p in rows:
        hit = [ln for ln in lines if ln.startswith(p)]
        ncell = len(hit[0].strip().strip("|").split("|")) - 1 if len(hit) == 1 else 0
        for ci in range(1, ncell + 1):
            parts = covered.get((p, ci), set())
            kinds = {x[0] for x in parts}
            if not parts:
                fails.append(f"row {p.strip()[:40]} cell {ci}: not mapped")
            elif kinds <= {"min", "max"} and kinds != {"min", "max"}:
                fails.append(f"row {p.strip()[:40]} cell {ci}: half a range")
            elif "entry" in kinds:
                txt = cell(p, ci)
                if len(parts) != 4 * len(txt.split("; ")):
                    fails.append(f"row {p.strip()[:40]} cell {ci}: entry fields unmapped")
    print(f"map entries: {len(vmap['entries'])}; mapped numbers (floats) checked: {n_num}; table rows: {len(rows)}; [values lane] markers left: {markers}")
    for f in fails:
        print("FAIL", f)
    print("RESULT", "PASS" if not fails else f"FAIL ({len(fails)})")
    return 0 if not fails else 1


if __name__ == "__main__":
    sys.exit(main())
