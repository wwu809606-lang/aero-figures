"""Per-family evidence required from a separate reviewer. Never creates a verdict."""
from pathlib import Path
import shutil,json,hashlib
import result_styles, content_design, label_audit, visual_review, panel_standards
TESTS={
'roadmap':{
'route':'Trace a problem through named research stages to a proposed or completed test. Distinguish one algorithm cycle from the study. Check the start, branch roles and every endpoint without stage numbers. Can the operation and controls be recovered from short phrases without deciphering every chart?',
'transfer':'Pick a concrete work product at each handoff. Check its origin, recipient and use. Check branches, feedback and time order against the actual protocol.'},
'architecture':{
'ownership':'Read small colour and grey views without text first. Distinguish shared components, independent designs, nested subsystems and actual inputs from context. Can paired halves be mistaken for one object? Reject decorative cards and unexplained fills.',
'decision':'Follow one real input through the distinguishing interface or operation to the output. Check signs, states, alternative paths, prediction versus realized response, and whether an omitted source changes the interpretation.'},
'mechanism':{
'physics':'Identify the physical driver, geometry, direction, intermediate response and consequence. Test the strongest competing explanation. Is the causal link supported or explicitly hypothetical?',
'geometry':'Check orientation, handedness, boundaries and relevant regime. Distinguish streamline, pathline, vector and annotation. A decorative vortex or a flow direction contradicted by the field fails.'},
'method':{
'operator':'Trace an actual sample before and after the operation. Could another algorithm replace the label and leave everything intact? Inspect the distinguishing intermediate object.',
'validation':'Trace the reference or control separately. Check calibration, training, inference and validation roles when present. Detect leakage, unsupported extrapolation or a validation result drawn as an input.'},
'plot':{
'geometry':'Measure plotted marks in the rendered file against source values. Check origin, signs, bar heights, offsets, extrema, scales and any sum. Floating steps must join the preceding total. Confirm negative increments meet the correct datum.',
'comparison':'Verify the actual comparison, controls, common denominator and direction. Distinguish separate designs from before and after optimization. Quantitative plots need legible units and scales. Embedded conceptual comparisons can omit numbers but must preserve the claimed geometry.'},
'statistics':{
'units':'Identify the independent sampling unit, denominator, replicates, exclusions and any pairing. Detect pseudo-replication and selection effects.',
'uncertainty':'Recompute a representative summary and interval from the records. Identify spread versus estimation uncertainty, sample support, missingness and the strongest conflicting result. Limit causal or population claims.'},
'field':{
'provenance':'Trace a plotted location to the raw variable, case, time or average, reference frame, slice and mask. Distinguish simulated, measured and reconstructed fields. Check how much of the field the method actually receives.',
'mapping':'Verify extrema, signs, coordinates, sampling resolution, interpolation, clipping, shared limits and grey cues. A spanwise projection cannot be passed off as surface pressure. Check whether legends support the declared use.'},
'mesh':{
'domain':'Locate geometry, boundaries, outward normals, symmetry planes, domain extent and scale. Trace the mesh or schematic to the correct configuration. Check one cross-object dimension ratio in a scaled section if available. Do not measure schematic boundaries or infer spacings from a locator.',
'resolution':'Inspect one near-wall layer and one transition, wake or refinement feature when applicable. Check topology, true spacing and inset orientation. Distinguish mesh appearance from convergence evidence.'},
'mixed':{
'purpose':'Read the dominant question and identify the role of each panel. Check that every secondary task has been reviewed under its own family.',
'alignment':'Follow a common case across panels. Check shared identifiers, orientation, chronology, normalization and uncertainty. Reject comparisons across mismatched operating points presented as matched.'}}
def routes(p):
    kinds=[p['family']]
    if kinds[0]=='mixed':kinds.append(p['style']['primary'])
    for view in p.get('subfigures',[]):
        if view.get('use'):
            name=view['kind']
            if name in ('field','mesh','statistics','plot'):kinds.append(name)
            if name=='domain':kinds.append('mesh')
            if name in ('comparison','polar','trajectory','curve','response_surface'):kinds.append('plot')
    for style in result_styles.entries(p):kinds.extend(result_styles.families(style))
    more=p.get('review_families',[])
    if not isinstance(more,list) or any(k not in TESTS for k in more):raise ValueError('Invalid review_families')
    return list(dict.fromkeys(kinds+more))

