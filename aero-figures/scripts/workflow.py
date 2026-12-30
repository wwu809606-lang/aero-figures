"""Offline publication workflow. Run in a dedicated trusted figure job directory."""
from pathlib import Path
import sys, argparse, json, hashlib, shutil, os, tempfile, subprocess, re, math
import fitz
import concept, content_design, visual_review, verify_style, medium
import hierarchy, subfigures, review_cycle, result_styles, layout_check
from audit_pdf import audit
from check_panels import review
from check_review import check

HERE=Path(__file__).resolve().parent
families={'roadmap','method','architecture','mechanism','mixed','plot','field','mesh','statistics'}

def need(condition,msg):
    if not condition: raise ValueError(msg)

def digest(p):
    return hashlib.sha256(p.read_bytes()).hexdigest()

def read(path):
    return json.loads(path.read_text(encoding='utf8'))

def write(path,data):
    path.parent.mkdir(exist_ok=True,parents=True)
    path.write_text(json.dumps(data,indent=2,ensure_ascii=False)+'\n',encoding='utf8')

def require(obj,fields):
    for field in fields.split():
        val=obj.get(field)
        need(isinstance(val,str) and val.strip().lower() not in {'','tbd','todo','...','n/a','pass','yes','ok'},'Explain '+field)

DEFAULTS={'roadmap':'R2','architecture':'A2','mechanism':'P2','method':'F1'}

def a2(p):
    return p.get('style',{}).get('code')=='A2' and selected(p)

def selected(p):
    return p['family'] in DEFAULTS or p['family']=='mixed'

def style_plan(p):
    style=p.get('style',{})
    require(style,'code reference application test')
    family=p['family'] if p['family']!='mixed' else style['primary']
    if family in result_styles.DATA:
        need(style['code'] in result_styles.STYLES or style['code']=='custom','Use a result style or custom')
    else:
        need(family in DEFAULTS,'Identify the primary diagram or result family')
    if family in DEFAULTS and style['code']!=DEFAULTS[family]:
        require(style,'override')
    need(style['reference'] in {ref['file'] for ref in p['references']},'Style needs a staged paper original')
    if family=='roadmap':
        need(p['family']=='roadmap','Plan a study-level route as a roadmap')
        need(p['roadmap']['reference']==style['reference'],'Use one primary roadmap reference')

def style_review(p,r):
    s=r['style']
    require(s,'code location evidence')
    need(s['code']==p['style']['code'] and s['matched'] is True,'Missing independent style match')

def require_pptx(plan):
    need(plan.get('pptx') is True,
         'Set "pptx": true in plan.json. Every new figure needs a title-free PDF and editable PowerPoint.')

def editable(path,plan):
    """Check this output against its own manifest, the staged PNGs and the font policy."""
    import figure_pptx,zipfile,xml.etree.ElementTree as ET
    need(path.is_file() and not path.is_symlink(),'Supply the editable PowerPoint '+path.name)
    sidecar=path.with_name('editability.json')
    need(sidecar.is_file() and not sidecar.is_symlink(),'Write editability.json beside '+path.name)
    manifest=read(sidecar)
    need(isinstance(manifest,list) and len(manifest)==1,'editability.json must be a list of one figure record')
    errors=figure_pptx.check(path,manifest)
    need(not errors,'PowerPoint editability failed: '+str(errors))
    row=manifest[0]
    approved=[digest(path.parent/t['file']) for t in plan.get('illustrations',[])+plan.get('result_images',[])]
    need(sorted(h.lower() for h in row['images'])==sorted(approved),
         'Match editability.json images to every registered PNG placement')
    with zipfile.ZipFile(path) as z:
        slides=[name for name in z.namelist() if re.fullmatch(r'ppt/slides/slide[0-9]+[.]xml',name)]
        need(len(slides)==1,'Supply the standalone single-figure PowerPoint')
        slide=ET.fromstring(z.read(slides[0]))
        parts={n:hashlib.sha256(z.read(n)).hexdigest() for n in z.namelist() if n.startswith('ppt/')}
        media={h for n,h in parts.items() if n.startswith('ppt/media/') and not n.endswith('/')}
        need(media==set(approved),'Only registered images may be separate picture objects')
        need(row['labels'] or row['charts'],'Missing live labels or editable chart')
        for font in slide.findall('.//{*}latin'):
            name=font.get('typeface','')
            need(name.startswith('+') or name=='Times New Roman','Check PPTX typeface '+name)
        return parts

