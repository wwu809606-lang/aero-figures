"""Compare real local design alternatives at placement size. No generation or automatic ranking."""
import argparse
import hashlib
import json
import math
from pathlib import Path
import fitz
from content_design import explanatory, norm
from visual_review import evidence, read, sha

ROUTES = {
    'real': {'direct','derived'}, 'illustration': {'schematic'},
    'exact': {'formal'}, 'connection': {'relation'}
}
OPTIONS = 'views.json'
SHEET = 'view-options.pdf'

def need(ok, why):
    if not ok:
        raise ValueError('View alternatives: ' + why)

def fields(names):
    return dict.fromkeys(names.split(), '')

def targets(plan):
    content = plan.get('content', {})
    views = {s['key']:s for s in plan.get('subfigures',[]) if s.get('use')}
    keys = set(content.get('focus', {}))
    keys.update(s['key'] for s in views.values() if s.get('role')=='support')
    rows = [*content.get('contributions',[]), *content.get('structure',{}).values(),
            content.get('subject_view', {}), content.get('example',{})]
    keys.update(r['view'] for r in rows if r.get('view'))
    keys.update(r['owner'] for r in content.get('text_replacements',{}).values())
    need(keys and keys <= views.keys(),'identify decisive views in a provisional plan, including internal operations')
    return views, keys

def omission(plan):
    data=plan.get('content',{})
    reasons=[]
    if not plan['figure_form'].get('supporting_views'):
        reasons.append('no supporting views')
    if data.get('subject_view',{}).get('decision') in ('abstract','text'):
        reasons.append('subject without picture')
    if data.get('interface_scope') or (data.get('contributions') and not any(x.get('decision')=='internal' for x in data['contributions'])):
        reasons.append('interface only')
    if data.get('example',{}).get('decision')=='omit':
        reasons.append('example omitted')
    if any(x.get('decision')=='omit' for x in data.get('contributions',[])):
        reasons.append('omitted contribution')
    return reasons

def trial_keys(plan,views,keys):
    content=plan.get('content',{})
    routine=content.get('routine_views',{})
    if not routine:
        return keys
    from structure_evidence import applies
    need(applies(plan) and isinstance(routine,dict),'routine_views is for architecture only')
    protected=set(content.get('focus',{}))
    for row in [*content.get('structure',{}).values(),content.get('subject_view',{}),content.get('example',{})]:
        protected.add(row.get('view'))
    for k in routine:
        need(k in keys and k not in protected and views[k].get('role')=='main'
             and not views[k].get('inset_id') and
             plan['figure_form']['panel_choices'][k].get('depiction',{}).get('basis') in ('formal','relation'),
             'cannot waive a decisive, supporting or picture trial: '+k)
        evidence(routine[k],'fixed_by failure')
    need(keys-set(routine),'retain the decisive comparison')
    return keys-set(routine)

def template(p):
    views,keys=targets(p)
    keys=trial_keys(p,views,keys)
    def option():
        return dict(fields('route treatment cue source preview'), inset=None)
    return dict(groups={k:dict(question=views[k].get('question',''),risk='',media_choice='',
        candidates={'A':option(),'B':option()}) for k in sorted(keys)},
        challenge=omission(p),inset_request='optional')

