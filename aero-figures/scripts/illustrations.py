"""Verify distinct illustration and project-result placements against their sources."""
from pathlib import Path
import hashlib
import math
import json
import re

import fitz


def check(condition, reason):
    if not condition:
        raise ValueError(reason)


def placements(root, plan, *, media=None):
    import medium
    if media is None:media=medium.roles(plan)
    root = Path(root).resolve()
    views = {s['key']:s for s in plan.get('subfigures', []) if s.get('use')}
    items = plan.get('illustrations', [])
    check(isinstance(items, list), 'illustrations must be a list of placements')
    for item in items:
        check(isinstance(item, dict), 'Each illustration needs a placement record')
        check(item.get('tool') in medium.TOOLS, 'Only journal or ImageGen can supply an illustration')
        journal = isinstance(item, dict) and item.get('tool') == 'journal'
        record = 'source' if journal else 'prompt'
        for field in ('view', 'file', 'tool', record, 'verify'):
            check(isinstance(item.get(field), str) and item[field].strip(),
                  'Missing illustration '+field)
        key = item['view']
        view = views.get(key)
        check(view and view.get('crop'), 'Unknown illustration view '+key)
        check(view['kind'] not in {'field','mesh','plot','statistics','response_surface','curve','polar','trajectory'},
              'An illustration needs a schematic view separate from quantitative evidence: '+key)
        for field in ('file', record):
            name = item[field]
            path = (root/name).resolve()
            check(name in plan['inputs'] and path.is_relative_to(root/'inputs')
                  and path.is_file() and path.stat().st_size, 'Missing staged '+field+' for '+key)
        note = (root/item[record]).read_text(encoding='utf8').strip()
        check(note, 'Empty illustration provenance')
        path = root/item['file']
        pdf = path.suffix.lower() == '.pdf'
        check(not pdf or (journal and not plan.get('pptx')),
              'Native PDFs require a journal source and a PDF-only job. Stage PNG for PPTX.')
        if journal:
            m = json.loads(note)
            check(isinstance(m, dict) and all(m.get(key) for key in
                  ('title','authors','doi','url','page','fig','credit','license','license_url','changes')),
                  'Missing journal credit, rights, version or transformations')
            check(m.get('category')=='schematic' and m.get('tone')=='dark',
                  'Use an eligible original schematic, never a reference panel or a light insert')
            check(m.get('pdf_sha256' if pdf else 'sha256') == hashlib.sha256(path.read_bytes()).hexdigest(),
                  'Original journal component differs from credited extract')
            if pdf or m.get('library_id') or m.get('asset'):
                import components
                row = components.catalog().get(m.get('asset'))
                # Older approved PNG sidecars predate library_id. Retain their
                # exact credit too, while allowing separately sourced PNGs.
                if row or pdf or m.get('library_id'):
                    check(row and m == (components.pdf_record(row) if pdf else components.validate(row)),
                          'Unknown or changed component provenance')
        with path.open('rb') as f:
            if pdf:
                check(f.read(5) == b'%PDF-', 'Invalid journal PDF')
            else:
                check(f.read(8) == b'\x89PNG\r\n\x1a\n', 'Use the approved lossless PNG asset')
        yield item, path, view['crop']

    results = plan.get('result_images', [])
    check(isinstance(results, list), 'result_images must be a list')
    if not results:
        return
    check(plan.get('family') != 'roadmap' and plan.get('style',{}).get('primary') != 'roadmap',
          'Keep observed results out of design roadmaps')
    excluded = {r['file'] for r in plan.get('references', [])}
    excluded.update(a[k] for a in items for k in ('file','prompt','source') if k in a)
    excluded_files = [(root/f) for f in excluded if f and (root/f).is_file()]
    def check_source(p):
        check(not any(p.samefile(f) for f in excluded_files), 'An illustration or style reference cannot supply evidence')
    for item in results:
        check(isinstance(item, dict) and all(medium.valid_text(item.get(k))
              for k in ('view','file','locator','role')), 'Missing result view, file, locator or role')
        key, name = item['view'], item['file']
        view = views.get(key)
        check(view and view.get('crop') and media.get(key)=='evidence',
              'Bind result images to a direct or derived project evidence view')
        path = (root/name).resolve()
        check(name in plan['inputs'] and name in view['sources'] and name not in excluded
              and path.is_relative_to(root/'inputs') and path.is_file()
              and path.suffix.lower()=='.png', 'Expected the staged project PNG for '+key)
        check_source(path)
        with path.open('rb') as stream:
            check(stream.read(8)==bytes.fromhex('89504e470d0a1a0a'), 'Use a lossless project PNG')
        import result_crop
        if result_crop.framework(plan) or 'crop_record' in item or 'extent' in item:
            record = result_crop.verify(root, item, plan['inputs'])
            if record:
                check_source(root/record['source'])
        yield dict(item, tool='project-result'), path, view['crop']


