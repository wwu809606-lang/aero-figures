"""Check the scientific roles of subfigures. Coordinates are PDF fractions, top left origin."""
import re, math
from pathlib import Path
import fitz
def selected(p):
    return [s for s in p['subfigures'] if s['use']]
def validate(p,require,need):
    lettering=p['lettering']
    require(lettering,'mode audience rationale')
    need(lettering['mode'] in ('plain','quantitative'),'Set the notation scope')
    panels=p['subfigures']
    need(isinstance(panels,list) and panels,'Inventory the available scientific objects')
    kinds=set()
    keys=set()
    relations={r['key'] for r in p['relations']}
    for s in panels:
        require(s,'kind key reason')
        key=s['key']
        need(re.fullmatch('[a-z][a-z0-9_-]*',key) and key not in keys,'Use distinct safe subfigure keys')
        keys.add(key)
        kind=s['kind']
        kinds.add(kind)
        need(type(s['use']) is bool,'Choose show or omit')
        if 'inset_id' in s:
            require(s,'inset_id')
            need(s['use'],'Remove inset_id from an omitted view')
            basis=p['figure_form']['panel_choices'][key]['depiction']['basis']
            if basis=='formal':
                d=p['figure_form']['panel_choices'][key]['depiction']
                need(kind in ('operator','mapping','algorithm') and d.get('worked_example')==s['inset_id'],
                     'A formal inset needs a plotted worked example at this operation')
                require(d,'rule probe')
            else:
                need(basis in ('direct','derived','schematic'),'Ordinary notation and links are not inset pictures')
        if not s['use']:continue
        require(s,'question encoding test role')
        for k,domain in [('sources',p['inputs']),('relations',relations)]:
            need(isinstance(s[k],list) and s[k] and set(s[k])<=set(domain),'Unbound '+k+' for '+key)
        x,y,u,v=s['crop']
        need(all(math.isfinite(t) for t in (x,y,u,v)) and 0<=x<u<=1 and 0<=y<v<=1,'Invalid panel crop')
        if kind=='algorithm':require(s,'operation')
        if kind in ('field','response_surface'):require(s,'quantity condition mapping provenance')
        if kind=='comparison':
            require(s,'baseline candidate control metric limit')
            need(s['baseline'].strip().lower()!=s['candidate'].strip().lower(),'Comparison repeats its baseline')
            for side in ('baseline_source','candidate_source'):
                need(s.get(side) in s['sources'],'Bind both sides of the comparison to sources')
    need({'algorithm','field','comparison'}<=kinds,'Consider algorithm, field and comparison before drawing')
    need(selected(p),'Choose at least one real scientific view, including other kinds as appropriate')
def panel_proof(page,p,out):
    """Compare placed views without normalizing small crops to a common width."""
    px=fitz.Matrix(3,3)
    with fitz.open() as sheets, fitz.open() as muted:
        muted.insert_pdf(page.parent,from_page=page.number,to_page=page.number)
        grey=muted[0]
        for block in grey.get_text("dict",flags=0)["blocks"]:
            for line in block.get("lines",[]):
                for span in line["spans"]:
                    if span["text"].strip():
                        grey.add_redact_annot(span["bbox"],fill=False,cross_out=False)
        if grey.first_annot:grey.apply_redactions(images=0,graphics=0,text=0)
        for view in selected(p):
            x,y,u,v=view["crop"]
            w,h=page.rect.width,page.rect.height
            r=fitz.Rect(x*w,y*h,u*w,v*h)
            sheet=sheets.new_page(width=max(240,r.width+20),height=2*r.height+58)
            for i,(label,src,space) in enumerate([("Colour",page,fitz.csRGB),("Grey without live text",grey,fitz.csGRAY)]):
                top=22+i*(r.height+26)
                sheet.insert_text((10,top-7),view["key"]+"  /  "+label+"  /  actual size",fontsize=9)
                pix=src.get_pixmap(matrix=px,clip=r,colorspace=space)
                sheet.insert_image(fitz.Rect(10,top,10+r.width,top+r.height),pixmap=pix,keep_proportion=False)
        sheets.save(out/"panel-proof.pdf",deflate=True,garbage=3,no_new_id=True)

def proof(page,p,out):
    panel_proof(page,p,out)
    for s in selected(p):
        w,h=page.rect.width,page.rect.height
        x,y,u,v=s['crop']
        r=fitz.Rect(x*w,y*h,u*w,v*h)
        pix=page.get_pixmap(matrix=fitz.Matrix(900/r.width,900/r.width),clip=r)
        if pix.is_unicolor:raise ValueError('Empty evidence crop '+s['key'])
        pix.save(out/('view-'+s['key']+'.png'))
def referee(p,r,need,require):
    need(r['gates'].get('lettering') is True,'Inspect domain language and visual formulas')
    require(r,'lettering_check')
    need(r['gates'].get('subfigures') is True,'Missing subfigure review')
    rows=r['subfigures']
    need(set(rows)=={s['key'] for s in selected(p)},'Review each selected view')
    require(r,'selection_check')
    pictures={v['key']:v['inset_id'] for v in selected(p) if v.get('inset_id')}
    for key,row in rows.items():
        if key in pictures:
            require(row,'inset_check')
            if p.get('figure_form',{}).get('panel_choices',{}).get(key,{}).get('depiction',{}).get('basis')=='formal':
                require(row,'example_check')
                need(row['example_check'].strip()!=row['inset_check'].strip(),'Check example arithmetic and marks independently')
            need(row.get('inset_id')==pictures[key],'Verify the actual picture and placement in '+key)
        else:
            need(not row.get('inset_id'),'Undeclared inset in '+key)
        require(row,'source_check visual_check')
        need(row['faithful'] is True,'Failed scientific view '+key)

def lettering(page,caption,p,need,require):
    policy=p['lettering']
    labels=page.get_text()
    vocabulary=sorted(set(re.findall(r'\b(?:baselines?|foundations?)\b', (labels+' '+caption).lower())))
    if vocabulary:require(policy,'term_reason')
    flags=sorted(set(c for c in labels if c.isdigit() or c in '=≈∝∑∫∂÷×≡≤≥^/'))
    need(policy['mode']!='plain' or not flags,'Move numbers and formulas out of the explanatory diagram: '+str(flags))
    return dict(mode=policy['mode'],terms=vocabulary,possible_math=flags,
                manual='Check visual fractions, jargon, symbol meanings and placement in the slide too.')
