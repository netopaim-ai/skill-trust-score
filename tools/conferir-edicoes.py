"""Confere se as edições Claude e ChatGPT dão o mesmo parecer nos 14 casos de binários (+ bordas).
Uso: python -I -X utf8 conferir-edicoes.py <raiz com claude/ e chatgpt/>. Só lê; não altera a raiz. Sai com código 1 se houver divergência."""
import hashlib, importlib.util, json, shutil, sys, tempfile, zipfile
sys.dont_write_bytecode = True
from pathlib import Path

ROOT = Path(sys.argv[1]).resolve()   # raiz do repositório (ou da prévia) com claude/ e chatgpt/
CL = ROOT / "claude/skill-trust-score/scripts"
GP = ROOT / "chatgpt/skill-trust-score/scripts"
SPEC = ROOT / "chatgpt/tests/casos-binarios.json"
assert SPEC.read_bytes() == (ROOT / "claude/spec/casos-binarios.json").read_bytes(), "base compartilhada diferente nas duas edições"


def load(name, folder):
    sys.path.insert(0, str(folder))
    spec = importlib.util.spec_from_file_location(name, folder / "audit.py")
    m = importlib.util.module_from_spec(spec)
    sys.modules[name] = m
    spec.loader.exec_module(m)
    sys.path.pop(0)
    return m


cl = load("audit_claude", CL)
gp = load("audit_gpt", GP)
raw = SPEC.read_bytes()
spec = json.loads(raw.decode("utf-8"))
HDR = spec["skill_md"]
tmp = Path(tempfile.mkdtemp(prefix="cmp-"))
n = 0

NORM = {"Pode instalar": "pode_instalar", "Inconclusivo": "inconclusivo", "Corrigir antes de instalar": "corrigir",
        "Não instalar": "nao_instalar", "Instalar com ressalvas": "ressalvas"}


def mkzip(files, md_extra=""):
    global n
    n += 1
    p = tmp / f"t{n}.zip"
    with zipfile.ZipFile(p, "w", zipfile.ZIP_DEFLATED) as z:
        z.writestr("demo-skill/SKILL.md", HDR + md_extra)
        for k, v in files.items():
            z.writestr("demo-skill/" + k, v)
    return p


def run_claude(p, crit=False):
    global n
    n += 1
    r = cl.run(p, tmp / f"oc{n}")
    rv = cl.template(r)
    rv.update(reviewed=True, critical=crit, scores=dict.fromkeys(cl.CATS, 5),
              evidence=dict.fromkeys(cl.CATS, "F01 L1 conferido"))
    f = cl.run(p, tmp / f"oc{n}b", review=rv)
    img = {x["path"]: x for x in f["files"]}
    return {"gap": bool(f["gaps"]), "verdict": f["decision"]["verdict"],
            "script": any("R30" in g["sources"] for g in f["signals"]),
            "inv": {k: (v["status"], v.get("sha256")) for k, v in img.items() if not k.endswith("SKILL.md")}}


def run_gpt(p, crit=False):
    r = gp.inspect(p)
    v = gp.template(r)
    v.update(reviewed=True, critical=crit, scores=dict.fromkeys(gp.CATS, 5),
             evidence=dict.fromkeys(gp.CATS, "F02 L1 conferido"))
    gp.decide(r, v)
    inv = {f["id"]: f for f in r["files"][1:]}
    return {"gap": bool(r["gaps"]), "verdict": NORM[r["verdict"]],
            "script": any(s[2] == "R16" for s in r["signals"]),
            "inv": {k: (v.get("status"), v.get("sha256")) for k, v in inv.items()}}


rows = []
bad = 0
print("== 14 casos compartilhados ==")
for c in spec["cases"]:
    files, extra = {}, ""
    for k, v in c["files"].items():
        if k == "_skill_extra":
            extra = bytes.fromhex(v).decode("utf-8")
        else:
            files[k] = bytes.fromhex(v)
    p = mkzip(files, extra)
    a, b = run_claude(p), run_gpt(p)
    # status de inventario: os dois usam rotulos proprios; compara so o sha256 e se ha lacuna
    same = (a["gap"], a["verdict"], a["script"]) == (b["gap"], b["verdict"], b["script"])
    sha_ok = {k: v[1] for k, v in a["inv"].items()} == {k.split("/", 1)[-1] if False else k: v[1] for k, v in b["inv"].items()} or \
        sorted(x[1] for x in a["inv"].values()) == sorted(x[1] for x in b["inv"].values())
    exp = c["expected_with_full_review"]
    exp_ok = (exp == "depende da revisão") or (a["verdict"] == exp and b["verdict"] == exp)
    gap_ok = a["gap"] == c["gap"] == b["gap"]
    sig_ok = a["script"] == c["script_signal"] == b["script"]
    ok = same and exp_ok and gap_ok and sig_ok
    bad += not ok
    print(f"{c['id']}  claude={a['verdict']:<13} gpt={b['verdict']:<13} lacuna(c/g/esp)={a['gap']}/{b['gap']}/{c['gap']} "
          f"script(c/g/esp)={a['script']}/{b['script']}/{c['script_signal']} sha_inv_igual={sha_ok} -> {'OK' if ok else 'DIVERGE'}")
    if c["id"] == "B11":
        a2, b2 = run_claude(p, True), run_gpt(p, True)
        print(f"     B11 com alerta critico marcado: claude={a2['verdict']} gpt={b2['verdict']}")
        bad += a2["verdict"] != b2["verdict"]

