"""Compile scientific relationships into a native, size-aware drawing plan.

Coordinates are in 1/1000 of the requested print width. Every text line,
frame, stroke and source crop remains separate. No generated evidence.
"""
import argparse
import json
import math
from dataclasses import dataclass
from functools import lru_cache
from pathlib import Path
import fitz
from PIL import Image

TONES={'blue':('#eaf2f7','#6990a6'), 'green':('#e9f4ed','#67937d'),
       'sand':('#faf1de','#b89762'), 'grey':('#f4f5f6','#8c979e')}
EDGE='#687986'
INK='#000000'


@lru_cache(None)
def font(bold):
    return fitz.Font('tibo' if bold else 'tiro')


def measure(s,size,bold=False):
    return font(bold).text_length(s,fontsize=size)*1.045


def wrap(s,width,size,bold=False):
    """Balance lines, keeping words intact."""
    words=s.split()
    if not words:return []
    rows=[None]*len(words)+[(0,[])]
    for i in range(len(words)-1,-1,-1):
        options=[]
        for j in range(i+1,len(words)+1):
            t=' '.join(words[i:j])
            w=measure(t,size,bold)
            if j>i+1 and w>width:break
            c,tail=rows[j]
            options.append((c+width**2+(width-w)**2,[t]+tail))
        rows[i]=min(options)
    return rows[0][1]


@dataclass
class Box:
    w:float
    h:float
    marks:list
    penalty:float=0
    changes:tuple=()
    # A path through an object may be off centre, e.g. when it has a side input.
    anchor:float=None
    composite:bool=False
    inlet:tuple=None
    outlet:tuple=None
    @property
    def axis(self):return self.h/2 if self.anchor is None else self.anchor
    def put(self,x,y):
        for t,a,b,u,v,*r in self.marks:
            if t in ('a','l'):u+=x;v+=y
            yield [t,a+x,b+y,u,v,*r]


def lines(words,w,y,size,bold=False):
    return [['t',0,y+i*size*1.21,w,size*1.21,line,size,bold] for i,line in enumerate(words)]


def frame(q,name,tone,below=False):
    fill,edge=TONES[tone]
    h0=32 if name else 12
    w=max(q.w+24,measure(name,19,True)+28)
    h=q.h+h0+12
    marks=[['b',0,0,w,h,fill,edge]]
    if name:marks.append(['t',2,h-30 if below else 3,w-4,27,name,19,True])
    dx,dy=(w-q.w)/2,12 if below else h0
    marks.extend(q.put(dx,dy))
    def port(value):
        if value:return value[0]+dx,value[1]+dy
    return Box(w,h,marks,q.penalty,q.changes,dy+q.axis,False,
               port(q.inlet) if below or not name else None,port(q.outlet) if not below or not name else None)


def line(x,y,u,v,arrow=False):
    return ['a',x,y,u,v] if arrow else ['l',x,y,u,v,INK,2.2]


def terminal(q):
    if not q.composite:return q
    # Give an aggregate its own physical contact surface instead of aiming
    # at an empty corner between two components.
    edge=['b',0,0,q.w+14,q.h+14,'#ffffff','#99a7ae']
    def port(value):
        if value:return value[0]+7,value[1]+7
    return Box(q.w+14,q.h+14,[edge,*q.put(7,7)],q.penalty,q.changes,q.axis+7,False,
               port(q.inlet),port(q.outlet))


def sequence(nodes,horiz,arrow,gap=None):
    gap=gap if gap is not None else (31 if arrow else 14)
    if arrow:nodes=[terminal(q) for q in nodes]
    length=sum(n.w if horiz else n.h for n in nodes)+gap*(len(nodes)-1)
    axis=max(n.axis if horiz else n.w/2 for n in nodes)
    across=axis+max(n.h-n.axis if horiz else n.w/2 for n in nodes)
    marks=[];at=0
    for j,n in enumerate(nodes):
        diff=axis-(n.axis if horiz else n.w/2)
        marks.extend(n.put(at,diff) if horiz else n.put(diff,at))
        at+=n.w if horiz else n.h
        if arrow and j+1<len(nodes):
            marks.append(line(at,axis,at+gap,axis,True) if horiz else line(axis,at,axis,at+gap,True))
        at+=gap
    return Box(length if horiz else across,across if horiz else length,marks,
               sum(n.penalty for n in nodes),sum((n.changes for n in nodes),()),axis if horiz else None,True,
               ((nodes[0].w/2,axis-nodes[0].axis) if horiz else (axis,0)) if arrow else None,
               ((length-nodes[-1].w/2,axis-nodes[-1].axis+nodes[-1].h) if horiz else (axis,length)) if arrow else None)


