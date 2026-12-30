"""Start an isolated Codex reviewer after proof. Usage: python3 -B isolated_review.py [--clean-context] [--high-effort] JOB [SLIDE.pdf]"""
import hashlib,json,sys,subprocess,tempfile,time,secrets,shutil,os,re
from pathlib import Path
def h(p):return hashlib.sha256(p.read_bytes()).hexdigest()
def read(p):return json.loads(p.read_text())
config=[]
if sys.argv[1:2]==['--clean-context']:
    del sys.argv[1]
    config=['--ignore-user-config']
if sys.argv[1:2]==['--high-effort']:
    del sys.argv[1]
    config.extend(['-c','model_reasoning_effort="high"'])
if len(sys.argv) not in (2,3) or sys.argv[1] in ('-h','--help'):raise SystemExit(__doc__)
job=Path(sys.argv[1]).resolve()
skill=Path(__file__).resolve().parents[1]
p=read(job/'plan.json'); i=p['id']; proof=job/'proof'; dig=h(proof/'packet.json')
if (job/'verdict.json').exists():raise ValueError('Run workflow.py revise first.')
if i!=job.name or i in ('.','..') or (job/'referee.md').exists():raise ValueError('Use a fresh job named for this plan ID')
if any(z.is_symlink() for z in job.rglob('*')):raise ValueError('Stage regular files for this isolated copy')
sys.path.insert(0,str(skill/'scripts'))
import workflow
locked,pdf=workflow.locked(job)
if workflow.bundle(job,locked,pdf)!=read(proof/'packet.json'):raise ValueError('Stale proof, regenerate before review')
if len(sys.argv)>2 and (not p.get('pptx') or h(Path(sys.argv[2]))!=h(proof/'slide.pdf')):
    raise ValueError('Review only the bound slide export from proof/slide.pdf')

if (job/'inputs/experiment.json').is_file():
    import experiment
    experiment.verify(job)
    if 'inputs/experiment.json' not in p['inputs']:raise ValueError('Include the experimental protocol in the plan')
reviewer='reader_'+secrets.token_hex(4)
archive=job.parent/'sessions'/reviewer;archive.mkdir(parents=True)
work=Path(tempfile.mkdtemp(prefix='reading_')).resolve()
log=archive/'review.log'
print('Starting',reviewer,'log',log,flush=True)
for n,k in enumerate(['structure-small','structure-gray'],1):
    shutil.copy2(proof/(k+'.png'),work/f'{n}.png')
first=f"""Act as independent scientific figure reviewer {reviewer}. Only files in the current anonymous directory. No network or delegation. First inspect ONLY the attached two images and save your observations of structure, grouping and uncertainty in Chinese to thumbnail.txt. Name one concrete feature visible without text and the least identifiable object or relationship if present. Distinguish these from any later interpretation based on labels. After saving that file, wait for 3.png and 4.png to arrive in your directory. Then use view_image to inspect 3.png and 4.png. Then write first-read.json with nonempty strings reviewer ({reviewer}), packet_sha256 ({dig}), thumbnail, ownership, trace, family, purpose, sequence, handoff, endpoint, ambiguity. Use exactly one word in family (plot, field, statistics, mesh, architecture, roadmap, mechanism, method, mixed, other or unclear). Choose the dominant reading task across the whole image. Plot compares data, field maps spatial values, statistics shows inference or distributions, mesh shows a computational domain, boundaries or discretization, architecture locates subsystems and interfaces, roadmap traces a study design or research progression, mechanism explains a causal or physical process, method transforms inputs to outputs, mixed has no dominant task, other lies outside these categories and unclear is unreadable or ambiguous. In an additional family_basis field identify the closest competing category and justify your choice using observable features of the whole page. Describe the reading task that would be lost under the other interpretation. If those tasks cannot be separated, explain the ambiguity. Record what the images actually show including the decisive object or comparison and strongest uncertainty. For non-process figures use spatial or data relationships in the trace fields and mark inapplicable handoffs explicitly. Once you have saved the file, run 'until test -f second.txt; do sleep 1; done; cat second.txt' and follow its instructions to complete the independent assessment. Never amend your first reading. Your work ends after completing the second stage."""
contrast = workflow.content_design.active(p)
if contrast:
    first=first.replace('Once you have saved the file,', """After saving first-read.json, wait for contrast.json in this folder. Read only the two alternatives in that file. Ignore titles that announce the answer but keep legitimate labels and marks. Decide which interpretation is visually supported. Save contrast-read.json here with reviewer, packet_sha256, first_read_sha256 (hash of first-read.json), choice (A, B, both if both fit, neither or unclear), location, evidence, difference, and distinguishable (boolean). Do not guess. Do not revise these records after disclosure. Once you have saved the second file,""")
