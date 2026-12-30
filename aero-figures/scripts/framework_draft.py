"""Create a title-free editable framework from a scene and registered PNG assets.

This helper uses the local presentation runtime. It never infers results from
graphics, edits the sources, calls the network, or changes a previous job.
"""
import argparse
import hashlib
import json
import os
from pathlib import Path
import shutil
import subprocess
import tempfile
import fitz
from PIL import Image
from compose_framework import compose
import export_slide
import figure_pptx


def read(p):
    return p.read_text(encoding='utf-8')


def write(p,a):
    p.write_text(json.dumps(a,indent=2,ensure_ascii=False)+'\n',encoding='utf-8')


def build(scene,dest,*,fixed=False,fontconfig=None):
    if dest.exists():raise FileExistsError(dest)
    root=scene.resolve().parent
    rec=json.loads(read(scene))
    from framework_regions import snapshot,shared,owners
    with tempfile.TemporaryDirectory() as tmp:
        inputs,records=snapshot(rec,root,Path(tmp),rec['scene'])
        if 'binding' in rec and rec['binding']!=records:
            raise ValueError('Reprove the changed assets and region metadata')
        if 'owners' in rec and rec['owners']!=owners(rec['scene']):
            raise ValueError('Reprove changed image roles')
        layout=compose(rec['scene'],inputs,not fixed)
        if 'fixed_marks' in rec and shared(layout)!=rec['fixed_marks']:
            raise ValueError('Changed shared placement. Render a fresh comparison')
        _render_compiled(rec, inputs, layout, dest, fontconfig)
        write(dest/'source-records.json',records)


def _render_compiled(rec,inputs,layout,dest,fontconfig):
    if dest.exists():raise FileExistsError(dest)
    sources=rec.get('sources',[])
    if not isinstance(sources,list) or not sources or any(not isinstance(v,str) or not v.strip() for v in sources):
        raise ValueError('Give the scientific sources for slide notes')
    # Keep source paragraphs compact without splitting URLs or removing tokens.
    import textwrap
    sources=[line for entry in sources for line in textwrap.wrap(
        entry,width=72,break_long_words=False,break_on_hyphens=False)]
    details=rec.get('details',[])
    if not isinstance(details,list) or any(not isinstance(v,str) or not v.strip() for v in details):
        raise ValueError('Use text for supporting speaker notes')
    extra=[line for value in details for line in textwrap.wrap(
        value,width=72,break_long_words=False,break_on_hyphens=False)]
    used={r[5] for r in layout['draw'] if r[0]=='i'}
    crops={}
    for k in sorted(used):
        path=inputs[k].resolve()
        with Image.open(path) as im:
            if im.format!='PNG' or im.n_frames!=1:raise ValueError('Use static PNG assets')
            crops[k]=dict(file=str(path),width=im.width,height=im.height)
    job=dict(width=1000,height=layout['height'],slides=[dict(trial='framework',canvas=layout['height'],
        draw=layout['draw'],reference=None,crops=crops,notes=dict(
        cues=[item for item in (rec.get('choice'),rec['mechanism']) if item]+extra,sources=sources))])
    env=os.environ.copy()
    if not all(env.get(k) for k in ['RUNTIME_NODE_MODULES','SKILL_DIR','PY']):
        raise RuntimeError('Set RUNTIME_NODE_MODULES, SKILL_DIR and PY using the local presentation runtime')
    node=env.get('NODE') or shutil.which('node')
    if not node:raise RuntimeError('Supply the local Node executable in NODE')
    env['FINAL']='1'
    dest.parent.mkdir(parents=True,exist_ok=True)
    with tempfile.TemporaryDirectory(dir=dest.parent) as work:
        wd=Path(work).resolve()
        (wd/'node_modules').symlink_to(Path(env['RUNTIME_NODE_MODULES']).resolve(),target_is_directory=True)
        renderer=wd/'framework_objects.mjs'
        shutil.copyfile(Path(__file__).with_name(renderer.name),renderer)
        subprocess.run([node,str(renderer),str(wd)],input=json.dumps(job),text=True,env=env,check=True,cwd=wd)
        out=wd/'out';ppt=out/'editable.pptx'
        receipt=json.loads(read(wd/'receipt.json'))
        if receipt['finalSha256']!=hashlib.sha256(ppt.read_bytes()).hexdigest():
            raise ValueError('Finalized bytes changed')
        failures=figure_pptx.check(ppt,json.loads(read(out/'editability.json')))
        if failures:raise ValueError('\n'.join(failures))
        pdf=out/'publication.pdf'
        width=rec.get('print_width_mm',178)
        if width not in (89,178):raise ValueError('Use 89 or 178 mm for the print proof')
        export_slide.render(ppt,pdf,width,fonts=fontconfig)
        with fitz.open(pdf) as doc:
            if len(doc)!=1:raise ValueError('Expected one page')
            pg=doc[0]
            spans=[s for b in pg.get_text('dict',flags=0)['blocks'] for line in b.get('lines',[]) for s in line['spans']]
            if any(s['size']<7 or 'TimesNewRoman' not in s['font'] for s in spans):
                raise ValueError(f'Check embedded fonts and size at {width} mm')
        write(out/'placement.json',layout)
        shutil.copyfile(wd/'receipt.json',out/'receipt.json')
        out.rename(dest)


if __name__=='__main__':
    parser=argparse.ArgumentParser(description=__doc__)
    parser.add_argument('scene',type=Path)
    parser.add_argument('new_dir',type=Path)
    parser.add_argument('--fixed-axes',action='store_true')
    parser.add_argument('--fontconfig',type=Path)
    arg=parser.parse_args()
    build(arg.scene,arg.new_dir,fixed=arg.fixed_axes,fontconfig=arg.fontconfig)
