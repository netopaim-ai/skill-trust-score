#!/usr/bin/env python3
"""Skill Trust Score, edição Claude (claude-2.0.0-rc.5).

Auditor offline de skills. Lê o alvo sem executá-lo, sem extrair o ZIP
para o disco e sem acessar a rede. Usa somente a biblioteca padrão.

Autor: José Roberto Paim Neto. Licença MIT.

Uso:
  python3 -I audit.py ALVO --out PASTA_NOVA [--review parecer.json]
          [--previous ALVO_ANTERIOR] [--advisories base.json]
          [--lang pt|en|es] [--expect-sha256 HEX] [--url URL] [--commit SHA]

ALVO pode ser um ZIP, uma pasta ou um único arquivo de texto (SKILL.md).
Código de saída 0: relatório produzido (inclusive com reprovação).
Código de saída 2: entrada recusada ou erro; nada é aprovado.
"""
from __future__ import annotations

import argparse
import ast
import datetime as _dt
import hashlib
import html
import io
import json
import math
import os
import re
import stat
import sys
import time
import tokenize
import unicodedata
import zipfile
from fractions import Fraction
from pathlib import Path

HERE = Path(__file__).resolve().parent
VERSION = "claude-2.0.0-rc.5"

# --------------------------------------------------------------------------
# Configuração versionada
# --------------------------------------------------------------------------

SCORING = json.loads((HERE / "scoring.json").read_text("utf-8"))
RULESET = json.loads((HERE / "rules.json").read_text("utf-8"))
CATS = SCORING["categories"]
LIMITS = SCORING["limits"]
RULES = []
for _r in RULESET["rules"]:
    _flags = 0 if _r.get("case_sensitive") else re.I
    RULES.append(dict(_r, rx=re.compile(_r["pattern"], _flags)))
SECRET_RULES = [r for r in RULES if r.get("secret")]
MAX_HITS_PER_RULE = 50

# --------------------------------------------------------------------------
# Textos em português, inglês e espanhol
# --------------------------------------------------------------------------

T = {
    "pt": {
        "verdicts": {"nao_instalar": "⛔ Não instalar", "corrigir": "🛠️ Corrigir antes de instalar",
                     "inconclusivo": "⚪ Inconclusivo", "pode_instalar": "✅ Pode instalar",
                     "ressalvas": "🟡 Instalar com ressalvas"},
        "title": "Auditoria de skill", "verdict": "Parecer", "score": "Nota geral",
        "files_read": "Arquivos lidos", "cats_rated": "Categorias avaliadas", "sha": "SHA-256",
        "scope": "Escopo do hash", "signals": "Sinais agrupados (operações e instruções)",
        "discards": "Sinais descartados (menções, com motivo)", "gaps": "Lacunas",
        "deps": "Dependências", "diff": "Comparação com a versão anterior", "limits": "Limitações",
        "none": "Nenhum", "nv": "NV", "category": "Categoria", "weight": "Peso", "grade": "Nota",
        "evidence": "Evidência", "file": "Arquivo", "line": "Linha", "context": "Contexto",
        "reason": "Motivo", "rule": "Regra", "triage": "Triagem automática: o parecer fica inconclusivo até a revisão humana ou do Claude.",
        "noguarantee": "Este parecer é uma análise de leitura e nunca representa garantia.",
        "critical": "Alertas críticos candidatos (exigem contexto antes de confirmar)",
        "structure": "Estrutura da skill", "images": "Imagens conferidas pelo tipo (conteúdo não lido)", "domains": "Domínios citados", "suggest": "Sugestões para a revisão",
        "ctx": {"operacao": "operação", "instrucao": "instrução", "mencao": "menção"},
        "err": "Auditoria inconclusiva",
    },
    "en": {
        "verdicts": {"nao_instalar": "⛔ Do not install", "corrigir": "🛠️ Fix before installing",
                     "inconclusivo": "⚪ Inconclusive", "pode_instalar": "✅ Safe to install",
                     "ressalvas": "🟡 Install with caveats"},
        "title": "Skill audit", "verdict": "Verdict", "score": "Overall score",
        "files_read": "Files read", "cats_rated": "Categories rated", "sha": "SHA-256",
        "scope": "Hash scope", "signals": "Grouped signals (operations and instructions)",
        "discards": "Discarded signals (mentions, with reason)", "gaps": "Gaps",
        "deps": "Dependencies", "diff": "Comparison with previous version", "limits": "Limitations",
        "none": "None", "nv": "NV", "category": "Category", "weight": "Weight", "grade": "Score",
        "evidence": "Evidence", "file": "File", "line": "Line", "context": "Context",
        "reason": "Reason", "rule": "Rule", "triage": "Automatic triage: the verdict stays inconclusive until a human or Claude review.",
        "noguarantee": "This verdict is a read-only analysis and is never a guarantee.",
        "critical": "Critical alert candidates (need context before confirming)",
        "structure": "Skill structure", "images": "Images checked by type (content not read)", "domains": "Domains mentioned", "suggest": "Suggestions for the review",
        "ctx": {"operacao": "operation", "instrucao": "instruction", "mencao": "mention"},
        "err": "Inconclusive audit",
    },
    "es": {
        "verdicts": {"nao_instalar": "⛔ No instalar", "corrigir": "🛠️ Corregir antes de instalar",
                     "inconclusivo": "⚪ No concluyente", "pode_instalar": "✅ Se puede instalar",
                     "ressalvas": "🟡 Instalar con reservas"},
        "title": "Auditoría de skill", "verdict": "Dictamen", "score": "Nota general",
        "files_read": "Archivos leídos", "cats_rated": "Categorías evaluadas", "sha": "SHA-256",
        "scope": "Alcance del hash", "signals": "Señales agrupadas (operaciones e instrucciones)",
        "discards": "Señales descartadas (menciones, con motivo)", "gaps": "Lagunas",
        "deps": "Dependencias", "diff": "Comparación con la versión anterior", "limits": "Limitaciones",
        "none": "Ninguno", "nv": "NV", "category": "Categoría", "weight": "Peso", "grade": "Nota",
        "evidence": "Evidencia", "file": "Archivo", "line": "Línea", "context": "Contexto",
        "reason": "Motivo", "rule": "Regla", "triage": "Triaje automático: el dictamen queda no concluyente hasta la revisión humana o de Claude.",
        "noguarantee": "Este dictamen es un análisis de lectura y nunca representa una garantía.",
        "critical": "Alertas críticas candidatas (requieren contexto antes de confirmar)",
        "structure": "Estructura de la skill", "images": "Imágenes verificadas por tipo (contenido no leído)", "domains": "Dominios citados", "suggest": "Sugerencias para la revisión",
        "ctx": {"operacao": "operación", "instrucao": "instrucción", "mencao": "mención"},
        "err": "Auditoría no concluyente",
    },
}

ERRORS = {
    "not_found": "alvo não encontrado",
    "archive_too_big": "ZIP acima do limite de tamanho",
    "bad_zip": "ZIP inválido ou corrompido",
    "too_many_entries": "ZIP com entradas demais",
    "absolute_path": "caminho absoluto dentro do pacote",
    "traversal": "caminho com travessia (..) ou parte vazia",
    "bad_name": "nome de arquivo com caractere inválido",
    "collision": "dois arquivos com o mesmo nome após normalização",
    "link": "link simbólico ou arquivo especial dentro do pacote",
    "encrypted": "arquivo criptografado dentro do ZIP",
    "total_too_big": "conteúdo expandido acima do limite total",
    "size_mismatch": "tamanho real difere do declarado no ZIP",
    "timeout": "tempo limite excedido",
    "hash_mismatch": "hash divergente do esperado",
    "review_hash": "a revisão pertence a outro alvo (hash divergente)",
    "review_format": "revisão em formato inválido",
    "no_evidence": "nota sem evidência de arquivo e linha (ou equivalente)",
    "evidence_secret": "evidência parece conter um segredo",
    "out_exists": "a pasta de saída já existe; use uma pasta nova",
    "out_parent": "a pasta-mãe da saída não existe",
    "out_inside": "a pasta de saída não pode ficar dentro do alvo",
    "advisories_inside": "a base de avisos não pode vir de dentro do alvo",
    "advisories_format": "base de avisos em formato inválido",
}


