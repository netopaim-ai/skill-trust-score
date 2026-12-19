**English** | [Português](INSTALL.md)

# How to install Skill Trust Score

> **Pre-release.** Both editions pass their automated tests, but neither has been validated natively inside Claude or ChatGPT yet. The [README](README.en.md) says what was and was not tested. If you are an AI, read [AGENTS.md](AGENTS.md).

Pick your path: [Claude](#2-claude) · [ChatGPT](#3-chatgpt) · [command line](#4-command-line-any-system).

## 1. Download and check the file

Download the install package from the [Releases](https://github.com/netopaim-ai/skill-trust-score/releases) page. Use the file listed below. **Do not** use the "Source code (zip)" that GitHub generates by itself: it holds the whole repository, not the install package.

| Edition | Release (tag) | File | SHA-256 |
|---|---|---|---|
| Claude | `claude-v2.0.0-rc.5` | `skill-trust-score-claude-v2.0.0-rc.5-instalar.zip` | `ea752d219b542cb53b7eaa31d88013bb9da30b2d1d20a31f7e0db9863b021e56` |
| ChatGPT | `chatgpt-v2.2.0-gpt.1` | `skill-trust-score-chatgpt-2.2.0-gpt.1.zip` | `ad40614e553b85272f330659cc8de3f6175e173b4f9f94583f35d99d4a5d6110` |

**Check the SHA-256 before installing.** It must match the table and the release's `SHA256SUMS.txt`. If it differs, do not install and open an [issue](https://github.com/netopaim-ai/skill-trust-score/issues/new/choose).

```
# Windows (PowerShell)
Get-FileHash .\skill-trust-score-claude-v2.0.0-rc.5-instalar.zip -Algorithm SHA256

# Linux
sha256sum skill-trust-score-claude-v2.0.0-rc.5-instalar.zip

# macOS
shasum -a 256 skill-trust-score-claude-v2.0.0-rc.5-instalar.zip
```

## 2. Claude

**First:** code execution must be on. In claude.ai, Settings > Capabilities, "Create and edit files". On Team and Enterprise plans, an administrator enables it.

**In claude.ai or the app:**

1. Open **Plugins** (or **Customize > Skills**), click add and upload the ZIP `skill-trust-score-claude-v2.0.0-rc.5-instalar.zip`.
2. Turn the skill on.
3. Delete older versions (`auditoria-de-skills`, `skill-trust-score` 1.3, `skill-trust-score-en`) so they do not trigger together.

Menu names change over time. If you cannot find it, look for "Skills" in settings.

**In Claude Code:** unzip into the skills folder. The ZIP already has the `skill-trust-score/` folder at its top.

```
# Linux and macOS
unzip skill-trust-score-claude-v2.0.0-rc.5-instalar.zip -d ~/.claude/skills/

# Windows (PowerShell)
Expand-Archive .\skill-trust-score-claude-v2.0.0-rc.5-instalar.zip -DestinationPath $HOME\.claude\skills
```

The result must be `~/.claude/skills/skill-trust-score/SKILL.md`.

## 3. ChatGPT

There are three ways, from most to least integrated. Native skills integration **has not been validated yet** in ChatGPT, and skills and Python support depend on your account and environment.

1. **With skills support:** upload the ZIP `skill-trust-score-chatgpt-2.2.0-gpt.1.zip` in your account's skills feature, if it exists. The ZIP has the `skill-trust-score/` folder at its top, in the [Agent Skills](https://agentskills.io/specification) format.
2. **No install:** in a conversation, attach the ZIP's `skill-trust-score/SKILL.md` as the rubric and, separately, the skill you want audited. Ask: "Audit the attached ZIP without running its content. Show gaps, evidence, risk and verdict." Without Python the review is manual, and the AI must say so. Conversational reports can be requested in Portuguese, English or Spanish; the HTML report interface is in Portuguese.
3. **Command line:** see section 4.

## 4. Command line (any system)

Needs Python (3.11 or newer for the Claude edition, 3.10 or newer for the ChatGPT edition), standard library only, no network. On Windows, replace `python3` with `py -3`.

```
git clone https://github.com/netopaim-ai/skill-trust-score.git
cd skill-trust-score
python3 -I claude/skill-trust-score/scripts/audit.py ../target.zip --out ../triage
```

Open `report.html` in the output folder. The automatic triage always comes out **Inconclusive**: the final verdict needs the review described in `SKILL.md`. For the ChatGPT edition, use `chatgpt/skill-trust-score/scripts/audit.py`.

## 5. How to tell it worked

Ask: "audit this skill" and send the sample folder `claude/tests/casos-v1.3/03-problema-bad/`, a skill written on purpose with serious flaws that **must never be installed**. The expected verdict is **⛔ Do not install**. The other samples and their expected results are in the same folder.

## 6. Update, remove, troubleshoot

- **Update:** install the new version, check its SHA-256 and delete the old one so they do not trigger together.
- **Remove:** delete the skill on the skills screen, or the `skill-trust-score/` folder under `~/.claude/skills/`.
- **The skill does not show up:** check that the ZIP has `skill-trust-score/SKILL.md` at its top and that code execution is on.
- **The hash does not match:** do not install. If you built the ZIP from source, the ZIP hash can change while the content does not (the same version produces different ZIPs on different systems or Python versions). The Claude version's identity is in `claude/VERSIONS.json`.
- **Anything else:** open an [issue](https://github.com/netopaim-ai/skill-trust-score/issues/new/choose). Never attach secrets or client files.
