# Version 0.1 record contract

The example JSON is the normative starting point. This public preview is independently implemented from a prior research workflow, and **is not compatible byte-for-byte with its earlier private v1.0 checker**. Start with a new record and migrate explicitly. No old self-test claims transfer.

## Required structure

- `schema_version`: "0.1".
- `scope`: manuscript_version; coverage complete/partial; received_sources and received_claims (exact nonnegative integer counts or null with partial); limitations array. Complete is an honest declaration within the supplied scope only.
- `sources`: unique id; reference (title, ordered authors, year, DOI or alternative identifier; optional venue, publisher, volume, issue, page); metadata (status, provenance source, checked_at, supplied record); version; access (unavailable, metadata, abstract, excerpt, fulltext_relevant_read); publication (status, evidence, checked_at, impact); pages list of pdf_page (1-based physical index), printed_page (string or null), text of relevant extract. The program does not open files referenced by strings. No DOI is fine when a credible alternative identifier is available.
- `claims`: unique id, manuscript location, text, kind, action, final_text; inference_note for synthesis, proposal or scope note; links. For retain, text equals final_text; revise requires new text; remove uses null, pending is unready.
- Links: source_id, source_version, pdf_page, printed_page, quote, assessed_text, declared support, role (evidence, counterevidence, study_object), basis, rationale, checked_at. not_checked is pending; not_located specifies the actually searched page and rationale but need not provide a quote. Support, partial and contradicts require a literal extract. Unicode NFC and whitespace folding used for literal check, not semantic matching.
- Review: status pending/completed, reviewer, independent boolean, coverage_checked boolean, coverage_note, fingerprint. Hash excludes review; labels are declarations, not proof of identity. A stale completed review is inconsistent. For a real completed review obtain an actual independent reader to inspect full manuscript and evidence; do not just calculate a new hash.

Metadata statuses: verified (human-attested, matching record), pending, mismatch, not_found (only checked scope), source_conflict. Access and basis must be consistent. Publication: not_checked, no_notice_found, corrected, expression_of_concern, retracted, withdrawn, not_applicable. A date and provenance/evidence are required for non-pending decisions; corrections and notices need impact. Active substantive claims with concern/retraction/withdrawal are blocked. Historical study objects need separate reasoning.

Claim kinds: source_report, numeric, causal, direct_quote, synthesis, proposal, scope_note. Abstract alone does not substantiate numeric, causal or direct-quote claims under strict gate, except numeric/direct quote explicitly limited to abstract content with `verification_target: abstract_content` (reviewer must confirm actual wording); causal never qualifies on abstract alone. Do not classify an empirical claim as scope_note to bypass checks.

All active links marked partial, contradicts, not_located or not_checked block readiness. This is not an instruction to delete counterevidence. Revise to reflect the conflict and substantiate the new statement after reading. A source may be listed only in a removed claim to preserve history; an entirely unlinked source blocks readiness. No active claims also blocks readiness.

The checker hashes source-page text and assessed claim text, and computes an overall SHA-256 over canonical UTF-8 JSON excluding review, preserving array order and exact strings. This is not digital signing and cannot defend against deliberate fabrication. Dates are YYYY-MM-DD; record actual date and provenance; no exact date guessed.

JSON output is the authoritative diagnostic. CSV is only a worksheet index, excludes source text, and prefixes spreadsheet-sensitive values with an apostrophe. Store results locally and classify them as confidential unless synthetic or expressly authorized for sharing.
