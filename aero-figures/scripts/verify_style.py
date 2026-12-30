"""Bind reviewed original previews to planning, offline proof, and independent review.
Reference material lives in proof/, never in the drawing sandbox.
"""
from functools import cache
from pathlib import Path
import json
import re

import select_style as style

ROOT = style.ROOT
MANIFEST = 'proof/styles.json'


def require(ok,reason):
    if not ok:
        raise ValueError('Style reference: '+reason)


def path(job,rel):
    p=job/rel
    require(not any(t.is_symlink() for t in (p,*p.parents) if t!=job and t.is_relative_to(job)),
            'use real job files for '+rel)
    require(p.resolve().is_relative_to(job.resolve()),'external file '+rel)
    return p


def build(job,p,registry):
    """Resolve one binding per chosen card. Keep project evidence and references distinct."""
    # Share reads within this validation only. A new plan, proof or release must reread its inputs.
    digest=cache(style.digest)
    out=style.resolve(p,registry=registry)
    src,cards,assets=registry
    allowed={r['key']: k for k,r in assets.items()}
    banned={style.canonical(d) for d in p.get('style_library',{}).get('exclude_doi',[])}
    banned.update(style.canonical(d) for d in p.get('exclude_doi',[]))
    banned.update(style.canonical(z['doi']) for z in src.values() if style.aliases(z)&banned)
    original_files={}
    for k,z in assets.items():
        for attr in ('png','pdf'):
            original_files.setdefault(z['digests'][attr],set()).add(k)
    for k,z in src.items():
        for attr in ['sha','preview','png']:
            original_files.setdefault(z[attr],set()).add(k)
    # C06 is an original paper page, never a project measurement or approved insert.
    import result_styles
    c06=result_styles.STYLES['C06']
    original_files.setdefault(c06['sha256'],set()).add('J-06C')
    for r in p.get('references',[]):
        material=(r['file']+' '+r.get('cite','')).casefold()
        targets=original_files.get(digest(path(job,r['file'])),set())
        require(not any(d in material for d in banned) and
                not any(style.canonical(src[k]['doi']) in banned for k in targets),
                'held-out source among plan references')
    deposits={}
    # Keep provenance sidecars, images and prompts out of the study evidence.
    illustrated={it[attr] for it in p.get('illustrations',[]) for attr in ('file','prompt','source') if it.get(attr)}
    study_files=set(p.get('inputs',[]))-illustrated
    if illustrated:
        artwork={digest(file) for name in illustrated if (file:=path(job,name)).is_file()}
        study_files={n for n in study_files if digest(path(job,n)) not in artwork}
        for source in p.get('roadmap',{}).get('evidence',{}).get('sources',{}).values():
            require(source['file'] in study_files,'roadmap evidence must be a project source, including all mappings')
        form=p.get('figure_form',{})
        require(set(form.get('evidence',[]))<=study_files, 'illustration or provenance used as project evidence')
        for panel in p.get('subfigures',[]):
            if not panel.get('use'):continue
            require(set(panel.get('sources',[]))<=study_files,'use independent study sources for '+panel['key'])
            for side in ('baseline_source','candidate_source'):
                if side in panel:require(panel[side] in study_files,'comparison requires study evidence')
        for detail in form.get('panel_choices',{}).values():
            if detail.get('source'):require(detail['source'] in study_files,'depiction requires study evidence')
    sources=sorted(n for n in study_files if not n.lower().endswith(('.py','.pyc')))
    out['evidence_files']=sorted(set(sources)|{r['file'] for r in p.get('references',[])})
    for item in p.get('illustrations',[]):
        if item.get('tool')!='journal':
            continue
        import components
        m=style.load(path(job,item['source']))
        k=allowed.get(m.get('asset'))
        require(style.canonical(m['doi']) not in banned,'held-out journal component')
        registered=components.catalog().get(m.get('asset'),{})
        require(not registered.get('legacy_only'), 'historical artwork only. Choose a current compatible insert')
        bound=[b for b in out['bindings'] if b['view']==item['view']]
        if p.get('subfigures'):
            view=next(t for t in p['subfigures'] if t.get('use') and t['key']==item['view'])
            require(view['kind']!='comparison','use a separate schematic view for journal art')
            detail=p.get('figure_form',{}).get('panel_choices',{}).get(item['view'],{}).get('depiction',{})
            require(detail.get('basis') not in ('direct','derived'),'illustrative view needs a schematic basis')
        if not k:
            require(not bound or any(b.get('mode') in ('component','transfer') for b in bound),
                    'use outside artwork only in a documented schematic role')
            continue
        if p.get('subfigures'):
            require(any(b.get('candidate',{}).get('key')==m['asset'] and b.get('original')==k for b in bound),
                    'bind the actual eligible original to '+item['view']+' or remove the incompatible placement')
        spec=assets[k]
        expected=components.pdf_record(spec) if item['file'].lower().endswith('.pdf') else components.validate(spec)
        require(expected==m,'source record differs from admitted component '+k)
        deposits[item['file']]=k
        out.setdefault('placements',[]).append(dict(view=item['view'],component=m['asset'],original=k,verify=item['verify']))
    all_inputs=set(p.get('inputs',[]))
    all_inputs.update(str(f.relative_to(job)) for f in (job/'inputs').rglob('*') if f.is_file())
    for rel in all_inputs:
        matches=original_files.get(digest(path(job,rel)),set())
        if matches:
            require(deposits.get(rel) in matches, 'paper artwork in inputs without a matching registered placement: '+rel)
    import subject_view
    if subject_view.applies(p):
        out['subject_view'] = subject_view.decision_record(p,out)
    return out


