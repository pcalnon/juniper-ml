#!/usr/bin/env python3
"""
LMU skill-study reevaluation arc, line L0-P (the clause ledger and the annotated paper, plan Part 5): locate every /Ink
stroke of the Overtoad's annotated copy of Voelker, Kajic and Eliasmith (2019), group the strokes, and render the
annotated pages and each group's region so the handwriting can be read and dispositioned.

Project: juniper-ml
Sub-Project: ad-hoc tooling
Author: Paul Calnon
Created: 2026-12-03
Status: ad-hoc -- investigation (LMU skill-study reevaluation arc: line L0-P, the annotations' disposition)
Retire when: RETAINED -- ad-hoc scripts are kept as provenance of record (Overtoad policy 2026-08-25)
Related: notes/JUNIPER_2026-12-03_JUNIPER-RECURRENCE_LMU-SKILL-STUDY-REEVALUATION-PLAN.md (Part 5: the specification);
         reports/2026-12-03_lmu-skill-reevaluation/preregistration_phase1.md (v1.1; PR-8.1, PR-8.2; written against v1.0, and v1.1 changes none of these rules);
         notes/JUNIPER_2026-12-03_JUNIPER-RECURRENCE_LMU-VS-VOELKER-2019-IMPLEMENTATION-AUDIT.md (the L0 note);
         util/ad-hoc/2026-12-03_lmu_reeval_pinned_env.py (activate(): the pre-registration and pin check)

What it does
------------
``run`` (the only subcommand):

1. calls ``activate()`` with the Phase-1 pre-registration's path and the sha256 this script was written against, so it
   refuses to run when the pre-registration changed (PR-8.1) or a pin does not verify (PR-8.2);
2. reads the annotated PDF with pypdf: for every ``/Ink`` annotation, its page, its index in the page's ``/Annots``,
   the bounding box of its ``/InkList`` points (PDF points, origin bottom-left), its ``/Rect``, colour, opacity,
   point count and modification date (the ``/M`` key; no author key is present or read);
3. groups each page's strokes by proximity (union-find over ink bounding boxes grown by ``--join-pt`` points), so a
   handwritten word, a bracket or an underline lands in one group; classifies each stroke's shape (``tap``, ``swipe``,
   ``other``: :func:`stroke_shape`) and lists the printed words it passes over (poppler's ``pdftotext -bbox``; a word
   whose box centre lies within ``--cover-tol-pt`` of the stroke's polyline), joined per group as ``covered_text``;
4. renders each annotated page with poppler's ``pdftoppm`` (grayscale), crops each group's region with a context
   margin, and writes an overview of every annotated page with the group boxes and identifiers drawn; every PNG kept
   under the output directory is checked to be under 400 KB (re-rendered at a lower resolution until it is);
5. optionally (``--color-dir``) writes colour crops at a higher resolution to a scratch directory, for reading only;
6. writes ``annotations.json`` (strokes, groups, renders, the sha256 of the plain and annotated PDFs and of every
   PNG, tool versions, activate()'s record) beside the PNGs.

The readings themselves are made by viewing the PNGs and are recorded in ``disposition.md``; this script only locates
and renders.

Run from the checkout root (the pinned interpreter, bytecode off):

    PYTHONDONTWRITEBYTECODE=1 /opt/miniforge3/envs/JuniperCascor1/bin/python -B \\
        util/ad-hoc/2026-12-03_lmu_reeval_l0p_annotations.py run --color-dir tmp/reeval/l0p/crops_color
"""

from __future__ import annotations

import argparse
import datetime as _dt
import hashlib
import html
import importlib.util
import json
import math
import platform
import re
import shutil
import subprocess  # nosec B404 - runs the host's pdftoppm with an argument list, never a shell
import sys
from pathlib import Path
from typing import Any

REPO = Path(__file__).resolve().parents[2]
HELPER = REPO / "util" / "ad-hoc" / "2026-12-03_lmu_reeval_pinned_env.py"

#: The Phase-1 pre-registration this script checks (v1.1; written against v1.0; PR-0.3, PR-8.1).
PREREG_PATH = "reports/2026-12-03_lmu-skill-reevaluation/preregistration_phase1.md"
PREREG_SHA256 = "705b5d9e6f39e8851c62e477bc611dd331ff22108c1301ffb6090b83b13bcf2d"
PREREG_VERSION = "v1.1"

