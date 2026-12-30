"""Compile an authored scientific drawing into native PowerPoint marks.
All coordinates are in thousandths of print width. No evaluation of executable input.
"""
import math
import re
from PIL import Image
from compose_framework import measure, wrap

COLOURS={'ink':'#20323A','slate':'#617580','white':'#FFFFFF','black':'#000000',
         'grey':'#BBC6CB','blue':'#225A92','ice':'#DBEBF5','teal':'#0B7879',
         'mint':'#CEEAE2','rust':'#BA492A','gold':'#E2A041','sand':'#FAE9C8','none':'none'}


def colour(s):
    if s in COLOURS:return COLOURS[s]
    if isinstance(s,str) and re.fullmatch('#[0-9a-fA-F]{6}',s):return s.upper()
    raise ValueError('Use a valid ink or six-digit colour')


def number(x):
    if type(x) not in (int,float) or not math.isfinite(x):raise ValueError('Finite coordinates required')
    return x


def curve(data,dx,dy,fill,stroke,width):
    token=r'[MLCQZ]|[-+]?(?:\d+\.?\d*|\.\d+)'
    if re.sub(token,'',data).strip(' ,\n\t\r'):raise ValueError('Use absolute M L C Q Z')
    tokens=re.findall(token,data)
    seq=[];coords=[];start=0
    if not tokens or tokens[0]!='M':raise ValueError('Begin path at M')
    while start<len(tokens):
        op=tokens[start];start+=1
        count={'M':2,'L':2,'Q':4,'C':6,'Z':0}.get(op)
        if count is None:raise ValueError('Each segment needs an explicit command')
        values=[number(float(v)) for v in tokens[start:start+count]];start+=count
        if len(values)!=count:raise ValueError('Incomplete path')
        seq.append((op,values));coords+=values
    if fill=='none' and (stroke=='none' or width<=0):
        raise ValueError('Path has no visible ink')
    painted=False
    for op,vals in seq:
        if op=='M':
            origin=point=vals
        elif op=='Z':
            point=origin
        else:
            painted |= any(vals[j:j+2]!=point for j in range(0,len(vals),2))
            point=vals[-2:]
    if not painted:raise ValueError('Path has no painted segment')
    xs=coords[::2];ys=coords[1::2]
    x,y=min(xs),min(ys);w=max(xs)-x;h=max(ys)-y
    if not (w or h):raise ValueError('Empty path')
    cmds=[]
    for op,vals in seq:
        key={'M':'moveTo','L':'lineTo','C':'cubicBezTo','Q':'quadBezTo','Z':'close'}[op]
        labels=['x1','y1','x2','y2','x','y'] if op=='C' else ['x1','y1','x','y'] if op=='Q' else ['x','y']
        cmds.append({key:{label:v-(x if i%2==0 else y) for i,(label,v) in enumerate(zip(labels,vals))}})
    mark=['path',x+dx,y+dy,max(.1,w),max(.1,h),colour(fill),colour(stroke),number(width),cmds]
    if fill!='none' and (stroke=='none' or width==0):
        from place_labels import segments, has_filled_area
        if not has_filled_area(list(segments(mark))):
            raise ValueError('A path with no stroke must enclose a visible area')
    return mark


