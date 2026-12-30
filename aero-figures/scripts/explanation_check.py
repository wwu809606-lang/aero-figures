"""Enforce separate outlines and upright non-formula lettering on explanatory art."""
import re, hashlib
from pathlib import Path
import fitz

FAMILIES = {'roadmap','architecture','method','mechanism'}
def applies(plan):
    return (plan.get('family') in FAMILIES or plan.get('style',{}).get('primary') in FAMILIES
            or bool(FAMILIES.intersection(plan.get('review_families',[]))) or 'frame_titles' in plan)

def clean(s):
    return ' '.join(s.split())

def inspect(page,plan,fail):
    """Use live title anchors and closed vector outlines, never just projected ink."""
    boxes=[]
    for path in page.get_drawings():
        if 's' not in path['type'] or not path.get('width') or not path.get('stroke_opacity',1):
            continue
        if not path.get('color') or min(path['color'])>.85 or path.get('dashes','').split(']')[0].strip('[ '):
            continue
        # Very thick or nearly invisible paths cannot serve as a fine stage boundary.
        if path['width']>1.5 or path.get('stroke_opacity',1)<.95 or max(path['color'])>.70:
            continue
        items=path['items']
        rect=path['rect']
        if rect.is_empty or not page.rect.contains(rect):continue
        if len(items)==1 and items[0][0] in ('re','qu'):
            boxes.append(rect)
        elif path.get('closePath') and all(i[0] in ('l','c') for i in items) and len(items)>=3:
            # Closed rounded boxes are allowed. The reviewer must verify their shape.
            boxes.append(rect)
    markers=[]
    for line in page.get_text('text').splitlines():
        s=clean(line)
        if re.match(r'^\([a-zA-Z]\)(?: |$)',s) or (plan.get('family')=='roadmap' and re.match(r'^\d+[.)]? [A-Z][a-z]',s)):
            markers.append(s)
    titles=plan.get('frame_titles') or markers
    if not isinstance(titles,list) or not all(isinstance(s,str) and s.strip() for s in titles) or not titles:
        fail('frame-inventory','List each distinct title in plan.frame_titles. Include nested subsystems.')
        titles=[]
    if len(titles)<len(plan.get('roadmap',{}).get('stages',[])):
        fail('frame-inventory','Bind a separate frame title for each main stage')
    used={}
    assigned={}
    for title in titles:
        found=page.search_for(clean(title))
        if len(found)!=1:
            fail('frame-title','Use a unique single-line text anchor for '+title)
            continue
        hit=found[0]
        options=[r for r in boxes if r.contains(hit)]
        if not options:
            fail('missing-frame',title)
            continue
        r=min(options,key=lambda r:r.get_area())
        key=tuple(round(v,1) for v in r)
        if key in used:fail('shared-frame',title+' and '+used[key]+' lack independent frames')
        used[key]=title
        assigned[title]=(r,hit)
    # Numbered or lettered siblings cannot borrow the page or group frame.
    def family_of(title):
        for marker in markers:
            if clean(title).casefold() in marker.casefold():
                title=marker
                break
        if re.match(r'^\([A-Za-z]\)',title):return 'panel'
        if re.match(r'^\d+[.)]? [A-Z]',title) and plan.get('family')=='roadmap':return 'stage'
        return None
    for title,(frame,hit) in assigned.items():
        kind=family_of(title)
        if kind:
            for other,(sibling,anchor) in assigned.items():
                if (other!=title and kind==family_of(other) and frame!=sibling
                        and frame.contains(anchor)):
                    fail('shared-parent',title+' borrows the frame of '+other)
        for mark in plan.get('frame_contents',{}).get(title,[]):
            if not any(frame.contains(b) for b in page.search_for(mark)):
                fail('content-outside-frame',title+' / '+mark)
    for title in plan.get('frame_contents',{}):
        if title not in assigned:fail('frame-inventory','Unknown content owner '+title)
    # An outer border or a title strip alone does not enclose the body.
    # A separate question header can have its own closed frame. Mixed data
    # panels are checked using explicit frame_contents to avoid unrelated text.
    if plan.get('family') in FAMILIES and len(assigned)==len(titles) and assigned:
        for x0,y0,x1,y1,word,*_ in page.get_text('words'):
            middle=fitz.Point((x0+x1)/2,(y0+y1)/2)
            if any(frame.contains(middle) for frame,_ in assigned.values()):continue
            if any(b.contains(middle) and not any(b.contains(h) for _,h in assigned.values()) for b in boxes):
                continue
            fail('unframed-body',word)
    for s in markers:
        if not any(clean(t).lower() in s.lower() or s.lower() in clean(t).lower() for t in titles):
            fail('frame-inventory','Missing numbered or lettered component '+s)
    formulas=[]
    for item in plan.get('formula_regions',[]):
        x,y,u,v=item['crop']
        if not (0<=x<u<=1 and 0<=y<v<=1 and item.get('expression','').strip()):
            fail('formula-region',str(item))
            continue
        formulas.append(fitz.Rect(x*page.rect.width,y*page.rect.height,u*page.rect.width,v*page.rect.height))
    seen=[]
    for span in page.get_texttrace():
        if not (span['flags'] & 2 or re.search('ital|oblique|slant',span['font'],re.I)):continue
        text=''.join(chr(c[0]) for c in span['chars']).strip()
        if not text:continue
        seen.append(text)
        if re.match(r'^\([A-Za-z]\)',text) or not any(r.contains(fitz.Rect(span['bbox'])) for r in formulas):
            fail('nonformula-italic',text)
    return dict(framed=list(used.values()),italic_spans=seen,formula_regions=plan.get('formula_regions',[]),
                check_sha256=hashlib.sha256(Path(__file__).read_bytes()).hexdigest())
