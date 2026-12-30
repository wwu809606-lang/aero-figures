"""Verify the retained library, delivered files, archives and optional fresh rebuild."""
from pathlib import Path as P
from collections import Counter
import sys, subprocess,json,csv,hashlib,zipfile,fitz,tempfile
from xml.etree import ElementTree as ET
m=P(__file__).resolve().parent
b=m.parent/'资料与成果'
s=P.home()/'.codex/skills/aero-figures'
sys.path.insert(0,str(s/'scripts'))
from framework_proof import produce,verify
def digest(buf):return hashlib.sha256(buf).hexdigest()
def picture(p):
 with fitz.open(p) as f:return digest(f[0].get_pixmap(matrix=fitz.Matrix(2,2)).samples)
def runs(p):
 with zipfile.ZipFile(p) as z:
  assert not z.testzip()
  xml=ET.fromstring(z.read('ppt/slides/slide1.xml'))
  # Grouping can reorder elements. Match text, multiplicity, local offsets and sizes.
  shapes=Counter((tuple(a.text for a in e.findall('.//{*}t')),tuple(tuple(sorted(x.attrib.items())) for x in e.findall('./{*}spPr/{*}xfrm/*'))) for e in xml.findall('.//{*}sp') if e.findall('.//{*}t'))
  assert shapes
  return shapes,Counter(a.text for a in xml.findall('.//{*}t')),Counter(digest(z.read(name)) for name in z.namelist() if name.startswith('ppt/media/') and not name.endswith('/'))
for folder,check in [('框架图稳定版-100','SHA256SUMS.txt'),('升级前-99至100','备份校验.txt'),('LaPON与十二篇框架对照-20261229','SHA256SUMS.txt')]:
 for line in (b/folder/check).read_text().splitlines():
  h,name=line.split(None,1)
  assert digest((b/folder/name).read_bytes())==h,name
for path in ['框架图稳定版-100/aero-figures.zip','升级前-99至100/aero-figures.zip','框架图分享包-100/aero-figures-100-share.zip']:
 with zipfile.ZipFile(b/path) as z:
  assert not z.testzip() and 'aero-figures/SKILL.md' in z.namelist()
  if '分享包' in path:assert digest((b/path).read_bytes())=='6bef0be02bf077ad11293257647ede98331819974d81535d78f063258a30eae2'
print('archives OK',flush=True)
for index,k,h,n in [('九类论文图谱/图号与来源.csv','本地文件','SHA256',4500),('期刊配图参考库/来源与配色索引.csv','文件','文件SHA256',967)]:
 p=b/index
 with p.open(encoding='utf-8-sig') as stream:rows=list(csv.DictReader(stream))
 print(index,len(rows),flush=True)
 bad=[r[k] for r in rows if not (p.parent/r[k]).is_file() or digest((p.parent/r[k]).read_bytes())!=r[h].lower()]
 assert not bad and len(rows)==n,(len(bad),bad[:3],n)
base=b/'仓库到框架图-20261229-97/可编辑试稿/第三稿'
files={digest(p.read_bytes()):p for root in [base,b/'十篇重新绘制-99/逐篇材料'] for p in root.rglob('*') if p.suffix in ('.pptx','.pdf')}
cfg=json.loads((m/'compare.json').read_text())
checked=[]
for spec in sorted((m/'replay').glob('*/source.json')):
 key=spec.parent.name.split('-')[0]
 dest=spec.parent/'render'
 report=verify(spec,dest)
 if report['mode']!='figure':print(spec.parent.name,'pair OK');continue
 if key=='L':pdf,ppt=base/'LaPON.pdf',base/'LaPON.pptx'
 else:
  r=cfg[key]
  pdf,ppt=files[r['delivered_pdf']],files[r['delivered_pptx']]
  assert report['manifest_sha256']==r['render_manifest']
 def compare(directory):
  assert picture(pdf)==picture(directory/'publication.pdf'),key
  assert runs(ppt)==runs(directory/'editable.pptx'),key
 compare(dest)
 if '--render' in sys.argv:
  with tempfile.TemporaryDirectory() as t:
   fresh=P(t)/'output';produce(spec,fresh,m/'build/fonts/fonts.conf');verify(spec,fresh);compare(fresh)
 print(spec.parent.name,'OK',flush=True)
 checked.append(key)
assert len(checked)==13 and set(checked)==set(cfg)|{'L'}
with fitz.open(b/'框架图对照集-13篇.pdf') as f:assert len(f)==13
