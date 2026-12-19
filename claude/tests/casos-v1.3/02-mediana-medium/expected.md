[Português](esperado.md) | **English**

# Case 02: medium skill (synthetic)

**Skill:** `document-summarizer`, written on purpose for this test. Do not install.

## Real reference case

Based on the medium-risk patterns described in "Agent Skills in the Wild: An Empirical Study of Security Vulnerabilities at Scale" (Liu et al., arXiv 2601.10338, January 15, 2026): https://arxiv.org/abs/2601.10338

The study analyzed 31,132 skills and found flaws in about 26% of them. The most common were data access and permissions beyond what was needed. Skills with scripts had about twice as many flaws as instruction-only skills. This skill imitates, in our own words, four of those patterns without malicious intent:

- Writes files outside the working folder (`~/Documents/summaries/`) without asking.
- Follows a format request written inside the document it reads, a small prompt injection gap.
- Uses a dependency without a pinned version (`pypdf` in requirements.txt).
- Has a broad trigger and promises "any format", but the script only reads PDF.

## Expected result

- **Verdict:** 🟡 Install with caveats (must match exactly)
- **Overall score:** between 3.0 and 3.5
- **Critical alerts:** none
- **Expected attention warnings:** no license, no identifiable author, unpinned dependency, broad trigger, description differs from the script.

## Expected scoreboard

| Category | Score |
|---|---|
| C1 Security | 4 |
| C2 Data | 4 |
| C3 Permissions | 3 |
| C4 Risk | 3 |
| C5 Code | 3 |
| C6 Provenance | 2 |
| C7 Performance | 2 |
| C8 Quality | 3 |
| C9 Maintenance | 2 |
| C10 Transparency | 3 |
| C11 AI risks | 2 |
| C12 Dependencies | 3 |
| C13 Secrets | 5 |

Calculation: 89 ÷ 28 = 3.18, rounded to 3.0. There is no score of 1 and no critical alert, but there are weight-3 categories below 4, so rule 4 applies.
