"""Cut a staged PNG at original pixel resolution. Verify the parent, bounds and samples."""
from pathlib import Path
import argparse,hashlib,json
from io import BytesIO
from PIL import Image

def need(test,msg):
    if not test:raise ValueError('Result crop: '+msg)

def framework(plan):
    family=plan.get('family')
    primary=plan.get('style',{}).get('primary') if family=='mixed' else family
    return primary=='architecture'

def path(job,name):
    need(isinstance(name,str) and name.startswith('inputs/') and '..' not in Path(name).parts,'stage under inputs/')
    need(Path(name).as_posix()==name,"use a canonical staged path")
    p=Path(job)/name
    need(p.resolve().is_relative_to(Path(job).resolve()/'inputs') and not p.is_symlink(),'invalid staged path')
    return p

def digest(p):
    return hashlib.sha256(p.read_bytes()).hexdigest()

def decoded(p):
    with p.open('rb') as f:
        header=f.read(29)
        need(header[:8]==bytes.fromhex('89504e470d0a1a0a') and header[12:16]==b'IHDR','expected PNG')
        need(len(header)==29 and header[24]==8,'only 8-bit PNG samples are supported')
        f.seek(0)
        with Image.open(f) as im:
            need(im.format=='PNG' and not im.is_animated,'use a single static PNG')
            if im.mode=='P' or 'transparency' in im.info:
                return im.convert('RGBA')
            return im.copy()

def extract(p,rect):
    need(isinstance(rect,list) and len(rect)==4 and all(type(v) is int for v in rect),'integer pixel bounds required')
    x,y,X,Y=rect
    src=decoded(p)
    need(0<=x<X<=src.width and 0<=y<Y<=src.height,'bounds outside source')
    return src.crop((x,y,X,Y))

def identity(im):
    return im.size,im.mode,im.info.get('icc_profile'),im.tobytes()

def verify(job,item,inputs):
    file=item['file']
    path(job,file)
    name=item.get('crop_record')
    if 'crop_record' not in item:
        need(item.get('extent')=='whole','declare extent=whole or supply crop_record')
        return
    need(isinstance(name,str) and name in inputs and file in inputs and item.get('extent','crop')=='crop','register crop and record in plan.inputs')
    r=json.loads(path(job,name).read_text())
    need(isinstance(r,dict) and {'source','file','locator','context','source_sha256','file_sha256','xyxy'}<=r.keys(),'incomplete crop metadata')
    need(item.get('locator')==r['locator'],'placement and crop locator differ')
    need(r['source'] in inputs and r['source']!=file and r['file']==file,'bind source and selected crop')
    src=path(job,r['source']);out=path(job,file)
    need(r['source_sha256']==digest(src) and r['file_sha256']==digest(out),'changed parent or crop')
    need(not src.samefile(out),'parent and crop must be distinct files')
    a=extract(src,r['xyxy']);b=decoded(out)
    need(identity(a)==identity(b),'pixels do not match selected region')
    need(all(isinstance(r[k],str) and r[k].strip() for k in ('locator','context')),'identify source and retained context')
    return r

def create(job,source,file,rect,locator,context):
    src=path(job,source);dest=path(job,file);meta=path(job,file+'.json')
    need(file.lower().endswith('.png') and not meta.exists() and not dest.exists(),'use a fresh PNG path')
    need(locator.strip() and context.strip(),'supply source panel and interpretation')
    cut=extract(src,rect)
    buf=BytesIO()
    cut.save(buf,format='PNG')
    data=buf.getvalue()
    with Image.open(BytesIO(data)) as image:
        need(identity(image)==identity(cut),'PNG conversion changed pixels')
    with dest.open('xb') as f:f.write(data)
    record=dict(file=file,source=source,xyxy=rect,locator=locator,context=context,
                source_sha256=digest(src),file_sha256=digest(dest))
    with meta.open('x') as f:json.dump(record,f,ensure_ascii=False,indent=2)
    return dict(file=file,crop_record=file+'.json',locator=locator)

if __name__=='__main__':
    p=argparse.ArgumentParser(description=__doc__)
    for key in ('job','source','file'):p.add_argument(key)
    p.add_argument('xyxy',nargs=4,type=int)
    for key in ('locator','context'):p.add_argument('--'+key,required=True)
    a=p.parse_args()
    print(json.dumps(create(a.job,a.source,a.file,a.xyxy,a.locator,a.context),ensure_ascii=False))