def branch(nodes,horiz,outward):
    nodes=[terminal(q) for q in nodes]
    single,arms=(nodes[0],nodes[1:]) if outward else (nodes[-1],nodes[:-1])
    def along(n):return n.w if horiz else n.h
    def cross(n):return n.h if horiz else n.w
    def align(n):return n.axis if horiz else n.w/2
    def xy(a,b):return (a,b) if horiz else (b,a)
    length=along(single)+54+max(map(along,arms))
    span=sum(map(cross,arms))+14*(len(arms)-1)
    mid=max(span/2,align(single))
    thick=mid+max(span/2,cross(single)-align(single))
    def point(x):return x if outward else length-x
    marks=list(single.put(*xy(0 if outward else length-along(single),mid-align(single))))
    joint=point(along(single)+27)
    far=point(along(single)+54)
    near=point(along(single))
    pts=[];at=mid-span/2
    for a in arms:
        marks.extend(a.put(*xy(far if outward else far-along(a),at)))
        b=at+align(a)
        pts.append(b)
        marks.append(line(*xy(joint if outward else far,b),*xy(far if outward else joint,b),outward))
        at+=cross(a)+14
    marks.append(line(*xy(joint,min(pts+[mid])),*xy(joint,max(pts+[mid]))))
    marks.append(line(*xy(near if outward else joint,mid),*xy(joint if outward else near,mid),not outward))
    if all(abs(p-mid)>2 for p in pts):marks.append(['d',*xy(joint,mid),2.8,INK])
    return Box(*xy(length,thick),marks,sum(n.penalty for n in nodes),sum((n.changes for n in nodes),()),mid if horiz else None,True)


def attachment(ns,above,reverse=False):
    left,right=[terminal(q) for q in ns]
    if reverse:left,right=right,left
    main=right if above!=reverse else left
    w=max(q.w for q in (left,right))
    y=left.h+30
    marks=list(left.put((w-left.w)/2,0))+[line(w/2,y if reverse else left.h,w/2,left.h if reverse else y,True)]
    marks.extend(right.put((w-right.w)/2,y))
    pos=y if above!=reverse else 0
    # Ports lie at the real body, including when the auxiliary is wider.
    if main.w<w and main.marks[0][0]=='b' and main.marks[0][4]==main.h:
        marks.insert(0,['b',0,pos,w,main.h,'#ffffff','#7d8c92'])
        if main.marks[0][0]=='b':
            marks=[m for m in marks if not (m[0]=='b' and abs(m[1]-(w-main.w)/2)<.01 and m[2]==pos and m[3]==main.w)]
    q=Box(w,y+right.h,marks,left.penalty+right.penalty,left.changes+right.changes,pos+main.axis)
    if main.w<w and main.marks[0][4]!=main.h:
        q.marks.insert(0,['b',0,pos,w,main.h,'#ffffff',EDGE])
    return q


def route(items,upper,lower):
    """Place broad context at a designated node without widening its column."""
    row=[terminal(q) for q in items]
    if len(row)<2:raise ValueError('A route needs at least two states')
    base=sequence(row,True,True)
    h=base.h
    w=max([base.w]+[a[1].w for a in (upper,lower) if a])
    dx=(w-base.w)/2
    y=upper[1].h+34 if upper else 0
    marks=list(base.put(dx,y))
    extra=[];penalty=base.penalty
    for above,pair in ((True,upper),(False,lower)):
        if pair is None:continue
        idx,q=pair
        if not isinstance(idx,int) or not 0<=idx<len(row):raise ValueError('Unknown route receiver')
        m=row[idx]
        x=dx+sum(a.w+31 for a in row[:idx])+m.w/2
        port=q.outlet if above else q.inlet
        rel=port[0] if port else q.w/2
        left=min(max(0,x-rel),w-q.w)
        at=0 if above else y+h+34
        marks.extend(q.put(left,at))
        top=y+base.axis-m.axis
        # Leave at the actual producer and enter the actual receiver,
        # turning only in the reserved channel outside both groups.
        px=left+rel if port else x
        py=at+port[1] if port else (q.h if above else at)
        elbow=q.h+17 if above else at-17
        if abs(x-px)<.05:
            marks.append(line(x,py,x,top,True) if above else line(x,top+m.h,x,py,True))
        elif above:
            marks.extend([line(px,py,px,elbow),line(px,elbow,x,elbow),line(x,elbow,x,top,True)])
        else:
            marks.extend([line(x,top+m.h,x,elbow),line(x,elbow,px,elbow),line(px,elbow,px,py,True)])
        extra.extend(q.changes);penalty+=q.penalty
    return Box(w,y+h+(lower[1].h+34 if lower else 0),marks,penalty,base.changes+tuple(extra),y+base.axis,True)


