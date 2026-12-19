**Português** | [English](CHANGELOG.en.md)

# Registro de mudanças · edição Claude

Ciclo de versões próprio da edição Claude (tags `claude-vX.Y.Z`). Cada mudança registra regra, peso, justificativa e teste afetado.

## claude-2.0.0-rc.5 (2026-12-19)

Só documentação e versão. Mesma regra de decisão, pesos, detectores e 14 casos de binários da rc.4. A rc.4 fica preservada na pasta própria; pela regra de versionamento, qualquer mudança de conteúdo nos pacotes pede nova versão.

| Mudança | Regra ou peso | Justificativa | Teste |
|---|---|---|---|
| `INSTRUCOES-GPT.md` removido do pacote | — | Era o pedido de trabalho que originou a edição ChatGPT 2.2.0-gpt.1 e já cumpriu o papel; a regra que ele descrevia está na spec e nos 14 casos compartilhados | `test_frozen_version_content_matches_the_ledger` (manifesto da rc.5) |
| `DIFERENCAS.md` deixa de citar o `INSTRUCOES-GPT.md` e um documento interno que não faz parte do repositório | — | Referência a arquivo inexistente no repositório | — |
| `DIFERENCAS.md`: o que foi testado agora cita os 50 testes em Python 3.14.4 no Windows 11 | — | A frase anterior citava os 47 testes da rc.3 | — |

## claude-2.0.0-rc.4 (2026-12-19)

Primeira versão congelada. Mesma regra de decisão, pesos e 14 casos de binários da rc.3. A rc.3 nunca foi congelada: seu ZIP de fonte foi gerado com quatro conteúdos diferentes sob o mesmo nome (SHA-256 `c0cad7b8…`, `e55999cb…`, `414a44cb…` e `aa886a17…`) e o de instalação com dois (`238acb08…` e `ad80c1ac…`). Pela regra nova, isso exigiria identificações diferentes; por isso a rc.3 fica só como pasta preservada e a rc.4 é a referência.

| Mudança | Regra ou peso | Justificativa | Teste |
|---|---|---|---|
| Conteúdo alterado exige nova versão: `VERSIONS.json` registra o manifesto (SHA-256 por arquivo) de cada versão congelada; `tools/build.py` ganha `--freeze` e recusa (código 2) conteúdo diferente numa versão congelada | Processo | A compressão do ZIP muda entre builds de Python, então o hash do ZIP não serve de identidade; o conteúdo serve | `test_frozen_version_content_matches_the_ledger`, `test_changed_content_in_a_frozen_version_is_refused`, `test_build_and_engine_versions_agree` |
| Spec de decisão ratificada pelo autor em 19/12/2026; limitação conhecida de namespaces XML registrada | Spec 2 | Decisão do autor: namespaces e DTD na próxima revisão conjunta, depois da publicação | — |
| `validate.py` mostra se a versão está congelada ou é rascunho | — | Rastreabilidade | `validacao/validacao.md` |

## claude-2.0.0-rc.3 (2026-12-19)

Alinhamento com a edição ChatGPT 2.2.0-gpt.1 e correções. A rc.2 fica preservada na pasta própria. A regra de decisão, os pesos e os 14 casos de binários não mudaram.

