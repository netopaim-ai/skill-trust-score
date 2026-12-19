[Português](README.md) | **English**

# 🔍 Skill Trust Score · Claude edition

**Version claude-2.0.0-rc.5** (release candidate; suggested tag `claude-v2.0.0-rc.5`) · MIT License · José Roberto Paim Neto (contato@nptecnologia.com.br)

A Claude skill that **tests the trustworthiness and security of another skill before you install it**. It reads everything without running anything, combines an automatic engine with Claude's review, and gives a verdict backed by file-and-line evidence. Conversational reports in Portuguese (default), English or Spanish.

This is the Claude-only edition. The ChatGPT edition (2.2.0-gpt.1) is separate, with its own code and release cycle. Both share only the decision specification (`spec/decisao.md`), the synthetic reference cases (`spec/casos-referencia.json`) and the binary cases (`spec/casos-binarios.json`, byte-identical). For the same files and the same review, both give the same verdict.

## Verdict

| Order | Condition | Verdict |
|---|---|---|
| 1 | Score 1 in C1, C2, C11, C12 or C13 | ⛔ Do not install |
| 2 | Any other score 1 or a confirmed critical alert | 🛠️ Fix before installing |
| 3 | Review incomplete, relevant gap, or NV in an eliminatory, C6 or weight-3 category | ⚪ Inconclusive |
| 4 | Exact average ≥ 4 and every weight-3 category ≥ 4 | ✅ Safe to install |
| 5 | Otherwise | 🟡 Install with caveats |

Automatic triage is always Inconclusive. A verdict is never a guarantee.

## Install in Claude

Requires code execution ("Create and edit files" in Settings > Capabilities on claude.ai; enabled by an admin on Team and Enterprise).

1. Use `skill-trust-score-claude-v2.0.0-rc.5-instalar.zip`, which contains only the `skill-trust-score/` folder.
2. In Claude, open Plugins (or Customize > Skills), add, and upload the ZIP.
3. Turn the skill on and delete older versions so they don't trigger together.
4. Ask: "audit this skill in English" with a ZIP attached.

In Claude Code, copy the `skill-trust-score/` folder to `~/.claude/skills/`.

## Command line

Python 3.11+ (tested on 3.11, 3.12 and 3.13 on Linux and on 3.14 on Windows), standard library only, no network.

```
python3 -I skill-trust-score/scripts/audit.py ../target.zip --out ../triage --lang en
python3 -I skill-trust-score/scripts/audit.py ../target.zip --review ../review.json --out ../final --lang en
```

## Tests and packages

```
python3 -I -B -m unittest discover -s tests -v
python3 -I -B tools/build.py
python3 -I -B tools/build.py --freeze   # freezes the current version in VERSIONS.json
python3 -I -B tools/validate.py
```

Changed content requires a new version: the build refuses to change a frozen version (see `CONTRIBUTING.en.md`, item 10).

See `DIFERENCAS.md` (Portuguese) for what changed from v1.3 and how this edition differs from the ChatGPT edition.
