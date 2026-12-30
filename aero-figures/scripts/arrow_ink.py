"""Find simple vector arrow pairs in PDF page coordinates. Other shapes need visual review."""
import json, sys, math
from pathlib import Path
import fitz

def black(path, key):
    value=path.get(key)
    return value is not None and max(value)==0 and path.get('fill_opacity' if key=='fill' else 'stroke_opacity',1)==1

def scan(page):
    paths=page.get_drawings()
    hits=[]
    for i,head in enumerate(paths):
        edges=head['items']
        if not head.get('fill') or len(edges) not in (2,3) or any(e[0]!='l' for e in edges):
            continue
        vertices=list(dict.fromkeys(tuple(v) for e in edges for v in e[1:]))
        if len(vertices)!=3:
            continue
        for shaft in reversed(paths[max(0,i-3):i]):
            if not shaft['items'] or shaft['items'][-1][0]!='l' or shaft.get('color') is None:
                continue
            _,a,b=shaft['items'][-1]
            length=abs(b-a)
            if length==0:continue
            u=(b-a)/length
            coords=[((x-b.x)*u.x+(y-b.y)*u.y,(y-b.y)*u.x-(x-b.x)*u.y) for x,y in vertices]
            tip,l,r=sorted(coords,reverse=True)
            if abs(tip[1])>.25 or not 0<tip[0] or max(abs(l[0]),abs(r[0]))>max(.4,.4*tip[0]) or l[1]*r[1]>=0:
                continue
            bad=[]
            if not black(shaft,'color'):bad.append('shaft')
            if not black(head,'fill') or (head.get('color') and not black(head,'color')):bad.append('head')
            hits.append(dict(tip_pt=[round(x,2) for x in vertices[coords.index(tip)]],nonblack=bad))
            break
    return dict(detected=len(hits),flags=[h for h in hits if h['nonblack']],
                coverage='Simple vector pairs only. Inspect all other marks on the rendered page.')

if __name__=='__main__':
    with fitz.open(sys.argv[1]) as doc:
        print(json.dumps([scan(p) for p in doc],indent=2))
