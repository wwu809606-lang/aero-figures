"""Validate a separate reviewer's visual evidence. The CLI stages a score-blind copy only."""
import argparse
import hashlib
import json
from pathlib import Path
import re
import shutil

from content_design import explanatory, norm

CHECKS = ('function', 'fidelity', 'hierarchy', 'typography_spacing', 'coherence', 'transfer')
EXTRA = {'function': 'first', 'transfer': 'task', 'typography_spacing': 'tighten'}
REPORT = 'visual-review.json'
MAIN_ROLES = ('main_relation', 'central_subject')
OTHER_ROLES = ('support', 'prose', 'frames', 'unclear')
PRINT_FILE = 'print-look.json'
PRINT_IMAGE = 'proof/colour.png'
PRINT_FIELDS = 'feature unaided_relation with_support without_support'
CRAFT_GRADES = ('strong', 'adequate', 'weak')
GENERIC_WORDS = set((
    'a an the is are at both not no none all size print readable good fine very looks clear '
    'competing competition competitor reading conflict issues strong weak adequate craft verified '
    'ok pass test feature effect visible with without support still'
).split())


def sha(path):
    return hashlib.sha256(path.read_bytes()).hexdigest()


def read(path):
    def unique(pairs):
        check(len(dict(pairs)) == len(pairs), 'duplicate JSON field')
        return dict(pairs)
    return json.loads(path.read_text(encoding='utf8'), object_pairs_hook=unique)


def production(packet):
    """The workflow binds this validator in the packet, outside reviewer control."""
    return 'skill/visual_review.py' in packet and packet['skill/visual_review.py'] == sha(Path(__file__))


def check(ok, message):
    if not ok:
        raise ValueError('Visual review: ' + message)


def evidence(record, fields):
    check(isinstance(record, dict), 'expected record for ' + fields)
    for field in fields.split():
        text = record.get(field)
        check(isinstance(text, str) and norm(text) not in
              {'', field, 'tbd', 'todo', 'na', 'none', 'pass', 'yes', 'ok', 'true',
               'false', 'no', 'unknown', 'placeholder', 'fine', 'good', 'looksgood',
               '通过', '合格', '无', '无问题', '不适用', '良好', '一致', '正常', '合理', '无需调整'},
              'describe ' + field)


def identity(name):
    check(isinstance(name, str) and norm(name), 'missing reviewer identity')
    return norm(name)


def refs(job, plan):
    return {r['file']: sha(job / r['file']) for r in plan['references']}


def distinct(rows, field):
    texts = [norm(r[field]) for r in rows]
    check(len(set(texts)) == len(texts), 'give distinct observations for ' + field)


def observations(record, fields, key):
    evidence(record, fields)
    texts = [norm(record[f]) for f in fields.split()]
    check(len(set(texts)) == len(texts), 'separate the visual observations for ' + key)


def grounded(record, fields, seen):
    """Catch copies, single labels and verdicts. Humans check meaning against the marks."""
    evidence(record, fields)
    for key in fields.split():
        text = record[key]
        value = norm(text)
        words = set(re.findall(r'[^\W\d_]+', text.casefold()))
        phrase = len(words) > 1 or re.search(r'[\u3400-\u9fff]', text)
        check(phrase and words - GENERIC_WORDS and len(set(value)) > 1 and value not in seen and value not in
              {norm(key), 'mainrelation', 'centralsubject', 'asabove', 'notapplicable', '无歧义', '没有问题'},
              'give a distinct concrete observation for ' + key)
        seen.add(value)


def prior_text(report):
    """Do not reuse a checklist answer as a new observation."""
    def strings(value):
        if isinstance(value, dict):
            for item in value.values():
                yield from strings(item)
        elif isinstance(value, list):
            for item in value:
                yield from strings(item)
        elif isinstance(value, str):
            yield norm(value)
    ordinary = {k: v for k, v in report.items() if k not in ('craft', 'readability', 'composition')}
    ordinary['composition'] = {k: v for k, v in report.get('composition', {}).items() if k != 'recovery'}
    return set(strings(ordinary))


