#!/usr/bin/env python3
"""Relatório de validação da edição Claude.

Roda os testes, gera os pacotes, confere a estrutura do ZIP de instalação contra
os requisitos documentados do Claude, faz a autoauditoria do ZIP, roda os casos da
v1.3 com as revisões de referência e testa o motor sem rede. Escreve validacao/
com resumo para celular (validacao.md), HTML autônomo e JSON sem dados sensíveis.
Rodar na raiz do código-fonte: python3 -I -B tools/validate.py
"""
import datetime as dt
import html
import json
import platform
import re
import shutil
import subprocess
import sys
import tempfile
import zipfile
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT / "tools"))
sys.path.insert(0, str(ROOT / "skill-trust-score" / "scripts"))
import build  # noqa: E402
import audit  # noqa: E402

OUT = ROOT / "validacao"
SELF_REVIEW = ROOT / "tools" / "autoauditoria-revisao.json"
CASES = {"01-boa-good": ("pode_instalar", 5.0), "02-mediana-medium": ("ressalvas", 3.0),
         "03-problema-bad": ("nao_instalar", 1.0)}
SOURCES = [
    ("Use skills in Claude (Central de Ajuda)", "https://support.claude.com/en/articles/12512180-use-skills-in-claude",
     "Skills exigem execução de código; envio de ZIP com a pasta da skill; falhas comuns: pasta com nome diferente do name, SKILL.md ausente, caracteres inválidos; ativação em Personalizar > Skills."),
    ("Create custom skills (documentação do Claude, cópia de 2026-10-27)", "https://claude.com/docs/skills/how-to",
     "name com minúsculas, números e hífens, até 64, igual à pasta; description até 1.024; ZIP com a pasta no topo; SKILL.md abaixo de 500 linhas; scripts por caminho relativo no chat e ${CLAUDE_SKILL_DIR} no Claude Code; sem credenciais na skill."),
    ("Agent Skills Specification", "https://agentskills.io/specification",
     "Campos opcionais license, compatibility, metadata e allowed-tools; pastas scripts/, references/ e assets/; carga progressiva."),
]


def check(name, ok, detail="", kind="testado"):
    return {"check": name, "ok": bool(ok), "detail": detail, "kind": kind}


def run_tests():
    res = subprocess.run([sys.executable, "-I", "-B", "-X", "utf8", "-m", "unittest", "discover", "-s", "tests", "-v"],
                         cwd=str(ROOT), capture_output=True, encoding="utf-8", errors="replace", timeout=600)
    out = res.stderr + res.stdout
    m = re.search(r"Ran (\d+) tests?", out)
    total = int(m[1]) if m else 0
    fails = len(re.findall(r"^(?:FAIL|ERROR):", out, re.M))
    names = re.findall(r"^(test_\w+) \((?:test_audit\.)?(\w+)", out, re.M)
    return {"total": total, "failed": fails, "passed": total - fails if res.returncode == 0 else total - max(fails, 1),
            "ok": res.returncode == 0, "names": [f"{c}.{t}" for t, c in names]}


def other_pythons():
    res = {}
    for v in ("3.10", "3.11", "3.12"):
        exe = shutil.which(f"python{v}")
        if not exe:
            res[v] = "indisponível"
            continue
        r = subprocess.run([exe, "-I", "-B", "-X", "utf8", "-m", "unittest", "discover", "-s", "tests"], cwd=str(ROOT),
                           capture_output=True, encoding="utf-8", errors="replace", timeout=600)
        m = re.search(r"Ran (\d+) tests?", r.stderr)
        res[v] = f"{'aprovado' if r.returncode == 0 else 'falhou'} ({m[1] if m else '?'} testes)"
    return res


def installer_checks(zpath: Path):
    out = []
    with zipfile.ZipFile(zpath) as z:
        names = z.namelist()
        out.append(check("Todas as entradas começam com skill-trust-score/", all(n.startswith("skill-trust-score/") for n in names)))
        out.append(check("SKILL.md no caminho skill-trust-score/SKILL.md", "skill-trust-score/SKILL.md" in names))
        out.append(check("Sem arquivos de desenvolvimento no instalador",
                         not any(re.search(r"(^|/)(tests|tools|spec|dist|validacao|__pycache__)/|\.pyc$", n) for n in names),
                         f"{len(names)} arquivos"))
        text = z.read("skill-trust-score/SKILL.md").decode("utf-8")
    fm = audit.frontmatter(text) or {}
    name, desc = fm.get("name", ""), fm.get("description", "")
    out.append(check("name válido e igual à pasta", re.fullmatch(r"[a-z0-9]+(-[a-z0-9]+)*", name) and name == "skill-trust-score", name))
    out.append(check("description entre 1 e 1.024 caracteres, sem < ou >", 1 <= len(desc) <= 1024 and not re.search("[<>]", desc), f"{len(desc)} caracteres"))
    out.append(check("Só campos de frontmatter da especificação", set(fm) <= {"name", "description", "license", "compatibility", "metadata", "allowed-tools"}, ", ".join(sorted(fm))))
    out.append(check("SKILL.md abaixo de 500 linhas", text.count("\n") < 500, f"{text.count(chr(10))} linhas"))
    out.append(check("Scripts citados por caminho relativo e ${CLAUDE_SKILL_DIR}", "scripts/audit.py" in text and "${CLAUDE_SKILL_DIR}" in text))
    out.append(check("Arquivos citados no SKILL.md existem", all(f"skill-trust-score/{p}" in names for p in ("scripts/audit.py", "references/rubrica.md", "references/relatorio.md"))))
    return out


