"""Bind a design distinction to project evidence and an independent visual reading."""
import hashlib
import json
from pathlib import Path
import secrets
import unicodedata

EXPLANATORY = {'roadmap','method','mechanism','architecture'}

def active(plan):
    return explanatory(plan) or 'content' in plan

def check(ok, msg):
    if not ok:
        raise ValueError('Scientific content: '+msg)

def norm(s):
    return ''.join(c for c in unicodedata.normalize('NFKC',s).casefold() if c.isalnum())

def explain(obj,names):
    check(isinstance(obj,dict),'expected a record for '+names)
    for name in names.split():
        s=obj.get(name)
        check(isinstance(s,str) and norm(s) not in {'','tbd','todo','na','none','yes','ok','pass','unknown',name},'explain '+name)

def explanatory(plan):
    kind=plan['family']
    return (plan.get('style',{}).get('primary') if kind=='mixed' else kind) in EXPLANATORY

def parent_paths(views, links):
    """Resolve expansion paths independently of execution or data-flow arrows."""
    details={k for k,v in views.items() if v.get('role')=='support'}
    check(isinstance(links,dict) and set(links)==details,'match supporting views to their enabled keys')
    paths={}
    for child in sorted(details):
        path=[child]
        while path[-1] in details:
            row=links[path[-1]]
            check(isinstance(row,dict),'identify the immediate parent of '+path[-1])
            parent=row.get('parent')
            check(isinstance(parent,str) and parent in views,'missing parent of '+path[-1])
            check(parent not in path,'cycle in supporting views at '+parent)
            check(views[parent].get('crop') not in [views[k].get('crop') for k in path],
                  'give each level a distinct inspectable crop along '+child)
            path.append(parent)
        paths[child]=list(reversed(path))
    return paths

def check_depictions(job,plan):
    if not explanatory(plan):
        return
    form=plan['figure_form']
    choices=form.get('panel_choices',{})
    views={v['key']:v for v in plan.get('subfigures',[]) if v['use']}
    parent_paths(views,form.get("supporting_views",{}))
    root=Path(job).resolve()
    for key,view in views.items():
        item=choices.get(key,{})
        if item.get('kind')=='criterion' and view.get('purpose','criterion')=='criterion' and item.get('supported_by') in views:
            continue
        detail=item.get('depiction')
        check(isinstance(detail,dict),'describe the actual object in '+key+' per engineering-fidelity.md')
        explain(detail,'basis locator construction limit')
        basis=detail['basis']
        kinds={item.get('kind'),view['kind']}
        check(basis in {'direct','derived','schematic','relation','formal'},'invalid depiction for '+key)
        if kinds & {'geometry','mesh','domain','field','response_surface'}:
            check(basis!='relation','a physical view needs its own construction: '+key)
        if kinds & {'field','response_surface'}:
            check(basis in {'direct','derived'},'no schematic field in '+key)
        source=item.get('source')
        check(source in view['sources'] and source in plan['inputs'],'unbound rendering evidence for '+key)
        check(norm(detail['construction']) not in {norm(item['mark']),norm(item['object']),norm(detail['limit'])},
              'trace the transform from source to visible feature in '+key)
        if view.get('role')!='support':
            check(not detail.get('link'),'assign a parent before linking '+key)
            continue
        parent=form.get('supporting_views',{}).get(key,{}).get('parent')
        link=detail.get('link')
        check(link in {'crop','registered','context','operation'},'classify the parent link for '+key)
        if link in {'crop','registered'}:
            parent_mode=choices[parent].get('depiction',{}).get('basis')
            check(basis!='relation' and parent_mode!='relation','abstract operations cannot establish spatial registration')
        if link=='crop':
            check(choices[parent]['source']==source,'different primary sources require registration or a context view for '+key)
        if link=='registered':
            rec=detail.get('registration')
            if isinstance(rec,str):
                rec=plan.get('roadmap',{}).get('evidence',{}).get('sources',{}).get(rec)
            explain(rec,'file locator excerpt')
            file=rec['file']
            path=(root/file).resolve()
            check(file in view['sources'] and file in views[parent]['sources'] and file in plan['inputs']
                  and path.is_relative_to(root/'inputs') and path.is_file(),'missing shared registration evidence for '+key)
            check(rec['excerpt'] in path.read_text(encoding='utf8'),'missing registration passage for '+key)