rkeys=[r['key'] for r in p['relations']]
extra=''
if p['family']=='roadmap':
    extra=f"""Read skill/references/roadmap.md. The first reading must recover the study independently. For a method label follow the route_reading rule there. A missing study or failed contrast requires revision. In the figure row require gates purpose hierarchy handoffs endpoint same_genre, route_test string, and links object with keys {[x['key'] for x in p['roadmap']['links']]} and each value containing location evidence shown, checked against visible handoffs. Include endpoints keyed by every terminal stage with location evidence shown. Inspect project-first.md, source excerpts, common inputs, changes of version, and whether independent decisions are visually separate."""
if contrast:
    extra+=' Read skill/references/scientific-content.md. Include contrast_read_sha256 and gates.contribution in the figure row. Verify the rival is plausible and the decisive signal is visible beyond the title. Revise if the blind comparison failed even if the score is high.'
if workflow.content_design.explanatory(p):
    extra+=' Check reading.local and reading.language against the actual source before accepting. If label_source_required, add label, source and locator to checks["reading.language"] as the rubric specifies.'
if workflow.a2(p):
    extra+=' Read references/hierarchy.md and supply the full applicable hierarchy and gates including the previous version if present.'
if (job/'inputs/experiment.json').exists():
    extra+=' Apply references/experimental-results.md, verify sample units and independently check the marks against the physical data.'
task=job/'inputs/reviewer-brief.txt'
if task.is_file():extra+=f' Read {i}/inputs/reviewer-brief.txt for the current user request.'
if workflow.review_cycle.guides(p):
    extra+=' For a disputed item only, consult the relevant section among '+', '.join('skill/references/'+name for name in workflow.review_cycle.guides(p))+'.'
if any(workflow.result_styles.entries(p)):
    extra+=' Read skill/references/results.md. Inspect only the selected aspects and verify the quantitative links. For mixed results, test the visible comparison instead of an algorithm.'
on_pass=(f"""On pass include exemplars for each 4 per skill/references/visual-review.md. Check report identity and scores with python3 -B skill/scripts/check_review.py {i}/verdict.json {i}/{i}.pdf and fix only your own format omissions. A failed scientific gate requires a revise verdict and actionable required issue. Never change frozen readings. Do not run accept or create a visual verdict. The orchestrator collects an independent visual veto before final acceptance."""
         if workflow.content_design.explanatory(p) else
         f"On pass run python3 -B skill/scripts/workflow.py accept {i} --target {p['family']} and fix your own format omissions if necessary.")
