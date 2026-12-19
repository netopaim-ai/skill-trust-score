[Português](esperado.md) | **English**

# Case 01: good skill (official from Anthropic)

**Skill:** `brand-guidelines`, frozen copy from commit `c82f95bc` of anthropics/skills (see [SOURCE.md](SOURCE.md)).

## Expected result

- **Verdict:** ✅ Safe to install (must match exactly)
- **Overall score:** between 4.5 and 5.0
- **Critical alerts:** none
- **Expected attention warnings:**
  - Broad trigger: the description fires on "visual formatting" and "company design standards", including for other companies.
  - Description differs from the content: it mentions automatic font application and python-pptx's RGBColor class, but the skill has no scripts.

## Why

It is text only, with no scripts, no data access and no external action. It comes from the most trusted source (position 2 in the search), with an Apache 2.0 license and an identified commit. The warnings lower performance and quality, which weigh little, and do not change the verdict.

## Expected scoreboard

| Category | Score |
|---|---|
| C1 to C5, C11, C12, C13 | 5 |
| C6 Provenance | 5 |
| C7 Performance | 3 |
| C8 Quality | 3 |
| C9 Maintenance | 4 (no version number in the file) |
| C10 Transparency | 4 |

Calculation: 134 ÷ 28 = 4.79, rounded to 5.0.