PAPER = REPO / "papers" / "NeurIPS-2019-legendre-memory-units-continuous-time-representation-in-recurrent-neural-networks-Paper.pdf"
ANNOTATED = REPO / "papers" / "NeurIPS-2019-legendre-memory-units-continuous-time-representation-in-recurrent-neural-networks-Paper_annotated.pdf"
OUT_DIR = REPO / "reports" / "2026-12-03_lmu-skill-reevaluation" / "l0" / "annotations"

#: The brief's limit for every PNG kept under reports/.
MAX_PNG_BYTES = 400 * 1024

#: Named colours of the five /C values the annotated copy uses (RGB in 0..1), for the disposition table.
COLOUR_NAMES = {
    (0.929, 0.2, 0.231): "red",
    (1.0, 0.471, 0.0): "orange",
    (0.2, 0.82, 0.478): "green",
    (0.961, 0.761, 0.067): "yellow",
    (0.208, 0.518, 0.894): "blue",
}


def sha256_file(path: Path | str) -> str:
    digest = hashlib.sha256()
    with open(path, "rb") as fh:
        for chunk in iter(lambda: fh.read(1 << 20), b""):
            digest.update(chunk)
    return digest.hexdigest()


def rel(path: Path | str) -> str:
    resolved = Path(path).resolve()
    return resolved.relative_to(REPO).as_posix() if resolved.is_relative_to(REPO) else str(resolved)


def utc_now() -> str:
    return _dt.datetime.now(_dt.UTC).strftime("%Y-%m-%dT%H:%M:%SZ")


def load_pinned() -> Any:
    spec = importlib.util.spec_from_file_location("lmu_reeval_pinned_env", HELPER)
    if spec is None or spec.loader is None:
        raise SystemExit(f"cannot load {HELPER}")
    module = importlib.util.module_from_spec(spec)
    sys.modules[spec.name] = module
    spec.loader.exec_module(module)
    return module


def colour_name(colour: list[float]) -> str:
    key = tuple(round(float(c), 3) for c in colour)
    best, best_d = "unknown", 1e9
    for ref, name in COLOUR_NAMES.items():
        dist = sum((a - b) ** 2 for a, b in zip(ref, key, strict=True))
        if dist < best_d:
            best, best_d = name, dist
    return best if best_d < 1e-3 else f"unknown{list(key)}"


# ---------------------------------------------------------------------------------------------------------------------
# extraction


def extract_strokes(pdf_path: Path) -> tuple[list[dict[str, Any]], list[dict[str, Any]]]:
    """Every /Ink annotation as a stroke record, and every page's geometry."""
    import pypdf  # imported after activate(); pypdf does not load numpy

    reader = pypdf.PdfReader(str(pdf_path))
    strokes: list[dict[str, Any]] = []
    pages: list[dict[str, Any]] = []
    for page_index, page in enumerate(reader.pages):
        box = [float(v) for v in page.mediabox]
        crop = [float(v) for v in page.cropbox]
        pages.append({"page": page_index + 1, "mediabox": box, "cropbox": crop, "rotate": int(page.get("/Rotate", 0) or 0)})
        annots = page.get("/Annots")
        if annots is None:
            continue
        for annot_index, ref in enumerate(annots):
            obj = ref.get_object()
            if obj.get("/Subtype") != "/Ink":
                continue
            xs: list[float] = []
            ys: list[float] = []
            n_points = 0
            polylines: list[list[list[float]]] = []
            for path in obj.get("/InkList", []):
                coords = [float(v) for v in path]
                xs.extend(coords[0::2])
                ys.extend(coords[1::2])
                n_points += len(coords) // 2
                polylines.append([[round(x, 2), round(y, 2)] for x, y in zip(coords[0::2], coords[1::2], strict=True)])
            colour = [float(v) for v in obj.get("/C", [])]
            record = {
                "page": page_index + 1,
                "annot_index": annot_index,
                "ink_bbox": [round(min(xs), 2), round(min(ys), 2), round(max(xs), 2), round(max(ys), 2)],
                "rect": [round(float(v), 2) for v in obj.get("/Rect", [])],
                "colour_rgb": [round(c, 4) for c in colour],
                "colour": colour_name(colour),
                "opacity": float(obj.get("/CA", 1.0)),
                "n_paths": len(polylines),
                "n_points": n_points,
                "modified": str(obj.get("/M", "")),
            }
            record.update(stroke_shape(polylines))
            record["polylines"] = polylines
            strokes.append(record)
    return strokes, pages


