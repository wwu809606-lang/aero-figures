"""Pair each bound project view with its staged journal preview for local review."""
import hashlib
from itertools import combinations
import json
import math
from pathlib import Path
import re

import fitz


def check_crops(plan):
    """Require distinct views unless shared_crops names their keys and reason.

    The test uses 98% intersection over union, so a smaller nested inset is fine.
    One view can have multiple style bindings without a shared_crops entry.
    """
    crops = {}
    for panel in plan.get('subfigures', []):
        if not panel['use']:
            continue
        key = panel['key']
        crop = panel.get('crop')
        if key == 'page' or key in crops:
            raise ValueError('Duplicate view or reserved page key: ' + key)
        if (not isinstance(crop, (tuple, list)) or len(crop) != 4
                or not all(type(t) in (float, int) and math.isfinite(t) for t in crop)
                or not (0 <= crop[0] < crop[2] <= 1 and 0 <= crop[1] < crop[3] <= 1)):
            raise ValueError('Invalid project crop: ' + key)
        crops[key] = crop

    shared = plan.get('shared_crops', [])
    if not isinstance(shared, list):
        raise ValueError('Use a list for shared_crops')
    allowed = set()
    for group in shared:
        keys = group.get('views') if isinstance(group, dict) else None
        if (not isinstance(keys, list) or len(keys) < 2
                or not all(isinstance(k, str) and k in crops for k in keys)
                or len(set(keys)) != len(keys)
                or not isinstance(group.get('reason'), str) or not group['reason'].strip()):
            raise ValueError('Each shared_crops entry needs distinct selected views and a reason')
        allowed.update(frozenset(pair) for pair in combinations(keys, 2))
    for a, b in combinations(crops, 2):
        x, y, u, v = crops[a]
        left, top, right, bottom = crops[b]
        intersect = max(0, min(u, right) - max(x, left)) * max(0, min(v, bottom) - max(y, top))
        union = (u - x) * (v - y) + (right - left) * (bottom - top) - intersect
        if intersect >= .98 * union and frozenset((a, b)) not in allowed:
            raise ValueError(f'Nearly identical crops for {a} and {b}. Select distinct regions '
                             'or document these views and the scientific reason in shared_crops')
    return {'page': (0, 0, 1, 1), **crops}


def _bindings(job, plan):
    crops = check_crops(plan)
    proof = job / 'proof'
    records = proof / 'styles.json'
    if proof.is_symlink() or records.is_symlink():
        raise ValueError('Use a local proof directory and styles.json')
    if not records.exists():
        return
    if not records.is_file():
        raise ValueError('Expected a regular styles.json file')
    data = json.loads(records.read_text(encoding='utf8'))
    if not isinstance(data, dict) or not isinstance(data.get('bindings'), list):
        raise ValueError('Expected a list of style bindings')
    if not all(isinstance(r, dict) for r in data['bindings']):
        raise ValueError('Invalid style binding')
    for row in data['bindings']:
        if row.get('preview') in (None, ''):
            continue
        for field in ('view', 'id', 'original', 'cite', 'check'):
            if not isinstance(row.get(field), str) or not row[field].strip():
                raise ValueError('Missing style binding field: ' + field)
        original = row['original']
        if (not re.fullmatch(r'[A-Za-z0-9_-]+', original)
                or row['preview'] != f'proof/style-sources/{original}.png'):
            raise ValueError('Use the staged PNG for ' + original)
        path = job / row['preview']
        if path.parent.is_symlink() or path.is_symlink() or not path.is_file():
            raise ValueError('Missing or linked preview: ' + str(path))
        if row['view'] not in crops:
            raise ValueError('Unknown or omitted project view: ' + row['view'])
        yield row, path, crops[row['view']]


def _lines(text, width, size):
    """Wrap labels including long DOIs and Chinese catalogue version notes."""
    line = ''
    for word in text.split():
        trial = (line + ' ' + word).strip()
        font = 'helv' if trial.isascii() else 'china-s'
        if fitz.get_text_length(trial, fontname=font, fontsize=size) <= width:
            line = trial
            continue
        if line:
            yield line
        line = ''
        for char in word:
            font = 'helv' if (line + char).isascii() else 'china-s'
            if fitz.get_text_length(line + char, fontname=font, fontsize=size) > width:
                yield line
                line = ''
            line += char
    if line:
        yield line


def _preview(row, path):
    png = path.read_bytes()
    if 'sha256' in row and hashlib.sha256(png).hexdigest() != row['sha256']:
        raise ValueError('Changed style preview: ' + str(path))
    try:
        info = fitz.image_profile(png)
    except (AttributeError, TypeError):
        # Some macOS bindings cannot pass a Python bytes object to image_profile.
        # Read the lossless original, without rendering or saving another image.
        if not png.startswith(b'\x89PNG\r\n\x1a\n'):
            raise ValueError('Invalid PNG preview: ' + str(path))
        source=fitz.Pixmap(png)
        info=dict(ext='png',width=source.width,height=source.height)
    if not info or info['ext'] != 'png' or min(info['width'], info['height']) <= 0:
        raise ValueError('Invalid PNG preview: ' + str(path))
    return png, info


