"""Surface structural passages from screened inputs before the author selects a claim."""
import argparse
import json
from pathlib import Path
import re

from content_design import check, explain, norm

# Retrieval cues only. Neither a hit nor its absence decides scientific relevance.
PATTERNS = {
    'assembly': r'\b(?:consists? of|compris\w*|composed of|in series|in parallel|cascad\w*|stages?|branches|subsystems?|subassembl\w*|multistage|hierarch\w*|two paths?|topolog\w*)\b|组成|串联|并联|级联|分支|子系统|多级|拓扑|分层',
    'scale': r'\b(?:multi[- ]?(?:scale|resolution)\w*|(?:down|up|re)[- ]?sampl\w*|coarsen\w*|refine(?:s|d|ment)?|expands?|contracts?|nested|pyramid\w*|taper\w*)\b|多尺度|多分辨率|降采样|上采样|下采样|嵌套|逐级|加密|粗化|缩放',
    'coupling': r'\b(?:coupl\w*|branch\w*|bypass\w*|feeds?|fed into|condition(?:s|ed|ing)? (?:on|by)|feedback|senses?|actuates?|routes?|returns? (?:to|power)|bidirectional|shared|recirculat\w*|concatenat\w*|merg\w*|cross[- ](?:link|coupl|feed|attention|flow|connect|channel|modal|talk|wiring)\w*|split\w*|connect\w*|synchroniz\w*)\b|感测|双向|回馈|共享|耦合|连接|回流|旁路|支路|汇合|反馈|拼接|融合|分流|交互|调制'
}

def applies(plan):
    family = plan.get('family')
    return (plan.get('style', {}).get('primary') if family == 'mixed' else family) == 'architecture'

def passages(job):
    base = Path(job).resolve() / 'inputs'
    if not base.is_dir() or base.is_symlink():
        return
    seen = set()
    for path in sorted(base.rglob('*')):
        if path.is_symlink() or not path.resolve().is_relative_to(base) or not path.is_file():
            continue
        if path.suffix.lower() not in {'.txt', '.md', '.rst'} or path.stem in {'task','reviewer-brief'}:
            continue
        with path.open(encoding='utf8',errors='replace') as src:
            for line in src:
                for sent in re.split(r'(?<=[.!?])\s+|(?<=[。！？])',line.strip()):
                    if not sent or sent in seen:
                        continue
                    seen.add(sent)
                    for role, pattern in PATTERNS.items():
                        hit = re.search(pattern,sent,re.I)
                        if hit:
                            yield role, dict(source=path.relative_to(base.parent).as_posix(),
                                             excerpt=sent if len(sent)<=320 else sent[max(0,hit.start()-145):hit.end()+165])

def collect(job):
    cues = {}
    for key, record in passages(job):
        group = cues.setdefault(key,[])
        if record not in group:
            group.append(record)
    return cues

def seed(job):
    # Keep exact excerpts out of model-generated JSON. Never decide relevance here.
    return {role if i==1 else f'{role}.{i}':row
            for role,group in collect(job).items() for i,row in enumerate(group,1)}