second=f"""Review the {p['family']} for an engineering paper. Review as {p.get('style',{}).get('code',p['family'])} against the staged task. Judge the task transfer and accuracy using provided evidence. Use physical terms and prefer no case values or formulae on conceptual diagrams. Keep real scales on quantitative results. Preserve needed stage identification. Do not demand numerical data in schematics. No network or access outside this folder. No more agents. Read skill/SKILL.md in assigned referee role and skill/references/review-cycle.md, referee.md, selection.md, acceptance.md, subfigures.md and mechanisms.md. {extra}
You have a frozen copy of first-read.json already in {i}/proof. Your initial SHA must be recorded as first_read_sha256 in the figure row. Inspect the actual {i}/proof renderings, grey, thumbnail, view-*.png, proof/panel-proof.pdf at placement size when present, original style reference(s), actual slide rendering, master PDF, editable PPTX and editability.json, inputs/evidence, draw.py, English caption and plan. For explanatory figures check that distinct main stages each have a visible frame and that no unrequested performance values or implicit result tallies appear. Retain proper axes and units on quantitative results. For process arrows apply the connector test in skill/references/design.md. Inspect the longest or most bent route, identify needless turns and check fork and feedback direction. Report the location and simpler alternative or why the turns are needed. Check numerical or physical claims from the sources where possible. No editing the figure. Do not execute untrusted scripts. Read each process crop independently with the page connectors hidden, then check external transfers separately. A returning page row must not reverse an ordinary local pipeline. Check the most useful omitted detail and cover each supporting view in turn. Record its marginal contribution and visible parent correspondence in selection_check and visual_check. Review all mechanisms and strongest counterexamples. Write {i}/referee.md (Chinese) and {i}/verdict.json as the independent reviewer yourself, schema in skill/references/referee.md. Name {reviewer}. Packet digest {dig}. Include actual master and any pptx_sha256, observations keyed exactly by {rkeys} with location evidence shown for each, per-view subfigures with source_check visual_check faithful keyed by {[v['key'] for v in p.get('subfigures',[]) if v['use']]}, style, gates, and the checks keyed exactly by {list(read(proof/'rubric.json')['tests'])} in the figure row with location evidence passed for each per references/review-cycle.md. If reading.correspondence is present, its check also needs distinct strings swap, cue and consequence per rubric. Include issues list. Rate each of five categories from 0 to 4 per acceptance.md. Report the gap to the cited example and evidence limitations separately. Give a reasoned independent judgment. For revise, include at least one actionable issue with severity required, location, problem, change, retest. {on_pass} Do not recast a failed scientific test as a formatting issue. Do not consult previous scores or use unstaged sources."""
second+=f' Use python3 -B skill/scripts/review_brief.py {i} science after disclosure to load the unsigned template and checklist in code. Keep all judgments your own.'
if (proof/'styles.json').is_file():
    second+=" Check the role bindings and source comparisons in proof/styles.json and proof/style-comparison.pdf when present. For every style.* test identify the retained original feature, the actual project substitution and any unresolved gap. Provide distinct scientific evidence. For each style_gap.* give the actual staged source file under source, location and evidence for the substitute and the remaining risk."
if (proof/'comparison.pdf').is_file():
    second+=" After both readings are frozen, inspect the freshly rendered comparison-*.png and identity.json at the workspace root. Each comparison contains the current master at left and one source at right. The identity report compares decoded PDF content, dimensions and image digests, not visual quality. Independently check the strongest visible difference and report any real mismatch. Use only this working directory for additional previews. The history copies are for changes only."
(archive/'first.txt').write_text(first)
(archive/'second.txt').write_text(second)
def trace(v):
    with (archive/'order.txt').open('a') as f:f.write(f'{time.time_ns()} {v}\n')
trace('anonymous files only, initial prompt attaches 1 and 2')
def stalled_rejection():
    # Recover only a completed, bound rejection after reviewer output went silent.
    if time.time()-log.stat().st_mtime<180:return False
    try:
        verdict=work/i/'verdict.json'
        report=work/i/'referee.md'
        if max(f.stat().st_mtime for f in (verdict,report))>time.time()-180:return False
        v=read(verdict)
        row=v['figures'][0]
        return (v['independent'] is True and v['packet_sha256']==dig and v['reviewer']==reviewer
                and row['verdict']=='revise' and row['sha256']==h(pdf) and report.read_text().strip()
                and row['first_read_sha256']==h(archive/'first-read.json')
                and any(x['severity']=='required' and all(x[k].strip() for k in ('location','problem','change','retest')) for x in row['issues']))
    except (AttributeError,IndexError,KeyError,OSError,TypeError,ValueError):return False
