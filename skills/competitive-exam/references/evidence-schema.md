# Historical evidence analysis schema

Use `python3 scripts/exam_evidence.py analyze /private/exam-evidence.json`. The input is a manually sourced and coded inventory, not a web scraper or an automated guarantee of authenticity. All files are private by default. Use only current, applicable topic IDs. Example below is synthetic, not real examination evidence.

```json
{
  "version": 1,
  "target_id": "example-exam-current-stage",
  "as_of": "2026-12-28",
  "syllabus_source": "Example official syllabus URL or authorized file/page reference",
  "topics": [
    {"id": "math-percentage", "subject": "Arithmetic", "name": "Percentage"},
    {"id": "math-ratio", "subject": "Arithmetic", "name": "Ratio"}
  ],
  "administrations": [
    {
      "id": "example-2024-cycle-one", "cycle": "2024", "date": "2024-11-16",
      "status": "held", "comparable": true,
      "source": "Example administration notice URL or file/page",
      "expected_shifts": 2,
      "papers": [
        {
          "id": "paper-one", "shift": "1", "status": "authenticated",
          "source": "Example sourced paper URL or file/page",
          "key_status": "official-final", "key_source": "Example key source",
          "total_questions": 10, "topic_counts": {"math-percentage": 5, "math-ratio": 5},
          "unmapped_questions": 0, "excluded_questions": 0
        },
        {"id": "paper-two", "shift": "2", "status": "missing", "key_status": "unknown"}
      ]
    }
  ]
}
```

The example is a synthetic ten-question paper with two topics; for real complete-paper analysis map every current relevant topic, rather than excluding current syllabus items merely because they were not inspected. Code discontinued/non-comparable topics as excluded; use unmapped for unreviewed or unresolved questions. Counts must reconcile with total questions. Mark incomplete mapping as unmapped, not zeros. Authenticated means provenance independently established, not merely plausible. Only fully coded authenticated papers contribute numeric historical shares; incomplete counts remain visible. Use one canonical shift per paper; equivalent sets/series belong to that same shift. `expected_shifts` may be null if unknown. Administration date is its actual start/held date; nest multi-day shifts, not separate admin IDs. Status: held, cancelled, unknown, sample. Paper status: authenticated, unverified, missing, sample. Key status: official-final, provisional, missing, unknown. Include actual sources even for held-but-missing records; for unknown status cite the search/authority consulted, not proof of absence. Document additional older evidence separately.

Interpret results with care: shares are means among fully coded sampled papers by administration; they are not likelihoods for specific next-exam questions. Report any missing or unverified shifts, unknown shift counts, partial coding and limited administrations. A topic with zero observed occurrence is still eligible if in the official syllabus. Use `self-test` to validate the analysis logic without network access.