def route_plan(p,keys):
    m=p['roadmap']
    require(m,'brief purpose endpoint reference')
    need(m['reference'] in {r['file'] for r in p['references']},'Locate a primary roadmap exemplar')
    need(isinstance(m['stages'],list) and len(m['stages'])>=2,'Show at least two study stages')
    pos=set()
    for stage in m['stages']:
        require(stage,'key source')
        k=stage['key']
        need(k in keys and k not in pos,'Stages must map to unique essential relations')
        need(stage['source'] in p['inputs'],'Stage evidence must be staged and listed')
        pos.add(k)
    import project_map
    return project_map.topology(m)

def route_review(job,p,v,r):
    blind=job/'proof/first-read.json'
    first=read(blind)
    require(first,'reviewer family purpose sequence handoff endpoint ambiguity')
    need(first['reviewer']==v['reviewer'],'Blind reader and referee differ')
    # A terminology difference is admissible only with an independently recovered study.
    if first['family']!='roadmap':
        need(first['family']=='method','Independent reader identified a different figure type')
        require(first,'family_basis')
        evidence=r.get('route_reading',{})
        need(isinstance(evidence,dict),'Supply blind route evidence')
        require(evidence,'purpose handoff endpoint basis')
        for name in ('purpose','handoff','endpoint'):
            need(evidence[name]==first[name],'Quote the frozen first reading for '+name)
        need(len({evidence[n].strip() for n in ('purpose','handoff','endpoint')})==3,'Distinct route observations required')
        need(evidence.get('study_recovered') is True and r['gates'].get('contribution') is True,'Missing independent route judgement')
        # A prompted answer alone is insufficient. Require the existing bound contrast as well.
        need(content_design.active(p),'Cannot disambiguate an untested study')
    content_design.accept(job,p,v,r)
    need(first['packet_sha256']==v['packet_sha256'] and r['first_read_sha256']==digest(blind),'Unbound first reading')
    for gate in ('purpose','hierarchy','handoffs','endpoint','same_genre'):
        need(r['gates'].get(gate) is True,'Failed roadmap gate '+gate)
    require(r,'route_test')
    route=p['roadmap']
    ends=set(route['sinks'] if 'sinks' in route else [route['sink']])
    need(set(r['endpoints'])==ends,'Review each independent endpoint')
    for obs in r['endpoints'].values():
        require(obs,'location evidence')
        need(obs['shown'] is True,'Missing terminal criterion')
    need(set(r['links'])=={e['key'] for e in p['roadmap']['links']},'Review every handoff')
    for obs in r['links'].values():
        require(obs,'location evidence')
        need(obs['shown'] is True,'Missing visual handoff')

