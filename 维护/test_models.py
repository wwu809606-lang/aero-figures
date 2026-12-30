from check_drawing_model import check
from pathlib import Path as P
import unittest,tempfile,json
class Verify(unittest.TestCase):
 def setUp(self):
  t=tempfile.TemporaryDirectory();self.addCleanup(t.cleanup);self.f=P(t.name)/'test.jsonl'
 def session(self,*turns):
  self.f.write_text(''.join(json.dumps({'type':'turn_context','payload':{'model':a,'effort':b}})+'\n' for a,b in turns))
  return [self.f]
 def test_actual(self):
  self.assertEqual(check('current',self.session(('current','top'),('current','top')),'top')[0]['turns'],2)
 def test_legacy(self):
  with self.assertRaises(ValueError):check('current',self.session(('prior','top')))
 def test_switch(self):
  with self.assertRaises(ValueError):check('current',self.session(('current','top'),('prior','top')))
 def test_low(self):
  with self.assertRaises(ValueError):check('current',self.session(('current','low')),'top')
 def test_empty(self):
  with self.assertRaises(ValueError):check('current',self.session())
 def test_missing(self):
  with self.assertRaises(ValueError):check('current',[])
