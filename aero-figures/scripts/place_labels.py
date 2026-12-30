"""Propose local label placement in a native diagram. Never move the scientific marks."""
from math import cos, sin, pi
from compose_framework import measure


def segments(mark):
    op,x,y,w,h,*rest=mark
    if op in ('a','l'):
        yield (x,y,w,h)
    elif op in ('box','i'):
        yield from [(x,y,x+w,y),(x,y,x,y+h),(x+w,y,x+w,y+h),(x,y+h,x+w,y+h)]
    elif op=='oval':
        a,b=x+w,y+h/2
        for i in range(1,33):
            c=x+w/2*(1+cos(pi*i/16))
            d=y+h/2*(1+sin(pi*i/16))
            yield a,b,c,d
            a,b=c,d
    elif op=='path':
        implicit=rest[0]!='none'
        origin=None
        for row in rest[-1]:
            key,pt=next(iter(row.items()))
            if key=='moveTo':
                if implicit and origin and (a,b)!=origin:
                    yield (a,b,*origin)
                a,b=origin=(x+pt['x'],y+pt['y'])
                continue
            if key in ('close','lineTo'):
                c,d=origin if key=='close' else (x+pt['x'],y+pt['y'])
                yield a,b,c,d
                a,b=c,d
                continue
            controls=[(a,b),(x+pt['x1'],y+pt['y1'])]
            if 'x2' in pt:controls.append((x+pt['x2'],y+pt['y2']))
            controls.append((x+pt['x'],y+pt['y']))
            for i in range(1,21):
                t=i/20
                r=controls
                while len(r)>1:
                    r=[(a0*(1-t)+a1*t,b0*(1-t)+b1*t) for (a0,b0),(a1,b1) in zip(r,r[1:])]
                c,d=r[0]
                yield a,b,c,d
                a,b=c,d

        if implicit and origin and (a,b)!=origin:
            yield (a,b,*origin)


def has_filled_area(outline):
    # Test winding on a scanline between adjacent vertex heights. Opposed retraces
    # cancel. Do not reject a bow tie merely because its signed areas sum to zero.
    heights=sorted({v for a,b,c,d in outline for v in (b,d)})
    for low,high in zip(heights,heights[1:]):
        if high-low<=1e-8:continue
        for f in (.38196601125,.61803398875):
            y=low+f*(high-low)
            events=[]
            for a,b,c,d in outline:
                if min(b,d)<=y<max(b,d):
                    events.append((a+(c-a)*(y-b)/(d-b),1 if b<d else -1))
            # Opposite curves can straddle a rounding boundary at a shared
            # crossing. Require a nonzero interval of nonzero winding.
            winding=0
            left=None
            for x,sign in sorted(events):
                if winding and x-left>1e-8:return True
                if not winding:left=x
                winding+=sign
    return False


def crosses(seg,box):
    a,b,c,d=seg
    x,y,u,v=box
    lo,hi=0,1
    for z,delta,mn,mx in ((a,c-a,x,u),(b,d-b,y,v)):
        if delta:
            t,r=sorted(((mn-z)/delta,(mx-z)/delta))
            lo,hi=max(lo,t),min(hi,r)
        elif not mn<z<mx:return False
    return lo<hi


def overlap(a,b):
    return min(a[2],b[2])>max(a[0],b[0]) and min(a[3],b[3])>max(a[1],b[1])


def offset(box,dx,dy):
    x,y,u,v=box
    return x+dx,y+dy,u+dx,v+dy


def painted_over(box,layer):
    """Conservative letter collision with a later filled outline, including its interior."""
    bounds,outline=layer
    if not overlap(box,bounds):return False
    if not outline:return True
    if any(crosses(edge,box) for edge in outline):return True
    x=(box[0]+box[2])/2
    y=(box[1]+box[3])/2
    winding=0
    for a,b,c,d in outline:
        if min(b,d)<=y<max(b,d) and a+(y-b)*(c-a)/(d-b)>x:
            winding+=1 if d>b else -1
    return winding!=0


def propose(draw,origins,height,move=False):
    """Keep all lines together. Search within one em and never across a boundary."""
    groups={};areas={};edges=[];pictures=[];opaque=[];log=[];warnings=[]
    for i,(m,k) in enumerate(zip(draw,origins)):
        typ,x,y,w,h,*tail=m
        if typ=='t':
            text,size,bold,align=tail
            width=measure(text,size,bold)
            start=x+{'left':0,'center':(w-width)/2,'right':w-width}[align]
            groups.setdefault(k,[]).append(i)
            areas[i]=(start,y+.15*size,start+width,y+1.04*size)
        elif typ=='i':pictures.append((x,y,x+w,y+h))
        elif typ in ('a','l') or tail[0]!='none' or (tail[1]!='none' and tail[2]):
            outline=list(segments(m))
            if typ in ('box','oval','path') and tail[0]!='none':
                opaque.append((i,((x,y,x+w,y+h),None if typ=='box' else outline)))
            edges.extend(outline)
    for k,rows in groups.items():
        size=draw[rows[0]][6]
        r=[areas[i] for i in rows]
        zone=(min(b[0] for b in r)-size,min(b[1] for b in r)-size,max(b[2] for b in r)+size,max(b[3] for b in r)+size)
        near=[s for s in edges if crosses(s,zone)]
        obstacles=pictures+[b for j,b in areas.items() if j not in rows and overlap(b,zone)]
        # Opaque layers above the text occupy their interior as well as the edge.
        above=[layer for j,layer in opaque if j>min(rows) and overlap(layer[0],zone)]
        def clear(dx,dy,pad):
            # Check the full PowerPoint shape as well as the aligned glyphs.
            for i in rows:
                x,y,w,h=draw[i][1:5]
                if x+dx<0 or y+dy<0 or x+w+dx>1000 or y+h+dy>height:return False
            for box in r:
                x,y,u,v=offset(box,dx,dy)
                b=x-pad,y-pad,u+pad,v+pad
                if x<0 or y<0 or u>1000 or v>height:return False
                if any(painted_over(b,layer) for layer in above):return False
                if any(overlap(b,other) for other in obstacles) or any(crosses(s,b) for s in near):return False
            return True
        if clear(0,0,0):continue
        if move:
            step=size/6
            candidates=sorted((a*a+b*b,abs(a),a*step,b*step) for a in range(-6,7) for b in range(-6,7) if 0<a*a+b*b<=36)
            for _,__,dx,dy in candidates:
                if not clear(dx,dy,1.7):continue
                # Do not move label centres across borders, callouts or curves.
                if any(crosses(((x+u)/2,(y+v)/2,(x+u)/2+dx,(y+v)/2+dy),
                               (min(a,c)-.2,min(b,d)-.2,max(a,c)+.2,max(b,d)+.2))
                       for x,y,u,v in r for a,b,c,d in near):continue
                for i in rows:
                    draw[i][1]+=dx;draw[i][2]+=dy
                    areas[i]=offset(areas[i],dx,dy)
                log.append(dict(command=k,dx=dx,dy=dy,label=draw[rows[0]][5]))
                break
            else:warnings.append(k+': redraw label lane for '+draw[rows[0]][5])
        else:warnings.append(k+': check lettering against boundaries for '+draw[rows[0]][5])
    return warnings,log