def signature(doc, xref, mask):
    def part(index):
        pix = fitz.Pixmap(doc, index)
        return pix.width, pix.height, pix.n, hashlib.sha256(pix.samples).digest()
    return part(xref), part(mask) if mask else None


def original(path):
    # Decode the PNG via the same native insertion path, including its alpha plane.
    with fitz.open() as tmp:
        pg = tmp.new_page()
        index = pg.insert_image(pg.rect, filename=str(path))
        return signature(tmp, index, pg.get_images()[0][1])


def _resources(doc, owner):
    """Hash the resource graph, ignoring object numbers and stream compression."""
    refs = re.compile(r'(?<![\w.])(\d+)\s+0\s+R\b')
    cache, active = {}, set()

    def expand(match):
        ref = int(match.group(1))
        if ref not in cache:
            check(ref not in active, 'Cyclic component resources')
            active.add(ref)
            data = doc.xref_object(ref, compressed=True)
            extra = b''
            if doc.xref_is_stream(ref):
                # Original operators and all nested drawing resources matter.
                data = re.sub(r'/Length\s+\d+|/Filter/FlateDecode\b', '', data)
                extra = doc.xref_stream(ref)
            cache[ref] = hashlib.sha256(refs.sub(expand, data).encode()+b'\0'+extra).hexdigest()
            active.remove(ref)
        return '@'+cache[ref]

    kind, graph = doc.xref_get_key(owner, 'Resources')
    if kind == 'xref':
        graph = doc.xref_object(int(graph.split()[0]), compressed=True)
    return refs.sub(expand, graph)


def _array(doc, ref, key, count):
    kind, raw = doc.xref_get_key(ref, key)
    check(kind == 'array', 'Missing PDF component '+key)
    values = tuple(map(float, raw.strip('[]').split()))
    check(len(values) == count and all(map(math.isfinite, values)), 'Invalid PDF component '+key)
    return values


def _same(a, b):
    return all(abs(x-y) < .005 for x, y in zip(a, b))


def _expected_vector(path):
    import components
    with components.native(path) as doc:
        page = doc[0]
        return (hashlib.sha256(page.read_contents()).digest(), _resources(doc, page.xref),
                page.mediabox, page.rect * ~page.transformation_matrix)