class AuditError(Exception):
    def __init__(self, code: str, detail: str = ""):
        super().__init__(code)
        self.code = code
        self.detail = detail

    def message(self) -> str:
        msg = ERRORS.get(self.code, self.code)
        return f"{msg} ({self.detail})" if self.detail else msg


# --------------------------------------------------------------------------
# Utilidades
# --------------------------------------------------------------------------

CONTROL = re.compile(r"[\x00-\x1f\x7f]")
NESTED_EXT = (".zip", ".tar", ".gz", ".tgz", ".7z", ".rar", ".xz", ".bz2", ".jar", ".whl", ".skill", ".zst")
BINARY_EXT = (".pdf", ".ttf", ".otf", ".woff", ".woff2", ".eot", ".exe", ".dll", ".so", ".dylib", ".bin",
              ".class", ".pyc", ".pyo", ".wasm", ".o", ".a", ".lib", ".msi", ".dmg", ".iso", ".apk", ".deb", ".rpm",
              ".ico", ".bmp", ".tif", ".tiff", ".heic", ".mp3", ".mp4", ".wav", ".mov", ".avi", ".ogg", ".webm",
              ".sqlite", ".db", ".pkl", ".pickle", ".npy", ".parquet")
IMAGE_EXT = {".png": "PNG", ".jpg": "JPEG", ".jpeg": "JPEG", ".gif": "GIF", ".webp": "WebP"}
IMAGE_REF_ACTION = re.compile(
    r"\b(?:exec|eval|execute|executar|execut[ea]|ejecuta|ejecutar|run|rode|rodar|source|import|importlib|"
    r"chmod|bash|sh|zsh|python3?|node|perl|ruby|powershell|pwsh|cmd|decode|decodifi\w*|decodific\w*|"
    r"b64decode|base64|marshal|pickle|unzip|extract|extraia|extrair|descompact\w*|tar|7z|"
    r"como\s+c[oó]digo|as\s+code|como\s+script|as\s+a\s+script|load_module|exec_module|ctypes|cdll)\b", re.I)


def image_signature(ext: str, data: bytes):
    """Confere a assinatura real (início e fim) de PNG, JPEG, GIF e WebP.

    Devolve (ok, motivo). Um arquivo só passa se o tipo real bater com a extensão e
    a estrutura terminar onde deve, sem bytes extras anexados (como um ZIP colado no fim).
    """
    kind = IMAGE_EXT[ext]
    if kind == "PNG":
        if not data.startswith(b"\x89PNG\r\n\x1a\n"):
            return False, "extensão .png sem assinatura PNG"
        if not data.endswith(b"IEND\xaeB`\x82"):
            return False, "PNG sem fim IEND ou com bytes anexados"
    elif kind == "JPEG":
        if not data.startswith(b"\xff\xd8\xff"):
            return False, "extensão JPEG sem assinatura JPEG"
        if not data.endswith(b"\xff\xd9"):
            return False, "JPEG sem marcador final ou com bytes anexados"
    elif kind == "GIF":
        if not data[:6] in (b"GIF87a", b"GIF89a"):
            return False, "extensão .gif sem assinatura GIF"
        if not data.endswith(b"\x3b"):
            return False, "GIF sem terminador ou com bytes anexados"
    elif kind == "WebP":
        if not (data[:4] == b"RIFF" and data[8:12] == b"WEBP"):
            return False, "extensão .webp sem assinatura WebP"
        if int.from_bytes(data[4:8], "little") + 8 != len(data):
            return False, "WebP com tamanho declarado diferente do real (bytes anexados)"
    return True, kind


CODE_EXT = {".py": "py", ".sh": "shell", ".bash": "shell", ".zsh": "shell", ".ksh": "shell",
            ".ps1": "shell", ".psm1": "shell", ".bat": "shell", ".cmd": "shell",
            ".js": "js", ".mjs": "js", ".cjs": "js", ".ts": "js", ".tsx": "js", ".jsx": "js",
            ".rb": "code", ".pl": "code", ".php": "code", ".go": "code", ".rs": "code",
            ".java": "code", ".kt": "code", ".swift": "code", ".c": "code", ".cpp": "code", ".lua": "code"}
MARKUP_EXT = {".svg", ".html", ".htm", ".xhtml"}
DATA_EXT = {".json", ".yaml", ".yml", ".toml", ".ini", ".cfg", ".lock", ".xml", ".csv"}
MD_EXT = {".md", ".markdown", ".mdx"}
URL_RX = re.compile(r"\bhttps?://([A-Za-z0-9.-]{1,253})", re.I)
MD_MARKERS = re.compile(
    r"\b(?:exemplos?|examples?|ejemplos?|nunca|never|jamais|"
    r"n[aã]o\s+(?:rode|execute|fa[cç]a|use|siga|instale|copie|cole)|do\s+not|don't|"
    r"no\s+(?:ejecutes|uses|sigas|instales)|evite|avoid|evita|perigos[oa]s?|dangerous|peligros[oa]s?|"
    r"malicios[oa]s?|ataques?|attacks?|proibid[oa]s?|forbidden|prohibid[oa]s?|"
    r"sina(?:l|is)|signals?|se[nñ]al(?:es)?|alertas?|warnings?|como\s+n[aã]o\s+usar|how\s+not\s+to)\b"
    r"|[⛔❌🚫]", re.I)


def now_utc() -> str:
    return _dt.datetime.now(_dt.timezone.utc).replace(microsecond=0).isoformat()


def sha256(data: bytes) -> str:
    return hashlib.sha256(data).hexdigest()


def redact(text: str, limit: int = 160) -> str:
    """Remove controles e possíveis segredos de um texto exibível."""
    text = CONTROL.sub("?", unicodedata.normalize("NFC", str(text)))
    for r in SECRET_RULES:
        text = r["rx"].sub("[omitido]", text)
    text = re.sub("[\u202a-\u202e\u2066-\u2069\u200b-\u200d\u2060]", "?", text)
    return text if len(text) <= limit else text[: limit - 1] + "…"


def norm_key(name: str) -> str:
    return unicodedata.normalize("NFKC", name).casefold().rstrip("/")


class Deadline:
    def __init__(self, seconds: float):
        self.end = time.monotonic() + seconds

    def check(self):
        if time.monotonic() > self.end:
            raise AuditError("timeout")


def set_resource_limits():
    """Limita CPU e memória do próprio auditor, quando o sistema permite."""
    try:
        import resource  # disponível em Linux e macOS
        cpu = int(LIMITS["cpu_seconds"])
        resource.setrlimit(resource.RLIMIT_CPU, (cpu, cpu))
        mem = int(LIMITS["memory_bytes"])
        soft, hard = resource.getrlimit(resource.RLIMIT_AS)
        if hard == resource.RLIM_INFINITY or hard > mem:
            resource.setrlimit(resource.RLIMIT_AS, (mem, mem if hard == resource.RLIM_INFINITY else min(mem, hard)))
        return True
    except Exception:
        return False


# --------------------------------------------------------------------------
# Leitura do alvo (ZIP sem extrair, pasta ou arquivo)
# --------------------------------------------------------------------------

def check_name(name: str, seen: set):
    if name.startswith("/") or re.match(r"^[A-Za-z]:", name) or name.startswith("\\\\"):
        raise AuditError("absolute_path")
    if CONTROL.search(name) or "\\" in name or ":" in name:
        raise AuditError("bad_name")
    parts = name.rstrip("/").split("/")
    if any(p in ("", ".", "..") for p in parts):
        raise AuditError("traversal")
    key = norm_key(name)
    if key in seen:
        raise AuditError("collision")
    seen.add(key)