def inputs(job,plan,*,media=None,preflight=None):
    def file(rel):
        p=(job/rel).resolve()
        need(p.is_relative_to(job) and p.is_file() and p.stat().st_size,'Missing or external input '+str(rel))
        return p
    require(plan,'id family question risk layout alternative')
    need(re.fullmatch(r'[A-Za-z0-9_-]+',plan['id']),'Invalid figure id')
    need(plan['family'] in families,'Unknown family')
    w=float(plan['width_mm'])
    need(w>0 and math.isfinite(w),'Invalid width')
    need(plan['layout'].strip()!=plan['alternative'].strip(),'Compare distinct layouts')
    for k in ['references','inputs','relations']:
        need(isinstance(plan[k],list) and plan[k],'Missing '+k)
    if media is None:media=medium.roles(plan)
    files={'plan.json':digest(job/'plan.json'), 'skill/medium.py':digest(HERE/'medium.py')}
    import subject_view
    if subject_view.applies(plan):
        if preflight is None:subject_view.validate(job, plan, media)
        files['skill/subject_view.py']=digest(HERE/'subject_view.py')
        files['rules/subject-view.md']=digest(HERE.parent/'references/subject-view.md')
        files['rules/visual-accuracy.md']=digest(HERE.parent/'references/visual-accuracy.md')
    if content_design.explanatory(plan):
        files.update(concept.validate(job,plan) if preflight is None else preflight)
        files['skill/arrow_ink.py']=digest(HERE/'arrow_ink.py')
        files['skill/concept.py']=digest(HERE/'concept.py')
        files['skill/view_options.py']=digest(HERE/'view_options.py')
        files['rules/inset-selection.md']=digest(HERE.parent/'references/inset-selection.md')
        files['rules/view-options.md']=digest(HERE.parent/'references/view-options.md')
        files['rules/concept-workflow.md']=digest(HERE.parent/'references/concept-workflow.md')
    for rel in plan['inputs']:
        p=file(rel)
        need(p.is_relative_to(job/'inputs'),'Stage drawing inputs under inputs/')
        files[rel]=digest(p)
    for p in (job/'inputs').rglob('*'):
        need(not p.is_symlink(),'No symlink in staged inputs')
        if p.is_file() and '__pycache__' not in p.parts and p.name!='.DS_Store':
            rel=str(p.relative_to(job))
            if rel not in files:
                files[rel]=digest(p)
    for r in plan['references']:
        require(r,'file cite match difference')
        p=file(r['file'])
        need(p.suffix.lower()=='.pdf','Provide a PDF or page extract of the original')
        files[r['file']]=digest(p)
    seen=set()
    for r in plan['relations']:
        require(r,'key input operation output mark test')
        need(r['key'] not in seen,'Duplicate relation')
        seen.add(r['key'])
        need(r['mark'].strip().lower() not in {'text','label','arrow','icon','box','text and arrows','文字','箭头','图标','文字加箭头'},'Name the scientific encoding for '+r['key'])
    if content_design.active(plan):
        files['skill/contributions.py']=digest(HERE/'contributions.py')
        import structure_evidence
        if structure_evidence.applies(plan):
            files['skill/structure_evidence.py']=digest(HERE/'structure_evidence.py')
        content_design.validate(job,plan)
        if content_design.explanatory(plan):
            files['skill/label_audit.py']=digest(HERE/'label_audit.py')
            for guide in ('framework-design.md','hierarchy.md','subfigures.md','engineering-fidelity.md','engineering-examples.md','project-first.md','subpanel-design.md','english-labels.md'):
                files['rules/'+guide]=digest(HERE.parent/'references'/guide)
        files['rules/panel-lessons.md']=digest(HERE.parent/'references/panel-lessons.md')
        files['skill/panel_content.py']=digest(HERE/'panel_content.py')
        files['skill/content_design.py']=digest(HERE/'content_design.py')
        files['rules/scientific-content.md']=digest(HERE.parent/'references/scientific-content.md')
    if "illustrations" in plan or "result_images" in plan:
        import illustrations
        list(illustrations.placements(job,plan,media=media))
        if plan.get('result_images'):
            files['skill/result_crop.py']=digest(HERE/'result_crop.py')
        files['skill/illustrations.py']=digest(HERE/'illustrations.py')
        for item in plan.get('illustrations', []):
            if item.get('tool')=='journal':
                meta=read(job/item['source'])
                note=(job/'caption.txt').read_text()
                need(meta['doi'] in note and meta['license_url'] in note and meta['credit'].strip() in note,
                     'Retain the journal credit with DOI, licence URL and changes in the figure caption')
        files['rules/illustration-workflow.md']=digest(HERE.parent/'references/illustration-workflow.md')
    result_styles.validate(plan,job,require,need)
    if selected(plan):style_plan(plan)
    if 'subfigures' in plan:subfigures.validate(plan,require,need)
    if a2(plan):
        need('hierarchy' in plan,'A2 requires a hierarchy plan. Flat peer boxes cannot establish subsystem ownership.')
        hierarchy.validate(plan['hierarchy'],require,need,{k:files[k] for k in plan['inputs']})
        prior=plan['hierarchy'].get('previous')
        if prior:
            old=file(prior)
            need(old.suffix.lower()=='.pdf' and old.is_relative_to(job/'references'),'Stage the previous PDF under references/')
            files[prior]=digest(old)
    if plan['family']=='roadmap':
        import project_map
        graph=route_plan(plan,seen)
        project_map.validate(job,plan,graph)
        files['skill/project_map.py']=digest(HERE/'project_map.py')
        files['rules/project-first.md']=digest(HERE.parent/'references/project-first.md')
    files.update(verify_style.lock(job,plan))
    concept.separate(job,files)
    return files

def render(page,path,width=1500):
    page.get_pixmap(matrix=fitz.Matrix(width/page.rect.width,width/page.rect.width)).save(path)

