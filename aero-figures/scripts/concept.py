"""Prepare role briefs and validate private design evidence. Only the host runs agents and ImageGen."""
import argparse
import hashlib
import json
import re
import unicodedata
from pathlib import Path
import fitz
from content_design import explanatory, norm
from visual_review import evidence, read, sha

BRIEFS = {
    'planner': 'Read only released scientific sources. First express the complete task in everyday words. Trace the actual subject, decisive change and outcome. Distinguish the overall endpoints from intermediate quantities. Select a worked instance with evidence in those roles. Pass on only candidates with a place in the explanation and a clear evidential role. Keep required controls and source locators. Preserve the real counterpart when it makes the example interpretable. Distinguish an acquired input from a measured or predicted result. For a physical explanation use framework-handoff.md in the existing plan. Identify which features touch, remain separate or move and the state and timing of each observation. Name the precise sender, exchanged object, receiving mark and a plausible wrong destination in action and risk. Distinguish training, application and evaluation examples. Keep the scope and required output variables. Check any missing controls or scope against methods before reducing the brief. Trace a real case through the relevant configuration, operations and branches to the user of its output. Separate design, implementation and observations. Give the reader question, one defensible claim, source locators and the closest false reading. Identify the distinguishing visible action and the missing link an illustration must explain. Survey subject, construction, local action, interaction, change and evidence. Name an easy-to-miss detail in each important branch. For systems identify who sends what to whom and which connection changes the claim. Report gaps.',
    'retriever': 'Independently inspect allowed originals and captions. Compare a whole-page precedent and the most useful local encoding. Identify what transfers and what would mislead. Audit available project images at intended size. Recommend inclusion or omission by what becomes clearer. Use references/inset-selection.md for framework pictures. Return competing cell-level crops, source locators, calibration and the inference each enables. Separate task, mechanism and validation. Respect all exclusions.',
    'stylist': 'Keep the simplest complete reading as a candidate on its own. Use the other study to test a different organization. Avoid merging all their contents. Put actual subject and outcome marks on the main path. Give the changed feature priority over diagnostics. Locate the actual sample or abstract operand and its matching reference before dividing space. Use the same local identity across the main path and any enlargement. From the two handoffs, propose two structurally different ways of making the decisive action visible. Select one for the target size. Reuse its structure and vary a disputed sample in place. Do not make a whole group decision from one useful example. Specify the first fixation, viewing path, stage ownership, relative scale, semantic palette, legend, exact overlays and reserved real evidence. Invent distinct local treatments for each decisive question. For a hidden operation draw the before state, action and visible consequence at its owner. Check a counterexample. For frameworks compare the same landmarks in two spatial arrangements. Start one with the shortest complete path through the distinguishing operation. Record organization rows afterwards as an index only per framework-design.md. Check repeated visual roles across the whole page. Keep inner frames and pure black arrowheads and shafts independent of section tints. Choose one guide. Use framework-drawing.md to show a distinctive physical subject or change of representation with exact geometry. For a simple annotated field use framework-spatial.md. For regular dependencies use framework-compose.md. Build the change on the actual instance first. Trace material and control inputs separately. Put each side input at its own recipient. Show how comparisons meet and what receives feedback. Use compact native subexpressions where suitable. Trace back from each recipient before adding frames. Put exceptions beside their own branch. Move distant recipients closer when a route crosses unrelated material. Index both arrangements only after choosing the physical paths. Label the marks locally. Fit matched evidence as a group. Preserve controls, scale and internal boundaries.',
    'visualizer': 'Use the approved facts and layout to call ImageGen for an entire concept image. Inspect the result. After critique, produce approved local assets separately, then compose the editable master from verified layers. For both native studies use framework_layout. Use the working subject and outcome as the nodes themselves. Use familiar action labels first. At the decisive operation, replace prose with the smallest visible contrast that explains why it works. Keep one working study free of unrelated side explanations, using its notes for context. Reveal what changes at its precise site. Avoid detached example panels. Carry this actual local piece into the full board. Align unchanged features or share the invariant structure and branch at the difference. Fit parent frames afterwards. Place details using their actual landmarks. Put a decision curve at its choice. Keep independent questions out of the main path. Preserve context in notes and required content on the page. Carry the stronger geometry forward. Test any plausible evidence in place against a local schematic in that body. Keep the visible scientific gain. Render the actual editable draft. Trace the critical change at thumbnail size, then inspect contacts, scope and labels at print width. Correct defects at source, render again and freeze the chosen version before independent review. Own all writes to the job.',
    'critic': 'Before technical interpretation, say what the picture does in plain language and where the eye starts. Trace each branch at its inner source and recipient, distinguish an aligned comparison from a causal path and test the entire evidence set for competing emphasis. Inspect the whole concept at thumbnail and full size. State first fixation and trace before reading the plan. Then compare with evidence. Locate the strongest mistaken inference. Specify what to retain and what to change or verify. Request a targeted retry if the composition fails. Compare anonymous local trials at matched print widths. Decide by the inference lost on removal and by the specific difficulty visible in each rival. Check cropped panels against their parent, including the key and comparison partners. For architecture report the decisive transfer and whether it was recovered. Distinguish an incidental mark from the dominant reading. Revise when support dominates at print size, a gutter splits an operation or prose has to explain the path. For systems cover headings and reconstruct ownership and the distinguishing path. Challenge omitted details and check parent links. Inspect each proposed generated module separately against its source before assembly. Do not score the final figure.'
}
FIELDS = {
    'planner':'question claim source action risk',
    'retriever':'precedent transfer limit materials',
    'stylist':'layout alternative rationale first path palette symbols slots levels other_levels local_ideas'
}