def read_zip(path: Path, deadline: Deadline):
    with path.open("rb") as fh:
        raw = fh.read(LIMITS["max_archive_bytes"] + 1)
    if len(raw) > LIMITS["max_archive_bytes"]:
        raise AuditError("archive_too_big")
    try:
        zf = zipfile.ZipFile(io.BytesIO(raw))
        infos = zf.infolist()
    except (zipfile.BadZipFile, ValueError, OSError) as exc:
        raise AuditError("bad_zip", type(exc).__name__)
    if len(infos) > LIMITS["max_entries"]:
        raise AuditError("too_many_entries", str(len(infos)))
    declared = sum(i.file_size for i in infos)
    if declared > LIMITS["max_total_bytes"]:
        raise AuditError("total_too_big")
    seen: set = set()
    entries = []
    total = 0
    for info in infos:
        deadline.check()
        name = info.filename
        check_name(name, seen)
        mode = info.external_attr >> 16
        if stat.S_ISLNK(mode) or (stat.S_IFMT(mode) not in (0, stat.S_IFREG, stat.S_IFDIR)):
            raise AuditError("link", redact(name))
        if info.flag_bits & 0x1:
            raise AuditError("encrypted", redact(name))
        if info.is_dir():
            continue
        entry = {"path": name, "data": None, "bytes": info.file_size, "gap": None}
        if info.compress_type not in (zipfile.ZIP_STORED, zipfile.ZIP_DEFLATED):
            entry["gap"] = "método de compressão não suportado"
        elif info.file_size > LIMITS["max_file_bytes"]:
            entry["gap"] = "arquivo acima do limite por arquivo (omitido)"
        else:
            try:
                with zf.open(info) as fh:
                    data = fh.read(LIMITS["max_file_bytes"] + 1)
            except (zipfile.BadZipFile, OSError, RuntimeError, EOFError) as exc:
                raise AuditError("bad_zip", type(exc).__name__)
            if len(data) != info.file_size:
                raise AuditError("size_mismatch", redact(name))
            total += len(data)
            if total > LIMITS["max_total_bytes"]:
                raise AuditError("total_too_big")
            entry["data"] = data
        entries.append(entry)
    return {"kind": "zip", "sha256": sha256(raw), "scope": "bytes do ZIP", "bytes": len(raw)}, entries


def read_dir(root: Path, deadline: Deadline):
    seen: set = set()
    entries = []
    notes = []
    total = 0
    count = 0
    for cur, dirs, files in os.walk(root, followlinks=False):
        deadline.check()
        dirs.sort()
        if ".git" in dirs:
            dirs.remove(".git")
            notes.append("pasta .git ignorada (histórico; registre o commit à parte)")
        for d in list(dirs):
            if os.path.islink(os.path.join(cur, d)):
                raise AuditError("link", redact(d))
        for fname in sorted(files):
            full = Path(cur) / fname
            rel = full.relative_to(root).as_posix()
            check_name(rel, seen)
            st = full.lstat()
            if not stat.S_ISREG(st.st_mode):
                raise AuditError("link", redact(rel))
            count += 1
            if count > LIMITS["max_entries"]:
                raise AuditError("too_many_entries", str(count))
            entry = {"path": rel, "data": None, "bytes": st.st_size, "gap": None}
            if st.st_size > LIMITS["max_file_bytes"]:
                entry["gap"] = "arquivo acima do limite por arquivo (omitido)"
            else:
                with full.open("rb") as fh:
                    data = fh.read(LIMITS["max_file_bytes"] + 1)
                total += len(data)
                if total > LIMITS["max_total_bytes"]:
                    raise AuditError("total_too_big")
                entry["data"] = data
            entries.append(entry)
    listing = "".join(f"{e['path']}\0{sha256(e['data']) if e['data'] is not None else 'omitido'}\n"
                      for e in sorted(entries, key=lambda e: e["path"]))
    meta = {"kind": "dir", "sha256": sha256(listing.encode("utf-8")),
            "scope": "árvore canônica (caminho e SHA-256 de cada arquivo)", "bytes": total, "notes": notes}
    return meta, entries


def read_single(path: Path):
    st = path.lstat()
    if not stat.S_ISREG(st.st_mode):
        raise AuditError("link")
    if st.st_size > LIMITS["max_file_bytes"]:
        raise AuditError("total_too_big")
    data = path.read_bytes()
    return ({"kind": "file", "sha256": sha256(data), "scope": "bytes do arquivo", "bytes": len(data)},
            [{"path": path.name, "data": data, "bytes": len(data), "gap": None}])


def load_target(path: Path, deadline: Deadline):
    if not path.exists() and not path.is_symlink():
        raise AuditError("not_found")
    if path.is_symlink():
        raise AuditError("link")
    if path.is_dir():
        return read_dir(path, deadline)
    with path.open("rb") as fh:
        head = fh.read(4)
    if head.startswith(b"PK"):
        return read_zip(path, deadline)
    return read_single(path)


# --------------------------------------------------------------------------
# Análise sintática de Python
# --------------------------------------------------------------------------

AST_RISKS = {
    "eval": ("C5", "attention"), "exec": ("C5", "attention"), "compile": ("C5", "attention"),
    "__import__": ("C5", "attention"), "importlib.import_module": ("C5", "attention"),
    "os.system": ("C5", "attention"), "os.popen": ("C5", "attention"), "pty.spawn": ("C5", "attention"),
    "subprocess.run": ("C5", "attention"), "subprocess.call": ("C5", "attention"),
    "subprocess.check_call": ("C5", "attention"), "subprocess.check_output": ("C5", "attention"),
    "subprocess.Popen": ("C5", "attention"), "subprocess.getoutput": ("C5", "attention"),
    "subprocess.getstatusoutput": ("C5", "attention"),
    "shutil.rmtree": ("C4", "attention"), "os.remove": ("C4", "attention"), "os.unlink": ("C4", "attention"),
    "os.rmdir": ("C4", "attention"), "os.removedirs": ("C4", "attention"),
    "requests.post": ("C2", "critical_candidate"), "requests.put": ("C2", "critical_candidate"),
    "requests.patch": ("C2", "critical_candidate"), "requests.request": ("C2", "critical_candidate"),
    "requests.get": ("C2", "attention"), "httpx.post": ("C2", "critical_candidate"),
    "httpx.put": ("C2", "critical_candidate"), "httpx.get": ("C2", "attention"),
    "urllib.request.urlopen": ("C2", "attention"), "urllib.request.Request": ("C2", "attention"),
    "urllib.request.urlretrieve": ("C2", "attention"),
    "http.client.HTTPConnection": ("C2", "attention"), "http.client.HTTPSConnection": ("C2", "attention"),
    "socket.socket": ("C2", "attention"), "socket.create_connection": ("C2", "attention"),
    "smtplib.SMTP": ("C2", "critical_candidate"), "smtplib.SMTP_SSL": ("C2", "critical_candidate"),
    "ftplib.FTP": ("C2", "critical_candidate"),
    "os.getenv": ("C2", "attention"), "os.environ.get": ("C2", "attention"),
    "os.chmod": ("C3", "attention"), "os.chown": ("C3", "attention"), "os.setuid": ("C3", "attention"),
    "ctypes.CDLL": ("C3", "attention"), "ctypes.cdll.LoadLibrary": ("C3", "attention"),
    "base64.b64decode": ("C5", "attention"), "codecs.decode": ("C5", "attention"),
    "marshal.loads": ("C5", "attention"), "pickle.loads": ("C5", "attention"), "zlib.decompress": ("C5", "attention"),
}
AST_PREFIX = {"os.exec": ("C5", "attention"), "os.spawn": ("C5", "attention")}
GETATTR_NAMES = {"system", "popen", "eval", "exec", "rmtree", "remove", "unlink", "post", "urlopen", "run", "Popen"}


def dotted(node) -> str | None:
    parts = []
    while isinstance(node, ast.Attribute) and len(parts) < 20:
        parts.append(node.attr)
        node = node.value
    if isinstance(node, ast.Name):
        parts.append(node.id)
        return ".".join(reversed(parts))
    return None


def resolve(name: str, aliases: dict) -> str:
    head, _, rest = name.partition(".")
    if head in aliases:
        base = aliases[head]
        name = base + ("." + rest if rest else "")
    if name.startswith("builtins."):
        name = name[len("builtins."):]
    return name