def pending_report(job):
    names=('verdict.json','referee.md','visual-review.json','proof/first-read.json','proof/contrast-read.json')
    need(not any((job/n).is_file() for n in names),
         'Preserve the existing review. Archive rejection with revise or use a new job for a new edition.')


def plan_job(job):
    pending_report(job)
    plan=read(job/'plan.json')
    review_cycle.revision_record(job,need)
    import figure_form
    media=medium.roles(plan)
    import subject_view
    subject_view.validate(job, plan, media)
    preflight=concept.validate(job,plan)
    require_pptx(plan)
    figure_form.validate(plan,require,need)
    if content_design.active(plan):
        import panel_content
        panel_content.check(plan)
    need(not selected(plan) or 'subfigures' in plan,'Plan the scientific views in references/subfigures.md')
    import style_comparison
    style_comparison.check_crops(plan)
    verify_style.prepare(job,plan)
    files=inputs(job,plan,media=media,preflight=preflight)
    out=job/'proof'
    out.mkdir(exist_ok=True)
    for i,r in enumerate(plan['references'],1):
        with fitz.open(job/r['file']) as d:
            n=int(r.get('page',1))-1
            need(0<=n<len(d),'Reference page outside document')
            render(d[n],out/f'ref-{i}.png')
    if a2(plan):
        ref=next(r for r in plan['references'] if r['file']==plan['style']['reference'])
        with fitz.open(job/ref['file']) as d:
            write(out/'palette.json',hierarchy.palette(d[int(ref.get('page',1))-1]))
        if plan['hierarchy'].get('previous'):
            with fitz.open(job/plan['hierarchy']['previous']) as d:render(d[0],out/'previous.png')
    from panel_standards import questions
    print('Roles:', ', '.join(questions(plan)), 'Media:', media)
    files.update(reference_digests(job,plan))
    write(out/'plan-lock.json',files)
    print('Review roles:', ', '.join(review_cycle.routes(plan)))
    challenge=review_cycle.decision_check(plan)
    if challenge:print('Before drawing:',challenge)
    print('View:', plan['layout'], '\nAlternative:', plan['alternative'])
    print('Check the distinguishing mark and any lost relationship before styling.')
    print('Plan recorded for',plan['id'],'with',len(plan['relations']),'relations. Inspect reference proofs before drawing.')

def inspect(pdf,out,plan=None,placements=None):
    if plan is None and (pdf.parent/'plan.json').is_file():
        candidate=read(pdf.parent/'plan.json')
        if candidate.get('id')==pdf.stem:
            plan=candidate
            if plan.get('illustrations') or plan.get('result_images'):
                placements=audit(pdf,float(plan['width_mm']),7).get('illustrations',[])
    out.mkdir(exist_ok=True,parents=True)
    with fitz.open(pdf) as doc:
        need(len(doc)==1,'One master page required')
        page=doc[0]
        for name,scale,space in [('colour',2,fitz.csRGB),('gray',4/3,fitz.csGRAY),('small',.85,fitz.csRGB)]:
            page.get_pixmap(matrix=fitz.Matrix(scale,scale),colorspace=space).save(out/(name+'.png'))
        import space_check
        if plan:
            import subject_view
            subject_view.check_print(page, plan)
        layout=layout_check.scan(page)
        if plan and plan.get('family') in ('architecture','method','mechanism','roadmap','mixed'):
            layout['review_levels']=True
            import composition
            if composition.applies(plan):
                layout['composition']=composition.proof(page,plan,pdf)
                print('Review the main route, repeated seams, wording and supporting scale in',out/'layout.json')
            import arrow_ink
            layout['arrow_ink']=ink=arrow_ink.scan(page)
            if ink['flags']:
                print('Inspect',len(ink['flags']),'nonblack arrow candidates in',out/'layout.json')
        layout["spacing"]=space_check.measure(page,plan,placements)
        for key,info in layout['spacing'].get('views',{}).items():
            if info['flags']:
                print('Check frame',key,','.join(info['flags']), 'span %',info['span_pct'],
                      'before review. Preserve the primary path. Fit a supporting frame to its detail before enlarging anything. Check the limiting feature at print width.')
        limits=layout['spacing'].get('limits',{})
        if limits.get('excess'):
            print('Whitespace over limits:',limits['excess'])
        if limits.get('local_review'):
            print('Inspect local blank areas before review.',out/'layout.json')
        type_check=layout['spacing']['type_check']
        unusual=[t['label'] for t in type_check['panel_candidates'] if t['italic'] or t['bold']]
        if unusual:
            print('Check upright regular panel lettering:', ', '.join(unusual), 'in',out/'layout.json')
        grid=layout['spacing'].get('panel_grid')
        if grid and max(grid['column_spread_mm']+grid['row_spread_mm']) > 0:
            print('Check panel alignment (mm):',grid,'in',out/'layout.json')
        if type_check['nonblack']:
            print('Check',type_check['nonblack'],'nonblack or translucent text spans in',out/'layout.json')
        write(out/'layout.json',layout)
        if layout['findings']:
            print('Check',len(layout['findings']),'possible text conflicts in',out/'layout.json')
        prompts=list(review(page))
        boxes=[s['bbox'] for b in page.get_text('dict',flags=0)['blocks'] for ln in b.get('lines',[]) for s in ln['spans'] if s['text'].strip()]
        for box in boxes:page.add_redact_annot(box,fill=False,cross_out=False)
        if boxes:page.apply_redactions(images=0,graphics=0,text=0)
        render(page,out/'structure.png')
        render(page,out/'structure-small.png',430)
        page.get_pixmap(matrix=fitz.Matrix(430/page.rect.width,430/page.rect.width),colorspace=fitz.csGRAY).save(out/'structure-gray.png')
        write(out/'panels.json',dict(findings=prompts,remaining_text=page.get_text().strip(),diagnostic='All live text including mathematical symbols removed in memory. Always check the original too.'))