def compose(scene,assets,allow_flip=True):
    if len(scene) not in (3,4):raise ValueError('Use a board and an optional local fit flag')
    tag,height,commands=scene[:3]
    settle=len(scene)==4
    if settle and scene[-1]!='fit':raise ValueError('Use fit to request local label placement')
    if tag!='board' or not commands or not 0<number(height)<=5000:raise ValueError('Use a board and its actual extent')
    draw=[];warnings=[];texts=[];images=[];origins=[];count=0;inset_roles={}
    def put(mark,i):
        t,x,y,u,v,*r=mark
        if t in ('a','l'):
            if (x,y)==(u,v):raise ValueError('Empty line')
            x0,y0,x1,y1=min(x,u),min(y,v),max(x,u),max(y,v)
        else:
            if not u>0 or not v>0:raise ValueError('Positive extent required')
            x0,y0,x1,y1=x,y,x+u,y+v
        if t not in ('i','t','a') and (number(r[2] if t!='l' else r[1])<0):raise ValueError('Negative thickness')
        if not (0<=x0 and 0<=y0 and x1<=1000.001 and y1<=height+.001):
            warnings.append(f'{i}: outside board {x0:g} {y0:g} {x1:g} {y1:g}')
        draw.append(mark);origins.append(i)
    def geometry(a,dx,dy,i):
        if len(draw)>6000:raise ValueError('Excessive number of native marks')
        op,*p=a
        if op=='path':
            f,c,t,data=p
            put(curve(data,dx,dy,f,c,t),i);return
        if op=='image':
            key,*p=p
        x,y,w,h=map(number,p[:4]);x+=dx;y+=dy
        if op in ('box','oval'):
            f,c,t=p[4:]
            if f=='none' and (c=='none' or not t):raise ValueError('Invisible shape')
            if op=='oval':x-=w;y-=h;w*=2;h*=2
            put([op,x,y,w,h,colour(f),colour(c),number(t)],i)
        elif op in ('line','arrow'):
            if op=='arrow' and len(p)!=4:raise ValueError('Arrow takes endpoints only')
            if op=='arrow':put(['a',x,y,w+dx,h+dy],i)
            else:
                c,t=p[4:]
                if c=='none' or number(t)<=0:raise ValueError('Line has no visible ink')
                put(['l',x,y,w+dx,h+dy,colour(c),number(t)],i)
        elif op=='image':
            with Image.open(assets[key]) as image:
                mag=min(w/image.width,h/image.height)
                iw,ih=image.width*mag,image.height*mag
            x+=(w-iw)/2;y+=(h-ih)/2
            images.append((i,x,y,x+iw,y+ih))
            put(['i',x,y,iw,ih,key],i)
            put(['box',x,y,iw,ih,'none','#637782',1.1],i)
        else:raise ValueError('Unrecognized mark '+str(op))
    def visit(items,dx=0,dy=0,prefix=''):
        nonlocal count
        from layout_parts import resolve
        for j,cmd in enumerate(resolve(items)):
            count+=1
            if count>6000:raise ValueError('Excessive number of commands')
            i=prefix+str(j)
            if not isinstance(cmd,list) or not cmd:raise ValueError('Use command arrays')
            if cmd[0]=='scale':
                # Place multiple local groups against one linear physical reference.
                # Scale positions only. Stroke, label size and object dimensions stay fixed.
                _,axis,lo,hi,start,stop,stations=cmd
                lo,hi,start,stop=map(number,(lo,hi,start,stop))
                if (axis not in ('x','y') or lo==hi or start==stop or len(prefix)>55
                        or not isinstance(stations,list) or not stations or len(stations)>6000):
                    raise ValueError('Supply a linear reference and nonempty anchor list')
                for a,(value,children) in enumerate(stations):
                    if not min(lo,hi)<=number(value)<=max(lo,hi):
                        raise ValueError('Anchor outside the declared physical range')
                    if not isinstance(children,list) or not children:
                        raise ValueError('Use marks relative to the anchor')
                    pos=number(start+(value-lo)/(hi-lo)*(stop-start))
                    visit(children,dx+(pos if axis=='x' else 0),
                          dy+(pos if axis=='y' else 0),i+'.'+str(a)+'.')
                continue
            if cmd[0]=='views':
                # One local coordinate system and layer order, independent origins.
                _,base,states=cmd
                if not isinstance(base,list) or not base or not isinstance(states,list) or len(states)<2 or len(prefix)>55:
                    raise ValueError('Use a common drawing and at least two separate views')
                if len(states)>500:raise ValueError('Excessive view count')
                positions=set()
                for v,(tx,ty,delta) in enumerate(states):
                    pos=number(tx),number(ty)
                    if pos in positions or not isinstance(delta,list):
                        raise ValueError('Assign distinct view positions and command lists')
                    positions.add(pos)
                    at=i+'.'+str(v)+'.'
                    visit(base,dx+tx,dy+ty,at+'base.')
                    visit(delta,dx+tx,dy+ty,at+'change.')
                continue
            if cmd[0] in ('group','_local'):
                if cmd[0]=='_local' and len(cmd)==5:
                    inset_roles[i]=cmd[4]
                    cmd=cmd[:4]
                _,tx,ty,children=cmd
                if len(prefix)>55 or not isinstance(children,list) or not children:raise ValueError('Check group')
                visit(children,dx+number(tx),dy+number(ty),i+('.~.' if cmd[0]=='_local' else '.'))
                continue
            if cmd[0]=='transfer':
                _,x1,y1,x2,y2,word,side=cmd
                x,y=(number(x1)+number(x2))/2,(number(y1)+number(y2))/2
                size=18
                w=math.ceil(measure(word,size))+5
                if y1==y2 and side in ('above','below'):
                    if w>abs(x1-x2):warnings.append(f'{i}: action wider than transfer')
                    x-=w/2
                    y+=6 if side=='below' else -28
                elif x1==x2 and side in ('left','right'):
                    x+=8 if side=='right' else -8-w
                    y-=11
                else:raise ValueError('Use an axial transfer and a compatible side')
                geometry(['arrow',x1,y1,x2,y2],dx,dy,i+'.a')
                cmd=['label',x,y,w,word,size,'center']
            if cmd[0]=='repeat':
                n,sx,sy,children=cmd[1:]
                if type(n)!=int or not 0<n<=500 or len(prefix)>55 or not isinstance(children,list) or not children:raise ValueError('Check repeat')
                for k in range(n):visit(children,dx+number(sx)*k,dy+number(sy)*k,i+'.'+str(k)+'.')
                continue
            if cmd[0]!='label':
                geometry(cmd,dx,dy,i);continue
            _,x,y,w,label,size,*style=cmd
            x=number(x)+dx;y=number(y)+dy
            align=style[0] if style else 'left'
            bold=style[1] if len(style)>1 else False
            if align not in ('left','center','right') or not 15<=number(size)<=48 or not number(w)>0 or not label.strip():
                raise ValueError('Check type, width and alignment')
            rows=[]
            for para in label.splitlines():
                if measure(para,size,bold)<=w:rows.append(para)
                else:rows.extend(wrap(para,w,size,bold))
            if len(rows)>len(label.splitlines()):warnings.append(f'{i}: wraps to {len(rows)} lines')
            for row in rows:
                if not row.strip():
                    # A blank line is spacing, never an empty editable text shape.
                    y+=size*1.22
                    continue
                width=measure(row,size,bold)
                if width>w+1:warnings.append(f'{i}: single word is too wide')
                start=x+{'left':0,'center':(w-width)/2,'right':w-width}[align]
                texts.append((i,start,y+size*.12,start+width,y+size*1.09))
                put(['t',x,y,w,size*1.22,row,size,bold,align],i)
                y+=size*1.22
    visit(commands)
    routes={}
    for m,i in zip(draw,origins):
        if m[0] in ('a','l'):
            prev=routes.setdefault(tuple(m),i)
            if prev!=i:warnings.append(f'{i}: same directed segment as {prev}')
    from place_labels import propose
    notes,shifts=propose(draw,origins,height,settle)
    warnings.extend(notes)
    # Opaque rectangular layers can hide an entire component or a direction tip.
    # Use actual contained content, not percentage-of-page heuristics.
    for idx,mark in enumerate(draw):
        t,x,y,w,h,*tail=mark
        if t!='i' and not (t=='box' and tail[0]!='none'):continue
        lost=[]
        # Guard inclusive edges against arithmetic drift in aspect-ratio fitting.
        eps=1e-8
        for j,prev in enumerate(draw[:idx]):
            k,a,b,c,d,*rest=prev
            if k in ('a','l'):
                if k=='a' and x<c<x+w and y<d<y+h:
                    lost.append(origins[j]+' tip')
                elif x<min(a,c)<=max(a,c)<x+w and y<min(b,d)<=max(b,d)<y+h:
                    lost.append(origins[j])
            elif k=='t' and x-eps<=a and y-eps<=b and a+c<=x+w+eps and b+d<=y+h+eps:lost.append(origins[j])
            elif (k=='i' or k=='box' and rest[0]!='none' and (rest[1]=='none' or not rest[2])) and x-eps<=a and y-eps<=b and a+c<=x+w+eps and b+d<=y+h+eps:lost.append(origins[j])
            elif x<a and y<b and a+c<x+w and b+d<y+h:lost.append(origins[j])
        if lost:warnings.append(f'{origins[idx]}: opaque layer covers '+', '.join(lost))
    if shifts:
        delta={m['command']:(m['dx'],m['dy']) for m in shifts}
        moved=[]
        for i,x,y,u,v in texts:
            a,b=delta.get(i,(0,0))
            moved.append((i,x+a,y+b,u+a,v+b))
        texts=moved
    for j,(i,x,y,u,v) in enumerate(texts):
        for k,a,b,c,d in texts[:j]+images:
            if min(c,u)-max(a,x)>1 and min(d,v)-max(b,y)>1:
                warnings.append(f'{i}: inspect overlap with {k}')
        for mark,src in zip(draw,origins):
            if mark[0] not in ('a','l'):continue
            _,a,b,c,d,*_=mark
            lo,hi=0,1
            for z,delta,mn,mx in ((a,c-a,x+1,u-1),(b,d-b,y+2,v-2)):
                if delta:
                    t,r=sorted(((mn-z)/delta,(mx-z)/delta))
                    lo,hi=max(lo,t),min(hi,r)
                elif not mn<z<mx:hi=-1
            if lo<hi:warnings.append(f'{i}: inspect stroke {src} across "{next(m[5] for m,idx in zip(draw,origins) if idx==i)}"')
    return dict(draw=draw,height=height,axis_changes=[],inspect=warnings,source_index=origins,local_moves=shifts,**({"inset_roles":inset_roles} if inset_roles else {}))