def _reversals(values: list[float]) -> int:
    steps = [b - a for a, b in zip(values, values[1:], strict=False) if abs(b - a) > 0.5]
    return sum(1 for a, b in zip(steps, steps[1:], strict=False) if a * b < 0)


def stroke_shape(polylines: list[list[list[float]]]) -> dict[str, Any]:
    """Path length, extent and direction reversals of a stroke, and a shape class.

    ``tap``: two points within a 12-point box (a stylus touch with no path); ``swipe``: a stroke at least three times
    as wide as it is tall (a highlighter pass, possibly zig-zagging over several lines); ``other``: anything else (a
    scribble or a vertical mark). Handwritten text would show as many ``other`` strokes of letter height with many
    direction reversals; the classes are recorded so that the disposition's "no handwriting" can be checked."""
    points = [p for line in polylines for p in line]
    xs = [p[0] for p in points]
    ys = [p[1] for p in points]
    width, height = max(xs) - min(xs), max(ys) - min(ys)
    length = sum(math.dist(a, b) for line in polylines for a, b in zip(line, line[1:], strict=False))
    if len(points) == 2 and width <= 12 and height <= 12:
        shape = "tap"
    elif width >= 3 * max(height, 1.0):
        shape = "swipe"
    else:
        shape = "other"
    return {"width_pt": round(width, 2), "height_pt": round(height, 2), "path_length_pt": round(length, 1), "x_reversals": sum(_reversals([p[0] for p in line]) for line in polylines), "y_reversals": sum(_reversals([p[1] for p in line]) for line in polylines), "shape": shape}


# ---------------------------------------------------------------------------------------------------------------------
# the printed words each stroke passes over


def page_words(pdf_path: Path, page: int, work: Path) -> tuple[float, list[dict[str, Any]]]:
    """Words of one page with their boxes, from poppler's ``pdftotext -bbox`` (top-left origin, points)."""
    exe = shutil.which("pdftotext")
    if exe is None:
        raise SystemExit("pdftotext is not on PATH")
    dest = work / f"page{page:02d}_words.html"
    subprocess.run([exe, "-f", str(page), "-l", str(page), "-bbox", str(pdf_path), str(dest)], check=True)  # nosec B603 - fixed argument list
    text = dest.read_text(encoding="utf-8")
    height_match = re.search(r'<page width="([0-9.]+)" height="([0-9.]+)"', text)
    if height_match is None:
        raise SystemExit(f"no page element in {dest}")
    words = []
    for m in re.finditer(r'<word xMin="([0-9.]+)" yMin="([0-9.]+)" xMax="([0-9.]+)" yMax="([0-9.]+)">(.*?)</word>', text):
        x0, y0, x1, y1 = (float(m.group(i)) for i in range(1, 5))
        words.append({"order": len(words), "box_top_origin": [x0, y0, x1, y1], "text": html.unescape(m.group(5))})
    return float(height_match.group(2)), words


def _point_segment_distance(p: tuple[float, float], a: tuple[float, float], b: tuple[float, float]) -> float:
    ax, ay = a
    bx, by = b
    dx, dy = bx - ax, by - ay
    if dx == 0 and dy == 0:
        return math.dist(p, a)
    t = max(0.0, min(1.0, ((p[0] - ax) * dx + (p[1] - ay) * dy) / (dx * dx + dy * dy)))
    return math.dist(p, (ax + t * dx, ay + t * dy))


