#!/usr/bin/env python3
"""Conservative, read-only preflight for standalone scientific figure PDFs.

Requires PyMuPDF and fontTools. Run on the exported file, at submission size.
This is a technical gate. Review the render and the editable source as well.
"""
import argparse
import hashlib
import io
import json
import math
import re
import sys
from pathlib import Path

import fitz
from fontTools.ttLib import TTFont

LIMITS = (
    "Scope: one static PDF page. Images require registered, pixel-matched illustration or project result "
    "placements in the matching job. Live text must use identifiable embedded TrueType outlines. "
    "A pass does not identify outlined labels mixed with live text, certify font "
    "provenance, or rule out internal clipping, occlusion and overlaps. Check "
    "source labels, symbols, contrast, annotations and science by eye."
)


def is_times(name):
    """Accept actual TNR PostScript variants, never Times or Nimbus Roman."""
    clean = re.sub(r"^[A-Z]{6}\+", "", name or "")
    clean = re.sub(r"[\s,_-]", "", clean).lower()
    return bool(re.fullmatch(r"timesnewroman(?:ps)?(?:regular|bolditalic|bold|italic)?(?:mt)?", clean))


def check_font(doc, entry, fail):
    xref, ext, kind, name = entry[:4]
    result = dict(xref=xref, name=name, subtype=kind, embedded=False)
    if kind == "Type3":
        fail("type3", name)
    if not is_times(name):
        fail("font-family", name)
    raw = doc.extract_font(xref)[3] if xref else None
    if not raw:
        fail("font-not-embedded", name)
        return result
    result.update(embedded=True, program_sha256=hashlib.sha256(raw).hexdigest())
    try:
        with TTFont(io.BytesIO(raw)) as font:
            if ext != "ttf" or "glyf" not in font or kind not in ("Type0", "TrueType", "CIDFontType2"):
                fail("font-format", name)
            family = font["name"].getDebugName(1)
            ps = font["name"].getDebugName(6)
            result.update(family=family, postscript=ps)
            if not is_times(family) or not is_times(ps):
                fail("font-program", f"{name} contains {family} / {ps}")
    except Exception as err:
        fail("font-unverifiable", f"{name}: {err}")
    return result


_MARK = re.compile(r'[?？¿﹖⁇⁈⁉؟]')
_LEAD = re.compile(r"^(?:can|could|does|do|did|is|are|was|were|should|would|will|has|have|how|why|when|where|what|which|who|whether)\s+\S+\s+\S+",re.I)
_CN = re.compile(r'^(?:为何|如何|为什么|能否|是否|可否|怎样|怎么|有无)|[吗麼么呢]$')
_WORD = re.compile(r"[^\W_]+(?:[-‑–'][^\W_]+)*",re.UNICODE)

def wording(lines, fail):
    """Screen visible text only. Confirm semantics and multiline labels by inspection."""
    count=0
    review=[]
    for raw in lines:
        line=' '.join(raw.split())
        if not line:continue
        for part in re.split(r'[|｜:：]|\s+[—–]\s+',line):
            phrase=re.sub(r'^\s*(?:\([a-zA-Z0-9]+\)|\d+[.)]?\s+|[A-Z][.)]\s+)\s*','',part).strip()
            if _MARK.search(part) or _LEAD.match(phrase) or _CN.search(phrase):
                fail('on-figure-question',line)
                break
        terms=[w for w in _WORD.findall(line) if any(c.isalpha() for c in w)]
        count+=len(terms)
        if len(terms)>5 or re.search(r'\b(?:is|are|remains|shows|indicates|was|were|will)\b|^\s*(?:\d+\s+)?(?:compare|determine|identify|calculate|evaluate|check|estimate)\s+',line,re.I):
            review.append(line)
    return dict(word_tokens=count,review_lines=review,
                instruction='Inspect total density and wrapped labels. Remove questions even without punctuation. Prefer brief noun phrases.')