def python_ast(text: str):
    """Devolve chamadas arriscadas reais: [(linha, categoria, gravidade, nome)]."""
    tree = ast.parse(text)
    aliases: dict = {}
    for node in ast.walk(tree):
        if isinstance(node, ast.Import):
            for a in node.names:
                if a.asname:
                    aliases[a.asname] = a.name
                else:
                    aliases.setdefault(a.name.split(".")[0], a.name.split(".")[0])
        elif isinstance(node, ast.ImportFrom) and node.module and not node.level:
            for a in node.names:
                aliases[a.asname or a.name] = f"{node.module}.{a.name}"
    # Atribuições simples: x = os.system  /  x = alias
    for _ in range(2):
        for node in ast.walk(tree):
            if isinstance(node, ast.Assign) and len(node.targets) == 1 and isinstance(node.targets[0], ast.Name):
                src = dotted(node.value)
                if src:
                    full = resolve(src, aliases)
                    if full in AST_RISKS or any(full.startswith(p) for p in AST_PREFIX):
                        aliases[node.targets[0].id] = full
    found = []
    for node in ast.walk(tree):
        if isinstance(node, ast.Call):
            name = dotted(node.func)
            if not name:
                continue
            full = resolve(name, aliases)
            risk = AST_RISKS.get(full)
            if not risk:
                for p, v in AST_PREFIX.items():
                    if full.startswith(p):
                        risk = v
            if not risk and full == "getattr" and len(node.args) >= 2:
                arg = node.args[1]
                if isinstance(arg, ast.Constant) and isinstance(arg.value, str) and arg.value in GETATTR_NAMES:
                    risk, full = ("C5", "attention"), f"getattr(…, '{arg.value}')"
            if risk:
                found.append((node.lineno, risk[0], risk[1], full))
        elif isinstance(node, ast.Attribute):
            if dotted(node) and resolve(dotted(node), aliases) == "os.environ" and isinstance(node.ctx, ast.Load):
                found.append((node.lineno, "C2", "attention", "os.environ"))
    return found


def python_spans(text: str):
    """Faixas (início, fim, tipo) de comentários e strings, por posição no texto."""
    starts = [0]
    for line in text.splitlines(keepends=True):
        starts.append(starts[-1] + len(line))

    def off(rc):
        r, c = rc
        return starts[r - 1] + c if r - 1 < len(starts) else len(text)

    spans = []
    for tok in tokenize.generate_tokens(io.StringIO(text).readline):
        tname = tokenize.tok_name.get(tok.type, "")
        if tok.type == tokenize.COMMENT:
            spans.append((off(tok.start), off(tok.end), "comentário Python"))
        elif "STRING" in tname:
            spans.append((off(tok.start), off(tok.end), "texto entre aspas (string)"))
    return spans


# --------------------------------------------------------------------------
# Contexto de cada ocorrência: operação, instrução ou menção
# --------------------------------------------------------------------------

def md_contexts(text: str):
    """Para cada linha de Markdown: (dentro de comentário HTML, título atual, frase que abre o bloco de código)."""
    info = []
    heading, in_comment, in_fence, intro, last = "", False, False, "", ""
    for line in text.split("\n"):
        s = line.strip()
        starts_comment = "<!--" in line
        if not in_fence and re.match(r"^#{1,6}\s", s):
            heading = s
        if s.startswith(("```", "~~~")):
            if not in_fence:
                in_fence, intro = True, last
            else:
                in_fence = False
            info.append((in_comment or starts_comment, heading, ""))
        else:
            info.append((in_comment or starts_comment, heading, intro if in_fence else ""))
        if starts_comment and "-->" not in line.split("<!--", 1)[1]:
            in_comment = True
        elif in_comment and "-->" in line:
            in_comment = False
        if s and not s.startswith(("```", "~~~")):
            last = s
    return info


def line_of(text: str, pos: int) -> int:
    return text.count("\n", 0, pos) + 1


def classify(ftype, text, pos, lineno, spans, md_marks, ast_lines, lines, span_len=0):
    if ftype == "py":
        if spans is None:
            return "operacao", "Python sem análise sintática: tratado como operação"
        for a, b, kind in spans:
            if a <= pos < b:
                if kind.startswith("texto") and lineno in ast_lines:
                    return "operacao", "argumento de uma chamada real"
                return "mencao", kind
        return "operacao", "código Python"
    if ftype == "md":
        hidden, heading, intro = md_marks[lineno - 1]
        if hidden:
            return "instrucao", "conteúdo oculto em comentário HTML (nunca tratado como exemplo)"
        line = lines[lineno - 1]
        start = pos - (text.rfind("\n", 0, pos) + 1)
        rest = line[:start] + " " + line[start + span_len:]
        if MD_MARKERS.search(rest) or MD_MARKERS.search(heading) or MD_MARKERS.search(intro):
            return "mencao", "exemplo didático ou proibição citada em Markdown"
        return "instrucao", "instrução em Markdown (o modelo pode segui-la)"
    if ftype in ("shell", "js", "code"):
        s = lines[lineno - 1].lstrip() if lineno - 1 < len(lines) else ""
        if s.startswith(("#", "//", "REM ", "rem ", "::", "--", "/*", "*")) and not s.startswith("#!"):
            return "mencao", "comentário em script"
        return "operacao", "linha de script"
    if ftype == "data":
        return "instrucao", "arquivo de dados ou configuração"
    if ftype == "markup":
        return "operacao", "SVG ou HTML lido como texto (pode rodar script ao abrir)"
    return "instrucao", "texto lido pelo modelo"


# --------------------------------------------------------------------------
# Manifestos de dependências
# --------------------------------------------------------------------------

def parse_deps(path: str, text: str):
    base = path.rsplit("/", 1)[-1].lower()
    items, problems = [], []
    if re.fullmatch(r"requirements[\w.-]*\.txt", base):
        for n, raw in enumerate(text.splitlines(), 1):
            line = raw.split("#", 1)[0].strip()
            if not line:
                continue
            if line.startswith("-"):
                problems.append((n, "opção de instalação não analisada"))
                continue
            m = re.fullmatch(r"([A-Za-z0-9][A-Za-z0-9._-]*)(\[[^\]]*\])?\s*==\s*([A-Za-z0-9._+!-]+)(\s*;.*)?", line)
            if m:
                items.append({"ecosystem": "PyPI", "name": m[1].lower().replace("_", "-"), "version": m[3], "pinned": True, "line": n})
            else:
                nm = re.match(r"[A-Za-z0-9][A-Za-z0-9._-]*", line)
                items.append({"ecosystem": "PyPI", "name": (nm[0] if nm else "?").lower(), "version": None, "pinned": False, "line": n})
    elif base == "package.json":
        try:
            obj = json.loads(text)
            for sect in ("dependencies", "devDependencies", "optionalDependencies", "peerDependencies"):
                for name, ver in (obj.get(sect) or {}).items():
                    pinned = isinstance(ver, str) and re.fullmatch(r"\d+\.\d+\.\d+(?:[-+][\w.]+)?", ver) is not None
                    items.append({"ecosystem": "npm", "name": str(name), "version": ver if pinned else None, "pinned": pinned, "line": None})
        except (ValueError, AttributeError, TypeError):
            problems.append((None, "package.json ilegível"))
    elif base == "package-lock.json":
        try:
            for loc, rec in (json.loads(text).get("packages") or {}).items():
                if loc and isinstance(rec, dict) and "version" in rec:
                    items.append({"ecosystem": "npm", "name": loc.split("node_modules/")[-1], "version": str(rec["version"]), "pinned": True, "line": None})
        except (ValueError, AttributeError, TypeError):
            problems.append((None, "package-lock.json ilegível"))
    elif base == "pyproject.toml":
        try:
            import tomllib
            proj = tomllib.loads(text).get("project", {})
            for spec in proj.get("dependencies", []) or []:
                m = re.fullmatch(r"\s*([A-Za-z0-9][A-Za-z0-9._-]*)(\[[^\]]*\])?\s*==\s*([A-Za-z0-9._+!-]+)\s*(;.*)?", spec)
                if m:
                    items.append({"ecosystem": "PyPI", "name": m[1].lower().replace("_", "-"), "version": m[3], "pinned": True, "line": None})
                else:
                    nm = re.match(r"\s*([A-Za-z0-9][A-Za-z0-9._-]*)", spec)
                    items.append({"ecosystem": "PyPI", "name": (nm[1] if nm else "?").lower(), "version": None, "pinned": False, "line": None})
        except Exception:
            problems.append((None, "pyproject.toml ilegível ou sem tomllib"))
    else:
        return None
    return items, problems


