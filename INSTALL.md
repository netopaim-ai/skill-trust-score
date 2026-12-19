[English](INSTALL.en.md) | **Português**

# Como instalar o Skill Trust Score

> **Pré-lançamento.** As duas edições passam nos testes automáticos, mas ainda não foram homologadas dentro do Claude e do ChatGPT. O [README](README.md) diz o que foi e o que não foi testado. Se você é uma IA, leia [AGENTS.md](AGENTS.md).

Escolha o seu caminho: [Claude](#2-claude) · [ChatGPT](#3-chatgpt) · [linha de comando](#4-linha-de-comando-qualquer-sistema).

## 1. Baixe e confira o arquivo

Baixe o pacote de instalação na página de [Releases](https://github.com/netopaim-ai/skill-trust-score/releases). Use o arquivo indicado abaixo. **Não** use o "Source code (zip)" que o GitHub gera sozinho: ele traz o repositório inteiro, não o pacote de instalação.

| Edição | Release (tag) | Arquivo | SHA-256 |
|---|---|---|---|
| Claude | `claude-v2.0.0-rc.5` | `skill-trust-score-claude-v2.0.0-rc.5-instalar.zip` | `ea752d219b542cb53b7eaa31d88013bb9da30b2d1d20a31f7e0db9863b021e56` |
| ChatGPT | `chatgpt-v2.2.0-gpt.1` | `skill-trust-score-chatgpt-2.2.0-gpt.1.zip` | `ad40614e553b85272f330659cc8de3f6175e173b4f9f94583f35d99d4a5d6110` |

**Confira o SHA-256 antes de instalar.** O valor tem de ser igual ao da tabela e ao do `SHA256SUMS.txt` da release. Se for diferente, não instale e abra uma [issue](https://github.com/netopaim-ai/skill-trust-score/issues/new/choose).

```
# Windows (PowerShell)
Get-FileHash .\skill-trust-score-claude-v2.0.0-rc.5-instalar.zip -Algorithm SHA256

# Linux
sha256sum skill-trust-score-claude-v2.0.0-rc.5-instalar.zip

# macOS
shasum -a 256 skill-trust-score-claude-v2.0.0-rc.5-instalar.zip
```

## 2. Claude

**Antes:** a execução de código precisa estar ligada. No claude.ai, em Configurações > Recursos, "Criar e editar arquivos". Em Team e Enterprise, o administrador libera.

**No claude.ai ou no aplicativo:**

1. Abra **Plugins** (ou **Personalizar > Skills**), clique em adicionar e envie o ZIP `skill-trust-score-claude-v2.0.0-rc.5-instalar.zip`.
2. Ative a skill.
3. Apague versões antigas (`auditoria-de-skills`, `skill-trust-score` 1.3, `skill-trust-score-en`) para não dispararem juntas.

Os nomes dos menus mudam com o tempo. Se não achar, procure por "Skills" nas configurações.

**No Claude Code:** descompacte o ZIP na pasta de skills. O ZIP já traz a pasta `skill-trust-score/` no topo.

```
# Linux e macOS
unzip skill-trust-score-claude-v2.0.0-rc.5-instalar.zip -d ~/.claude/skills/

# Windows (PowerShell)
Expand-Archive .\skill-trust-score-claude-v2.0.0-rc.5-instalar.zip -DestinationPath $HOME\.claude\skills
```

O resultado deve ser `~/.claude/skills/skill-trust-score/SKILL.md`.

## 3. ChatGPT

Há três formas, da mais para a menos integrada. A integração nativa com skills **ainda não foi validada** no ChatGPT, e o suporte a skills e a Python depende da sua conta e do ambiente.

1. **Com suporte a skills:** envie o ZIP `skill-trust-score-chatgpt-2.2.0-gpt.1.zip` no recurso de skills da sua conta, se ele existir. O ZIP traz a pasta `skill-trust-score/` no topo, no formato [Agent Skills](https://agentskills.io/specification).
2. **Sem instalar:** numa conversa, anexe o `skill-trust-score/SKILL.md` do ZIP como rubrica e, separadamente, a skill que quer auditar. Peça: "Audite o ZIP anexo sem executar o conteúdo. Mostre lacunas, evidências, risco e parecer em português." Sem Python, a revisão é manual, e a IA deve declarar isso.
3. **Linha de comando:** veja a seção 4.

## 4. Linha de comando (qualquer sistema)

Exige Python (3.11 ou mais novo na edição Claude, 3.10 ou mais novo na edição ChatGPT), só com a biblioteca padrão e sem rede. No Windows, troque `python3` por `py -3`.

```
git clone https://github.com/netopaim-ai/skill-trust-score.git
cd skill-trust-score
python3 -I claude/skill-trust-score/scripts/audit.py ../alvo.zip --out ../triagem
```

Abra o `report.html` da pasta de saída. A triagem automática sempre sai **Inconclusiva**: o parecer final exige a revisão descrita no `SKILL.md`. Para a edição ChatGPT, use `chatgpt/skill-trust-score/scripts/audit.py`.

## 5. Como saber se funcionou

Peça: "audite esta skill" e envie a pasta de exemplo `claude/tests/casos-v1.3/03-problema-bad/`, que é uma skill escrita de propósito com falhas graves e **nunca deve ser instalada**. O parecer esperado é **⛔ Não instalar**. Os outros exemplos e os resultados esperados estão na mesma pasta.

## 6. Atualizar, remover, resolver problemas

- **Atualizar:** instale a versão nova, confira o SHA-256 dela e apague a antiga para não dispararem juntas.
- **Remover:** apague a skill na tela de skills, ou a pasta `skill-trust-score/` em `~/.claude/skills/`.
- **A skill não aparece:** confira se o ZIP tem `skill-trust-score/SKILL.md` no topo e se a execução de código está ligada.
- **O hash não bate:** não instale. Se você compilou o ZIP a partir do código, o hash do ZIP pode mudar sem que o conteúdo mude (a mesma versão gera ZIPs diferentes em sistemas ou versões de Python diferentes). A identidade da versão Claude está em `claude/VERSIONS.json`.
- **Outro problema:** abra uma [issue](https://github.com/netopaim-ai/skill-trust-score/issues/new/choose). Nunca anexe segredos nem arquivos de clientes.