def check_finish(report):
    seen = prior_text(report)
    recovery = report.get('composition', {}).get('recovery')
    if recovery:
        seen.update(norm(recovery[k]) for k in PRINT_FIELDS.split())
    readability = report.get('readability')
    evidence(readability, 'location')
    seen.add(norm(readability['location']))
    grounded(readability, 'test', seen)
    check(readability.get('passed') is True, 'unresolved print readability')
    craft = report.get('craft')
    evidence(craft, 'location')
    check(craft.get('grade') in CRAFT_GRADES, 'grade craft separately from readability')
    seen.add(norm(craft['location']))
    grounded(craft, 'feature effect', seen)


def flagged_views(job, plan):
    """Locate prompts for inspection. A flag alone cannot decide a review."""
    views = read(job / 'proof/layout.json').get('spacing', {}).get('views')
    expected = {v['key'] for v in plan['subfigures'] if v['use']}
    check(isinstance(views, dict) and set(views) == expected,
          'renew spacing measurements for every enabled view')
    flagged = set()
    for key, entry in views.items():
        check(isinstance(entry, dict) and isinstance(entry.get('flags'), list),
              'missing spacing flags for ' + key)
        if entry['flags']:
            flagged.add(key)
    return flagged


def visual_repairs(record):
    """Number the full review list before projecting required visual items."""
    for number, item in enumerate(record.get('issues', []), 1):
        if item.get('origin') == 'visual' and item.get('severity') == 'required':
            yield number, item


def repair_keys(job):
    original, staged = job/'recheck.json', job/'visual-recheck.json'
    if original.is_file():
        return [f'recheck.{n}' for n, _ in visual_repairs(read(original))]
    if not staged.is_file():
        return []
    # Older copies kept the full required list. Only those can use local positions.
    packet = job/'proof/packet.json'
    current = packet.is_file() and production(read(packet))
    numbers = []
    for position, item in visual_repairs(read(staged)):
        number = item.get('number', None if current else position)
        check(type(number) is int and number > (numbers[-1] if numbers else 0),
              'missing, duplicate or unordered visual repair number')
        numbers.append(number)
    return [f'recheck.{n}' for n in numbers]


def check_repairs(job,report):
    expected=repair_keys(job)
    replies=report.get('repairs',{})
    check(isinstance(replies,dict) and set(replies)==set(expected),
          'reinspect all visual repairs '+str(expected))
    for key,reply in replies.items():
        evidence(reply,'location evidence')
        check(reply.get('passed') is True,'visual issue still open '+key)
    distinct(replies.values(),'evidence')


def subject_fields(plan):
    data = plan.get('content') or {}
    if not data.get('subject_view'):
        return ''
    return 'wordless correspondence text_need' + (' replacements' if data.get('text_replacements') else '')


# One additional judgement within the existing visual review. The PDF cues
# locate suspects. They do not decide whether an alignment is intentional.
COMPOSITION_OPTIONS={
    'division': ('shared_datum','continuous_path','distinct_questions'),
    'wording': ('local_labels','essential_notation'),
    'inset': ('subordinate','central_subject','absent')
}

def composition_template(layout=None):
    row=dict(first_role=None,first_view=None,**{k:dict(decision=None,test=None) for k in COMPOSITION_OPTIONS})
    row['inset']['view']=None
    if layout and layout.get('placement',{}).get('traversals'):
        row['crossing']=dict(inspection=None,clear=None)
    if layout and layout.get('relations'):
        row['handoff']=dict(relation=None,origin=None,carried=None,receiver=None,wrong=None,verified=None)
    if layout and (layout.get('images',0)>1 or len(layout.get('pictures',{}))>1):
        row['inset']['set_test']=dict(correspondence=None,removal=None,verified=None)
    if layout and layout.get('trials'):
        row['trials']={k:dict(change=None,tradeoff=None,passed=None) for k in layout['trials']}
    return row