def inset_summary(plan, data, reviewed=True):
    """Use declared image identities, never the number of panels or proof crops."""
    request=data.get('inset_request','optional')
    need(request in ('optional','compare','include','both'),'identify the actual inset request')
    routes={'simulation':'real','schematic':'illustration'}
    images={}
    paired=[]
    winners={}
    for key,g in data['groups'].items():
        local=set()
        review=data.get('reviews',{}).get(key,{})
        for label,item in g['candidates'].items():
            image=item.get('inset')
            if image is None:
                continue
            evidence(image,'id kind subject feature')
            evidence(item,'source preview cue')
            kind=image['kind']
            worked=kind=='schematic' and item['route']=='exact'
            if worked:
                evidence(image,'initial action consequence rival')
                need(len({norm(image[k]) for k in ('initial','action','consequence','rival')})==4,
                     'a worked graphic needs distinct input, action, outcome and rival')
                if reviewed and review.get('winner')==label:
                    d=plan['figure_form']['panel_choices'][key]['depiction']
                    need(d.get('basis')=='formal' and d.get('worked_example')==image['id'].strip(),
                         'bind the exact worked example to its formal view')
            need(worked or (routes.get(kind)==item['route'] and kind in routes),
                 'only simulation imagery or a schematic qualifies as a framework inset')
            name=image['id'].strip()
            need(images.setdefault(name,kind)==kind,'inconsistent inset identity')
            local.add(name)
            if reviewed and review.get('winner')==label and review.get('approved') is True:
                winners[key]=name
        if len(local)>=2:
            paired.append(key)
    if reviewed:
        active={v['key']:v['inset_id'].strip() for v in plan.get('subfigures',[])
                if v.get('use') and v.get('inset_id')}
        need(active==winners,'bind each chosen picture to its enabled inset_id and remove unmatched declarations')
        if request in ('compare','both'):
            need(paired,'incomplete inset comparison: need distinct pictures for the same question')
        if request in ('include','both'):
            need(winners,'requested inset missing: no picture selected')
    return dict(candidates={k:sorted(n for n,t in images.items() if t==k) for k in routes},
                comparisons=sorted(paired),planned=winners)

def pairs(options):
    """Always include a direct picture comparison even when A is a layout."""
    labels=sorted(options)
    for other in labels[1:]:
        yield labels[0],other
    if not options[labels[0]].get('inset'):
        images={}
        for label in labels:
            image=options[label].get('inset')
            if image:
                images.setdefault(image['id'].strip(),label)
        names=list(images.values())
        for other in names[1:]:
            yield names[0],other

def safe(root, name):
    rel=Path(name)
    path=root/rel
    need(not rel.is_absolute() and '..' not in rel.parts and path.resolve()==path
         and path.is_file() and path.stat().st_size,'missing or indirect preview '+str(name))
    return path

def render(path, width, crop):
    need(path.suffix.lower() in {'.pdf','.png','.jpg','.jpeg'},'use PDF or raster previews')
    need(isinstance(crop,list) and len(crop)==4 and all(isinstance(x,(int,float)) and math.isfinite(x) for x in crop)
         and 0<=crop[0]<crop[2]<=1 and 0<=crop[1]<crop[3]<=1,'invalid preview crop')
    with fitz.open(path) as doc:
        need(len(doc)==1,'use a single page or image')
        page=doc[0]
        r=fitz.Rect(crop)*fitz.Rect(0,0,1,1).torect(page.rect)
        h=width*r.height/r.width
        need(0<h<14400,'unusable preview aspect')
        scale=min(2500/max(r.width,r.height),max(3*width,320)/r.width)
        pix=page.get_pixmap(matrix=fitz.Matrix(scale,scale),clip=r,colorspace=fitz.csRGB,alpha=False)
        need(not pix.is_unicolor,'uniform preview '+path.name)
        return pix,h

