[Português](CONTRIBUTING.md) | **English**

# Contributing · Claude edition

1. This folder is the Claude edition only. Don't change the ChatGPT edition from here.
2. Share only `spec/decisao.md`, `spec/casos-referencia.json` and `spec/casos-binarios.json` between editions (the last one must stay byte-identical in both).
3. For every change, record in the CHANGELOG the rule or weight, the rationale and the affected test.
4. Every new rule needs a synthetic positive and negative test case.
5. Changing a weight, an eliminatory category or the decision means updating `scoring.json`, `spec/decisao.md`, `SKILL.md` and the reference cases.
6. For identical evidence the verdict must match the ChatGPT edition; explain any divergence in `DIFERENCAS.md` before a stable release.
7. Never use real client samples, real secrets or working malicious code.
8. Before proposing: run the tests, `tools/build.py` and `tools/validate.py`.
9. Versions: `claude-vX.Y.Z`. A candidate (`-rc.N`) becomes stable only after a native test in Claude.
10. **Changed content requires a new version.** Any change to a distribution file (install or source ZIP) gets a new version identifier: bump `VERSION` in `tools/build.py` and in `skill-trust-score/scripts/audit.py`, update the version files and the CHANGELOG. `python3 -I -B tools/build.py --freeze` records the version's content in `VERSIONS.json`; afterwards the build refuses different content under the same version. The record uses the SHA-256 of each file, not of the ZIP, because ZIP bytes change between Python builds. When announcing a version, give the SHA-256 of the distributed ZIPs.
11. Publishing to GitHub is the author's decision.
