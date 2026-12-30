from pathlib import Path
import fitz,json,hashlib,numpy as np,csv
from collections import Counter
def palette(f):
    with fitz.open(f) as pdf:
        pg=pdf[0]; im=pg.get_pixmap(matrix=fitz.Matrix(1600/pg.rect.width,1600/pg.rect.width),colorspace=fitz.csRGB,alpha=False)
        a=np.frombuffer(im.samples,np.uint8).reshape(-1,3)
        c=a[(np.ptp(a,axis=1)>45)&(a.min(axis=1)<195)]
        if not len(c):return []
        q=(c[:,0].astype('int32')//16)*256+(c[:,1]//16).astype('int32')*16+c[:,2]//16
        saved=[]
        for k,_ in Counter(q).most_common(200):
            m=c[q==k]
            r=np.array(Counter(map(tuple,m)).most_common(1)[0][0],int)
            if all(np.linalg.norm(r-o)>98 for o in saved):saved.append(r)
            if len(saved)==6:break
        return ['#%02X%02X%02X'%tuple(v) for v in saved]
if __name__=='__main__':
    root=Path(__file__).resolve().parent
    lib=next(p/'期刊配图参考库' for p in (root.parent,Path.home()/'Desktop/科研绘图skill制作') if (p/'期刊配图参考库').is_dir())
    data={int(n['编号']):n for n in csv.DictReader((lib/'来源与配色索引.csv').open(encoding='utf-8-sig'))}
    chosen=[21,259,336,354,505,577,583,1225,1258,1279,1289,1254]
    out={}
    for k in chosen:
        t=data[k];f=lib/t['文件']
        assert hashlib.sha256(f.read_bytes()).hexdigest()==t['文件SHA256']
        out[k]={**{n:t[n] for n in ('编号','期刊','年份','论文','DOI','图号','原文位置','文件','文件SHA256')},'samples':palette(f)}
        print(k, out[k]['samples'])
    (root/'samples.json').write_text(json.dumps(out,indent=2,ensure_ascii=False))