def diamond(nodes):
    first,a,b,last=[terminal(n) for n in nodes]
    inner=max(a.w,b.w)
    middle=max(a.h+18+b.h,first.h,last.h)
    h=middle/2
    start=first.w+46
    end=start+inner+46
    marks=list(first.put(0,h-first.h/2))+list(last.put(end,h-last.h/2))
    levels=[]
    for n,y in [(a,h-(a.h+18+b.h)/2),(b,h-(a.h+18+b.h)/2+a.h+18)]:
        x=start+(inner-n.w)/2
        marks.extend(n.put(x,y));level=y+n.axis;levels.append(level)
        marks.extend([line(start-24,level,x,level,True),line(x+n.w,level,end-22,level)])
    for x in (start-24,end-22):
        marks.extend([line(x,min(levels+[h]),x,max(levels+[h])),['d',x,h,2.7,INK]])
    marks.extend([line(first.w,h,start-24,h),line(end-22,h,end,h,True)])
    return Box(end+last.w,middle,marks,sum(n.penalty for n in nodes),sum((n.changes for n in nodes),()),None,True)


def fold(nodes,cut):
    """Reflow long serial paths at an existing transfer with a clear return gutter."""
    nodes=list(map(terminal,nodes))
    a=sequence(nodes[:cut],True,True)
    b=sequence(nodes[cut:],True,True)
    if cut==1 or cut==len(nodes)-1:
        # An end step can turn directly into its neighbour. Avoid a long reverse gutter.
        head=nodes[cut-1];tail=nodes[cut]
        dx=(a.w-head.w/2)-tail.w/2
        ax=max(0,-dx);bx=ax+dx;by=a.h+34
        right=max(a.w+ax,b.w+bx)
        x=bx+tail.w/2
        y=a.axis-head.axis+head.h;end=by+b.axis-tail.axis
        marks=[*a.put(ax,0),*b.put(bx,by),line(x,y,x,end,True)]
        return Box(right,by+b.h,marks,a.penalty+b.penalty+3.5+max(0,end-y-34)/35,
                   a.changes+b.changes+('local turn',),None,True)
    w=max(a.w,b.w)+62
    ax=(w-a.w)/2;bx=(w-b.w)/2;by=a.h+46
    marks=[*a.put(ax,0),*b.put(bx,by)]
    x=ax+a.w;y=a.axis;g=a.h+23
    end=by+b.axis
    marks.extend([line(x,y,x+26,y),line(x+26,y,x+26,g),
                  line(x+26,g,bx-26,g),line(bx-26,g,bx-26,end),line(bx-26,end,bx,end,True)])
    return Box(w,by+b.h,marks,a.penalty+b.penalty+5,a.changes+b.changes+('wrapped serial path',),None,True)


def aligned(upper,lower,links):
    """Longest-path placement along two chains with shared, ordered centres."""
    if not links or min(len(upper),len(lower))<2:raise ValueError('Two paths and an explicit dependency required')
    rows=upper,lower
    last=[-1,-1]
    xs=[[],[]]
    for pair in links:
        if len(pair)!=2 or any(type(v)!=int or not last[r]<v<len(rows[r]) for r,v in enumerate(pair)):
            raise ValueError('Dependencies must be distinct and order preserving')
        for r,j in enumerate(pair):
            for k in range(last[r]+1,j+1):
                x=xs[r][-1]+rows[r][k-1].w/2+31 if k else 0
                xs[r].append(x+rows[r][k].w/2)
        pos=max(a[-1] for a in xs)
        for a in xs:a[-1]=pos
        last=pair
    for r,row in enumerate(rows):
        for k in range(last[r]+1,len(row)):
            xs[r].append(xs[r][-1]+row[k-1].w/2+31+row[k].w/2)
    w=max(a[-1]+g[-1].w/2 for a,g in zip(xs,rows))
    above=[max(q.axis for q in row) for row in rows]
    heights=[above[r]+max(q.h-q.axis for q in row) for r,row in enumerate(rows)]
    ys=[above[0],heights[0]+41+above[1]]
    marks=[]
    for row,xs_row,y in zip(rows,xs,ys):
        for i,q in enumerate(row):
            x=xs_row[i]
            marks.extend(q.put(x-q.w/2,y-q.axis))
            if i:marks.append(line(xs_row[i-1]+row[i-1].w/2,y,x-q.w/2,y,True))
    for i,j in links:
        x=xs[0][i]
        marks.append(line(x,ys[0]+upper[i].h-upper[i].axis,x,ys[1]-lower[j].axis,True))
    return Box(w,sum(heights)+41,marks,sum(q.penalty for row in rows for q in row),(),None,True)