def need(ok, why):
    if not ok:
        raise ValueError('Concept: ' + why)

def blank(fields):
    return dict.fromkeys(fields.split(), '')

def save(path, record):
    need(not path.is_symlink(),'use a regular record file')
    path.write_text(json.dumps(record, indent=2, ensure_ascii=False)+'\n', encoding='utf8')

def design_id(r):
    basis = {k:r[k] for k in (*FIELDS,'width_mm','discovery')}
    basis['authors'] = {k:v for k,v in r['agents'].items() if k!='critic'}
    return hashlib.sha256(json.dumps(basis,sort_keys=True).encode()).hexdigest()

DISCOVERY='subject construction mechanism interaction evolution comparison'

def start(job):
    root = job/'concept'
    root.mkdir(parents=True, exist_ok=False)
    r = dict(mode='new', width_mm=None, discovery=blank(DISCOVERY), agents=dict.fromkeys(BRIEFS, ''),
             **{role:blank(fields) for role,fields in FIELDS.items()},
             rounds=[], modules={}, exceptions={})
    save(root/'record.json',r)
    print('Record discovery findings or grounded exclusions for',DISCOVERY)
    print('Dispatch in fresh contexts with only authorized material. Return observations to the coordinator.')
    for name, brief in BRIEFS.items():
        print(name, brief, FIELDS.get(name,''), sep='\n')

def local(root, name):
    path = root/name
    need(not root.is_symlink() and path.is_file() and not path.is_symlink()
         and path.resolve().parent==root.resolve() and path.stat().st_size,
         'Missing or invalid concept/'+name+' (see references/concept-workflow.md)')
    return path

def check_request(job,p,row,field):
    brief=row.get('brief')
    need(brief in ('inputs/task.txt','inputs/reviewer-brief.txt') and brief in p.get('inputs',[])
         and row[field] in (job/brief).read_text(encoding='utf8'),'quote the staged user instruction')

def actors(r, before_draft=False):
    ids = r['agents']
    need(isinstance(ids,dict) and set(ids)==set(BRIEFS),'identify every production role')
    roles = [k for k in BRIEFS if k!='critic' or not before_draft]
    evidence(ids,' '.join(roles))
    names = {norm(ids[k]) for k in roles}
    if 'agents' not in r['exceptions']:
        need(len(names)==len(roles),'use different contexts for production roles')
    return names

