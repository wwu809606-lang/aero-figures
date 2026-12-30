"""Optional visual review prompts for PDF figures. Exit 0 on review findings, 2 on errors."""
import argparse
import json
from pathlib import Path

import fitz


def rgb(color, opacity):
    """Approximate a fill over white, using the RGB values returned by MuPDF."""
    if not color or not opacity:
        return None
    return tuple(round(255 * (1 - opacity * (1 - c))) for c in color)


def color_hex(color):
    return "#%02X%02X%02X" % color if color else None


def luma(color):
    return sum(c * weight for c, weight in zip(color, (0.213, 0.715, 0.072)))


def coords(rect):
    return [round(v, 2) for v in rect]


def geometry(page):
    frames, bars = [], []
    for d in page.get_cdrawings():
        items = d.get("items", ())
        if len(items) != 1:
            continue
        op = items[0][0]
        r = fitz.Rect(d["rect"])
        if r.height < 10:
            continue
        fill = rgb(d.get("fill"), d.get("fill_opacity", 1))
        stroke = rgb(d.get("color"), d.get("stroke_opacity", 1))
        width = d.get("width") or 0
        if op == "re" and r.width >= 20 and (fill or stroke):
            frames.append((r, fill))
        elif op == "re" and fill and 1 <= r.width <= 7 and r.height >= 4 * r.width:
            bars.append((r, fill))
        elif op == "l" and stroke and r.width < 0.25 and 1.2 <= width <= 7:
            bars.append((fitz.Rect(r.x0-width/2, r.y0, r.x1+width/2, r.y1), stroke))
    return frames, bars


def review(page):
    frames, bars = geometry(page)
    words = [(fitz.Rect(w[:4]), w[4]) for w in page.get_text("words")]
    for rect, fill in frames:
        tinted = fill and max(fill) - min(fill) >= 2
        accents = []
        for bar, color in bars:
            if (bar.x0 - 2 <= rect.x0 <= bar.x1 + 2
                    and abs(bar.y0 - rect.y0) <= max(2, 0.1 * rect.height)
                    and abs(bar.y1 - rect.y1) <= max(2, 0.1 * rect.height)
                    and luma(color) + 25 < luma(fill or (255, 255, 255))):
                accents.append({"bbox_pt": coords(bar), "color": color_hex(color)})
        if not tinted and not accents:
            continue
        labels = [word for box, word in words if box.get_area() > 0
                  and (box & rect).get_area() >= 0.8 * box.get_area()]
        if labels:
            flags = ["tinted-text-panel"] if tinted else []
            if accents:
                flags.append("left-accent")
            yield {"page": page.number + 1, "flags": flags, "bbox_pt": coords(rect),
                   "fill": color_hex(fill), "text_sample": " ".join(labels[:12]),
                   "left_accents": accents}


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--json", type=Path, help="Write a machine-readable review record")
    parser.add_argument("files", nargs="+", type=Path)
    args = parser.parse_args()
    if args.json and args.json.resolve() in [p.resolve() for p in args.files]:
        parser.error("Output must differ from every input")
    results = []
    report = {
        "coordinates": "Page numbers start at 1. Boxes are [left, top, right, bottom] in points from the unrotated page's top left.",
        "review": "Remove decorative fills and left strips. Verify whether any reported color actually encodes a scientific variable.",
        "limits": "Heuristic only. Chart marks and axes can trigger prompts. Examines single rectangle paths at least 20 by 10 pt with extractable words and optional aligned left strokes or strips. Can miss standalone strips, complex paths, clipping, masks, outlined text, scans or low contrast. Colors assume a white background. No finding does not certify compliance.",
        "results": results,
    }
    for path in args.files:
        row = {"file": str(path)}
        results.append(row)
        try:
            with fitz.open(path) as doc:
                if not doc.is_pdf or doc.needs_pass or not doc.page_count:
                    raise ValueError("Expected an unlocked, nonempty PDF")
                row["findings"] = [item for p in doc for item in review(p)]
            print(f"{path}  {len(row['findings'])} review candidate(s)")
            for item in row["findings"]:
                print(f"  p{item['page']} {item['bbox_pt']} {', '.join(item['flags'])}  {item['text_sample']}")
        except Exception as exc:
            row["error"] = str(exc)
            print(f"{path}  ERROR {exc}")
    print(report["coordinates"], report["review"], report["limits"], sep="\n")
    if args.json:
        args.json.write_text(json.dumps(report, indent=2, ensure_ascii=False) + "\n", encoding="utf-8")
    return 2 if any("error" in r for r in results) else 0


if __name__ == "__main__":
    raise SystemExit(main())