def check_group(key,g,views,job,plan,doc=None):
    evidence(g,'question risk')
    v=views[key]
    width=float(plan['width_mm'])*(v['crop'][2]-v['crop'][0])*72/25.4
    need(math.isfinite(width) and 0<width<14400,'invalid placement width')
    options=g.get('candidates')
    need(isinstance(options,dict) and len(options)>=2,'compare at least two designs for '+key)
    signatures=set()
    preview_hashes={}
    seen=set()
    previews=[]
    for name,item in sorted(options.items()):
        need(name.isascii() and name.isalpha() and len(name)<=3,'use short neutral letter IDs')
        evidence(item,'route treatment cue source preview')
        need(item['route'] in ROUTES,'use real, illustration, exact or connection')
        sig=norm(item['treatment'])
        need(sig not in signatures and norm(item['cue']) not in seen,'vary the graphical treatment and visible cue')
        signatures.add(sig)
        seen.add(norm(item['cue']))
        rel=item['preview']
        need(rel.startswith(('concept/','inputs/')) and rel!='concept/'+SHEET,'stage preview under concept/ or inputs/')
        path=safe(job,rel)
        preview_hashes[rel]=sha(path)
        if doc is not None:
            pix,h=render(path,width,item.get('crop',[0,0,1,1]))
            need(all(pix.digest!=old.digest for _,old,_ in previews),'duplicate rendered alternatives for '+key)
            previews.append((name,pix,h))
    if len({o['route'] for o in options.values()})==1:
        evidence(g,'media_choice')
    if doc is not None:
        # Matched physical widths. Compare in pairs, without rankings or the creator's preference.
        by_label={row[0]:row for row in previews}
        for left,right in pairs(options):
            pair=[by_label[left],by_label[right]]
            height=max(h for _,_,h in pair)
            page=doc.new_page(width=2*width+54,height=height+42)
            for i,(name,pix,h) in enumerate(pair):
                x=18+i*(width+18)
                page.insert_text((x,16),name,fontsize=9)
                page.insert_image(fitz.Rect(x,25,x+width,25+h),pixmap=pix,keep_proportion=False)
    return preview_hashes

def fingerprint(job,p,data,doc=None):
    views,keys=targets(p)
    keys=trial_keys(p,views,keys)
    groups=data.get('groups')
    need(isinstance(groups,dict) and keys<=groups.keys()<=views.keys(),'compare every key module and remove retired groups')
    need(data.get('challenge')==omission(p),'refresh the omission challenge from the plan')
    hashes={}
    scientific={}
    for key in groups:
        for rel in views[key].get('sources',[]):
            need(rel in p.get('inputs',[]) and rel.startswith('inputs/'),'bind the scientific source for '+key)
            if rel not in scientific:
                scientific[rel]=sha(safe(job,rel))
    inset_summary(p,data,reviewed=False)
    for key,g in sorted(groups.items()):
        hashes.update(check_group(key,g,views,job,p,doc))
    basis=dict(width=p['width_mm'],science=scientific,
               views={k:[views[k]['crop'],views[k].get('question'),views[k].get('sources')] for k in groups},
               parents=p['figure_form'].get('supporting_views',{}),
               challenge=data['challenge'],groups=groups,hashes=hashes)
    if p.get('content',{}).get('routine_views'):
        basis['routine']=p['content']['routine_views']
    if 'inset_request' in data:
        basis['inset_request']=data['inset_request']
    return hashlib.sha256(json.dumps(basis,sort_keys=True).encode()).hexdigest(),hashes

def build(job,p,data):
    root=job/'concept'
    path=safe(root,OPTIONS)
    dest=root/SHEET
    need(not dest.is_symlink() and not root.is_symlink(),'use a regular concept directory')
    with fitz.open() as doc:
        signature,_=fingerprint(job,p,data,doc)
        sheet=doc.tobytes(deflate=True,garbage=3,no_new_id=True)
    checksum=hashlib.sha256(sheet).hexdigest()
    if data.get('signature')!=signature or data.get('sheet')!=checksum:
        data.update(signature=signature,sheet=checksum,reviewer='',reviews={
            k:dict(observations={n:fields('reading loss') for n in g['candidates']},
                   approved=None, **fields('winner runner_up reason removal')) for k,g in data['groups'].items()})
        data['omissions']={name:dict(justified=None,**fields('group rival retained evidence')) for name in data['challenge']}
        if dest.exists():
            archive=root/('previous-'+sha(path)+'.json')
            if not archive.exists():
                with archive.open('xb') as f:
                    f.write(path.read_bytes())
        dest.write_bytes(sheet)
        path.write_text(json.dumps(data,indent=2,ensure_ascii=False)+'\n')
    elif not dest.exists() or sha(dest)!=checksum:
        dest.write_bytes(sheet)
    print('Inspect',dest,'at 100%. Private page map:')
    for key,g in sorted(data['groups'].items()):
        for left,right in pairs(g['candidates']):
            print(key,left,right)

