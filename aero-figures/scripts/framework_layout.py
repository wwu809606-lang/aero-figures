"""Assemble native framework marks around shared landmarks before allocating a page.

The output is an ordinary board. Local evidence branches and their identities
survive expansion, comparison, selection and draft rendering unchanged.
"""
from dataclasses import dataclass, replace
from layout_parts import coordinate


@dataclass(frozen=True)
class Piece:
    w: float
    h: float
    marks: list
    points: dict
    axis: tuple
    notes: tuple


def piece(w, h, marks, *, points=None, axis=None, notes=()):
    """A visible local example. axis is the alignment point, not the box centre."""
    if min(coordinate(w), coordinate(h)) <= 0 or not isinstance(marks, list) or not marks:
        raise ValueError('Supply the measured extent and a nonempty set of local marks')
    def point(q):
        x,y=map(coordinate,q)
        if not (-1e-7 <= x <= w+1e-7 and -1e-7 <= y <= h+1e-7):
            raise ValueError('Landmark outside its piece')
        return max(0,min(w,x)),max(0,min(h,y))
    pts={k:point(v) for k,v in (points or {}).items()}
    if not all(isinstance(k,str) and k.strip() for k in pts):
        raise ValueError('Give each landmark a name')
    if isinstance(notes,str):notes=(notes,)
    notes=tuple(notes)
    if not all(isinstance(n,str) and n.strip() for n in notes):
        raise ValueError('Provide nonempty notes')
    return Piece(w,h,marks,pts,point((w/2,h/2) if axis is None else axis),notes)


def _union(placed, pivot, links=()):
    x0=min(x for q,x,y in placed)
    y0=min(y for q,x,y in placed)
    w=max(x+q.w for q,x,y in placed)-x0
    h=max(y+q.h for q,x,y in placed)-y0
    points,marks,notes={},[],[]
    for q,x,y in placed:
        if points.keys() & q.points.keys():
            raise ValueError('Use distinct instance names for repeated landmarks')
        points.update({k:(x-x0+a,y-y0+b) for k,(a,b) in q.points.items()})
        marks.append(['group',x-x0,y-y0,q.marks])
        notes.extend(q.notes)
    if links:marks.append(['group',-x0,-y0,links])
    q,x,y=placed[pivot]
    return piece(w,h,marks,points=points,axis=(x-x0+q.axis[0],y-y0+q.axis[1]),notes=notes)


def run(*items, direction='right', gap=32, link='arrow', pivot=0):
    """Place a chain, or register a comparison without links at the chosen pivot."""
    if direction not in ('left','right','up','down') or link not in ('none','arrow','line'):
        raise ValueError('Specify one direction and a supported relation')
    if not items or (pivot!='center' and (type(pivot)!=int or not 0<=pivot<len(items))):raise ValueError('Select an existing pivot')
    if coordinate(gap)<0 or (gap==0 and link!='none'):raise ValueError('Leave room for the connection')
    vertical=direction in ('up','down')
    reverse=direction in ('up','left')
    def xy(a,b):return (b,a) if vertical else (a,b)
    placed,links=[],[]
    cursor=0
    for i,q in enumerate(items):
        size=q.h if vertical else q.w
        top=cursor-size if reverse else cursor
        placed.append((q,*xy(top,-q.axis[0 if vertical else 1])))
        end=cursor-size if reverse else cursor+size
        cursor=end-gap if reverse else end+gap
        if i+1<len(items) and link!='none':
            ends=[*xy(end,0),*xy(cursor,0)]
            links.append(['arrow',*ends] if link=='arrow' else ['line',*ends,'slate',1.2])
    out=_union(placed,0 if pivot=='center' else pivot,links)
    return align(out) if pivot=='center' else out