def covered_words(stroke: dict[str, Any], words: list[dict[str, Any]], page_height: float, tol_pt: float) -> list[int]:
    """Indices of the words whose box centre lies within ``tol_pt`` of the stroke's polyline (taps cover nothing)."""
    if stroke["shape"] == "tap":
        return []
    lines = [[(x, page_height - y) for x, y in line] for line in stroke["polylines"]]
    hits = []
    for word in words:
        x0, y0, x1, y1 = word["box_top_origin"]
        centre = ((x0 + x1) / 2, (y0 + y1) / 2)
        if any(_point_segment_distance(centre, a, b) <= tol_pt for line in lines for a, b in zip(line, line[1:], strict=False)):
            hits.append(word["order"])
    return hits


def group_strokes(strokes: list[dict[str, Any]], join_pt: float) -> list[dict[str, Any]]:
    """Union-find per page over ink boxes grown by ``join_pt`` points; groups ordered top to bottom, left to right."""
    parent = list(range(len(strokes)))

    def find(i: int) -> int:
        while parent[i] != i:
            parent[i] = parent[parent[i]]
            i = parent[i]
        return i

    def near(a: list[float], b: list[float]) -> bool:
        return not (a[2] + join_pt < b[0] or b[2] + join_pt < a[0] or a[3] + join_pt < b[1] or b[3] + join_pt < a[1])

    for i, si in enumerate(strokes):
        for j in range(i + 1, len(strokes)):
            sj = strokes[j]
            if si["page"] == sj["page"] and near(si["ink_bbox"], sj["ink_bbox"]):
                parent[find(i)] = find(j)
    members: dict[int, list[int]] = {}
    for i in range(len(strokes)):
        members.setdefault(find(i), []).append(i)
    groups = []
    for idx in members.values():
        boxes = [strokes[i]["ink_bbox"] for i in idx]
        bbox = [min(b[0] for b in boxes), min(b[1] for b in boxes), max(b[2] for b in boxes), max(b[3] for b in boxes)]
        shapes: dict[str, int] = {}
        for i in idx:
            shapes[strokes[i]["shape"]] = shapes.get(strokes[i]["shape"], 0) + 1
        groups.append({"page": strokes[idx[0]]["page"], "stroke_ids": sorted(idx), "bbox": [round(v, 2) for v in bbox], "colours": sorted({strokes[i]["colour"] for i in idx}), "shapes": dict(sorted(shapes.items()))})
    groups.sort(key=lambda g: (g["page"], -g["bbox"][3], g["bbox"][0]))
    per_page: dict[int, int] = {}
    for group in groups:
        per_page[group["page"]] = per_page.get(group["page"], 0) + 1
        group["group_id"] = f"p{group['page']:02d}-g{per_page[group['page']]:02d}"
        for i in group["stroke_ids"]:
            strokes[i]["group_id"] = group["group_id"]
    return groups


# ---------------------------------------------------------------------------------------------------------------------
# rendering


def pdftoppm_version() -> str:
    exe = shutil.which("pdftoppm")
    if exe is None:
        raise SystemExit("pdftoppm is not on PATH")
    proc = subprocess.run([exe, "-v"], capture_output=True, text=True, check=False)  # nosec B603 - fixed argument list
    return (proc.stderr or proc.stdout).strip().splitlines()[0]


def render_page(pdf_path: Path, page: int, dpi: int, gray: bool, dest_stem: Path) -> Path:
    exe = shutil.which("pdftoppm")
    if exe is None:
        raise SystemExit("pdftoppm is not on PATH")
    args = [exe, "-f", str(page), "-l", str(page), "-r", str(dpi), "-png", "-singlefile"]
    if gray:
        args.append("-gray")
    args += [str(pdf_path), str(dest_stem)]
    subprocess.run(args, check=True)  # nosec B603 - fixed argument list, paths from this script
    return dest_stem.with_suffix(".png")


def pt_box_to_px(bbox: list[float], page_height: float, dpi: int, margin_pt: float, size: tuple[int, int]) -> tuple[int, int, int, int]:
    scale = dpi / 72.0
    x0 = max(0, int((bbox[0] - margin_pt) * scale))
    x1 = min(size[0], int((bbox[2] + margin_pt) * scale) + 1)
    y0 = max(0, int((page_height - bbox[3] - margin_pt) * scale))
    y1 = min(size[1], int((page_height - bbox[1] + margin_pt) * scale) + 1)
    return x0, y0, x1, y1


