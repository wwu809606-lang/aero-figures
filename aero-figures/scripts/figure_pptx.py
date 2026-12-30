"""Check a titleless, editable figure deck against a per-slide JSON manifest.

Use check(path, manifest) or run figure_pptx.py file.pptx manifest.json.
Each slide requires no_title=true, images (original PNG SHA-256s), labels
(one exact string per text-bearing shape, LF for paragraph and line breaks),
native (minimum text-free geometries) and charts (minimum native charts).
Groups are transparent. Chart-internal text is not a slide label. Pillow
verifies the embedded PNGs before hashing their original bytes. This is
a structural check, not a visual review or a test of the labels' meaning.
"""
import argparse
from collections import Counter
from hashlib import sha256
from io import BytesIO
import json
from math import isfinite
from pathlib import Path
import posixpath
import re
import sys
from urllib.parse import unquote, urlsplit
from xml.etree import ElementTree as ET
from zipfile import ZipFile


NS = {
    'p': 'http://schemas.openxmlformats.org/presentationml/2006/main',
    'a': 'http://schemas.openxmlformats.org/drawingml/2006/main',
    'c': 'http://schemas.openxmlformats.org/drawingml/2006/chart',
    'r': 'http://schemas.openxmlformats.org/officeDocument/2006/relationships',
    'rel': 'http://schemas.openxmlformats.org/package/2006/relationships',
    'ct': 'http://schemas.openxmlformats.org/package/2006/content-types',
}
P, A, C, R = ('{' + NS[key] + '}' for key in 'pacr')
MIME = 'application/vnd.openxmlformats-officedocument.'
DECK = MIME + 'presentationml.presentation.main+xml'
SLIDE = MIME + 'presentationml.slide+xml'
CHART = MIME + 'drawingml.chart+xml'
TITLE = re.compile(r'(?<![a-z])(?:slide|figure|ctr|sub|main|page|chart)?title'
                   r'(?:box|text|shape|label)?(?![a-z])|标题|標題', re.I)
# DrawingML ST_ShapeType. An arbitrary prst string is not a drawing.
PRESETS = frozenset("""
accentBorderCallout1 accentBorderCallout2 accentBorderCallout3 accentCallout1
accentCallout2 accentCallout3 actionButtonBackPrevious actionButtonBeginning
actionButtonBlank actionButtonDocument actionButtonEnd actionButtonForwardNext
actionButtonHelp actionButtonHome actionButtonInformation actionButtonMovie
actionButtonReturn actionButtonSound arc bentArrow bentConnector2 bentConnector3
bentConnector4 bentConnector5 bentUpArrow bevel blockArc borderCallout1
borderCallout2 borderCallout3 bracePair bracketPair callout1 callout2 callout3
can chartPlus chartStar chartX chevron chord circularArrow cloud cloudCallout
corner cornerTabs cube curvedConnector2 curvedConnector3 curvedConnector4
curvedConnector5 curvedDownArrow curvedLeftArrow curvedRightArrow curvedUpArrow
decagon diagStripe diamond dodecagon donut doubleWave downArrow downArrowCallout
ellipse ellipseRibbon ellipseRibbon2 flowChartAlternateProcess flowChartCollate
flowChartConnector flowChartDecision flowChartDelay flowChartDisplay
flowChartDocument flowChartExtract flowChartInputOutput flowChartInternalStorage
flowChartMagneticDisk flowChartMagneticDrum flowChartMagneticTape
flowChartManualInput flowChartManualOperation flowChartMerge flowChartMultidocument
flowChartOfflineStorage flowChartOffpageConnector flowChartOnlineStorage
flowChartOr flowChartPredefinedProcess flowChartPreparation flowChartProcess
flowChartPunchedCard flowChartPunchedTape flowChartSort flowChartSummingJunction
flowChartTerminator foldedCorner frame funnel gear6 gear9 halfFrame heart heptagon
hexagon homePlate horizontalScroll irregularSeal1 irregularSeal2 leftArrow
leftArrowCallout leftBrace leftBracket leftCircularArrow leftRightArrow
leftRightArrowCallout leftRightCircularArrow leftRightRibbon leftRightUpArrow
leftUpArrow lightningBolt line lineInv mathDivide mathEqual mathMinus
mathMultiply mathNotEqual mathPlus moon nonIsoscelesTrapezoid noSmoking
notchedRightArrow octagon parallelogram pentagon pie pieWedge plaque plaqueTabs
plus quadArrow quadArrowCallout rect ribbon ribbon2 rightArrow rightArrowCallout
rightBrace rightBracket round1Rect round2DiagRect round2SameRect roundRect
rtTriangle smileyFace snip1Rect snip2DiagRect snip2SameRect snipRoundRect
squareTabs star4 star5 star6 star7 star8 star10 star12 star16 star24 star32
straightConnector1 stripedRightArrow sun swooshArrow teardrop trapezoid triangle
upArrow upArrowCallout upDownArrow upDownArrowCallout uturnArrow verticalScroll
wave wedgeEllipseCallout wedgeRectCallout wedgeRoundRectCallout
""".split())
PLOTS = {C + name + 'Chart' for name in (
    'area area3D bar bar3D bubble doughnut line line3D ofPie pie pie3D radar '
    'scatter stock surface surface3D').split()}