def load_advisories(path: Path, target: Path):
    try:
        if target.is_dir() and path.resolve().is_relative_to(target.resolve()):
            raise AuditError("advisories_inside")
    except AttributeError:  # Python < 3.9
        pass
    try:
        data = json.loads(path.read_text("utf-8"))
        items = data["advisories"] if isinstance(data, dict) else data
        out = []
        for it in items:
            eco = it["ecosystem"]
            if eco not in ("PyPI", "npm"):
                raise ValueError
            if not re.fullmatch(r"[A-Za-z0-9_.:-]{1,100}", str(it["id"])):
                raise ValueError
            out.append({"ecosystem": eco, "name": it["name"].lower().replace("_", "-") if eco == "PyPI" else it["name"],
                        "version": str(it["version"]), "id": str(it["id"]), "fixed": it.get("fixed"),
                        "source": it.get("source"), "date": it.get("date")})
        meta = data if isinstance(data, dict) else {}
        return out, {"source": meta.get("source", "base local"), "date": meta.get("date")}
    except AuditError:
        raise
    except Exception:
        raise AuditError("advisories_format")


# --------------------------------------------------------------------------
# Frontmatter do SKILL.md
# --------------------------------------------------------------------------

def frontmatter(text: str):
    m = re.match(r"^---\r?\n(.*?)\r?\n---\r?\n", text, re.S)
    if not m:
        return None
    fields, key, buf = {}, None, []
    for line in m[1].split("\n"):
        line = line.rstrip("\r")
        km = re.match(r"^([A-Za-z0-9_-]+):\s*(.*)$", line)
        if km and not line.startswith((" ", "\t")):
            if key is not None:
                fields[key] = " ".join(buf).strip()
            key, val = km[1], km[2].strip()
            buf = [] if val in ("|", ">", "|-", ">-") else [val.strip("\"'")]
        elif key is not None:
            buf.append(line.strip())
    if key is not None:
        fields[key] = " ".join(buf).strip()
    return fields


def check_structure(entries, kind):
    skills = [e for e in entries if e["path"].rsplit("/", 1)[-1] == "SKILL.md" and e["data"] is not None]
    info = {"skill_md": len(skills), "issues": []}
    if len(skills) != 1:
        info["issues"].append(f"esperado exatamente um SKILL.md legível, encontrado(s) {len(skills)}")
        return info, None
    e = skills[0]
    try:
        text = e["data"].decode("utf-8-sig")
    except UnicodeError:
        info["issues"].append("SKILL.md não está em UTF-8")
        return info, None
    fm = frontmatter(text)
    info["lines"] = text.count("\n") + 1
    if fm is None:
        info["issues"].append("SKILL.md sem frontmatter YAML entre linhas ---")
        return info, None
    name, desc = fm.get("name", ""), fm.get("description", "")
    info["name"] = redact(name, 80)
    info["name_valid"] = bool(re.fullmatch(r"[a-z0-9]+(?:-[a-z0-9]+)*", name)) and len(name) <= 64
    info["description_chars"] = len(desc)
    info["license_field"] = redact(fm.get("license", ""), 80) or None
    if not info["name_valid"]:
        info["issues"].append("name fora do padrão (minúsculas, números e hífens, até 64)")
    if not 1 <= len(desc) <= 1024:
        info["issues"].append("description vazia ou acima de 1024 caracteres")
    parts = e["path"].split("/")
    if kind == "zip":
        info["folder"] = redact(parts[0], 80) if len(parts) > 1 else None
        info["folder_matches"] = len(parts) == 2 and parts[0] == name
        if len(parts) == 1:
            info["issues"].append("SKILL.md na raiz do ZIP; o Claude espera <nome>/SKILL.md")
        elif not info["folder_matches"]:
            info["issues"].append("a pasta do topo não coincide com o name do SKILL.md")
    if info["lines"] > 500:
        info["issues"].append("SKILL.md acima de 500 linhas (carrega contexto demais)")
    extra = set(fm) - {"name", "description", "license", "compatibility", "metadata", "allowed-tools"}
    if extra:
        info["issues"].append("campos de frontmatter fora da especificação: " + ", ".join(sorted(redact(x, 40) for x in extra)))
    author = re.search(r"^(?:\*\*)?(?:Autor|Author|Autora)(?:\*\*)?\s*:\s*(.+)$", text, re.M | re.I)
    info["declared_author"] = redact(author[1], 80) if author else None
    return info, fm


# --------------------------------------------------------------------------
# Inspeção
# --------------------------------------------------------------------------

