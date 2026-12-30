"""Audit embedded PDF content and aspect for compare_originals.py. Run after proof."""
import argparse, hashlib, json
from collections import Counter
from pathlib import Path
import fitz

def digest(data):
    return hashlib.sha256(data).hexdigest()

def images(page):
    return Counter(tuple(i[k] for k in ('digest','width','height')) for i in page.get_image_info(hashes=True))

def verify(master, references, spread, width):
    rows=[]
    with fitz.open(spread) as sheets:
        if len(sheets)!=len(references):
            raise ValueError('Wrong number of comparisons')
        for j,(path,number) in enumerate(references):
            page=sheets[j]
            objects=page.get_xobjects()
            panels=sorted([r for r in objects if r[2]==0], key=lambda r:r[3][0])
            if len(panels)!=2:
                raise ValueError('Expected two PDF panels')
            expected=Counter()
            for n,((fn,idx),(xref,_,_,bbox)) in enumerate(zip([(master,0),(path,number)],panels)):
                with fitz.open(fn) as source:
                    original=source[idx]
                    rect=fitz.Rect(bbox)
                    w=rect.width*25.4/72
                    if abs(w-width)>.01 or abs(rect.height/rect.width-original.rect.height/original.rect.width)>.0001:
                        raise ValueError('Incorrect size or aspect on sheet '+str(j+1))
                    children=[i for i,name,parent,r in objects if parent==xref and name=='fullpage']
                    if len(children)!=1 or sheets.xref_stream(children[0])!=original.read_contents():
                        raise ValueError(f'Content mismatch on sheet {j+1} at {Path(fn).name}')
                    expected.update(images(original))
                    rows.append(dict(sheet=j+1,side=('left','right')[n],source=Path(fn).name,page=idx+1,
                                     width_mm=round(w,4),stream_sha256=digest(original.read_contents())))
            if images(page)!=expected:
                raise ValueError(f'Embedded image mismatch on sheet {j+1}')
    return dict(comparison_sha256=digest(Path(spread).read_bytes()),master_sha256=digest(Path(master).read_bytes()),
                checks='Decoded page streams, image digests, width and aspect. Inspect rendered crops for visibility, overlays, fonts and visual quality.',panels=rows)

def job_check(job):
    job=Path(job)
    p=json.loads((job/'plan.json').read_text())
    return verify(job/(p['id']+'.pdf'),[(job/r['file'],int(r.get('page',1))-1) for r in p['references']],job/'proof/comparison.pdf',float(p['width_mm']))

if __name__=='__main__':
    parser=argparse.ArgumentParser(description=__doc__)
    parser.add_argument('job',type=Path)
    print(json.dumps(job_check(parser.parse_args().job),indent=2,ensure_ascii=False))
