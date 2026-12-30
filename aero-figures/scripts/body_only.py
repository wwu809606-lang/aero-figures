"""Extract a conservative text-only reading from a trusted local JATS document."""
import re,sys,hashlib
from pathlib import Path
from xml.etree import ElementTree as ET
EXCLUDE={'fig','fig-group','caption','graphic','inline-graphic','media','alt-text','long-desc','table','table-wrap','table-wrap-group','boxed-text','supplementary-material','disp-formula','inline-formula','ref-list','fn-group','floats-group','object-id','label'}
SUSPECT=re.compile(r'\b(?:fig(?:ure)?s?\.?\s*(?:[sS]?\d+|[IVX]+\b)|panels?|inset|extended data|see table|blue line|red line|dashed line|solid line|colored|coloured|shown in)\b',re.I)
def tag(n):return n.tag.rsplit('}',1)[-1]
def keep(n):return tag(n) not in EXCLUDE and not (tag(n)=='xref' and n.get('ref-type') in ('fig','table','supplementary-material'))
def prose(n):
    return ((n.text or '')+''.join(prose(c)+(c.tail or '') for c in n)) if keep(n) else ''
def extract(raw):
    doc=ET.fromstring(raw)
    body=next((n for n in doc.iter() if tag(n)=='body'),None)
    if body is None:raise ValueError('No JATS body')
    lines=[]
    def visit(n):
        if not keep(n):return
        if tag(n) in ('p','title'):
            if any(tag(c) in ('xref','inline-graphic','graphic','fig') and not keep(c) for c in n.iter()):return
            v=' '.join(prose(n).split())
            if v and not SUSPECT.search(v):lines.append(v)
        elif tag(n) in ('body','sec','abstract','list','list-item','disp-quote','statement'):
            for c in n:visit(c)
    visit(body)
    if not lines:raise ValueError('No safe paragraphs found. Prepare a reviewed text extract.')
    return 'JATS SHA256 '+hashlib.sha256(raw).hexdigest()+'\n\n'+'\n\n'.join(lines)+'\n'
if __name__=='__main__':
    if len(sys.argv)!=3:raise SystemExit('body_only.py article.xml new-file.txt')
    result=extract(Path(sys.argv[1]).read_bytes())
    with Path(sys.argv[2]).open('x',encoding='utf8') as f:f.write(result)
    print('Check for missed visual references and equation omissions before use.')