OBJECTS = {P + name: 'p:nv' + name[0].upper() + name[1:] + 'Pr'
           for name in ('sp', 'cxnSp', 'grpSp', 'pic', 'graphicFrame')}
TRUE = ('1', 'true', 'on')


def require(condition, message):
    if not condition:
        raise ValueError(message)


def validate(manifest):
    require(isinstance(manifest, list) and manifest, 'Expected a nonempty slide manifest list')
    for i, spec in enumerate(manifest, 1):
        prefix = f'Manifest slide {i}: '
        require(isinstance(spec, dict) and spec.get('no_title') is True,
                prefix + 'no_title must be true')
        for key in ('native', 'charts'):
            require(type(spec.get(key)) is int and spec[key] >= 0,
                    prefix + key + ' must be a nonnegative integer')
        for key in ('images', 'labels'):
            values = spec.get(key)
            require(isinstance(values, list) and all(isinstance(v, str) and v.strip()
                                                      for v in values),
                    prefix + key + ' must be a list of nonblank strings')
        require(all(re.fullmatch('[0-9a-fA-F]{64}', v) for v in spec['images']),
                prefix + 'images must contain SHA-256 hex digests')


class SafeTree(ET.TreeBuilder):
    def doctype(self, name, pubid, system):
        raise ValueError('DOCTYPE is not allowed in PPTX parts')


def one(node, query):
    matches = node.findall(query, NS)
    require(len(matches) == 1, f'Expected exactly one {query}')
    return matches[0]


class Package:
    """Resolve only typed, internal OPC relationships relative to their owning part."""

    def __init__(self, archive):
        self.archive = archive
        self.digests = {}
        self.names = set(archive.namelist())
        require(len(self.names) == len(archive.infolist()), 'Duplicate ZIP member')
        for name in self.names:
            require(name and not name.startswith(('/', '../')) and '\\' not in name
                    and posixpath.normpath(name) == name.rstrip('/'), 'Invalid ZIP path')
        bad = archive.testzip()
        require(bad is None, f'Corrupt ZIP member: {bad}')
        types = self.xml('[Content_Types].xml', 'ct', 'Types')
        self.overrides = {}
        self.defaults = {}
        for entry in types.findall('ct:Override', NS):
            key = entry.attrib['PartName'].lstrip('/')
            require(key not in self.overrides, f'Duplicate part type: {key}')
            self.overrides[key] = entry.attrib['ContentType']
        for entry in types.findall('ct:Default', NS):
            key = entry.attrib['Extension'].lower()
            require(key not in self.defaults, f'Duplicate extension type: {key}')
            self.defaults[key] = entry.attrib['ContentType']

    def xml(self, name, namespace, tag):
        try:
            root = ET.fromstring(self.archive.read(name), ET.XMLParser(target=SafeTree()))
        except (ET.ParseError, KeyError) as exc:
            raise ValueError(f'Cannot read {name}: {exc}') from exc
        require(root.tag == f'{{{NS[namespace]}}}{tag}', f'Invalid {tag} part: {name}')
        return root

    def relationships(self, owner):
        folder, base = posixpath.split(owner)
        name = posixpath.join(folder, '_rels', base + '.rels')
        if name not in self.names:
            return {}
        rels = {}
        for rel in self.xml(name, 'rel', 'Relationships').findall('rel:Relationship', NS):
            rid = rel.get('Id')
            require(rid and rid not in rels, f'Invalid or duplicate relationship in {name}')
            rels[rid] = rel
        return rels

    def target(self, owner, rels, rid, kind, mime):
        rel = rels.get(rid)
        require(rel is not None and rel.get('Type') == NS['r'] + '/' + kind,
                f'Missing or wrong {kind} relationship {rid}')
        uri = urlsplit(rel.attrib['Target'])
        path = unquote(uri.path, errors='strict')
        require(rel.get('TargetMode', 'Internal') == 'Internal' and path
                and not (uri.scheme or uri.netloc or uri.query or uri.fragment)
                and '\\' not in path and not path.startswith('//'),
                f'External or invalid {kind} target {rid}')
        base = posixpath.dirname(owner)
        part = posixpath.normpath(path[1:] if path.startswith('/') else posixpath.join(base, path))
        require(not part.startswith('../') and part in self.names,
                f'Missing or unsafe {kind} target: {part}')
        actual = self.overrides.get(part, self.defaults.get(part.rsplit('.', 1)[-1].lower()))
        require(actual == mime, f'Wrong {kind} content type: {part}')
        return part

    def slides(self):
        roots = self.relationships('')
        ids = [rid for rid, rel in roots.items() if rel.get('Type') == NS['r'] + '/officeDocument']
        require(len(ids) == 1, 'Expected one officeDocument relationship')
        deck = self.target('', roots, ids[0], 'officeDocument', DECK)
        rels = self.relationships(deck)
        order = one(self.xml(deck, 'p', 'presentation'), 'p:sldIdLst')
        items = order.findall('p:sldId', NS)
        require(len({int(item.attrib['id']) for item in items}) == len(items), 'Duplicate slide ID')
        slides = [self.target(deck, rels, item.get(R + 'id'), 'slide', SLIDE) for item in items]
        require(len(set(slides)) == len(slides), 'Duplicate slide target')
        require(not any(t == SLIDE and part not in slides for part, t in self.overrides.items()),
                'Unlisted slide in package')
        return slides

    def png(self, part):
        if part not in self.digests:
            from PIL import Image
            data = self.archive.read(part)
            with Image.open(BytesIO(data), formats=['PNG']) as image:
                image.verify()
            with Image.open(BytesIO(data), formats=['PNG']) as image:
                image.load()
            self.digests[part] = sha256(data).hexdigest()
        return self.digests[part]


