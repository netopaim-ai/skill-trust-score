"""Skill Trust Score. Offline ZIP inspection, no extraction."""
import argparse, hashlib, html, json, re, stat, struct, unicodedata, zipfile, io
from pathlib import Path

ROOT = Path(__file__).resolve().parent
CONFIG = json.loads((ROOT/'scoring.json').read_text('utf8'))
CATS = CONFIG['categories']
RULES = [(k,c,title,re.compile(pattern,re.I)) for k,c,title,pattern in
         json.loads((ROOT/'rules.json').read_text('utf8'))['rules']]
MB = 1024**2

def check(ok):
    if not ok:
        raise ValueError('Entrada inválida ou limite excedido')

import ast

def calls(text):
    if len(text)>512*1024:
        raise ValueError()
    tree=ast.parse(text)
    aliases={}
    for node in ast.walk(tree):
        if isinstance(node,(ast.Import,ast.ImportFrom)):
            for item in node.names:
                aliases[item.asname or item.name]=(node.module+'.' if getattr(node,'module',None) else '')+item.name
    risks={'eval':'C5','exec':'C5','os.system':'C5','subprocess.run':'C5','subprocess.Popen':'C5','shutil.rmtree':'C4','os.remove':'C4','requests.post':'C2','urllib.request.urlopen':'C2','socket.create_connection':'C2'}
    seen=set()
    for n in ast.walk(tree):
        if not isinstance(n,ast.Call):
            continue
        f=n.func
        suffix=''
        while isinstance(f,ast.Attribute) and len(suffix)<100:
            suffix='.'+f.attr+suffix
            f=f.value
        if isinstance(f,ast.Name):
            name=aliases.get(f.id,f.id)+suffix
            if name in risks and name not in seen:
                seen.add(name)
                yield n.lineno,risks[name],name

IMAGE_EXTS = ('.png','.jpg','.jpeg','.webp','.gif')
BINARY_EXTS = tuple('.'+x for x in (
    'exe dll so dylib com bin dat obj o a lib wasm pyc pyo pyd class jar dmg msi apk deb rpm '
    'zip gz tar 7z rar xz bz2 zst cab iso tgz whl pdf doc docx ppt pptx xls xlsx '
    'ttf otf woff woff2 eot ttc mp3 wav flac ogg aac m4a mp4 mov avi webm mkv '
    'db sqlite sqlite3 mdb db3 bmp ico tif tiff avif heic psd').split())
ACTION = re.compile(
    r'\b(?:exec(?:ute|utar?|ução)?|eval|run|rod(?:ar|e|a)|python(?:w|[23](?:\.\d+)?)?|'
    r'bash|sh|source|import(?:ar|e)?|base64|b64decode|unzip|extract|chmod|'
    r'decode|decodific(?:ar|e)|descompact(?:ar|e)|como\s+c[oó]digo|as\s+code)\b',re.I)
SCRIPT = re.compile(r'<script|(?<![\w:-])on[\w:-]+\s*=|javascript\s*:|foreignObject',re.I)
CHECKED='conferido pelo tipo, conteúdo não lido'

def valid_image(key,data):
    if key.endswith('.png'):
        return data.startswith(b'\x89PNG\r\n\x1a\n') and data.endswith(b'IEND\xae\x42\x60\x82')
    if key.endswith(('.jpeg','.jpg')):
        return data.startswith(b'\xff\xd8\xff') and data.endswith(b'\xff\xd9')
    if key.endswith('.gif'):
        return data.startswith((b'GIF87a',b'GIF89a')) and data.endswith(b';')
    return (len(data)>=12 and data[:4]==b'RIFF' and data[8:12]==b'WEBP'
            and int.from_bytes(data[4:8],'little')+8==len(data))

def referenced(lines,basename):
    pattern=re.compile(r'(?<![\w.-])'+re.escape(basename)+r'(?![\w.-])')
    return any(basename in line and pattern.search(line) for line in lines)

