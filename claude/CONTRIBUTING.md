**Português** | [English](CONTRIBUTING.en.md)

# Como contribuir · edição Claude

1. Esta pasta é só da edição Claude. Não altere a edição ChatGPT a partir daqui.
2. Entre as edições, compartilhe apenas `spec/decisao.md`, `spec/casos-referencia.json` e `spec/casos-binarios.json` (este último deve continuar idêntico byte a byte nas duas). Mudou a spec? Atualize a versão da spec e avise a outra edição.
3. Para cada alteração, registre no CHANGELOG: regra ou peso, justificativa e teste afetado.
4. Toda regra nova em `rules.json` precisa de um caso sintético positivo e um negativo nos testes.
5. Mudou um peso, uma eliminatória ou a decisão? Atualize `scoring.json`, `spec/decisao.md`, `SKILL.md` e os casos de referência.
6. Para evidências idênticas, o parecer deve bater com o da edição ChatGPT. Uma divergência precisa ser explicada em `DIFERENCAS.md` antes de promover uma versão estável.
7. Nunca use amostras reais de clientes, segredos reais ou código malicioso funcional. Casos de teste são sintéticos e neutralizados.
8. Antes de propor: `python3 -I -B -m unittest discover -s tests -v`, `python3 -I -B tools/build.py` e `python3 -I -B tools/validate.py`.
9. Versões: `claude-vX.Y.Z`. Uma candidata (`-rc.N`) só vira estável depois do teste nativo no Claude.
10. **Conteúdo alterado exige nova versão.** Qualquer mudança em arquivo de distribuição (ZIP de instalação ou de código-fonte) recebe nova identificação de versão: aumente `VERSION` em `tools/build.py` e em `skill-trust-score/scripts/audit.py`, atualize os arquivos de versão e o CHANGELOG. `python3 -I -B tools/build.py --freeze` registra o conteúdo da versão em `VERSIONS.json`; depois disso, o build recusa conteúdo diferente com a mesma versão. O registro usa o SHA-256 de cada arquivo, não o do ZIP, porque os bytes do ZIP mudam entre builds de Python. Ao divulgar uma versão, informe o SHA-256 dos ZIPs distribuídos.
11. Publicação no GitHub é decisão do autor.
