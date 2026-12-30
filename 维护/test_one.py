import tempfile,unittest
from pathlib import Path as P
from project_notes import save, read
class Test(unittest.TestCase):
 def test_versions(self):
  with tempfile.TemporaryDirectory() as d:
   b=P(d);repo=b/'repo';repo.mkdir();m=b/'p.md';m.write_text('[a.py:L1]');s=b/'records';x=repo/'a.py';x.write_text('x=1')
   self.assertEqual(read(repo,s,'default')['status'],'new')
   a=save(repo,s,'default',m);self.assertEqual(a,save(repo,s,'default',m))
   self.assertEqual(read(repo,s,'training')['changed'],['scope'])
   x.write_text('x=2');self.assertEqual(read(repo,s,'default')['changed'],['a.py'])
   m.write_text('Two [a.py:L1]');self.assertEqual(save(repo,s,'default',m)['note'],a['note'])
   self.assertEqual(P(a['note']).read_text(),'Two [a.py:L1]')
   self.assertEqual(list(s.rglob('*.md')),[s/'PROJECT.md'])
   import zipfile
   with zipfile.ZipFile(next((s/'.history').glob('*.zip'))) as z:
    self.assertEqual(z.read('PROJECT.md'),b'[a.py:L1]')
   self.assertEqual(len(list((s/'.history').glob('*.zip'))),1)
   with self.assertRaises(ValueError):save(repo,repo/'dump','run',m)
 def test_assets(self):
  with tempfile.TemporaryDirectory() as d:
   b=P(d);repo=b/'repo';repo.mkdir();m=b/'p.md';m.write_text('[a.py:L1]');s=b/'records';(repo/'a.py').write_text('x=1');u=repo/'asset';u.write_text('abc')
   save(repo,s,'main',m,['asset']);u.unlink();self.assertEqual(read(repo,s,'main')['changed'],['asset'])


class Places(unittest.TestCase):
 def test_server(self):
  from project_notes import locate,register,slug
  from unittest.mock import patch
  with tempfile.TemporaryDirectory() as tmp,patch.dict('os.environ',{'AERO_FIGURES_HOME':tmp+'/state'}):
   root=P(tmp)/'work';root.mkdir();(root/'x.py').write_text('a');m=P(tmp)/'draft';m.write_text('[x.py:L1]')
   url='https://github.com/Foo/Bar/tree/dev'
   self.assertEqual(locate(root,url),root.resolve()/'.aero-figures/PROJECT.md')
   self.assertEqual(locate(None,url),P(tmp).resolve()/'state/projects/github.com/foo/bar/PROJECT.md')
   self.assertNotEqual(locate(root,None,True).parent,root.resolve())
   save(root,root/'.aero-figures','dev',m)
   register(url,root/'.aero-figures/PROJECT.md')
   self.assertEqual(locate(github='git@github.com:foo/bar.git'),root.resolve()/'.aero-figures/PROJECT.md')
   m.write_text('v2 [x.py:L1]');save(root,root/'.aero-figures','dev',m)
   self.assertEqual(sorted(q.name for q in root.iterdir()),['.aero-figures','x.py'])
   self.assertEqual(len(list(P(tmp).rglob('PROJECT.md'))),1)
   with self.assertRaises(ValueError):slug('https://github.com/../foo')
 def test_unmanaged(self):
  from unittest.mock import patch
  with tempfile.TemporaryDirectory() as tmp,patch.dict('os.environ',{'AERO_FIGURES_HOME':tmp+'/state'}):
   root=P(tmp)/'work';root.mkdir();(root/'x.py').write_text('a');(root/'PROJECT.md').write_text('owner')
   m=P(tmp)/'draft';m.write_text('[x.py:L1]')
   with self.assertRaises(ValueError):save(root,root,'default',m)
   self.assertEqual((root/'PROJECT.md').read_text(),'owner')

 def test_reference_only(self):
  from project_notes import locate,register
  from unittest.mock import patch
  with tempfile.TemporaryDirectory() as tmp,patch.dict('os.environ',{'AERO_FIGURES_HOME':tmp+'/state'}):
   root=P(tmp)/'work';root.mkdir();(root/'x.py').write_text('a')
   original=root/'PROJECT.md';original.write_text('general [x.py:L1]')
   url='https://github.com/Foo/Bar'
   m=P(tmp)/'draft';special=locate(root,url)
   self.assertEqual(special,root.resolve()/'.aero-figures/PROJECT.md')
   store=special.parent
   self.assertEqual(read(root,store,'run')['status'],'new')
   with self.assertRaises(ValueError):save(root,store,'run',original)
   with self.assertRaises(ValueError):register(url,original)
   m.write_bytes(original.read_bytes())
   with self.assertRaises(ValueError):save(root,store,'run',m)
   for v in ('one','one','two'):
    m.write_text('figure evidence '+v+' [x.py:L1]')
    self.assertEqual(save(root,store,'run',m)['status'],'reuse')
   self.assertEqual(original.read_text(),'general [x.py:L1]')
   self.assertEqual(special.read_text(),m.read_text())
   self.assertEqual(list(store.iterdir()),[special])
   self.assertEqual(len(list(P(tmp).rglob('*.zip'))),1)
   special.unlink();special.symlink_to(original)
   with self.assertRaises(ValueError):save(root,store,'run',m)
   with self.assertRaises(ValueError):locate(root,url)
 def test_link_only(self):
  from project_notes import locate,register
  from unittest.mock import patch
  with tempfile.TemporaryDirectory() as tmp,patch.dict('os.environ',{'AERO_FIGURES_HOME':tmp+'/state'}):
   root=P(tmp)/'trial';root.mkdir();(root/'x.py').write_text('a')
   url='https://github.com/Foo/Bar'
   m=P(tmp)/'draft';m.write_text('[x.py:L1]')
   p=locate(github=url);save(root,p.parent,'dev',m);register(url,p)
   self.assertEqual(locate(root,url),p)
   self.assertEqual(locate(github=url+'/tree/main'),p)
   self.assertFalse((root/'.aero-figures').exists())
if __name__=='__main__':unittest.main()
