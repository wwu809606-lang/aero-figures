"""Render two actual editable composition studies from one source inventory."""
import argparse, json, tempfile
from collections import defaultdict, deque
from pathlib import Path
import fitz
from framework_draft import _render_compiled, write
from compose_framework import compose


def different(a,b):
    """Ignore independent object order. Relative order at overlaps can matter."""
    def unique_routes(rows):
        seen=set()
        for m in rows:
            if m[0] in ('a','l'):
                route=tuple(m)
                if route in seen:continue
                seen.add(route)
            yield m
    a,b=list(unique_routes(a)),list(unique_routes(b))
    if len(a)!=len(b):return True
    if a==b:return False
    positions=defaultdict(deque)
    def key(m):return json.dumps(m,sort_keys=True,separators=(',',':'))
    for j,m in enumerate(b):positions[key(m)].append(j)
    boxes=[]
    for m in a:
        order=positions[key(m)]
        if not order:return True
        j=order.popleft()
        op,x,y,w,h,*style=m
        if op=='d':
            left,top,right,bottom=x-w,y-w,x+w,y+w
        elif op in ('a','l'):
            pad=6 if op=='a' else (style[1] if len(style)>1 else 2)/2
            left,top,right,bottom=min(x,w)-pad,min(y,h)-pad,max(x,w)+pad,max(y,h)+pad
        else:
            pad=style[2]/2 if op in ('box','oval','path') else (0.65 if op=='b' else 0)
            left,top,right,bottom=x-pad,y-pad,x+w+pad,y+h+pad
        for k,l,t,r,d in boxes:
            if k>j and right>l and bottom>t and left<r and top<d:return True
        boxes.append((j,left,top,right,bottom))
    return False


def compare(src, destination, *, fontconfig=None):
    src=Path(src).resolve()
    dest=Path(destination).resolve()
    if dest.exists():raise FileExistsError(dest)
    spec=json.loads(src.read_text(encoding='utf-8'))
    first,second=spec['options']
    paths={k:src.parent/v for k,v in spec.get('assets',{}).items()}
    layouts=[compose(sc,paths) for sc in (first,second)]
    a,b=([m for m in layout['draw'] if m[0]!='t'] for layout in layouts)
    if not a or not b or not different(a,b):raise ValueError('Draw two different compositions before typesetting')
    dest.parent.mkdir(parents=True,exist_ok=True)
    with tempfile.TemporaryDirectory(dir=dest.parent) as wd:
        stage=Path(wd)/'options'
        stage.mkdir()
        def proof(pair):
            key,layout=pair
            notes=dict(print_width_mm=spec.get('print_width_mm',178),choice='Composition study '+key,mechanism=spec['mechanism'],sources=spec['sources'])
            notes['details']=spec.get('study_details',[spec.get('details',[])]*2)[0 if key=='left' else 1]
            _render_compiled(notes,paths,layout,stage/key,fontconfig)
            with fitz.open(stage/key/'publication.pdf') as doc:
                page=doc[0]
                page.get_pixmap(matrix=fitz.Matrix(1.65,1.65)).save(stage/(key+'.png'))
            result=json.loads((stage/key/'placement.json').read_text())
            return {k:result[k] for k in ('height','inspect') if k in result}
        # PyMuPDF is not safe to render from simultaneous threads.
        info=[proof(('left',layouts[0])),proof(('right',layouts[1]))]
        if (stage/'left.png').read_bytes()==(stage/'right.png').read_bytes():
            raise ValueError('Studies are visually identical at proof size')
        from framework_trace import trace
        trace([stage/x/'publication.pdf' for x in ('left','right')],stage/'structure.png',require_difference=True)
        write(stage/'comparison.json',info)
        if dest.exists():raise FileExistsError(dest)
        stage.rename(dest)
    return info


if __name__=='__main__':
    p=argparse.ArgumentParser(description=__doc__)
    p.add_argument('source',type=Path)
    p.add_argument('new_dir',type=Path)
    p.add_argument('--fontconfig',type=Path)
    args=p.parse_args()
    compare(args.source,args.new_dir,fontconfig=args.fontconfig)
