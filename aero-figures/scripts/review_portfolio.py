"""Read-only diagnostics for selected single-figure review directories. Never issues approval."""
from pathlib import Path
from collections import Counter, defaultdict
import argparse
import hashlib
import json


def load(path):
    return json.loads(path.read_text(encoding='utf-8'))


def digest(path):
    h = hashlib.sha256()
    with path.open('rb') as stream:
        for block in iter(lambda: stream.read(1048576), b''):
            h.update(block)
    return h.hexdigest()


def entry(job):
    if not (job/'plan.json').resolve().is_relative_to(job):
        raise ValueError('external plan')
    plan = load(job/'plan.json')
    key = plan['id']
    if not isinstance(key, str) or Path(key).name != key or key in ('', '.', '..'):
        raise ValueError('invalid figure identifier')
    master = job/(key+'.pdf')
    files = [master, job/'proof/packet.json', job/'proof/first-read.json']
    science, visual_file = job/'verdict.json', job/'visual-review.json'
    if any(not f.resolve().is_relative_to(job) for f in [*files, science, visual_file]):
        raise ValueError('external input')
    if not science.exists() and not science.is_symlink() and visual_file.is_file():
        # A visual veto may end a round before any scientific reading. Never infer a pass.
        import visual_review
        if load(visual_file).get('verdict') != 'revise':
            raise ValueError('missing scientific verdict')
        sources = [job/'proof/comparison.pdf', *(job/r['file'] for r in plan['references'])]
        if any(not f.resolve().is_relative_to(job) for f in sources):
            raise ValueError('external visual input')
        v = visual_review.verify(job, plan, master, None, accepting=False)
        if not v or v['verdict'] != 'revise':
            raise ValueError('invalid visual rejection')
        return dict(path=str(job), family=plan['family'], pdf=v['sha256'], packet=v['packet_sha256'],
                    decision='revise', science=None, visual='revise', scores=[], reviewer=None,
                    visual_reviewer=v['reviewer'], exemplar_positions=[])
    evidence = load(science)
    row, = evidence['figures']
    if evidence.get('independent') is not True or row['id'] != key:
        raise ValueError('review identity')
    sha, packet, reading = map(digest, files)
    if (sha, packet, reading) != (row['sha256'], evidence['packet_sha256'], row['first_read_sha256']):
        raise ValueError('PDF, review packet or first reading differs from report')
    scores = row.get('scores') or []
    if scores and (len(scores)!=5 or any(type(n) is not int or n not in range(5) for n in scores)):
        raise ValueError('invalid rating')
    decision = row['verdict']
    if decision not in ('revise','pass') or (decision=='pass' and not scores):
        raise ValueError('missing decision or passing scores')
    visual = None
    if visual_file.is_file():
        v = load(visual_file)
        if v.get('sha256') != sha or v.get('packet_sha256') != packet:
            raise ValueError('different visual review packet')
        visual = v['verdict']
        if visual not in ('revise','pass'):
            raise ValueError('invalid visual decision')
    if visual == 'revise':
        decision = 'revise'
    return dict(path=str(job), family=plan['family'], pdf=sha, packet=packet, decision=decision,
                science=row['verdict'], visual=visual, scores=scores, reviewer=evidence.get('reviewer'),
                exemplar_positions=sorted((row.get('exemplars') or {}).keys()))


def audit(jobs):
    """No recursive library scan. Inspect only named jobs and their attached archives."""
    current, archives = defaultdict(list), defaultdict(dict)
    excluded = {}
    seen = set()
    for path in sorted({Path(d).resolve() for d in jobs}):
        for folder in [path, *sorted((path/'review-history').glob('*'))]:
            if not folder.is_dir() or folder.is_symlink():
                if folder == path:
                    excluded[str(folder)] = 'missing job'
                continue
            try:
                r = entry(folder)
                if folder != path:
                    if folder.name != r['packet'] or r['decision']!='revise':
                        raise ValueError('archive identity or disposition')
                    archives[str(path)][r['packet']] = r
                else:
                    current[r['pdf']].append(r)
            except (OSError, AttributeError, KeyError, TypeError, ValueError) as exc:
                excluded[str(folder)] = str(exc)
    by_family, grouped, selected = defaultdict(Counter), [], {}
    for sha, rows in sorted(current.items()):
        family = {r['family'] for r in rows}
        family = next(iter(family)) if len(family)==1 else 'conflicting families'
        decisions = {r['decision'] for r in rows}
        decision = next(iter(decisions)) if len(decisions)==1 else 'split'
        prior = {k:v for r in rows for k,v in archives[r['path']].items()}
        for k in prior: seen.add(k)
        metrics = by_family[family]
        metrics['pdfs'] += 1
        metrics[decision] += 1
        if decision=='pass':
            selected.update(prior)
            metrics['pass_with_revisions'] += int(bool(prior))
            metrics['pass_exactly_18'] += int(all(sum(r['scores'])==18 for r in rows))
            for i in range(5):
                metrics['pass_all_full_'+str(i+1)] += int(all(r['scores'][i]==4 for r in rows))
        grouped.append(dict(pdf=sha, family=family, decision=decision, reports=rows,
                            earlier_packets=sorted(prior),
                            same_pdf_as_rejection=sorted(k for k,v in prior.items() if v['pdf']==sha)))
    totals = sum(by_family.values(), Counter())
    scored = [r for r in selected.values() if r['scores']]
    return dict(scope='Only named jobs. Hash matches establish file identity only. No quality or acceptance verdict.',
                totals=dict(totals), families=dict(by_family), records=grouped,
                archived_packets_with_current_record=len(seen),
                preceding_passes=len(selected),
                preceding_passes_visual_only=sum(r['science'] is None for r in selected.values()),
                preceding_passes_scored=len(scored),
                preceding_passes_high_score=sum(sum(r['scores'])>=18 for r in scored),
                unverified=excluded)


if __name__=='__main__':
    ap=argparse.ArgumentParser(description=__doc__)
    ap.add_argument('jobs',type=Path,nargs='+',help='Exact current job directories, excluding archived copies')
    print(json.dumps(audit(ap.parse_args().jobs),ensure_ascii=False,indent=2))