def matrix(label,nrows,ncols,states):
    """Exact categorical cells with explicit shape, never invented observations."""
    if not all(type(v)==int and v>0 for v in (nrows,ncols)) or len(states)!=nrows or any(
            not isinstance(r,str) or len(r)!=ncols or set(r)-set('01') for r in states):
        raise ValueError('Use binary rows matching the declared shape')
    d=min(22,132/max(nrows,ncols))
    if d<5:raise ValueError('Use a legible exact detail or the registered source')
    cap=wrap(label,139,17)
    w=max([ncols*d+18]+[measure(t,17)+15 for t in cap])
    h=nrows*d+21*len(cap)+22
    marks=[['b',0,0,w,h,'#ffffff',EDGE]]
    for y,row in enumerate(states):
        for x,v in enumerate(row):
            marks.append(['b',(w-ncols*d)/2+x*d,9+y*d,d,d,'#345974' if v=='1' else '#ffffff','#7b929f'])
    return Box(w,h,marks+lines(cap,w,nrows*d+14,17))


# A diagram is a local, qualitative physical construction in a fixed frame.
# The caller chooses what the structure represents, never pixel data.
PALETTE={'ink':'#223C4B','blue':'#397A9D','teal':'#16837C','rust':'#B55031',
         'gold':'#D8962B','pale':'#D7E9F1','mint':'#C3E6DA','sand':'#F8DFB0',
         'white':'#FFFFFF','grey':'#A0ACB4'}


def sketch(label,marks,width=160,height=100):
    if not isinstance(label,str) or not label.strip() or not isinstance(marks,list) or not marks:
        raise ValueError('Give a caption and actual geometry')
    def number(x):
        if type(x) not in (float,int) or not math.isfinite(x):
            raise ValueError('Finite coordinates only')
        return x
    def point(x,y):
        if not (0<=number(x)<=width and 0<=number(y)<=height):
            raise ValueError(f'Illustration bounds are {width} by {height}')
    def col(name):
        if name not in PALETTE:raise ValueError('Use a named material colour')
        return PALETTE[name]
    canvas=[['b',0,0,width+16,height+16,'#ffffff',EDGE]]
    for mark in marks:
        tag,*args=mark
        if tag=='dot':
            x,y,r,c=args
            if number(r)<=0:raise ValueError('Invalid radius')
            point(number(x)-r,number(y)-r);point(x+r,y+r)
            canvas.append(['d',x+8,y+8,r,col(c)])
        elif tag=='rect':
            x,y,w,h,c=args
            point(x,y)
            if min(number(w),number(h))<=0:raise ValueError('Invalid dimensions')
            point(x+w,y+h)
            canvas.append(['r',x+8,y+8,w,h,col(c)])
        elif tag=='path':
            c,thick,*points=args
            if not 0<number(thick)<=12 or len(points)<4 or len(points)%2:
                raise ValueError('Use a stroke width and pairs of coordinates')
            pairs=list(zip(points[::2],points[1::2]))
            for x,y in pairs:point(x,y)
            for (x,y),(a,b) in zip(pairs,pairs[1:]):
                if (x,y)!=(a,b):canvas.append(['l',x+8,y+8,a+8,b+8,col(c),thick])
        elif tag=='arrow':
            x,y,a,b=args
            point(x,y);point(a,b)
            if (x,y)==(a,b):raise ValueError('Empty arrow')
            canvas.append(line(x+8,y+8,a+8,b+8,True))
        else:raise ValueError('Use rect, dot, path or arrow')
    if len(canvas)<2:raise ValueError('Empty illustration')
    caption=wrap(label,width+21,17)
    w=max([width+16]+[measure(t,17) for t in caption])
    placed=Box(width+16,height+16,canvas)
    return Box(w,height+20+20.57*len(caption),list(placed.put((w-width-16)/2,0))+
               lines(caption,w,height+20,17),max(0,len(caption)-2)**2,(),height/2+8)