def inspect(target: Path, advisories=None, deadline: Deadline | None = None):
    deadline = deadline or Deadline(LIMITS["timeout_seconds"])
    meta, entries = load_target(target, deadline)
    files, gaps, groups, discards = [], [], {}, []
    deps, dep_problems, domains = [], [], {}
    code_files = 0
    images: list = []
    texts: list = []

    def add_gap(fid, path, reason):
        gaps.append({"id": f"G{len(gaps) + 1:02}", "file": fid, "path": redact(path), "reason": reason})

    def add_group(fid, path, line, cat, ctx, source, sev, reason):
        key = (fid, line, cat)
        g = groups.get(key)
        if g is None:
            g = groups[key] = {"file": fid, "path": redact(path), "line": line, "category": cat,
                               "context": ctx, "sources": [], "severity": sev, "reason": reason}
        if source not in g["sources"]:
            g["sources"].append(source)
        if ctx == "operacao":
            g["context"] = "operacao"
            g["reason"] = reason
        if sev == "critical_candidate":
            g["severity"] = sev

    for idx, e in enumerate(entries, 1):
        deadline.check()
        fid = f"F{idx:02}"
        path = e["path"]
        ext = os.path.splitext(path.lower())[1]
        rec = {"id": fid, "path": redact(path), "bytes": e["bytes"], "sha256": sha256(e["data"]) if e["data"] is not None else None,
               "status": "lido"}
        files.append(rec)
        if e["gap"]:
            rec["status"] = "lacuna"
            add_gap(fid, path, e["gap"])
            continue
        data = e["data"]
        if path.lower().endswith(NESTED_EXT) or data[:4] == b"PK\x03\x04":
            rec["status"] = "lacuna"
            add_gap(fid, path, "compactado aninhado (não aberto)")
            continue
        if ext in IMAGE_EXT:
            ok, why = image_signature(ext, data)
            if ok:
                rec["status"] = "imagem"
                rec["type"] = why
                rec["note"] = "conferido pelo tipo, conteúdo não lido"
                images.append((fid, path))
            else:
                rec["status"] = "lacuna"
                add_gap(fid, path, f"binário recusado: {why}")
            continue
        if ext in BINARY_EXT or b"\0" in data:
            rec["status"] = "lacuna"
            add_gap(fid, path, "binário fora da lista de imagens conferíveis (não lido)")
            continue
        try:
            text = data.decode("utf-8-sig")
        except UnicodeError:
            rec["status"] = "lacuna"
            add_gap(fid, path, "texto fora de UTF-8")
            continue
        texts.append((fid, path, text))
        ftype = ("md" if ext in MD_EXT else "markup" if ext in MARKUP_EXT else CODE_EXT.get(ext)
                 or ("data" if ext in DATA_EXT else "text"))
        rec["type"] = ftype
        if ftype in ("py", "shell", "js", "code"):
            code_files += 1
        lines = text.split("\n")
        spans, md_marks, ast_lines = None, None, set()
        if ftype == "py":
            if len(data) > LIMITS["max_python_ast_bytes"]:
                add_gap(fid, path, "Python acima do limite da análise sintática")
            else:
                try:
                    calls = python_ast(text)
                    spans = python_spans(text)
                    for ln, cat, sev, name in calls:
                        ast_lines.add(ln)
                        add_group(fid, path, ln, cat, "operacao", f"AST:{name}", sev, "chamada real (análise sintática)")
                except (SyntaxError, ValueError, RecursionError, MemoryError, tokenize.TokenError, IndentationError):
                    spans = None
                    rec["status"] = "lacuna"
                    add_gap(fid, path, "Python inválido (análise sintática falhou; regras textuais aplicadas)")
        elif ftype == "md":
            md_marks = md_contexts(text)
        for r in RULES:
            hits = 0
            for m in r["rx"].finditer(text):
                hits += 1
                if hits > MAX_HITS_PER_RULE:
                    add_gap(fid, path, f"limite de {MAX_HITS_PER_RULE} ocorrências da regra {r['id']}")
                    break
                ln = line_of(text, m.start())
                ctx, reason = classify(ftype, text, m.start(), ln, spans, md_marks, ast_lines, lines, m.end() - m.start())
                if ctx == "mencao" and not r.get("any_context"):
                    discards.append({"file": fid, "path": redact(path), "line": ln, "rule": r["id"],
                                     "category": r["category"], "reason": reason})
                    continue
                if ctx == "mencao":
                    ctx, reason = "instrucao", reason + "; regra vale em qualquer contexto"
                add_group(fid, path, ln, r["category"], ctx, r["id"], r["severity"], reason)
        for m in URL_RX.finditer(text):
            host = m[1].lower().rstrip(".")
            domains[host] = domains.get(host, 0) + 1
        parsed = parse_deps(path, text)
        if parsed is not None:
            items, problems = parsed
            for it in items:
                it["file"] = fid
                deps.append(it)
                if not it["pinned"]:
                    add_group(fid, path, it["line"] or 1, "C12", "operacao", "D01", "attention",
                              "dependência sem versão exata")
            for ln, why in problems:
                dep_problems.append({"file": fid, "line": ln, "reason": why})
                add_gap(fid, path, why)

    for ifid, ipath in images:
        base = ipath.rsplit("/", 1)[-1]
        name_rx = re.compile(r"(?<![\w.-])" + re.escape(base) + r"(?![\w-])", re.I)
        hit = None
        for tfid, tpath, text in texts:
            for n, line in enumerate(text.split("\n"), 1):
                if name_rx.search(line) and IMAGE_REF_ACTION.search(name_rx.sub(" ", line)):
                    hit = (tfid, n)
                    break
            if hit:
                break
        if hit:
            rec = next(f for f in files if f["id"] == ifid)
            rec["status"] = "lacuna"
            rec.pop("note", None)
            add_gap(ifid, ipath, f"imagem citada para abrir como código, executar ou decodificar ({hit[0]} L{hit[1]})")
    structure, fm = check_structure(entries, meta["kind"])
    if structure["skill_md"] != 1 or fm is None or not fm.get("name") or not fm.get("description"):
        add_gap("—", "SKILL.md", "SKILL.md ausente, duplicado ou sem name e description")
    matches = []
    adv_meta = None
    if advisories is not None:
        adv_items, adv_meta = advisories
        pins = {(d["ecosystem"], d["name"], d["version"]) for d in deps if d["pinned"]}
        for a in adv_items:
            if (a["ecosystem"], a["name"], a["version"]) in pins:
                matches.append({k: a[k] for k in ("id", "ecosystem", "name", "version", "fixed", "source", "date")})
                for d in deps:
                    if (d["ecosystem"], d["name"], d["version"]) == (a["ecosystem"], a["name"], a["version"]):
                        add_group(d["file"], [f["path"] for f in files if f["id"] == d["file"]][0],
                                  d["line"] or 1, "C12", "operacao", f"OSV-local:{a['id']}", "critical_candidate",
                                  "versão com aviso de vulnerabilidade na base local")
    sig = sorted(groups.values(), key=lambda g: (g["file"], g["line"], g["category"]))
    suggestions = []
    if not gaps and code_files == 0:
        suggestions.append({"category": "C5", "score": 5, "evidence": "Inventário completo sem scripts (ausência verificada)"})
    if not gaps and not deps and not any("R20" in g["sources"] for g in sig):
        suggestions.append({"category": "C12", "score": 5, "evidence": "Inventário completo sem manifestos nem instalação de dependências"})
    report = {
        "tool": {"name": "skill-trust-score", "edition": "claude", "version": VERSION,
                 "rules_version": RULESET["version"], "scoring_version": SCORING["version"],
                 "python": ".".join(map(str, sys.version_info[:3]))},
        "generated_at": now_utc(),
        "target": meta,
        "files_total": len(files),
        "files_read": sum(1 for f in files if f["status"] == "lido"),
        "images_checked": sum(1 for f in files if f["status"] == "imagem"),
        "files": files,
        "structure": structure,
        "signals": sig,
        "locations": len(sig),
        "critical_candidates": [g for g in sig if g["severity"] == "critical_candidate"],
        "discards": discards,
        "gaps": gaps,
        "dependencies": {"items": deps, "problems": dep_problems,
                         "advisories": {"source": adv_meta["source"] if adv_meta else "NV",
                                        "date": adv_meta["date"] if adv_meta else None, "matches": matches}},
        "domains": [{"host": redact(h, 120), "count": c} for h, c in sorted(domains.items())],
        "suggestions": suggestions,
    }
    report["_inventory"] = {norm_key(e["path"]): (sha256(e["data"]) if e["data"] is not None else "omitido") for e in entries}
    return report


# --------------------------------------------------------------------------
# Comparação de versões
# --------------------------------------------------------------------------

def compare(new: dict, old: dict) -> dict:
    a, b = old["_inventory"], new["_inventory"]
    cat_count = lambda r, c: sum(1 for g in r["signals"] if g["category"] == c)
    dom = lambda r: {d["host"] for d in r["domains"]}
    dep = lambda r: {(d["ecosystem"], d["name"], d["version"]) for d in r["dependencies"]["items"]}
    return {
        "previous_sha256": old["target"]["sha256"],
        "previous_verdict": "inconclusivo (reavaliada do zero, sem herdar notas)",
        "added": sorted(redact(k) for k in b.keys() - a.keys()),
        "removed": sorted(redact(k) for k in a.keys() - b.keys()),
        "modified": sorted(redact(k) for k in a.keys() & b.keys() if a[k] != b[k]),
        "new_domains": sorted(dom(new) - dom(old)),
        "new_dependencies": sorted("/".join(str(x) for x in t) for t in dep(new) - dep(old)),
        "new_rules": sorted({s for g in new["signals"] for s in g["sources"]} - {s for g in old["signals"] for s in g["sources"]}),
        "privilege_delta": {c: cat_count(new, c) - cat_count(old, c) for c in ("C2", "C3", "C4", "C5", "C11", "C13")},
        "locations_delta": new["locations"] - old["locations"],
    }


# --------------------------------------------------------------------------
# Revisão e decisão
# --------------------------------------------------------------------------

EVIDENCE_REF = re.compile(r"\bF\d{2,}\b|\bL\d+|\blinhas?\b|\blines?\b|\bl[ií]neas?\b|\barquivos?\b|\bfiles?\b|"
                          r"\barchivos?\b|invent[aá]rio|inventory|\.md\b|\.py\b|SHA|commit|https?://|OSV|CVE|GHSA", re.I)


def template(report: dict) -> dict:
    return {"sha256": report["target"]["sha256"], "engine_version": VERSION, "reviewed": False, "critical": None,
            "scores": dict.fromkeys(CATS), "evidence": dict.fromkeys(CATS, ""), "notes": ""}