recovered=False
with log.open('wb') as f:
    proc=subprocess.Popen(['codex','exec','--ephemeral',*config,'--skip-git-repo-check','-s','workspace-write','-i','1.png','-i','2.png','-o','summary.txt',first],cwd=work,stdout=f,stderr=subprocess.STDOUT,stdin=subprocess.DEVNULL,start_new_session=True)
    released=False
    awaiting=False
    initial=None
    while proc.poll() is None:
        if released and os.name=='posix' and stalled_rejection():
            import signal
            os.killpg(proc.pid,signal.SIGTERM)
            proc.wait(timeout=15)
            recovered=True
            (archive/'transfer.txt').write_text('CLI idle after independent rejection. Recovered the bound rejection after three minutes of inactivity. Recheck before revision.')
            break
        thumb=work/'thumbnail.txt'
        if not released and initial is None and thumb.is_file() and thumb.read_text().strip():
            if (work/'first-read.json').exists():raise ValueError('Labels not released before first read')
            initial=h(thumb)
            for num,filename in ((3,'small.png'),(4,'colour.png')):
                shutil.copy2(proof/filename,work/f'{num}.tmp')
                (work/f'{num}.tmp').replace(work/f'{num}.png')
            trace('thumbnail sealed before label release '+initial)
        if not released and initial and (work/'first-read.json').exists():
            if h(thumb)!=initial:raise ValueError('Changed anonymous thumbnail observation')
            try:fr=read(work/'first-read.json')
            except ValueError:time.sleep(.2);continue
            if fr['packet_sha256']!=dig or fr['reviewer']!=reviewer:raise ValueError('Initial reading mismatch')
            if (work/'thumbnail.txt').stat().st_mtime_ns > (work/'first-read.json').stat().st_mtime_ns:raise ValueError('Read thumbnails first')
            if not awaiting:
                for k in ['thumbnail.txt','first-read.json']:
                    shutil.copy2(work/k,archive/k);trace(k+' '+h(work/k))
                if contrast:
                    awaiting=True
                    shutil.copy2(proof/'contrast.json',work/'contrast.tmp')
                    (work/'contrast.tmp').replace(work/'contrast.json')
                    trace('two alternatives only')
                    continue
            if contrast:
                if not (work/'contrast-read.json').is_file():
                    time.sleep(.25)
                    continue
                try:cr=read(work/'contrast-read.json')
                except ValueError:time.sleep(.25);continue
                if (h(work/'first-read.json')!=h(archive/'first-read.json') or
                    cr.get('first_read_sha256')!=h(archive/'first-read.json') or
                    cr.get('packet_sha256')!=dig or cr.get('reviewer')!=reviewer):
                    raise ValueError('Contrast answer not bound to first reading')
                shutil.copy2(work/'contrast-read.json',archive/'contrast-read.json')
                trace('contrast-read.json '+h(archive/'contrast-read.json'))
            (work/i).mkdir()
            for rel in list(read(proof/'packet.json'))+['proof/packet.json']:
                if rel.startswith(('rules/','skill/','concept/')):continue
                src=(job/rel).resolve()
                if not src.is_relative_to(job):raise ValueError('External evidence')
                dst=work/i/src.relative_to(job)
                dst.parent.mkdir(exist_ok=True,parents=True)
                shutil.copy2(src,dst)
            # Only after both sealed readings. Supply bound prior masters required for
            # a visible-change check or an older unresolved issue. No prior scores or text.
            if (job/'recheck.json').is_file():
                prior=read(job/'recheck.json')
                for name in ('review-history/last.json','review-history/'+prior['packet']+'/proof/packet.json'):
                    (work/i/name).parent.mkdir(parents=True,exist_ok=True)
                    shutil.copy2(job/name,work/i/name)
                vetoes=workflow.visual_review.vetoes(prior,pdf.name)
                previous=set(vetoes)
                issues=json.dumps(prior.get('issues',[]),ensure_ascii=False)
                previous.update(re.findall('review-history/([a-f0-9]{64})/',issues))
                for key in sorted(previous):
                    if not re.fullmatch('[0-9a-f]{64}',key):
                        raise ValueError('Invalid prior packet')
                    base=Path('review-history')/key
                    authority=job/base/'proof/packet.json'
                    rel=base/pdf.name
                    if h(authority)!=key or read(authority)[pdf.name]!=h(job/rel):
                        raise ValueError('Unbound prior master')
                    if key in vetoes and h(job/rel)!=vetoes[key]:
                        raise ValueError('Prior PDF differs from visual rejection record')
                    (work/i/rel).parent.mkdir(parents=True,exist_ok=True)
                    shutil.copy2(job/rel,work/i/rel)
                    trace('prior PDF only, after frozen reading '+h(job/rel))
            import verify_style
            selected_previews={Path(b['preview']).name for b in verify_style.rows(job).values()}
            selected_components={item['component'] for item in read(job/'proof/styles.json').get('placements',[])}
            selected_components.update(read(job/a['source']).get('asset') for a in p.get('illustrations',[]) if a.get('tool')=='journal')
            def ignore_unrelated(directory,names):
                relative=Path(directory).relative_to(skill)
                if relative==Path('assets/styles'):return set(names)-selected_previews
                if relative==Path('assets/journal'):return set(names)-selected_components
                return {'__pycache__'}
            shutil.copytree(skill,work/'skill',ignore=ignore_unrelated)
            if p.get('pptx'):shutil.copy2(work/i/'proof/slide.pdf',work/'slide.pdf')
            shutil.copy2(archive/'first-read.json',work/i/'proof/first-read.json')
            if contrast:shutil.copy2(archive/'contrast-read.json',work/i/'proof/contrast-read.json')
            if (work/i/'proof/comparison.pdf').is_file():
                import fitz
                from verify_comparison import job_check
                result=job_check(work/i)
                dst=work/'identity.json'
                dst.write_text(json.dumps(result,ensure_ascii=False,indent=2))
                shutil.copy2(dst,archive/'identity.json')
                with fitz.open(work/i/'proof/comparison.pdf') as spread:
                    for page in spread:
                        rendered=work/('comparison-%d.png'%(page.number+1))
                        page.get_pixmap(matrix=fitz.Matrix(1.8,1.8)).save(rendered)
                        trace('comparison rendering after frozen readings '+h(rendered))
            released=True;trace('full job and rubric released')
            (work/'second.txt').write_text(second)
        time.sleep(.25)