def inspect(path,advisories=None):
    inventory={}
    images=[]
    actions=[]
    pins=set()
    manifests=0
    with path.open('rb') as f:
        raw = f.read(51*MB)
    check(len(raw)<=50*MB and raw[-22:-18]==b'PK\x05\x06')
    count,size,offset = struct.unpack_from('<HII',raw,len(raw)-12)
    check(0<count<=500 and size<=MB and offset+size==len(raw)-22)
    report = dict(version=CONFIG['version'],sha256=hashlib.sha256(raw).hexdigest(),
                  files=[],signals=[],gaps=[],categories=CATS)
    names=set()
    total=skills=0
    with zipfile.ZipFile(io.BytesIO(raw)) as z:
        check(len(z.infolist())==count)
        for entry in z.infolist():
            name=unicodedata.normalize('NFKC',entry.orig_filename).casefold()
            parts=name.removesuffix('/').split('/')
            key='/'.join(parts)
            check(key not in names and not re.search(r'[:\\\x00-\x1f]',name))
            check(all(x not in ('','.','..') and not x.endswith((' ','.')) for x in parts))
            names.add(key)
            check(not entry.flag_bits & 1 and entry.compress_type in (0,8))
            check(stat.S_IFMT(entry.external_attr>>16) in (0,stat.S_IFREG,stat.S_IFDIR))
            if entry.is_dir():
                check(entry.file_size==0)
                continue
            fid=f'F{len(report["files"])+1:02}'
            if key.endswith(IMAGE_EXTS) and (entry.file_size>10*MB or total+entry.file_size>50*MB):
                report['files'].append(dict(id=fid,bytes=entry.file_size,sha256=None,
                                            status='imagem acima do limite, não lida'))
                report['gaps'].append(fid)
                continue
            total+=entry.file_size
            check(total<=50*MB and entry.file_size<=10*MB)
            with z.open(entry) as f:
                data=f.read(10*MB+1)
            check(len(data)==entry.file_size)
            inventory[key]=hashlib.sha256(data).hexdigest()
            report['files'].append(dict(id=fid,bytes=len(data),sha256=hashlib.sha256(data).hexdigest()))
            record=report['files'][-1]
            if key.endswith(IMAGE_EXTS):
                images.append((record,parts[-1],valid_image(key,data)))
                continue
            try:
                if (key.endswith(BINARY_EXTS) or data.startswith((b'%PDF-',b'MZ\x90',b'PK\x03\x04'))
                        or re.search(rb'[\x00-\x08\x0e-\x1f\x7f]',data)):
                    raise UnicodeError
                text=data.decode('utf-8-sig')
            except UnicodeError:
                record['status']='binário não conferível'
                report['gaps'].append(fid)
                continue
            record['status']='texto'
            for line in text.splitlines():
                if ACTION.search(line):
                    actions.append(unicodedata.normalize('NFKC',line).casefold())
            if key.endswith(('.svg','.html','.htm')):
                match=SCRIPT.search(text)
                if match:
                    report['signals'].append([fid,text.count('\n',0,match.start())+1,
                                              'R16','C5','Script embutido'])
            if entry.filename.split('/')[-1]=='SKILL.md' and text.strip():
                skills+=1
                if not re.match(r'^---\r?\n',text) or not all(re.search('^'+x+r':\s*\S',text,re.M) for x in ('name','description')):
                    report['gaps'].append(fid+' metadados')
            if key.endswith('.py'):
                try:
                    for line,cat,call in calls(text):
                        report['signals'].append([fid,line,'AST',cat,call])
                except (ValueError,SyntaxError,RecursionError,OverflowError):
                    report['gaps'].append(fid+' AST')
            if parts[-1] in ('requirements.txt','package-lock.json'):
                manifests+=1
                try:
                    if parts[-1]=='requirements.txt':
                        for line in text.splitlines():
                            line=line.partition('#')[0].strip()
                            if not line:
                                continue
                            m=re.fullmatch(r'([\w.-]+)==([\w.+-]+)',line)
                            if not m:
                                report['gaps'].append(fid+' pin parcial')
                                break
                            pins.add(('PyPI',m[1].lower(),m[2]))
                    else:
                        for loc,record in json.loads(text)['packages'].items():
                            if loc:
                                pins.add(('npm',loc.split('node_modules/')[-1],record['version']))
                except (KeyError,ValueError,TypeError,AttributeError,RecursionError):
                    report['gaps'].append(fid+' manifesto')
            for k,c,title,rx in RULES:
                target=text
                if k=='R06' and key.endswith(('.svg','.html','.htm')):
                    # The standard SVG namespace identifies a vocabulary, not a request.
                    target=re.sub(r"""(\sxmlns(?::[\w.-]+)?\s*=\s*['"])http://www\.w3\.org/2000/svg(?=['"])""",
                                  r'\1SVG_NAMESPACE',text)
                m=rx.search(target)
                if m:
                    report['signals'].append([fid,target.count('\n',0,m.start())+1,k,c,title])
    for record,basename,valid in images:
        if valid and not referenced(actions,basename):
            record['status']=CHECKED
        else:
            record['status']='imagem inválida' if not valid else 'referência como código'
            report['gaps'].append(record['id'])
    if skills!=1:
        report['gaps'].append('Esperado um SKILL.md legível')
    hits=[]
    for item in advisories or []:
        eco=item['ecosystem']
        name=item['name'].lower() if eco=='PyPI' else item['name']
        if (eco,name,item['version']) in pins:
            check(re.fullmatch('[A-Za-z0-9_.-]{1,100}',item['id']))
            hits.append(item['id'])
    report['dependencies']=dict(manifests=manifests,pins=len(pins),matches=hits,source='local' if advisories else 'NV')
    report['_inventory']=inventory
    report["locations"]=len({(x[0],x[1],x[3]) for x in report["signals"]})
    return report