def change(a,verb,b):
    """The operator belongs on the transition between the two states."""
    if not isinstance(verb,str) or not verb.strip():raise ValueError('Name the change')
    a,b=terminal(a),terminal(b)
    words=wrap(verb,118,17)
    gap=max(73,max(measure(t,17) for t in words)+16)
    axis=max(a.axis,b.axis,len(words)*20.57+8)
    h=axis+max(a.h-a.axis,b.h-b.axis)
    x=a.w+gap
    items=[*a.put(0,axis-a.axis),*b.put(x,axis-b.axis),line(a.w,axis,x,axis,True)]
    for row in lines(words,gap,axis-7-20.57*len(words),17):
        row[1]=a.w;items.append(row)
    return Box(x+b.w,h,items,a.penalty+b.penalty+max(0,len(words)-2)**2,
               a.changes+b.changes,axis,True,(a.w/2,axis-a.axis),(x+b.w/2,axis-b.axis+b.h))


def feedback(q,first,last,label):
    gap=24
    caption=wrap(label,max(160,q.w-12),17)
    w=max([q.w]+[measure(t,17)+8 for t in caption])
    marks=list(q.put((w-q.w)/2,0))
    x=(w-q.w+first.w)/2;z=w-(w-q.w+last.w)/2;y=q.h+gap
    if z-x<14:raise ValueError('Return requires distinct start and finish.')
    marks.extend([line(z,q.axis+last.h-last.axis,z,y),line(z,y,x,y),line(x,y,x,q.axis+first.h-first.axis,True),
                  *lines(caption,w,y+2,17)])
    return Box(w,y+5+21*len(caption),marks,q.penalty,q.changes)


SKETCH_WIDTH=176
SKETCH_HEIGHT=116


def accompanied(body,sample):
    """A noncausal attachment. Keep the main path on the object, never on a caption."""
    w=max(body.w,sample.w)+24
    y=12+body.h+19
    h=y+sample.h+10
    marks=[['b',0,0,w,h,'#F6F9FA','#8EA0AA'],*body.put((w-body.w)/2,12),
           ['l',10,y-10,w-10,y-10,'#A7B5BD',1.2],*sample.put((w-sample.w)/2,y)]
    return Box(w,h,marks,body.penalty+sample.penalty,body.changes+sample.changes,12+body.axis)


def uses_sketch(node):
    return isinstance(node,list) and any(
        x in ('sketch','field') if isinstance(x,str) and i==0 else uses_sketch(x) for i,x in enumerate(node))


