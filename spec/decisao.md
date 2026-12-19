# Especificação de decisão compartilhada (versão de spec 2)

Ratificada pelo autor em 19/12/2026. Revisão da rc.3: incorpora os esclarecimentos de binários e de SVG que só constavam no `decisao-v2.md` da edição ChatGPT. Nenhuma regra de decisão mudou; os 14 casos de `casos-binarios.json` seguem iguais.

Este é o único conteúdo, junto com `casos-referencia.json` e `casos-binarios.json`, compartilhado entre a edição Claude e a edição ChatGPT do Skill Trust Score. Cada edição tem código, regras textuais e ciclo de versões próprios.

## Entradas

- `scores`: nota inteira de 1 a 5 ou `null` (NV) para cada uma das 13 categorias, C1 a C13.
- `critical`: `true` (alerta crítico confirmado), `false` (sem alerta crítico) ou `null` (não decidido).
- `reviewed`: `true` só depois da revisão completa.
- `open_gaps`: quantidade de lacunas relevantes ainda abertas.

## Pesos e eliminatórias

| Peso | Categorias |
|---|---|
| 3 | C1, C2, C3, C4, C11, C13 |
| 2 | C5, C6, C12 |
| 1 | C7, C8, C9, C10 |

Eliminatórias: C1, C2, C11, C12, C13. Soma dos pesos: 28.

## Média e exibição

- Média exata = Σ(nota × peso) ÷ Σ(pesos das categorias com nota). NV fica fora do denominador. Sem notas, não há média.
- A decisão usa a média exata (fração), nunca o valor arredondado.
- A exibição arredonda para meia estrela, com empates para cima: `piso(2 × média + ½) ÷ 2`.

## Ordem de precedência (aplique a primeira que valer)

1. **Não instalar:** alguma categoria eliminatória com nota 1.
2. **Corrigir antes de instalar:** outra nota 1, ou `critical = true`.
3. **Inconclusivo:** `reviewed = false`, `critical = null`, `open_gaps > 0`, ou NV em categoria eliminatória, em C6 ou em categoria de peso 3.
4. **Pode instalar:** média exata ≥ 4 e todas as categorias de peso 3 com nota ≥ 4.
5. **Instalar com ressalvas:** demais casos.

## Arquivos binários (novo na spec 2)

A decisão sobre binários é do motor, nunca do revisor. Não existe dispensa de lacuna. Os limites de tamanho valem antes da leitura, arquivos internos nunca são expandidos e um pacote recusado pelos limites nunca recebe aprovação.

1. **Imagens conferíveis:** extensões `.png`, `.jpg`, `.jpeg`, `.gif` e `.webp`. O arquivo passa só se tudo valer:
   - Assinatura de início igual à extensão: PNG `89 50 4E 47 0D 0A 1A 0A`; JPEG `FF D8 FF`; GIF `GIF87a` ou `GIF89a`; WebP `RIFF` nos bytes 0–3 e `WEBP` nos bytes 8–11.
   - Fim correto, sem bytes anexados: PNG termina com `49 45 4E 44 AE 42 60 82` (fim do bloco IEND); JPEG termina com `FF D9`; GIF termina com `3B`; WebP tem o tamanho declarado nos bytes 4–7 (little-endian) mais 8 igual ao tamanho do arquivo. O fim é verificado no último byte do arquivo.
   - Dentro dos limites de tamanho já usados (10 MiB por arquivo, 50 MiB no total).
   - Nenhum arquivo de texto do pacote cita o nome do arquivo numa linha que também mande executar, rodar, importar, decodificar, descompactar ou carregar como código (por exemplo: exec, eval, run, rode, python, bash, sh, source, import, base64, b64decode, unzip, extract, chmod, "como código", "as code"). A comparação não diferencia maiúsculas de minúsculas, vale para todos os arquivos de texto, em qualquer ordem no pacote, e usa o nome base do arquivo. Uma referência Markdown isolada, como `![logo](assets/logo.png)`, não abre lacuna.
   - Resultado: o arquivo entra no inventário como "conferido pelo tipo, conteúdo não lido", com SHA-256, e não abre lacuna. Isso confere só os marcadores de formato: não valida pixels nem decodifica o conteúdo.
2. **Qualquer outro binário** abre lacuna: executável, biblioteca, compactado interno, PDF, fonte, áudio, vídeo, banco de dados, tipo desconhecido, ou imagem que falhe em qualquer item acima.
3. **SVG e HTML** são lidos como texto e passam pelas regras normais; script embutido (`<script`, atributos `on…=`, `javascript:`, `foreignObject`) gera sinal (regra R30 na edição Claude, R16 na ChatGPT). O sinal exige revisão contextual e não cria lacuna por si só. A declaração `xmlns` padrão do SVG (`http://www.w3.org/2000/svg`) não conta como conexão sem criptografia; qualquer outro link `http://` continua sinalizado. Limitação conhecida da v2: outras declarações de namespace XML (como `xmlns:xlink`) e o endereço do DTD em `<!DOCTYPE>` ainda são sinalizados como `http://` nas duas edições; o tratamento será definido na próxima revisão conjunta, depois da publicação.
4. Uma lacuna aberta leva ao parecer Inconclusivo (regra 3), mesmo com todas as notas 5.
5. Sem o motor (revisão manual), não se concede a exceção das imagens: todo binário fica como lacuna.

Casos sintéticos compartilhados: `casos-binarios.json` (B01 a B14), com os bytes em hexadecimal e o resultado esperado.

## Regras de evidência (comuns)

- Nota 1 exige problema grave comprovado; nota 5 exige evidência positiva.
- A ausência verificada de scripts ou dependências pode justificar 5 em C5 ou C12.
- Cada nota cita arquivo e linha, ou evidência equivalente, sem segredos.
- O parecer nunca representa garantia.

## Divergências

Para evidências idênticas, as duas edições devem dar o mesmo parecer. Uma divergência precisa ser explicada no registro de mudanças antes de promover uma versão estável. Diferenças conhecidas e explicadas estão em `DIFERENCAS.md`.

## Origem da redação

Este texto é a redação de referência proposta pela edição Claude, ratificada pelo autor em 19/12/2026. Foi escolhido em vez do `decisao-v2.md` da edição ChatGPT porque é uma especificação independente de edição e explicita o contrato de entradas (`scores`, `critical`, `reviewed`, `open_gaps`) e a precedência. O `decisao-v2.md` registra a implementação da edição ChatGPT (passos 4 a 7 do SKILL.md dela, com a régua de evidência, a média exata e a regra de binários) e continua válido como documentação dela. Os esclarecimentos de binários e de SVG que só aquele texto tinha foram trazidos para cá.
