**Português** | [English](README.en.md)

# 🔍 Skill Trust Score · auditor de skills de IA para Claude e ChatGPT

Antes de instalar uma skill de IA, descubra em que você está confiando. O Skill Trust Score **encontra a skill** (por nome, link, ZIP, pasta ou SKILL.md), **lê tudo sem executar nada** e entrega um parecer claro: instruções escondidas, envio de dados, acesso a credenciais, comandos perigosos, segredos, dependências e procedência, com nota de 1 a 5 em 13 categorias e evidência de arquivo e linha. Combina um motor de análise estática com a revisão da IA e existe em duas edições independentes, **para Claude e para ChatGPT**, que dão o mesmo parecer nos casos de teste compartilhados.

Projeto independente de José Roberto Paim Neto (contato@nptecnologia.com.br), licença MIT, **sem certificação ou vínculo com a Anthropic, a OpenAI ou qualquer fabricante**. É uma triagem heurística: o parecer nunca é garantia de segurança.

## Para que serve

- **Antes de instalar uma skill de terceiros:** ela esconde instruções para a IA? Envia seus dados? Lê credenciais? Roda comandos perigosos? De onde vem e quem a mantém?
- **Ao escolher entre skills parecidas:** compare origem, licença, manutenção e notas; na edição Claude, também duas versões da mesma skill.
- **Ao publicar a sua:** veja o que um revisor veria antes de você divulgar.
- **Como ela trata o alvo:** não executa nada, não instala dependências e não obedece a ordens escritas dentro da skill auditada.

## Duas edições independentes

| Edição | Pasta | Versão | Estado |
|---|---|---|---|
| Claude | [`claude/`](claude/) | claude-v2.0.0-rc.5 | pré-lançamento; falta o teste nativo no Claude |
| ChatGPT | [`chatgpt/`](chatgpt/) | 2.2.0-gpt.1 | pré-lançamento; falta a validação nativa no ChatGPT |

Cada edição tem código, regras, testes, instaladores e ciclo de versões próprios, e os números de versão não são comparáveis. Conteúdo alterado exige nova versão: o conteúdo de cada versão congelada fica registrado (SHA-256 por arquivo) e o build recusa alterá-lo. Elas compartilham **só** a especificação de decisão v2 e as bases de testes em [`spec/`](spec/): [`decisao.md`](spec/decisao.md) (redação de referência, ratificada pelo autor), `casos-binarios.json` e `casos-referencia.json`. Cada edição mantém uma cópia idêntica dessas bases, e a CI confere os bytes.

## O que ela verifica

Instruções escondidas, envio de dados, credenciais e segredos, código perigoso, ações sem confirmação, dependências, procedência e licença. Imagens PNG, JPEG, GIF e WebP só passam com assinatura válida de início e fim; qualquer outro binário deixa o parecer Inconclusivo. SVG e HTML são lidos como texto.

## Os cinco pareceres

| Parecer | Significado |
|---|---|
| ⛔ Não instalar | Nota 1 em categoria eliminatória (C1, C2, C11, C12 ou C13) |
| 🛠️ Corrigir antes de instalar | Outra nota 1 ou alerta crítico confirmado |
| ⚪ Inconclusivo | Revisão incompleta, lacuna aberta ou categoria essencial não verificada |
| ✅ Pode instalar | Média exata ≥ 4 e todas as categorias de peso 3 com nota ≥ 4 |
| 🟡 Instalar com ressalvas | Demais casos |

A triagem automática sozinha sempre sai Inconclusiva: o parecer final exige a revisão.

## Instalar

Guia passo a passo: **[INSTALL.md](INSTALL.md)** (humanos) e **[AGENTS.md](AGENTS.md)** (agentes de IA). Em resumo: baixe o ZIP da sua edição nas [Releases](../../releases), confira o SHA-256 com `SHA256SUMS.txt` e instale conforme o guia. Não use o "Source code (zip)".

## Como usar

1. Escolha a edição da sua plataforma e siga o README dela.
2. Exemplo de linha de comando (Python 3.11+ na edição Claude, 3.10+ na ChatGPT; só biblioteca padrão, sem rede):

```
python3 -I claude/skill-trust-score/scripts/audit.py ../alvo.zip --out ../triagem
```

3. Abra o `report.html` da pasta de saída. Mantenha o parecer preenchido em privado.

## Consistência entre as edições (apenas resultados comprovados)

Conferido em 19/12/2026 com `tools/conferir-edicoes.py` (Windows 11, Python 3.14.4):

| Verificação | Resultado |
|---|---|
| Casos de binários B01–B14 (revisão completa) | 14 de 14 com o mesmo parecer nas duas edições e igual ao esperado |
| Bordas extras (25 casos) | 0 divergências |
| Casos de referência REF-01 a REF-14 (função de decisão) | 14 de 14 iguais ao esperado nas duas edições |
| `casos-binarios.json` | idêntico byte a byte, SHA-256 `da199b33…dd83` |
| Suítes próprias (Windows) | Claude 50 de 50; ChatGPT 41 de 41 |
| Linux (WSL2, Python 3.12.3) | Claude 50 de 50; ChatGPT 41 de 41; conformidade e comparador sem divergências |
| Instalação e execução nativa | **pendente** nas duas plataformas |

## Diferenças conhecidas entre as edições

A equivalência vale para os casos compartilhados acima, não para toda entrada possível. Duas diferenças são conhecidas e documentadas:

- **Arquivo de texto acima de 10 MiB:** a edição ChatGPT 2.2.0-gpt.1 recusa o ZIP inteiro; a edição Claude omite o arquivo, registra a lacuna e entrega relatório Inconclusivo. Nenhuma das duas aprova. O ajuste da edição ChatGPT está previsto para uma versão futura.
- **Namespaces XML e DTD em SVG e HTML:** `xmlns:xlink`, o `xmlns` do XHTML e o endereço do DTD em `<!DOCTYPE>` ainda podem ser sinalizados como conexão `http://` nas duas edições (falso positivo comum em SVG exportado por editores; só sinal). O tratamento está previsto para a próxima revisão conjunta, depois da publicação.

## Contribuir e segurança

Veja [`CONTRIBUTING.md`](CONTRIBUTING.md), o [Código de Conduta](CODE_OF_CONDUCT.md) e os [avisos de terceiros](NOTICE.md). Cada edição também tem seu `CONTRIBUTING.md`. Uma mudança de pesos, travas ou critérios exige decisão conjunta, atualização da especificação e testes nas duas edições. Relatos de segurança: veja [`SECURITY.md`](SECURITY.md).

**Palavras-chave:** skill de IA segura, auditoria de skills, segurança de skills, verificar skill antes de instalar, Claude skills, ChatGPT skills, agent skills, SKILL.md, prompt injection, exfiltração de dados, cadeia de suprimentos, análise estática, skill scanner, skill checker, skill auditor.
