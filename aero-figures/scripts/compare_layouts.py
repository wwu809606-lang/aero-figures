"""Read-only comparison of single-page PDF variants. Never infer meaning from a mark count."""
from collections import Counter
from pathlib import Path
import hashlib,json,sys,fitz
from composition import frame_boxes

def inventory(file):
    with fitz.open(file) as d:
        if len(d)!=1:raise ValueError('Use one figure per PDF')
        p=d[0]
        boxes=[tuple(round(v/p.rect.width,4) for v in r) for r in frame_boxes(p)]
        rasters=p.get_image_info(hashes=True)
        geometry=boxes+[tuple(round(v/p.rect.width,4) for v in a['bbox']) for a in rasters]
        return (Counter(''.join(p.get_text().split())),Counter(a['digest'].hex() for a in rasters),
                len(boxes),sorted(geometry),round(p.rect.width*25.4/72,2))

def compare(files):
    out=[];seen={}
    for i,file in enumerate(files):
        letters,images,n,geo,width=inventory(file)
        if i==0:base=letters,images,n,width
        key=hashlib.sha256(repr(geo).encode()).hexdigest()
        out.append(dict(file=str(file),width_mm=width,same_width=width==base[3],
            rectangles=n,rectangle_change=n-base[2],missing_characters=dict(base[0]-letters),
            added_characters=dict(letters-base[0]),same_image_multiset=images==base[1],
            same_box_image_positions_as=seen.get(key) if geo else None))
        seen.setdefault(key,str(file))
    return out

def staged(job,plan,master):
    """Bind a requested comparison of actual layout alternatives, excluding the master."""
    if 'layout_trials' not in plan:return {}
    rels=plan['layout_trials']
    if not isinstance(rels,list) or not rels:
        raise ValueError('List the unselected layout trial PDFs, excluding the master')
    folder=(job/'inputs').resolve()
    sources=[master]
    plots=set()
    for name in rels:
        if not isinstance(name,str) or name not in plan['inputs']:
            raise ValueError('Use a declared layout trial PDF under inputs/')
        p=(job/name).resolve()
        if not p.is_relative_to(folder) or p.suffix.lower()!='.pdf' or not p.is_file():
            raise ValueError('Layout trial must be a staged PDF')
        sources.append(p)
    summary=compare(sources)
    report={}
    for row,p in zip(summary,sources):
        if not row['same_width']:raise ValueError('Compare layouts at equal print width')
        # A rerouted connector can be a valid structural change even when
        # boxes stay in place. Ignore all fills, strokes and dash styles.
        with fitz.open(p) as pdf:
            page=pdf[0]
            shapes=sorted(repr(r['items']) for r in page.get_drawings())
            places=sorted(bounds['bbox'] for bounds in page.get_image_info())
        key=hashlib.sha256(repr((shapes,places)).encode()).hexdigest()
        if key in plots:
            raise ValueError('Duplicate geometry is not a different composition')
        plots.add(key)
        if p==master:continue
        report[p.relative_to(job.resolve()).as_posix()]=dict(
            sha256=hashlib.sha256(p.read_bytes()).hexdigest(),
            frame_delta=row['rectangle_change'],same_frame_positions=bool(row['same_box_image_positions_as']),
            same_images=row['same_image_multiset'],
            changed_characters=sum(sum(row[k].values()) for k in ('missing_characters','added_characters')))
    return report

if __name__=='__main__':
    if len(sys.argv)<3:raise SystemExit('Pass the original and one or more PDF variants')
    print(json.dumps(compare(sys.argv[1:]),ensure_ascii=False,indent=2))