def _sheet(doc, master, rect, row, path, crop):
    x, y, u, v = crop
    clip = fitz.Rect(x * rect.width, y * rect.height, u * rect.width, v * rect.height)
    if clip.is_empty or clip.is_infinite:
        raise ValueError('Invalid view rectangle: ' + row['view'])
    png, info = _preview(row, path)

    # Enlarge small views for inspection. panel-proof.pdf preserves print size.
    width = max(252, rect.width)
    heights = (width * clip.height / clip.width, width * info['height'] / info['width'])
    titles = (f"Project / {row['view']} / {width / clip.width:.2f}x print size",
              f"Original preview / {row['original']} / {row['id']}")
    # J-07J has a subscript t unsupported by the built-in CJK font.
    # Use plain-text subscript notation in the external credit only.
    notes = [[row['check']], [row['cite'].replace('Xₜ', 'X_t')]]
    if row.get('keep'):
        notes[0].append('Transfer / ' + row['keep'][0])
    if row.get('scope'):
        notes[1].append(row['scope'])
    heads = [list(_lines(t, width, 12)) for t in titles]
    feet = [[line for t in column for line in _lines(t, width, 10)] for column in notes]
    pad = 18
    top = pad + 16 * max(map(len, heads)) + 6
    bottom = top + max(heights) + 18
    page = doc.new_page(width=2 * width + 3 * pad,
                        height=bottom + 14 * max(map(len, feet)) + pad)
    for i, height in enumerate(heights):
        left = pad + i * (width + pad)
        box = fitz.Rect(left, top, left + width, top + height)
        if i == 0:
            page.show_pdf_page(box, master, 0, clip=clip, keep_proportion=True)
        else:
            page.insert_image(box, stream=png, keep_proportion=True)
        for lines, start, step, size in ((heads[i], pad + 9, 16, 12), (feet[i], bottom, 14, 10)):
            for k, line in enumerate(lines):
                page.insert_text((left, start + k * step), line, fontsize=size, color=(0, 0, 0),
                                 fontname='helv' if line.isascii() else 'china-s')


def _paths(job, pdf):
    pdf = Path(pdf)
    if pdf.parent == Path('.'):
        pdf = job / pdf
    out = job / 'proof/style-comparison.pdf'
    if pdf.is_symlink() or pdf.resolve().parent != job or pdf.suffix.lower() != '.pdf':
        raise ValueError('Use the PDF master in the figure job')
    if out.is_symlink() or (out.exists() and out.stat().st_nlink != 1):
        raise ValueError('Refusing a linked proof')
    return pdf, out


def _source(master):
    if len(master) != 1 or not master.is_pdf:
        raise ValueError('Expected a single-page PDF master')
    source = master[0]
    if source.rotation:
        source.remove_rotation()  # Normalize displayed coordinates in memory only.
    return source


def _identity(pdf, entries):
    # A Form XObject imports resources and page content, not the whole source file.
    # Retain the exact master and ordered reference identities in the comparison.
    pairs = [[r, c, r.get('sha256') or hashlib.sha256(p.read_bytes()).hexdigest()]
             for r, p, c in entries]
    record = json.dumps(pairs, sort_keys=True, separators=(',', ':')).encode()
    return {'subject': 'Master SHA-256 ' + hashlib.sha256(pdf.read_bytes()).hexdigest(),
            'keywords': 'Pairs SHA-256 ' + hashlib.sha256(record).hexdigest()}


def _toc(entries):
    return [[1, f"{row['view']} / {row['id']} / {row['original']}", n]
            for n, (row, _, _) in enumerate(entries, 1)]


def build(job, plan, pdf):
    """Write one equal-width sheet per sourced binding. Return None for no previews."""
    job = Path(job).resolve()
    entries = list(_bindings(job, plan))
    if not entries:
        return None
    pdf, out = _paths(job, pdf)
    with fitz.open(pdf) as master, fitz.open() as doc:
        source = _source(master)
        for row, path, crop in entries:
            _sheet(doc, master, source.rect, row, path, crop)
        doc.set_metadata(_identity(pdf, entries))
        doc.set_toc(_toc(entries))
        doc.save(out, deflate=True, garbage=4, no_new_id=True)
    return out


def _numbers(doc, xref, key, count):
    kind, raw = doc.xref_get_key(xref, key)
    if key == 'Matrix' and kind == 'null':
        return (1, 0, 0, 1, 0, 0)
    nums = tuple(map(float, re.findall(r'[+-]?(?:\d+\.?\d*|\.\d+)(?:[Ee][+-]?\d+)?', raw)))
    if kind != 'array' or len(nums) != count or not all(map(math.isfinite, nums)):
        raise ValueError('Invalid PDF form ' + key)
    return nums


