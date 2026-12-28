# Learner ledger, adaptation and reporting

Keep private profile/ledger outside skill directory. Automatically append one record per submitted set without a second confirmation, using a unique set identifier, linked to exact target/stage/cycle ids. Date/session labels follow configured timezone. Never invent or overwrite historical results. Store only minimum needed; no names or sensitive identity details. Support user-controlled export, import, deletion, and profile changes. If a platform can't persist or schedule, provide a portable JSON or compact copyable snapshot and tell learner to keep it. On import validate shape, reconcile duplicates by ID, don't count same set twice; flag mismatching contents. Retain retired targets as history by default. Set-level score-only history is separately labelled, excluded from topic metrics without evidence.

## Optional deterministic script (Python 3.9+ standard library)
`python3 scripts/study_state.py validate-profile /private/profile.json`
`python3 scripts/study_state.py grade /private/profile.json /private/ledger.json /private/set.json /private/submission.json`
`python3 scripts/study_state.py session-report /private/profile.json /private/ledger.json --date YYYY-MM-DD --session 1`
`python3 scripts/study_state.py report /private/ledger.json --date YYYY-MM-DD`
`python3 scripts/study_state.py self-test`

Use authorized private path if available; record automatically after explicit submission. No repeated save permission. Without approved external storage, maintain current-chat state and offer compact checkpoint at session end or on request. If no filesystem or Python, implement this schema as portable JSON in the conversation; return an export or a copyable state when asked. Do not claim files/automations exist when they do not. Output from script is authoritative for arithmetic, but question content and official evidence must still be audited by the assistant.

Profile example in onboarding reference. A frozen set sample:
```json
{
  "id":"2026-12-17-am-1-unique",
  "date":"2026-12-17","session":1,"set_number":1,
  "items":[
    {"id":"q1","target_id":"example-exam-stage","subject":"Quantitative aptitude","topic":"Percentage","prompt":"What is 20% of 150?","options":{"A":"25","B":"30","C":"35","D":"40"},"answer":"B","explanation":"0.20 × 150 = 30.","origin":"original-syllabus","difficulty":"easy","source":"confirmed syllabus topic; original calculation","marks":{"correct":1,"incorrect":-0.25,"skipped":0}}
  ]
}
```
Illustrative only: use matching configured question count and actual scheme; omit marks if unverified. Submission example:
```json
{"set_id":"2026-12-17-am-1-unique","answers":{"q1":"B"}}
```
Use null or "-" for explicitly skipped, require every item ID, and do not accept unrecognized options. Void items can be marked `"void":true,"void_reason":"..."` in the frozen set on substantiated correction before final scoring. Recorded set keeps attempt question ID, target, subject, topic, origin, selected/correct, status, source, explanation and item marks if known. Keep profile separate. Ledger includes version and sets. Preserve optional legacy lessons untouched but do not create new lesson checkpoints. Use `mode` practice, revision or mock. Mock submission may include elapsed_seconds and timing_source (host, runner, self_reported). Report mode-specific daily/weekly totals and overall mode totals separately; session completion and daily set targets use only practice sets. Disregard practice sets for unrelated exam stages in exam-specific readiness.

## Metrics and interpretation
- Accuracy all valid questions = correct / (correct + incorrect + skipped); attempted accuracy separately. Clearly report skipped and void. Report net marks only where every relevant valid item has verified marking. For mixed targets, show per-target marks separately; aggregated practice score is not a mock score.
- Track per set, session, calendar day, week, cumulative, target, subject and topic. Weekly comparisons need comparable windows/sample sizes; show percentage point change, not percent change. Report completed sets against planned sessions based on profile and actual schedule; don't call missed an incorrect answer. Show question count, confidence/timing if genuinely recorded, not inferred.
- Topic mastery labels: unseen; insufficient evidence (<3 valid attempts); developing; needs revision when recent misses; demonstrated with at least 5 valid attempts across 2+ dates and >=80% attempted accuracy, no recent unresolved errors. Label as heuristic, not formal grade. Do not imply complete syllabus coverage because some questions were correct. Measure distinct covered topic IDs / applicable mapped topic IDs only if map is complete enough; otherwise label partial denominator.
- Retest wrong/skipped concepts with fresh variants; use expanding intervals after repeated successful recall, shorten after mistakes. Prioritize high-syllabus-importance recurring misses and due items. Track last reviewed date. If the user repeatedly answers one topic incorrectly, offer a compact worked correction at session-end revision, then optional retest. Show likely mistake cause as hypothesis unless user confirms. No promise of marks, rank or passing.
- Provide concise immediate score (set/total, correct answer and explanation); end-of-session summary with Revise this session CTA; daily/weekly report with top weak areas, recent improvement, coverage, 3 concrete next actions. Use charts/interactive display if supported. Beside number show denominators. Give perfect-set celebration only when all valid questions correct and no invalid/skipped items.
