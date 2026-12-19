#!/usr/bin/env python3
"""Gera os pacotes da edição Claude em dist/, de forma determinística.

- *-instalar.zip: só a pasta skill-trust-score/ (o que vai para o Claude).
- *-fonte.zip: código-fonte completo (skill, spec, testes, ferramentas e documentação).
- SHA256SUMS.txt: hashes dos pacotes e de cada arquivo instalável.
Versionamento: todo arquivo de distribuição com conteúdo alterado exige nova identificação de versão.
O conteúdo de cada versão congelada fica registrado em VERSIONS.json como manifesto (SHA-256 de cada arquivo,
independente da compressão do ZIP, que muda entre builds de Python). Se o conteúdo mudar numa versão já
congelada, o build recusa (código 2): aumente VERSION aqui e em skill-trust-score/scripts/audit.py.
Rascunho:   python3 -I -B tools/build.py
Congelar:   python3 -I -B tools/build.py --freeze   (registra a versão atual; só uma vez por versão)
Rodar na raiz do código-fonte.
"""
import datetime as dt
import hashlib
import json
import sys
import zipfile
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
VERSION = "claude-v2.0.0-rc.5"
SKILL = "skill-trust-score"
DIST = ROOT / "dist"
EPOCH = (2026, 12, 19, 0, 0, 0)
EXCLUDE_DIRS = {"__pycache__", ".git", "dist", "validacao"}
LEDGER = ROOT / "VERSIONS.json"
LEDGER_NAME = "VERSIONS.json"   # fora do manifesto da fonte, que ele mesmo registra


def files_under(base: Path):
    out = []
    # ordem por caminho em texto (bytes): igual no Windows e no Linux, senão o hash do ZIP muda de sistema para sistema
    for p in sorted(base.rglob("*"), key=lambda q: q.relative_to(base).as_posix()):
        rel = p.relative_to(base)
        if any(part in EXCLUDE_DIRS for part in rel.parts) or p.is_symlink() or not p.is_file():
            continue
        if p.suffix in (".pyc",):
            continue
        out.append(p)
    return out


def write_zip(target: Path, entries):
    with zipfile.ZipFile(target, "w", zipfile.ZIP_DEFLATED, compresslevel=9) as z:
        for arc, src in entries:
            info = zipfile.ZipInfo(arc, EPOCH)
            info.external_attr = 0o100644 << 16
            info.compress_type = zipfile.ZIP_DEFLATED
            z.writestr(info, src.read_bytes())


def sha(p: Path) -> str:
    return hashlib.sha256(p.read_bytes()).hexdigest()


def manifest(entries) -> dict:
    """Manifesto de conteúdo: arquivos e SHA-256 de cada um, sem depender de como o ZIP foi comprimido."""
    lines = sorted(f"{sha(src)}  {arc}" for arc, src in entries)
    return {"files": len(lines), "manifest_sha256": hashlib.sha256("\n".join(lines).encode("utf-8")).hexdigest()}


def current_manifests() -> dict:
    skill_dir = ROOT / SKILL
    inst = [(f"{SKILL}/{p.relative_to(skill_dir).as_posix()}", p) for p in files_under(skill_dir)]
    src = [(p.relative_to(ROOT).as_posix(), p) for p in files_under(ROOT) if p.relative_to(ROOT).as_posix() != LEDGER_NAME]
    return {"installer": manifest(inst), "source": manifest(src)}


def read_ledger() -> dict:
    if LEDGER.exists():
        return json.loads(LEDGER.read_text("utf-8"))
    return {"schema": 1, "note": "Manifestos de conteúdo das versões congeladas. Conteúdo alterado exige nova versão.", "versions": {}}


def version_state(cur: dict) -> str:
    """'congelada' (confere), 'rascunho' (ainda não registrada) ou levanta SystemExit(2) se o conteúdo mudou."""
    rec = read_ledger()["versions"].get(VERSION)
    if rec is None:
        return "rascunho"
    for kind in ("installer", "source"):
        if rec[kind]["manifest_sha256"] != cur[kind]["manifest_sha256"]:
            sys.stderr.write(f"ERRO: {VERSION} está congelada e o conteúdo do pacote '{kind}' mudou "
                             f"(registrado {rec[kind]['manifest_sha256'][:12]}…, atual {cur[kind]['manifest_sha256'][:12]}…). "
                             "Conteúdo alterado exige nova versão: aumente VERSION em tools/build.py e em audit.py.\n")
            raise SystemExit(2)
    return "congelada"


def freeze() -> None:
    cur = current_manifests()
    ledger = read_ledger()
    if VERSION in ledger["versions"]:
        sys.stderr.write(f"ERRO: {VERSION} já está congelada. Aumente a versão para registrar outro conteúdo.\n")
        raise SystemExit(2)
    ledger["versions"][VERSION] = {"frozen": dt.date.today().isoformat(), **cur}
    LEDGER.write_bytes((json.dumps(ledger, ensure_ascii=False, indent=1) + "\n").encode("utf-8"))


def build() -> dict:
    state = version_state(current_manifests())
    DIST.mkdir(exist_ok=True)
    for old in DIST.iterdir():
        if old.is_file():
            old.unlink()
    skill_dir = ROOT / SKILL
    inst = DIST / f"skill-trust-score-{VERSION}-instalar.zip"
    src = DIST / f"skill-trust-score-{VERSION}-fonte.zip"
    inst_files = files_under(skill_dir)
    write_zip(inst, [(f"{SKILL}/{p.relative_to(skill_dir).as_posix()}", p) for p in inst_files])
    top = f"skill-trust-score-{VERSION}"
    write_zip(src, [(f"{top}/{p.relative_to(ROOT).as_posix()}", p) for p in files_under(ROOT)])
    lines = [f"{sha(inst)}  {inst.name}", f"{sha(src)}  {src.name}", ""]
    lines += [f"{sha(p)}  {SKILL}/{p.relative_to(skill_dir).as_posix()}" for p in inst_files]
    (DIST / "SHA256SUMS.txt").write_text("\n".join(lines) + "\n", "utf-8")
    return {"installer": inst, "source": src, "installer_sha256": sha(inst), "source_sha256": sha(src),
            "installer_files": len(inst_files), "version_state": state}


if __name__ == "__main__":
    if "--freeze" in sys.argv[1:]:
        freeze()
    r = build()
    print(f"{VERSION}: {r['version_state']}")
    print(f"{r['installer'].name}  {r['installer_sha256']}")
    print(f"{r['source'].name}  {r['source_sha256']}")
    sys.exit(0)