def main():
    parser=argparse.ArgumentParser(description=__doc__)
    parser.add_argument('stage',choices=['plan','inspect','proof','revise','accept'])
    parser.add_argument('path',type=Path)
    parser.add_argument('--target',choices=sorted(families),help='Requested family, decided before inspecting the candidate')
    a=parser.parse_args()
    p=a.path.resolve()
    if a.stage in ('plan','revise','accept'):
        family=read(p/'plan.json')['family']
        if a.target is not None or family in DEFAULTS or family=='mixed':
            need(a.target==family,'Requested figure type must match the plan. Supply --target from the brief.')
    if a.stage=='inspect':inspect(p,p.parent/(p.stem+'-inspection'))
    elif a.stage=='plan':plan_job(p)
    elif a.stage=='proof':proof(p)
    elif a.stage=='revise':
        plan=read(p/'plan.json')
        pdf=p/(plan['id']+'.pdf')
        packet=p/'proof/packet.json'
        need(read(packet)==bundle(p,plan,pdf),'Archive the reviewed version before editing')
        archive=p/'review-history'/digest(packet)
        review_cycle.revise(p,plan,pdf,need,require)
        shutil.copy2(p/'editability.json',archive/'editability.json')
    else:accept(p)

def reference_digests(job,p):
    return {f'proof/ref-{i+1}.png': digest(job/f'proof/ref-{i+1}.png')
            for i in range(len(p['references']))}

def locked_files(job,p):
    review_cycle.revision_record(job,need)
    files=inputs(job,p)
    files.update(reference_digests(job,p))
    need(files==read(job/'proof/plan-lock.json'),'Plan, references or inputs changed. Repeat plan and proof.')
    return files

def locked(job):
    p=read(job/'plan.json')
    require_pptx(p)
    locked_files(job,p)
    return p,job/(p['id']+'.pdf')