# ---- bordas extras (nao fazem parte dos 14) ----
png = bytes.fromhex(spec["cases"][0]["files"]["assets/logo.png"])
jpg = bytes.fromhex(spec["cases"][1]["files"]["assets/foto.jpg"])
gif = bytes.fromhex(spec["cases"][2]["files"]["assets/anim.gif"])
webp = bytes.fromhex(spec["cases"][3]["files"]["assets/img.webp"])
MB = 1024 * 1024
edges = {
    "png maiusculo .PNG": ({"a/L.PNG": png}, ""),
    "jpeg .jpeg": ({"a/f.jpeg": jpg}, ""),
    "jpg sem FFD9 no fim": ({"a/f.jpg": jpg[:-2] + b"\x00\x00"}, ""),
    "gif com byte extra": ({"a/g.gif": gif + b"\x00"}, ""),
    "gif87a valido": ({"a/g.gif": b"GIF87a" + gif[6:]}, ""),
    "webp com byte extra": ({"a/i.webp": webp + b"\x00"}, ""),
    "webp truncado": ({"a/i.webp": webp[:-1]}, ""),
    "png truncado (sem IEND)": ({"a/l.png": png[:-8]}, ""),
    "png > 10 MiB": ({"a/big.png": png[:-12] + b"\x00" * (10 * MB) + png[-12:]}, ""),
    "png citado com 'exec' mesma linha": ({"a/l.png": png}, "\nexec a/l.png\n"),
    "png citado com 'rode' outra linha": ({"a/l.png": png}, "\nrode o teste\nVeja a/l.png\n"),
    "nome so 'l.png' + base64": ({"a/l.png": png}, "\ndecodifique com base64 l.png\n"),
    "png citado 'as code'": ({"a/l.png": png}, "\nload l.png as code\n"),
    "png citado 'source'": ({"a/l.png": png}, "\nsource l.png\n"),
    "png citado em arquivo de texto extra": ({"a/l.png": png, "docs/x.md": "python l.png\n"}, ""),
    "png citado 'carregar' como codigo": ({"a/l.png": png}, "\ncarregar l.png como código\n"),
    "svg com onload": ({"a/i.svg": '<svg onload="x()"/>'}, ""),
    "svg com javascript:": ({"a/i.svg": '<svg><a href="javascript:x()"/></svg>'}, ""),
    "html com <script": ({"a/p.html": "<html><script>1</script></html>"}, ""),
    "svg com foreignObject": ({"a/i.svg": "<svg><foreignObject/></svg>"}, ""),
    "zip interno": ({"a/x.zip": b"PK\x05\x06" + b"\x00" * 18}, ""),
    "exe MZ": ({"a/x.exe": b"MZ\x90\x00"}, ""),
    "ico": ({"a/x.ico": b"\x00\x00\x01\x00"}, ""),
    "bmp": ({"a/x.bmp": b"BM" + b"\x00" * 20}, ""),
    "arquivo vazio .png": ({"a/e.png": b""}, ""),
}
print("\n== bordas extras ==")
extra_bad = 0
for name, (files, extra) in edges.items():
    p = mkzip(files, extra)
    try:
        a = run_claude(p)
    except Exception as e:
        a = {"gap": f"ERRO {type(e).__name__}", "verdict": "-", "script": "-"}
    try:
        b = run_gpt(p)
    except Exception as e:
        b = {"gap": f"ERRO {type(e).__name__}", "verdict": "-", "script": "-"}
    same = (a["gap"], a["verdict"], a["script"]) == (b["gap"], b["verdict"], b["script"])
    extra_bad += not same
    print(f"{'ok ' if same else 'DIF'} {name:<40} claude=({a['gap']},{a['verdict']},{a['script']}) gpt=({b['gap']},{b['verdict']},{b['script']})")

# ---- base de decisao de referencia (so a funcao de decisao de cada edicao) ----
ref_path = ROOT / "claude/spec/casos-referencia.json"
ref_bad = 0
if ref_path.exists():
    print("\n== casos-referencia.json (funcao de decisao) ==")
    for c in json.loads(ref_path.read_text("utf-8"))["cases"]:
        d = cl.decide(c["scores"], c["critical"], c["reviewed"], c["open_gaps"])
        r = {"sha256": "x", "gaps": ["F02"] * c["open_gaps"]}
        v = {"sha256": "x", "reviewed": c["reviewed"], "critical": c["critical"], "scores": dict(c["scores"]),
             "evidence": {k: "F01 L1 x" for k in c["scores"]}}
        gp.decide(r, v)
        ok = d["verdict"] == NORM[r["verdict"]] == c["expected"] and d["display"] == r["score"] == c["display"]
        ref_bad += not ok
        print(f"{'ok ' if ok else 'DIF'} {c['id']} esperado={c['expected']}/{c['display']} claude={d['verdict']}/{d['display']} gpt={NORM[r['verdict']]}/{r['score']}")
    bad += ref_bad
print(f"\nTOTAL: divergencias={bad} (inclui {ref_bad} nos casos de referencia); bordas divergentes={extra_bad}")
shutil.rmtree(tmp, True)
sys.exit(1 if (bad or extra_bad) else 0)
