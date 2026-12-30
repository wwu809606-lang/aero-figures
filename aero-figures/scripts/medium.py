"""Enforce the role of each explanatory view before layout and again at proof."""
import ast
from collections import defaultdict
from pathlib import Path

from content_design import explanatory, norm

# Spatial context, a setup or a mechanism alone never qualifies as a measurement.
DATA = {'plot', 'curve', 'polar', 'trajectory', 'statistics', 'response_surface',
        'field', 'domain', 'mesh', 'grid', 'measurement', 'distribution', 'data'}
PICTURE = {'geometry', 'setup', 'scene', 'illustration', 'schematic', 'object',
           'wing', 'airfoil', 'network', 'agent', 'apparatus', 'hardware', 'city'}
TOOLS = {'ImageGen', 'journal'}


def require(ok, msg):
    if not ok:
        raise ValueError('Medium: ' + msg)


def valid_text(x):
    return isinstance(x, str) and norm(x) not in {'', 'tbd', 'na', 'none', 'unknown',
                                                  'quantity', 'pass', 'yes', 'placeholder'}


def check_evidence(plan, v, item):
    d = item.get('depiction', {})
    key, kind = v.get('key','view'), v.get('kind')
    criterion = item.get('kind') == 'criterion'
    require(d.get('basis') in ('direct','derived'), key+' requires direct or derived evidence')
    if kind == 'comparison':
        sources = [v.get(f) for f in ('baseline_source','candidate_source')]
        require(plan.get('family') != 'roadmap' and all(
            src and src in v.get('sources',[]) and src in plan.get('inputs',[]) for src in sources),
            key+' needs two bound data sources outside a roadmap')
    require(kind in DATA | {'geometry','comparison'} and not criterion,
            key + ' is not a quantitative view. Use schematic or a bare handoff')
    quantity = v.get('quantity') or d.get('quantity')
    require(valid_text(quantity) and valid_text(d.get('locator')) and
            item.get('source') in v.get('sources', []) and item.get('source') in plan.get('inputs', []),
            key + ' needs the quantity actually read, source and locator. Context uses schematic')
    source = item['source']
    excluded = {r.get('file') for r in plan.get('references', [])}
    excluded.update(a.get(k) for a in plan.get('illustrations', []) for k in ('file','source','prompt'))
    require(source not in excluded and not source.lower().endswith(('.py','.pyc')),
            key + ' must reference data independently of code, prompt and paper assets')
    if kind == 'geometry':
        require(valid_text(d.get('scale')), key + ' needs calibration in depiction.scale for measured geometry')