def compare(r,old):
    a,b=old['_inventory'],r['_inventory']
    return dict(added=len(b.keys()-a.keys()),removed=len(a.keys()-b.keys()),
                modified=sum(a[k]!=b[k] for k in a.keys() & b.keys()),
                previous_sha256=old['sha256'],previous_gaps=old['gaps'],
                new_rules=sorted({x[2] for x in r['signals']}-{x[2] for x in old['signals']}))

def template(r):
    return dict(sha256=r['sha256'],reviewed=False,critical=None,
                scores=dict.fromkeys(CATS),evidence=dict.fromkeys(CATS,''))
    
def decide(r,v):
    s=v['scores']
    check(v['sha256']==r['sha256'] and set(s)==set(CATS))
    check(type(v['reviewed']) is bool and (v['critical'] is None or type(v['critical']) is bool))
    for k,n in s.items():
        if n is not None:
            check(type(n) is int and 1<=n<=5 and isinstance(v['evidence'][k],str) and v['evidence'][k].strip())
    w={k:CATS[k]['weight'] for k in s if s[k]!=None}
    d=sum(w.values())
    a=sum(w[k]*s[k] for k in w)
    major=[k for k in CATS if CATS[k]['weight']==3]
    if any(s[k]==1 and CATS[k]['block'] for k in s):
        verdict='Não instalar'
    elif 1 in s.values() or v['critical']:
        verdict='Corrigir antes de instalar'
    elif r['gaps'] or not v['reviewed'] or v['critical'] is None or any(
            s[k] is None and (k=="C6" or k in major or CATS[k]['block']) for k in s):
        verdict='Inconclusivo'
    elif a>=CONFIG['minimum']*d and min(s[k] for k in major)>=4:
        verdict='Pode instalar'
    else:
        verdict='Instalar com ressalvas'
    r.update(verdict=verdict,score=((4*a+d)//(2*d))/2 if d else None,
             coverage=len(w),scores=s,weighted_sum=a,weight=d)

def render(r):
    rows=''.join(f'<tr><td>{k} · {c["name"]}</td><td>{c["weight"]}</td><td>{r["scores"][k] or "NV"}</td></tr>' for k,c in CATS.items())
    signals=''.join(f'<li>{f} · L{line} · {k} / {c} — {title}</li>' for f,line,k,c,title in r['signals'])
    return (ROOT/'report.html').read_text('utf8').format(inventory_rows="".join("<p>"+x["id"]+" · "+x["status"]+"<br><code>"+(x["sha256"] or "NV")+"</code></p>" for x in r["files"]),extra=html.escape(json.dumps([r['dependencies'],r.get('diff')],ensure_ascii=False,indent=2)),rows=rows,items=signals or 'Nenhum sinal detectado',
        grade=r['score'] or 'NV',quantity=len(r['files']),missing=html.escape(', '.join(r['gaps'])) or 'Nenhuma registrada',**r)

def main():
    p=argparse.ArgumentParser()
    p.add_argument('zip',type=Path)
    p.add_argument('--out',type=Path,required=True)
    p.add_argument('--review',type=Path)
    p.add_argument('--previous',type=Path)
    p.add_argument('--advisories',type=Path)
    args=p.parse_args()
    try:
        r=inspect(args.zip,json.loads(args.advisories.read_text('utf8')) if args.advisories else None)
        if args.previous:
            r['diff']=compare(r,inspect(args.previous))
        r.pop('_inventory')
        v=template(r)
        decide(r,json.loads(args.review.read_text('utf-8-sig')) if args.review else v)
        page=render(r)
        args.out.mkdir()
        for name,obj in [('report',r),('review',v)]:
            (args.out/(name+'.json')).write_text(json.dumps(obj,ensure_ascii=False,indent=2),'utf8')
        (args.out/'report.html').write_text(page,'utf8')
        print(r['verdict'])
    except Exception:
        p.error('Auditoria inconclusiva. Verifique ZIP, revisão, limites e pasta de saída inédita.')

if __name__=='__main__':
    main()