def shape_text(shape):
    if shape.find('p:txBody', NS) is None:
        return ''
    body = one(shape, 'p:txBody')
    lines = []
    for para in body.findall('a:p', NS):
        runs = []
        for child in para:
            if child.tag in (A + 'r', A + 'fld'):
                runs.append(one(child, 'a:t').text or '')
            elif child.tag == A + 'br':
                runs.append('\n')
            else:
                require(child.tag in (A + 'pPr', A + 'endParaRPr'), 'Unsupported text run')
        lines.append(''.join(runs))
    return '\n'.join(lines)


def custom_path(props):
    for path in props.findall('a:custGeom/a:pathLst/a:path', NS):
        if path.get('fill') == 'none' and path.get('stroke') in ('0', 'false', 'off'):
            continue
        started = False
        for cmd in path:
            pts = cmd.findall('a:pt', NS)
            if not all(pt.get('x') and pt.get('y') for pt in pts):
                continue
            if cmd.tag == A + 'moveTo':
                started = len(pts) == 1
            elif started:
                if cmd.tag == A + 'arcTo' and all(cmd.get(k) for k in ('wR', 'hR', 'stAng', 'swAng')):
                    return True
                if len(pts) == {A + 'lnTo': 1, A + 'quadBezTo': 2, A + 'cubicBezTo': 3}.get(cmd.tag):
                    return True
    return False


def geometry(shape):
    props = one(shape, 'p:spPr')
    extent = props.find('a:xfrm/a:ext', NS)
    if extent is None:
        return False
    width, height = int(extent.attrib['cx']), int(extent.attrib['cy'])
    preset = props.find('a:prstGeom', NS)
    kind = preset.get('prst') if preset is not None else None
    if kind not in PRESETS and not custom_path(props):
        return False
    line = (shape.tag == P + 'cxnSp' or kind in ('line', 'lineInv')
            or (kind or '').startswith(('straightConnector', 'bentConnector', 'curvedConnector')))
    # A horizontal or vertical line legitimately has one zero dimension.
    if min(width, height) == 0 and not (line or kind is None):
        return False
    if line or no_paint(props):
        stroke = props.find('a:ln', NS)
        if stroke is None:
            ref = shape.find('p:style/a:lnRef', NS)
            return ref is not None and int(ref.get('idx', 0)) > 0
        return int(stroke.get('w', 1)) > 0 and not no_paint(stroke)
    return True


def no_paint(props):
    return (props.find('a:noFill', NS) is not None
            or props.find('a:solidFill/*/a:alpha[@val="0"]', NS) is not None)


def chart(package, part):
    root = package.xml(part, 'c', 'chartSpace')
    require(root.find('.//a:blip', NS) is None, 'Unexpected image in chart')
    plot = one(one(root, 'c:chart'), 'c:plotArea')
    for kind in plot:
        if kind.tag not in PLOTS:
            continue
        key = 'yVal' if kind.tag in (C + 'scatterChart', C + 'bubbleChart') else 'val'
        for data in kind.findall('c:ser/c:' + key, NS):
            if data.findtext('c:numRef/c:f', '', NS).strip():
                return
            for query in ('c:numLit/c:pt/c:v', 'c:numRef/c:numCache/c:pt/c:v'):
                for value in data.findall(query, NS):
                    try:
                        if isfinite(float(value.text or '')):
                            return
                    except ValueError:
                        continue
    raise ValueError(f'Chart has no native data series: {part}')