def roles(plan):
    """One authority for plan checks, proof and reviewer instructions."""
    choices = plan.get('figure_form', {}).get('panel_choices', {})
    active = {v['key']: v for v in plan.get('subfigures', []) if v.get('use')}
    originals = {r['file'] for r in plan.get('references', [])}
    by_view = defaultdict(list)
    items = plan.get('illustrations', [])
    require(isinstance(items, list), 'illustrations must be a list')
    for a in items:
        require(isinstance(a, dict) and a.get('tool') in TOOLS,
                'use an eligible journal original or ImageGen, never a code-drawn subject')
        key = a.get('view')
        require(key in active, 'unbound illustration ' + str(key))
        if a['tool'] == 'ImageGen':
            if a.get('generation') == 'project':
                src = a.get('project_source')
                choice = choices.get(key, {})
                other = {it.get(f) for it in items for f in ('prompt','file','source')}
                require('reference' not in a and valid_text(src) and src in plan.get('inputs',[])
                        and src in active[key].get('sources',[]) and src == choice.get('source')
                        and src not in originals | other and valid_text(choice.get('depiction',{}).get('locator')),
                        key + ' needs independent project evidence and a locator for original art')
            else:
                require(a.get('generation','reference') == 'reference' and a.get('reference') in originals,
                        key + ' needs an inspected reference or generation=project with project_source')
        by_view[key].append(a['tool'])
    result = {}
    for key, v in active.items():
        item = choices.get(key, {})
        d = item.get('depiction', {})
        basis = d.get('basis')
        kind = v.get('kind')
        criterion = item.get('kind') == 'criterion' and item.get('supported_by') in active
        if not explanatory(plan) and not basis and key not in by_view:
            # A result-only view needs no extra paperwork. Check supplemental artwork too.
            if kind not in PICTURE or (kind == 'geometry' and plan['family']!='mixed'
                    and v.get('purpose') not in ('setup','context','illustration')):
                continue
        if not basis and criterion:
            basis = 'relation'
        if basis == 'schematic':
            require(kind not in DATA and kind != 'comparison' and not criterion,
                    key + ' must separate the illustration from evidence or a criterion')
            require(key in by_view, key + ' needs a registered journal or ImageGen asset')
            result[key] = 'schematic'
        elif basis == 'formal':
            require(kind in {'algorithm','matrix','graph','operator','notation','mapping','equation'}
                    and item.get('kind') in {'mapping','operation','configuration','other'} and not criterion,
                    key+' formal notation needs an abstract operation, never a scene, object illustration or result')
            require(item.get('source') in v.get('sources',[]) and item.get('source') in plan.get('inputs',[])
                    and all(valid_text(d.get(n)) for n in ('locator','rule','probe')),
                    key+' needs a source, locator, construction rule and verification probe')
            require(norm(d['rule'])!=norm(d['probe']),key+' test a consequence of the rule')
            anchors=d.get('symbols')
            require(isinstance(anchors,list) and all(valid_text(s) for s in anchors)
                    and len({norm(s) for s in anchors})>=2,key+' identify two distinct live symbols in the formal view')
            result[key] = 'formal'
        elif basis == 'relation':
            require(kind not in DATA | PICTURE and item.get('kind') not in PICTURE | {'mesh','field'},
                    key + ' depicts an object. A relation is limited to typesetting and connections')
            result[key] = 'relation'
        elif basis in ('direct', 'derived'):
            check_evidence(plan, v, item)
            result[key] = 'evidence'
        else:
            raise ValueError('Medium: choose schematic, formal, relation or measured evidence for ' + key)
        require((key in by_view) == (result[key] == 'schematic'),
                key + ' cannot use an illustration as data or a layout-only relation')
    return result


def inspect_source(job, plan):
    """Catch procedural scene construction before running the offline rebuild."""
    if not explanatory(plan) and not plan.get('illustrations') and 'formal' not in roles(plan).values():
        return
    quantitative = not explanatory(plan) or "evidence" in roles(plan).values()
    imports = {'pyvista', 'bpy', 'trimesh', 'vtk', 'vtkmodules', 'cadquery', 'open3d', 'turtle', 'mayavi', 'networkx'}
    if not quantitative:
        imports.update({'geometry_views', 'wing_geometry'})
    names = {'plot_surface','plot_wireframe','plot_trisurf','Poly3DCollection',
             'contour','contourf','tricontourf','streamplot','quiver',
             'plot3D','scatter3D','voxels','draw_networkx','plot_airfoil','fill_between'}
    if quantitative:
        imports.difference_update({'pyvista','vtk','vtkmodules','mayavi','trimesh','open3d'})
        names = {'draw_networkx'}
    # Data and source-code excerpts in inputs may describe entire upstream solvers.
    # Only inspect executed layout code here. Review dependencies in reading.medium.
    path = Path(job)/'draw.py'
    if path.is_file():
        root = ast.parse(path.read_text(encoding='utf8'), filename=str(path))
        for node in ast.walk(root):
            if isinstance(node, (ast.Import, ast.ImportFrom)):
                mods = [a.name for a in node.names] if isinstance(node, ast.Import) else [node.module or '']
                if any(m.split('.')[0] in imports for m in mods):
                    require(False, f'{path.name}:{node.lineno} scene renderer in illustration layout')
            if isinstance(node, ast.Call):
                fn = node.func
                name = fn.attr if isinstance(fn, ast.Attribute) else getattr(fn, 'id', '')
                require(name not in names, f'{path.name}:{node.lineno} {name} is not layout')