GUIDES={'plot':'measurement-views.md','field':'flow-fields.md','mesh':'mesh-views.md',
        'statistics':'statistical-results.md','mixed':'combined-results.md'}


DECISIONS = {
    'plot': 'Recover a decisive observation at its true coordinate. For multiple series, check shared and unmatched observations and whether a difference view is necessary.',
    'field': 'Distinguish within-run change from an independent control. Can a claimed event be matched to its actual frame?',
    'mesh': 'Recover a disputed station or spacing. Would projection hide a face or suggest physical cells from reference points?',
    'statistics': 'Is the target location, spread or exceedance? Check a tail observation and its denominator after zooming.',
    'mixed': 'Trace the same case or event across views. Which secondary view could be removed without losing the answer?'
}


def surface(p):
    return any(v.get('use') and v['kind']=='response_surface' for v in p.get('subfigures',[]))


def decision_check(p):
    roles=routes(p)
    if not result_styles.DATA.intersection(roles):
        return ''
    prompts=[DECISIONS[r] for r in roles if r in DECISIONS]
    if surface(p):
        prompts.append('Check the sampled domain, missing regions and any linked response at the selected coordinates. For optima, distinguish fixed controls from re-optimization.')
    return ' '.join([
        'Compare the original task in the brief with the proposed question:', p.get('question',''),
        'At print width, identify the mark and condition that settle it. Reject silent changes of comparison.',
        'Use only relevant probes.', *prompts])


def guides(p):
    kinds=routes(p)
    shared=['composition.md','colour-space.md','panel-standards.md','panel-sources.md']
    if content_design.explanatory(p): shared.extend(['transfer-tests.md','contributions.md'])
    if content_design.explanatory(p):
        shared.extend(['engineering-fidelity.md','engineering-examples.md','project-first.md','subpanel-design.md','english-labels.md'])
    if content_design.explanatory(p) or p.get('illustrations'):
        shared.append('illustration-workflow.md')
    if not set(kinds) & result_styles.DATA:return shared
    if surface(p) and 'mixed' not in kinds:kinds.append('mixed')
    return shared+['results.md']+[GUIDES[f] for f in kinds if f in GUIDES]


def revision_record(job,need):
    root=job/'review-history'
    path=job/'recheck.json'
    if not root.is_dir():
        need(not path.exists(),'Revision history missing for recheck.json')
        return None
    last=root/'last.json'
    if not last.exists() and not any(root.iterdir()) and not path.exists():
        return None
    need(last.is_file() and path.is_file(),'Restore the archived revision index and recheck.json')
    entry=json.loads(last.read_text())
    need(sha(path)==entry['sha256'],'Changed revision record. Restore the archived repairs.')
    old=json.loads(path.read_text())
    packet=entry['packet']
    need(packet==old['packet'] and len(packet)==64 and set(packet)<=set('0123456789abcdef'),
         'Invalid revision pointer')
    need(sha(root/packet/'proof/packet.json')==packet,'Changed archived packet')
    return old


def before_review(job,p,pdf,need):
    old=revision_record(job,need)
    if old:
        need(any(sha(job/n)!=v for n,v in old['candidate'].items() if (job/n).is_file()),
             'Unchanged candidate after rejection')
        visual_review.require_visible_change(job,pdf,old)


def first_read(job,verdict,need,require):
    import blind_read
    blind_read.verify_if_present(job)
    path=job/'proof/first-read.json'
    first=json.loads(path.read_text())
    require(first,'reviewer thumbnail ownership trace family family_basis purpose sequence handoff endpoint ambiguity')
    need(first['reviewer']==verdict['reviewer'],'Reviewer differs from first reader')
    need(first.get('packet_sha256')==verdict['packet_sha256'],'First reading belongs to another packet')
    need(verdict['figures'][0].get('first_read_sha256')==sha(path),'First reading changed or not linked')