def prepare(job,p):
    reg=style.catalogue()
    mapping=build(job,p,reg)
    decision=mapping.get('subject_view',{})
    if decision:
        print('Subject decision',decision['decision'],decision['view'],
              'ImageGen suggestions',decision['imagegen_suggestions'],
              'registered assets',len(decision['registered_assets']))
    dst=path(job,MANIFEST)
    dst.parent.mkdir(exist_ok=True,parents=True)
    if mapping.get('composition'):
        c=mapping['composition']
        print('Structure',c['pattern'],c['arrange'],c['verify'],c.get('original',c.get('example','')))
    staged={b.get('preview') for b in mapping['bindings']}
    for key,m in reg[0].items():
        rel='proof/style-sources/'+key+'.png'
        file=path(job,rel)
        if rel not in staged and file.is_file() and style.digest(file)==m['preview']:
            file.unlink()  # Only our own byte-identical staging copy.
    for b in mapping['bindings']:
        if not b.get('preview'):
            print('Style',b['view'],b['id'],b['status'],b['instruction'])
            continue
        to=path(job,b['preview'])
        to.parent.mkdir(exist_ok=True)
        style.copy_once(style.original(reg[0],b['original']),to)
        print('Style',b['view'],b['id'],b['preview'],b['check'])
    for missing in mapping['unmatched']:
        print('Unmatched style',missing['view'],missing['reason'])
    dst.write_text(json.dumps(mapping,indent=2,ensure_ascii=False)+'\n',encoding='utf8')
    return mapping


def lock(job,p):
    registry=style.catalogue()
    lookup=path(job,MANIFEST)
    require(lookup.is_file(),'run workflow.py plan to stage local references')
    expected=build(job,p,registry)
    require(style.load(lookup)==expected,'styles.json is stale. Re-run plan and inspect the new matches')
    digest=cache(style.digest)
    files={MANIFEST:digest(lookup)}
    for name in ('verify_style.py','select_style.py','panel_layout.py','components.py'):
        files['skill/'+name]=digest(ROOT/'scripts'/name)
    files['rules/style-library.md']=digest(ROOT/'references/style-library.md')
    files['rules/style-index.json']=digest(style.INDEX)
    files['rules/journal.json']=digest(ROOT/'assets/journal.json')
    originals={}
    for binding in expected['bindings']:
        card=registry[1][binding['id']]
        name='style-cards/'+card['family']+'.json'
        files['rules/'+name]=digest(ROOT/'references'/name)
        if binding.get('template'):
            m=binding['template']['module']+'.py'
            for mod in [m[:-3],*style.DEPENDENCIES[m[:-3]]]:
                files['skill/'+mod+'.py']=digest(ROOT/'scripts'/(mod+'.py'))
            guide=binding['template']['guide']
            files['rules/'+Path(guide).name]=digest(ROOT/guide)
        preview=binding.get('preview')
        if preview:
            key=binding['original']
            actual=digest(path(job,preview))
            if key not in originals:
                style.original(registry[0],key)  # verifies the preview bytes against the catalogue
                originals[key]=registry[0][key]['preview']
            require(actual==binding['sha256']==originals[key],
                    'preview differs from source: '+key)
            files[preview]=actual
    return files


