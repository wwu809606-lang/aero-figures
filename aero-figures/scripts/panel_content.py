"""Find content precedents and validate view decisions before locking a figure plan."""
import argparse, json, re, sys, unicodedata
from pathlib import Path

_LOCAL_LIBRARY = Path.home() / '.local/share/aero-figures/library'
if not _LOCAL_LIBRARY.is_dir():
    _LOCAL_LIBRARY = Path.home() / 'Desktop/fig-skill'

LIBRARY = Path(__file__).resolve().parents[1] / 'references/panel-content.json'
ATLAS = _LOCAL_LIBRARY / '九类论文图谱'
FIELDS = ('object', 'difference', 'mark', 'anchor', 'loss')
KINDS = {'geometry','mapping','operation','configuration','sampling','measurement',
         'distribution','field','mesh','comparison','criterion','data','other'}

def normalized(s):
    return ''.join(c for c in unicodedata.normalize('NFKC', s).casefold() if c.isalnum())

from functools import lru_cache
from collections import defaultdict

@lru_cache(maxsize=1)
def corpus():
    relations = json.loads(LIBRARY.with_name('panel-relations.json').read_text())
    rows = json.loads(LIBRARY.with_name('panel-index.json').read_text())
    index = defaultdict(list)
    for row in rows:
        index[row[0]].append(row)
    return relations, index

def suggest(family, task='', blind=False, exclude=(), role=None, limit=6):
    """Retrieve by relationship first, then specimen. A hit is a lead for visual inspection."""
    lib, index = corpus()
    group = lib[family]
    opts = group['roles']
    banned = [normalized(x) for x in exclude if normalized(x)]
    if blind and not banned:
        raise ValueError('Exclude the target DOI, title and known versions first.')
    if role and (role not in opts or role=='X'):
        raise ValueError('Choose a listed role from --options. Uncertain entries are withheld.')
    if limit<1:
        raise ValueError('Choose a positive result limit.')
    words = set(re.findall('[a-z0-9]+', task.casefold()))-{'a','in','the','an','vs','of','for','at','and','to','on','with'}
    def hits(text):
        return [t for t in text.lower().split() if t in words or (not t.isascii() and t in task)]
    expanded = set(words)
    for cn,en in [('翼型','airfoil aerofoil'),('机翼','wing wings'),('风洞','tunnel'),('飞行','flight aerial'),
                  ('网格','grid mesh'),('涡量','vorticity'),('翼尖','wingtip'),('压力','pressure'),('气动','aerodynamic'),
                  ('升力','lift'),('雷诺数','reynolds'),('湍流','turbulent turbulence'),('阻力','drag'),('无人机','uav quadrotor')]:
        if cn in task:
            expanded.update(en.split())
    deep = {e['doi']+e['figure']:e for e in json.loads(LIBRARY.read_text())[family]['examples']}
    candidates=[]
    blocked_dois=set()
    for f,n,k,doi,num,title,journal,year,version,url,path,signals,example,method,parts in index[family]:
        identity=normalized(' '.join([doi,title,url]))
        if any(b in identity for b in banned):
            blocked_dois.add(doi)
    for f,n,k,doi,num,title,journal,year,version,url,path,signals,example,method,parts in index[family]:
        if doi in blocked_dois or k=='X' or (role and role!=k):
            continue
        if not role and (family,k) in [('roadmap','R'),('architecture','R'),('method','V'),('mechanism','V'),('method','Q'),('mechanism','Q')]:
            continue
        rule=opts[k]
        match=hits(rule['keywords'])
        focus=expanded.intersection(re.findall(r'[a-z0-9]+',title.casefold()))
        cues=[tag for tag in signals if any(task[j:j+2] in tag and not task[j:j+2].isascii() for j in range(len(task)-1))]
        prior=deep.get(doi+num)
        specific=hits(prior['terms']) if prior else []
        matched=sorted(set(match+specific+list(focus)+cues))
        grade=min(3,len(cues))+8*len(set(match+specific))+4*len(specific)+3*len(focus)+2*example+int(bool(prior))
        result=dict(journal=journal,year=year,figure=num,doi=doi,title=title,version=version,source=url)
        if not blind:
            result.update(role=k,relation=rule['en'],choose=rule['use'],matches=matched,
                          evidence='thumbnail classification, caption-checked example' if example else 'thumbnail classification')
            if parts:
                result['caption_topic_hints_unverified']=dict(parts)
            if prior:
                result.update(observed=prior['observed'],choose=prior['choose'])
        if (ATLAS/path).is_file():
            result['local']=str(ATLAS/path)
        candidates.append((grade,k,doi,result,bool(matched)))
    candidates.sort(key=lambda t:-t[0])
    used=set()
    selected=[]
    roles=set()
    for first in (True,False):
        for grade,k,doi,result,matched in candidates:
            if len(selected)>=limit or doi in used or (first and k in roles):
                continue
            if task and not matched and not role:
                continue
            used.add(doi)
            roles.add(k)
            selected.append(result)
    msg='Inspect original and caption before transfer.' if selected else 'No task match. Use --options, refine terms or search outside the collection.'
    return dict(decision=group['decision'],guidance=msg,examples=selected)

