# Skill Trust Score

**Auditoria pré-instalação de skills de IA em português.** Versão 2.2.0-gpt.1 · MIT · José Roberto Paim Neto

Que dados a skill lê? Para onde podem ir? Que ações dependem de confirmação? O auditor localiza sinais nos arquivos do ZIP. Um revisor interpreta o contexto e registra evidências para 13 critérios. A decisão segue regras reproduzíveis.

## Escolha como usar

- **Assistente com suporte a skills** — use o ZIP de instalação da [release](https://github.com/netopaim-ai/skill-trust-score/releases) quando publicado, ou a pasta skill-trust-score. A estrutura segue [Agent Skills](https://agentskills.io/specification). Esta edição se destina ao ChatGPT. Instalação, acesso a arquivos e Python dependem do ambiente. A integração nativa ainda requer validação no ChatGPT.
- **Conversa sem instalação** — forneça o SKILL.md confiável como rubrica e o alvo separadamente. Peça “Audite o ZIP anexo sem executar o conteúdo. Mostre lacunas, evidências, risco e parecer em português.” Sem Python, declare revisão manual.
- **Linha de comando** — Python 3.10+ recomendado, biblioteca padrão. Execute na raiz deste repositório em ambiente isolado. No Windows, substitua python por py -3 se necessário.

## Primeira análise

Coloque a amostra fora do repositório e use uma pasta de saída inédita cujo diretório pai já exista.

    python -I skill-trust-score/scripts/audit.py ../alvo.zip --out ../triagem

Abra report.html e expanda os critérios. report.json contém inventário, hashes e a primeira ocorrência de cada regra por arquivo. F01 indica o primeiro arquivo regular na ordem do ZIP. Os nomes e trechos originais são omitidos por privacidade. A primeira rodada retorna Inconclusivo mesmo com zero sinais.

## Revisão e decisão

Copie review.json da triagem para ../parecer.json. Preserve sha256. Use a tabela do SKILL.md e examine também o que as regras não detectam. Para cada categoria, preencha scores com inteiro de 1 a 5 ou null e evidence com referência sanitizada, por exemplo “F02 L18–24 · exige confirmação antes do envio”. Registre falsos positivos. Defina critical como true se confirmar alerta crítico, false caso contrário. Defina reviewed como true somente após concluir a revisão. Mantenha o parecer privado.

    python -I skill-trust-score/scripts/audit.py ../alvo.zip --review ../parecer.json --out ../conclusao

O novo review.json é um modelo em branco. Preserve o parecer preenchido. O programa verifica formato básico e vínculo ao ZIP. A qualidade da evidência depende do revisor.

A média usa somente critérios avaliados, ponderados de 1 a 3. A exibição arredonda para meia estrela. Aplique a primeira condição válida.

| Condição | Parecer |
|---|---|
| Nota 1 em C1, C2, C11, C12 ou C13 | Não instalar |
| Outra nota 1 ou alerta crítico confirmado | Corrigir antes de instalar |
| Revisão incompleta, lacuna de leitura, C6, critério eliminatório ou peso 3 sem nota | Inconclusivo |
| Média exata ≥ 4 e notas de peso 3 ≥ 4 | Pode instalar |
| Demais casos | Instalar com ressalvas |

Exemplo sintético — doze notas 5 e C13 com nota 1 resultam em Não instalar. A média não supera essa trava.

## Escopo técnico

15 regras textuais em rules.json e R16 para SVG e HTML no motor. Pesos em scoring.json. ZIP simples sem comentário, até 50 MiB de entrada e de conteúdo descompactado, até 500 entradas, índice de até 1 MiB e 10 MiB por arquivo. Métodos armazenado ou Deflate. Exceto imagens aprovadas pelo motor, arquivos binários identificados, texto incompatível com UTF-8 e compactados internos reconhecidos deixam lacunas. Formatos não suportados podem encerrar a leitura com erro. Código de saída zero significa relatório produzido, inclusive com reprovação.

O motor não executa a amostra, não consulta bases de vulnerabilidades, não autentica autores e não analisa comportamento em tempo de execução. Padrões podem perder variações ou sinalizar exemplos legítimos. A nota é uma rubrica heurística, sem calibração estatística. Consulte [SECURITY.md](SECURITY.md).

## Desenvolvimento

    python -B -m unittest discover -s tests -v
    python build.py

Contribuições devem incluir casos sintéticos positivos e negativos, limites conhecidos e justificativa de mudanças nos pesos. Nunca use amostras de clientes. Consulte [as notas desta versão](CHANGELOG.md).

## Decisão v2

Consulte [a especificação](specification/decisao-v2.md). O inventário distingue texto, imagem conferida por tipo e lacuna. O motor cruza referências em todos os textos antes do parecer. A regra 3 mantém o resultado inconclusivo com qualquer lacuna, salvo bloqueio anterior mais restritivo. Nenhuma nota ou campo de revisão remove lacunas.

Os testes B01–B14 usam tests/casos-binarios.json sem alterações. O teste verifica o hash original antes de construir cada ZIP a partir do hexadecimal, incluindo files._skill_extra. Execute python -B -m unittest discover -s tests -v. Veja TESTES.txt para os resultados. B12 motivou a exclusão do namespace SVG padrão da detecção de conexões HTTP em SVG e HTML. Links reais continuam sinalizados.