def bundle(job,p,pdf):
    out=job/'proof'
    require_pptx(p)
    need(read(job/'plan.json')==p,'Plan changed during the current action')
    files=locked_files(job,p)
    files.update(verify_style.packet(job))
    import composition
    if composition.applies(p):
        files['skill/composition.py']=digest(HERE/'composition.py')
        files['skill/compare_layouts.py']=digest(HERE/'compare_layouts.py')
        files['rules/framework-design.md']=digest(HERE.parent/'references/framework-design.md')
        with fitz.open(pdf) as pages:
            need(read(out/'layout.json').get('composition')==composition.proof(pages[0],p,pdf),
                 'Missing or stale framework composition diagnostics. Repeat proof.')
    if content_design.explanatory(p):
        files['proof/comparison.pdf']=digest(out/'comparison.pdf')
        for name in ('compare_originals.py','visual_review.py'):
            files['skill/'+name]=digest(HERE/name)
        files['rules/visual-review.md']=digest(HERE.parent/'references/visual-review.md')
    if content_design.active(p):
        content_design.check_probe(p,read(out/'contrast.json'))
        files['proof/contrast.json']=digest(out/'contrast.json')
    if 'figure_form' in p:
        import figure_form
        figure_form.validate(p,require,need)
        files['skill/figure_form.py']=digest(HERE/'figure_form.py')
        files['rules/figure-forms.json']=digest(figure_form.FORMS)
    for path in [pdf,job/'caption.txt',job/'draw.py',out/'audit.json',out/'rebuild.json',out/'panels.json',out/'plan-lock.json',*[out/(k+'.png') for k in ['colour','gray','small','structure']]]:
        files[str(path.relative_to(job))]=digest(path)
    slide=pdf.with_suffix('.pptx')
    files[slide.name]=digest(slide)
    files['editability.json']=digest(job/'editability.json')
    files['skill/figure_pptx.py']=digest(HERE/'figure_pptx.py')
    for name in ('slide.pdf','pptx-audit.json','pptx.png'):
        files['proof/'+name]=digest(out/name)
    report=read(out/'pptx-audit.json')
    check_slide(report,files[slide.name],files['proof/slide.pdf'],files['proof/pptx.png'])
    need(report.get('editability_sha256')==files['editability.json']
         and report.get('checker_sha256')==files['skill/figure_pptx.py'],
         'Editability manifest or PowerPoint checker changed. Repeat proof.')
    rebuild=read(out/'rebuild.json')
    copy_hash=rebuild.get('pptx_isolated_sha256')
    need(read(out/'audit.json').get('sha256')==rebuild.get('master')==files[pdf.name]
         and isinstance(copy_hash,str) and re.fullmatch('[0-9a-f]{64}',copy_hash)
         and rebuild.get('pptx_same_bytes') is (copy_hash==files[slide.name])
         and rebuild.get('pptx_sha256')==files[slide.name] and rebuild.get('pptx_same_parts') is True
         and rebuild.get('editability_sha256')==rebuild.get('editability_isolated_sha256')==files['editability.json'],
         'Rebuild does not match the current PDF, PowerPoint or editability.json')
    if a2(p):
        extra=['structure-small.png','structure-gray.png','palette.json','nesting.json']
        if p['hierarchy'].get('previous'):extra.append('previous.png')

        for name in extra:files['proof/'+name]=digest(out/name)
        for name in ('workflow.py','hierarchy.py'):files['skill/'+name]=digest(HERE/name)
    if 'subfigures' in p:
        files['proof/lettering.json']=digest(out/'lettering.json')
        files['proof/panel-proof.pdf']=digest(out/'panel-proof.pdf')
        files['skill/subfigures.py']=digest(HERE/'subfigures.py')
        for view in subfigures.selected(p):
            name='view-'+view['key']+'.png'
            files['proof/'+name]=digest(out/name)
    for rel in ['structure-small.png','structure-gray.png','rubric.json','layout.json']:
        files['proof/'+rel]=digest(out/rel)
    if any(result_styles.entries(p)):
        files['rules/result-styles.json']=digest(HERE.parent/'references/result-styles.json')
        files['skill/result_styles.py']=digest(HERE/'result_styles.py')
    if (job/'recheck.json').exists():files['recheck.json']=digest(job/'recheck.json')
    for name in ['workflow.py','review_cycle.py','review_brief.py','blind_read.py','check_review.py','panel_standards.py','audit_pdf.py','explanation_check.py','check_panels.py','style_comparison.py','verify_comparison.py']:
        files['skill/'+name]=digest(HERE/name)
    for name in ['review-cycle.md','referee.md','acceptance.md']:
        files['rules/'+name]=digest(HERE.parent/'references'/name)
    for name in ['aero_style.py','layout_check.py','space_check.py']:
        files['skill/'+name]=digest(HERE/name)
    for name in review_cycle.guides(p):
        files['rules/'+name]=digest(HERE.parent/'references'/name)
    return files

def check_slide(report,source,export,preview):
    pages=report.get('files',[])
    need(report.get('passed') is True and report.get('pptx_sha256')==source
         and report.get('preview_sha256')==preview and len(pages)==1
         and pages[0].get('passed') is True and pages[0].get('sha256')==export,
         'Slide export, preview, audit or PowerPoint differs from the reviewed set')

