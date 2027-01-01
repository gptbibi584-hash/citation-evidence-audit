---
name: citation-evidence-audit
description: Audit academic citations and claim-to-source evidence records with version-bound, local consistency checks. Use when verifying a manuscript, quoted passage, source metadata, revision, evidence table, or publication-status record; distinguish actual reading from declared review and never infer truth from a DOI or test result.
---

# Citation Evidence Audit

Use the evidence record to identify claims that need a real check before a manuscript is called verified. The bundled Python 3.10+ script runs locally, needs no dependencies and does not connect to the network.

## Workflow

1. Declare scope and manuscript version. Inventory claims including uncited factual assertions, numbers, tables and figures. Separate compound statements. Give sources and claims stable IDs.
2. Verify bibliographic identity with the authorized source (registry, publisher, archive or catalog), not a DOI alone. Record checked date, evidence, version, publication notices, and actual reading level. If only a registry JSON snapshot is supplied, run `python scripts/audit.py compare-metadata crossref reference.json response.json` (or `datacite`) and record the result as a comparison, not verified identity.
3. For each claim record the exact sentence assessed, source version, PDF page index and printed page label separately, necessary short extract, support judgment and reason. Distinguish supports, partial, contradicts, not located, and not checked. Keep counterevidence. A literal match is not proof of entailment.
4. Use [schema and examples](references/record-schema.md). Run `python scripts/audit.py check audit.json`. Capture the complete JSON result and distinguish consistency from eligibility. Record unmet requirements and repair only authorized text. Use `--format csv` for a sanitized evidence index, not a full verification report.
5. After substantive change, re-read the actual material and affected claim, then record a fresh review if one actually happened. Use `python scripts/audit.py fingerprint audit.json`; a fingerprint cannot certify a reviewer or prove that no claim was omitted. Do not fill review fields merely to get a passing result.
6. Run `python scripts/audit.py check audit.json --require-ready` only as a final **record** gate. The author must inspect the original manuscript and evidence; the tool cannot authenticate sources, check notices online, read PDFs or assess scientific truth. Never transmit unpublished manuscripts or private material to external services without authorization.

Templates: [pending fixture](examples/synthetic-pending.json). All example material is synthetic, including the declared reviewed fixture; never reuse its reviewer, metadata or conclusions in a real audit.