def check_composition(report,layout,checks):
    part=report.get('composition')
    check(isinstance(part,dict),'supply the framework composition verdict')
    role=part.get('first_role')
    first=part.get('first_view')
    if role in MAIN_ROLES:
        check('recovery' not in part, 'unexpected recovery for a main first fixation')
        if layout.get('main_views'):
            check(first in layout['main_views'],'locate the first fixation in an enabled main view')
    else:
        recovery=part.get('recovery')
        check(role in OTHER_ROLES and isinstance(recovery,dict),
              'off-target first fixation requires an independent print reading')
        check(report.get('independent') is True and report.get('blind_to_science') is True
              and recovery.get('reviewer')==report.get('reviewer') and report.get('reviewer'),
              'independent print reading by the same visual reviewer required')
        check_recovery(recovery, prior_text(report) | {norm(checks['function']['first'])})
        main=recovery.get('main_view')
        check(isinstance(main,str) and main in layout.get('main_views',())
              and layout.get('pictures',{}).get(main,{}).get('role','main')=='main',
              'locate the recovered feature in an enabled main view')
    seen={norm(checks['function']['first'])}
    for key,options in COMPOSITION_OPTIONS.items():
        item=part.get(key)
        evidence(item,'test')
        check(item.get('decision') in options,'unresolved '+key+' in the rendered framework')
        text=norm(item['test'])
        check(len(set(text))>1 and text not in seen and text not in {norm(k) for k in options},
              'record a separate visual test for '+key)
        seen.add(text)
    requirements=composition_template(layout)
    if 'crossing' in requirements:
        item=part.get('crossing')
        evidence(item,'inspection')
        check(norm(item['inspection']) not in seen and item.get('clear') is True,
              'inspect the flagged intersections and clear only unambiguous marks')
    if 'handoff' in requirements:
        trace=part.get('handoff')
        observations(trace,'origin carried receiver wrong','handoff')
        check(trace.get('relation') in layout['relations'],'identify an actual declared relation')
        check(trace.get('verified') is True,'unresolved handoff at the visible receiver')
    if 'set_test' in requirements['inset']:
        group=part['inset'].get('set_test')
        observations(group,'correspondence removal','set_test')
        check(group.get('verified') is True,'unresolved image set or competing gallery')
        check(all(norm(group[k]) not in seen for k in ('correspondence','removal')),
              'test the set separately from the single-picture decision')
    if layout.get('trials'):
        answers=part.get('trials')
        check(isinstance(answers,dict) and set(answers)==set(layout['trials']),'compare every rendered variant')
        for key,entry in answers.items():
            observations(entry,'change tradeoff',key)
            check(all(len(set(norm(entry[k])))>1 for k in ('change','tradeoff')),
                  'describe a visible difference and its cost for '+key)
            check(entry.get('passed') is True,'unresolved layout variant '+key)
        distinct(answers.values(),'change')
    choice=part['inset']['decision']
    pics=layout.get('pictures',{})
    view=part['inset'].get('view')
    if pics or layout.get('images') or layout.get('largest_detail_region'):
        check(choice!='absent','inspect the actual picture or detail region')
    if pics:
        check(isinstance(view,str) and view in pics,'name an enabled picture view')
    if 'competing' in part['inset']:
        check(part['inset']['competing'] is False, 'unresolved or dominant supporting picture')
    if choice=='absent':
        check(not view,'unexpected inset view for absent')
    if choice=='central_subject':
        check(part['first_role']=='central_subject','distinguish central evidence from competing support')
        if pics:
            check(pics[view].get('role')!='support' and view==first,
                  'a supporting view cannot become the first subject by relabelling')

def level_fields(job):
    # The signed layout distinguishes new proofs from previously frozen ones.
    return 'levels accents' if read(job/'proof/layout.json').get('review_levels') else ''


def view_fields(job, plan):
    """Share source and spacing requirements with the unsigned review template."""
    import medium
    roles = medium.roles(plan)
    flagged = flagged_views(job, plan)
    fields = {k: 'mark loss' for k in roles}
    from contributions import applies
    if level_fields(job) and applies(plan):
        details = {s['key'] for s in plan['subfigures'] if s.get('role')=='support'}
        example = plan.get('content', {}).get('example') or {}
        if example.get('decision') == 'show':
            details.add(example['view'])
        details.update(s['view'] for s in plan.get('result_images', []))
        for key in details.intersection(fields):
            fields[key] += ' substitution'
    for key in plan.get('figure_form',{}).get('supporting_views',{}):
        if key in fields:
            fields[key] += ' owner_trace level_change'
    for key, role in roles.items():
        if role == 'schematic':
            tools = {a['tool'] for a in plan['illustrations'] if a['view'] == key}
            if 'ImageGen' in tools:
                fields[key] += ' prompt'
            if 'journal' in tools:
                fields[key] += ' source'
            fields[key] += ' projection'
        if key in flagged:
            fields[key] += ' tighten'
    return fields