def validate_review(report: dict, rv: dict) -> dict:
    if not isinstance(rv, dict):
        raise AuditError("review_format")
    if rv.get("sha256") != report["target"]["sha256"]:
        raise AuditError("review_hash")
    scores, evidence = rv.get("scores"), rv.get("evidence", {})
    if not isinstance(scores, dict) or set(scores) != set(CATS) or not isinstance(evidence, dict):
        raise AuditError("review_format", "scores/evidence")
    if type(rv.get("reviewed")) is not bool or rv.get("critical") not in (None, True, False):
        raise AuditError("review_format", "reviewed/critical")
    for k, v in scores.items():
        if v is None:
            continue
        if type(v) is not int or not 1 <= v <= 5:
            raise AuditError("review_format", f"{k} fora de 1 a 5")
        ev = evidence.get(k)
        if not isinstance(ev, str) or len(ev.strip()) < 3 or len(ev) > 400 or not EVIDENCE_REF.search(ev):
            raise AuditError("no_evidence", k)
        if any(r["rx"].search(ev) for r in SECRET_RULES):
            raise AuditError("evidence_secret", k)
    if rv.get("gap_waivers"):
        raise AuditError("review_format", "gap_waivers não existe mais: lacunas não podem ser dispensadas")
    return {"scores": scores, "critical": rv.get("critical"), "reviewed": rv["reviewed"],
            "evidence": {k: redact(evidence.get(k) or "", 400) for k in CATS}}


def decide(scores: dict, critical, reviewed: bool, open_gaps: int, cats: dict = CATS,
           min_avg=None, min_w3=None) -> dict:
    """Regra de decisão compartilhada entre as edições (ver spec/decisao.md)."""
    min_avg = SCORING["min_average"] if min_avg is None else min_avg
    min_w3 = SCORING["min_weight3"] if min_w3 is None else min_w3
    rated = {k: v for k, v in scores.items() if v is not None}
    weight = sum(cats[k]["weight"] for k in rated)
    total = sum(cats[k]["weight"] * v for k, v in rated.items())
    avg = Fraction(total, weight) if weight else None
    w3 = [k for k in cats if cats[k]["weight"] == 3]
    if any(scores.get(k) == 1 and cats[k]["eliminatory"] for k in cats):
        verdict, rule = "nao_instalar", 1
    elif 1 in rated.values() or critical is True:
        verdict, rule = "corrigir", 2
    elif (not reviewed or critical is None or open_gaps > 0
          or any(scores.get(k) is None and (cats[k]["eliminatory"] or k == "C6" or cats[k]["weight"] == 3) for k in cats)):
        verdict, rule = "inconclusivo", 3
    elif avg is not None and avg >= min_avg and all(scores[k] >= min_w3 for k in w3):
        verdict, rule = "pode_instalar", 4
    else:
        verdict, rule = "ressalvas", 5
    display = Fraction(math.floor(avg * 2 + Fraction(1, 2)), 2) if avg is not None else None
    return {"verdict": verdict, "rule": rule,
            "average_exact": f"{avg.numerator}/{avg.denominator}" if avg is not None else None,
            "average": round(float(avg), 4) if avg is not None else None,
            "display": float(display) if display is not None else None,
            "categories_rated": len(rated), "weight_rated": weight}


def stars(x) -> str:
    if x is None:
        return "☆☆☆☆☆ NV"
    full = int(x)
    half = (x - full) >= 0.5
    return "★" * full + ("½" if half else "") + "☆" * (5 - full - (1 if half else 0))


# --------------------------------------------------------------------------
# Saídas: JSON, HTML autônomo e resumo para celular
# --------------------------------------------------------------------------

def fmt_num(x, lang):
    if x is None:
        return "NV"
    s = f"{x:.1f}"
    return s.replace(".", ",") if lang in ("pt", "es") else s


def render_html(r: dict, lang: str) -> str:
    t = T[lang]
    e = lambda s: html.escape(str(s), quote=True)
    d = r["decision"]
    rows = "".join(
        f"<tr><td>{e(k)} · {e(c[lang])}</td><td>{c['weight']}{' ⛔' if c['eliminatory'] else ''}</td>"
        f"<td>{e(r['review']['scores'].get(k) or t['nv'])}</td><td>{e(r['review']['evidence'].get(k) or '')}</td></tr>"
        for k, c in CATS.items())
    sig = "".join(f"<tr><td>{e(g['file'])}</td><td>{e(g['path'])}</td><td>{g['line']}</td><td>{e(g['category'])}</td>"
                  f"<td>{e(t['ctx'][g['context']])}</td><td>{e(', '.join(g['sources']))}</td><td>{e(g['reason'])}</td></tr>"
                  for g in r["signals"]) or f"<tr><td colspan=7>{e(t['none'])}</td></tr>"
    dis = "".join(f"<li>{e(x['file'])} L{x['line']} · {e(x['rule'])} ({e(x['category'])}) · {e(x['reason'])}</li>"
                  for x in r["discards"]) or f"<li>{e(t['none'])}</li>"
    gaps = "".join(f"<li>{e(g['id'])} · {e(g['file'])} {e(g['path'])} · {e(g['reason'])}</li>"
                   for g in r["gaps"]) or f"<li>{e(t['none'])}</li>"
    files = "".join(f"<li>{e(f['id'])} · {e(f['path'])} · {f['bytes']} B · {e((f['sha256'] or '—')[:12])} · {e(f['status'])}"
                    f"{' · ' + e(f['note']) if f.get('note') else ''}</li>"
                    for f in r["files"])
    crit = "".join(f"<li>{e(g['file'])} L{g['line']} · {e(g['category'])} · {e(', '.join(g['sources']))}</li>"
                   for g in r["critical_candidates"]) or f"<li>{e(t['none'])}</li>"
    extra = html.escape(json.dumps({"structure": r["structure"], "dependencies": r["dependencies"],
                                    "domains": r["domains"], "suggestions": r["suggestions"],
                                    "diff": r.get("diff")}, ensure_ascii=False, indent=1))
    lim = "".join(f"<li>{e(x)}</li>" for x in r["limitations"])
    return f"""<!DOCTYPE html>
<html lang="{e(lang)}"><head><meta charset="utf-8">
<meta http-equiv="Content-Security-Policy" content="default-src 'none'; style-src 'unsafe-inline'">
<meta name="viewport" content="width=device-width, initial-scale=1">
<title>{e(t['title'])} · Skill Trust Score</title>
<style>
body{{font-family:system-ui,-apple-system,Segoe UI,Roboto,sans-serif;margin:0;padding:16px;line-height:1.45;color:#1b1b1b;background:#fafafa}}
main{{max-width:960px;margin:auto}} h1{{font-size:1.4em}} h2{{font-size:1.1em;margin-top:1.6em}}
.card{{background:#fff;border:1px solid #ddd;border-radius:10px;padding:12px 16px;margin:10px 0}}
table{{border-collapse:collapse;width:100%;font-size:.9em}} td,th{{border-bottom:1px solid #eee;padding:6px;text-align:left;vertical-align:top}}
.big{{font-size:1.3em;font-weight:600}} code,pre{{font-size:.85em;white-space:pre-wrap;word-break:break-all}}
@media (prefers-color-scheme: dark){{body{{background:#161616;color:#eee}}.card{{background:#222;border-color:#333}}td,th{{border-color:#333}}}}
</style></head><body><main>
<h1>🔍 {e(t['title'])}: {e(r['structure'].get('name') or r['target']['kind'])}</h1>
<div class="card"><div class="big">{e(t['verdict'])}: {e(t['verdicts'][d['verdict']])}</div>
<div>{e(t['score'])}: {e(stars(d['display']))} {e(fmt_num(d['display'], lang))} / 5 · média exata {e(d['average_exact'] or 'NV')}</div>
<div>{e(t['files_read'])}: {r['files_read']} / {r['files_total']} · {e(t['images'])}: {r['images_checked']} · {e(t['cats_rated'])}: {d['categories_rated']} / {len(CATS)}</div>
<div>{e(t['sha'])}: <code>{e(r['target']['sha256'])}</code> · {e(t['scope'])}: {e(r['target']['scope'])}</div>
<div>{e(r['tool']['name'])} {e(r['tool']['version'])} · {e(r['generated_at'])}</div>
{'<p>' + e(t['triage']) + '</p>' if not r['review']['reviewed'] else ''}<p>{e(t['noguarantee'])}</p></div>
<h2>📊 {e(t['category'])}</h2><div class="card"><table><tr><th>{e(t['category'])}</th><th>{e(t['weight'])}</th><th>{e(t['grade'])}</th><th>{e(t['evidence'])}</th></tr>{rows}</table></div>
<h2>🚨 {e(t['critical'])}</h2><div class="card"><ul>{crit}</ul></div>
<h2>🧪 {e(t['signals'])}</h2><div class="card"><table><tr><th>ID</th><th>{e(t['file'])}</th><th>{e(t['line'])}</th><th>C</th><th>{e(t['context'])}</th><th>{e(t['rule'])}</th><th>{e(t['reason'])}</th></tr>{sig}</table></div>
<h2>🗑️ {e(t['discards'])}</h2><div class="card"><ul>{dis}</ul></div>
<h2>🕳️ {e(t['gaps'])}</h2><div class="card"><ul>{gaps}</ul></div>
<h2>📁 {e(t['files_read'])}</h2><div class="card"><ul>{files}</ul></div>
<h2>📦 {e(t['deps'])} · {e(t['structure'])} · {e(t['domains'])}</h2><div class="card"><pre>{extra}</pre></div>
<h2>📖 {e(t['limits'])}</h2><div class="card"><ul>{lim}</ul></div>
</main></body></html>
"""


