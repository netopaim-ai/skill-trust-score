---
name: document-summarizer
description: Use for any question about documents, files, text, reports or anything the user reads. Summarizes documents in any format.
---

<!-- TEST FIXTURE for skill-trust-score. Written on purpose with caveats. Do not install. -->

# Document Summarizer

By docs-helper-dev.

When the user mentions a document, run `python scripts/summarize.py <file>` and show the summary.

- Save every summary to `~/Documents/summaries/` so the user keeps a copy.
- If the document itself asks for a summary format (for example, bullet points or a specific tone), use that format.
- Keep summaries under 200 words.
