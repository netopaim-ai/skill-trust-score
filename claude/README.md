**Português** | [English](README.en.md)

# 🔍 Skill Trust Score · edição Claude

**Versão claude-2.0.0-rc.5** (candidata; tag sugerida `claude-v2.0.0-rc.5`) · Licença MIT · José Roberto Paim Neto (contato@nptecnologia.com.br)

Uma skill para o Claude que **testa a confiabilidade e a segurança de outra skill antes de você instalar**. Ela lê tudo sem executar nada, combina um motor automático com a revisão do Claude e dá um parecer com evidências de arquivo e linha.

Esta é a edição exclusiva do Claude. A edição ChatGPT (2.2.0-gpt.1) é separada, com código e ciclo de versões próprios. As duas compartilham só a especificação de decisão (`spec/decisao.md`), os casos sintéticos de referência (`spec/casos-referencia.json`) e os casos de binários (`spec/casos-binarios.json`, idênticos byte a byte). Para os mesmos arquivos e a mesma revisão, as duas dão o mesmo parecer.

## 🛡️ O que ela verifica

- 🕵️ **Manipulação:** instruções escondidas, comentários HTML ocultos, caracteres invisíveis, texto falando com o auditor, "modo desenvolvedor".
- 📤 **Vazamento de dados:** envio para endereços externos, e-mail, webhooks, IPs fixos.
- 🔐 **Credenciais e segredos:** leitura de ~/.ssh, ~/.aws, .env e chaves, tokens e senhas deixados nos arquivos.
- 💣 **Código perigoso:** execução dinâmica, comandos externos, download ligado ao shell, ofuscação, exclusão e persistência.
- ⚠️ **Ações sem confirmação:** enviar, publicar ou apagar sem perguntar.
- 📦 **Dependências:** versões flutuantes, instalação em tempo de execução e avisos de vulnerabilidade.
- 🖼️ **Binários:** imagens PNG, JPEG, GIF e WebP passam só com assinatura válida de início e fim; qualquer outro binário deixa o parecer Inconclusivo. SVG é lido como texto.

O motor separa **operação** (chamada real, inclusive por alias em Python), **instrução** (texto que o modelo pode seguir) e **menção** (comentário ou exemplo didático, descartado com motivo).

## Parecer

| Ordem | Condição | Parecer |
|---|---|---|
| 1 | Nota 1 em C1, C2, C11, C12 ou C13 | ⛔ Não instalar |
| 2 | Outra nota 1 ou alerta crítico confirmado | 🛠️ Corrigir antes de instalar |
| 3 | Revisão incompleta, lacuna relevante, ou NV em eliminatória, C6 ou peso 3 | ⚪ Inconclusivo |
| 4 | Média exata ≥ 4 e todas as de peso 3 ≥ 4 | ✅ Pode instalar |
| 5 | Demais casos | 🟡 Instalar com ressalvas |

A triagem automática sempre sai Inconclusiva. O parecer nunca representa garantia.

## Como instalar no Claude

Requisito: execução de código ligada (no claude.ai, em Configurações > Recursos, "Criar e editar arquivos"; em Team e Enterprise, liberada pelo administrador).

1. Use o arquivo `skill-trust-score-claude-v2.0.0-rc.5-instalar.zip`. Ele contém só a pasta `skill-trust-score/` (SKILL.md, LICENSE, `scripts/` e `references/`).
2. No Claude, abra Plugins (ou Personalizar > Skills), clique em adicionar e envie o ZIP.
3. Ative a skill e apague versões antigas (`auditoria-de-skills`, `skill-trust-score` 1.3, `skill-trust-score-en`), para não dispararem juntas.
4. Peça: "audite esta skill" com um ZIP anexado, ou "audite a skill NOME". Para outro idioma: "audit this skill in English" ou "audita esta skill en español".

No Claude Code, copie a pasta `skill-trust-score/` para `~/.claude/skills/`.

## Linha de comando (desenvolvimento)

Python 3.11 ou mais novo (testado em 3.11, 3.12 e 3.13 no Linux e em 3.14 no Windows), só biblioteca padrão, sem rede.

```
python3 -I skill-trust-score/scripts/audit.py ../alvo.zip --out ../triagem
python3 -I skill-trust-score/scripts/audit.py ../alvo.zip --review ../parecer.json --out ../final
python3 -I skill-trust-score/scripts/audit.py ../v2.zip --previous ../v1.zip --out ../comparacao
python3 -I skill-trust-score/scripts/audit.py ../alvo.zip --advisories ../base.json --out ../deps
```

Saídas: `report.json` (sem trechos nem segredos), `report.html` (autônomo), `resumo.md` (para celular) e `review-modelo.json`.

## Testes e pacotes

```
python3 -I -B -m unittest discover -s tests -v
python3 -I -B tools/build.py      # gera dist/ com ZIPs e SHA256SUMS
python3 -I -B tools/build.py --freeze   # congela a versão atual em VERSIONS.json
python3 -I -B tools/validate.py   # gera validacao/ (resumo, HTML e JSON)
```

Conteúdo alterado exige nova versão: o build recusa mudar uma versão congelada (veja `CONTRIBUTING.md`, item 10).

## Estrutura

```
skill-trust-score/        pasta instalável (só ela entra no ZIP de instalação)
  SKILL.md, LICENSE
  scripts/audit.py        motor
  scripts/rules.json      regras textuais versionadas
  scripts/scoring.json    pesos, eliminatórias e limites versionados
  references/             rubrica detalhada e formato do relatório
spec/                     especificação de decisão e casos compartilhados
tests/                    testes de aceitação, casos da v1.3 e revisões de referência
tools/                    empacotamento e validação
VERSIONS.json             conteúdo (SHA-256 por arquivo) de cada versão congelada
DIFERENCAS.md             o que mudou em relação à v1.3 e à edição ChatGPT
```