def spatial(label,marks,notes):
    """One shared physical frame, with ordered evidence or callouts at real landmarks."""
    central=sketch(label,marks,420,280)
    left=[];right=[]
    for side,x,y,node in notes:
        if side not in ('left','right') or not (0<=x<=420 and 0<=y<=280):
            raise ValueError('Use a point inside the 420 by 280 physical field')
        (left if side=='left' else right).append((y,x,node))
    if not notes:raise ValueError('Identify a feature in the shared field')
    def pack(arm):
        arm.sort(key=lambda row:row[0])
        w=max([0]+[n.w for y,x,n in arm])
        h=sum(n.h+18 for y,x,n in arm)-18
        return (w+41 if arm else 0,h)
    lw,lh=pack(left);rw,rh=pack(right)
    mid=max(central.axis,lh/2,rh/2)
    cy=mid-central.axis
    height=max(cy+central.h,mid+max(lh,rh)/2)
    # Separate leader tracks at crowded heights. Physical directions and
    # feature dots remain in the foreground. Preserve the artist's anchor.
    central_marks=list(central.put(lw,cy))
    # Do not change the painter order of a composite object. Protect only
    # markers and directions that are not covered by a later material layer.
    def exposed(i,m):
        if not (m[0]=='a' or (m[0]=='d' and m[3]<=12)):return False
        for t in central_marks[i+1:]:
            if t[0] not in ('b','r','d'):continue
            if m[0]=='a':return False
            x,y=m[1:3]
            if t[0]=='d' and math.hypot(x-t[1],y-t[2])<=m[3]+t[3]:return False
            if t[0]!='d' and t[1]-m[3]<=x<=t[1]+t[3]+m[3] and t[2]-m[3]<=y<=t[2]+t[4]+m[3]:return False
        return True
    salient=[];items=[]
    for i,m in enumerate(central_marks):
        (salient if exposed(i,m) else items).append(m)
    def beside(u,v):
        for t,a,b,c,d,*_ in salient:
            if t=='d':
                if math.hypot(a-u,b-v)<=c+3:return True
            elif min(math.hypot(a-u,b-v),math.hypot(c-u,d-v))<10:return True
        return False
    def track_cost(sx,sy,px,py,landing):
        cost=abs(landing-py)*.35+abs(landing-sy)*.06
        for t,a,b,c,d,*_ in salient:
            if t=='d':
                if min(sx,px)<a<max(sx,px) and abs(landing-b)<c+3:cost+=10
            elif min(a,c)<max(sx,px) and max(a,c)>min(sx,px):
                if min(b,d)-5<=landing<=max(b,d)+5:cost+=24
        return cost
    for arm,side,total in [(left,-1,lh),(right,1,rh)]:
        if not arm:continue
        edge=lw if side==-1 else lw+central.w
        # Pool adjacent targets until their callout intervals no longer intersect.
        # Keep callout centres near the contact, preserving vertical order.
        pool=[]
        for y,x,n in arm:
            pool.append([cy+8+y,n.h,[(y,x,n)]])
            while len(pool)>1:
                b=pool.pop();a=pool.pop()
                if a[0]+a[1]/2+18<=b[0]-b[1]/2:
                    pool.extend([a,b]);break
                span=a[1]+b[1]+18
                pool.append([.5*(a[0]-a[1]/2+b[0]+b[1]/2),span,a[2]+b[2]])
        top=0;rem=total
        heights=[cy+8+y for y,x,node in arm]
        last=cy-2
        count=0
        for center,span,batch in pool:
            at=min(height-rem,max(top,center-span/2))
            for y,x,n in batch:
                u=lw+(central.w-420)/2+x;v=cy+8+y
                attach=edge+side*41
                pos=attach-n.w if side<0 else attach
                items.extend(n.put(pos,at))
                origin=at+n.axis
                # Enter from the closest clear track, then approach the true
                # landmark over a short diagonal instead of hiding a direction.
                lo=last+8
                hi=cy+central.h-8
                if count+1<len(heights):
                    hi=min(hi,(v+heights[count+1])/2-4)
                permitted=[v+d for d in [0,-10,10,-19,19,-30,30] if lo<=v+d<=hi]
                track=min(permitted or [max(lo,min(v,hi))],
                          key=lambda z:track_cost(edge,origin,u,v,z))
                count+=1;last=track
                bend=u+side*min(abs(u-edge)*.6,abs(track-v)*1.5)
                path=[(attach,origin),(edge+side*6,track),(bend,track),(u,v)]
                for c,sz in [('#FFFFFF',3.8),('#35434A',1.55)]:
                    for (i,j),(k,m) in zip(path,path[1:]):
                        if math.hypot(k-i,m-j)>.01:items.append(['l',i,j,k,m,c,sz])
                if not beside(u,v):
                    items.extend([['d',u,v,4,'#ffffff'],['d',u,v,2.6,'#172F3B']])
                at+=n.h+18
            top=at;rem-=span+18
    items.extend(salient)
    return Box(lw+central.w+rw,height,items,0,(),mid,True)


