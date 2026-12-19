from pathlib import Path
import zipfile, hashlib
base=Path(__file__).resolve().parent
out=base/'skill-trust-score-chatgpt-2.2.0-gpt.1.zip'
with zipfile.ZipFile(out,'w') as z:
    for name in ['SKILL.md','LICENSE','scripts/audit.py','scripts/rules.json','scripts/scoring.json','scripts/report.html']:
        path='skill-trust-score/'+name
        z.writestr(zipfile.ZipInfo(path),(base/path).read_bytes(),compress_type=8)
print(hashlib.sha256(out.read_bytes()).hexdigest(),out.name)