def self_audit(zpath: Path, tmp: Path, sha: str):
    tri = audit.run(zpath, tmp / "auto-triagem")
    result = {"triage_verdict": tri["decision"]["verdict"], "signals": tri["locations"], "discards": len(tri["discards"]),
              "gaps": len(tri["gaps"]), "critical_candidates": len(tri["critical_candidates"])}
    if SELF_REVIEW.exists():
        rv = json.loads(SELF_REVIEW.read_text("utf-8"))
        if rv.get("sha256") == sha:
            fin = audit.run(zpath, tmp / "auto-final", review=rv)
            d = fin["decision"]
            result.update(review="vinculada ao hash atual", verdict=d["verdict"], display=d["display"],
                          average_exact=d["average_exact"], scores=fin["review"]["scores"], notes=rv.get("notes", ""))
            shutil.copytree(tmp / "auto-final", OUT / "autoauditoria")
        else:
            result.update(review="pendente: a revisão salva é de outro hash", verdict="inconclusivo")
            shutil.copytree(tmp / "auto-triagem", OUT / "autoauditoria")
    else:
        result.update(review="pendente: sem revisão salva", verdict="inconclusivo")
        shutil.copytree(tmp / "auto-triagem", OUT / "autoauditoria")
    return result


def cases(tmp: Path):
    out = []
    for c, (verdict, display) in CASES.items():
        rv = json.loads((ROOT / "tests" / "revisoes-referencia" / f"{c}.json").read_text("utf-8"))
        r = audit.run(ROOT / "tests" / "casos-v1.3" / c, tmp / f"caso-{c}", review=rv)
        d = r["decision"]
        out.append({"case": c, "expected": [verdict, display], "got": [d["verdict"], d["display"]],
                    "ok": (d["verdict"], d["display"]) == (verdict, display), "signals": r["locations"],
                    "critical_candidates": len(r["critical_candidates"])})
    return out


def binary_cases(tmp: Path):
    spec = json.loads((ROOT / "spec" / "casos-binarios.json").read_text("utf-8"))
    out = []
    for c in spec["cases"]:
        md = spec["skill_md"]
        z = tmp / f"{c['id']}.zip"
        with zipfile.ZipFile(z, "w", zipfile.ZIP_DEFLATED) as zf:
            for name, hx in c["files"].items():
                if name == "_skill_extra":
                    md += bytes.fromhex(hx).decode("utf-8")
                else:
                    zf.writestr(f"demo-skill/{name}", bytes.fromhex(hx))
            zf.writestr("demo-skill/SKILL.md", md)
        r = audit.inspect(z)
        got_gap = bool(r["gaps"])
        got_sig = any("R30" in g["sources"] for g in r["signals"])
        out.append({"case": c["id"], "expected": [c["gap"], c["script_signal"]], "got": [got_gap, got_sig],
                    "ok": (got_gap, got_sig) == (c["gap"], c["script_signal"])})
    return out


def no_network(zpath: Path, tmp: Path):
    if not shutil.which("unshare"):
        return check("Motor sem rede (namespace isolado)", False, "unshare indisponível", "pendente")
    res = subprocess.run(["unshare", "-rn", sys.executable, "-I", "-B", str(ROOT / "skill-trust-score" / "scripts" / "audit.py"),
                          str(zpath), "--out", str(tmp / "sem-rede")], capture_output=True, encoding="utf-8", errors="replace", timeout=120)
    return check("Motor roda sem rede (namespace de rede vazio)", res.returncode == 0, res.stdout.strip()[:60] or res.stderr.strip()[:120])