def options(scene,ratios,width,mag,allow_flip=True):
    """Bounded search over subtree orientations. Preserve ordering and incidence."""
    shared=uses_sketch(scene)
    def obj(s,below=False):
        if not isinstance(s,list) or len(s)<2:raise ValueError('Invalid scene node')
        tag,*fields=s
        if tag=='field':
            legend,marks,notes=fields
            if any(j[3][0] not in ('op','unit','pic','text') for j in notes):
                raise ValueError('Use individual callouts on the spatial field')
            return [spatial(legend,marks,[(d,x,y,obj(v)[0]) for d,x,y,v in notes])]
        if tag=='sample':
            body,evidence=fields
            if body[0] not in ('op','sketch','unit','matrix','change','feed','field'):
                raise ValueError('Attach evidence to one state, change or fed operator')
            def photos(e):
                return e[0]=='pic' or (e[0] in ('row','stack') and all(photos(a) for a in e[1:]))
            if not photos(evidence):raise ValueError('Use an image or aligned images as evidence')
            return [accompanied(a,b) for a,b in choices([body,evidence])]
        if tag=='sketch':return [sketch(*fields)]
        if tag=='change':
            a,verb,b=fields
            return [change(x,verb,y) for x,y in choices([a,b])]
        if tag=='align':
            upper,lower,links=fields
            if any(it[0] not in ('op','unit','pic','group','feed','tap','sketch','sample') for it in upper+lower):
                raise ValueError('Use individual states or named groups in align')
            return [aligned(u,v,links) for u in choices(upper) for v in choices(lower)]
        if tag=='diamond':
            if len(fields)!=4:raise ValueError('Need source, two paths, and comparison')
            return [diamond(ns) for ns in choices(fields)]
        if tag=='route':
            main,upper,lower=fields
            if not isinstance(main,list) or len(main)<2:raise ValueError('Supply a main path')
            def sides(arm,below=False):
                if arm is None:return [None]
                idx,part=arm
                return [(idx,terminal(q)) for q in obj(part,below=below)]
            top=sides(upper);bottom=sides(lower,True)
            # An outer arrow and a local side input must never form a spurious chain.
            beds=list(main)
            for arm in (upper,lower):
                if arm is not None and (type(arm[0])!=int or not 0<=arm[0]<len(beds)):
                    raise ValueError('Unknown route index')
            for arm,kind in ((upper,'feed'),(lower,'tap')):
                if arm and beds[arm[0]][0]==kind:
                    if upper and lower and upper[0]==lower[0]:
                        raise ValueError('Both ports occupied. Collect the inputs with a join or expose a separate substep.')
                    beds[arm[0]]=['_'+kind,*beds[arm[0]][1:]]
            possible=(route(ns,a,b) for ns in choices(beds) for a in top for b in bottom)
            return sorted(possible,key=lambda q:q.penalty+max(0,q.w-965)/22+q.h/170)[:12]
        if tag=='matrix':return [matrix(*fields)]
        if tag in ('feed','tap','_feed','_tap'):
            if len(fields)!=2:raise ValueError('Use two contact objects')
            return [attachment(ns,tag.endswith('feed'),tag.startswith('_')) for ns in choices(fields)]
        if tag=='unit':
            head,detail=fields
            title=wrap(head,width,19,True);cap=wrap(detail,width,17)
            if not title or not cap:raise ValueError('A unit needs a name and its distinguishing detail')
            w=max([measure(t,19,True) for t in title]+[measure(t,17) for t in cap])+22
            h=len(title)*22.99+len(cap)*20.57+21
            marks=[['b',0,0,w,h,'#ffffff',EDGE]]+lines(title,w,8,19,True)+lines(cap,w,13+len(title)*22.99,17)
            return [Box(w,h,marks,max(0,len(title)+len(cap)-3)**2)]
        if tag in ('text','op'):
            label,=fields
            if not isinstance(label,str) or not label.strip():raise ValueError('Blank label')
            plain=tag=='text';size=17 if plain else 19
            cap=wrap(label,width,size)
            w=max(46,max(measure(t,size) for t in cap)+(6 if plain else 23))
            h=len(cap)*size*1.21+(4 if plain else 18)
            marks=[] if plain else [['b',0,0,w,h,'#ffffff',EDGE]]
            return [Box(w,h,marks+lines(cap,w,2 if plain else 9,size),max(0,len(cap)-2)**2*1.7)]
        if tag=='pic':
            key,label,preset=fields
            ratio=ratios[key]
            side=mag*dict(S=104,M=142,L=193)[preset]
            iw=side*math.sqrt(ratio);ih=iw/ratio
            # A portrait half as wide as its height must not dwarf the mechanism
            # merely because the two images had the same allocated area.
            capwidth=iw+4
            if shared and preset!='L':
                shrink=min(1,SKETCH_HEIGHT/ih,SKETCH_WIDTH/iw)
                if shrink<1:
                    iw*=shrink;ih*=shrink
                    capwidth=max(iw+4,min(SKETCH_WIDTH,capwidth+18))
            if min(iw,ih)<=2:raise ValueError('Choose a legible crop')
            cap=wrap(label,capwidth,17)
            w=max([iw]+[measure(t,17) for t in cap])
            frame_marks=([['b',0,0,w,ih,'#FFFFFF',EDGE]] if w>iw+2 else [])
            return [Box(w,ih+len(cap)*20.57+(5 if cap else 0),
                        frame_marks+[['b',(w-iw)/2,0,iw,ih,'#ffffff',EDGE],['i',(w-iw)/2+1,1,iw-2,ih-2,key]]+
                        lines(cap,w,ih+4,17),max(0,len(cap)-2)**2,(),ih/2)]
        if tag=='group':
            label,color,child=fields
            return [frame(q,label,color,below) for q in obj(child)]
        if tag=='return':
            label,child=fields
            if child[0]!='flow':raise ValueError('Use return with a flow')
            return [feedback(sequence(ns,True,True),terminal(ns[0]),terminal(ns[-1]),label) for ns in choices(child[1:])]
        if tag not in ('flow','down','row','stack','fork','split','join','fuse'):
            raise ValueError('Unknown constructor '+str(tag))
        if len(fields)<(3 if tag in ('fork','join','split','fuse') else 2):
            raise ValueError('Missing operand in '+tag)
        horizontal=tag in ('row','flow','fork','join')
        result=[]
        for ns in choices(fields):
            if tag=='stack' and allow_flip and fields[0][0]=='field' and len(ns)>=3:
                support=sequence(ns[1:],True,False,28)
                if support.w<1090:
                    band=sequence([ns[0],support],False,False,24)
                    band.changes+=('adjacent supporting views',)
                    band.penalty+=.75
                    result.append(band)
            for flip in ([False,True] if allow_flip and not any(child[0] in ("feed","tap") for child in fields) else [False]):
                axis=horizontal!=flip
                if tag in ('row','stack','flow','down'):
                    q=sequence(ns,axis,tag in ('flow','down'))
                else:q=branch(ns,axis,tag in ('fork','split'))
                if flip:
                    q.penalty+=5 if tag in ('row','stack') else 3
                    q.changes+=(tag+' axis',)
                result.append(q)
                if not flip and tag=='flow' and len(ns)>2 and q.w>970 and allow_flip:
                    result.extend(fold(ns,cut) for cut in range(1,len(ns)))
        # Keep multiple shapes of the same structure, including its intended reading.
        keep={}
        for q in result:
            key=(round(q.w/32),round(q.h/32))
            if key not in keep or q.penalty<keep[key].penalty:keep[key]=q
        return sorted(keep.values(),key=lambda q:q.penalty+q.w*q.h/120000+max(0,q.h-850)/22+max(0,q.w-960)/30)[:10]
    def choices(fields):
        pool=[()]
        for s in fields:
            items=obj(s)
            pool=[p+(n,) for p in pool for n in items]
            if len(pool)>45:
                pool=sorted(pool,key=lambda ns:sum(q.penalty+q.w*q.h/120000+max(0,q.h-850)/22 for q in ns))[:45]
        return pool
    return obj(scene)


