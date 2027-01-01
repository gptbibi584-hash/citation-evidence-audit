# Citation Evidence Audit  
**主張版本綁定的學術引文與證據查核工具**

Local-first, dependency-free research preview. Designed for researchers, editors, and agent workflows that need to keep claim-level evidence aligned with the actual version of a manuscript.

> A real DOI does not establish that a paper supports your sentence. A verified quotation does not establish that your inference is valid. A revision should never silently inherit its old evidence verdict.

## Core contribution / 核心貢獻

**Version-bound claim–evidence record 主張版本綁定證據紀錄**

Rather than treating a bibliography pass as a paper pass, the workflow separates bibliographic identity, source access/version, literal quotation grounding, declared semantic judgment, and independent review. It creates a reproducible link between the *exact* assessed claim, source version, PDF/printed page, excerpt, reason and current record digest.

A changed population, denominator, number, causal statement or negation requires re-examination. Any modification to the structured record invalidates its old review fingerprint. This is a contribution of this project's evidence-led research workflow and implementation, not a claim of world's-first novelty.

| Gate | What this tool does | What remains human |
|---|---|---|
| Bibliography | Compare supplied Crossref/DataCite metadata fields and detect conflicts | Authenticate records, exact versions and publisher notices |
| Evidence location | Check literal quotation against supplied page text; record page and claim digests | Compare actual PDF or archival image and assess context |
| Revision | Reject a stale assessed sentence or source version | Re-read, re-judge and document reason |
| Review | Check coverage declaration and current fingerprint | Independently verify scope, reasoning and reviewer identity |

**It is not a truth detector.** The supplied text, metadata and reviewer assertions can be incorrect. The tool detects inconsistent records and denies declared readiness, but cannot authenticate a publication, interpret causality or guarantee completeness or acceptance.

## Quick start / 快速開始

Requirements: Python 3.10 or newer. No pip install, account, API key or model call. Download from this project's repository; check contents before execution. Commands operate on explicit local JSON files and never fetch a URI found in them.

```bash
python scripts/audit.py --help
python scripts/audit.py check examples/synthetic-pending.json
python scripts/audit.py check examples/synthetic-declared-reviewed.json --require-ready
python scripts/audit.py check examples/synthetic-stale-review.json --require-ready
python scripts/audit.py compare-metadata crossref examples/synthetic-reference.json examples/synthetic-crossref.json
python -B -m unittest discover -s tests -v
```

On Windows, use `py -3` or `python` in place of `python3`. This preview does not claim verified Windows/macOS or each agent CLI unless the corresponding CI or host results are recorded.

### Why the stale example fails / 為什麼改稿失效

Synthetic source (printed p. 7, PDF page 1): 15 of 24 *survey respondents* judged a sign easy to read. The first claim accurately reports the sample. The revised claim says 62.5% of *residents*. The source and identity are unchanged, but the assessed sentence is not the current one. The checker returns exit 2, reports the stale text and stale review fingerprint, and does not treat the new claim as ready.

![Synthetic revision gate](assets/revision-gate.svg)

Every fixture and its declared reviewer are fictional. Even a ready fixture is **only a synthetic test of the gate**, not an independent academic assessment.

### Output and exit codes

- `0`: diagnostic ran and record is consistent. With `--require-ready`, declared readiness gate also passes.
- `1`: unreadable or malformed input. JSON output contains an input error.
- `2`: inconsistent record, or declared readiness blocked under `--require-ready`. Metadata compare returns 2 for mismatch or incomplete snapshot.
- `record_consistent` is not `checked_delivery_eligible`, and neither proves scholarly correctness.
- `--format csv` produces a sanitized index of claims and evidence anchors. Use default JSON for actual blockers and flags.

## Agent Skill

The root [SKILL.md](SKILL.md) is a portable instruction entry point. Copy this folder into an agent client's authorized skills directory according to that client's current instructions. Do not install or run arbitrary third-party skill bundles. Run the test suite before introducing real materials. For callers using script mode, prefer explicit local paths and the same versioned test cases.

## 中文說明

此工具以本機、可重現與研究誠信為優先。請先盤點研究材料與每項主張，再記錄作品身分、實讀版本、原頁／PDF頁、必要短引、支持／反證判定，最後檢查修稿是否仍對應舊判定。缺少材料可保留「待核」；不需為了使紀錄全綠而把不支持的證據刪掉。原稿與原件由作者最後核對。

## Scope and privacy / 邊界與隱私

- No automatic registry lookup, PDF parsing/OCR, web scraping, semantic LLM evaluator, upload, deletion, or manuscript rewriting in this preview.
- The metadata adapter reads **locally supplied** JSON snapshots. Matching fields are not verified identity; missing or failed responses are not nonexistent citations. DataCite public API does not cover every DOI state.
- A notice hint is not a complete retraction or correction search.
- Keep audit JSON, source extracts, private drafts, real names, access tokens and unpublished results outside the public repository. Share only with explicit authorization. Do not commit sensitive study data.
- For printed-page labels, OCR or excerpts, manually compare to the original source. The checker cannot detect altered or fabricated extracts. The input limit is 8 MiB; split into scopes if needed.

See [record schema](references/record-schema.md), [method and provenance](references/provenance.md), [security policy](SECURITY.md), and [changelog](CHANGELOG.md).