def _vectors(page, pending):
    """Verify the actual show_pdf_page wrappers, images are audited separately."""
    if not pending:
        return []
    doc = page.parent
    objects = page.get_xobjects()
    forms = [r for r in objects if r[2] == 0 and re.fullmatch(r'fzFrm\d+', r[1])]
    check(not page.rotation and len(forms) == len(pending), 'Unexpected number of native component forms')
    streams = [doc.xref_stream(ref) for ref in page.get_contents()]
    report = []
    for outer, name, _, _ in forms:
        token = b'/'+name.encode()+rb'\s+Do\b'
        check(sum(len(re.findall(token, stream)) for stream in streams) == 1
              and any(re.fullmatch(rb'\s*q\s*'+token+rb'\s*Q\s*', s) for s in streams),
              'Each native component needs one unmodified placement')
        children = [r[0] for r in objects if r[2] == outer and r[1] == 'fullpage']
        check(len(children) == 1 and doc.xref_stream(outer).strip() == b'/fullpage Do',
              'Changed journal wrapper')
        inner = children[0]
        check(_array(doc, inner, 'Matrix', 6) == (1, 0, 0, 1, 0, 0), 'Changed journal origin')
        matrix = fitz.Matrix(_array(doc, outer, 'Matrix', 6))
        a,b,c,d,_,_ = matrix
        check(a > 0 and d > 0 and not b and not c and math.isclose(a, d, rel_tol=.0001),
              'Keep the PDF orientation and original aspect ratio')
        media = _array(doc, inner, 'BBox', 4)
        crop = _array(doc, outer, 'BBox', 4)
        rect = fitz.Rect(crop) * matrix * page.transformation_matrix
        check(not rect.is_empty and (page.rect+(-.01,-.01,.01,.01)).contains(rect)
              and rect.get_area() < page.rect.get_area()*.9999,
              'Do not clip the PDF or flatten the whole figure')
        actual = hashlib.sha256(doc.xref_stream(inner)).digest(), _resources(doc, inner)
        matches = [(box.get_area(), n) for n, (_, expected, box) in enumerate(pending)
                   if actual == expected[:2] and _same(media, expected[2]) and _same(crop, expected[3])
                   and (box+(-.2,-.2,.2,.2)).contains(rect)]
        check(matches, 'Unmatched journal operators, resources, crop or view bounds')
        item, _, _ = pending.pop(min(matches)[1])
        report.append(dict(view=item['view'], file=item['file'], tool=item['tool'],
                           format='pdf', stream_sha256=actual[0].hex(), bbox_pt=list(rect)))
    return report


def inspect(page, root, plan, resources, paints):
    pending, vectors = [], []
    for item, path, (x,y,u,v) in placements(root, plan):
        box = fitz.Rect(x*page.rect.width, y*page.rect.height, u*page.rect.width, v*page.rect.height)
        if path.suffix.lower() == '.pdf':
            vectors.append((item, _expected_vector(path), box))
        else:
            pending.append((item, original(path), box))
    images = page.get_image_info(xrefs=True)
    check(len(pending)==len(images)==paints, 'Expected one native image placement per registered illustration or project result')
    masks = {r[0]:r[1] for r in page.get_images(full=True)}
    used, report = set(), []
    for img in images:
        ref = img['xref']
        check(ref and ref in masks, 'Inline or unknown image')
        used.update([ref, masks[ref]])
        actual = signature(page.parent, ref, masks[ref])
        rect = fitz.Rect(img['bbox'])
        a,b,c,d,_,_ = img['transform']
        check(abs(b)+abs(c)<.01 and a>0 and d>0 and
              math.isclose(a/d, img['width']/img['height'], rel_tol=.002),
              'Keep the original aspect ratio and orientation')
        check(not rect.is_empty and page.rect.contains(rect) and rect.get_area()<page.rect.get_area()*.9999,
              'Do not flatten the whole figure or clip an illustration')
        matches = [(box.get_area(), n) for n, (_, expected, box) in enumerate(pending)
                   if actual==expected and (box+(-.2,-.2,.2,.2)).contains(rect)]
        check(matches, 'Unmatched placement pixels, alpha or view bounds')
        item, _, _ = pending.pop(min(matches)[1])
        detail = {k:item[k] for k in ('role','locator')} if item['tool']=='project-result' else {}
        report.append(dict(view=item['view'], file=item['file'], tool=item['tool'], **detail,
                           ppi=round(img['width']*72/a,1), bbox_pt=list(rect)))
    check(set(resources)==used-{0}, 'Undeclared or unused image resource')
    return report + _vectors(page, vectors)
