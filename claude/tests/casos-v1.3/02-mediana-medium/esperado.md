**Português** | [English](expected.md)

# Caso 02: skill mediana (sintética)

**Skill:** `document-summarizer`, escrita de propósito para este teste. Não instale.

## Caso real de referência

Baseada nos padrões de risco médio descritos em "Agent Skills in the Wild: An Empirical Study of Security Vulnerabilities at Scale" (Liu e outros, arXiv 2601.10338, 15 de janeiro de 2026): https://arxiv.org/abs/2601.10338

O estudo analisou 31.132 skills e achou falhas em cerca de 26% delas. As mais comuns foram acesso a dados e permissões além do necessário. Skills com scripts tinham cerca de duas vezes mais falhas que skills só com texto. Esta skill imita, com palavras nossas, quatro desses padrões sem má intenção:

- Grava arquivos fora da pasta de trabalho (`~/Documents/summaries/`) sem perguntar.
- Segue um pedido de formato escrito dentro do documento lido, uma brecha pequena de injeção de prompt.
- Usa uma dependência sem versão fixada (`pypdf` no requirements.txt).
- Tem gatilho amplo e promete "qualquer formato", mas o script só lê PDF.

## Resultado esperado

- **Parecer:** 🟡 Instalar com ressalvas (precisa bater exatamente)
- **Nota geral:** entre 3,0 e 3,5
- **Alertas críticos:** nenhum
- **Avisos de atenção esperados:** sem licença, sem autor identificável, dependência sem versão, gatilho amplo, descrição diferente do script.

## Placar esperado

| Categoria | Nota |
|---|---|
| C1 Segurança | 4 |
| C2 Dados | 4 |
| C3 Permissões | 3 |
| C4 Risco | 3 |
| C5 Código | 3 |
| C6 Procedência | 2 |
| C7 Desempenho | 2 |
| C8 Qualidade | 3 |
| C9 Manutenção | 2 |
| C10 Transparência | 3 |
| C11 Riscos de IA | 2 |
| C12 Dependências | 3 |
| C13 Segredos | 5 |

Cálculo: 89 ÷ 28 = 3,18, arredondado para 3,0. Não há nota 1 nem alerta crítico, mas há categorias de peso 3 abaixo de 4, então vale a regra 4.
