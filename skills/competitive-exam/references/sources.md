# Evidence and exam pack workflow

## Source hierarchy
1. Official exam authority's latest applicable advertisement/notification, scheme, detailed syllabus, errata, calendar, question papers, official final answer keys and sample papers.
2. Official government directory, recruitment portal, legislation or department materials to locate authority; official exam textbook/curriculum when explicitly prescribed.
3. Credible secondary sources for discovery or corroboration only; label their provenance. A coaching page is not an official syllabus or verified PYQ. User-uploaded copies may supplement coverage; record origin, edition and whether verified.
4. If no browsing or exact primary document is reachable, ask for official PDF/link or offer explicitly provisional syllabus-aligned practice. A known organizational homepage does not establish the current syllabus.

## Build and maintain a pack on demand
For every target record country, jurisdiction, agency, exact exam/title and ad/cycle, stage/tier, official document publication date/version, access date, and URLs or user file references. Locate latest applicable full notification, not only indicative notice. Verify later amendments against it. Search in authority's native language when useful. Read relevant document pages to extract hierarchy, not just search snippets; follow linked files as needed. Capture detailed subjects > units > topics > subtopics, learning scope, exclusions, source/page and status.

Capture official assessment rules: question count/types, score per item, negative marking, total marks, duration, section-level timing, qualifying sections and exam-specific language. Mark unspecified information unknown. Do not conflate accuracy, qualifying cutoff, ranking and net marks. If written stages exist, mark MCQ practice as supplementary and offer appropriate format.

### Latest ten actual comparable administrations

Work backwards from the learner's target stage and exam date (or the current date), locating up to the latest ten **actually administered comparable exam cycles**, even if that spans more than ten calendar years. Separate the recruitment notification/cycle from the date held. If the exam is held several times in a year, count each distinct actual administration once; shifts, series, language versions, reprints and duplicate copies are nested under the same administration and do not inflate the count. Document the definition used. A rescheduled or cancelled sitting is not an extra completed administration. Do not mix paper stages, tiers, syllabuses, agencies or special recruitment variants. If a materially changed older pattern is included for context, label incompatible and exclude its topic counts from the current forecast. Stop at genuine archive limits; never fill a gap with a sample paper or a guessed exam.

Inventory each discovered administration and shift, including a completed cycle with missing papers/keys as confirmed held. For predictive preparation of a specific sitting, use only historical evidence available before that sitting; never include that sitting as its own predictor. Distinguish:
- authentic paper + official final key
- authentic paper; final key unavailable (topic coding possible; scored reproduction needs independent verification)
- official sample/model paper (not actual history)
- confirmed held; paper inaccessible or missing
- confirmed not held/cancelled (cite proof)
- unknown whether held or no public evidence
- secondary/unverified reconstruction (discovery or explicitly weaker corroboration, never claim official)

Record exact date, administration ID, stage, shift, document/page/question IDs, paper/key source, rights, access and comparison status. Seek official archives first, then legitimate copies; verify authenticity where possible. If a recent administration lacks a paper, keep it visibly in the inventory. If older comparable papers are used to supplement missing recent papers, distinguish the extension from the latest-ten window; do not silently substitute them. Count verified administrations, papers/shifts, coded questions and final keys separately. Do not bypass login, paywall, CAPTCHA or distribution rights, or redistribute full commercial papers or proprietary source text. Use original analogous questions by default.

### Evidence-backed topic and question-style map

For each authentic comparable paper, map every inspected question once to a current syllabus topic ID (or mark excluded/discontinued/unmapped). Sampled or partially transcribed papers must be labelled partial; do not treat missing items as zero occurrences. Record cognitive task/format (recall, calculation, application, language usage, comprehension, etc.), difficulty estimate with method, and recurring concept or trap; use only observable evidence. Verify answer keys separately. A question count is not a promise of readiness or live-exam appearance.

Summarize the latest-ten inventory, which papers were fully/partly coded, missing shifts and keys, and denominator for frequencies. Use complete, authenticated comparable paper coding for numeric trend estimates; average shifts within each administration so many shifts do not overweight a cycle. Separate optional recency-weighted priority from observed unweighted frequency, label both as historical estimates and avoid claiming calibrated probability. Use qualitative observed patterns if only partial coding is available; do not compute exact probabilities from a handful of items. Filter current syllabus first; retain new/unobserved topics for coverage.

Use the optional standard-library `scripts/exam_evidence.py analyze /private/exam-evidence.json` with its schema in [evidence-schema.md](evidence-schema.md). It validates counts, selects up to ten latest comparable confirmed administrations, reports gaps and produces a transparent topic ranking from fully coded authentic papers. It does not fetch, authenticate, classify or predict exam questions automatically; the assistant must inspect and source the evidence. For sparse evidence, plan syllabus-led practice; use official topic weights where known. If no current authoritative syllabus is available, ask for the applicable document or label the plan provisional.

Build a source-backed section/topic blueprint for both daily practice **and** mocks. Prefer recurring concepts, formats and difficulty from comparable history, not only direct fact repetition; use original fresh stems, credible distractors, independent calculations and current facts. Allocate across sets in proportion to official subject weights, adjusting toward historically evidenced high-priority topics and the learner's known weaknesses while preserving breadth. Explain why a topic is prioritized (e.g., 4 of 7 fully coded administrations plus current syllabus), not a fabricated exact-question forecast. Claims such as “60% will come” are unsupported unless measured after actual exam with a declared overlap method; do not guarantee.

## Exam pack schema
Represent as private/authorized JSON or markdown with fields:
- target id, authority, name, region, cycle, stage, verified_as_of, status: verified / partial / unverified
- sources [{title, issuer, url_or_file, date, pages, type, checked_at, applicability, access_status}]
- topics [{id, subject, unit, topic, subtopic, source_ref, applicability, priority, difficulty}]
- pattern {formats, counts, marks, penalties, section_time, duration, language, unknowns}
- historical [{administration_id, cycle, date, stage, held_status, comparable, papers [{shift, status, paper_ref, key_ref, rights, mapped_topic_counts, unmapped_questions, excluded_questions, format_tags}]}]
- coverage {administrations_searched, latest_ten_confirmed, verified_papers, final_keys, fully_coded_papers, partial_papers, missing_administrations_or_shifts, coded_questions, method, limitations}
- amendments, refresh_due, any overlapping target topic mappings

A verified pack requires official evidence for the *selected* stage/version; partial pack can have verified topics but unspecified pattern/history. Cite links and page sections in user-facing evidence summary. Refresh on cycle change, amendments, stale current-affairs questions, or user request; recheck relevant facts before use. For dynamic facts cite dated reliable sources, time anchor and answer as-of date. Cache source metadata and original analytical topic counts in authorized private project or chat state; do not repeatedly retrieve static sources. Respect source rights and do not save third-party content without authorization. Never confuse registry entries with completed packs.

For scanned official papers, use available OCR or visually inspect pages and check recognition against the original before topic coding. If neither is possible, list the located papers as not coded; do not substitute search-snippet topic counts.
