"""Place real detail and schematic alternatives in one shared framework."""
import argparse
from hashlib import sha256
import json
from pathlib import Path
import tempfile
from framework_draft import write
from framework_options import compare
from framework_regions import snapshot,shared,owners
from compose_framework import compose


def expand(board, keep=None, *, mark=False, illustrations=None):
    """Resolve inset choices into ordinary groups, preserving every surrounding mark."""
    if not isinstance(board, list) or len(board) < 3 or board[0] != 'board':
        raise ValueError('Use one board as the common body')
    if keep is not None and (not isinstance(keep, list) or
            any(not isinstance(item,str) for item in keep) or len(set(keep)) != len(keep)):
        raise ValueError('Supply distinct inset names to retain')
    entries = {}
    if illustrations is None:illustrations={}
    if not isinstance(illustrations,dict) or not all(
            isinstance(v,str) and v.strip() for v in illustrations.values()):
        raise ValueError('Declare the provenance of each approved illustration')

    def assets(a):
        if not isinstance(a,list) or not a:
            return []
        if a[0]=='inset':
            raise ValueError('Keep comparisons independent, with no nested inset choices')
        if a[0]=='image':
            if len(a)!=6 or not isinstance(a[1],str):
                raise ValueError('Use an image ID and placement rectangle')
            return [a[1]]
        return [key for v in a for key in assets(v)]

    def visit(a):
        if not isinstance(a,list) or not a:
            return a
        if a[0]!='inset':
            return [visit(i) for i in a]
        _,name,x,y,real,explanation=a
        if not isinstance(name,str) or not name.strip() or name in entries:
            raise ValueError('Give each change a unique role name')
        if any(not isinstance(branch,list) or not branch for branch in (real,explanation)):
            raise ValueError('Draw both the evidence view and the explanatory alternative')
        keys=assets(real)
        if (not keys or any(k in illustrations for k in keys) or
                any(k not in illustrations for k in assets(explanation))):
            raise ValueError('Keep registered evidence and approved illustration IDs separate')
        entries[name]=keys
        chosen=keep is None or name in keep
        group=['_local' if mark else 'group',x,y,real if chosen else explanation]
        if mark:group.append([name,'sample' if chosen else 'explanation'])
        return group

    scene=visit(board)
    if not entries:
        raise ValueError('Use the normal draft route when there is no comparison to test')
    if keep is not None and not set(keep)<=entries.keys():
        raise ValueError('Unknown inset role')
    return scene,entries


def digest(p):
    return sha256(p.read_bytes()).hexdigest()


def proof(source, destination, *, fontconfig=None, focus=None, background=None):
    source=Path(source).resolve()
    dest=Path(destination).resolve()
    if dest.exists():
        raise FileExistsError(dest)
    spec=json.loads(source.read_text(encoding='utf-8'))
    board=spec['probe']
    art=spec.get('illustrations',{})
    actual,roles=expand(board,mark=True,illustrations=art)
    width=spec.get('print_width_mm',178)
    if width not in (89,178):raise ValueError('Use 89 or 178 mm for a native print proof')
    if focus is None:
        if background is not None:raise ValueError('Supply one role to vary with the background')
        varied=roles
        control,_=expand(board,[],mark=True,illustrations=art)
    else:
        if focus not in roles:raise ValueError('Unknown focus role')
        if background is None:background=[name for name in roles if name!=focus]
        if not isinstance(background,list) or focus in background:
            raise ValueError('Choose fixed real roles separately from the variable role')
        actual,_=expand(board,background+[focus],mark=True,illustrations=art)
        control,_=expand(board,background,mark=True,illustrations=art)
        varied={focus:roles[focus]}
    linkage={key:(source.parent/f).resolve() for key,f in spec.get('assets',{}).items()}
    wanted={key for group in varied.values() for key in group}
    if not wanted<=linkage.keys():
        raise ValueError('A local choice has no registered source')
    original=digest(source)
    dest.parent.mkdir(parents=True,exist_ok=True)
    with tempfile.TemporaryDirectory(dir=dest.parent) as wd:
        root=Path(wd)
        snapshots,records=snapshot(spec,source.parent,root,['board',0,[actual,control]])
        before={k:r['sha256'] for k,r in records.items()}
        real_hashes={h for k,h in before.items() if k not in art}
        if any(before[k] in real_hashes for k in art if k in before):
            raise ValueError('Never relabel evidence as original illustration')
        paths={k:str(p) for k,p in snapshots.items()}
        options=root/'options.json'
        write(options,dict(options=[actual,control],mechanism=spec['mechanism'],
                           assets=paths,print_width_mm=width,details=spec.get('details',[]),
                           sources=spec['sources']+['Alternative illustration '+k+' — '+v
                               for k,v in art.items() if k in records]))
        stage=root/'trial'
        checks=compare(options,stage,fontconfig=fontconfig)
        def outside(side):
            result=json.loads((stage/side/'placement.json').read_text())
            return shared(result)
        fixed=outside('left')
        if fixed!=outside('right'):
            raise ValueError('Keep fixed labels and geometry in the same position in both studies')
        def placements(side,kind,ids):
            layout=json.loads((stage/side/'placement.json').read_text())
            result=[]
            for idx,m in zip(layout['source_index'],layout['draw']):
                if m[0]!='i' or m[5] not in ids:continue
                role,branch=layout.get('inset_roles',{}).get(idx.partition('.~.')[0],(None,None))
                if role not in varied or branch!=kind:continue
                result.append(dict(id=m[5],role=role,box=m[1:5],width_mm=round(m[3]*width/1000,2),
                                   height_mm=round(m[4]*width/1000,2)))
            return result
        units=placements('left','sample',wanted)
        if {r['id'] for r in units}!=wanted or digest(source)!=original or any(
                digest(linkage[k])!=h for k,h in before.items()):
            raise ValueError('Source changed during composition or did not reach the page')
        paired=placements('right','explanation',art)
        write(stage/'evidence.json',dict(roles=roles,rectangles=units,illustration_rectangles=paired,
              input_sha256=original,asset_sha256=before,binding=records,
              fixed=fixed,print_width_mm=width,illustrations=art,focus=focus,background=background,left='registered sample',right='explanatory alternative'))
        if dest.exists():
            raise FileExistsError(dest)
        stage.rename(dest)
    return checks