def organizations(stylist):
    rows=stylist.get('organizations')
    need(isinstance(rows,list) and len(rows)==2,'supply two organization maps per framework-design.md')
    signatures=[]
    for layout in rows:
        need(isinstance(layout,list) and layout,'use nonempty rows of landmark IDs')
        need(all(isinstance(row,list) and row and all(isinstance(k,str) and norm(k) for k in row)
                 for row in layout),'each row needs landmark IDs')
        ids=[norm(k) for row in layout for k in row]
        need(len(ids)==len(set(ids)),'use unique landmark IDs')
        signatures.append((set(ids),tuple(tuple(norm(k) for k in row) for row in layout)))
    need(signatures[0][0]==signatures[1][0],'compare the same landmarks')
    groups=[{frozenset(row) for row in grid} for _,grid in signatures]
    if groups[0]==groups[1] or 'placement_change' in stylist:
        # Same row membership cannot evidence a new layout. A surrounding
        # return, local enlargement or spanning comparison can still differ.
        change=stylist.get('placement_change')
        need(isinstance(change,dict),'identical row groups: reordering or mirroring is insufficient. Regroup the work or document a real placement_change.')
        evidence(change,'landmark relative_to layout alternative effect')
        pair={norm(change[k]) for k in ('landmark','relative_to')}
        need(len(pair)==2 and pair<=signatures[0][0],'identify two different landmarks on both maps')
        effect=unicodedata.normalize('NFKC',change['effect']).casefold()
        for field in ('landmark','relative_to'):
            name=unicodedata.normalize('NFKC',change[field]).strip().casefold()
            effect,hits=re.subn(r'(?<!\w)'+re.escape(name)+r'(?!\w)',' ',effect)
            need(hits,'describe the changed relation using both complete landmark IDs')
        need(norm(effect),'explain the relation beyond naming the landmarks')
        kinds={'inline','branch','nested','spanning','outer_return','shared_axis'}
        need(change['layout'] in kinds and change['alternative'] in kinds and
             change['layout']!=change['alternative'],'show a different structural placement of the same landmark')

def preflight(r):
    need(r.get('mode')=='new','expected a new design')
    ex = r['exceptions']
    need(isinstance(ex,dict) and set(ex)<={'agents','imagegen'},'unknown exception')
    for x in ex.values():
        evidence(x,'reason evidence fallback')
        need(x['reason'] in ('user_restriction','unavailable'),'document the user restriction or actual tool failure')
    actors(r,before_draft=True)
    evidence(r.get('discovery'),DISCOVERY)
    need(len({norm(r['discovery'][k]) for k in DISCOVERY.split()})==len(DISCOVERY.split()),
         'give a separate visual opportunity or exclusion for each discovery question')
    for role,fields in FIELDS.items():
        evidence(r.get(role),fields)
    s = r['stylist']
    if 'organizations' in s:organizations(s)
    need(norm(s['levels'])!=norm(s['other_levels']),'contrast two ways to express the hierarchy')
    need(norm(s['layout'])!=norm(s['alternative']),'compare distinct compositions')
    need(isinstance(r['width_mm'],(float,int)) and 0<r['width_mm']<float('inf'),'set print width in mm')
    need(isinstance(r['rounds'],list),'record concept rounds in order')

def prompt(root,r):
    preflight(r)
    need('imagegen' not in r['exceptions'],'resolve ImageGen exception first')
    n = len(r['rounds'])+1
    repair = ''
    if n>1:
        last = r['rounds'][-1]
        critique(last)
        need(last['decision']=='revise','use an approved composition or record why it needs revision')
        repair='Retain '+last['keep']+'. Repair '+last['change']+'.'
    a,s = r['planner'], r['stylist']
    lines = ['Create one complete, coherent scientific figure concept, all regions visible on a single white page.',
             'Reading task',a['question'],a['claim'],'Make this change visible through the subject itself',a['action'],
             'Avoid this false reading',a['risk'],'Final print width in mm',str(r['width_mm']),
             'Composition and relative sizes',s['layout'],'First fixation',s['first'],'Trace and grouping',s['path'],
             'Levels of detail and visible return path',s['levels'],
             'Develop these local visual ideas in place',s['local_ideas'],
             'Make locators distinct from process arrows. Avoid a uniform grid of titled cards.',
             'Visual principle to adapt',r['retriever']['transfer'],
             'Colour semantics',s['palette'],'Reserve room for later editable symbols',s['symbols'],
             'Leave blank slots for real data and exact overlays',s['slots'],
             'Use recognizable objects and meaningful spatial changes. Use sparse directional cues. Avoid prose, repeated label boxes, decorative icons, invented observations, plots, numbers and formulas.',repair]
    if 'organizations' in s:
        lines.append('Give the main relation clear visual priority. Let the decisive difference stand out in a matched example at the operation itself. Show one clear entry, a visible change and its consequence. Reserve image space on the actual transfer or comparison, never in an isolated example card. Keep subordinate views visibly attached. Keep unchanged landmarks aligned. Repeat a short local identity at a distant enlargement. Fit distinct inner frames and quieter enclosing fields around this action. Bind real sample space to the corresponding mark and its scale. Keep independent tests separate. Use geometry to express relationships before adding labels.')
        if 'placement_change' in s:
            change=s['placement_change']
            lines.append('Placement of '+change['landmark']+' relative to '+change['relative_to']+' in this design: '+change['layout'])
    path=root/f'prompt-{n}.txt'
    with path.open('x',encoding='utf8') as f:
        f.write('\n'.join(lines).strip()+'\n')
    print('Screen and edit',path,'then call ImageGen with the exact saved prompt. Save draft-'+str(n)+'.png')