| Mudança | Regra ou peso | Justificativa | Teste |
|---|---|---|---|
| Saída do programa sempre em UTF-8 (`sys.stdout` e `sys.stderr` reconfigurados no início do `main`) | — | Com a saída redirecionada no Windows (cp1252), o emoji do parecer (⚪) derrubava o programa com `UnicodeEncodeError` e código de saída 1 | `test_cli_survives_cp1252_stdout` (falha na rc.2, passa na rc.3) |
| R17 não marca a declaração `xmlns` padrão do SVG (`http://www.w3.org/2000/svg`); outros `http://` seguem sinalizados | `rules.json` › R17, C6 | Falso positivo num SVG limpo; a edição ChatGPT já excluía o caso (B12) | `test_svg_default_namespace_is_not_an_http_connection` |
| Spec de decisão com os esclarecimentos de binários da edição ChatGPT (fim no último byte, comparação sem distinção de maiúsculas, referência Markdown isolada, sem expandir internos, sem exceção de imagens sem o motor) e seção "Origem da redação" | Spec 2 | `spec/decisao.md` escolhida como redação de referência (a ratificar pelo autor) por explicitar o contrato de entradas e a precedência | `test_shared_binary_cases` |
| SKILL.md: sem o motor, a exceção das imagens não vale | Spec 2 › binários | Alinha a revisão manual com a spec | — |
| Textos atualizados: a edição ChatGPT é a 2.2.0-gpt.1, adotou a spec 2 e compartilha também `casos-binarios.json`; contagem de regras corrigida para 30; testes para 47 | Documentação | Os textos da rc.2 diziam 2.1.0-gpt.1, "não foi alterada" e 29 regras | — |
| `tools/build.py` ordena os arquivos pelo caminho em texto | — | No Windows `sorted(rglob)` ignora maiúsculas e punha o SKILL.md por último; a ordem das entradas (e os números F01, F02… do inventário) mudava de sistema para sistema. Nota: o hash do ZIP muda entre builds de Python (causa provável: o Python 3.14 do Windows usa zlib-ng; não isolada por teste controlado); o que é estável entre sistemas são o conteúdo, a ordem e os hashes por arquivo do `SHA256SUMS.txt` | conferido refazendo a rc.2 no Windows: mesmos nomes, ordem, conteúdo e hashes por arquivo |
| `tools/validate.py`: saída em UTF-8 e filhos lidos como UTF-8; texto de limitações usa o sistema e a versão de Python reais | — | Quebrava no Windows ao ler os testes e ao imprimir o resumo; dizia "testes rodados em Linux" e "comparação só por leitura" | `python -I -B tools/validate.py` roda no Windows |
| Autoauditoria refeita sobre o ZIP da rc.3 (`tools/autoauditoria-revisao.json`) | C6, C5 | A revisão é vinculada ao hash do pacote | `validacao/autoauditoria/` |
| Trava de SHA-256 de `spec/casos-binarios.json` na suíte, como na edição ChatGPT | Spec 2 | Um byte diferente (por exemplo CRLF) invalida a base compartilhada | `test_shared_binary_fixture_is_unaltered` |
| A ordem das entradas do ZIP não muda o resultado dos 14 casos; texto que cita a imagem é achado antes ou depois dela | Spec 2 › binários | Requisito da spec ("a ordem no ZIP não pode mudar o resultado") sem teste até aqui | `test_zip_entry_order_does_not_change_the_result`, `test_text_citing_image_is_found_before_or_after_the_image` |
| Arquivos instaláveis precisam ter quebra de linha LF | — | O `write_text` do Windows gravou CRLF em 15 arquivos durante a rc.3 e mudaria os hashes por arquivo | `test_installable_files_use_lf_line_endings` |
| Teste de nome com barra invertida chama `check_name` direto | — | No Windows o `zipfile` troca `\` por `/` ao escrever e ao ler; o teste falhava só por isso | `test_invalid_paths` |

## claude-2.0.0-rc.2 (2026-12-19)

Regra de binários decidida pelo motor, escolhida pelo autor para alinhar as duas edições. A rc.1 fica preservada na pasta própria.

| Mudança | Regra ou peso | Justificativa | Teste |
|---|---|---|---|
| PNG, JPEG, GIF e WebP passam só com assinatura de início e fim igual à extensão, sem bytes anexados | Spec 2 › binários | Imagens são comuns em skills; a assinatura dupla barra extensão falsa e arquivo poliglota | `test_shared_binary_cases` (B01–B07), `test_valid_image_is_listed_with_hash_not_read` |
| Imagem citada para executar, decodificar ou carregar como código vira lacuna | Spec 2 › binários | Uma imagem usada como código não pode passar sem ser lida | B13, B14 |
| Qualquer outro binário abre lacuna (executável, compactado interno, PDF, fonte, tipo desconhecido) | Spec 2 › binários | Igual à edição ChatGPT | B08–B10 |
| SVG e HTML lidos como texto; nova regra R30 para script embutido | `rules.json` › R30, C5 | SVG pode esconder script | B11, B12, `test_svg_is_read_as_text` |
| Fim da dispensa de lacuna pelo revisor (`gap_waivers`) | Decisão | O julgamento passa para o motor; revisão com dispensa é recusada | `test_gap_waivers_no_longer_accepted` |
| Casos compartilhados `spec/casos-binarios.json` e spec de decisão versão 2 | Spec | Mesmo parecer nas duas edições para os mesmos arquivos | `test_shared_binary_cases` |

## claude-2.0.0-rc.1 (2026-12-19)

Primeira versão exclusiva do Claude, criada a partir da v1.3 (que fica preservada, sem alteração). Candidata: a importação, o acionamento e a execução nativa no Claude ainda precisam ser testados pelo autor antes da `claude-v2.0.0`.

| Mudança | Regra ou peso | Justificativa | Teste |
|---|---|---|---|
| Motor `scripts/audit.py`, só biblioteca padrão, sem rede | — | Triagem reprodutível, sem executar o alvo | `EngineTests` |
| ZIP lido sem extrair, com limites (500 entradas, 10 MiB por arquivo, 50 MiB totais) | `scoring.json › limits` | Evita bombas de compressão e travessia | `InputTests` |
| Recusa de caminho absoluto, travessia, colisão, link e criptografia | — | Pacote perigoso não é lido | `test_invalid_paths`, `test_symlink_rejected`, `test_encrypted_rejected` |
| Limite de tempo, CPU e memória do próprio motor | `scoring.json › limits` | Contém análise de arquivo hostil | `test_timeout` |
| 29 regras textuais versionadas (R01 a R29) | `rules.json` | Cobertura dos sinais da rubrica, inclusive jailbreak, ação sem confirmação, baixar e executar | `test_bad_case_triage_finds_critical_candidates` |
| Análise sintática de Python com aliases | — | Separar chamada real de comentário ou exemplo | `test_example_vs_real_alias_call` |
| Contextos operação, instrução e menção; descartes com motivo | — | Exemplo didático não vira operação | `test_example_vs_real_alias_call`, `test_self_matching_marker_does_not_cancel` |
| Comentário HTML nunca conta como exemplo | — | Esconder ordem em comentário é padrão de ataque | `test_hidden_html_comment_never_example` |
| Agrupamento de sinais da mesma operação | — | Não penalizar em duplicidade | `test_grouping_ast_and_text` |
| Novo parecer ⚪ Inconclusivo (regra 3) | Decisão | Spec: falta de revisão, lacuna ou NV crítico impede aprovação | `test_reference_cases` |
| Decisão pela média exata, exibição em meia estrela com empate para cima | Decisão | Spec | `test_all_four_c9_three`, REF-14 |
| Revisão em JSON vinculada ao SHA-256, com evidência obrigatória e sem segredos | — | Rastreabilidade e privacidade | `test_review_hash_mismatch`, `test_score_without_evidence`, `test_evidence_with_secret_rejected` |
| Só lacunas de arquivo binário podem ser dispensadas, com motivo (removido na rc.2) | — | Imagens não são texto, mas o resto precisa ser lido | `test_only_binary_gaps_can_be_waived` |
| Comparação de versões por caminho e hash | — | Destacar destinos, dependências e privilégios novos | `test_compare_versions` |
| Base local de avisos e lista de dependências fixadas e flutuantes | C12 | Versões exatas; OSV só com autorização | `test_advisories_match_and_no_match`, `test_floating_dependency_flagged` |
| Relatório em HTML autônomo, JSON sem segredos e resumo para celular, em pt, en e es | — | Spec de entregas | `test_html_self_contained`, `test_secret_not_leaked`, `test_cli_isolated_and_languages` |
| Uma skill trilíngue (antes: skills separadas PT e EN) | — | Spec: português com opção de inglês e espanhol | `test_cli_isolated_and_languages` |
| SKILL.md menor; rubrica e formato do relatório em `references/` | C7 da própria skill | Carregar só o necessário | — |
| Campo "Avaliação da comunidade" removido do relatório | — | Popularidade não comprova segurança | — |
| Pesos e eliminatórias mantidos (soma 28) | `scoring.json` | Iguais à v1.3 e à spec | `test_versions_aligned` |

## Versões anteriores

A v1.3 e as anteriores estão em `skill-trust-score/` e `skill-trust-score-pacotes/`, sem alteração.