def state(key, w, h=None, label='', *, source=None, size=18, above=False, bold=True, notes=()):
    """Place a registered picture directly on the path, using its own frame.

    Supply a footprint at the true aspect ratio. The transfer axis crosses the
    picture, independent of label depth. Use explicit line breaks.
    """
    if not isinstance(key,str) or not key.strip() or not isinstance(label,str):
        raise ValueError('Supply the source key and optional short label')
    if source is not None:
        from PIL import Image
        with Image.open(source) as image:
            h=coordinate(w)*image.height/image.width
    if not 15<=coordinate(size)<=48 or min(coordinate(w),coordinate(h))<=0:
        raise ValueError('Check the print size and picture dimensions')
    if label and any(not t.strip() for t in label.split('\n')):
        raise ValueError('Use visible label lines')
    if label:
        from compose_framework import measure,wrap
        rows=[word for t in label.split('\n') for word in wrap(t,w,size,bold)]
        if any(measure(t,size,bold)>w+1 for t in rows):
            raise ValueError('Widen the picture or use a shorter name')
        label='\n'.join(rows)
    extent=(label.count('\n')+1)*1.22*size+6 if label else 0
    top=extent if above else 0
    marks=[['image',key,0,top,w,h]]
    if label:marks.append(['label',0,0 if above else h+6,w,label,size,'center',bold])
    return piece(w,h+extent,marks,axis=(w/2,top+h/2),notes=notes)


def passage(start, *steps, end, gap=28, repeat=None):
    """Grow a complete forward path from the two actual boundary objects.

    Optional top return from the output to the input for recurrent state only.
    Leave both top contacts free. Make other inputs explicit in the steps.
    """
    if coordinate(gap)<=0:raise ValueError('Leave room for transfers')
    base=run(start,*steps,end,gap=gap)
    if repeat is None:return base
    if not isinstance(repeat,str) or not repeat.strip() or '\n' in repeat:
        raise ValueError('Use a short return label')
    if any(m[0]=='image' and m[3]!=0 for q in (start,end) for m in q.marks):
        raise ValueError('Move the picture labels below to clear the return')
    x,y=start.axis[0],base.axis[1]-start.axis[1]
    u,v=base.w-end.w+end.axis[0],base.axis[1]-end.axis[1]
    from compose_framework import measure
    if u-x<measure(repeat,18):raise ValueError('Leave room to label the return')
    links=[['line',u,v,u,-25,'black',1.7],['line',u,-25,x,-25,'black',1.7],
           ['arrow',x,-25,x,y],['label',x,-51,u-x,repeat,18,'center']]
    return piece(base.w,base.h+53,[['group',0,53,base.marks+links]],
                 points={k:(a,b+53) for k,(a,b) in base.points.items()},
                 axis=(base.axis[0],base.axis[1]+53),notes=base.notes)


def residual(change, *, clearance=38):
    """Keep a signal, compute an additive update and join before the next step.

    The change must consume the same signal and return a compatible increment.
    Additional conditions belong on the supplied change drawing.
    """
    if coordinate(clearance)<18 or clearance+change.axis[1]<29 or change.w<32:
        raise ValueError('Allow space for the branch and sum')
    x,y=7,14
    left=x+21
    b=left+change.w+21
    r=12
    top=y+clearance
    v=top+change.axis[1]
    marks=[['line',0,y,x,y,'black',2],['oval',x,y,3,3,'black','none',1],
           ['arrow',x,y,b-r,y],['line',x,y,x,v,'black',1.7],
           ['arrow',x,v,left,v],['line',left+change.w,v,b,v,'black',1.7],
           ['arrow',b,v,b,y+r],['oval',b,y,r,r,'white','black',1.7],
           ['line',b-6,y,b+6,y,'black',2],['line',b,y-6,b,y+6,'black',2],
           ['group',left,top,change.marks]]
    return piece(b+r,top+change.h,marks,
                 points={k:(left+u,top+w) for k,(u,w) in change.points.items()},
                 axis=((b+r)/2,y),notes=change.notes)


