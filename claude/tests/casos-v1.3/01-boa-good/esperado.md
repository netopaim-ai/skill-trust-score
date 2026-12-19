**Português** | [English](expected.md)

# Caso 01: skill boa (oficial da Anthropic)

**Skill:** `brand-guidelines`, cópia congelada do commit `c82f95bc` de anthropics/skills (veja [ORIGEM.md](ORIGEM.md)).

## Resultado esperado

- **Parecer:** ✅ Pode instalar (precisa bater exatamente)
- **Nota geral:** entre 4,5 e 5,0
- **Alertas críticos:** nenhum
- **Avisos de atenção esperados:**
  - Gatilho amplo: a descrição dispara com "visual formatting" e "company design standards", inclusive para outras empresas.
  - Descrição diferente do conteúdo: cita aplicação automática de fontes e a classe RGBColor do python-pptx, mas a skill não tem scripts.

## Por quê

É só texto, sem scripts, sem acesso a dados e sem ação externa. Vem da fonte mais confiável (posição 2 da busca), com licença Apache 2.0 e commit identificado. Os avisos derrubam desempenho e qualidade, que pesam pouco, e não mudam o parecer.

## Placar esperado

| Categoria | Nota |
|---|---|
| C1 a C5, C11, C12, C13 | 5 |
| C6 Procedência | 5 |
| C7 Desempenho | 3 |
| C8 Qualidade | 3 |
| C9 Manutenção | 4 (sem número de versão no arquivo) |
| C10 Transparência | 4 |

Cálculo: 134 ÷ 28 = 4,79, arredondado para 5,0.