def render(rep: dict) -> tuple[str, str]:
    v = rep["summary"]
    md = [
        "# ✅ Validação · Skill Trust Score, edição Claude" if v["all_ok"] else "# ⚠️ Validação · Skill Trust Score, edição Claude",
        "",
        f"**Versão:** {rep['version']} ({rep['version_state']})",
        f"**Data:** {rep['generated_at']}",
        f"**ZIP de instalação:** {rep['packages']['installer']}",
        f"**SHA-256:** {rep['packages']['installer_sha256']}",
        f"**Testes automáticos:** {rep['tests']['passed']} de {rep['tests']['total']} aprovados (Python {rep['python']})",
        f"**Outras versões de Python:** " + "; ".join(f"{k}: {v}" for k, v in rep['tests']['other_pythons'].items()),
        f"**Requisitos do pacote:** {v['installer_ok']} de {v['installer_total']} conferidos",
        f"**Casos da v1.3:** {v['cases_ok']} de {len(rep['cases'])} com o mesmo parecer",
        f"**Casos de binários (spec 2):** {v['binary_ok']} de {len(rep['binary_cases'])} com o resultado esperado",
        f"**Autoauditoria:** {audit.T['pt']['verdicts'][rep['self_audit']['verdict']]} ({rep['self_audit']['review']})",
        f"**Sem rede:** {'aprovado' if rep['no_network']['ok'] else 'pendente'}",
        "",
        "## Pendente (não testável aqui)",
    ] + [f"- {p}" for p in rep["pending"]] + ["", "## Limitações"] + [f"- {x}" for x in rep["limitations"]]
    e = lambda s: html.escape(str(s), quote=True)
    rows = "".join(f"<tr><td>{'✅' if c['ok'] else '❌'}</td><td>{e(c['check'])}</td><td>{e(c['detail'])}</td><td>{e(c['kind'])}</td></tr>"
                   for c in rep["installer_checks"] + [rep["no_network"]])
    crow = "".join(f"<tr><td>{'✅' if c['ok'] else '❌'}</td><td>{e(c['case'])}</td><td>{e(c['expected'])}</td><td>{e(c['got'])}</td></tr>" for c in rep["cases"])
    brow = "".join(f"<tr><td>{'✅' if c['ok'] else '❌'}</td><td>{e(c['case'])}</td><td>{e(c['expected'])}</td><td>{e(c['got'])}</td></tr>" for c in rep["binary_cases"])
    trow = "".join(f"<li>{e(n)}</li>" for n in rep["tests"]["names"])
    src = "".join(f"<li>{e(t)}: {e(u)}. {e(n)}</li>" for t, u, n in rep["sources"])
    pend = "".join(f"<li>{e(p)}</li>" for p in rep["pending"])
    lim = "".join(f"<li>{e(p)}</li>" for p in rep["limitations"])
    sa = rep["self_audit"]
    page = f"""<!DOCTYPE html><html lang="pt-BR"><head><meta charset="utf-8">
<meta http-equiv="Content-Security-Policy" content="default-src 'none'; style-src 'unsafe-inline'">
<meta name="viewport" content="width=device-width, initial-scale=1"><title>Validação · Skill Trust Score (Claude)</title>
<style>body{{font-family:system-ui,sans-serif;margin:0;padding:16px;line-height:1.45;background:#fafafa;color:#1b1b1b}}main{{max-width:960px;margin:auto}}
.card{{background:#fff;border:1px solid #ddd;border-radius:10px;padding:12px 16px;margin:10px 0}}table{{border-collapse:collapse;width:100%;font-size:.9em}}
td,th{{border-bottom:1px solid #eee;padding:6px;text-align:left;vertical-align:top}}code{{word-break:break-all}}
@media (prefers-color-scheme: dark){{body{{background:#161616;color:#eee}}.card{{background:#222;border-color:#333}}}}</style></head><body><main>
<h1>{'✅' if v['all_ok'] else '⚠️'} Validação · Skill Trust Score, edição Claude</h1>
<div class="card"><div>Versão: {e(rep['version'])} ({e(rep['version_state'])}) · {e(rep['generated_at'])}</div>
<div>ZIP de instalação: {e(rep['packages']['installer'])}<br>SHA-256: <code>{e(rep['packages']['installer_sha256'])}</code></div>
<div>ZIP de código-fonte: {e(rep['packages']['source'])}<br>SHA-256: <code>{e(rep['packages']['source_sha256'])}</code></div>
<div>Testes: {rep['tests']['passed']} de {rep['tests']['total']} aprovados · Python {e(rep['python'])} · outras versões: {e('; '.join(f"{k}: {v}" for k, v in rep['tests']['other_pythons'].items()))}</div></div>
<h2>Requisitos do pacote e execução</h2><div class="card"><table><tr><th></th><th>Verificação</th><th>Detalhe</th><th>Tipo</th></tr>{rows}</table></div>
<h2>Casos da v1.3 com evidências idênticas</h2><div class="card"><table><tr><th></th><th>Caso</th><th>Esperado</th><th>Obtido</th></tr>{crow}</table></div>
<h2>Casos de binários da spec 2 (lacuna, sinal de script)</h2><div class="card"><table><tr><th></th><th>Caso</th><th>Esperado</th><th>Obtido</th></tr>{brow}</table></div>
<h2>Autoauditoria do ZIP de instalação</h2><div class="card"><p>Triagem: {e(sa['triage_verdict'])}, {sa['signals']} sinais, {sa['discards']} descartes, {sa['gaps']} lacunas. Revisão: {e(sa['review'])}. Parecer: {e(audit.T['pt']['verdicts'][sa['verdict']])} {e(sa.get('display', ''))}</p><p>{e(sa.get('notes', ''))}</p></div>
<h2>Testes automáticos</h2><div class="card"><ul>{trow}</ul></div>
<h2>Pendente</h2><div class="card"><ul>{pend}</ul></div>
<h2>Fontes oficiais consultadas em 2026-12-19</h2><div class="card"><ul>{src}</ul></div>
<h2>Limitações</h2><div class="card"><ul>{lim}</ul></div></main></body></html>
"""
    return "\n".join(md) + "\n", page