def verify_exemplars(plan, row):
    """The five internal scores remain separate from the visual veto."""
    if not explanatory(plan):
        return
    expected = {str(i) for i, score in enumerate(row['scores'], 1) if score == 4}
    entries = row.get('exemplars', {})
    check(isinstance(entries, dict) and set(entries) == expected,
          'provide an exemplar for each and only each 4/4: ' + str(sorted(expected)))
    paths = {r['file'] for r in plan['references']}
    for entry in entries.values():
        evidence(entry, 'reference there here feature')
        check(entry['reference'] in paths, '4/4 needs a staged exemplar')
    distinct(entries.values(), 'feature')


def previous(job):
    retry = job / 'recheck.json'
    if not retry.is_file():
        return set()
    data = read(retry)
    return {identity(r) for r in data.get('reviewers') or [data['reviewer']]}


def verify(job, plan, pdf, scientific_reviewer, *, accepting):
    """On revision, require a bound, actionable rejection even if no scores were given."""
    if not explanatory(plan):
        return None
    path = job / REPORT
    if not path.exists() and not accepting:
        return None  # A scientific rejection suffices to start revision.
    check(path.is_file(), 'missing independent visual-review.json')
    report = read(path)
    check(isinstance(report, dict), 'one report per figure')
    reader = identity(report.get('reviewer'))
    check(report.get('independent') is True and report.get('blind_to_science') is True,
          'independent reviewer who has not seen the scientific reading or verdict required')
    if scientific_reviewer is not None:
        check(reader != identity(scientific_reviewer), 'two distinct reviewers required')
    check(report.get('id') == plan['id'] and report.get('sha256') == sha(pdf),
          'wrong figure or PDF')
    check(report.get('packet_sha256') == sha(job / 'proof/packet.json'), 'wrong packet')
    check(report.get('comparison_sha256') == sha(job / 'proof/comparison.pdf'),
          'wrong comparison proof')
    files = refs(job, plan)
    check(report.get('references') == files, 'bind every staged reference file')
    verdict = report.get('verdict')
    check(verdict in ('pass', 'revise'), 'choose pass or revise')
    issues = report.get('issues')
    check(isinstance(issues, list), 'list issues')
    for issue in issues:
        evidence(issue, 'location problem change retest')
        check(issue.get('severity') in ('required', 'optional'), 'invalid severity')
    required = [it for it in issues if it['severity'] == 'required']
    if verdict == 'revise':
        check(not accepting, 'independent visual veto')
        check(required, 'visual rejection needs a required repair')
        return report
    check(not required, 'unresolved visual repair')
    check_repairs(job,report)
    if accepting:
        used = previous(job)
        check(reader not in used and identity(scientific_reviewer) not in used,
              'commission fresh reviewers after revision, without exchanging roles')
    checks = report.get('checks')
    check(isinstance(checks, dict) and set(checks) == set(CHECKS),
          'inspect all six visual dimensions')
    for key, item in checks.items():
        evidence(item, 'reference there here')
        observations(item, 'evidence gap ' + EXTRA.get(key, ''), key)
        check(item['reference'] in files, 'unstaged comparison in ' + key)
        check(item.get('passed') is True, 'unresolved gap in ' + key)
    if subject_fields(plan):
        observations(checks['function'], 'first ' + subject_fields(plan), 'function')
    if level_fields(job):
        observations(checks['hierarchy'], level_fields(job), 'hierarchy')
    diagnostics=read(job/'proof/layout.json').get('composition')
    current=production(read(job/'proof/packet.json'))
    if current:
        from structure_evidence import applies
        check((diagnostics is not None)==applies(plan), 'missing or unexpected composition proof')
    if diagnostics is not None:
        check_composition(report,diagnostics,checks)
        check_first(job,plan,report)
    elif current:
        check('composition' not in report, 'unexpected composition report')
    if current or 'craft' in report or 'readability' in report:
        check_finish(report)
    distinct(checks.values(), 'evidence')
    distinct(checks.values(), 'gap')
    views = report.get('views')
    fields = view_fields(job, plan)
    check(isinstance(views, dict) and set(views) == set(fields), 'inspect each enabled view')
    names_only = {norm(text) for a in plan.get('illustrations', [])
                  for f in ('tool', 'file', 'prompt', 'source', 'reference')
                  if isinstance(a.get(f), str) for text in (a[f], Path(a[f]).name)}
    for key, names in fields.items():
        view = views[key]
        observations(view, names, key)
        for field in {'source', 'prompt', 'projection'}.intersection(names.split()):
            check(norm(view[field]) not in names_only, 'inspect the actual ' + field + ' for ' + key)
        check(view.get('passed') is True, 'unresolved view ' + key)
    distinct(views.values(), 'mark')
    distinct((views[k] for k, names in fields.items() if 'tighten' in names), 'tighten')
    import verify_style
    verify_style.verify_visual(job,report,evidence)
    return report


