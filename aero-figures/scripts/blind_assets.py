"""Stage only explicitly selected, already screened PNGs for an isolated drawing role."""
import argparse
import hashlib
from io import BytesIO
import json
from pathlib import Path
from PIL import Image


def selected(plan):
    groups=plan.get('evidence')
    if not isinstance(groups,list):
        raise ValueError('Supply an evidence list. Use [] for a documented no-image choice.')
    ids=[]
    for group in groups:
        keys=group.get('crop_ids') if isinstance(group,dict) else None
        if not isinstance(keys,list) or not keys or not all(isinstance(k,str) and k.strip() for k in keys):
            raise ValueError('Supply nonempty crop_ids in each evidence group')
        ids.extend(keys)
    if len(set(ids))!=len(ids):
        raise ValueError('List each selected crop once. Reuse its staged ID for repeated placements.')
    return ids


def stage(plan,pool,out):
    ids=selected(plan)
    inventory=json.loads((pool/'inventory.json').read_text())
    prepared=[]
    for key in ids:
        if Path(key).name!=key or key not in inventory:
            raise ValueError('Unknown crop '+key)
        p=pool/(key+'.png')
        if p.is_symlink() or not p.resolve().is_relative_to(pool.resolve()):
            raise ValueError('Invalid crop path')
        raw=p.read_bytes()
        src=hashlib.sha256(raw).hexdigest()
        if src!=inventory[key].get('sha256'):
            raise ValueError('Changed screened source '+key)
        with Image.open(BytesIO(raw)) as im:
            if im.format!='PNG' or len(raw)<25 or raw[24]!=8 or im.mode not in ('L','LA','RGB','RGBA') or im.n_frames!=1:
                raise ValueError('Use screened, static display PNGs. Retain calibrated masters separately.')
            if im.info.get('transparency') is not None:
                raise ValueError('Use an explicit alpha channel')
            buf=BytesIO()
            Image.frombytes(im.mode,im.size,im.tobytes()).save(buf,format='PNG')
            prepared.append((key,src,buf.getvalue()))
    out.mkdir(parents=True,exist_ok=False)
    manifest={}
    for n,(key,src,raw) in enumerate(prepared):
        name=f'page{n:03}.png'
        (out/name).write_bytes(raw)
        manifest[name]=dict(id=key,source=src,delivered=hashlib.sha256(raw).hexdigest())
    return manifest


if __name__=='__main__':
    parser=argparse.ArgumentParser(description=__doc__)
    for k in ('plan','pool','new_dir'):parser.add_argument(k,type=Path)
    args=parser.parse_args()
    print(json.dumps(stage(json.loads(args.plan.read_text()),args.pool,args.new_dir),indent=2))