def objects(tree):
    """Visit only direct shape-tree children, never objects in XML extension data."""
    pending = [tree]
    while pending:
        for obj in pending.pop():
            if obj.tag in (P + 'nvGrpSpPr', P + 'grpSpPr', P + 'extLst'):
                continue
            require(obj.tag in OBJECTS, f'Unsupported slide object: {obj.tag}')
            nv = one(obj, OBJECTS[obj.tag])
            props = one(nv, 'p:cNvPr')
            require(props.get('hidden') not in TRUE, 'Hidden slide object')
            for attr in ('name', 'title'):
                name = re.sub(r'(?<=[a-z])(?=[A-Z])', ' ', props.get(attr, ''))
                require(not TITLE.search(name), f'Title object: {props.get(attr)}')
            ph = nv.find('p:nvPr/p:ph', NS)
            if ph is not None:
                require(not TITLE.search(ph.get('type', '')), 'Title placeholder')
            for ext in obj.findall('./*/a:xfrm/a:ext', NS) + obj.findall('p:xfrm/a:ext', NS):
                x, y = int(ext.attrib['cx']), int(ext.attrib['cy'])
                require(min(x, y) >= 0 and max(x, y) > 0, 'Invalid or zero-size slide object')
            if obj.tag == P + 'grpSp':
                pending.append(obj)
            else:
                sp = nv.find('p:cNvSpPr', NS)
                textbox = sp is not None and sp.get('txBox') in TRUE
                yield obj, ph is None and not textbox


def inspect_slide(package, part, spec):
    slide = package.xml(part, 'p', 'sld')
    require(slide.get('show') not in ('0', 'false', 'off'), 'Hidden slide')
    tree = one(one(slide, 'p:cSld'), 'p:spTree')
    rels = package.relationships(part)
    images, labels = Counter(), Counter()
    native = charts = 0
    for obj, can_draw in objects(tree):
        if obj.tag == P + 'pic':
            blip = one(obj, 'p:blipFill/a:blip')
            require(R + 'link' not in blip.attrib, 'Linked image')
            image = package.target(part, rels, blip.get(R + 'embed'), 'image', 'image/png')
            images[package.png(image)] += 1
        elif obj.tag == P + 'graphicFrame':
            data = one(obj, 'a:graphic/a:graphicData')
            require(data.get('uri') == NS['c'], 'Non-chart graphic frame')
            link = one(data, 'c:chart')
            chart(package, package.target(part, rels, link.get(R + 'id'), 'chart', CHART))
            charts += 1
        else:
            text = shape_text(obj)
            if text.strip():
                require(not TITLE.search(text), f'Title label: {text!r}')
                labels[text] += 1
            elif can_draw and geometry(obj):
                native += 1
    require(sum(images.values()) == len(slide.findall('.//a:blip', NS))
            and not any(el.tag.endswith('}svgBlip') for el in slide.iter()),
            'Unexpected image fill, background or alternate picture')
    errors = []
    for key, found, expected in [('labels', labels, Counter(spec['labels'])),
                                 ('images', images, Counter(v.lower() for v in spec['images']))]:
        if expected != found:
            errors.append(f'{key} mismatch: missing {dict(expected-found)}, extra {dict(found-expected)}')
    for key, found in [('native', native), ('charts', charts)]:
        if found < spec[key]:
            errors.append(f'{key}: expected at least {spec[key]}, found {found}')
    if not native and not charts:
        errors.append('Flattened or empty slide: no native geometry or chart')
    return errors


def check(path, manifest):
    """Return a list of diagnostics, including for malformed or unreadable inputs."""
    errors = []
    try:
        validate(manifest)
        with ZipFile(Path(path)) as archive:
            package = Package(archive)
            slides = package.slides()
            if len(slides) != len(manifest):
                errors.append(f'Slide count: expected {len(manifest)}, found {len(slides)}')
            for i, (part, spec) in enumerate(zip(slides, manifest), 1):
                try:
                    errors.extend(f'Slide {i}: {msg}' for msg in inspect_slide(package, part, spec))
                except Exception as exc:
                    errors.append(f'Slide {i}: {type(exc).__name__}: {exc}')
    except Exception as exc:
        errors.append(f'{type(exc).__name__}: {exc}')
    return errors


def main(argv=None):
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('pptx', type=Path)
    parser.add_argument('manifest', type=Path)
    args = parser.parse_args(argv)
    try:
        manifest = json.loads(args.manifest.read_text(encoding='utf-8'))
    except (OSError, ValueError, RecursionError) as exc:
        parser.error(f'Cannot read manifest: {exc}')
    errors = check(args.pptx, manifest)
    if errors:
        print(*errors, sep='\n', file=sys.stderr)
        return 1
    print('OK')
    return 0


if __name__ == '__main__':
    sys.exit(main())
