"""Connect the local v99/v100 install to the shared atlas. Preserve distribution archives."""
from pathlib import Path as P
import re,zipfile,sys,os
base=P(__file__).resolve().parents[1]/'资料与成果'
root=P.home()/'.local/share/aero-figures/library'
skill=P(sys.argv[1]).resolve() if len(sys.argv)>1 else P.home()/'.codex/skills/aero-figures'
def adjust(src):
    if 'Desktop/fig-skill' not in src:return src
    if 'from pathlib import Path' not in src:
        return src.replace('optional desktop library','optional local library').replace('Desktop/fig-skill/实验结果图','~/.local/share/aero-figures/library/实验结果图')
    block="""from pathlib import Path

_LOCAL_LIBRARY = Path.home() / '.local/share/aero-figures/library'
if not _LOCAL_LIBRARY.is_dir():
    _LOCAL_LIBRARY = Path.home() / 'Desktop/fig-skill'
"""
    src=re.sub(r"Path\.home\(\)\s*/\s*'Desktop/fig-skill([^']*)'",lambda m:"_LOCAL_LIBRARY"+(" / '"+m[1].strip("/")+"'" if m[1] else ""),src)
    return src.replace('from pathlib import Path\n',block,1)
for release in ['框架图稳定版-100','升级前-99至100']:
    changes={}
    with zipfile.ZipFile(base/release/'aero-figures.zip') as z:
        for f in z.namelist():
            if not f.endswith(('.py','.md')): continue
            p=skill/P(f).relative_to('aero-figures')
            before=z.read(f).decode()
            after=adjust(before)
            if not p.is_file() or p.read_text() not in (before,after):break
            if before!=after and p.read_text()!=after:
                if p.suffix=='.py':compile(after,str(p),'exec')
                changes[p]=after
        else:break
else:sys.exit('Unrecognized or modified skill. No changes applied.')
root.mkdir(parents=True,exist_ok=True)
for name in ['九类论文图谱','论文子图素材库','期刊配图参考库','五类论文原图选样','实验结果图','科研绘图Skill与实测/study']:
    link=root/name
    if not (base/name).is_dir():sys.exit('Missing '+name)
    if os.path.lexists(link):
        if link.resolve()!=base/name:sys.exit('Conflict '+name)
    else:
        link.parent.mkdir(exist_ok=True)
        link.symlink_to(base/name,target_is_directory=True)
for p,after in changes.items():p.write_text(after)
print(release, 'updated',len(changes),'files',skill)