def vetoes(old, name):
    # Earlier records stored only the latest veto.
    refs=dict(old.get('visual_rejections',{}))
    if old.get('visual_veto') and not refs:
        refs[old['packet']]=old['candidate'][name]
    return refs


def require_visible_change(job, pdf, old):
    """Keep every visual rejection active through later science-only revisions."""
    import fitz
    for packet,digest in vetoes(old,pdf.name).items():
        check(len(packet)==64 and set(packet)<=set('0123456789abcdef'),'invalid archived packet')
        prior = job / 'review-history' / packet / pdf.name
        check(prior.is_file() and sha(prior) == digest, 'missing original visual rejection artifact')
        check(sha(pdf)!=digest,'unchanged master after visual rejection')
        with fitz.open(prior) as before, fitz.open(pdf) as after:
            check(before[0].rect != after[0].rect or
                  before[0].get_pixmap(matrix=fitz.Matrix(2, 2)).samples !=
                  after[0].get_pixmap(matrix=fitz.Matrix(2, 2)).samples,
                  'unchanged rendering after visual rejection')


FIRST_FILE = 'first-look.json'
PREVIEWS = ('proof/structure-gray.png','proof/small.png')


def point(xy):
    check(isinstance(xy,list) and len(xy)==2 and all(type(v) in (int,float) and 0<=v<=1 for v in xy),
          'locate the mark using fractional x,y from the top left')


def first_look(record, *, current=False):
    evidence(record,'reviewer first')
    check(record.get('first_role') in MAIN_ROLES + OTHER_ROLES, 'record the unaided first role')
    point(record.get('point'))
    if current:
        check(set(record)=={'reviewer','first','first_role','point','incidental'},
              'record incidental separately, using null if absent')
    if record.get('incidental') is not None:
        observations(record,'incidental first','dominant thumbnail reading')
    return record


def first_path(job,digest):
    return job/'proof'/'.visual-first'/(digest+'.json')


def print_path(job,digest):
    return job/'proof'/'.visual-print'/(digest+'.json')


def print_template(first, width, digest):
    return dict(reviewer=first['reviewer'], packet_sha256=digest, width_mm=width,
                main_point=None, dominant_role=None, competing=None, verified=None,
                **dict.fromkeys(PRINT_FIELDS.split()))


def check_recovery(record, seen):
    check(record.get('verified') is True and record.get('competing') is False
          and record.get('dominant_role') in MAIN_ROLES,
          'unresolved print reading or competing support')
    point(record.get('main_point'))
    grounded(record, PRINT_FIELDS, seen)


def print_look(record, first, width, digest):
    template = print_template(first, width, digest)
    check(isinstance(record,dict) and set(record)==set(template) and
          all(record[k]==template[k] for k in ('reviewer','packet_sha256','width_mm')),
          'use the same independent reader, print width and packet')
    # A reader who cannot recover the main relation must still be able to veto.
    if record['verified'] is not False:
        check_recovery(record, {norm(first['first']), norm(first.get('incidental') or '')})
    return record


def active_crops(plan):
    return (v for v in plan['subfigures'] if v.get('use') and v.get('crop'))


def hits_at(plan,xy):
    x,y=xy
    hits={}
    for v in active_crops(plan):
        l,t,r,b=v['crop']
        if l<=x<=r and t<=y<=b:hits[v['key']]=v.get('role')
    return hits


def first_hits(plan,first):
    return hits_at(plan, first['point'])


def overlapping_support(hits):
    if 'main' not in hits.values():return set()
    return {key for key,value in hits.items() if value=='support'}