def supply(body, source, *, to, side='below', gap=48):
    """One actual input used at several sites. Keep the source visible just once.

    Put the named contacts on exposed edges of the receiving operations. Reserve
    clear space up to the perimeter. A shared parameter is distinct from a
    comparison, which should be aligned without transfer arrows.
    """
    if side not in ('above','below','left','right') or coordinate(gap)<36:
        raise ValueError('Give the shared input a side and leave room for the split')
    if not isinstance(to,(list,tuple)) or len(to)<2 or any(k not in body.points for k in to):
        raise ValueError('Name all recipients of this input')
    def axes(x,y):return (y,x) if side in ('left','right') else (x,y)
    targets=sorted(axes(*body.points[k]) for k in to)
    if any(a[0]==b[0] for a,b in zip(targets,targets[1:])):
        raise ValueError('Recipients must have distinct exposed entrances')
    length,depth=axes(body.w,body.h)
    w,h=axes(source.w,source.h)
    contact=axes(*source.axis)[0]
    low,high=targets[0][0],targets[-1][0]
    base=(low+high)/2-contact
    forward=side in ('below','right')
    near=depth+gap if forward else -gap
    bus=depth+gap/2 if forward else -gap/2
    mid=base+contact
    lines=[['line',*axes(mid,near),*axes(mid,bus),'black',1.8],
           ['line',*axes(low,bus),*axes(high,bus),'black',1.8]]
    lines.extend(['arrow',*axes(x,bus),*axes(x,y)] for x,y in targets)
    return _union([(body,0,0),(source,*axes(base,near if forward else near-h))],0,lines)


def dock(body,detail,*,at,side='below',gap=24,offset=0,link='leader',to=None):
    """Give a local view the physical registration of its parent, even after reflow."""
    if side not in ('above','below','left','right') or link not in ('leader','none','in','out'):
        raise ValueError('Specify a side and an explicit relation')
    if coordinate(gap)<0:raise ValueError('Leave a nonnegative gap')
    if at not in body.points or (to is not None and to not in detail.points):
        raise ValueError('Unknown landmark')
    x,y=body.points[at]
    u,v=detail.points[to] if to is not None else {
        'above':(detail.axis[0],detail.h),'below':(detail.axis[0],0),
        'right':(0,detail.axis[1]),'left':(detail.w,detail.axis[1])}[side]
    if side in ('above','below'):
        dx=x-u+coordinate(offset)
        dy=body.h+gap if side=='below' else -gap-detail.h
    else:
        dx=body.w+gap if side=='right' else -gap-detail.w
        dy=y-v+coordinate(offset)
    p,q=(x,y),(dx+u,dy+v)
    if p==q and link!='none':raise ValueError('The contact leaves no room for a line')
    lines=[]
    if link=='leader':lines=[['line',*p,*q,'slate',1.2]]
    if link=='out':lines=[['arrow',*p,*q]]
    if link=='in':lines=[['arrow',*q,*p]]
    return _union([(body,0,0),(detail,dx,dy)],0,lines)


def magnify(body, detail, *, span, side='below', gap=30, offset=0):
    """Show an enlargement of an interval, using two non-causal leaders.

    Name its exposed endpoints left to right (top to bottom for lateral views).
    Align the two midpoints by default. Clamp within the wider piece when
    possible so edge landmarks do not force a wider page.
    """
    if side not in ('above','below','left','right') or coordinate(gap)<=0:
        raise ValueError('Choose a side and leave a positive gap')
    if not isinstance(span,(list,tuple)) or len(span)!=2 or any(k not in body.points for k in span):
        raise ValueError('Name both ends of a visible interval')
    def axes(u,v):return (v,u) if side in ('left','right') else (u,v)
    (a,c),(b,d)=[axes(*body.points[k]) for k in span]
    if a>=b or abs(c-d)>1e-6:
        raise ValueError('Order the endpoints along a common edge')
    length,depth=axes(body.w,body.h)
    w,h=axes(detail.w,detail.h)
    base=max(min(0,length-w),min(max(0,length-w),(a+b-w)/2))+coordinate(offset)
    near=depth+gap if side in ('below','right') else -gap
    start=near if near>0 else near-h
    links=[['line',*axes(x,c),*axes(y,near),'slate',1.2] for x,y in ((a,base),(b,base+w))]
    return _union([(body,0,0),(detail,*axes(base,start))],0,links)


def frame(body, *, pad=12, fill='white', stroke='slate', weight=1.25):
    """Fit a parent around the complete example and retain the inner artwork."""
    l,t,r,b=map(coordinate,pad if isinstance(pad,(tuple,list)) else [pad]*4)
    if min(l,t,r,b)<0:raise ValueError('Use nonnegative frame clearance')
    w,h=body.w+l+r,body.h+t+b
    return piece(w,h,[['box',0,0,w,h,fill,stroke,weight],['group',l,t,body.marks]],
                 points={k:(x+l,y+t) for k,(x,y) in body.points.items()},
                 axis=(body.axis[0]+l,body.axis[1]+t),notes=body.notes)


