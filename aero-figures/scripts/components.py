"""Inspect and stage credited journal originals. No network or new artwork."""
import argparse
from contextlib import contextmanager
import hashlib
import json
import math
from pathlib import Path
import re

import fitz

ASSETS = Path(__file__).resolve().parents[1] / 'assets'
# The visible marks are bitmaps or the original includes live Run identifiers.
PNG_ONLY = {'J-03B', 'J-07K', 'N-team-runs'}
_PDF_ERROR = getattr(getattr(fitz, 'mupdf', None), 'FzErrorBase', RuntimeError)


def digest(f):
    return hashlib.sha256(f.read_bytes()).hexdigest()


def catalog():
    rows = json.loads((ASSETS/'journal.json').read_text(encoding='utf8'))
    keyed = {row['key']: row for row in rows}
    ids = [r['library_id'] for r in rows if r.get('library_id')]
    if len(keyed) != len(rows) or len(ids) != len(set(ids)) or set(ids) & set(keyed):
        raise ValueError('Duplicate journal component key or library ID')
    return keyed


def validate(row):
    for kind in ('png', 'pdf', 'source'):
        f = (ASSETS/row[kind]).resolve()
        if not f.is_relative_to(ASSETS.resolve()) or digest(f) != row['digests'][kind]:
            raise ValueError('Component record or asset differs from admitted selection')
    m = json.loads((ASSETS/row['source']).read_text(encoding='utf8'))
    if (m.get('asset') != row['key'] or m.get('category') != 'schematic' or
            m.get('tone') != 'dark' or m.get('sha256') != row['digests']['png'] or
            m.get('pdf_sha256', row['digests']['pdf']) != row['digests']['pdf'] or
            m.get('library_id', row.get('library_id')) != row.get('library_id') or
            not all(m.get(k) for k in ('license', 'license_url', 'title', 'authors', 'url',
                                       'page', 'doi', 'fig', 'changes', 'credit')) or
            m['doi'] not in m['credit'] or m['license_url'] not in m['credit']):
        raise ValueError('Not a cleared, credited dark schematic')
    return m


def pdf_record(row):
    """Preserve old PNG sidecars verbatim. Bind PDF use to the same catalogue row."""
    m = validate(row)
    if not row.get('library_id') or row['library_id'] in PNG_ONLY:
        raise ValueError('Use the credited PNG for this component')
    return dict(m, pdf_sha256=row['digests']['pdf'], library_id=row['library_id'])


def _appearance(page):
    # Compare a transparent rendering at two sizes, so loss of white or alpha
    # cannot be hidden by the paper colour. No previews are written.
    result = []
    for n in (600, 1800):
        s = n / max(page.rect.width, page.rect.height)
        pix = page.get_pixmap(matrix=fitz.Matrix(s, s), alpha=True)
        result.append((pix.width, pix.height, hashlib.sha256(pix.samples).digest()))
    return result


def _drop_unused_fonts(doc, page):
    # A few isolated vector excerpts still contain empty text objects. Only
    # remove font selections if there is no text paint anywhere in the page.
    for owner in {r[6] for r in page.get_fonts(full=True)}:
        for ref in ([owner] if owner else page.get_contents()):
            stream = doc.xref_stream(ref)
            clean = re.sub(rb'/[^\s/]+\s+[-.0-9]+\s+Tf\b', b' ', stream)
            if stream != clean:
                doc.update_stream(ref, clean)
        doc.xref_set_key(owner or page.xref, 'Resources/Font', 'null')


@contextmanager
def native(path):
    """Use only an in-memory copy. Never graft a hidden journal page into a job."""
    with fitz.open(stream=Path(path).read_bytes(), filetype='pdf') as doc:
        if len(doc) != 1 or doc.needs_pass or doc.is_repaired:
            raise ValueError('Use an intact, single-page excerpt')
        page = doc[0]
        if page.rotation or page.first_annot or page.first_widget:
            raise ValueError('Do not insert a rotated or interactive PDF')
        before = _appearance(page)
        if page.get_texttrace() or page.get_images(full=True):
            # Some originals only use a clipping mask. Remove off-page objects
            # before transfer. Reject any change to marks within the excerpt.
            if page.rect * page.transformation_matrix != page.rect * ~page.transformation_matrix:
                raise ValueError('Incompatible source crop origin')
            page.clip_to_rect(page.rect)
            page.clean_contents()
        if page.get_fonts(full=True) and not page.get_texttrace():
            _drop_unused_fonts(doc, page)
        if (page.get_fonts(full=True) or page.get_texttrace() or page.get_images(full=True)
                or page.get_image_info() or not page.get_drawings() or before != _appearance(page)):
            raise ValueError('Cannot isolate unchanged, text-free paths. Stage the credited PNG.')
        yield doc