def pixels(path, *, draft=False):
    with path.open('rb') as f:
        header=f.read(8)
    need(header==b'\x89PNG\r\n\x1a\n','expected a saved PNG')
    image=fitz.Pixmap(str(path))
    if draft:
        need(min(image.width,image.height)>1 and not image.is_unicolor,'empty or uniform concept image')
    return (image.width,image.height,image.digest)

def register(root,r,trace):
    preflight(r)
    need('imagegen' not in r['exceptions'],'resolve ImageGen exception first')
    n=len(r['rounds'])+1
    if n>1:
        critique(r['rounds'][-1])
        need(r['rounds'][-1]['decision']=='revise','unexpected new draft')
    evidence({'trace':trace},'trace')
    brief=local(root,f'prompt-{n}.txt')
    art=local(root,f'draft-{n}.png')
    need(brief.read_text(encoding='utf8').strip(),'empty saved prompt')
    sig=pixels(art,draft=True)
    for i,row in enumerate(r['rounds'],1):
        need(sig!=pixels(local(root,f'draft-{i}.png')),'repeated draft without visual change')
    r['rounds'].append(dict(tool='ImageGen', trace=trace, design=design_id(r), prompt_sha256=sha(brief), draft_sha256=sha(art),
                            **blank('first risk keep change decision')))
    save(root/'record.json',r)
    if 'organizations' in r['stylist']:
        print('Record transfer (source, quantity, destination and location), recovered (boolean). Revise if missed.')
    print('Send the image to the concept critic. Record first, risk, keep, change and decision (revise or use).')

def critique(row):
    evidence(row,'first risk keep change decision')
    if 'recovered' in row:
        need(type(row['recovered']) is bool,'record a boolean reading')
        need(row['recovered'] or row['decision']=='revise','revise a missed transfer')
    need(row['decision'] in ('revise','use'),'unknown concept decision')

def generated(p):
    return {a['file']:a for a in p.get('illustrations',[]) if a['tool']=='ImageGen'}

def modules(job,p,r):
    """Prepare empty inspection fields. Changed files cannot inherit observations."""
    old=r.get('modules',{})
    items={}
    for file,a in generated(p).items():
        sig=dict(sha256=sha(job/file),prompt_sha256=sha(job/a['prompt']))
        row=old.get(file,{})
        items[file]=row if all(row.get(k)==v for k,v in sig.items()) else dict(
            **sig, **blank('reviewer source landmark correction'), approved=None)
    r['modules']=items
    save(job/'concept/record.json',r)
    print('Inspect generated modules separately before placement:',list(items))

def review_modules(job,p,r,names):
    items=generated(p)
    need(isinstance(r.get('modules'),dict) and set(r['modules'])==set(items),'run concept.py modules and inspect every generated asset')
    for file,a in items.items():
        row=r['modules'][file]
        evidence(row,'reviewer source landmark correction')
        need(norm(row['reviewer'])==norm(names['critic']),'module needs the designated critic')
        need(row.get('approved') is True and row.get('sha256')==sha(job/file)
             and row.get('prompt_sha256')==sha(job/a['prompt']),'unapproved or changed module '+file)

