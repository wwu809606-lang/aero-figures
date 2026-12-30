"""Inspect source colours and the open and nested A2 compositions in live PDFs."""
from collections import Counter
import argparse, json, re
import fitz
import numpy as np

def rgb(values):
    return '#%02X%02X%02X'%tuple(round(x*255) for x in values)

def palette(page):
    imgs=page.get_images(full=True)
    if len(imgs)==1 and imgs[0][5]=='DeviceRGB' and not imgs[0][1] and not page.get_drawings() and not page.get_text().strip():
        pix=fitz.Pixmap(page.parent,imgs[0][0])
        method='embedded RGB, full image'
    else:
        pix=page.get_pixmap(matrix=fitz.Matrix(2,2),colorspace=fitz.csRGB)
        method='rendered RGB at 144 dpi, approximate'
    a=np.frombuffer(pix.samples,dtype=np.uint8).reshape(-1,pix.n)[:,:3].astype(np.int32)
    counts=np.bincount(a @ np.array([65536,256,1],dtype=np.int32))
    idx=counts.nonzero()[0]
    fills=Counter(rgb(s['fill']) for s in page.get_drawings() if s.get('fill') and len(s['fill'])==3)
    return dict(method=method,width=pix.width,height=pix.height,
                pixels={'#%06X'%i:int(counts[i]) for i in sorted(idx,key=lambda i:-counts[i])[:48]},
                vector_fills=dict(fills.most_common(48)))

def validate(h,require,need,files=None):
    require(h,'mode sampling transfer data_key')
    need(h['mode'] in ('open','paired','adapted'),'Choose open, paired or adapted hierarchy')
    if h['mode']=='open':
        require(h,'numeric_policy')
        need(h['numeric_policy'] in ('symbolic','digits_free','essential'),'Choose numeric scope')
        f=h['field']
        require(f,'role')
        if f['role']=='none':require(f,'reason')
        else:
            need(f['role'] in ('reference','input','output','reconstruction','mixed'),'Identify field role')
            require(f,'file sha256 variable provenance display path')
            need(f['file'].startswith('inputs/') and files and files.get(f['file'])==f['sha256'],
                 'Field evidence missing or changed')
    if h['mode']!='paired':require(h,'reason noncolour_cue')
    groups=h['groups']
    need(isinstance(groups,list) and groups,'Describe subsystem ownership')
    keys=set()
    for g in groups:
        require(g,'name role')
        need(g['name'] not in keys,'Duplicate subsystem')
        keys.add(g['name'])
        titles=g['children']
        need(isinstance(titles,list) and titles and all(isinstance(t,str) and t.strip() for t in titles)
             and len(set(titles))==len(titles),'Name distinct children in each region')
        if h['mode']=='paired':
            require(g,'parent band')
            need(all(re.fullmatch('#[0-9a-fA-F]{6}',g[k]) for k in ('parent','band'))
                 and g['parent'].upper()!=g['band'].upper(),'Define separate parent and title colours')

def nesting(page,h):
    if h['mode']=='open':
        if h['numeric_policy']=='digits_free' and any(c.isdigit() for c in page.get_text()):
            raise ValueError('Digits present in numeral-free architecture')
        words=[fitz.Rect(w[:4]) for w in page.get_text('words') if len(w[4])>=3]
        strips=[]
        for d in page.get_drawings():
            r=d['rect']
            c=d.get('fill')
            if not c or len(c)!=3 or max(c)-min(c)<.2:continue
            if r.width<.12*page.rect.width or r.width<3*r.height:continue
            if any(r.contains((w.tl+w.br)*.5) for w in words):strips.append(tuple(r))
        if len(strips)>=3:raise ValueError('Repeated coloured headers conflict with open composition')
        return dict(mode='open',possible_bands_pt=strips,manual_review=h['noncolour_cue'],
                    field=h['field']['role'],numeric_policy=h['numeric_policy'])
    if h['mode']!='paired':return {'manual_review':h['noncolour_cue']}
    fills=[(rgb(d['fill']),d['rect']) for d in page.get_drawings() if d.get('fill') and len(d['fill'])==3]
    result={}
    used=set()
    for g in h['groups']:
        for color,outer in fills:
            if color!=g['parent'].upper() or tuple(outer) in used:continue
            boxes={}
            for title in g['children']:
                labels=page.search_for(title)
                matches=[b for c,b in fills if c==g['band'].upper() and outer.contains(b)
                         and tuple(b) not in boxes.values() and any(b.contains((r.tl+r.br)*.5) for r in labels)]
                if matches:boxes[title]=tuple(matches[0])
            if len(boxes)==len(g['children']):
                result[g['name']]=dict(parent_pt=tuple(outer),bands_pt=boxes)
                used.add(tuple(outer))
                break
        else:raise ValueError('Missing parent or distinct nested title fills for '+g['name']+'. Check the rendered hierarchy.')
    return result

def referee(job,p,v,row,read,digest,require,need):
    path=job/'proof/first-read.json'
    first=read(path)
    require(first,'reviewer thumbnail ownership trace ambiguity')
    need(first['reviewer']==v['reviewer'] and first['packet_sha256']==v['packet_sha256']
         and row['first_read_sha256']==digest(path),'Unbound hierarchy reading')
    for gate in ('hierarchy','title_logic','data_separation','monochrome'):
        need(row['gates'].get(gate) is True,'Failed A2 gate '+gate)
    evidence=row['hierarchy']
    require(evidence,'comparison grayscale data_trace')
    if p['hierarchy']['mode']=='open':
        for key in ('object_focus','field_role','numeric_scope'):
            need(row['gates'].get(key) is True,'Failed open gate '+key)
        require(evidence,'focus field_check numbers')
    if p['hierarchy'].get('previous'):require(evidence,'previous')
    need(set(evidence['groups'])=={g['name'] for g in p['hierarchy']['groups']},'Review every subsystem')
    for g in p['hierarchy']['groups']:
        obs=evidence['groups'][g['name']]
        require(obs,'location cue')
        need(sorted(obs['children'])==sorted(g['children']),'Review child membership in '+g['name'])

if __name__=='__main__':
    parser=argparse.ArgumentParser(description=__doc__)
    parser.add_argument('pdf')
    parser.add_argument('--page',type=int,default=1)
    args=parser.parse_args()
    with fitz.open(args.pdf) as doc:print(json.dumps(palette(doc[args.page-1]),indent=2))
