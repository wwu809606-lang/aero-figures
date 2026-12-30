"""Restore the reference archive and install the selected distribution."""
from pathlib import Path
import hashlib, subprocess, sys, zipfile, tempfile, os
base = Path(__file__).resolve().parent
data = base / '资料与成果'
archive = data / '论文子图素材库/11类期刊原图精选/期刊原图与比选记录.zip'
target = Path.home() / '.codex/skills/aero-figures'
versions = {'100':'框架图稳定版-100', '99':'升级前-99至100'}
version = sys.argv[1] if len(sys.argv)>1 else '100'
if version not in versions:
    sys.exit('Usage: python3 install.py [100|99]')
if os.path.lexists(target):
    sys.exit(f'Existing install. Move it to a backup before installing: {target}')
payload = archive.read_bytes() if archive.exists() else b''.join(
    (base / 'parts' / ('archive.'+s)).read_bytes() for s in ('aa','ab','ac'))
if hashlib.sha256(payload).hexdigest() != 'f6dbc16f6f8a9a3b32400e6f22cfb7982aa7084ec239b38d3856b6e8b2ffdf2c':
    sys.exit('Reference ZIP checksum mismatch')
if not archive.exists():
    with archive.open('xb') as out:
        out.write(payload)
target.parent.mkdir(parents=True, exist_ok=True)
with tempfile.TemporaryDirectory(dir=target.parent) as tmp:
    with zipfile.ZipFile(data / versions[version] / 'aero-figures.zip') as z:
        z.extractall(tmp)
    skill = Path(tmp) / 'aero-figures'
    subprocess.run([sys.executable,base/'维护/绑定图库.py',skill],check=True)
    skill.rename(target)
print('Installed',version,target)