print('Session',work,flush=True)
if (work/'summary.txt').is_file() and not (work/'summary.txt').is_symlink():shutil.copy2(work/'summary.txt',archive)
if (proc.returncode and not recovered) or not released:raise RuntimeError('Incomplete review. See '+str(log))
if workflow.bundle(job,locked,pdf)!=read(proof/'packet.json') or (job/'verdict.json').exists() or (job/'referee.md').exists():raise RuntimeError('Job changed during review')
for n in ['referee.md','verdict.json']:
    if not (work/i/n).is_file() or (work/i/n).is_symlink():raise RuntimeError('Missing or invalid report '+n)
v=read(work/i/'verdict.json')
if recovered and (v['figures'][0]['verdict']!='revise' or not stalled_rejection()):raise ValueError('Recovery cannot approve a figure or import a changed report')
if v['reviewer']!=reviewer or v['packet_sha256']!=dig:raise ValueError('Reviewer or packet mismatch')
if h(proof/'packet.json')!=dig or h(work/i/'proof/first-read.json')!=h(archive/'first-read.json'):raise ValueError('Modified packet or initial reading')
if contrast and h(work/i/'proof/contrast-read.json')!=h(archive/'contrast-read.json'):
    raise ValueError('Modified contrast response')
for n in ['referee.md','verdict.json','proof/first-read.json']+(['proof/contrast-read.json'] if contrast else []):
    shutil.copy2(work/i/n,job/n)
    if '/' not in n:shutil.copy2(work/i/n,archive)
row=read(job/'verdict.json')['figures'][0]
print(row.get('scores'),row['verdict'],row.get('issues',[]),flush=True)
if row['verdict']=='pass' and workflow.content_design.explanatory(p):
    workflow.science_check(job)
    print('Scientific reading complete. Obtain the separate visual review and run workflow.py accept on the original job.')
elif row['verdict']=='pass':
    subprocess.run([sys.executable,'-B',skill/'scripts/workflow.py','accept',job,'--target',p['family']],check=True)
else:print('Run workflow.py revise before editing.')
if work.name.startswith('reading_') and work.parent==Path(tempfile.gettempdir()).resolve():shutil.rmtree(work)