def check_owner(hits, part, view, *, support=False, require_main=False):
    if support:
        check(isinstance(view,str) and hits.get(view)=='support', 'identify the actual first supporting view')
    else:
        if hits and set(hits.values())=={'support'}:
            check(False,'the mark falls only in a support view. Revise the hierarchy.')
        mains={k for k,role in hits.items() if role=='main'}
        if require_main or mains:
            check(isinstance(view,str) and view in mains,'mark and enabled main view disagree')
    # A nested crop can include a crossing or background. Resolve the mark itself.
    overlap=overlapping_support(hits)
    if overlap:
        entries=part.get('overlap')
        check(isinstance(entries,dict) and set(entries)==overlap,'resolve each overlapping support at the mark')
        for key,item in entries.items():
            observations(item,'mark reason',key)
            check(item.get('owner')==view, 'conflicting ownership of the supporting detail')
        distinct(entries.values(),'reason')
    else:
        check(not part.get('overlap'), 'unexpected overlap attribution')


def check_first(job,plan,report):
    digest=sha(job/'proof/packet.json')
    current=production(read(job/'proof/packet.json'))
    path=first_path(job,digest)
    check(path.is_file() and not path.is_symlink() and not path.parent.is_symlink(),
          'freeze a visual first look before releasing the full packet')
    first=first_look(read(path),current=current)
    part=report['composition']
    check(identity(first['reviewer'])==identity(report['reviewer']) and
          first['first']==report['checks']['function']['first'] and first['first_role']==part['first_role'],
          'changed first observation, role or reader')
    if current or 'point' in part or 'incidental' in part:
        point(part.get('point'))
        check(first['reviewer']==report['reviewer'] and part['point']==first['point']
              and 'incidental' in part and part['incidental']==first.get('incidental'),
              'changed first point, incidental mark or reviewer')
    role=first['first_role']
    hits=first_hits(plan,first)
    # The main crop inventory is independent of the point and the picture list.
    main_crops=[v['key'] for v in active_crops(plan) if v.get('role')=='main']
    if current:
        check(part['inset'].get('competing') is False,'rule out competing support at print width')
        if part['inset']['decision']=='central_subject':
            check(part['inset'].get('view')==part.get('first_view') and part.get('first_view') in main_crops,
                  'a supporting picture cannot become central')
        if role in OTHER_ROLES and not hits:
            check(part.get('first_view') is None,'do not assign a view outside the first point')
    check_owner(hits,part,part.get('first_view'),support=role=='support',
                require_main=role in MAIN_ROLES and bool(main_crops))
    if role in MAIN_ROLES:
        return
    path=print_path(job,digest)
    check(current and path.is_file() and not path.is_symlink() and not path.parent.is_symlink(),
          'off-target first fixation needs a frozen independent print reading')
    frozen=print_look(read(path),first,plan['width_mm'],digest)
    recovery=part.get('recovery')
    check(isinstance(recovery,dict) and
          {k:v for k,v in recovery.items() if k not in ('main_view','overlap')}==frozen,
          'changed independent print reading')
    check(frozen['verified'] is True, 'unresolved print reading')
    if role=='support':
        check(frozen['main_point']!=first['point'],'cannot reassign the supporting mark to a main view')
    main_hits=hits_at(plan,frozen['main_point'])
    check_owner(main_hits,recovery,recovery.get('main_view'),require_main=True)


def freeze(target,record,label):
    from blind_read import publish
    target.parent.mkdir(exist_ok=True)
    check(not target.is_symlink() and not target.parent.is_symlink(), 'unsafe '+label+' archive')
    if not target.exists():
        publish(target,(json.dumps(record,ensure_ascii=False)+'\n').encode())
    check(read(target)==record,'do not replace a frozen '+label)