def options(family):
    return {k:dict(role=v['en'],choose=v['use'],records=v['count'],distinct_dois=v['papers'])
            for k,v in corpus()[0][family]['roles'].items() if k!='X' and v['count']}

def template(plan):
    keys = [v['key'] for v in plan.get('subfigures',[]) if v.get('use')]
    choices={k:dict(kind='',source='',**dict.fromkeys(FIELDS,'')) for k in (keys or ['main'])}
    import content_design
    if content_design.explanatory(plan):
        for v in plan.get('subfigures',[]):
            if v.get('use'):
                d=dict(basis='',locator='',construction='',limit='')
                if v.get('role')=='support':
                    d['link']=''
                choices[v['key']]['depiction']=d
    return choices

def check(plan):
    selected = {v['key']:v for v in plan.get('subfigures',[]) if v.get('use')}
    choices = plan['figure_form'].get('panel_choices')
    if not isinstance(choices,dict) or not choices:
        raise ValueError('Fill figure_form.panel_choices before planning.')
    if selected and set(choices)!=set(selected):
        raise ValueError('Match used view keys exactly: '+', '.join(selected))
    seen = set()
    for key,item in choices.items():
        def require(ok,msg):
            if not ok:
                raise ValueError(str(key)+': '+msg)
        require(isinstance(item,dict) and str(key).strip(),'name each view')
        kind = item.get('kind')
        require(kind in KINDS, 'select a scientific role, not a heading, icon or text block')
        view = selected.get(key,{})
        sources = view.get('sources',plan['inputs'])
        require(item.get('source') in sources and item.get('source') in plan['inputs'], 'cite an input of this view')
        for field in FIELDS:
            s = item.get(field)
            require(isinstance(s,str) and normalized(s) not in {'','tbd','todo','na','none','unknown','placeholder',field},'fill '+field)
        if kind=='criterion':
            target = item.get('supported_by')
            require(target in choices and isinstance(choices[target],dict) and choices[target].get('kind')!='criterion',
                    'tie a short criterion to the view it evaluates')
            require(view.get('purpose','criterion')=='criterion','do not excuse a whole process as a criterion')
        else:
            mark = normalized(item['mark'])
            require(mark not in {'label','labels','arrow','arrows','text','title','box','boxes','icon','legend','文字','箭头','标题','边框','图标','标签'},
                    'name a visible scientific distinction')
            require(mark!=normalized(item['object']),'say what a reader can point to on the object')
        signature = tuple(normalized(item[f]) for f in ('object','difference','anchor','mark'))
        require(signature not in seen,'duplicate reading task, merge or explain the independent comparison')
        seen.add(signature)
        if plan['family']=='roadmap':
            require(kind not in {'distribution','field','data','measurement'}, 'move quantitative results outside the roadmap')
    form = plan['figure_form']
    support = form.get('supporting_views', {})
    from content_design import parent_paths
    parent_paths(selected,support)
    def explained(value):
        return isinstance(value,str) and normalized(value) not in {'','unknown','none','tbd','na','todo','no','无'}
    if not support and not explained(form.get('supporting_reason')):
        raise ValueError('Consider supporting details. Draw useful ones or explain the strongest omission in supporting_reason.')
    for key,rel in support.items():
        if not explained(rel.get('link')):
            raise ValueError('How can a reader locate '+key+' on its parent?')
    return len(choices)

def main():
    parser=argparse.ArgumentParser(description=__doc__)
    parser.add_argument('family',choices=list(json.loads(LIBRARY.read_text())))
    parser.add_argument('--task',default='')
    parser.add_argument('--exclude',action='append',default=[])
    parser.add_argument('--blind',action='store_true')
    parser.add_argument('--options',action='store_true',help='Show the full menu of relationships for this family.')
    parser.add_argument('--role',help='Filter by one relationship code from --options.')
    parser.add_argument('--limit',type=int,default=6)
    mode=parser.add_mutually_exclusive_group()
    for name in ('template','check','plan'):
        mode.add_argument('--'+name,type=Path,metavar='JOB')
    a=parser.parse_args()
    job=a.template or a.check or a.plan
    if a.options:
        if a.blind:
            parser.error('For blind tasks retrieve filtered metadata only.')
        print(json.dumps(options(a.family),indent=2))
        return
    if not job:
        print(json.dumps(suggest(a.family,a.task,a.blind,a.exclude,a.role,a.limit),indent=2,ensure_ascii=False))
        return
    job=job.resolve()
    plan=json.loads((job/'plan.json').read_text())
    if plan['family']!=a.family:
        parser.error('Choose the requested family.')
    if a.template:
        print(json.dumps({'panel_choices':template(plan)},indent=2))
        return
    if a.check:
        import medium
        print('Panel decisions checked:',check(plan), 'media:', medium.roles(plan))
        import content_design
        content_design.validate(job,plan)
    if a.check and a.family=='roadmap':
        import project_map
        project_map.validate(job,plan)
    if a.plan:
        import workflow
        workflow.plan_job(job)

if __name__=='__main__':
    try:
        main()
    except (ValueError,KeyError,OSError,TypeError,AttributeError) as exc:
        sys.exit('Panel plan: '+str(exc))