def validate(job,p,record):
    if not explanatory(p) or record.get('mode')=='local_edit':
        return {}
    root=job/'concept'
    need(not root.is_symlink(),'no linked concept folder')
    path=safe(root,OPTIONS)
    data=read(path)
    sig,hashes=fingerprint(job,p,data)
    need(sig==data.get('signature') and sha(safe(root,SHEET))==data.get('sheet'),
         'changed candidates, placement or comparison. Rebuild and review')
    evidence(data,'reviewer')
    need(norm(data['reviewer'])==norm(record['agents']['critic']),'use the assigned concept critic')
    groups=data['groups']
    need(set(data.get('reviews',{}))==set(groups),'inspect every group')
    for key,g in groups.items():
        result=data['reviews'][key]
        evidence(result,'winner runner_up reason removal')
        need(set(result.get('observations',{}))==set(g['candidates']),'inspect every alternative')
        pair=result['winner'],result['runner_up']
        candidates=g['candidates']
        need(len(set(pair))==2 and set(pair)<=set(candidates),'compare the winner to a real alternative')
        observations=result['observations']
        for row in observations.values():
            evidence(row,'reading loss')
        need(len({norm(row['reading']) for row in observations.values()})==len(observations),
             'give candidate-specific observations at print size')
        best=candidates[pair[0]]
        choice=p['figure_form']['panel_choices'][key]
        basis=choice.get('depiction',{}).get('basis')
        if not basis and choice.get('kind')=='criterion' and choice.get('supported_by'):
            basis='relation'
        need(basis in ROUTES[best['route']],'winning medium differs from the planned view '+key)
        need(norm(best['cue'])==norm(choice.get('mark','')),'carry the selected cue into panel_choices.mark for '+key)
        need(norm(result['reason'])!=norm(result['removal']),'test the loss from deletion separately')
        need(result.get('approved') is True,'critic must confirm the selected cue for '+key)
    need(set(data.get('omissions',{}))==set(data['challenge']),'test each omission')
    for row in data['omissions'].values():
        evidence(row,'group rival retained evidence')
        k=row['group']
        need(k in groups and row['rival'] in groups[k]['candidates']
             and row['rival']!=data['reviews'][k]['winner'],'challenge an actual rejected alternative')
        need(norm(row['retained'])!=norm(row['evidence']),'separate the surviving cue from the omission test')
        need(row.get('justified') is True,'critic must verify the omission')
    inset_summary(p,data)
    return {'concept/'+OPTIONS:sha(path),'concept/'+SHEET:data['sheet'],
            **{name:h for name,h in hashes.items() if name.startswith('concept/')}}

def main():
    ap=argparse.ArgumentParser(description=__doc__)
    ap.add_argument('action', choices=('init','build','check'))
    ap.add_argument('job',type=Path)
    args=ap.parse_args()
    job=args.job.resolve()
    p=read(job/'plan.json')
    root=job/'concept'
    need(not root.is_symlink(),'no linked concept folder')
    r=read(safe(root,'record.json'))
    need(explanatory(p) and r.get('mode')=='new','use for new explanatory work only')
    if args.action=='init':
        with (root/OPTIONS).open('x', encoding='utf8') as f:
            json.dump(template(p),f,indent=2,ensure_ascii=False)
        print('Complete',root/OPTIONS,'then run build. See references/view-options.md')
    elif args.action=='build':
        build(job,p,read(safe(root,OPTIONS)))
    else:
        validate(job,p,r)
        print('Local layouts checked. Declared picture trials and planned placements only.')
        print(json.dumps(inset_summary(p,read(root/OPTIONS)),ensure_ascii=False))
        print('Verify actual pictures on the delivered master. Undeclared legacy images require manual inspection.')

if __name__=='__main__':
    try:
        main()
    except (ValueError,KeyError,TypeError,OSError,RuntimeError) as e:
        raise SystemExit(str(e))