def stage(job, keys, format='png'):
    """The legacy API is PNG. Auto requests native paths with a disclosed fallback."""
    if format not in ('png', 'pdf', 'auto'):
        raise ValueError('Use png, pdf or auto')
    directory = Path(job).resolve()/'inputs'
    if directory.is_symlink():
        raise ValueError('Stage regular files in a native job directory')
    rows = catalog()
    aliases = {row['library_id']: k for k, row in rows.items() if row.get('library_id')}
    todo = {}
    report = dict(inputs=[], illustrations=[], credit=[])
    for key in dict.fromkeys(aliases.get(k, k) for k in keys):
        if key not in rows:
            raise ValueError('No admitted schematic named '+key)
        row = rows[key]
        m = validate(row)
        mode = 'png'
        if format != 'png':
            try:
                meta = pdf_record(row)
                with native(ASSETS/row['pdf']):
                    pass
                mode = 'pdf'
            except (ValueError, RuntimeError, AttributeError, _PDF_ERROR) as exc:
                if format == 'pdf':
                    raise ValueError(f'{key}: {exc}') from exc
                report.setdefault('fallback', {})[key] = str(exc)
        image = key+'.'+mode
        source = key+('-pdf-source.json' if mode == 'pdf' else '-source.json')
        data = ((json.dumps(meta, ensure_ascii=False, indent=2)+'\n').encode('utf8')
                if mode == 'pdf' else (ASSETS/row['source']).read_bytes())
        for name, payload in [(image, (ASSETS/row[mode]).read_bytes()), (source, data)]:
            dst = directory/name
            if dst.is_symlink() or (dst.exists() and dst.read_bytes() != payload):
                raise ValueError('Refusing to overwrite '+str(dst))
            todo[dst] = payload
            report['inputs'].append('inputs/'+name)
        report['illustrations'].append(dict(file='inputs/'+image, source='inputs/'+source, tool='journal',
            view='REPLACE_WITH_SELECTED_VIEW_KEY', verify=row['role']))
        report['credit'].append(m['credit'])
    directory.mkdir(parents=True, exist_ok=True)
    for dst, payload in todo.items():
        if not dst.exists():
            with dst.open('xb') as f:
                f.write(payload)
    return report


def fitted(page, box_mm, width, height):
    """Return the exact centred bounds in top-left millimetres."""
    r = fitz.Rect(box_mm)
    if (not all(map(math.isfinite, r)) or r.is_empty or r.is_infinite
            or not page.rect.contains(r*(72/25.4))):
        raise ValueError('Choose a positive in-page box')
    z = min(r.width/width, r.height/height)
    x = r.x0+(r.width-width*z)/2
    y = r.y0+(r.height-height*z)/2
    return fitz.Rect(x, y, x+width*z, y+height*z)


def place(page, path, box_mm, overlay=True):
    """Insert the full registered asset. Copy this module into inputs for offline use."""
    path = Path(path)
    pdf = path.suffix.lower() == '.pdf'
    source = path.with_name(path.stem+('-pdf-source.json' if pdf else '-source.json'))
    m = json.loads(source.read_text(encoding='utf8'))
    if (digest(path) != m.get('pdf_sha256' if pdf else 'sha256')
            or m.get('category') != 'schematic' or m.get('tone') != 'dark'):
        raise ValueError('Staged journal excerpt mismatch')
    q = 72/25.4
    if pdf:
        with native(path) as doc:
            rect = doc[0].rect
            fit = fitted(page, box_mm, rect.width, rect.height)
            page.show_pdf_page(fit*q, doc, 0, keep_proportion=True, overlay=overlay)
    else:
        im = fitz.Pixmap(path)
        fit = fitted(page, box_mm, im.width, im.height)
        page.insert_image(fit*q, filename=str(path), overlay=overlay)
    return tuple(fit)


if __name__ == '__main__':
    ap = argparse.ArgumentParser(description=__doc__)
    sub = ap.add_subparsers(dest='cmd', required=True)
    listing = sub.add_parser('list')
    listing.add_argument('--legacy', action='store_true', help='Include two compatibility-only keys')
    s = sub.add_parser('stage')
    s.add_argument('job', type=Path)
    s.add_argument('keys', nargs='+')
    s.add_argument('--format', choices=['png','pdf','auto'], default='png')
    a = ap.parse_args()
    if a.cmd == 'list':
        for name, row in catalog().items():
            if not row.get('library_id') and not a.legacy:
                continue
            item = validate(row)
            print(name, row['print_width'], row['role'], item['doi'],
                  row.get('library_id', 'legacy only'), sep=' | ')
    else:
        print(json.dumps(stage(a.job, a.keys, a.format), indent=2, ensure_ascii=False))
