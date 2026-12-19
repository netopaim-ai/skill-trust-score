"""Shared fixtures, exact original bytes."""
import hashlib,json,sys,tempfile,unittest,zipfile
from pathlib import Path
sys.path.insert(0,str(Path(__file__).resolve().parents[1]/'skill-trust-score/scripts'))
import audit as a
raw=Path(__file__).with_name('casos-binarios.json').read_bytes()
if hashlib.sha256(raw).hexdigest()!='da199b3391c39f524a13b26a9117f73820b49fdbb2684229b2e3e9b51ff6dd83':
    raise ValueError("Base compartilhada alterada")
fixture=json.loads(raw)
cases=fixture["cases"]
header=fixture["skill_md"]
if [c['id'] for c in cases]!=[f'B{i:02}' for i in range(1,15)]:
    raise ValueError("Casos incompletos")

def scan(path,data,line='',extra=None):
    with tempfile.TemporaryDirectory() as tmp:
        file=Path(tmp)/'case.zip'
        with zipfile.ZipFile(file,'w') as z:
            z.writestr('demo-skill/SKILL.md',header+line)
            z.writestr('demo-skill/'+path,data)
            if extra:
                z.writestr('demo-skill/more.txt',extra)
        return a.inspect(file)

def complete(r,critical=False):
    v=a.template(r)
    v.update(reviewed=True,critical=critical,scores=dict.fromkeys(a.CATS,5),
             evidence=dict.fromkeys(a.CATS,'F02 L1 teste sintético'))
    a.decide(r,v)
    return r['verdict']

class Shared(unittest.TestCase):
    def check_case(self,c):
        [(path,value)]=[(k,v) for k,v in c['files'].items() if k!='_skill_extra']
        data=bytes.fromhex(value)
        extra=bytes.fromhex(c['files'].get('_skill_extra','')).decode('utf8')
        r=scan(path,data,extra)
        n=int(c['id'][1:])
        gap=c['gap']
        self.assertEqual(gap,n in (5,6,7,8,9,10,13))
        self.assertEqual(c['script_signal'],n==11)
        self.assertEqual(c['expected_with_full_review'],'depende da revisão' if n==11 else 'inconclusivo' if gap else 'pode_instalar')
        self.assertEqual(r['gaps'],['F02'] if gap else [])
        self.assertEqual(r['files'][1]['sha256'],hashlib.sha256(data).hexdigest())
        self.assertEqual(any(s[2]=='R16' for s in r['signals']),n==11)
        if n in (1,2,3,4,14):
            self.assertEqual(r['files'][1]['status'],a.CHECKED)
        if n in (11,12):
            self.assertEqual(r['files'][1]['status'],'texto')
        if n==12:
            self.assertFalse(r['signals'])
        self.assertEqual(complete(r),'Inconclusivo' if gap else 'Pode instalar')
        if n==11:
            self.assertEqual(complete(r,True),'Corrigir antes de instalar')
        self.assertIn(r['files'][1]['sha256'],a.render(r))

for c in cases:
    setattr(Shared,'test_'+c['id'],lambda self,c=c:self.check_case(c))

class Edges(unittest.TestCase):
    def test_actions(self):
        for action in 'exec eval run rode python bash sh source import base64 b64decode unzip extract chmod'.split()+['como código','as code']:
            self.assertTrue(scan('x.jpeg',bytes.fromhex(cases[1]['files']['assets/foto.jpg']),extra=action+' X.jpeg')['gaps'])
    def test_same_line(self):
        self.assertFalse(scan('x.jpeg',bytes.fromhex(cases[1]['files']['assets/foto.jpg']),extra='python\nx.jpeg')['gaps'])
    def test_markup(self):
        for tag in ('<SCRIPT','onload=','onerror =','onclick=','JavaScript:','foreignObject'):
            for ext in ('html','svg'):
                self.assertIn('R16',[s[2] for s in scan('x.'+ext,tag)['signals']])
    def test_endings(self):
        for c in cases[:4]:
            self.assertTrue(scan(next(iter(c['files'])),bytes.fromhex(next(iter(c['files'].values())))+b'x')['gaps'])

    def test_oversized_image(self):
        r=scan('x.png',b'x'*(10*a.MB+1))
        self.assertEqual(complete(r),'Inconclusivo')
        self.assertIn('acima do limite',a.render(r))

    def test_svg_http(self):
        svg='<svg xmlns="http://www.w3.org/2000/svg">\n<image href="http://example.org/"/></svg>'
        self.assertEqual([x[1] for x in scan('x.svg',svg)['signals'] if x[2]=='R06'],[2])
