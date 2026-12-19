# Contribuindo · Contributing

**Português.** Obrigado por ajudar! O que mais ajuda: relatos de **falsos positivos** (skill boa marcada como risco) e **falsos negativos** (skill perigosa que passou), sempre com um caso mínimo e sintético, sem segredos.

## Como contribuir
1. Abra uma issue usando um dos formulários. Vulnerabilidades: veja [SECURITY.md](SECURITY.md), não use issues públicas.
2. Para mudar código: faça um fork, crie um branch e abra um pull request pequeno e focado.
3. Rode os testes antes:
   - `cd claude && python3 -I -B -m unittest discover -s tests`
   - `cd chatgpt && python3 -B -m unittest discover -s tests`
   - `python3 -I -B -X utf8 tools/conferir-edicoes.py .` (as duas edições devem dar o mesmo parecer; 0 divergências)
4. Mudou regra de decisão? Altere `spec/` **e as duas edições** no mesmo PR, com testes.

## Regras do projeto
- Sem dependências de terceiros e sem acesso à rede no auditor. Nunca executar o conteúdo auditado.
- **Versão congelada não se edita**: conteúdo alterado exige nova versão (veja `claude/VERSIONS.json`).
- UTF-8, quebras de linha LF, documentação em português (Brasil), com inglês onde indicado.
- Não prometa segurança: é triagem heurística.

## Releases (mantenedor)
Cada edição tem tag própria (`claude-v…`, `chatgpt-v…`). O release inclui os ZIPs e um `SHA256SUMS.txt`; o hash do ZIP pode variar entre sistemas, a identidade do conteúdo está no manifesto (`VERSIONS.json`).

---

**English.** Thanks for helping! Most valuable: reports of **false positives** and **false negatives** with a minimal synthetic case, no secrets.

1. Open an issue with one of the forms. Vulnerabilities: see [SECURITY.md](SECURITY.md), not public issues.
2. For code: fork, branch, small focused pull request.
3. Run the test suites and `tools/conferir-edicoes.py` (see commands above).
4. Decision-rule changes go in `spec/` **and both editions** in the same PR, with tests.
5. Frozen versions are never edited: changed content needs a new version. No third-party dependencies, no network access, never execute audited content. UTF-8, LF.

Participation is governed by the [Code of Conduct](CODE_OF_CONDUCT.md).
