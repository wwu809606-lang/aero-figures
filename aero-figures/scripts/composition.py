"""Read-only composition cues for a one-page framework, never an aesthetic score."""
from collections import Counter, defaultdict
import json
from pathlib import Path
import re
import sys
import fitz

def applies(plan):
    from structure_evidence import applies as system
    return bool(plan and system(plan))

def frame_boxes(page):
    """Include axis-aligned rectangles drawn as closed line paths by slide exporters."""
    boxes=set()
    for path in page.get_drawings():
        if path['type'] not in ('s','fs') or not path.get('stroke_opacity',1):
            continue
        items=path['items']
        if all(i[0]=='re' for i in items):
            boxes.update(tuple(i[1]) for i in items if not i[1].is_empty)
            continue
        if not 3<=len(items)<=5 or any(i[0]!='l' for i in items):
            continue
        box=path['rect']
        if box.is_empty:continue
        pts=[(round(p.x,2),round(p.y,2)) for i in items for p in i[1:]]
        corners={(round(x,2),round(y,2)) for x in (box.x0,box.x1) for y in (box.y0,box.y1)}
        if not corners.issubset(pts) or pts[1:-1:2]!=pts[2::2]:
            continue
        if any(a[0]!=b[0] and a[1]!=b[1] for a,b in zip(pts[::2],pts[1::2])):continue
        if pts[0]!=pts[-1] and (not path.get('closePath') or (pts[0][0]!=pts[-1][0] and pts[0][1]!=pts[-1][1])):continue
        boxes.add(tuple(box))
    return sorted(boxes)

def bounds(r):
    return [round(v,1) for v in r]

def divisions(boxes,side):
    # Match repeated facing borders. Half-point bins absorb PDF roundoff.
    # A separator is a locator even when the frames serve different parents.
    groups=defaultdict(list)
    # Compare siblings at one containment level. Otherwise a nested frame
    # and the neighbouring outer panel can make a false gutter.
    levels={}
    for r in sorted(boxes,key=lambda z:-(z[2]-z[0])*(z[3]-z[1])):
        parents=[q for q in levels if q[0]<=r[0] and q[1]<=r[1] and q[2]>=r[2] and q[3]>=r[3]]
        levels[r]=parents[-1] if parents else None
    for r in boxes:
        x,y,u,v=r if side=='vertical' else (r[1],r[0],r[3],r[2])
        groups[levels[r],round(x*2)/2].append((y,v,u))
    best=None
    for (parent,x),entries in groups.items():
        if len(entries)<2:continue
        # A nested set with the same left edge is not a repeated partition.
        spans=[]
        for y,v,u in sorted(entries,key=lambda t:(t[0],-t[1])):
            if spans and y<spans[-1][1]-.5:continue
            spans.append((y,v))
        if len(spans)<2:continue
        score=sum(b-a for a,b in spans)
        if best and best[0]>=score:continue
        # Exclude common outer margins without another frame opposite the seam.
        pairs=[]
        for r in boxes:
            if levels[r]!=parent:continue
            a,b,c,d=r if side=='vertical' else (r[1],r[0],r[3],r[2])
            if c<=x+.5 and any(min(d,v)>max(b,y) for y,v in spans):
                pairs.append((c,b,d))
        if not pairs:continue
        c=max(t[0] for t in pairs)
        facing=[(b,d) for e,b,d in pairs if abs(e-c)<=.5]
        coverage=sum(any(min(d,v)>max(b,y) for b,d in facing) for y,v in spans)
        if coverage<2:continue
        best=(score,dict(edges_pt=bounds([c,x]),extent_pt=bounds([spans[0][0],spans[-1][1]]),
                         repeated=coverage,axis=side))
    return best[1] if best else None