def _flat(marks,dx,dy):
    # Collapse generated translations. Keep scopes containing port commands together.
    if any(m[0] in ('part','join','mount') for m in marks):
        return [['group',dx,dy,marks]]
    out=[]
    batch=None
    for m in marks:
        if m[0]=='group':
            batch=None
            out.extend(_flat(m[3],dx+m[1],dy+m[2]))
        else:
            if batch is None:
                batch=[]
                out.append(['group',dx,dy,batch])
            batch.append(m)
    return out


def board(item,*,margin=10):
    if coordinate(margin)<0 or item.w+2*margin>1000.00001:
        raise ValueError(f'Width {item.w:g} plus margins does not fit. Recompose at print size')
    if item.h+2*margin>5000:raise ValueError('Height exceeds board limit. Recompose the page')
    return ['board',item.h+2*margin,_flat(item.marks,(1000-item.w)/2,margin)]


def spec(item,*,mechanism,sources,**kw):
    if set(kw)&{'details','scene'}:raise ValueError('Use piece notes and the generated board')
    return dict(scene=board(item),details=list(dict.fromkeys(item.notes)),
                mechanism=mechanism,sources=sources,**kw)


def details(body, views, *, side='below', gap=28, clearance=16, leaders=True):
    """Place several expansions near their source points with no overlap.

    Isotonic least squares moves neighbouring views only as far as needed.
    Reserve a clear perimeter for leaders, or use matched IDs without lines.
    """
    if side not in ('above','below','left','right') or not views:
        raise ValueError('Give the side and a mapping of landmarks to views')
    if min(coordinate(clearance),coordinate(gap))<0:
        raise ValueError('Use nonnegative spacing')
    if leaders and gap==0:raise ValueError('Leave room for leaders')
    if set(views)-body.points.keys():raise ValueError('Unknown source landmark')
    vertical=side in ('left','right')
    def axes(x,y):return (y,x) if vertical else (x,y)
    length,depth=axes(body.w,body.h)
    anchors=sorted(views,key=lambda k:axes(*body.points[k])[0])
    offsets,groups=[],[]
    cursor=0
    for k in anchors:
        q=views[k]
        offsets.append(cursor)
        goal=axes(*body.points[k])[0]-axes(*q.axis)[0]-cursor
        groups.append((goal,1))
        while len(groups)>1 and groups[-2][0]>groups[-1][0]:
            b,n=groups.pop()
            a,m=groups.pop()
            groups.append(((a*m+b*n)/(n+m),n+m))
        cursor+=axes(q.w,q.h)[0]+clearance
    free=length-(cursor-clearance)
    if free < -1e-6:
        raise ValueError('Details exceed the available span. Move one to another edge or regroup')
    positions=[max(0,min(free,a)) for a,n in groups for _ in range(n)]
    placed=[(body,0,0)]
    lines=[]
    for k,pos,base in zip(anchors,positions,offsets):
        q=views[k]
        forward=side in ('below','right')
        near=depth+gap if forward else -gap
        origin=near if forward else near-axes(q.w,q.h)[1]
        placed.append((q,*axes(base+pos,origin)))
        if leaders:
            target=axes(base+pos+axes(*q.axis)[0],near)
            lines.append(['line',*body.points[k],*target,'slate',1.2])
    return _union(placed,0,lines)

def align(body, at=None):
    """Change the datum without shifting local marks, removing ports or inserting spacers."""
    if at is not None and at not in body.points:raise ValueError('Unknown alignment point')
    return replace(body,axis=(body.w/2,body.h/2) if at is None else body.points[at])


def _instance(q,tag):
    """Give nested evidence alternatives distinct IDs in repeated geometry."""
    def separate(a):
        if not isinstance(a,list) or not a:return a
        if a[0]=='inset':return [a[0],a[1]+'@'+tag,*a[2:]]
        return [separate(x) for x in a]
    return replace(q,marks=separate(q.marks))