def validate(job,p,reviewers=()):
    if not explanatory(p):
        return {}
    root=job/'concept'
    path=local(root,'record.json')
    r=read(path)
    drafts=set()
    if r.get('mode')=='local_edit':
        evidence(r,'request retained change author')
        check_request(job,p,r,'request')
        need(not r.get('rounds') and not r.get('exceptions'),'keep local edits separate')
        names={norm(r['author'])}
        if generated(p):
            evidence(r,'critic')
            need(norm(r['critic']) not in names,'separate asset inspection')
            names.add(norm(r['critic']))
            review_modules(job,p,r,r)
    else:
        preflight(r)
        from structure_evidence import applies as system
        names=actors(r)
        for ex in r['exceptions'].values():
            if ex['reason']=='user_restriction':
                check_request(job,p,ex,'evidence')
        need(r['planner']['question']==p['question'] and float(p['width_mm'])==r['width_mm'],
             'confirm the question and publication width against the plan')
        need(all(r['stylist'][k]==p[k] for k in ('layout','alternative')),'resolve composition changes in the handoff')
        if 'imagegen' in r['exceptions']:
            need(not r['rounds'],'keep actual generations in the review history')
        else:
            need(r['rounds'],'call ImageGen for a whole concept, register the PNG and inspect it')
        if system(p):organizations(r['stylist'])
        if r['rounds']:
            need(r['rounds'][-1].get('design')==design_id(r),'design changed since generation, reopen the concept')
        for i,row in enumerate(r['rounds'],1):
            evidence(row,'trace')
            brief=local(root,f'prompt-{i}.txt')
            art=local(root,f'draft-{i}.png')
            need(row['tool']=='ImageGen' and sha(brief)==row['prompt_sha256'] and sha(art)==row['draft_sha256']
                 and brief.read_text().strip(),'changed draft, prompt or generation method')
            sig=pixels(art,draft=True)
            need(sig not in drafts,'repeated draft without visual change')
            drafts.add(sig)
            if system(p):
                evidence(row,'transfer')
                need('recovered' in row,'record whether the reader found the decisive transfer')
            critique(row)
            need(row['decision']==('use' if i==len(r['rounds']) else 'revise'),'resolve the last concept review')
        review_modules(job,p,r,r['agents'])
        if r['exceptions']:
            print('Disclose concept exceptions:', ', '.join(r['exceptions']))
            need(not reviewers or all(v['reason']=='user_restriction' for v in r['exceptions'].values()),
                 'tool unavailable, full production workflow pending')
    need(len(set(norm(name) for name in reviewers))==len(reviewers),'two distinct final reviewers required')
    need(names.isdisjoint(norm(name) for name in reviewers),'final reviewers must be fresh')
    for item in p.get('illustrations',[])+p.get('result_images',[]):
        file=job/item['file']
        if drafts and file.suffix.lower()=='.png':
            need(pixels(file) not in drafts,'never place a concept image in the master')
    files={'concept/record.json':sha(path)}
    # Full figure plans have a scientific focus. The standalone handoff can also be checked before planning.
    if p.get('content',{}).get('focus') or p.get('subfigures'):
        import view_options
        files.update(view_options.validate(job,p,r))
    return files

def separate(job,files):
    if 'concept/record.json' not in files:
        return
    private={files[k] for k in ('concept/record.json','concept/views.json','concept/view-options.pdf') if k in files}
    r=read(job/'concept/record.json')
    for row in r.get('rounds',[]):
        private.update((row['prompt_sha256'],row['draft_sha256']))
    for name,value in files.items():
        if not name.startswith('concept/'):
            need(value not in private,
                 'keep drafts, prompts and production handoffs out of public inputs')

def main():
    parser=argparse.ArgumentParser(description=__doc__)
    parser.add_argument('action',choices=['init','prompt','register','modules','check','maps'])
    parser.add_argument('job',type=Path)
    parser.add_argument('--trace',help='Actual host generation event or session locator')
    args=parser.parse_args()
    job=args.job.resolve()
    if args.action=='maps':
        data=read(job)
        organizations(data.get('stylist',data))
        print('Two organizations checked. Confirm different receiving paths on the actual proof.')
        return
    root=job/'concept'
    if args.action=='init':
        return start(job)
    r=read(local(root,'record.json'))
    if args.action=='prompt':
        return prompt(root,r)
    if args.action=='register':
        return register(root,r,args.trace)
    p=read(job/'plan.json')
    if args.action=='modules':
        return modules(job,p,r)
    files=validate(job,p)
    if explanatory(p) and r.get('mode')=='new' and 'concept/views.json' not in files:
        print('Preliminary handoff only. Complete the provisional plan and view_options.py before plan lock.')
    print('Design record checked',files)

if __name__=='__main__':
    try:
        main()
    except (ValueError,KeyError,TypeError,OSError,RuntimeError) as e:
        raise SystemExit(str(e))
