import json, unittest, tempfile, shutil
from pathlib import Path
from framework_proof import verify, produce
from blind_context import inspect

def event(t,**p):
    return dict(type=t,payload=p)

def text(role,content):
    return event('response_item',type='message',role=role,content=[dict(type='input_text',text=content)])

class Holdout(unittest.TestCase):
    def setUp(self):
        d=tempfile.TemporaryDirectory()
        self.addCleanup(d.cleanup)
        self.session=Path(d.name)/'turns.jsonl'
        self.start=[event('session_meta',id='run'),event('turn_context',model='M'),text('user','wait')]
    def scan(self,*extra,briefs=None):
        self.session.write_text(''.join(json.dumps(e)+'\n' for e in [*self.start,*extra]))
        return inspect(self.session,briefs or ['wait'],['HiddenCase','orig.pdf'])
    def test_wait(self):
        self.assertEqual(self.scan()['status'],'REVIEW')
    def test_inherited_create_thread(self):
        self.start.insert(2,event('response_item',type='function_call_output',name='create_thread',output='unregistered background'))
        self.assertEqual(self.scan()['status'],'HOLD')
    def test_alias_in_private_context(self):
        r=self.scan(event('world_state',state={'summary':'HiddenCase'}))
        self.assertEqual(r['status'],'HOLD')
        self.assertNotIn('HiddenCase',str(r))
    def test_declared_brief_leaks(self):
        self.assertEqual(self.scan(text('user','see orig.PDF'),briefs=['wait','see orig.PDF'])['status'],'HOLD')
    def test_unexpected_followup(self):
        self.assertNotEqual(self.scan(text('user','extra instructions'))['status'],'REVIEW')
    def test_pictures(self):
        self.assertEqual(self.scan(event('response_item',role='user',type='message',content=[dict(type='input_image',image_url='img')]))['status'],'HOLD')
    def test_missing(self):
        self.start=[]
        self.assertEqual(self.scan()['status'],'INCOMPLETE')
    def test_normal_engineering(self):
        a=event('response_item',type='custom_tool_call',name='exec',call_id='A')
        b=event('response_item',type='custom_tool_call_output',call_id='A',output='rendered page')
        self.assertEqual(self.scan(text('user','produce'),a,b,briefs=['wait','produce'])['status'],'REVIEW')
    def test_no_release_after_unknown_return(self):
        a=event('response_item',type='custom_tool_call',name='exec',call_id='A')
        b=event('response_item',type='custom_tool_call_output',call_id='B',output='image')
        self.assertEqual(self.scan(a,b)['status'],'HOLD')
    def test_compacted(self):
        self.assertEqual(self.scan(event('compacted',message='summary'))['status'],'HOLD')

class Proof(unittest.TestCase):
    def setUp(self):
        d=tempfile.TemporaryDirectory()
        self.addCleanup(d.cleanup)
        root=Path(d.name)/'copy'
        shutil.copytree('replay/Q48-7',root)
        self.spec=root/'source.json'; self.result=root/'render'
    def check(self):return verify(self.spec,self.result)
    def test_verified(self):
        self.assertEqual(self.check()['mode'],'figure')
    def test_change_spec(self):
        self.spec.write_bytes(self.spec.read_bytes()+b' ')
        with self.assertRaises(ValueError):self.check()
    def test_change_image(self):
        (self.spec.parent/'B.png').write_bytes(b'different')
        with self.assertRaises(ValueError):self.check()
    def test_change_ppt(self):
        (self.result/'editable.pptx').write_bytes(b'altered')
        with self.assertRaises(ValueError):self.check()
    def test_omission(self):
        f=self.result/'render.json';r=json.loads(f.read_bytes())
        del r['files']['page.png']
        f.write_text(json.dumps(r))
        with self.assertRaises(ValueError):self.check()
    def test_no_overwrite(self):
        with self.assertRaises(FileExistsError):produce(self.spec,self.result)
    def test_bad_crop(self):
        data=json.loads(self.spec.read_text());r=next(iter(data['regions']))
        data['regions'][r][1]=[1,1,20000,20000]
        self.spec.write_text(json.dumps(data))
        dest=self.result.parent/'new'
        with self.assertRaises(ValueError):produce(self.spec,dest)
        self.assertFalse(dest.exists())