def slide_proof(job,p,pdf):
    out=job/'proof'
    slide=pdf.with_suffix('.pptx')
    hashes=dict(pptx_sha256=digest(slide),editability_sha256=digest(job/'editability.json'),
                checker_sha256=digest(HERE/'figure_pptx.py'))
    parts=editable(slide,p)
    export=out/'slide.pdf'
    need(export.is_file(),'Export the actual standalone PPTX to proof/slide.pdf')
    result=audit(export,float(p['width_mm']),7,context=(job,p))
    need(result['passed'],'Slide export failed audit: '+str(result['errors']))
    with fitz.open(export) as doc:render(doc[0],out/'pptx.png')
    write(out/'pptx-audit.json',dict(passed=True,files=[result],preview_sha256=digest(out/'pptx.png'),**hashes))
    return parts

def proof(job):
    pending_report(job)
    p,pdf=locked(job)
    out=job/'proof'
    need((job/'caption.txt').read_text().strip(),'Missing caption')
    need((job/'draw.py').read_text().strip(),'Missing drawing source')
    review_cycle.before_review(job,p,pdf,need)
    medium.inspect_source(job,p)
    result=audit(pdf,float(p['width_mm']),7)
    result['file']=pdf.name
    write(out/'audit.json',result)
    need(result['passed'],str(result['errors']))
    inspect(pdf,out,p,result.get('illustrations',[]))
    import space_check
    space_check.enforce(read(out/"layout.json")["spacing"],p,need)
    if 'subfigures' in p:
        with fitz.open(pdf) as doc:
            write(out/'lettering.json',subfigures.lettering(doc[0],(job/'caption.txt').read_text(),p,need,require))
            subfigures.proof(doc[0],p,out)
    if a2(p):
        with fitz.open(pdf) as doc:write(out/'nesting.json',hierarchy.nesting(doc[0],p['hierarchy']))
        need(not read(out/'panels.json')['remaining_text'],'Incomplete text removal')
    parts=slide_proof(job,p,pdf)
    with tempfile.TemporaryDirectory() as td:
        temp=Path(td)
        shutil.copytree(job/'inputs',temp/'inputs',ignore=shutil.ignore_patterns('__pycache__','.DS_Store'))
        shutil.copy(job/'plan.json',temp/'plan.json')
        shutil.copy(job/'draw.py',temp)
        shutil.copy(HERE/'aero_style.py',temp)
        env={k:v for k,v in os.environ.items() if k not in {'OUTPUT','AERO_SCRIPTS','PYTHONPATH','RECOLOUR'}}
        env.update(MPLBACKEND='Agg',PYTHONPATH=str(temp))
        subprocess.run([sys.executable,'-B','draw.py'],cwd=temp,env=env,timeout=600,check=True)
        rebuilt=temp/pdf.name
        identical=digest(rebuilt)==result['sha256']
        need(digest(pdf)==result['sha256'],'Master changed during rebuild')
        if not identical:
            need(audit(rebuilt,float(p['width_mm']),7)['passed'],'Rebuilt PDF failed audit')
            with fitz.open(pdf) as a,fitz.open(rebuilt) as b:
                need(a[0].rect==b[0].rect and a[0].get_text('words')==b[0].get_text('words'),'Rebuilt geometry or text differs')
                for scale in (1,2):
                    m=fitz.Matrix(scale,scale)
                    need(a[0].get_pixmap(matrix=m).samples==b[0].get_pixmap(matrix=m).samples,'Rebuilt render differs')
        report=dict(master=result['sha256'],isolated=digest(rebuilt),same_bytes=identical,same_words_and_renders=True)
        src=pdf.with_suffix('.pptx')
        copy=rebuilt.with_suffix('.pptx')
        need(parts==editable(copy,p),'Rebuilt PowerPoint slide or objects changed')
        original_manifest=digest(job/'editability.json')
        rebuilt_manifest=digest(temp/'editability.json')
        need(original_manifest==rebuilt_manifest,'Rebuilt editability.json differs')
        source_hash,copy_hash=digest(src),digest(copy)
        report.update(pptx_sha256=source_hash,pptx_isolated_sha256=copy_hash,
                      pptx_same_bytes=source_hash==copy_hash,pptx_same_parts=True,
                      editability_sha256=original_manifest,editability_isolated_sha256=rebuilt_manifest)
        write(out/'rebuild.json',report)
    if content_design.active(p):
        write(out/'contrast.json',content_design.make_probe(p))
        print('Freeze first-read.json, then send contrast.json alone. Freeze contrast-read.json before the full job.')
    else:
        (out/'contrast.json').unlink(missing_ok=True)
    if content_design.explanatory(p):
        import compare_originals
        compare_originals.build(job,p,pdf)
        import verify_comparison
        verify_comparison.job_check(job)
        print('Also stage an independent score-blind review using visual_review.py JOB NEW_DIR.')
    if verify_style.rows(job):
        import style_comparison
        style_comparison.build(job,p,pdf)
        style_comparison.verify(job,p,pdf)
    write(out/'rubric.json',review_cycle.rubric(job,p))
    write(out/'packet.json',bundle(job,p,pdf))
    print('Check thumbnail, spacing flags and same-width comparison before dispatch. Use blind_read.py and review_brief.py per review-cycle.md.')
    print('Candidate ready for independent review. Packet SHA-256:',digest(out/'packet.json'))

