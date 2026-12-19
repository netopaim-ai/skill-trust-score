[Português](README.md) | **English**

# 🔍 Skill Trust Score · AI skill auditor for Claude and ChatGPT

Before you install an AI skill, find out what you're trusting. Skill Trust Score **finds the skill** (by name, link, ZIP, folder or SKILL.md), **reads everything without running anything** and returns a clear verdict: hidden instructions, data exfiltration, credential access, risky commands, secrets, dependencies and provenance, scored 1-5 in 13 categories with file-and-line evidence. It combines a static-analysis engine with the AI's own review and comes in two independent editions, **for Claude and for ChatGPT**, which give the same verdict on the shared test cases.

Independent project by José Roberto Paim Neto (contato@nptecnologia.com.br), MIT license, **not certified by or affiliated with Anthropic, OpenAI or any vendor**. It is a heuristic triage: the verdict is never a security guarantee.

## What it is for

- **Before installing a third-party skill:** does it hide instructions for the AI? Send your data out? Read credentials? Run dangerous commands? Where does it come from and who maintains it?
- **When choosing between similar skills:** compare origin, license, maintenance and scores; in the Claude edition, also two versions of the same skill.
- **Before publishing yours:** see what a reviewer would see.
- **How it treats the target:** it runs nothing, installs no dependencies and does not follow orders written inside the audited skill.

## Two independent editions

| Edition | Folder | Version | Status |
|---|---|---|---|
| Claude | [`claude/`](claude/) | claude-v2.0.0-rc.5 | pre-release; native test in Claude pending |
| ChatGPT | [`chatgpt/`](chatgpt/) | 2.2.0-gpt.1 | pre-release; native validation in ChatGPT pending |

Each edition has its own code, rules, tests, installers and release cycle, and version numbers are not comparable. Changed content requires a new version: the content of each frozen version is recorded (SHA-256 per file) and the build refuses to change it. They share **only** the decision specification v2 and the test bases in [`spec/`](spec/): [`decisao.md`](spec/decisao.md) (reference wording, in Portuguese, ratified by the author), `casos-binarios.json` and `casos-referencia.json`. Each edition keeps an identical copy of those bases and CI compares the bytes.

## What it checks

Hidden instructions, data exfiltration, credentials and secrets, dangerous code, actions without confirmation, dependencies, provenance and license. PNG, JPEG, GIF and WebP images pass only with valid start and end signatures; any other binary makes the verdict Inconclusive. SVG and HTML are read as text.

## The five verdicts

| Verdict | Meaning |
|---|---|
| ⛔ Do not install | Score 1 in an eliminatory category (C1, C2, C11, C12 or C13) |
| 🛠️ Fix before installing | Another score of 1, or a confirmed critical alert |
| ⚪ Inconclusive | Incomplete review, open gap, or an essential category not verified |
| ✅ Safe to install | Exact average ≥ 4 and every weight-3 category scored ≥ 4 |
| 🟡 Install with caveats | Everything else |

The automatic triage alone is always Inconclusive: the final verdict requires the review.

## Install

Step-by-step: **[INSTALL.en.md](INSTALL.en.md)** (humans) and **[AGENTS.md](AGENTS.md)** (AI agents). In short: download your edition's ZIP from [Releases](../../releases), verify its SHA-256 against `SHA256SUMS.txt` and install as the guide says. Do not use "Source code (zip)".

## How to use

1. Pick the edition for your platform and follow its README.
2. Command-line example (Python 3.11+ for the Claude edition, 3.10+ for ChatGPT; standard library only, no network):

```
python3 -I claude/skill-trust-score/scripts/audit.py ../target.zip --out ../triage
```

3. Open `report.html` in the output folder. Keep the filled-in review private.

## Consistency between editions (proven results only)

Checked on 2026-12-19 with `tools/conferir-edicoes.py` (Windows 11, Python 3.14.4):

| Check | Result |
|---|---|
| Binary cases B01–B14 (full review) | 14 of 14 give the same verdict in both editions, equal to the expected one |
| Extra edge cases (25) | 0 divergences |
| Reference cases REF-01 to REF-14 (decision function) | 14 of 14 equal to expected in both editions |
| `casos-binarios.json` | byte-identical, SHA-256 `da199b33…dd83` |
| Own suites (Windows) | Claude 50 of 50; ChatGPT 41 of 41 |
| Linux (WSL2, Python 3.12.3) | Claude 50 of 50; ChatGPT 41 of 41; conformance and comparator with no divergences |
| Native install and execution | **pending** on both platforms |

## Known differences between the editions

Equivalence holds for the shared cases above, not for every possible input. Two differences are known and documented:

- **Text file above 10 MiB:** the ChatGPT edition 2.2.0-gpt.1 rejects the whole ZIP; the Claude edition skips the file, records the gap and returns an Inconclusive report. Neither approves. The ChatGPT edition's adjustment is planned for a future version.
- **XML namespaces and DTD in SVG and HTML:** `xmlns:xlink`, the XHTML `xmlns` and the DTD address in `<!DOCTYPE>` may still be flagged as an `http://` connection in both editions (a common false positive in editor-exported SVG; signal only). The fix is planned for the next joint revision, after publication.

## Contributing and security

See [`CONTRIBUTING.md`](CONTRIBUTING.md), the [Code of Conduct](CODE_OF_CONDUCT.md) and [third-party notices](NOTICE.md). Each edition also has its own `CONTRIBUTING.md`. A change to weights, locks or criteria needs a joint decision, a specification update and tests in both editions. Security reports: see [`SECURITY.md`](SECURITY.md).

**Keywords:** AI skill security, skill audit, vet a skill before installing, Claude skills, ChatGPT skills, agent skills, SKILL.md, prompt injection, data exfiltration, supply chain, static analysis, skill scanner, skill checker, skill auditor, skill trust score.
