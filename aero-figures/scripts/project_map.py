"""Check a design against staged project evidence before choosing artwork."""
import json
import sys
from pathlib import Path

def need(ok, msg):
    if not ok:
        raise ValueError(msg)

def fields(obj, names):
    for name in names.split():
        value = obj.get(name)
        need(isinstance(value, str) and value.strip().lower() not in
             {'', '...', 'tbd', 'todo', 'unknown', 'n/a'}, 'Explain '+name)

def topology(route):
    """Only actual transfers create ordering constraints. Nodes can be listed freely."""
    for stage in route['stages']:
        fields(stage,'key source')
    nodes = [s['key'] for s in route['stages']]
    incoming = {k:set() for k in nodes}
    need(len(nodes)==len(incoming) and len(nodes)>=2, 'List distinct study stages')
    outgoing = set()
    seen = set()
    for edge in route['links']:
        fields(edge, 'key upstream downstream artifact mark')
        a,b = edge['upstream'], edge['downstream']
        need(a in incoming and b in incoming and a!=b, 'Unknown or self-linked stage')
        need(edge['key'] not in seen, 'Duplicate handoff')
        need(edge.get('kind','handoff')=='handoff','Keep non-transfers out of roadmap.links')
        need(edge['mark'].strip().lower() not in {'arrow','line','label','箭头','连线'},'Show the transferred object')
        seen.add(edge['key'])
        outgoing.add(a)
        incoming[b].add(a)
    need(not ('sink' in route and 'sinks' in route), 'Use sink or sinks once')
    ends = route.get('sinks',[route.get('sink')])
    need(isinstance(ends,list) and len(ends)==len(set(ends)) and set(ends)==set(nodes)-outgoing,
         'Give every terminal stage exactly once. Do not add a summary node.')
    todo = {k:v.copy() for k,v in incoming.items()}
    while todo:
        ready = {k for k in todo if not todo[k]}
        need(ready, 'Cyclic stage dependency. Show local iteration inside its stage.')
        todo = {k:v-ready for k,v in todo.items() if k not in ready}
    return incoming, set(ends)

def validate(job, plan, graph=None):
    route = plan['roadmap']
    incoming, ends = graph or topology(route)
    need('evidence' in route, 'Add roadmap.evidence per project-first.md. For archival checks use the original skill version.')
    data = route['evidence']
    fields(data, 'origin scope limits')
    need(data['origin'] in {'repository','brief','publication'}, 'Identify scientific source')
    stages = {s['key']:s for s in route['stages']}
    sources = data['sources']
    refs = {r['file'] for r in plan.get('references',[])}
    for key,item in sources.items():
        fields(item,'file locator excerpt')
        file = item['file']
        path = (job/file).resolve()
        need(file in plan['inputs'] and path.is_relative_to(job/'inputs') and path.is_file(),
             'Stage local source '+key)
        if data['origin']=='repository':
            need(file not in refs, 'A visual exemplar cannot supply a project fact')
        need(item['excerpt'] in path.read_text(encoding='utf8'), 'Missing source excerpt '+key)
    order = {'planned':0, 'implemented':1, 'observed':2}
    for k,s in stages.items():
        fields(s,'status object evidence')
        need(s['status'] in order, 'Distinguish plan, implementation and observation')
        need(sources[s['evidence']]['file']==s['source'], 'Wrong stage evidence '+k)
        support=s.get('support',[])
        need(isinstance(support,list) and set(support)<=set(sources),'Unknown supporting source')
        views=[v for v in plan.get('subfigures',[]) if v.get('use') and k in v['relations']]
        if plan.get('subfigures'):
            need(any(s['source'] in v['sources'] for v in views), 'No view carries stage evidence '+k)
        if k in ends:
            fields(s,'criterion')
        if len(incoming[k])>1:
            fields(s,'join')
            need(s['join'] in [s['evidence'],*support], 'Cite the actual joint operation at '+k)
        if 'comparison' in s:
            fields(s['comparison'],'unit fixed varied assessment')
    for view in plan.get('subfigures',[]):
        if view.get('use') and view.get('purpose')=='criterion':
            need(len(ends.intersection(view['relations']))<=1,'Split unrelated terminal criteria')
    for edge in route['links']:
        a,b = stages[edge['upstream']], stages[edge['downstream']]
        fields(edge,'producer consumer identity use')
        produced,used = sources[edge['producer']],sources[edge['consumer']]
        need(edge['producer'] in [a['evidence'],*a.get('support',[])] and
             edge['consumer'] in [b['evidence'],*b.get('support',[])], 'Check both ends of '+edge['key'])
        need((produced['file'],produced['excerpt'])!=(used['file'],used['excerpt']),
             'Locate separate production and use evidence')
        need(order[a['status']]>=order[b['status']], 'Downstream claim exceeds upstream evidence')
        if 'mapping' in edge:
            need(edge['mapping'] in sources and edge['mapping'] not in (edge['producer'],edge['consumer']), 'Cite the transformation')
        else:
            need(all(edge['identity'] in x['excerpt'] for x in (produced,used)),
                 'Verify a common identifier or cite a mapping for '+edge['key'])
    pairs=set()
    for rel in data.get('context',[]):
        fields(rel,'kind left right reason evidence')
        a,b = rel['left'],rel['right']
        need(a in stages and b in stages and a!=b and rel['evidence'] in sources,'Ground both related stages')
        need(rel['kind'] in {'shared_source','parallel','comparison','constraint','locator'},'Unknown context')
        need(b not in incoming[a] and a not in incoming[b], 'Context pair cannot also be a direct transfer')
        pairs.update((a,b))
    isolated = {k for k in ends if not incoming[k]}
    need(isolated<=pairs, 'Explain why independent studies share the figure')
    return sorted(ends)

if __name__=='__main__':
    try:
        job=Path(sys.argv[1]).resolve()
        print('Study endpoints:',', '.join(validate(job,json.loads((job/'plan.json').read_text()))))
    except (OSError, KeyError, ValueError, TypeError, IndexError, AttributeError) as err:
        sys.exit('Project evidence: '+str(err))
