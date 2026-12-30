"""Build editable framework scenes from nested operations and registered views.

The subject and scientific links are chosen by the author. Local units reserve
measured space before their owner is placed. No inferred results or code eval.
"""
from dataclasses import replace
from compose_framework import measure, wrap
from framework_layout import piece, state, frame, board, details, run, residual
from layout_parts import coordinate


def _words(text, w, z, bold):
    if not isinstance(text,str) or not text.strip():
        raise ValueError('A visible action or state needs a name')
    rows=[s for line in text.splitlines() for s in wrap(line,w,z,bold)]
    if any(measure(s,z,bold)>w for s in rows):
        raise ValueError('Shorten the label or widen its owner')
    return '\n'.join(rows),len(rows)*1.22*z


def _make(item, files, gap, *, from_output=False):
    def unit(x):return _make(x,files,gap)
    if not isinstance(item,list) or not item:raise ValueError('Expected a subject expression')
    op,*a=item
    if op=='view':
        key,w,name=a
        if key not in files:raise ValueError('View must have a registered image')
        return state(key,w,label=name,source=files[key],size=18)
    if op=='term':
        w,text,fill=a
        w=coordinate(w)
        if gap<18 and isinstance(text,str) and text.strip():
            limit=max(measure(word,19,True) for word in text.split())+19
            w=min(w,max(limit,w-9))
        s,h=_words(text,w-18,19,True)
        return frame(piece(w-18,h,[['label',0,0,w-18,s,19,'center',True]]),pad=(9,13,9,13),fill=fill)
    if op=='show':
        w,h,name,marks,fill=a
        w,h=coordinate(w),coordinate(h)
        if not isinstance(marks,list) or not marks:raise ValueError('Draw the actual operation')
        title,th=_words(name,w-12,20,True)
        q=piece(w,th+8+h,[['label',6,0,w-12,title,20,'center',True],
                            ['group',0,th+8,marks]],axis=(w/2,th+8+h/2))
        return frame(q,pad=(5 if gap<18 else 9,9,5 if gap<18 else 9,9),fill=fill)
    if op=='depict':
        state_expr,picture=a
        if not isinstance(picture,list) or not picture or picture[0] not in ('view','compare','around'):
            raise ValueError('A registered view or a matched set must accompany its owner')
        signal=unit(state_expr)
        view=unit(picture)
        # The horizontal axis stays on the owner. A comparison may be much
        # taller than its owner. Keep the exact horizontal contacts exposed.
        owner=frame(signal,pad=(max(0,(view.w-signal.w)/2),0,max(0,(view.w-signal.w)/2),0),
                    fill='none',stroke='none',weight=0) if view.w>signal.w else signal
        if view.w>signal.w and state_expr[0]=='term':
            owner=unit(['term',view.w+(9 if gap<18 else 0),*state_expr[2:]])
        pair=run(owner,view,direction='down',gap=12,link='line',pivot=0)
        return frame(pair,pad=6,stroke='slate',weight=1.1)
    if op=='around':
        body,fill=a
        return frame(_make(body,files,gap,from_output=from_output),pad=10,fill=fill)
    if op=='add':
        change,=a
        return residual(unit(change))
    if op=='compare':
        direction,children=a
        return run(*map(unit,children),direction=direction,gap=18,link='none',pivot='center')
    if op=='route':
        nodes,extras,*turn=a
        if len(nodes)<2 or len(turn)>1:raise ValueError('Give a source and a destination')
        terms=[]
        for i,node in enumerate(nodes):
            t=unit(node)
            # Ports are on the current owner, never at a detached page landmark.
            terms.append(replace(t,points={f'{i}above':(t.axis[0],0),f'{i}below':(t.axis[0],t.h)}))
        # A supplying subroute emits the output of its final operation.
        # A consuming subroute accepts an input at its first operation.
        q=run(*terms,gap=gap,pivot=len(terms)-1 if from_output else 0)
        ends=[q.points[f'{i}above'] for i in (0,len(terms)-1)]
        grouped={'above':{},'below':{}}
        kinds={}
        for i,side,relation,detail in extras:
            if type(i)!=int or not 0<=i<len(terms) or side not in grouped:
                raise ValueError('Attach directly to an existing operation')
            key=f'{i}{side}'
            if key in kinds or relation not in ('in','out','leader'):
                raise ValueError('Use distinct anchors and a supported relation')
            grouped[side][key]=replace(_make(detail,files,gap,from_output=relation=='in'),points={})
            kinds[key]=relation
        for side,subs in grouped.items():
            if not subs:continue
            ordered=sorted(subs,key=lambda k:q.points[k][0])
            q=details(q,subs,side=side,gap=32)
            lines=q.marks[-1][-1]
            for j,k in enumerate(ordered):
                _,x,y,u,v,*_=lines[j]
                if kinds[k]=='in':lines[j]=['arrow',u,v,x,y]
                if kinds[k]=='out':lines[j]=['arrow',x,y,u,v]
                if side=='above' and turn and turn[0]:
                    a=subs[k].axis[0]
                    if u-a<ends[0][0]+5 or u-a+subs[k].w>ends[1][0]-5:
                        raise ValueError('Return path crosses an attached detail')
        if turn and turn[0]:
            label=turn[0]
            (x,y),(u,v)=[q.points[f'{i}above'] for i in (0,len(terms)-1)]
            if not isinstance(label,str) or '\n' in label or measure(label,18)>u-x:
                raise ValueError('Use a short feedback label')
            links=[['line',u,v,u,-25,'black',1.7],['line',u,-25,x,-25,'black',1.7],
                   ['arrow',x,-25,x,y],['label',x,-51,u-x,label,18,'center']]
            q=piece(q.w,q.h+54,[['group',0,54,q.marks+links]],axis=(q.axis[0],q.axis[1]+54))
        return replace(q,points={})
    raise ValueError('Unsupported subject expression '+str(op))


def assemble(expression, files):
    """Return ordinary native board commands. Adapt spacing and reflow names, never scale text or evidence."""
    for gap in (34,26,18,14):
        body=_make(expression,files,gap)
        if body.w<=980.00001:break
    return board(body)
