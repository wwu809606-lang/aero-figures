"""Apply a brief set of local edits to a new sibling of an editable board scene."""
import argparse
import json
import hashlib
from pathlib import Path
from compose_framework import compose


def patch(scene,edits,new):
    if scene.resolve().parent!=new.resolve().parent:
        raise ValueError('Keep the asset base directory unchanged')
    src=scene.read_bytes()
    spec=json.loads(src)
    draft=spec['scene']
    if draft[0]!='board':raise ValueError('Use this for a native board')
    if set(edits)-{'sha256','replace','mechanism','choice','reflow'}:raise ValueError('Unknown field')
    if hashlib.sha256(src).hexdigest()!=edits['sha256']:
        raise ValueError('Stale source, recheck command IDs')
    previous=None
    if 'fixed_marks' in spec:
        import tempfile
        from collections import Counter
        from framework_regions import snapshot,shared,owners
        with tempfile.TemporaryDirectory() as temp:
            paths,records=snapshot(spec,scene.parent,Path(temp),draft)
            previous=compose(draft,paths)
            if records!=spec['binding'] or shared(previous)!=spec['fixed_marks']:
                raise ValueError('Recheck the unmoved selection first')
    if 'reflow' in edits and (edits['reflow'] is not True or previous is None or 'choice' not in edits):
        raise ValueError('Reflow a verified selection with a new placement rationale')
    commands=draft[2]
    touched=set()
    for idx,group in edits['replace']:
        if type(idx)!=int or not 0<=idx<len(commands) or idx in touched:
            raise ValueError('Use each original command index only once')
        if not isinstance(group,list) or not all(isinstance(cmd,list) and cmd for cmd in group):
            raise ValueError('Each replacement is a list of commands')
        touched.add(idx)
    for idx,group in sorted(edits['replace'],reverse=True):
        commands[idx:idx+1]=group
    for key in ('mechanism','choice'):
        if key in edits:
            if not isinstance(edits[key],str) or not edits[key].strip():raise ValueError('Incomplete note')
            spec[key]=edits[key]
    plan=compose(draft,{k:scene.parent/f for k,f in spec.get('assets',{}).items()})
    if previous is not None:
        def images(rec):
            return Counter(m[5] for m in rec['draw'] if m[0]=='i')
        if 'owners' in spec and owners(draft)!=spec['owners']:
            raise ValueError('The assigned image role changed. Make a new comparison')
        if images(previous)!=images(plan):
            raise ValueError('A different selection requires a fresh comparison')
        fixed=shared(plan)
        if fixed!=spec['fixed_marks'] and not edits.get('reflow'):
            raise ValueError('Explicitly request reflow and explain the placement change')
        if edits.get('reflow'):
            spec['fixed_marks']=fixed
            spec['reflow_from']=edits['sha256']
    data=json.dumps(spec,indent=1,ensure_ascii=False,allow_nan=False)+'\n'
    with new.open('x',encoding='utf-8') as out:out.write(data)
    return {'updated':sorted(touched),'inspect':plan['inspect'],'local_moves':plan['local_moves']}


if __name__=='__main__':
    p=argparse.ArgumentParser(description=__doc__)
    p.add_argument('scene',type=Path)
    p.add_argument('edits',type=Path)
    p.add_argument('new_scene',type=Path)
    a=p.parse_args()
    print(json.dumps(patch(a.scene,json.loads(a.edits.read_bytes()),a.new_scene),ensure_ascii=False))