def _near(actual, expected, tol=.04):
    # PDF numbers and transformed bounds are rounded to single precision.
    return len(actual) == len(expected) and all(
        math.isclose(a, b, rel_tol=2e-5, abs_tol=tol) for a, b in zip(actual, expected))


def _check_pair(doc, sheet, source, stream, row, path, crop):
    """Inspect the actual linked form and placed image, without rasterizing a PDF."""
    forms = sheet.get_xobjects()
    direct = [f for f in forms if f[2] == 0]
    if len(direct) != 1 or sheet.rotation:
        raise ValueError('Expected one project form on an upright sheet')
    xref, name, _, _ = direct[0]
    children = [f for f in forms if f[2] == xref]
    if (len(children) != 1 or doc.xref_stream(children[0][0]).strip() != stream
            or not re.search(rb'/' + re.escape(children[0][1].encode()) + rb'\s+Do\b', doc.xref_stream(xref))
            or not re.search(rb'/' + re.escape(name.encode()) + rb'\s+Do\b', sheet.read_contents())):
        raise ValueError('Wrong or unused master page content')

    # The wrapper BBox is in the unscaled PDF user space of the master. Its
    # transformed bbox alone would miss another crop with the same dimensions.
    bounds = _numbers(doc, xref, 'BBox', 4)
    matrix = fitz.Matrix(*_numbers(doc, xref, 'Matrix', 6))
    w, h = source.rect.width, source.rect.height
    x, y, u, v = crop
    expected = fitz.Rect(x*w, y*h, u*w, v*h)
    actual = fitz.Rect(bounds) * source.transformation_matrix
    if not _near(actual, expected, .005):
        raise ValueError('Project crop differs from the selected region')
    left = fitz.Rect(bounds) * matrix * sheet.transformation_matrix
    width = max(252, w)
    if (matrix.a <= 0 or not _near((matrix.b, matrix.c, matrix.d), (0, 0, matrix.a), 1e-5)
            or not sheet.rect.contains(left)
            or not _near((left.x0, left.width, left.height),
                         (18, width, width * expected.height / expected.width))):
        raise ValueError('Wrong project position, scale or aspect')

    png, info = _preview(row, path)
    size = info['width'], info['height']
    # Ignore all nested images in the project form, including images outside
    # its clip. PDF embedding may recompress a PNG, so compare decoded pixels.
    direct = [item for item in sheet.get_images(full=True) if item[-1] == 0]
    digest = fitz.Pixmap(png).digest
    if (len(direct) != 1 or tuple(direct[0][2:4]) != size
            or fitz.Pixmap(doc, direct[0][0]).digest != digest):
        raise ValueError('Wrong original preview, dimensions or pixels')
    height = width * size[1] / size[0]
    right = fitz.Rect(left.x1 + 18, left.y0, left.x1 + 18 + width, left.y0 + height)
    placement = (width, 0, 0, height, right.x0, right.y0)
    placed = next((i for i in sheet.get_image_info(hashes=True)
                   if i['digest'] == digest and _near(i['bbox'], right)
                   and _near(i['transform'], placement)), None)
    if not placed or not sheet.rect.contains(right):
        raise ValueError('Missing original or wrong position, width, orientation or aspect')
    return dict(view=row['view'], id=row['id'], original=row['original'], crop=list(crop),
                preview_sha256=hashlib.sha256(png).hexdigest(), pixels=list(size),
                width_pt=left.width, project_bounds_pt=list(left), original_bounds_pt=list(placed['bbox']))


def verify(job, plan, pdf):
    """Reopen a comparison after saving. Report structural checks, not visual approval."""
    job = Path(job).resolve()
    entries = list(_bindings(job, plan))
    if not entries:
        return {'pairs': []}
    pdf, out = _paths(job, pdf)
    if not out.is_file():
        raise ValueError('Missing proof/style-comparison.pdf')
    identity = _identity(pdf, entries)
    pairs = []
    with fitz.open(pdf) as master, fitz.open(out) as doc:
        source = _source(master)
        if not doc.is_pdf or len(doc) != len(entries):
            raise ValueError('Wrong number of style comparison sheets')
        if any(doc.metadata.get(k) != v for k, v in identity.items()) or doc.get_toc() != _toc(entries):
            raise ValueError('Changed master, crop, style source or sheet order')
        stream = source.read_contents().strip()
        for index, entry in enumerate(entries):
            try:
                pair = _check_pair(doc, doc[index], source, stream, *entry)
            except ValueError as exc:
                raise ValueError(f'Style comparison sheet {index+1}: {exc}') from exc
            pairs.append(dict(sheet=index+1, **pair))
    return dict(master_sha256=identity['subject'].split()[-1],
                comparison_sha256=hashlib.sha256(out.read_bytes()).hexdigest(), pairs=pairs,
                manual='Check visible marks, overlays, lettering and scientific relevance at print size.')