def science_check(job):
    p=read(job/'plan.json')
    pdf=job/(p['id']+'.pdf')
    path=job/'proof/packet.json'
    need(read(path)==bundle(job,p,pdf),'Stale packet. Repeat proof and independent review.')
    editable(pdf.with_suffix('.pptx'),p)
    import space_check
    with fitz.open(pdf) as doc:
        stats=space_check.measure(doc[0],p,read(job/'proof/audit.json').get('illustrations',[]))
    space_check.enforce(stats,p,need)
    need(stats==read(job/'proof/layout.json')['spacing'],'Spacing report differs from final PDF')
    need((job/'referee.md').read_text(encoding='utf8').strip(),'Missing independent review notes')
    need(read(job/'proof/audit.json')['passed'] is True,'Technical audit failed')
    need(read(job/'proof/rebuild.json')['same_words_and_renders'] is True,'Rebuild failed')
    verdict=read(job/'verdict.json')
    errors=check(verdict,[pdf])
    need(not errors,'; '.join(errors))
    need(verdict['packet_sha256']==digest(path),'The reviewer saw a different packet')
    r=verdict['figures'][0]
    review_cycle.first_read(job,verdict,need,require)
    if p['family']!='roadmap':content_design.accept(job,p,verdict,r)
    for gate in ['science','representation','same_task','appearance','source']:
        need(r['gates'].get(gate) is True,'Failed review gate '+gate)
    require(r,'structure_reading limitation')
    need(set(r['observations'])=={rel['key'] for rel in p['relations']},'Missing or extra observation')
    for k,v in r['observations'].items():
        require(v,'location evidence')
        need(v['shown'] is True,'Essential relation not shown: '+k)
    if read(job/'proof/panels.json')['findings']:require(r,'fill_justification')
    if selected(p) or p.get('style',{}).get('code') in result_styles.STYLES:style_review(p,r)
    if "subfigures" in p:subfigures.referee(p,r,need,require)
    if a2(p):hierarchy.referee(job,p,verdict,r,read,digest,require,need)
    need(r.get('pptx_sha256')==digest(pdf.with_suffix('.pptx')),'PowerPoint not independently verified')
    if p['family']=='roadmap':route_review(job,p,verdict,r)
    if selected(p):
        require(r,'substitution_test')
        need(r['operation_visible'] is True,'Operation cannot be localized')
    review_cycle.assess(job,p,r,need,require)
    visual_review.verify_exemplars(p,r)
    return p,pdf,verdict

def accept(job):
    p,pdf,verdict=science_check(job)
    visual=visual_review.verify(job,p,pdf,verdict['reviewer'],accepting=True)
    if visual:
        concept.validate(job,p,(verdict['reviewer'],visual['reviewer']))
        print('Independent visual check passed by',visual['reviewer'])
    print('PASS',p['id'],digest(pdf),'reviewer',verdict['reviewer'])

if __name__=='__main__':
    try:main()
    except (OSError,ValueError,KeyError,TypeError,AttributeError,RuntimeError,subprocess.SubprocessError) as err:
        raise SystemExit('BLOCKED: '+str(err))