def complex_path(path):
    """Detect contour-like strokes and filled silhouettes, preserving frames and arrows."""
    items = path.get('items', [])
    if not items or all(op[0] in ('re', 'qu') for op in items):
        return False
    r = path['rect']
    if max(r.width, r.height) < 9 or min(r.width, r.height) < 1:
        return False
    curves = sum(op[0] == 'c' for op in items)
    if curves:
        return curves >= 6  # A rounded frame can have four quarter circles.
    if not all(op[0] == 'l' for op in items):
        return False
    # Disjoint rules and rectangles are common in alignment and legends.
    if any(abs(a[2]-b[1])>.05 for a,b in zip(items,items[1:])):
        return False
    pts=[op[1] for op in items]
    if abs(items[-1][2]-pts[0])>.05:
        pts.append(items[-1][2])
    closed=path.get('closePath') or path.get('fill') is not None or len(pts)==len(items)
    edges=[b-a for a,b in zip(pts,pts[1:]+pts[:1])]
    oblique=sum(min(abs(v.x),abs(v.y))>.05 for v in edges)
    if oblique==0 or len(pts)<=3:
        return False
    if closed and len(pts)==7:
        # Classic straight arrow, any rotation: five edges either along or across the shaft.
        for shaft in edges:
            if abs(shaft)<.05:continue
            aligned=sum(min(abs(e.x*shaft.y-e.y*shaft.x),abs(e.x*shaft.x+e.y*shaft.y))
                        <= .02*abs(shaft)*abs(e) for e in edges)
            if aligned>=5:
                return False
    return (len(pts)>=12 or (closed and oblique>=3 and len(pts)>=5)
            or (closed and path.get('fill') is not None and len(pts)==4))


def check_vectors(page, plan, placements):
    """Reject unsupported plotted subjects even under a layout-only label."""
    import fitz
    modes = roles(plan)
    if not explanatory(plan) and not {'formal','schematic'}.intersection(modes.values()):
        return
    protected = [fitz.Rect(i['bbox_pt']) for i in placements if i.get('format') == 'pdf']
    boxes = {v['key']: fitz.Rect(v['crop']) * fitz.Matrix(page.rect.width, page.rect.height)
             for v in plan.get('subfigures', []) if v.get('use')}
    for key,mode in modes.items():
        if mode!='formal':continue
        desc=plan['figure_form']['panel_choices'][key]['depiction']
        # Read the placed notation independently of typography and PDF line breaks.
        words=page.get_text('words',clip=boxes[key])
        tokens={norm(w[4]) for w in words}
        for s in desc['symbols']:
            require(norm(s) in tokens,key+' missing live standalone symbol in crop: '+s)
    exact = [box for key,box in boxes.items() if modes.get(key, 'evidence') == 'evidence']
    artwork = [box for key,box in boxes.items() if modes.get(key) == 'schematic']
    for p in page.get_drawings():
        if not complex_path(p):
            continue
        r = p['rect']
        if any((b+(-.5,-.5,.5,.5)).contains(r) for b in protected):
            continue
        # Native exact data paths can be clipped by their axes.
        centre = (r.tl+r.br)*.5
        if any(b.contains(centre) for b in exact) and not any(b.contains(centre) for b in artwork):
            continue
        key = next((k for k,b in boxes.items() if b.contains(centre)), 'page')
        require(False, f'{key} contains an unregistered contour or silhouette at {list(map(round,r))} pt. '
                       'Use a journal or ImageGen asset. Keep layout to frames, labels and connectors')