def identifiers(live,plan,fail):
    """Keep provenance out of the visible layer. Do not suppress legitimate numbers."""
    private=plan.get('private_labels',[])
    if not isinstance(private,list) or not all(isinstance(v,str) and v.strip() for v in private):
        fail('private-labels','Use a list of exact nonempty labels')
        private=[]
    job=str(plan.get('id',''))
    if job and not job.isdigit() and len(job)>1:private=[*private,job]
    words=' '.join(live.split())
    for field in ('title','figure_title','suptitle','overall_title'):
        value=plan.get(field)
        if isinstance(value,str) and value.strip() and ' '.join(value.split()).casefold() in words.casefold():
            fail('overall-title','Move the overall figure title to the external caption')
    if re.search(r'(?im)^\s*(?:fig(?:ure)?[.]?\s*\d+[.:]|图\s*\d+\s*[.：:])\s*\S',live):
        fail('on-figure-caption','Move figure numbering and caption outside the drawing')
    for label in sorted(set(private)):
        if re.search(r'(?<!\w)'+re.escape(' '.join(label.split()))+r'(?!\w)',words,re.I):
            fail('internal-identifier',label)
    if plan.get('family')=='roadmap':
        for title in plan.get('frame_titles',[]) or []:
            if isinstance(title,str) and re.match(r'^\s*(?:(?:step|stage|phase)\s*\d+\b|\(\d+\)|\d+[.)、:：]?\s+[A-Za-z\u4e00-\u9fff])',title,re.I):
                fail('stage-number',title)
    return sorted(set(re.findall(r'(?<!\w)[A-Za-z]{1,12}[-_]?\d+[A-Za-z0-9_-]*(?!\w)',live)))

def audit(path, width_mm=None, min_pt=7.0, *, context=None):
    path = Path(path)
    errors = []
    report = dict(file=str(path), passed=False, errors=errors, fonts=[],
                  required_min_pt=min_pt, target_width_mm=width_mm)

    def fail(code, detail):
        entry = {"code": code, "detail": detail}
        if entry not in errors:
            errors.append(entry)

    try:
        data = path.read_bytes()
        report["sha256"] = hashlib.sha256(data).hexdigest()
        with fitz.open(stream=data, filetype="pdf") as doc:
            if not doc.is_pdf or doc.needs_pass or doc.is_repaired:
                fail("invalid-pdf", "Not a readable, intact PDF")
                return report
            report["pages"] = len(doc)
            if len(doc) != 1:
                fail("page-count", f"Expected one page, found {len(doc)}")
                return report
            page = doc[0]
            width = page.rect.width * 25.4 / 72
            report.update(width_mm=round(width, 4), height_mm=round(page.rect.height * 25.4 / 72, 4))
            if width_mm is not None and abs(width - width_mm) > 0.05:
                fail("width", f"{width:.3f} mm vs {width_mm:g} mm (tolerance 0.05 mm)")
            if page.first_annot or page.first_widget:
                fail("annotation", "Remove interactive or overlaid annotation appearances")
            # Inspect object resources even where a clip or opacity masks an image.
            images = [i for i in range(1, doc.xref_length())
                      if doc.xref_get_key(i, "Subtype")[1] == "/Image"]
            # Display list also finds BI ... EI inline images, including in forms.
            bboxlog = page.get_bboxlog()
            paints = sum("image" in row[0] for row in bboxlog)
            decoded = len(page.get_image_info())
            report.update(image_xrefs=images, image_paints=paints, decoded_images=decoded)
            sibling = path.with_name("plan.json")
            plan = json.loads(sibling.read_text(encoding="utf8")) if sibling.is_file() else {}
            if not isinstance(plan, dict) or plan.get("id") != path.stem:
                plan = {}
            root=path.parent
            if context is not None:
                root,plan=context
            if plan.get("illustrations") or plan.get("result_images"):
                import illustrations
                try:
                    report["illustrations"] = illustrations.inspect(page, root, plan, images, paints)
                except ValueError as exc:
                    fail("illustration", str(exc))
            elif images or paints or decoded:
                fail("raster", f"{len(images)} resources, {paints} paints, {decoded} images")
            if plan and (plan.get('illustrations') or plan.get('subfigures')):
                import medium
                try:
                    medium.check_vectors(page, plan, report.get('illustrations', []))
                except ValueError as exc:
                    fail('medium', str(exc))
            checked = set()
            for entry in page.get_fonts(full=True):
                if entry[0] not in checked:
                    report["fonts"].append(check_font(doc, entry, fail))
                    checked.add(entry[0])
            if not checked:
                fail("no-font-resource", "No verifiable font")
            bounds = page.rect * page.derotation_matrix
            tolerance = 0.2  # pt, for advance box rounding
            safe = bounds + (-tolerance, -tolerance, tolerance, tolerance)
            sizes, count = [], 0
            for span in page.get_texttrace():
                if span["type"] == 3 or span["opacity"] <= 0:
                    fail("invisible-text", "Hidden text is not accepted")
                    continue
                # MuPDF can shorten very long names, notably PS-BoldItalicMT.
                # The untruncated PDF resource and internal TTF names are checked above.
                name = span["font"]
                if not (is_times(name) or name == "TimesNewRomanPS-BoldItal"):
                    fail("render-font", name)
                for code, gid, origin, bbox in span["chars"]:
                    if code < 0 or code > 0x10FFFF or code == 0xFFFD or code < 32 or gid == 0:
                        fail("missing-glyph", f"Unicode {code}, glyph {gid}, {name}")
                        continue
                    if chr(code).isspace():
                        continue
                    if not safe.contains(fitz.Rect(bbox)):
                        fail("text-outside", f"U+{code:04X} box {tuple(round(v, 2) for v in bbox)} pt")
                    count += 1
                    sizes.append(span["size"])
            live = page.get_text("text").strip()
            if not count or not live:
                fail("no-live-text", "No readable, extractable label")
            if "\ufffd" in live or "\x00" in live:
                fail("unmapped-text", "Replacement character in extracted text")
            report.update(glyphs=count, min_pt=round(min(sizes), 4) if sizes else None)
            if sizes and min(sizes) < min_pt - 0.001:
                fail("small-type", f"Minimum {min(sizes):.4f} pt vs {min_pt:g} pt")
            # MuPDF text ink boxes include an extra one-point boundary.
            for op, box, *_ in bboxlog:
                if op in {"fill-text", "stroke-text"}:
                    ink = fitz.Rect(box) + (1, 1, -1, -1)
                    if not ink.is_empty and not safe.contains(ink):
                        fail("ink-outside", f"Text ink near {tuple(round(v, 2) for v in ink)} pt")
            scale = min(2, 2200 / max(page.rect.width, page.rect.height))
            pix = page.get_pixmap(matrix=fitz.Matrix(scale, scale), colorspace=fitz.csGRAY, alpha=False)
            if max(pix.samples) - min(pix.samples) < 3:
                fail("blank", "No visible contrast on white")
            report["wording"]=wording(live.splitlines(),fail)
            # The figure job owns its plan. Standalone files remain generic.
            report['identifier_candidates']=identifiers(live,{},fail)
            if plan:
                report['identifier_candidates']=identifiers(live,plan,fail)
                import explanation_check
                if explanation_check.applies(plan):
                    report["explanation"]=explanation_check.inspect(page,plan,fail)
            report["passed"] = not errors
    except Exception as err:
        fail("unreadable", f"{type(err).__name__}: {err}")
    return report


