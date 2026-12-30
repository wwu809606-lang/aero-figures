"""Place the master beside every staged source, with original aspect ratios and text."""
from pathlib import Path
import re
import fitz


def wrap(text, width, size):
    # Split long unbroken URLs as well as words. Preserve Unicode via a fallback font.
    text = text.translate(str.maketrans('–—−’‘“”','---'+chr(39)*2+chr(34)*2))
    line = ''
    for token in re.findall(r'\S+\s*',text.strip()):
        if line and measure(line+token,size)>width:
            yield line.rstrip()
            line=''
        for char in token:
            if measure(line+char,size)>width:
                yield line
                line=''
            line+=char
    if line.strip():
        yield line.rstrip()


def roman(text):
    return all(ord(c)<256 for c in text)


def measure(text,size):
    if roman(text):
        return fitz.get_text_length(text, fontname='helv',fontsize=size)
    return len(text)*size


def build(job,p,pdf):
    job=Path(job)
    out=job/'proof'/'comparison.pdf'
    width=float(p['width_mm'])*72/25.4
    pad=18
    muted=(.23,.31,.38)
    rows=[]
    with fitz.open(pdf) as master, fitz.open() as doc:
        for idx,ref in enumerate(p['references'],1):
            with fitz.open(job/ref['file']) as source:
                n=int(ref.get('page',1))-1
                if not 0<=n<len(source):
                    raise ValueError('Invalid source page: '+ref['file'])
                heights=[width*d.rect.height/d.rect.width for d in (master[0],source[n])]
                left='Candidate   /   '+p['id']+'   /   '+str(p['width_mm'])+' mm'
                right=ref.get('short_cite') or 'Original   /   '+ref['file']
                titles=[list(wrap(t,width,13)) for t in (left,right)]
                notes=[list(wrap(t,width,9.5)) for t in (ref['difference'],ref['cite'])]
                y0=24+max(map(len,titles))*17
                y1=y0+max(heights)+15
                page=doc.new_page(width=2*width+3*pad,height=y1+13*max(map(len,notes))+12)
                rows.append([1,right,idx])
                for i,(d,j) in enumerate(((master,0),(source,n))):
                    x=pad+(width+pad)*i
                    for lines,top,size,leading in [(titles[i],23,13,17),(notes[i],y1,9.5,13)]:
                        for k,t in enumerate(lines):
                            font=('hebo' if size==13 else 'helv') if roman(t) else 'china-s'
                            page.insert_text((x,top+k*leading),t,fontname=font,fontsize=size,color=muted)
                    page.draw_line((x,y0-6),(x+width,y0-6),width=.55,color=muted)
                    page.show_pdf_page(fitz.Rect(x,y0,x+width,y0+heights[i]),d,j)
                for url in re.findall(r'https?://[^\s]+',ref['cite']):
                    pos=page.search_for(url.rstrip('.,)'))
                    for box in pos:
                        page.insert_link({'kind':fitz.LINK_URI,'from':box,'uri':url.rstrip('.,)')})
        if not rows:
            raise ValueError('A staged reference is required for visual comparison')
        doc.set_toc(rows)
        doc.save(out,deflate=True,garbage=4,no_new_id=True)
    return out
