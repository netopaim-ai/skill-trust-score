# Diferenças da edição Claude (claude-2.0.0-rc.5)

## Em relação à v1.3 (última versão para o Claude)

A v1.3 era só instruções (SKILL.md). A v2 acrescenta um motor que faz a triagem de forma reproduzível e uma revisão vinculada ao hash. A rubrica, os pesos e as eliminatórias continuam os mesmos.

| Tema | v1.3 | claude-2.0.0-rc.5 |
|---|---|---|
| Forma | Só SKILL.md | SKILL.md, motor Python, regras e pesos em JSON, referências |
| Idiomas | Duas skills (PT e EN) | Uma skill: português, com inglês e espanhol sob pedido |
| Leitura do ZIP | Descompactava numa pasta isolada | Lê sem extrair, com limites de entradas, tamanho, tempo, CPU e memória |
| Pacotes perigosos | "Recuse compactados que se expandem demais" | Recusa caminho absoluto, travessia, colisão, link e criptografia; aninhados e ilegíveis viram lacunas |
| Sinais | Tabela para o modelo procurar | 30 regras versionadas + análise sintática de Python com aliases |
| Exemplos e comentários | Sem distinção explícita | Operação, instrução ou menção; descartes com motivo |
| Pareceres | 4 (sem Inconclusivo) | 5: entra ⚪ Inconclusivo (regra 3) |
| NV em categorias de peso 3 | Só um aviso de confiança baixa | Impede aprovação: parecer Inconclusivo |
| Média | "Nota ≥ 4,0" | Média exata (fração); exibição em meia estrela, empate para cima |
| Revisão | Implícita na resposta | JSON com nota, evidência obrigatória, alerta crítico e hash do alvo |
| Versões | Reauditar a nova versão | Comparação por caminho e hash: arquivos, domínios, dependências e privilégios novos |
| Dependências | Procurar CVE | Versões exatas e flutuantes; base local de avisos; OSV só com autorização e nomes públicos |
| Saídas | Relatório na conversa | Também HTML autônomo, JSON sem segredos e resumo para celular |
| Avaliação da comunidade | No topo do relatório | Removida: popularidade não comprova segurança |
| Testes | 3 casos para rodar à mão | 47 testes automáticos (inclui 14 casos de binários) + os 3 casos da v1.3 com revisões de referência |
| Binários | Sem regra | Imagens PNG, JPEG, GIF e WebP conferidas pela assinatura; outros binários abrem lacuna |

Mesmo parecer com evidências idênticas: os três casos da v1.3, revisados com as notas do `esperado.md`, dão ✅ 5,0, 🟡 3,0 e ⛔ 1,0, exatamente como na v1.3 (`test_v13_cases_same_verdict_with_identical_evidence`).

Possível mudança de parecer em relação à v1.3, por desenho: uma auditoria com NV em C6, numa eliminatória ou numa categoria de peso 3, ou com lacuna aberta, que na v1.3 podia sair "Pode instalar" ou "Instalar com ressalvas", agora sai ⚪ Inconclusivo.

## Em relação à edição ChatGPT (2.2.0-gpt.1)

A edição ChatGPT foi atualizada pelo GPT para a spec 2 (de 2.1.0-gpt.1 para 2.2.0-gpt.1); esta pasta não a altera. A comparação dos 14 casos de binários e de 25 casos de borda foi **executada**: os dois motores rodaram sobre os mesmos ZIPs, com revisão completa, e deram o mesmo parecer em todos. O restante da tabela vem da leitura do código e dos documentos da edição ChatGPT.

**Compartilhado:** a especificação de decisão (`spec/decisao.md`, redação de referência, ratificada pelo autor em 19/12/2026; o `decisao-v2.md` da edição ChatGPT é o registro da implementação dela): mesmas 13 categorias, pesos, eliminatórias, ordem de precedência, média exata e arredondamento. Os casos `spec/casos-binarios.json` são idênticos byte a byte nas duas edições. Pela leitura do código, a função de decisão da edição ChatGPT também dá o mesmo parecer nos 14 casos de `spec/casos-referencia.json` (esses não foram executados nela; inferido por inspeção).

