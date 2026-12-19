[Português](CHANGELOG.md) | **English**

# Changelog · Claude edition

## claude-2.0.0-rc.5 (2026-12-19)

Documentation and version only. Same decision rule, weights, detectors and 14 binary cases as rc.4. rc.4 stays preserved in its own folder; under the versioning rule, any content change in the packages needs a new version.

- `INSTRUCOES-GPT.md` removed from the package. It was the work request that led to ChatGPT edition 2.2.0-gpt.1 and has served its purpose; the rule it described is in the spec and in the 14 shared cases.
- `DIFERENCAS.md` no longer points to `INSTRUCOES-GPT.md` or to an internal document that is not part of the repository.
- `DIFERENCAS.md`: the "what was tested" statement now cites the 50 tests on Python 3.14.4 on Windows 11 (it cited rc.3's 47 tests).

## claude-2.0.0-rc.4 (2026-12-19)

First frozen version. Same decision rule, weights and 14 binary cases as rc.3. rc.3 was never frozen: its source ZIP was generated with four different contents under the same name (SHA-256 `c0cad7b8…`, `e55999cb…`, `414a44cb…`, `aa886a17…`) and its installer with two (`238acb08…`, `ad80c1ac…`). Under the new rule that requires different identifiers, so rc.3 stays only as a preserved folder and rc.4 is the reference.

- Changed content requires a new version: `VERSIONS.json` records the manifest (SHA-256 per file) of each frozen version; `tools/build.py` gains `--freeze` and refuses (exit code 2) different content under a frozen version. ZIP compression changes between Python builds, so the ZIP hash is not an identity; the content is.
- Decision spec ratified by the author on 2026-12-19; known limitation on XML namespaces recorded (namespaces and DTD go to the next joint revision, after publication).
- `validate.py` shows whether the version is frozen or a draft.

## claude-2.0.0-rc.3 (2026-12-19)

Alignment with the ChatGPT edition 2.2.0-gpt.1, plus fixes. rc.2 is preserved in its own folder. The decision rule, weights and the 14 binary cases did not change.

- Program output is always UTF-8. With redirected output on Windows (cp1252) the verdict emoji (⚪) crashed the program with `UnicodeEncodeError` and exit code 1.
- R17 no longer flags the default SVG `xmlns` (`http://www.w3.org/2000/svg`); any other `http://` is still flagged. The ChatGPT edition already excluded it (B12).
- Decision spec now carries the binary clarifications from the ChatGPT edition and a "Origem da redação" section; `spec/decisao.md` is the reference wording (to be ratified by the author).
- SKILL.md: without the engine, the image exception does not apply.
- Docs updated: the ChatGPT edition is 2.2.0-gpt.1, adopted spec 2 and also shares `casos-binarios.json`; rule count corrected to 30; 47 tests.
- `tools/build.py` sorts files by text path. On Windows `sorted(rglob)` ignored case and put SKILL.md last, changing the entry order (and the F01, F02… inventory numbers) between systems. The ZIP hash changes between Python builds (probable cause: Python 3.14 on Windows uses zlib-ng; not isolated by a controlled test); content, order and the per-file hashes in `SHA256SUMS.txt` are what stay stable.
- `tools/validate.py` reads children and prints as UTF-8, and states the real OS and Python version in its limitations.
- Self-audit redone on the rc.3 ZIP.
- New tests: SHA-256 guard for `spec/casos-binarios.json` (as in the ChatGPT edition), ZIP entry order does not change results, and installable files must use LF line endings (47 tests in total).
- The test for backslash names calls `check_name` directly (Windows `zipfile` converts `\` to `/`).

## claude-2.0.0-rc.2 (2026-12-19)

Binary rule decided by the engine, chosen by the author to align both editions.

- PNG, JPEG, GIF and WebP pass only when the start and end signatures match the extension, with no appended bytes, and no file tells Claude to run, decode or load the image as code. They are listed as "checked by type, content not read", with SHA-256.
- Any other binary opens a gap and the verdict is Inconclusive, as in the ChatGPT edition.
- SVG and HTML are read as text; new rule R30 flags embedded scripts.
- The reviewer can no longer waive gaps.
- Shared spec version 2 and shared cases `spec/casos-binarios.json` (B01–B14).

## claude-2.0.0-rc.1 (2026-12-19)

First Claude-only version, built from v1.3 (kept unchanged). Release candidate: native import, triggering and execution in Claude still need the author's test before `claude-v2.0.0`.

- Standard-library Python engine (`scripts/audit.py`), no network; reads ZIPs without extracting, with entry, size, time, CPU and memory limits.
- Rejects absolute paths, traversal, name collisions, links and encryption.
- 29 versioned text rules plus Python AST with alias resolution; operation, instruction and mention contexts; discarded signals listed with a reason.
- New ⚪ Inconclusive verdict; decision on the exact average; half-star display with ties rounded up.
- Review JSON bound to the target's SHA-256, with mandatory evidence and no secrets.
- Version comparison, local advisory base, pinned and floating dependency listing.
- Self-contained HTML, sanitized JSON and mobile summary in pt, en and es.
- One trilingual skill instead of separate PT and EN skills.
- Weights and eliminatory categories unchanged (total 28).

See the Portuguese changelog for the rule, weight, rationale and test of each change.