def select(source, trial, output, keep, rationale):
    """Publish a normal scene from a reviewed comparison, never a new drawing."""
    source,trial,output=map(Path,(source,trial,output))
    if output.exists() or source.parent.resolve()!=output.parent.resolve():
        raise ValueError('Use a new file beside the original source')
    if not isinstance(rationale,str) or not rationale.strip():
        raise ValueError('State the visible gain or the mismatch')
    spec=json.loads(source.read_text(encoding='utf-8'))
    receipt=json.loads((trial/'evidence.json').read_text(encoding='utf-8'))
    art=spec.get('illustrations',{})
    scene,roles=expand(spec['probe'],keep,mark=True,illustrations=art)
    focus=receipt.get('focus')
    if focus is not None:
        background=receipt['background']
        if set(keep)-{focus}!=set(background):
            raise ValueError('Only the focus role varied. Keep the other decisions fixed')
        left=background+[focus]
    else:left=None
    with tempfile.TemporaryDirectory() as wd:
        both=[expand(spec['probe'],choice,illustrations=art)[0] for choice in
              (left,receipt.get('background') or [])]
        _,records=snapshot(spec,source.parent,Path(wd),['board',0,both])
    with tempfile.TemporaryDirectory() as wd:
        paths,binding=snapshot(spec,source.parent,Path(wd),scene)
        fixed=shared(compose(scene,paths))
        if fixed!=receipt.get('fixed'):
            raise ValueError('Reprove a changed surrounding layout')
    if (receipt['input_sha256']!=digest(source) or receipt['roles']!=roles or
            receipt.get('binding')!=records or any(records[k]!=v for k,v in binding.items())):
        raise ValueError('Re-render the changed comparison')
    del spec['probe']
    for k,v in art.items():
        if k in binding:spec['sources'].append('Selected illustration '+k+' — '+v)
    with output.open('x',encoding='utf-8') as f:
        json.dump(dict(spec,scene=scene,choice=rationale,binding=binding,fixed_marks=fixed,owners=owners(scene)),f,ensure_ascii=False,indent=2)


if __name__=='__main__':
    parser=argparse.ArgumentParser(description=__doc__)
    parser.add_argument('source',type=Path)
    parser.add_argument('trial',type=Path)
    parser.add_argument('--fontconfig',type=Path)
    parser.add_argument('--output',type=Path)
    parser.add_argument('--keep',nargs='*')
    parser.add_argument('--why')
    parser.add_argument('--focus')
    parser.add_argument('--background',nargs='*')
    a=parser.parse_args()
    if a.output is None:
        if a.keep is not None or a.why is not None:
            parser.error('Use --output to select the local views')
        proof(a.source,a.trial,fontconfig=a.fontconfig,focus=a.focus,background=a.background)
    elif a.focus is not None or a.background is not None:
        parser.error('Selection already uses the roles recorded during comparison')
    elif a.keep is None:
        parser.error('List retained role names after --keep or leave that list empty')
    else:
        select(a.source,a.trial,a.output,a.keep,a.why)