def validate(job,p):
    if not active(p):
        return
    c=p.get('content')
    check(isinstance(c,dict),'define the intended reading and its closest alternative first. See scientific-content.md')
    explain(c,'claim rival shared limit')
    check(norm(c['claim'])!=norm(c['rival']),'identical interpretations')
    focus=c.get('focus')
    check(isinstance(focus,dict) and focus,'identify the view carrying the distinction')
    views={v['key']:v for v in p.get('subfigures',[]) if v['use']}
    check(views,'identify the decisive crop in subfigures')
    import contributions
    contributions.validate(p)
    import structure_evidence
    structure_evidence.validate(job,p)
    check_depictions(job,p)
    choices=p['figure_form']['panel_choices']
    root=Path(job).resolve()
    for key,row in focus.items():
        check(key in choices and key in views,'missing enabled view '+key)
        explain(choices[key],'object difference anchor mark loss')
        explain(row,'change instead')
        check(norm(row['change']) not in {norm(choices[key]['mark']),norm(choices[key]['loss']),norm(c['rival'])},
              'specify how the visible relation would change in the other study')
        src=row.get('evidence')
        if isinstance(src,str):
            src=p.get('roadmap',{}).get('evidence',{}).get('sources',{}).get(src)
        explain(src,'file locator excerpt')
        f=src['file']
        path=(root/f).resolve()
        check(f in p['inputs'] and f in views.get(key,{}).get('sources',p['inputs'])
              and path.is_relative_to(root/'inputs') and path.is_file(),'unbound source for '+key)
        check(src['excerpt'] in path.read_text(encoding='utf8'),'passage missing for '+key)

def make_probe(plan):
    pair=[plan['content'][k] for k in ('claim','rival')]
    secrets.SystemRandom().shuffle(pair)
    return dict(zip(('A','B'),pair))

def load(path):
    return json.loads(path.read_text(encoding='utf8'))

def sha(path):
    return hashlib.sha256(path.read_bytes()).hexdigest()

def check_probe(plan,pair):
    check(isinstance(pair,dict) and set(pair)=={'A','B'} and
          set(pair.values())=={plan['content']['claim'],plan['content']['rival']},
          'contrast.json must contain just the two planned alternatives')

def assess_reading(plan,pair,answer):
    check_probe(plan,pair)
    explain(answer,'choice location evidence difference')
    chosen=answer['choice']
    check(answer.get('distinguishable') is True and chosen in pair
          and pair[chosen]==plan['content']['claim'],
          'the reader could not identify the intended relation. Revise the evidence or the visual design')
    check(norm(answer['evidence']) not in {norm(s) for s in [*pair.values(),*plan.get('frame_titles',[])]},
          'identify the mark, not just the title or the answer')

def bound_answer(job,verdict,row):
    # Rejecting a wrong answer is legitimate. Substituting a different answer is not.
    proof=job/'proof'
    path=proof/'contrast-read.json'
    import blind_read
    raw=blind_read.read(path)
    check(row.get('contrast_read_sha256')==blind_read.digest(raw),'contrast reading changed')
    return blind_read.validate_contrast(verdict['packet_sha256'],verdict['reviewer'],
                                         sha(proof/'first-read.json'),raw)

def accept(job,plan,verdict,row):
    if not active(plan):
        return
    answer=bound_answer(job,verdict,row)
    assess_reading(plan,load(job/'proof/contrast.json'),answer)
    check(row['gates'].get('contribution') is True,'contribution not independently established')
    for key in plan['content']['focus']:
        explain(row['subfigures'][key],'source_check visual_check')
        check(row['subfigures'][key]['faithful'] is True,'unsupported view '+key)