def alternatives(stages, *, source=None, sink=None, step=32, between=20, pivot=0,
                 direction='right', shared_direction=None):
    """Two actual readings. Registered independent paths and a common junction.

    Each stage holds local case pieces or a single repeated operation. Use
    only for a genuine common input or reduction. Artwork is never rotated.
    """
    n=next((len(col) for col in stages if isinstance(col,(list,tuple))),0)
    if n<2 or not (source or sink) or not stages:
        raise ValueError('Need alternatives with a scientifically shared source or destination')
    if coordinate(step)<28 or coordinate(between)<0:
        raise ValueError('Leave room for the junction and arm separation')
    if type(pivot)!=int or not 0<=pivot<len(stages):
        raise ValueError('Choose the stage containing the common datum')
    cols=[]
    for i,col in enumerate(stages):
        if isinstance(col,Piece):
            if col.points:raise ValueError('Use distinct names for repeated stage instances')
            col=[_instance(col,f'stage{i+1}-{j+1}') for j in range(n)]
        if len(col)!=n:raise ValueError('Each stage requires the same set of cases')
        cols.append(col)
    def place(shared,reading):
        if reading not in ('down','right'):raise ValueError('Use right or down for each reading')
        def xy(a,b):return (b,a) if reading=='down' else (a,b)
        def wh(q):return xy(q.w,q.h)
        def origin(q):return xy(*q.axis)
        stops=[];cursor=0
        for col in cols:
            pos=cursor+max(origin(q)[0] for q in col)
            stops.append(pos)
            cursor=pos+max(wh(q)[0]-origin(q)[0] for q in col)+step
        width=cursor-step
        placed=[];lines=[];centres=[];height=0
        for row in zip(*cols):
            items=list(row)+([] if shared else [q for q in (source,sink) if q])
            y=height+max(origin(q)[1] for q in items)
            height=y+max(wh(q)[1]-origin(q)[1] for q in items)+between
            prev=None
            for pos,q in zip(stops,row):
                x=pos-origin(q)[0]
                placed.append((q,*xy(x,y-origin(q)[1])))
                if prev is not None:lines.append(['arrow',*xy(prev,y),*xy(x,y)])
                prev=x+wh(q)[0]
            centres.append((y,stops[0]-origin(row[0])[0],prev))
        mid=(centres[0][0]+centres[-1][0])/2
        def line(a,b,c,d):
            lines.append(['line',*xy(a,b),*xy(c,d),'black',2.2])
        for incoming,q in [(True,source),(False,sink)]:
            if q is None:continue
            plane=-step if incoming else width+step
            stem=plane+step*.5 if incoming else plane-step*.5
            xx=plane-wh(q)[0] if incoming else plane
            if shared:
                placed.append((q,*xy(xx,mid-origin(q)[1])))
                line(stem,centres[0][0],stem,centres[-1][0])
                if incoming:line(plane,mid,stem,mid)
                else:lines.append(['arrow',*xy(stem,mid),*xy(plane,mid)])
            elif q.points:
                raise ValueError('Use unnamed repeatable endpoints for paired paths')
            for i,(y,left,right) in enumerate(centres):
                if not shared:
                    key=('source' if incoming else 'sink')+str(i+1)
                    placed.append((_instance(q,key),*xy(xx,y-origin(q)[1])))
                if incoming:lines.append(['arrow',*xy(stem if shared else plane,y),*xy(left,y)])
                elif shared:line(right,y,stem,y)
                else:lines.append(['arrow',*xy(right,y),*xy(plane,y)])
        result=_union(placed,pivot,lines)
        u,v=xy(*result.axis)
        return replace(result,axis=xy(u,v+mid-centres[0][0]))
    return place(False,direction),place(True,shared_direction or direction)


def studies(first,second,*,mechanism,sources,**kw):
    """Pass both boards and their own speaker notes to framework_options.compare."""
    from framework_evidence import expand
    def unpack(item):
        sc=board(item)
        def has_inset(a):
            return isinstance(a,list) and bool(a) and (a[0]=='inset' or any(has_inset(x) for x in a))
        return expand(sc,illustrations=kw.get('illustrations'))[0] if has_inset(sc) else sc
    return dict(options=[unpack(first),unpack(second)],mechanism=mechanism,sources=sources,
                study_details=[list(dict.fromkeys(q.notes)) for q in (first,second)],**kw)