def compose(scene,assets,allow_flip=True):
    if isinstance(scene,list) and scene and scene[0]=='board':
        from drawing_board import compose as draw_board
        return draw_board(scene,assets,allow_flip)
    if isinstance(scene,list) and len(scene)==1 and isinstance(scene[0],list):
        scene=scene[0]
    elif isinstance(scene,list) and len(scene)>1 and all(isinstance(obj,list) for obj in scene):
        # Preserve document order, without inventing causal links.
        scene=['stack',*scene]
    ratios={}
    for key,p in assets.items():
        with Image.open(p) as im:ratios[key]=im.width/im.height
    anchored=(isinstance(scene,list) and len(scene)>1 and scene[0]=='stack' and
              isinstance(scene[1],list) and scene[1] and scene[1][0]=='field')
    def candidates():
        for width in (158,120,202,96,84):
            for factor in (1,.84,1.16):
                for q in options(scene,ratios,width,factor,allow_flip):
                    scale=min(1.22,970/q.w)
                    # Physical type is protected. Taller arrangements are allowed.
                    if scale<.89:continue
                    h=q.h*scale
                    score=q.penalty+abs(1-factor)*5+abs(h-565)/92+max(0,h-840)/18+abs(970-q.w*scale)/60
                    if anchored:
                        if 'stack axis' in q.changes:score+=7
                        # Long photographic captions may be intrinsic. Do not let
                        # the sum of text penalties outweigh all available space.
                        score+=max(0,h-850)/22
                    yield score,q,scale
    best=min(candidates(),key=lambda s:s[0],default=None)
    if best is None:raise ValueError('No legible footprint. Reorganize the scientific relation or split a detail.')
    _,q,scale=best
    draw=[]
    for item in q.put((1000/scale-q.w)/2,14/scale):
        tag,*params=item
        for j,v in enumerate(params):
            if type(v) in (float,int):
                if tag=='t' and j==5:params[j]=round(v*scale)
                else:params[j]=round(v*scale,3)
        draw.append([tag,*params])
    return dict(height=math.ceil(q.h*scale+28),draw=draw,axis_changes=list(q.changes))


if __name__=='__main__':
    ap=argparse.ArgumentParser(description=__doc__)
    ap.add_argument('scene',type=Path)
    ap.add_argument('--fixed-axes',action='store_true')
    args=ap.parse_args()
    record=json.loads(args.scene.read_text())
    assets={k:args.scene.parent/path for k,path in record.get('assets',{}).items()}
    print(json.dumps(compose(record['scene'],assets,not args.fixed_axes),indent=1,ensure_ascii=False))