def rubric(job,p):
    keys={f+'.'+k:t for f in routes(p) for k,t in TESTS[f].items()}
    keys.update(result_styles.questions(p))
    keys.update(panel_standards.questions(p))
    import verify_style
    import contributions
    keys.update(contributions.questions(p))
    import subject_view
    keys.update(subject_view.questions(p))
    import structure_evidence
    keys.update(structure_evidence.questions(p))
    keys.update(verify_style.questions(job))
    for i,group in enumerate(p.get('shared_crops',[])):
        keys['crop.overlap.'+str(i)]=('Check distinct contributions and registration of '+', '.join(group['views'])+
             ' against the shared crop and its justification. '+group['reason'])
    keys['reading.dark_ink']=('Inspect the rendered series, fills, keys and illustrative art. Use black or dark saturated ink on white or transparent paper, including reused assets. '
                              'Reject pale decoration and washed-out marks. White negative space, antialiasing and the appearance of cited originals are excluded. '
                              'Verify legibility of the darkest marks, preserving quantitative limits. Check explanatory arrowheads and shafts for pure black, independent of region tints. Preserve quantitative keys and explicit user choices.')
    if content_design.explanatory(p) or p.get('illustrations'):
        keys['reading.medium']=(
            'Check each medium against the placed subject, actual per-view source, prompt and draw.py including helpers. '
            'Reject procedural pictorial artwork. For formal notation verify exact symbols, construction rule and probe. A relation permits only layout. '
            'For exact data identify the quantity actually read and its calibration. Verify journal or ImageGen provenance.')
    for i,item in enumerate(p.get('illustrations',[]),1):
        keys['illustration.'+str(i)]=(
            'Compare '+item['file']+' with '+item.get('project_source',item.get('reference',''))+', the original project record, prompt and placed view '+item['view']+
            '. Verify '+item['verify']+'. Check print detail, invented features, baked-in text, misleading colour, '
            'source disclosure and the editable overlays. Return unsupported or ornamental art for revision.')
        if item.get('tool')=='journal':
            keys['illustration.'+str(i)]=(
                'Check the original journal provenance in '+item['source']+', including permission, original figure, '
                'caption attribution, valid changes and whether the original can serve this exact role. '
                'Compare the source component, the actual project record and the placed view '+item['view']+
                '. Verify '+item['verify']+'. Reject reference data recast as project data and discrepancies in projection.')
    extra = {}
    if content_design.active(p):
        keys['content.claim']='Compare the actual user request with both alternatives and the unprompted reading. Keep the nearest credible alternative, controlling other stages. Reject a trivial rival, a title-only difference or a narrower surrogate question even when the reader picked the intended letter.'
        for k in p['content']['focus']:
            keys['content.view.'+k]='Locate the object and relation on the printed page. Cite the project passage and what the rival would change. Cover the detail. Which mistaken reading becomes possible? Would the competing view in the plan be stronger?'
    if content_design.explanatory(p):
        keys['reading.correspondence']=(
            'Swap two roles, inputs, cases or destinations mentally while keeping the typography fixed. Track identity across every fork and join. '
            'Test the most plausible false association even if the global contrast was correct. For one path test a wrong input or output. '
            'In this check add distinct string fields swap (wrong correspondence), cue (actual visible safeguard), consequence (changed inference). '
            'If only the caption or the author plan resolves an essential swap, require revision.')
        keys['reading.symbols']=(
            'Trace a consequential mark from its first use through a repeated or adjacent view to the key or caption. '
            'Check meaning, orientation, endpoints, units and grouping at final size. Challenge the strongest competing interpretation. '
            'If there are no symbols, test a spatial or colour cue. Reject contradictory, ambiguous or orphaned marks.')
        keys['reading.prominence']=(
            'Compare the strongest visible mark at thumbnail size with the intended first comparison. Cover a repeated element or heading. If it adds no distinct reading, ask whether it can be merged. '
            'Name the detail protected or obscured by its size, contrast or repetition. Test the same feature on the paper reference. '
            'Require revision if foreground decoration or avoidable repetition displaces the central evidence.')
        if p.get('illustrations'):
            keys['reading.landmark']=(
                'Identify the most consequential direction, symmetry, ordering or placement in the placed artwork. Verify it against the source. '
                'For claimed geometric relationships measure the rendered landmark when the projection supports measurement. Otherwise test a qualitative invariant. '
                'Never infer a real length from an unscaled sketch. Specify the landmark, expected relation and observation in evidence. '
                'A prompt, file hash or disclaimer cannot repair a contrary drawing.')
        keys['reading.local']=(
            'Choose a consequential local relation independent of the global contrast. Read the actual project source beyond the plan. '
            'Name a plausible alternative operation and the visible detail that rules it out. Check which objects compete, move together or change identity. '
            'Trace the connection to an adjacent view where applicable. If both readings fit the labelled detail, require revision even after a correct global reading.')
        pdf=job/(p.get('id',job.name)+'.pdf')
        if pdf.is_file():
            audit=label_audit.report(pdf,p)
            extra['label_report']=audit
            keys['reading.language']=(
                'Review consequential wording against the staged sources, including cues in label_report. Test the actual grouping, nearest mark, reference set and scope. '
                'Give a specific possible misreading and what rules it out. If no wording, inspect visual semantics instead.')
            if p.get('inputs') and any(any(c.isalpha() for c in line['text']) for page in audit['pages'] for line in page['lines']):
                extra['label_source_required']=True
                keys['reading.language']+=(
                    ' In this check add label (one exact PDF line or cue text from label_report for the highest-risk term), '
                    'source (exact plan.inputs path) and locator (specific passage, record or field). Explain the full phrase in evidence.')
        keys['reading.fidelity']=('Identify the weakest engineering view at print size. Trace its landmark or exact operation from the actual file version through the construction to its appearance. What would a generic replacement lose? Reject a stock icon standing in for the object, an invented field, a distorted feature or false detail link. Keep meaningful simple geometry. Check each depiction in the per-view source and visual observations.')
        keys['reading.expansion']=(
            'From the project independently propose the strongest omitted explanation. Locate a visible cue that covers it or require repair. '
            'If only abstract interfaces survive, test whether a physical example or internal construction would change the reading. '
            'Follow the most consequential detail back to the overview and distinguish a locator from a scientific transfer.')
        for k,support in p['figure_form'].get('supporting_views',{}).items():
            d=p['figure_form']['panel_choices'][k].get('depiction',{})
            if d.get('link') in ('crop','registered'):
                keys['registration.'+k]='Check the actual specimen, version, slice, orientation, common point and extent against parent '+support['parent']+'. Identify the source selectors. Verify exact scaling or a clearly schematic locator.'
    if p.get('figure_form'):
        keys['reading.form']='Compare the source information and style with the completed project form. Find the most important claim that can be read without the caption and test it against the stated evidence and omissions.'
    if p['family']=='roadmap':
        keys['reading.project']='Trace each terminal decision back through its evidence and trace a real object forward. For each link verify both source excerpts, identity or conversion, version and use. Challenge any implied transfer between parallel studies. Check comparison unit, controls, permissions, hidden truth and status. Reject an unsourced join or an unsupported completed claim.'
        keys['reading.scope']='Reject experimental results, computed outcomes, performance traces, selected point values, rankings and success encodings. Inspect setup, operations, inputs and criterion only. Do not ask the author to restore data charts.'
    keys['reading.identifiers']=('Check headings, keys, insets and slides for internal record codes. Inspect identifier_candidates in audit.json. Require removal of private labels. Distinguish essential measurement values and manuscript panel letters from tracking codes.')
    if p.get('subfigures'):
        keys['reading.panels']=('After the first read, inspect panel-proof.pdf at actual size. '
            'Identify the least legible feature and its scientific role. Test identity without colour, '
            'projection, local whitespace, empty icons and competing emphasis. Check the labelled '
            'copy for scales and evidence. Report a specific observation for each view in visual_check.')
    layout=job/'proof/layout.json'
    if layout.exists():
        report=json.loads(layout.read_text())
        findings=report['findings']
        ink=report.get('arrow_ink',{})
        if ink.get('flags'):
            keys['layout.arrow_ink']=f"Resolve all {len(ink['flags'])} flagged positions in layout.json. Group by cause. Reject nonblack ordinary arrows unless explicitly requested. Identify false matches and evidence encodings."

        if 'spacing' in report:
            challenge=decision_check(p)
            if challenge:keys['reading.decision']=challenge
            limits=report['spacing'].get('limits',{})
            for gap, location in limits.get('excess',{}).items():
                keys['spacing.'+gap]=(f'Inspect this excess at {location}. Check the specific protected '
                    f'quantity or placement reason: {p.get("space_exceptions",{}).get(gap)}. '
                    'Require revision unless closing the gap would lose necessary information or placement.')
            if limits.get('local_review'):
                keys['spacing.local']='Find the largest internal blank region. Could adjacent content expand or axes tighten without losing scientific information? Require revision for avoidable slack. Check the PDF rather than approving by percentage.'
            keys['reading.colour_space']=('Check black text, axes and single-series strokes against layout.json and the PDF. Inspect any nonblack text overrides. Verify upright regular panel letters and locator references in the PDF, including bare letters. Distinguish them from mathematical variables. For panel grids, compare column edges, gutters, baselines and shared datums in the PDF and structure view. Use spacing.panel_grid when present, excluding inset references. What distinction needs colour? Identify the first visual emphasis in colour and grey. Check case and sign consistency. Inspect the largest apparent gap at actual width against layout.json. Does it protect a reading or waste space? Check nearby labels, preserved geometry and the smallest useful mark. Compare the prior version when supplied. A percentage alone is not evidence of improvement.')
        if findings:
            keys['layout.contacts']=f"Inspect all {len(findings)} groups in proof/layout.json in the PDF, including adjacent labels and print-size grey. Identify IDs, visible interference or safe clearances. Group repeated contacts by reason. Return obscured values, units or symbols for revision."
    keys['reading.evidence']=('Compare the first reading with the question. Test a competing interpretation on the rendered marks. Recover one relation across objects, views or encodings where possible. Give expected and observed evidence. Which view would better separate the alternatives? Identify a strength to retain and a gap to the reference, distinguishing missing data from a weak design.')
    path=job/'recheck.json'
    retry=json.loads(path.read_text()) if path.is_file() else {}
    if retry:
        for i,item in enumerate(retry['issues'],1):
            keys['recheck.'+str(i)]='Verify the repair against the new source and rendering. '+json.dumps(item,ensure_ascii=False)
    if content_design.explanatory(p):
        extra['score_evidence']='Every 4/4 needs its own exemplar in the figure row per references/visual-review.md. Inspect proof/comparison.pdf. A separate reviewer has an independent visual veto.'
    return dict(tests=keys,**extra,prior_packet=retry.get('packet'),instructions='Record evidence for each test in the figure row under checks. Read references/review-cycle.md and referee.md. Check added panels even if routing missed one. Never edit the figure.')