def words(page):
    # Look for centred or left aligned prose. Keep mathematical and tick labels out of the count.
    aligned=defaultdict(list)
    longest=None
    for block in page.get_text('dict',flags=0)['blocks']:
        for line in block.get('lines',[]):
            text=''.join(s['text'] for s in line['spans'] if s.get('alpha',255)).strip()
            n=len(re.findall(r'[^\W\d_]{2,}',text))+len(re.findall('[\u3400-\u9fff]',text))
            if n<2:continue
            x,y,u,v=line['bbox']
            if not longest or n>longest[0]:
                longest=(n,dict(text=text[:85],box_pt=bounds([x,y,u,v])))
            for kind,anchor in [('center',(x+u)/2),('left',x)]:
                aligned[(kind,round(anchor))].append((y,v,text))
    stack=None
    for (kind,x),rows in aligned.items():
        run=[]
        for y,v,txt in sorted(rows):
            if run and y-run[-1][1]>max(v-y,run[-1][1]-run[-1][0]):run=[]
            run.append((y,v,txt))
            if len(run)>1 and (not stack or len(run)>stack['lines']):
                stack=dict(anchor=kind,x_pt=x,lines=len(run),extent_pt=bounds([run[0][0],v]),
                           sample=' / '.join(t for _,_,t in run[:3])[:125])
    return dict(aligned=stack,longest=longest[1] if longest else None)

def union_area(rects):
    """Area of placed image rectangles. Nested images and overlaid keys count once."""
    edges=defaultdict(list)
    for r in rects:
        if not r.is_empty:
            edges[r.x0].append((1,(r.y0,r.y1)))
            edges[r.x1].append((-1,(r.y0,r.y1)))
    last=height=total=0
    active=Counter()
    for x in sorted(edges):
        total+=(x-last)*height
        for delta,span in edges[x]:
            active[span]+=delta
            if not active[span]:del active[span]
        height=0
        end=-float('inf')
        for y,bottom in sorted(active):
            height+=max(0,bottom-max(y,end))
            end=max(end,bottom)
        last=x
    return total


def placement(page,boxes,rasters):
    # Check single-segment strokes, including unheaded legs of elbow connectors.
    # A path can intentionally annotate an image. Only the reader decides.
    words=[(fitz.Rect(*r[:4]),r[4]) for r in page.get_text('words')]
    contacts=[]
    for p in page.get_drawings():
        if p['type']!='s' or not p.get('stroke_opacity',1) or len(p['items'])!=1:continue
        item=p['items'][0]
        if item[0]!='l':continue
        a,b=item[1:]
        if a==b:continue
        x0,x1=sorted([a.x,b.x])
        y0,y1=sorted([a.y,b.y])
        for group,items in [('image',((r,'') for r in rasters)),('word',words)]:
            for r,label in items:
                if r.is_empty or x0>=r.x1 or x1<=r.x0 or y0>=r.y1 or y1<=r.y0:continue
                if r.contains(a) or r.contains(b):continue
                # Ignore grazes along a boundary. Only flag a traverse of the middle.
                dx,dy=b-a
                dist=abs((r.x0+r.x1-2*a.x)*dy-(r.y0+r.y1-2*a.y)*dx)
                if dist >= .8*(abs(dy)*r.width+abs(dx)*r.height):continue
                contacts.append(dict(kind=group,at_pt=bounds(r),word=label,
                                     segment_pt=bounds([a.x,a.y,b.x,b.y])))
    # Co-located labels without child frames or images are places to inspect
    # for repeated label stacks. They can include necessary equations.
    rows=[(fitz.Rect(*l['bbox']),''.join(s['text'] for s in l['spans']).strip())
          for b in page.get_text('dict',flags=0)['blocks'] for l in b.get('lines',[])]
    stacks=[]
    rects=[fitz.Rect(*r) for r in boxes]
    for r in rects:
        if any(r!=q and r.contains(q) for q in rects) or any(r.intersects(q) for q in rasters):continue
        local=[(q,t) for q,t in rows if t and r.contains((q.tl+q.br)*.5)]
        if len(local)>1:
            stacks.append(dict(box_pt=bounds(r),lines=len(local),example=local[0][1][:65]))
    return dict(text_frames=len(stacks),densest_frame=max(stacks,key=lambda q:q['lines'],default=None),
                raster_union_pct=round(100*union_area(rasters)/page.rect.get_area(),2),
                traversals=len(contacts),examples=contacts[:5])


def proof(page,plan,pdf):
    result=inspect(page,plan)
    if 'layout_trials' in plan:
        from compare_layouts import staged
        result['trials']=staged(pdf.parent,plan,pdf)
    return result

