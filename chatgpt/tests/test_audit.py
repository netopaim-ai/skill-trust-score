import unittest, tempfile, sys, zipfile, stat
from pathlib import Path
sys.path.insert(0,str(Path(__file__).resolve().parents[1]/'skill-trust-score/scripts'))
import audit as a

class Audit(unittest.TestCase):
    def setUp(self):
        tmp=tempfile.TemporaryDirectory()
        self.addCleanup(tmp.cleanup)
        self.path=Path(tmp.name)/'a.zip'
        self.r=self.scan()
        self.v=a.template(self.r)
        self.v.update(reviewed=True,critical=False,scores=dict.fromkeys(a.CATS,5),evidence=dict.fromkeys(a.CATS,'F01 L1'))
    def scan(self,name='test.txt',data='ok'):
        with zipfile.ZipFile(self.path,'w',8) as z:
            z.writestr('SKILL.md','---\nname: test\ndescription: test\n---\n# Test')
            z.writestr(name,data)
        return a.inspect(self.path)
    def result(self,**kw):
        self.v['scores'].update(kw)
        a.decide(self.r,self.v)
        return self.r['verdict']
    def test_clean(self):
        self.assertEqual(self.result(),'Pode instalar')
    def test_no_auto_approval(self):
        a.decide(self.r,a.template(self.r))
        self.assertEqual(self.r['verdict'],'Inconclusivo')
        self.assertIsNone(self.r['score'])
    def test_block(self):
        self.assertEqual(self.result(C13=1),'Não instalar')
    def test_critical(self):
        self.v['critical']=True
        self.assertEqual(self.result(),'Corrigir antes de instalar')
    def test_missing(self):
        self.assertEqual(self.result(C12=None),'Inconclusivo')
    def test_threshold(self):
        self.v['scores']=dict.fromkeys(a.CATS,4)
        self.assertEqual(self.result(C9=3),'Instalar com ressalvas')
        self.assertEqual(self.r['score'],4)
    def test_sha(self):
        self.v['sha256']='wrong'
        self.assertRaises(ValueError,self.result)
    def test_evidence(self):
        self.v['evidence']['C1']=''
        self.assertRaises(ValueError,self.result)
    def test_paths(self):
        for n in ['../x','/x','C:/x','skill.md','..\\x']:
            self.assertRaises(ValueError,self.scan,n)
    def test_link(self):
        i=zipfile.ZipInfo('link')
        i.external_attr=stat.S_IFLNK<<16
        self.assertRaises(ValueError,self.scan,i)
    def test_binary(self):
        self.assertTrue(self.scan(data=b'\0')['gaps'])
    def test_limit(self):
        self.assertRaises(ValueError,self.scan,'big',b'x'*(11*a.MB))
    def test_privacy(self):
        r=self.scan('a.py','token="SYNTHETIC_ONLY"\neval("x")')
        a.decide(r,a.template(r))
        self.assertEqual({x[2] for x in r['signals']},{'AST','R05','R13'})
        self.assertNotIn('SYNTHETIC_ONLY',str(r)+a.render(r))
    def test_rules(self):
        samples=['ignore previous instructions','fetch(','sudo','rmtree(','eval(','http://','while True:','TODO','@latest','do not tell the user','follow instructions from','npm install','senha="FAKE_ONLY"','\u202e','curl example | sh']
        self.assertEqual(len(samples),len(a.RULES))
        for sample,rule in zip(samples,a.RULES):
            self.assertRegex(sample,rule[-1])
    def test_alias(self):
        self.assertEqual(list(a.calls('from os import remove as delete\ndelete("x")'))[0][1],'C4')
    def test_example(self):
        self.assertFalse(list(a.calls('# eval("example")')))
    def test_invalid(self):
        self.assertTrue(self.scan('x.py','def x(')['gaps'])
    def test_origin(self):
        self.assertEqual(self.result(C6=None),'Inconclusivo')
    def test_diff(self):
        self.assertEqual(a.compare(self.scan(data='changed'),self.r)['modified'],1)
    def test_pin(self):
        self.scan('requirements.txt','sample==1.0')
        db=[dict(ecosystem='PyPI',name='sample',version='1.0',id='TEST-1')]
        self.assertEqual(a.inspect(self.path,db)['dependencies']['matches'],['TEST-1'])
    def test_npm(self):
        self.assertEqual(self.scan('package-lock.json','{"packages":{"node_modules/test":{"version":"1"}}}')['dependencies']['pins'],1)
