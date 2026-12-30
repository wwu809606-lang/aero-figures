"""Find candidate local reference figures by topic. Inspect originals, not just matches."""
import argparse, csv, re, json
from pathlib import Path

_LOCAL_LIBRARY = Path.home() / '.local/share/aero-figures/library'
if not _LOCAL_LIBRARY.is_dir():
    _LOCAL_LIBRARY = Path.home() / 'Desktop/fig-skill'
p=argparse.ArgumentParser(description=__doc__)
p.add_argument('terms',nargs='+')
roots=[Path(__file__).resolve().parents[2],_LOCAL_LIBRARY,Path.home()/'Desktop/科研绘图skill制作']
candidates=[folder/'期刊配图参考库' for folder in roots]
p.add_argument('--library',type=Path,default=next((d for d in candidates if (d/'来源与配色索引.csv').is_file()),candidates[-1]))
p.add_argument('--exclude-doi',action='append',default=[],help='Omit the held-out DOI, repeat as needed')
p.add_argument('--limit',type=int,default=8)
a=p.parse_args()
catalog=a.library/'来源与配色索引.csv'
if not catalog.exists():p.error('Local library absent. Locate a real paper and inspect the relevant graphic.')
rows=list(csv.DictReader(catalog.open(encoding='utf-8-sig')))
def clean(s):return re.sub(r'\s+',' ',s.casefold())
terms_path=a.library.parent/'科研绘图Skill与实测/study/caption-terms.json'
terms=json.loads(terms_path.read_text()) if terms_path.exists() else {}
ranked=[]
for row in rows:
    if any(clean(k).split('doi.org/')[-1] in clean(row['DOI']) for k in a.exclude_doi):continue
    desc=clean(' '.join([row['期刊'],row['论文'],row['分类'],row['细分'],terms.get(row['编号'],'')]))
    n=sum(clean(q) in desc for q in a.terms)
    if n:ranked.append((n,row))
for n,row in sorted(ranked,key=lambda v:-v[0])[:a.limit]:
    print(n,'/',len(a.terms),' '.join(row.get(c,'') for c in ('编号','期刊','图号','论文','DOI') if row.get(c)).strip()[:350])
    print(a.library/row['文件'])
if not ranked:print('No match. Try a caption term or consult another source.')