def preview(job,destination,packet,digest,release):
    marker=destination/'.preview-packet'
    current=production(packet)
    if not release:
        destination.mkdir(parents=True,exist_ok=False)
        for name in PREVIEWS:
            src,dst=job/name,destination/name
            check(name in packet and src.resolve().is_relative_to(job) and sha(src)==packet[name],
                  'unbound visual preview '+name)
            dst.parent.mkdir(exist_ok=True)
            shutil.copyfile(src,dst)
        marker.write_text(digest+'\n')
        print('Share only the two thumbnails. Save first-look.json with reviewer, first, first_role and point on the dominant unaided reading.',
              'Add incidental for a fleeting mark or null.' if current else '',
              'Then repeat with --release.')
        return False
    check(marker.is_file() and marker.read_text().strip()==digest and not (destination/'proof').is_symlink(),
          'wrong visual preview packet')
    for name in PREVIEWS:
        check(not (destination/name).is_symlink() and sha(destination/name)==packet[name],'changed visual preview')
    source=destination/FIRST_FILE
    check(source.is_file() and not source.is_symlink(),'missing independent first-look.json')
    record=first_look(read(source),current=current)
    if current and not first_path(job,digest).exists():
        check(not (destination/PRINT_IMAGE).exists() and not (destination/PRINT_FILE).exists(),
              'premature print disclosure or response')
    freeze(first_path(job,digest),record,'first look')
    if not current or record['first_role'] in MAIN_ROLES:
        return True
    # No plan, source, view keys or comparison until the print answer is sealed.
    src,dst=job/PRINT_IMAGE,destination/PRINT_IMAGE
    check(PRINT_IMAGE in packet and src.resolve().is_relative_to(job) and sha(src)==packet[PRINT_IMAGE],
          'unbound print preview')
    width=read(job/'plan.json')['width_mm']
    answer=destination/PRINT_FILE
    if not dst.exists():
        check(not answer.exists() and not dst.is_symlink(), 'premature print response')
        shutil.copyfile(src,dst)
        print('Inspect only',PRINT_IMAGE,'at the specified width. Return',PRINT_FILE,
              'before another --release. Use',json.dumps(print_template(record,width,digest)))
        return False
    check(not dst.is_symlink() and sha(dst)==packet[PRINT_IMAGE], 'changed print preview')
    check(answer.is_file() and not answer.is_symlink(),'missing independent '+PRINT_FILE)
    response=print_look(read(answer),record,width,digest)
    freeze(print_path(job,digest),response,'print reading')
    return True


def stage(job, destination, *, release=False):
    """Copy only packet-bound materials. Do not expose either scientific reading or report."""
    plan = read(job / 'plan.json')
    check(explanatory(plan), 'no second review required for this family')
    packet = read(job / 'proof/packet.json')
    check('proof/comparison.pdf' in packet, 'renew proof with the visual comparison')
    digest_packet = sha(job / 'proof/packet.json')
    from composition import applies
    if applies(plan):
        check(packet.get('plan.json')==sha(job/'plan.json'),'stale visual plan')
        if not preview(job,destination,packet,digest_packet,release):return
    else:
        check(not release,'no separate preview to release')
        destination.mkdir(parents=True, exist_ok=False)
    for name, digest in {**packet, 'proof/packet.json': digest_packet}.items():
        rel = Path(name)
        check(rel.parts and not rel.is_absolute() and '..' not in rel.parts, 'invalid packet path')
        if rel.parts[0] in ('rules', 'skill', 'concept') or str(rel) in ('proof/rubric.json', 'proof/contrast.json'):
            continue
        check('review-history' not in rel.parts and rel.name not in
              ('verdict.json', 'referee.md', REPORT, 'contrast-read.json', 'first-read.json',
               '.visual-packet', 'visual-recheck.json', FIRST_FILE, PRINT_FILE),
              'do not expose earlier readings or scores')
        src, dst = job / rel, destination / rel
        check(src.resolve().is_relative_to(job) and sha(src) == digest, 'stale ' + name)
        if str(rel) == 'recheck.json':
            fields = ('origin', 'severity', 'location', 'problem', 'change', 'retest')
            repairs = [dict(number=n, **{f: item[f] for f in fields})
                       for n, item in visual_repairs(read(src))]
            (destination / 'visual-recheck.json').write_text(
                json.dumps({'issues': repairs}, ensure_ascii=False) + '\n', encoding='utf8')
            continue
        dst.parent.mkdir(parents=True, exist_ok=True)
        shutil.copyfile(src, dst)
    (destination / '.visual-packet').write_text(digest_packet + '\n', encoding='ascii')
    print('Preserve the initial observation. Compare originals independently. Return only', REPORT)


if __name__ == '__main__':
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('job', type=Path)
    parser.add_argument('new_directory', type=Path)
    parser.add_argument('--release',action='store_true',help='Freeze the pending visual reading and release the next stage')
    args = parser.parse_args()
    stage(args.job.resolve(), args.new_directory.resolve(),release=args.release)
