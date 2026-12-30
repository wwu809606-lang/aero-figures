"""Measure figure-library files independently. Run python3 analyze.py [library-directory]."""
from pathlib import Path
import csv, json, sys, concurrent.futures, collections, hashlib
import fitz, numpy as np
here = Path(__file__).resolve().parent
src = Path(sys.argv[1]) if len(sys.argv)>1 else here.parent.parent/'期刊配图参考库'
if not src.exists():
    src=Path.home()/'Desktop/科研绘图skill制作/期刊配图参考库'
index=src/'来源与配色索引.csv'
journals={'Journal of Fluid Mechanics':'JFM','Journal of Computational Physics':'JCP','Nature':'Nature','Science':'Science'}
def sha(path):
    return hashlib.sha256(path.read_bytes()).hexdigest()
def check(row):
    fitz.TOOLS.mupdf_display_warnings(False)
    fitz.TOOLS.mupdf_display_errors(False)
    path=src/row['文件']
    digest=sha(path)
    if digest != row['文件SHA256']: raise ValueError(path)
    with fitz.open(path) as d:
        assert len(d)==1
        p=d[0]
        # Remove the four PDF points added by the library's crop exporter.
        r=p.rect+(4,4,-4,-4)
        m=p.get_pixmap(matrix=fitz.Matrix(1.6,1.6),clip=r,alpha=False,colorspace=fitz.csRGB)
        a=np.frombuffer(m.samples,dtype=np.uint8).reshape(-1,3)
        sat=np.ptp(a,axis=1)
        color={f'color{k}':round(float((sat>k).mean()*100),3) for k in (24,36,48)}
        white=round(float((a.min(axis=1)>=245).mean()*100),3)
        assert white<99.999
        return dict(id=int(row['编号']),doi=row['DOI'],journal=journals.get(row['期刊'],row['期刊']),kind=row['分类'][3:],sub=row['细分'],source=row['实际来源'],fig=row['图号'],page=row['PDF页码'],path=row['文件'],sourceurl=row['原文位置'],sha256=digest,aspect=round(r.width/r.height,4),white=white,**color,library_color_delta_pp=round(color['color36']-float(row['彩色面积百分比']),4))
def summary(name,rows):
    papers=collections.defaultdict(list)
    for row in rows: papers[row['doi']].append(row)
    out=dict(category=name,n_fig=len(rows),n_doi=len(papers))
    for k in ['color36','color24','color48','aspect','white']:
        x=[r[k] for r in rows]
        med=[np.median([r[k] for r in group]) for group in papers.values()]
        out.update({k+'_figure_median':round(float(np.median(x)),4)})
        for q in (25,50,75):
            out[k+'_paper_q'+str(q)] = round(float(np.percentile(med,q)),4)
    return out
def save(name,rows):
    with (here/name).open('w',encoding='utf-8-sig',newline='') as f:
        w=csv.DictWriter(f,fieldnames=list(rows[0]));w.writeheader();w.writerows(rows)
def main():
    rows=list(csv.DictReader(index.open(encoding='utf-8-sig')))
    assert len(rows)==967
    assert {str(p.relative_to(src)) for p in src.rglob('*.pdf')}=={r['文件'] for r in rows}
    assert len({(r['DOI'],r['图号']) for r in rows})==len(rows)
    assert len({r['文件SHA256'] for r in rows})==len(rows)
    with concurrent.futures.ProcessPoolExecutor(4) as pool: data=list(pool.map(check,rows,chunksize=4))
    save('measurements.csv',data)
    groups=[summary('总体',data)]
    for k in ['kind','sub','journal']:
        cats=sorted(set(r[k] for r in data))
        for c in cats:
            grp=[r for r in data if r[k]==c]
            groups.append(summary(k+' / '+c,grp))
            if k=='journal' and c in journals.values():
                for t in sorted(set(r['kind'] for r in grp)):
                    groups.append(summary(c+' / '+t,[r for r in grp if r['kind']==t]))
    save('groups.csv',groups)
    details=dict(n_figures=len(data),n_papers=len(set(r['doi'] for r in data)),index_sha256=sha(index),measurements_sha256=sha(here/'measurements.csv'),summary_sha256=sha(here/'groups.csv'),versions=dict(pymupdf=fitz.VersionBind,numpy=np.__version__),channels=collections.Counter(r['source'] for r in data),max_delta_pp=max(abs(r['library_color_delta_pp']) for r in data))
    print(details)
    (here/'verification.json').write_text(json.dumps(details,indent=2,ensure_ascii=False)+'\n')
if __name__=='__main__': main()
