"""Find possible same-task reference figures from the optional local research atlas."""
import argparse,csv,json,re,sys
from pathlib import Path

_LOCAL_LIBRARY = Path.home() / '.local/share/aero-figures/library'
if not _LOCAL_LIBRARY.is_dir():
    _LOCAL_LIBRARY = Path.home() / 'Desktop/fig-skill'
from figure_form import load
def normal(text):
    return re.sub(r'[^\w]+',' ',text.lower()).strip()
def find(args):
    omit=[normal(t) for t in args.exclude]
    if args.blind and not omit:
        raise ValueError('Exclude the held-out DOI, title and versions before blind retrieval.')
    ranked=[]
    with args.index.open(encoding='utf-8-sig') as stream:
        for row in csv.DictReader(stream):
            if row['family']!=args.family:continue
            ident=normal(' '.join(row[k] for k in ('DOI','题名','来源','原图网址')))
            if any(t in ident for t in omit):continue
            if args.journal and not any(normal(j)==normal(row['期刊']) for j in args.journal):continue
            text=normal(row['题名']+' '+row['图注'])
            hits=sum(normal(t) in text for t in args.term)
            if args.term and not hits:continue
            score=hits*50+int(row['例图'])*4+bool(re.search('airfoil|aerofoil|wing|wind tunnel|turbulen|aircraft|aerodynamic|vorticity|fluid',text))*3
            ranked.append((score,row))
    seen=set()
    for _,r in sorted(ranked,key=lambda x:-x[0]):
        if r['DOI'] in seen:continue
        seen.add(r['DOI'])
        result=dict(paper=r['题名'],doi=r['DOI'],figure=r['图号'],journal=r['期刊'],year=r['年'],source=r['来源'],version=r['版本'],local=str(args.index.parent/r['本地文件']))
        if not args.blind:result['caption']=r['图注']
        yield result
        if len(seen)>=args.limit:break
if __name__=='__main__':
    p=argparse.ArgumentParser(description=__doc__)
    p.add_argument('family',choices=load())
    p.add_argument('--index',type=Path,default=_LOCAL_LIBRARY / '九类论文图谱/图号与来源.csv')
    for opt in ['term','journal','exclude']:p.add_argument('--'+opt,action='append',default=[])
    p.add_argument('--blind',action='store_true')
    p.add_argument('--limit',type=int,default=5)
    args=p.parse_args()
    if args.limit<1:p.error('Choose at least one article.')
    try:print(json.dumps(list(find(args)),indent=2,ensure_ascii=False))
    except (OSError,ValueError) as e:p.error(str(e))