def inspect(page,plan=None):
    boxes=frame_boxes(page)
    bands=Counter((round(y,1),round(v,1)) for x,y,u,v in boxes)
    band=max(bands,key=bands.get,default=None)
    images=page.get_image_info()
    def surface(r):
        return dict(box_pt=bounds(r),width_mm=round(r.width*25.4/72,2),
                    page_area_pct=round(100*r.get_area()/page.rect.get_area(),2))
    rasters=[fitz.Rect(i['bbox']) & page.rect for i in images]
    out=dict(placement=placement(page,boxes,rasters),frames=len(boxes),divisions=[z for z in (divisions(boxes,s) for s in ('vertical','horizontal')) if z],
             same_band=dict(extent_pt=list(band),count=bands[band]) if band and bands[band]>1 else None,
             wording=words(page),images=len(images))
    if rasters:
        main=max(rasters,key=lambda r:r.get_area())
        out['largest_image']=surface(main)
        out['same_size_images']=sum(abs(main.width-r.width)<.5 and abs(main.height-r.height)<.5 for r in rasters)
    plan=plan or {}
    example=(plan.get('content') or {}).get('example') or {}
    examples={i['view'] for i in plan.get('result_images',[])}
    if example.get('decision')=='show':examples.add(example.get('view'))
    examples.update(i['view'] for i in plan.get('illustrations',[]))
    candidates=[]
    views=[v for v in plan.get('subfigures',[]) if v.get('use')]
    out['relations']=[rel['key'] for rel in plan.get('relations',[])]
    out['main_views']=[v['key'] for v in views if v.get('role')=='main']
    out['pictures']={}
    owners=plan.get('figure_form',{}).get('supporting_views',{})
    for view in views:
        key=view['key']
        if not (view.get('inset_id') or key in examples):continue
        out['pictures'][key]=dict(inset_id=view.get('inset_id'),role=view.get('role'),
                                  owner=owners.get(key,{}).get('parent'))
        if view.get('crop'):
            x,y,u,v=view['crop']
            candidates.append((key,fitz.Rect(x*page.rect.width,y*page.rect.height,
                                             u*page.rect.width,v*page.rect.height)))
    if candidates:
        key,rect=max(candidates,key=lambda z:z[1].get_area())
        out['largest_detail_region']=dict(view=key,**surface(rect))
    return out

def trace(source, destination):
    """Create a disposable live-text knockout of a PDF. The source stays read-only."""
    target=Path(destination)
    if target.suffix.lower()!='.pdf':
        raise ValueError('Use a new PDF path outside the master and inputs.')
    if target.exists():
        raise FileExistsError(target)
    with fitz.open(source) as doc:
        if not doc.is_pdf or doc.needs_pass:
            raise ValueError('Use an accessible rendered PDF.')
        for page in doc:
            if any(a.type[0]==fitz.PDF_ANNOT_REDACT for a in page.annots()):
                raise ValueError('Do not apply outstanding user redactions.')
            if not page.get_text('words'):
                raise ValueError('No live type on page '+str(page.number+1)+'. Inspect the drawing manually.')
            before=len(page.get_drawings()),len(page.get_image_info())
            page.add_redact_annot(page.rect*page.derotation_matrix,fill=False,cross_out=False)
            page.apply_redactions(images=0,graphics=0,text=0)
            if page.get_text('words') or before!=(len(page.get_drawings()),len(page.get_image_info())):
                raise ValueError('Could not isolate live type. Inspect the drawing manually.')
        data=doc.tobytes(garbage=3,deflate=True)
    with target.open('xb') as f:
        f.write(data)


if __name__=='__main__':
    if sys.argv[1:2]==['--trace']:
        if len(sys.argv)!=4:
            raise SystemExit('Usage: composition.py --trace INPUT.pdf NEW_TRACE.pdf')
        trace(*sys.argv[2:])
        raise SystemExit(0)
    for file in sys.argv[1:]:
        with fitz.open(file) as pdf:
            if len(pdf)!=1:raise SystemExit('Use a single-page framework PDF')
            plan=Path(file).with_name('plan.json')
            data=json.loads(plan.read_text()) if plan.is_file() else {}
            print(json.dumps(dict(file=file,**inspect(pdf[0],data if data.get('id')==Path(file).stem else {})),ensure_ascii=False))
