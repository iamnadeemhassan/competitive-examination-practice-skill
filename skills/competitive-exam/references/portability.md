# Portable, low-token operation

Provide core functionality without Python, paid tools, proprietary question datasets, native skills, or external account access. Do not promise identical host features; tool availability and limits vary.

## Choose the simplest supported surface
- Native interactive UI: render selectable MCQs, clear/skip, navigation and explicit submit that returns frozen set/item IDs; after submit automatically score and update current-chat/private state. Timer uses actual verified duration and recorded start/deadline only if supported.
- Offline web runner: supply `assets/quiz-runner.html` and a question-only JSON payload (paste/import below). Runs in an ordinary browser without network, server, API key, paid subscription or Python. All questions in one payload for a full mock; starts countdown only when user clicks Start, locks changes at expiry, lets learner copy/export one submission. It does not grade itself, send answers, keep cross-session history or enforce separate section clocks. For section-specific clocks, use verified native controls or label sectional/manual timing. Closing/reloading may lose an unfinished attempt; keep tab open. Do not assert communication back to AI; user must paste the output in same chat, then coach automatically records it.
- Plain chat: numbered options and concise answer strings, `1B 2C 3- ...`. Attach only if uploads supported; otherwise paste. User-device timer if a live countdown is unavailable. Ask for elapsed duration only if useful; label as self-reported. No fake timer, automation or persistent interactive widget.

## Question-only runner payload

Do not put key, rationale, source notes containing answers, or private identifiers in the display/export file. Use the frozen set ID and question IDs that the coach retains with the private key. For a mock, supply actual verified duration in seconds; if duration unknown, do not guess or present a strict official simulation. For a timed practice, clearly label the chosen duration.

```json
{
  "version": 1,
  "set_id": "example-practice-1",
  "title": "Example practice",
  "duration_seconds": null,
  "items": [
    {"id":"q1","prompt":"What is 20% of 150?","options":{"A":"25","B":"30","C":"35","D":"40"}}
  ]
}
```

Export submission matches `study_state.py grade` (answers keyed by ID, null for blank, elapsed_seconds, timing_source=runner). Verify set ID, selections and frozen key before grading; grade once. For an expired mock, runner locks edits and produces receipt for copy; coach records only when submitted in chat. Offline runner elapsed time is self-device measurement, not proctoring evidence.

## Context and token economy

Load only core instructions at activation. Read onboarding once and sources only when setting up/changing target or verifying dynamic facts. Evidence pack stays private; maintain compact references and topic counts, rather than copying whole notices/papers. Reuse already sourced facts, never rely on stale dates. Keep prompt short: show one set, options and one next CTA; after submit show score, compact answer key, errors/skips with one-line reasons; expand only when asked. After last set, show session summary and revision CTA. For large full mocks a question-only JSON/HTML attachment avoids duplicating the entire paper in chat; if not supported, one complete text mock or explicitly user-approved paginated presentation with same timer/ID. Offer compact checkpoints at session end, not every response, unless chat is about to lose context.

## Host limits

Core instructions work as a reusable prompt in ordinary chat. Native installation depends on host/account/region. Browsing and historical evidence require access or user-provided official material; no web means provisional coverage. Python and persistence are optional, not prerequisites. Scheduled reminders and automatic cross-chat storage need a real host feature. No identity or paid API needed by the skill, but host usage limits apply. Never claim free-plan parity or universal native availability.