def assess(job,p,row,need,require):
    spec=rubric(job,p)
    need(json.loads((job/'proof/rubric.json').read_text())==spec,'Regenerate review questions')
    answers=row['checks']
    need(set(answers)==set(spec['tests']),'Missing or extra family checks')
    for key,answer in answers.items():
        require(answer,'location evidence')
        need(answer['passed'] is True,'Failed '+key)
    if 'reading.genre' in answers:
        import contributions
        reader=json.loads((job/'proof/first-read.json').read_text())
        contributions.check_genre(p,reader,answers)
    panel_standards.distinct(answers)
    import verify_style
    verify_style.verify_science(job,answers)
    if 'reading.correspondence' in answers:
        swap=answers['reading.correspondence']
        require(swap,'swap cue consequence')
        need(len({content_design.norm(swap[k]) for k in ('swap','cue','consequence')})==3,
             'Give the wrong correspondence, its visible safeguard and changed inference separately')
        need(content_design.norm(swap['evidence'])!=content_design.norm(answers['reading.prominence']['evidence']),
             'Give separate evidence for correspondence and prominence')
    if 'label_source_required' in spec:
        label_audit.check(answers['reading.language'],spec['label_report'],p,need,require)
    need(isinstance(row['issues'],list),'List issues, use an empty list only if none')
    for issue in row['issues']:
        require(issue,'location problem change retest')
        need(issue['severity']=='optional','Unresolved revision')
    if spec['prior_packet']:
        old=json.loads((job/'recheck.json').read_text())
        need(visual_review.identity(json.loads((job/'verdict.json').read_text())['reviewer']) not in visual_review.previous(job),'New independent reader required after revision')
        need(any(sha(job/n)!=v for n,v in old['candidate'].items() if (job/n).is_file()),'Unchanged candidate after rejection')
        visual_review.require_visible_change(job,job/(p['id']+'.pdf'),old)