def save_png_under_limit(image: Any, path: Path) -> dict[str, Any]:
    """Save ``image``; if it exceeds the limit, halve-step its resolution until it fits. Returns the record."""
    from PIL import Image

    scale = 1.0
    current = image
    while True:
        current.save(path, format="PNG", optimize=True)
        size = path.stat().st_size
        if size < MAX_PNG_BYTES:
            return {"file": path.name, "bytes": size, "downscale": round(scale, 3), "px": list(current.size), "sha256": sha256_file(path)}
        scale *= 0.8
        current = image.resize((max(1, int(image.size[0] * scale)), max(1, int(image.size[1] * scale))), Image.Resampling.LANCZOS)


def run(args: argparse.Namespace) -> None:
    pinned = load_pinned()
    activation = pinned.activate(prereg_path=PREREG_PATH, prereg_sha256=PREREG_SHA256, blas_threads="1")
    from PIL import Image, ImageDraw

    out_dir = Path(args.out_dir).resolve()
    out_dir.mkdir(parents=True, exist_ok=True)
    work = Path(args.work_dir).resolve()
    work.mkdir(parents=True, exist_ok=True)
    colour_dir = Path(args.color_dir).resolve() if args.color_dir else None
    if colour_dir is not None:
        colour_dir.mkdir(parents=True, exist_ok=True)

    strokes, pages = extract_strokes(ANNOTATED)
    groups = group_strokes(strokes, args.join_pt)
    page_geom = {p["page"]: p for p in pages}
    annotated_pages = sorted({s["page"] for s in strokes})

    renders: list[dict[str, Any]] = []
    for page in annotated_pages:
        height = page_geom[page]["mediabox"][3] - page_geom[page]["mediabox"][1]
        page_groups = [g for g in groups if g["page"] == page]
        # the printed words under each stroke, in poppler's reading order, per group
        words_height, words = page_words(ANNOTATED, page, work)
        if abs(words_height - height) > 0.5:
            raise SystemExit(f"page {page}: pdftotext height {words_height} != mediabox height {height}")
        for group in page_groups:
            hit: set[int] = set()
            for i in group["stroke_ids"]:
                strokes[i]["covered_word_orders"] = covered_words(strokes[i], words, height, args.cover_tol_pt)
                hit.update(strokes[i]["covered_word_orders"])
            group["covered_text"] = " ".join(words[k]["text"] for k in sorted(hit))
            group["covered_word_count"] = len(hit)
        # the crop source: one grayscale render of the page at the crop resolution
        crop_src = Image.open(render_page(ANNOTATED, page, args.crop_dpi, True, work / f"page{page:02d}_crop_src"))
        for group in page_groups:
            box = pt_box_to_px(group["bbox"], height, args.crop_dpi, args.margin_pt, crop_src.size)
            record = save_png_under_limit(crop_src.crop(box), out_dir / f"{group['group_id']}.png")
            record.update({"dpi": args.crop_dpi, "margin_pt": args.margin_pt, "crop_px": list(box)})
            group["crop"] = record
        if colour_dir is not None:
            colour_src = Image.open(render_page(ANNOTATED, page, args.color_dpi, False, work / f"page{page:02d}_colour_src"))
            for group in page_groups:
                box = pt_box_to_px(group["bbox"], height, args.color_dpi, args.margin_pt, colour_src.size)
                colour_src.crop(box).save(colour_dir / f"{group['group_id']}.png", format="PNG")
        # the overview: the page at a lower resolution, every group boxed and labelled
        overview = Image.open(render_page(ANNOTATED, page, args.overview_dpi, True, work / f"page{page:02d}_overview_src")).convert("L")
        draw = ImageDraw.Draw(overview)
        for group in page_groups:
            x0, y0, x1, y1 = pt_box_to_px(group["bbox"], height, args.overview_dpi, 2.0, overview.size)
            draw.rectangle([x0, y0, x1, y1], outline=0, width=1)
            draw.text((x0 + 1, max(0, y0 - 10)), group["group_id"].split("-")[1], fill=0)
        record = save_png_under_limit(overview, out_dir / f"page{page:02d}_overview.png")
        record.update({"page": page, "dpi": args.overview_dpi, "n_groups": len(page_groups), "n_strokes": sum(len(g["stroke_ids"]) for g in page_groups)})
        renders.append(record)

    result = {
        "what": "Every /Ink stroke of the annotated LMU paper, grouped by proximity, with a grayscale crop per group and an overview per annotated page (line L0-P; plan Part 5). Readings are in disposition.md.",
        "generated_utc": utc_now(),
        "script": {"path": rel(__file__), "sha256": sha256_file(__file__)},
        "prereg": {"path": PREREG_PATH, "version": PREREG_VERSION, "sha256_written_against": PREREG_SHA256, "check": activation.get("prereg")},
        "activate": activation,
        "inputs": {"paper": {"path": rel(PAPER), "sha256": sha256_file(PAPER)}, "annotated": {"path": rel(ANNOTATED), "sha256": sha256_file(ANNOTATED)}},
        "tools": {"pdftoppm": pdftoppm_version(), "python": platform.python_version(), "pypdf": __import__("pypdf").__version__, "pillow": __import__("PIL").__version__},
        "parameters": {"join_pt": args.join_pt, "margin_pt": args.margin_pt, "crop_dpi": args.crop_dpi, "overview_dpi": args.overview_dpi, "colour_dpi": args.color_dpi if colour_dir else None, "max_png_bytes": MAX_PNG_BYTES, "cover_tol_pt": args.cover_tol_pt},
        "coordinates": "PDF points, origin at the page's bottom-left; bbox = [x0, y0, x1, y1]; word boxes from pdftotext -bbox are top-left origin",
        "covered_text_rule": f"a printed word is covered by a stroke when its box centre lies within {args.cover_tol_pt} pt of the stroke's polyline (every /Rect pads its ink box by 10 pt, and the rendered bands are about 10 pt thick); taps cover nothing",
        "pages": pages,
        "counts": {
            "strokes": len(strokes),
            "groups": len(groups),
            "per_page_strokes": {str(p): sum(1 for s in strokes if s["page"] == p) for p in annotated_pages},
            "per_page_groups": {str(p): sum(1 for g in groups if g["page"] == p) for p in annotated_pages},
            "shapes": {k: sum(1 for s in strokes if s["shape"] == k) for k in ("tap", "swipe", "other")},
            "max_stroke_height_pt": max(s["height_pt"] for s in strokes),
            "modified_range": [min(s["modified"] for s in strokes), max(s["modified"] for s in strokes)],
        },
        "strokes": strokes,
        "groups": groups,
        "overviews": renders,
        "colour_crops_dir": rel(colour_dir) if colour_dir else None,
    }
    out = out_dir / "annotations.json"
    out.write_text(json.dumps(result, indent=1) + "\n", encoding="utf-8")
    print(json.dumps({"wrote": rel(out), "sha256": sha256_file(out), "strokes": len(strokes), "groups": len(groups), "per_page_groups": result["counts"]["per_page_groups"]}, indent=1))