def main():
    parser = argparse.ArgumentParser(description=__doc__, epilog=LIMITS)
    parser.add_argument("files", nargs="+", type=Path)
    parser.add_argument("--width-mm", type=float, help="Expected physical width, ±0.05 mm")
    parser.add_argument("--min-pt", type=float, default=7.0)
    parser.add_argument("--json", type=Path, help="Write machine-readable results")
    args = parser.parse_args()
    if any(not math.isfinite(x) or x <= 0 for x in (args.min_pt, args.width_mm) if x is not None):
        parser.error("Sizes must be positive and finite")
    if args.json and args.json.resolve() in {f.resolve() for f in args.files}:
        parser.error("Do not overwrite a source PDF")
    reports = [audit(f, args.width_mm, args.min_pt) for f in args.files]
    passed = all(r["passed"] for r in reports)
    for r in reports:
        print("PASS" if r["passed"] else "FAIL", r["file"],
              "width(mm):", r.get("width_mm"), "min(pt):", r.get("min_pt"))
        for label in r.get("wording",{}).get("review_lines",[])[:8]:
            print("  Review label length or prose",label)
        for issue in r["errors"][:10]:
            print(" ", issue["code"], issue["detail"])
    print(LIMITS)
    if args.json:
        args.json.write_text(json.dumps(dict(passed=passed, files=reports, limits=LIMITS),
                                        indent=2, ensure_ascii=False) + "\n", encoding="utf-8")
    return int(not passed)


if __name__ == "__main__":
    sys.exit(main())