def sha(f):return hashlib.sha256(f.read_bytes()).hexdigest()

def carry_pending(prior, row, visual=None):
    """Retain every unresolved issue. Passed checks still live with their evidence in the archive."""
    checks=row.get('checks') or {}
    for i,item in enumerate(prior.get('issues',[]),1):
        name='recheck.'+str(i)
        if item.get('origin')=='visual':
            if not (visual and visual.get('verdict')=='pass' and
                    visual.get('repairs',{}).get(name,{}).get('passed') is True):
                yield item
                continue
        answer=checks.get(name,{})
        if not (answer.get('passed') is True and all(isinstance(answer.get(k),str) and
                answer[k].strip().lower() not in {'','tbd','todo','...','n/a','pass','yes','ok'} for k in ('location','evidence'))):
            yield item

def revise(job,p,pdf,need,require):
    packet=job/'proof/packet.json'
    key=sha(packet)
    required=[]
    readers=[]
    row={}
    if (job/'verdict.json').exists():
        v=json.loads((job/'verdict.json').read_text())
        row=v['figures'][0]
        require(v,'reviewer')
        readers.append(v['reviewer'])
        need(v.get('independent') is True and v['packet_sha256']==key and row['sha256']==sha(pdf) and row['id']==p['id'] and row['verdict'] in ('pass','revise'),'Require an independent review on this packet')
        first_read(job,v,need,require)
        if content_design.active(p):
            content_design.bound_answer(job,v,row)
        issues=row['issues']
        for issue in issues:
            require(issue,'location problem change retest')
            need(issue['severity'] in ('required','optional'),'Use required or optional')
        # Only this workflow can assign visual origin after checking the separate report.
        required=[{k:v for k,v in i.items() if k!='origin'} for i in issues if i['severity']=='required']
        need(bool(required)==(row['verdict']=='revise'),'A scientific rejection must specify required repairs, a pass cannot')
        need((job/'referee.md').read_text().strip(),'Missing scientific review notes')
    else:
        # A visual veto can precede the contrast answer or scientific verdict.
        frozen=job/'proof'/'.blind'/key/'first-read.json'
        for path in (frozen,job/'proof/first-read.json'):
            if path.is_file():
                first=json.loads(path.read_text())
                require(first,'reviewer')
                need(first.get('packet_sha256')==key,'Unbound earlier reader')
                readers.append(first['reviewer'])
                break
    visual=visual_review.verify(job,p,pdf,readers[0] if readers else None,accepting=False)
    visual_veto=bool(visual and visual['verdict']=='revise')
    if visual:
        readers.append(visual['reviewer'])
        for item in visual['issues']:
            if item['severity']=='required':
                if item in required:required.remove(item)
                required.append(dict(item,origin='visual'))
    need(required,'Require a scientific or visual rejection with an actionable repair')
    prior=job/'recheck.json'
    if prior.exists():
        old=json.loads(prior.read_text())
        # Retire only evidence from the current frozen rubric and the independent science report.
        spec=job/'proof/rubric.json'
        bound=row if row and row.get('checks') and spec.is_file() and json.loads(spec.read_text())==rubric(job,p) else {}
        for x in carry_pending(old,bound,visual):
            if x not in required:required.append(x)
    root=job/'review-history'/key
    need(not root.exists(),'Already archived. Address the saved findings before another proof.')
    names=[pdf.name,'caption.txt','draw.py','plan.json']
    if p.get('pptx'):names.extend([pdf.with_suffix('.pptx').name,'editability.json'])
    root.mkdir(parents=True)
    for name in names+['verdict.json','referee.md',visual_review.REPORT,'recheck.json','inputs','references','concept','proof']:
        src=job/name
        if src.is_dir():shutil.copytree(src,root/name)
        elif src.is_file():shutil.copy2(src,root/name)
    candidate={n:sha(job/n) for n in names}
    # A corrected source or reference can resolve a scientific issue without changing the rendered page.
    candidate.update({n:h for n,h in json.loads(packet.read_text()).items()
                      if n.startswith(('inputs/','references/'))})
    retry=dict(packet=key,reviewer=readers[0],candidate=candidate,issues=required)
    history=visual_review.vetoes(json.loads(prior.read_text()),pdf.name) if prior.exists() else {}
    if visual_veto:
        history[key]=sha(pdf)
    earlier=sorted(visual_review.previous(job))
    retry.update(reviewers=list(dict.fromkeys(readers+earlier)),visual_veto=bool(history),visual_rejections=history)
    prior.write_text(json.dumps(retry,indent=2,ensure_ascii=False)+'\n')
    (root.parent/'last.json').write_text(json.dumps(dict(packet=key,sha256=sha(prior)))+'\n')
    for name in ['verdict.json','referee.md',visual_review.REPORT,'proof/first-read.json','proof/contrast-read.json']:
        (job/name).unlink(missing_ok=True)
    print('Revision archived at',root,'Read recheck.json, revise, regenerate proof and commission fresh reviews.')