def validate(job,plan):
    if not applies(plan):
        return
    cues = collect(job)
    records = plan['content'].get('structure',{})
    check(isinstance(records,dict),'content.structure should map source roles to views')
    missing = sorted(set(cues)-set(records))
    check(not missing,'unexamined structure '+str(missing)+'. Run scripts/structure_evidence.py JOB and read references/contributions.md')
    choices = plan['figure_form']['panel_choices']
    views = {v['key']:v for v in plan['subfigures'] if v['use']}
    rows = plan['content']['contributions']
    root = Path(job).resolve()
    covered=set()
    for identifier,row in records.items():
        role=identifier.split('.',1)[0]
        explain(row,'source excerpt')
        source = row['source']
        f = (root/source).resolve()
        check(source in plan['inputs'] and f.is_relative_to(root/'inputs') and f.is_file()
              and f.suffix.lower() in {'.txt','.md','.rst'} and f.stem not in {'task','reviewer-brief'}
              and row['excerpt'] in f.read_text(encoding='utf8',errors='replace'),
              'use an exact, staged scientific passage for '+role)
        if role in cues:
            check(re.search(PATTERNS[role],row['excerpt'],re.I),'quote the structural evidence for '+role)
        covered.add((role,source,row['excerpt']))
        if 'exclude' in row:
            check(row['exclude'] in {'outside','incidental','unsupported'},'classify the exclusion for '+role)
            explain(row,'reason retained')
            check(not row.get('view') and norm(row['reason'])!=norm(row['retained']),'separate omission from retained structure for '+role)
            continue
        explain(row,'view trace swap')
        key = row['view']
        check(key in views and source in views[key]['sources'],'bind '+role+' to a visible view and its source')
        decisions = {x['decision'] for x in rows if x.get('view')==key and x['source']==source}
        check('internal' in decisions or (role=='coupling' and 'interface' in decisions),
              'link '+role+' to a structural contribution, not a sample or unrelated handoff')
        check(norm(row['trace'])!=norm(row['swap']),'test a changed path for '+role)
        basis = choices[key]['depiction']['basis']
        if basis=='formal' and role=='scale':
            check(choices[key]['depiction']['encoding'] in {'scale','arrangement','correspondence'},
                  'show the actual change of scale, not a local rule or interval')
    remaining=[(role,r['source'],r['excerpt']) for role,group in cues.items() for r in group
               if (role,r['source'],r['excerpt']) not in covered]
    check(not remaining,'unmapped passage(s), add role.suffix records or explain exclusions: '+str(remaining[:2]))
    if records and all('exclude' in row for row in records.values()):
        explain(plan['content'],'structure_scope')

def questions(plan):
    if not applies(plan):
        return {}
    tests={'reading.system':'Independently reconstruct the central assembly from the sources, including any structural evidence the cue search missed. With names hidden, trace the working parts and their connections to the overall path. Could a different assembly keep the same local operation and pictures? Reject a missing structural level, detached branch or unsupported detail.'}
    if plan.get('result_images') or any(v.get('inset_id') for v in plan.get('subfigures',[])):
        tests['reading.inset']='At final size, recover the task without headings and identify the specific feature that motivates the operation. Identify what only the explanatory picture makes visible and what removing it changes. Reject a false data role, detached action or decorative substitute. Check each excerpt against the parent and shared key, including comparable conditions, masks, units and time.'
    for role,row in plan.get('content',{}).get('structure',{}).items():
        check_text=('Test the exclusion and what is lost against the user scope.' if 'exclude' in row
                    else 'Trace the indicated change in '+row['view']+' on the unlettered and normal proof. Test the proposed substitution.')
        tests['structure.'+role]=row['source']+' ['+row['excerpt'][:90]+'] '+check_text
    if plan.get('content',{}).get('shared_picture'):
        key=plan['content']['subject_view']['view']
        basis=plan['figure_form']['panel_choices'][key]['depiction']['basis']
        feature='illustrated action without implying measurement' if basis=='schematic' else 'observation against the original data'
        tests['reading.shared_picture']='Locate the subject and independently verify the '+feature+'. Reject duplicate cues.'
    for key,reason in plan.get('content',{}).get('routine_views',{}).items():
        tests['routine.'+key]='Inspect the single rendering against '+reason['fixed_by']+'. Reject if unresolved: '+reason['failure']
    return tests

if __name__=='__main__':
    parser=argparse.ArgumentParser(description=__doc__)
    parser.add_argument('job',type=Path)
    parser.add_argument('--seed',action='store_true',help='print source and excerpt fields for a new content.structure')
    args=parser.parse_args()
    print(json.dumps((seed if args.seed else collect)(args.job),ensure_ascii=False,indent=2))