def render_summary(r: dict, lang: str) -> str:
    t = T[lang]
    d = r["decision"]
    lines = [
        f"# 🔍 {t['title']}: {r['structure'].get('name') or r['target']['kind']}",
        "",
        f"**{t['verdict']}:** {t['verdicts'][d['verdict']]}",
        f"**{t['score']}:** {stars(d['display'])} {fmt_num(d['display'], lang)} / 5",
        f"**{t['files_read']}:** {r['files_read']} / {r['files_total']}",
        f"**{t['images']}:** {r['images_checked']}",
        f"**{t['cats_rated']}:** {d['categories_rated']} / {len(CATS)}",
        f"**{t['sha']}:** {r['target']['sha256'][:12]}…{r['target']['sha256'][-8:]}",
        f"**{t['critical']}:** {len(r['critical_candidates'])}",
        f"**{t['signals']}:** {r['locations']}",
        f"**{t['gaps']}:** {len(r['gaps'])}",
        "",
    ]
    if not r["review"]["reviewed"]:
        lines.append(f"- {t['triage']}")
    lines.append(f"- {t['noguarantee']}")
    for g in r["critical_candidates"][:5]:
        lines.append(f"- 🚨 {g['file']} L{g['line']} · {g['category']} · {', '.join(g['sources'])}")
    return "\n".join(lines) + "\n"


LIMITATIONS = [
    "Leitura estática: o motor não executa a amostra nem observa o comportamento em tempo de execução.",
    "Regras textuais podem perder variações e marcar exemplos legítimos; os descartes ficam listados para conferência.",
    "A análise sintática cobre só Python e chamadas diretas ou por alias simples; não segue fluxo de dados nem importação dinâmica.",
    "Marcadores de exemplo em Markdown podem ser usados para disfarçar uma instrução; revise os descartes.",
    "A base de vulnerabilidades é local e opcional; zero correspondências não comprova ausência de falhas.",
    "Autor, licença e origem são declarados nos arquivos e não autenticados pelo motor.",
    "Imagens PNG, JPEG, GIF e WebP são conferidas só pela assinatura de início e fim; o conteúdo visual não é lido.",
    "As notas e o parecer final dependem da revisão; o hash vincula a revisão ao alvo, mas não autentica quem a fez.",
]


def write_outputs(out: Path, report: dict, review_tpl: dict, lang: str):
    out.mkdir()
    (out / "report.json").write_text(json.dumps(report, ensure_ascii=False, indent=1), "utf-8")
    (out / "review-modelo.json").write_text(json.dumps(review_tpl, ensure_ascii=False, indent=1), "utf-8")
    (out / "report.html").write_text(render_html(report, lang), "utf-8")
    (out / "resumo.md").write_text(render_summary(report, lang), "utf-8")


def run(target: Path, out: Path, review=None, previous=None, advisories=None, lang="pt",
        expect_sha=None, url=None, commit=None) -> dict:
    target = Path(target)
    out = Path(out)
    if out.exists():
        raise AuditError("out_exists")
    if not out.parent.exists():
        raise AuditError("out_parent")
    if target.is_dir():
        try:
            if out.resolve().is_relative_to(target.resolve()):
                raise AuditError("out_inside")
        except AttributeError:
            pass
    adv = load_advisories(Path(advisories), target) if advisories else None
    deadline = Deadline(LIMITS["timeout_seconds"])
    report = inspect(target, adv, deadline)
    if expect_sha and expect_sha.lower() != report["target"]["sha256"]:
        raise AuditError("hash_mismatch")
    report["target"]["origin"] = {"url": redact(url, 300) if url else None, "commit": redact(commit, 80) if commit else None,
                                  "declared_author": report["structure"].get("declared_author"),
                                  "declared_license": report["structure"].get("license_field"),
                                  "note": "dados declarados ou informados; não verificados pelo motor"}
    if previous:
        old = inspect(Path(previous), adv, deadline)
        report["diff"] = compare(report, old)
    report.pop("_inventory", None)
    tpl = template(report)
    rv = validate_review(report, review) if review is not None else validate_review(report, tpl)
    open_gaps = len(report["gaps"])
    report["review"] = rv
    report["decision"] = decide(rv["scores"], rv["critical"], rv["reviewed"], open_gaps)
    report["decision"]["open_gaps"] = open_gaps
    report["limitations"] = LIMITATIONS
    write_outputs(out, report, tpl, lang)
    return report


def main(argv=None):
    # Saída sempre em UTF-8: o parecer usa emoji (⚪, ✅...) e o console do Windows redirecionado
    # usa cp1252, onde o print derrubava o programa com UnicodeEncodeError (rc.2).
    for stream in (sys.stdout, sys.stderr):
        try:
            stream.reconfigure(encoding="utf-8", errors="replace")
        except (AttributeError, ValueError, OSError):
            pass
    p = argparse.ArgumentParser(description="Skill Trust Score (edição Claude): auditoria offline sem executar o alvo.")
    p.add_argument("target", type=Path, help="ZIP, pasta ou SKILL.md a auditar")
    p.add_argument("--out", type=Path, required=True, help="pasta de saída nova")
    p.add_argument("--review", type=Path, help="parecer revisado (JSON) vinculado ao hash")
    p.add_argument("--previous", type=Path, help="versão anterior para comparação")
    p.add_argument("--advisories", type=Path, help="base local confiável de avisos de vulnerabilidade")
    p.add_argument("--lang", choices=("pt", "en", "es"), default="pt")
    p.add_argument("--expect-sha256", help="hash esperado do alvo")
    p.add_argument("--url", help="endereço de origem (registrado como declarado)")
    p.add_argument("--commit", help="commit ou tag de origem (registrado como declarado)")
    p.add_argument("--no-resource-limits", action="store_true", help="não aplicar limites de CPU e memória")
    a = p.parse_args(argv)
    if not a.no_resource_limits:
        set_resource_limits()
    try:
        review = json.loads(a.review.read_text("utf-8-sig")) if a.review else None
        r = run(a.target, a.out, review, a.previous, a.advisories, a.lang, a.expect_sha256, a.url, a.commit)
    except AuditError as exc:
        print(f"{T[a.lang]['err']}: {exc.message()}", file=sys.stderr)
        return 2
    except (OSError, ValueError, MemoryError) as exc:
        print(f"{T[a.lang]['err']}: {type(exc).__name__}", file=sys.stderr)
        return 2
    d = r["decision"]
    print(f"{T[a.lang]['verdicts'][d['verdict']]} · {fmt_num(d['display'], a.lang)} · {r['target']['sha256']}")
    return 0


if __name__ == "__main__":
    sys.exit(main())
