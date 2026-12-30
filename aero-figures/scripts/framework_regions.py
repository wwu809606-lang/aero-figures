"""Stage independent lossless regions from a registered pool for local drawing trials."""
import argparse
from pathlib import Path
import re,shutil,json,tempfile
from result_crop import create,verify,digest,extract,identity,decoded


def stage(folder, pool, regions):
    """Preserve parent images, exact rectangles and the crop interpretation."""
    destination=Path(folder).resolve()
    if destination.exists():
        raise FileExistsError(destination)
    if not isinstance(regions,dict) or not regions:
        raise ValueError('Give the source rectangle and meaning of each named region')
    destination.parent.mkdir(parents=True,exist_ok=True)
    with tempfile.TemporaryDirectory(dir=destination.parent) as temp:
        job=Path(temp)/'trial'
        root=job/'inputs'
        root.mkdir(parents=True)
        receipt={}
        for key,spec in regions.items():
            if (not re.fullmatch('[A-Z]{2,8}',key) or key in pool or
                not isinstance(spec,list) or len(spec)!=3):
                raise ValueError('Use a new uppercase region ID, parent, rectangle, and retained context')
            parent,rect,note=spec
            if (not isinstance(parent,str) or parent not in pool or
                    not re.fullmatch('[a-zA-Z0-9_-]+',parent) or not isinstance(note,str) or not note.strip()):
                raise ValueError('Use a registered parent ID and describe the retained context')
            src=Path(pool[parent])
            target=root/('source-'+parent+'.png')
            if not target.exists():
                shutil.copyfile(src,target)
            if digest(target)!=digest(src):
                raise ValueError('Parent changed while preparing evidence')
            item=create(job,'inputs/'+target.name,'inputs/'+key+'.png',rect,parent,note)
            verify(job,item,[str(p.relative_to(job)) for p in root.iterdir()])
            receipt[key]=item
        (job/'regions.json').write_text(json.dumps(receipt,indent=2)+'\n')
        if destination.exists():
            raise FileExistsError(destination)
        job.rename(destination)
    return resolve(destination,pool,regions)


def resolve(folder,pool,regions):
    """Check the recorded samples against the original pool before use."""
    job=Path(folder)
    receipt=json.loads((job/'regions.json').read_text())
    if set(receipt)!=set(regions):
        raise ValueError('Region set changed')
    files=[str(p.relative_to(job)) for p in (job/'inputs').iterdir()]
    out={}
    for key,spec in regions.items():
        item=receipt[key]
        parent,rect,note=spec
        rec=verify(job,item,files)
        if (not rec or [rec['locator'],rec['xyxy'],rec['context']]!=spec or
            rec['file']!='inputs/'+key+'.png' or
            rec['source_sha256']!=digest(Path(pool[parent])) or
            identity(extract(Path(pool[parent]),rect))!=identity(decoded(job/rec['file']))):
            raise ValueError('Parent, rectangle, context or sample changed')
        out[key]=job/rec['file']
    return out


if __name__=='__main__':
    p=argparse.ArgumentParser(description=__doc__)
    p.add_argument('spec',type=Path)
    p.add_argument('dest',type=Path)
    a=p.parse_args()
    data=json.loads(a.spec.read_text(encoding='utf-8'))
    pool={k:a.spec.parent/v for k,v in data['assets'].items()}
    output=stage(a.dest,pool,data['regions'])
    print(json.dumps({k:str(f) for k,f in output.items()},indent=2))


def snapshot(spec,base,dest,scene):
    """Resolve all used assets once, including fixed references and crop metadata."""
    def names(tree):
        if isinstance(tree,list) and tree:
            if tree[0]=='image':
                yield tree[1]
            else:
                for part in tree:
                    yield from names(part)
    pool={k:(Path(base)/v).resolve() for k,v in spec.get('assets',{}).items()}
    groups={}
    for key,info in spec.get('regions',{}).items():
        job=pool[key].parent.parent
        groups.setdefault(job,{})[key]=info
    for job,regions in groups.items():
        for k,p in resolve(job,pool,regions).items():
            if p.resolve()!=pool[k]:
                raise ValueError('Use the registered region file')
    records={}
    paths={}
    selected=set(names(scene)) if scene[0]=='board' else set(pool)
    for i,key in enumerate(sorted(selected)):
        if key not in pool:raise ValueError('Missing asset '+str(key))
        src=pool[key]
        meta=Path(str(src)+'.json')
        rec={}
        if meta.is_file():
            item=json.loads(meta.read_text())
            if isinstance(item,dict) and 'xyxy' in item:
                job=src.parent.parent
                locator=item['locator']
                info=dict(file=str(src.relative_to(job)),locator=locator,
                          crop_record=str(meta.relative_to(job)))
                rec=verify(job,info,[info['file'],info['crop_record'],item['source']])
        if (src.parent.parent/'regions.json').is_file() and src.parent.name=='inputs':
            if not rec:raise ValueError('Missing crop metadata')
        fp=dest/f'input-{i}.png'
        shutil.copyfile(src,fp)
        h=digest(fp)
        if h!=digest(src) or (rec and rec['file_sha256']!=h):
            raise ValueError('Source changed while staging')
        paths[key]=fp
        records[key]=dict(sha256=h,region=rec)
    return paths,records


def shared(layout):
    """Protect a fixed carrier, also for a mixed selection of independent inserts."""
    def branch(idx):
        parent,sep,_=idx.partition('.~.')
        return parent if sep else None
    fixed=[[idx,m] for idx,m in zip(layout['source_index'],layout['draw']) if branch(idx) is None]
    for w in layout['inspect']:
        if ': opaque layer covers ' in w:
            actor,hidden=w.split(': opaque layer covers ')
            if any(branch(actor)!=branch(v) for v in hidden.split(', ')):
                raise ValueError('Different branches conceal one another: '+w)
    return fixed


def owners(scene):
    """Keep the scientific role and branch of each local image during reflow."""
    from collections import Counter
    entries=Counter()
    def visit(tree,role=None):
        if not isinstance(tree,list) or not tree:return
        if tree[0]=='_local' and len(tree)==5:
            name,kind=tree[4]
            if not isinstance(name,str) or kind not in ('sample','explanation'):
                raise ValueError('Use a selected role and branch')
            role=(name,kind)
            entries[(*role,'')]+=1
            visit(tree[3],role)
        elif tree[0]=='image':
            entries[(*(role or ('','fixed')),tree[1])]+=1
        else:
            for item in tree:visit(item,role)
    visit(scene)
    return [[*k,n] for k,n in sorted(entries.items())]