**Diferenças de motor (não mudam a regra de decisão):**

| Tema | ChatGPT 2.2.0-gpt.1 | Claude 2.0.0-rc.5 |
|---|---|---|
| Plataforma | ChatGPT | Claude (claude.ai, apps, Claude Code) |
| Entradas do motor | Só ZIP | ZIP, pasta ou arquivo único |
| Arquivo acima de 10 MiB | Texto: recusa o ZIP inteiro. Imagem: lacuna, parecer Inconclusivo | Omite o arquivo e registra lacuna (o parecer fica Inconclusivo) |
| Regras textuais | 15, mais R16 (script embutido) | 30 (R01 a R30; script embutido é a R30) |
| Análise sintática | 10 chamadas | Cerca de 60 chamadas, aliases por import e por atribuição, getattr com nome fixo |
| Contexto | Sem distinção de comentário ou exemplo no texto | Operação, instrução e menção; descartes com motivo |
| Agrupamento | Conta locais | Agrupa por arquivo, linha e categoria |
| Nomes de arquivo no relatório | Omitidos (só F01, F02…) | Mostrados, com possíveis segredos mascarados |
| Evidência da revisão | Texto não vazio | Precisa citar arquivo, linha ou fonte; recusa aparência de segredo |
| Binários | Mesma regra da spec 2: imagens PNG, JPEG, GIF e WebP com assinatura de início e fim válida passam; o resto abre lacuna. Sem dispensa pelo revisor | Mesma regra |
| Manifestos | requirements.txt e package-lock.json | Também package.json e pyproject.toml |
| Comparação | Contagens | Lista de caminhos, novos domínios, dependências e variação de privilégios |
| Idiomas do HTML | Português | Português, inglês e espanhol |
| Limites de CPU e memória | Externos ao motor | O motor aplica limites a si mesmo, quando o sistema permite |

**Divergências de parecer:** nenhuma nos 14 casos de binários nem nos 25 de borda. A divergência que existia na rc.2 (imagem válida passava na edição Claude e deixava o parecer Inconclusivo na ChatGPT 2.1.0-gpt.1) acabou quando a edição ChatGPT adotou a spec 2.

**Limitação conhecida, igual nas duas edições:** `xmlns:xlink`, o `xmlns` do XHTML e o endereço do DTD em `<!DOCTYPE>` ainda são sinalizados como conexão `http://` (falso positivo comum em SVG exportado por editores; só sinal, sem lacuna nem mudança automática de nota). Será tratado na próxima revisão conjunta, depois da publicação.

**Divergência de sinal corrigida na rc.3:** a regra R17 (conexão `http://`) marcava a declaração `xmlns` padrão do SVG num SVG limpo. A edição ChatGPT já excluía esse caso (o B12 revelou o falso positivo lá). Agora a edição Claude também exclui; links `http://` reais continuam sinalizados. O parecer com revisão completa não mudava, mas o revisor recebia um sinal falso.

## O que foi testado e o que foi inferido

- **Testado aqui:** motor, regras, decisão, binários, limites, privacidade, comparação, dependências, saídas e empacotamento, em Python 3.13, em ambiente Linux isolado (veja `validacao/`). Na rc.5, os 50 testes também rodaram em Python 3.14.4 no Windows 11, onde a saída redirecionada em cp1252 derrubava o motor na rc.2 (corrigido na rc.3).
- **Conferido na documentação oficial:** estrutura da pasta, campos `name` e `description`, ZIP com a pasta no topo, exigência de execução de código.
- **Inferido, não testado:** importação, acionamento e execução nativa no Claude; comportamento sem Python no ambiente do Claude; comportamento do campo `license` no envio.
