"""Arrange native components. Each endpoint stays attached to its local landmark."""
import math


def coordinate(n):
    if type(n) not in (float,int) or not math.isfinite(n):
        raise ValueError('Use finite board positions')
    return n


def resolve(items):
    if not isinstance(items,list):
        raise ValueError('Use a list of marks')
    if not any(isinstance(c,list) and c and c[0] in ('part','join','mount') for c in items):
        return items
    anchors={}
    names=set()
    arranged=[]
    for c in items:
        if isinstance(c,list) and c and c[0]=='mount':
            _,name,parent,dx,dy,ports,marks=c
            if not isinstance(parent,str) or parent not in anchors:
                raise ValueError('Mount to an earlier port in the same scope')
            u,v=anchors[parent]
            c=['part',name,u+coordinate(dx),v+coordinate(dy),ports,marks]
        arranged.append(c)
        if not isinstance(c,list) or not c or c[0]!='part':continue
        _,name,x,y,ports,marks=c
        if (not isinstance(name,str) or not name or '.' in name or name in names
                or not isinstance(ports,dict) or not isinstance(marks,list) or not marks):
            raise ValueError('Give each part a unique name, local endpoints and marks')
        names.add(name)
        for p,(u,v) in ports.items():
            if not isinstance(p,str) or not p or '.' in p:raise ValueError('Use a simple port name')
            anchors[name+'.'+p]=(coordinate(x)+coordinate(u),coordinate(y)+coordinate(v))
    result=[]
    for c in arranged:
        if isinstance(c,list) and c and c[0]=='part':
            _,name,x,y,ports,marks=c
            result.append(['group',x,y,marks])
        elif isinstance(c,list) and c and c[0]=='join':
            _,first,last,bends,kind=c
            if (not isinstance(bends,list) or len(bends)>1000 or kind not in ('arrow','line')
                    or first not in anchors or last not in anchors):
                raise ValueError('Use named endpoints in the same scope, bends and arrow or line')
            path=[anchors[first],*((coordinate(a),coordinate(b)) for a,b in bends),anchors[last]]
            links=[]
            for j,(a,b) in enumerate(zip(path,path[1:])):
                if a==b:raise ValueError('Remove the zero-length segment')
                if j==len(path)-2 and kind=='arrow':links.append(['arrow',*a,*b])
                else:links.append(['line',*a,*b,'black',2 if kind=='arrow' else 1.25])
            result.append(['group',0,0,links])
        else:result.append(c)
    return result
