"""Look up the user's selected result references and check their scoped use."""
from pathlib import Path

_LOCAL_LIBRARY = Path.home() / '.local/share/aero-figures/library'
if not _LOCAL_LIBRARY.is_dir():
    _LOCAL_LIBRARY = Path.home() / 'Desktop/fig-skill'
import argparse, hashlib, json

REGISTRY = Path(__file__).resolve().parents[1]/'references/result-styles.json'
STYLES = json.loads(REGISTRY.read_text(encoding='utf8'))
DATA = {'plot','statistics','field','mesh'}
LOCAL = _LOCAL_LIBRARY / '五类论文原图选样/pdf'

def entries(plan):
    style = plan.get('style', {})
    if style.get('code') in STYLES:
        yield style
    yield from plan.get('result_views', [])

def families(style):
    key = style['code']
    roles = [STYLES[key]['family']]
    if key in ('E05','G04','G05','C01','C06') and 'layout' in style['aspects'] and not style.get('mesh_only'):
        roles.append('field')
    if key in ('C01','C03','C06'):
        roles.append('plot')
    return roles

def validate(plan, job, require, need):
    main = plan.get('style', {})
    family = plan['family']
    code = main.get('code')
    if family == 'mixed' and main.get('primary') in DATA:
        need(code in STYLES or code == 'custom', 'Use a result style or custom for mixed results')
        if code == 'custom':
            require(main, 'override')
    if family in DATA and code and code not in STYLES:
        need(code == 'custom' or not code.startswith(('E0','V0','G0','S0','C0')), 'Unknown result style')
    refs = {r['file']:r for r in plan['references']}
    need(isinstance(plan.get('result_views', []), list), 'Use a list of result_views')
    seen = set()
    for style in entries(plan):
        require(style, 'code reference application test')
        key = style['code']
        need(key in STYLES and key not in seen, 'Unknown or repeated result style '+key)
        seen.add(key)
        spec = STYLES[key]
        if style is main:
            need(spec['family'] == family, 'Match the primary family or place '+key+' in result_views')
            if family == 'mixed':
                need(main.get('primary') in DATA, 'Specify the dominant quantitative family')
        aspects = style.get('aspects')
        need(isinstance(aspects,list) and aspects and all(isinstance(a,str) for a in aspects)
             and len(set(aspects)) == len(aspects) and set(aspects) <= set(spec['aspects']),
             key+' allowed aspects: '+', '.join(spec['aspects'])+'. Record other choices separately.')
        if 'mesh_only' in style:
            need(key in ('G04','G05') and type(style['mesh_only']) is bool, 'Declare mesh_only only on a mesh style')
            if style['mesh_only']:
                require(style, 'adaptation')
        ref = style['reference']
        need(ref in refs, 'Stage the source for '+key)
        digest = hashlib.sha256((job/ref).read_bytes()).hexdigest()
        if digest != spec['sha256']:
            need(not any(digest == x['sha256'] for x in STYLES.values()), 'Different selected figure staged for '+key)
            require(style, 'adaptation')
        if 'subfigures' in plan and family=='mixed' and style is main:
            used = {s['kind'] for s in plan['subfigures'] if s['use']}
            need(plan.get('lettering',{}).get('mode')=='quantitative', 'Preserve result scales')
            if key in ('C01','C06') and 'layout' in aspects:
                need('field' in used and used & {'plot','curve'}, key+' needs a history and a field')
            if key == 'C03' and 'layout' in aspects:
                need(used & {'plot','curve','trajectory'} and len([s for s in plan['subfigures'] if s['use']])>=2,
                     'C03 needs a motion record and corresponding evidence')

def questions(plan):
    for style in entries(plan):
        key = style['code']
        spec = STYLES[key]
        scope = ', '.join(style['aspects'])
        check = spec['check']
        if style.get('mesh_only'):
            check = ('Trace the domain, boundary roles and inset to source coordinates. Compare actual wall spacing and displayed grid strides. Check that no computed flow is implied.')
        yield 'result.'+key, (f'Compare {key} ({scope}) with the staged original. '
            f'Check the claimed transfer and adaptation. {style["test"]} '
            f'For the represented quantities only: {check}')

def lookup(code=None, family=None, exclude=(), root=LOCAL):
    excluded = {v.lower().strip().split('doi.org/')[-1] for v in exclude}
    for k,s in STYLES.items():
        if (code and k!=code) or (family and family!=s['family']):continue
        if s['doi'].split('doi.org/')[-1] in excluded:continue
        path=root/(k+'.pdf')
        if k=='C06' and root==LOCAL:
            path=REGISTRY.parent/'structures'/'C06.pdf'
        match=path.is_file() and hashlib.sha256(path.read_bytes()).hexdigest()==s['sha256']
        yield dict(code=k, **s, local_pdf=str(path) if match else None)

if __name__=='__main__':
    cli=argparse.ArgumentParser(description=__doc__)
    cli.add_argument('code',nargs='?',choices=STYLES)
    cli.add_argument('--family',choices=sorted(DATA|{'mixed'}))
    cli.add_argument('--exclude-doi',dest='exclude',action='append',default=[])
    cli.add_argument('--root',type=Path,default=LOCAL)
    print(json.dumps(list(lookup(**vars(cli.parse_args()))), indent=2, ensure_ascii=False))