def main() -> None:
    parser = argparse.ArgumentParser(description=__doc__.split("\n\n")[0], formatter_class=argparse.RawDescriptionHelpFormatter)
    sub = parser.add_subparsers(dest="command", required=True)
    cmd = sub.add_parser("run", help="extract, group and render the annotations")
    cmd.add_argument("--out-dir", default=str(OUT_DIR), help="where the grayscale PNGs and annotations.json go")
    cmd.add_argument("--work-dir", default=str(REPO / "tmp" / "reeval" / "l0p" / "render_work"), help="scratch for full-page renders")
    cmd.add_argument("--color-dir", default=None, help="scratch directory for colour crops (for reading only; not kept in reports/)")
    cmd.add_argument("--join-pt", type=float, default=7.0, help="strokes whose ink boxes come within this many points join one group")
    cmd.add_argument("--margin-pt", type=float, default=24.0, help="context margin around a group's box in its crop, points")
    cmd.add_argument("--crop-dpi", type=int, default=120)
    cmd.add_argument("--overview-dpi", type=int, default=72)
    cmd.add_argument("--color-dpi", type=int, default=170)
    cmd.add_argument("--cover-tol-pt", type=float, default=6.0, help="a word is covered when its box centre lies within this many points of a stroke")
    args = parser.parse_args()
    if args.command == "run":
        run(args)


if __name__ == "__main__":
    main()
