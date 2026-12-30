"""Build local scientific comparisons on a free board with editable marks.

Authors supply the mechanism, changing marks, anchors and scientific meaning.
The helper aligns a real landmark, preserves units and places provenance and
optional explanation in slide notes. It has no fixed page layout.
"""
from copy import deepcopy
from layout_parts import coordinate, resolve
from compose_framework import measure


def _xy(p):
    x,y=p
    return coordinate(x),coordinate(y)


def _text(s):
    if not isinstance(s,str) or not s.strip():
        raise ValueError('A scientific explanation or name is missing')
    return s.strip()


class Sketch:
    """A small authoring surface returning ordinary board/notes dictionaries."""
    def __init__(self,height):
        self.height=coordinate(height)
        if not 0<height<=5000:raise ValueError('Choose a positive board height up to 5000')
        self.marks=[]
        self.notes=[]

    def note(self,detail):
        detail=_text(detail)
        if detail not in self.notes:self.notes.append(detail)

    def add(self,*marks):
        self.marks.extend(deepcopy(marks))

    def name(self,point,word,*,align='center',size=19,bold=False,explanation=None):
        """One editable name, directly aligned on the requested x coordinate."""
        x,y=_xy(point)
        word=_text(word)
        if len(word.splitlines())!=1 or align not in ('left','center','right'):
            raise ValueError('Use a single local name with a supported alignment')
        w=measure(word,coordinate(size),bold)+6
        x-=dict(left=0,center=w/2,right=w)[align]
        if x<0 or x+w>1000 or y<0 or y+1.22*size>self.height:
            raise ValueError('Reposition the local name or shorten it without shrinking type')
        self.add(['label',x,y,w,word,size,align,bold])
        if explanation:self.note(word+' — '+_text(explanation))

    def register(self,name,at,landmark,marks,*,ports=None,detail=None):
        """Place a named point on a chosen page coordinate, preserving port offsets."""
        x,y=_xy(at)
        u,v=_xy(landmark)
        if not marks:raise ValueError('Draw the scientific object')
        local={k:list(_xy(p)) for k,p in (ports or {}).items()}
        self.add(['part',_text(name),x-u,y-v,local,marks])
        if detail:self.note(detail)

    def compare(self,common,instances,*,landmark,detail=None):
        """Register a common view to the same local datum in each instance.

        instances are (name, page datum, changes, local ports). Changes and
        ports can differ. Only true invariants should be passed as common.
        """
        for name,at,delta,ports in instances:
            self.register(name,at,landmark,[*common,*delta],ports=ports)
        if detail:self.note(detail)

    def connect(self,start,finish,*,via=(),transfer=True):
        """Use an undirected leader for a depiction and a black arrow for transfer."""
        if not isinstance(transfer,bool):raise ValueError('State whether a signal is transferred')
        self.add(['join',start,finish,[list(_xy(p)) for p in via],'arrow' if transfer else 'line'])

    def evidence(self,name,owner,key,*,at,width,source,edge,label,detail,relation):
        """Attach one registered picture at a named site, without a gallery.

        Read the registered crop to locate the actual visible border.
        at is the top-left position. edge names the visible border facing the
        owner. Labels default to the opposite edge for a bottom contact.
        """
        x,y=_xy(at)
        from PIL import Image
        w=coordinate(width)
        with Image.open(source) as im:h=w*im.height/im.width
        if min(w,h)<=0 or edge not in ('left','right','top','bottom'):
            raise ValueError('Use a visible picture with one named edge')
        if relation not in ('consumed','produced','depiction'):
            raise ValueError('Name the actual picture role')
        tip={'left':(0,h/2),'right':(w,h/2),'top':(w/2,0),'bottom':(w/2,h)}[edge]
        self.register(name,(x,y),(0,0),[['image',_text(key),0,0,w,h]],ports={'edge':tip},detail=_text(detail))
        self.name((x+w/2,y-28 if edge=='bottom' else y+h+4),label,size=18)
        end=name+'.edge'
        if relation=='consumed':self.connect(end,owner)
        else:self.connect(owner,end,transfer=relation=='produced')

    def board(self):
        resolve(self.marks)
        return ['board',self.height,deepcopy(self.marks)]

    def spec(self,*,mechanism,sources,**extra):
        if not isinstance(sources,list) or not sources:raise ValueError('Give the evidence record')
        return dict(scene=self.board(),mechanism=_text(mechanism),
                    sources=[_text(s) for s in sources],details=list(self.notes),**extra)


def studies(left,right,*,mechanism,sources,**extra):
    """Keep distinct speaker notes and full editable geometry in both trials."""
    if not isinstance(sources,list) or not sources:raise ValueError('Give the evidence record')
    return dict(options=[left.board(),right.board()],mechanism=_text(mechanism),
                sources=[_text(s) for s in sources],study_details=[list(left.notes),list(right.notes)],**extra)