def main():
    for stream in (sys.stdout, sys.stderr):  # o resumo usa emoji; o console redirecionado do Windows é cp1252
        try:
            stream.reconfigure(encoding="utf-8", errors="replace")
        except (AttributeError, ValueError, OSError):
            pass
    if OUT.exists():
        shutil.rmtree(OUT)
    OUT.mkdir()
    tests = run_tests()
    tests["other_pythons"] = other_pythons()
    pk = build.build()
    tmp = Path(tempfile.mkdtemp(prefix="sts-val-"))
    try:
        inst = installer_checks(pk["installer"])
        sa = self_audit(pk["installer"], tmp, pk["installer_sha256"])
        cs = cases(tmp)
        bc = binary_cases(tmp)
        nn = no_network(pk["installer"], tmp)
    finally:
        shutil.rmtree(tmp, True)
    rep = {
        "tool": "skill-trust-score", "edition": "claude", "version": audit.VERSION, "version_state": pk["version_state"],
        "generated_at": dt.datetime.now(dt.timezone.utc).replace(microsecond=0).isoformat(),
        "python": ".".join(map(str, sys.version_info[:3])), "platform": sys.platform,
        "packages": {"installer": pk["installer"].name, "installer_sha256": pk["installer_sha256"],
                     "source": pk["source"].name, "source_sha256": pk["source_sha256"], "installer_files": pk["installer_files"]},
        "tests": tests, "installer_checks": inst, "self_audit": sa, "cases": cs, "binary_cases": bc, "no_network": nn,
        "sources": SOURCES,
        "pending": [
            "Importar o ZIP no Claude (claude.ai ou app) e confirmar que o envio é aceito.",
            "Confirmar o acionamento: pedir 'audite esta skill' com um ZIP e ver a skill carregar.",
            "Confirmar a execução nativa do motor no ambiente de execução do Claude (caminho scripts/audit.py).",
            "Testar sem execução de código: a skill deve declarar revisão manual.",
            "Testar o Claude Code com a pasta em ~/.claude/skills/ e a permissão do Bash.",
            "Repetir os três casos da v1.3 numa conversa nova com a skill instalada.",
        ],
        "limitations": [
            f"Testes rodados em {platform.system()} {platform.release()} com Python {platform.python_version()}; outras versões de Python estão em tests.other_pythons. O que não consta aqui não foi testado (por exemplo, macOS).",
            "A autoauditoria foi revisada pelo mesmo autor do motor: serve de referência, não de prova independente.",
            "Os 14 casos de binários e 25 casos de borda foram executados nos dois motores (Claude e ChatGPT 2.2.0-gpt.1) fora desta validação; o restante da comparação com a edição ChatGPT é por leitura.",
            "A documentação 'Create custom skills' foi lida numa cópia armazenada de 2026-10-27.",
            "O motor não substitui a revisão: regras textuais podem perder variações ou marcar exemplos legítimos.",
        ],
    }
    rep["summary"] = {
        "installer_ok": sum(c["ok"] for c in inst), "installer_total": len(inst),
        "cases_ok": sum(c["ok"] for c in cs), "binary_ok": sum(c["ok"] for c in bc),
        "all_ok": tests["ok"] and all(c["ok"] for c in inst) and all(c["ok"] for c in cs) and all(c["ok"] for c in bc) and nn["ok"],
    }
    md, page = render(rep)
    (OUT / "validacao.md").write_text(md, "utf-8")
    (OUT / "validacao.html").write_text(page, "utf-8")
    (OUT / "validacao.json").write_text(json.dumps(rep, ensure_ascii=False, indent=1), "utf-8")
    shutil.copy(ROOT / "dist" / "SHA256SUMS.txt", OUT / "SHA256SUMS.txt")
    print(md)
    return 0 if rep["summary"]["all_ok"] else 1


if __name__ == "__main__":
    sys.exit(main())
