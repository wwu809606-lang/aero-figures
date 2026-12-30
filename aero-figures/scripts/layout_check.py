"""Find candidate contacts in a live-text vector PDF. Coordinates are page points."""
from collections import defaultdict
from math import floor
import fitz


def bins(box):
    for x in range(floor(box.x0/24), floor(box.x1/24)+1):
        for y in range(floor(box.y0/24), floor(box.y1/24)+1):
            yield x,y


def rules(page):
    """Long axis-aligned guides, leaders, borders and rectangle edges."""
    for direction,bar,segment in _rules(page):
        if segment is None:
            yield direction,bar


def _rules(page):
    for path in page.get_drawings():
        if path['type'] not in ('s','fs') or (path.get('width') or 0)<0.3 or not path.get('stroke_opacity',1):
            continue
        for cmd in path['items']:
            if cmd[0]=='l':
                edges=[(cmd[1],cmd[2])]
            elif cmd[0]=='re':
                r=cmd[1]
                edges=[(r.tl,r.tr),(r.tr,r.br),(r.br,r.bl),(r.bl,r.tl)]
            else:
                continue
            for a,b in edges:
                dx,dy=abs(a.x-b.x),abs(a.y-b.y)
                if max(dx,dy)<10:
                    continue
                region=fitz.Rect(a,b).normalize()
                if min(dx,dy)>.02:
                    # Only isolated strokes, not facets or sampled contours.
                    if path['type']=='s' and len(path['items'])==1:
                        yield 'oblique',region,(a,b)
                    continue
                w=path['width']/2
                yield ('horizontal' if dx>dy else 'vertical'),region+(-w,-w,w,w),None


def _crosses(a,b,box):
    """Clip the oblique centreline to a glyph core, rejecting corner grazes."""
    # Both components are nonzero. Intersect the x and y parameter intervals.
    dx,dy=b.x-a.x,b.y-a.y
    tx=sorted(((box.x0-a.x)/dx,(box.x1-a.x)/dx))
    ty=sorted(((box.y0-a.y)/dy,(box.y1-a.y)/dy))
    start=max(0,tx[0],ty[0])
    end=min(1,tx[1],ty[1])
    return (end-start)*max(abs(dx),abs(dy)) >= .35*min(box.width,box.height)


def scan(page):
    cells=defaultdict(list)
    findings={}
    labels={}
    def hit(key,box,**details):
        if key in findings:
            findings[key]['contacts']+=1
        else:
            findings[key]=dict(contacts=1,id='L'+str(len(findings)+1),xy_pt=[round(v,2) for v in box],**details)
    for i,span in enumerate(page.get_texttrace()):
        if span['type'] not in (0,1) or span['opacity']<=0:continue
        glyphs=span['chars']
        labels[i]=''.join(chr(c[0]) for c in glyphs).strip()[:100]
        for cp,_,_,bbox in glyphs:
            if chr(cp).isspace():continue
            rect=fitz.Rect(bbox)
            if rect.is_empty:continue
            for cell in bins(rect):
                for k,other in cells[cell]:
                    if i==k:continue
                    cross=rect & other
                    if min(cross.width,cross.height)>.45 and cross.get_area()>.12*min(rect.get_area(),other.get_area()):
                        hit(('text',i,k),cross,kind='text-text',text=labels[i],other=labels[k])
                cells[cell].append((i,rect))
    for direction,bar,segment in _rules(page):
        clipped=bar & page.rect
        if clipped.is_empty:continue
        seen=set()
        for cell in bins(clipped):
            for k,g in cells.get(cell,()):
                if id(g) in seen:continue
                seen.add(id(g))
                # Ignore edge grazes and blank inter-word space.
                dx,dy=.08*g.width,.12*g.height
                core=g+(dx,dy,-dx,-dy)
                cross=bar & core
                if not cross.is_empty and (segment is None or _crosses(*segment,core)):
                    hit(('rule',k,direction),cross,kind='text-rule',text=labels[k],orientation=direction)
    return dict(findings=list(findings.values()),
                scope='Grouped by text pair or label and rule orientation. xy_pt locates the first candidate only. Check visible ink at placement size. Character boxes can include whitespace. Dash gaps, clipping and opaque covers can produce false positives. Oblique checks cover isolated straight stroke centrelines only. Thin or short strokes, curves, same-span text and outlined lettering can escape detection.')


if __name__=='__main__':
    import json,sys
    with fitz.open(sys.argv[1]) as doc:
        print(json.dumps([scan(p) for p in doc],ensure_ascii=False,indent=2))