def rows(job):
    return {b['view']+'/'+b['id']: b for b in style.load(path(job,MANIFEST))['bindings'] if b.get('preview')}


def packet(job):
    out={}
    if rows(job):
        name='proof/style-comparison.pdf'
        out[name]=style.digest(path(job,name))
        out['skill/style_comparison.py']=style.digest(ROOT/'scripts/style_comparison.py')
    return out


def exceptions(job):
    meta=style.load(path(job,MANIFEST))
    items={r['view']+'/'+r['id']:r['instruction'] for r in meta['bindings'] if not r.get('preview')}
    items.update({r['view']+'/'+r.get('id','unmatched'):r['reason'] for r in meta['unmatched']})
    return items


def questions(job):
    """Ask after anonymous reading. Review every exception as well as selected pairs."""
    tests={'style.'+k:('Compare '+b['original']+' with '+b['view']+' in proof/style-comparison.pdf and at print size. '
                        'Name the reference mark, what was retained, the project-specific change and any unresolved gap. '
                        'A borrowed result or lost scientific distinction requires revision. '+b['check'])
            for k,b in rows(job).items()}
    tests.update({'style_gap.'+k:why+' Identify a suitable paper or project file in source, check the substitute '
                  'against that file at print size and explain why the residual risk is acceptable. Require revision for an unresolved mismatch.'
                  for k,why in exceptions(job).items()})
    return tests


def verify_source(job,entry):
    require(entry.get('source') in style.load(path(job,MANIFEST))['evidence_files'],
            'cite an actual project or original file in source for the exception')


def verify_science(job, answers):
    tests=questions(job)
    for key in tests:
        a=answers.get(key,{})
        require(a.get('passed') is True and isinstance(a.get('evidence'),str) and a['evidence'].strip(),
                'missing source-to-project evidence for '+key)
        if key.startswith('style_gap.'):verify_source(job,a)
    unique([answers[k]['evidence'] for k in tests], 'scientific comparison')


def unique(descriptions,kind):
    clean=[re.sub(r'[\W_]+','',s.casefold()) for s in descriptions]
    require(all(clean) and len(set(clean))==len(clean),'give distinct, concrete '+kind+' observations')


def verify_visual(job,report,evidence):
    target=rows(job)
    got=report.get('style_matches',{})
    require(isinstance(got,dict) and set(got)==set(target),'compare each staged pair: '+', '.join(target))
    for key,b in target.items():
        v=got[key]
        evidence(v,'there here retained changed gap')
        require(v.get('original')==b['original'] and v.get('passed') is True,'unresolved pair '+key)
        unique([v['retained'],v['changed'],v['gap']], 'transfer')
    unique([v['retained']+' '+v['changed'] for v in got.values()], 'transfer')
    gaps=report.get('style_exceptions',{})
    needed=exceptions(job)
    require(isinstance(gaps,dict) and set(gaps)==set(needed),'review each uncovered view: '+', '.join(needed))
    for key,item in gaps.items():
        evidence(item,'source here basis risk')
        verify_source(job,item)
        require(item.get('passed') is True,'unresolved style exception '+key)
        unique([item[k] for k in ('here','basis','risk')],'exception')
    unique([item['basis'] for item in gaps.values()],'exception basis')
