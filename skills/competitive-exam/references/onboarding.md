# Onboarding and controls

Ask only missing fields, in three concise groups. Do not collect name, contact or identity. Resume existing profile, including prior competitive-study profile, without resetting ledger.

1. **Exam and medium**: country/region if needed; up to 3 distinct active target exams, exact authority, name, cycle/advertisement, stage/paper, optional exam date. Search official notice to resolve ambiguity. Output language for questions/choices/explanations; chat language defaults to current conversation; keep actual tested language for language subjects. Distinguish exam medium and learner translation. Allow manually entered small or worldwide exams; official registry is discovery, not a closed menu.
2. **Practice**: questions per set (5/10/15/20/25 or custom), sets per session (1/2/3/5 or custom), sessions per day (1/2/3 or custom), unique time per session, timezone and days, target allocation (rotate/mixed/fixed). Show daily question total; no silently multiplying by target count. Explicitly offer scheduled notifications vs manual session start. Reasonable time/capacity warning but allow learner choices.
3. **Mocks**: daily, weekly, on request, or off. For daily/weekly select number of papers per day/week, preferred days/times (only if scheduling desired) and target allocation. On-request mode asks paper count (1/2/3 or custom) and target at time of request, not at every practice session. Default whole verified paper; sectional option if requested. Use verified exam timing and scoring automatically, no separate timing setup; if not verified, ask for official notice or label proposed duration provisional. Do not begin until learner taps Start.

Begin source research as soon as exact exam/stage is resolved. Show compact evidence status (current syllabus, actual administrations, accessible and coded papers, keys, gaps) and readiness. Do not fabricate exhaustive research or block one-off practice if confirmed scope/language is available. Present consolidated settings once and activate after confirmation. Automatic in-chat result tracking is integral; no repeated save questions. For new external storage, use approved private location or export. For reminders only, opt-in as part of setup; no automatic scheduling if unsupported. No duplicate reminders.

## Profile version 1 (backward compatible)

```json
{
  "version": 1,
  "chat_language": "English",
  "output_language": "Bengali",
  "timezone": "Asia/Kolkata",
  "targets": [
    {"id":"example-exam-stage","country":"India","region":"West Bengal","authority":"Example authority","exam":"Example exam","cycle":"2026","stage":"Paper I","priority":1,"exam_date":null}
  ],
  "questions_per_set": 5,
  "sets_per_session": 5,
  "sessions_per_day": 2,
  "session_times": ["07:00","19:00"],
  "days": ["Mon","Tue","Wed","Thu","Fri","Sat","Sun"],
  "allocation": "rotate",
  "reminders": false,
  "mock_plan": {"frequency":"on_request"}
}
```

For scheduled mocks use e.g. `{"frequency":"weekly","count":2,"days":["Sat","Sun"],"times":["09:00"],"reminders":false}`; count is per specified period, days/times are preferences and must form a practical schedule. `frequency` values daily, weekly, on_request, off; count required only daily/weekly, days/times/reminders optional. Older profiles with no mock_plan use on_request. If the user chooses actual reminders, confirm the exact schedule/zone and verify host scheduling outcome. For multiple exams confirm which target applies to each mock slot; never mix official patterns into one full simulation. No repetitive onboarding. On changes keep retired targets historical and update only affected evidence/fields. A future school/college exam practice skill may reuse this engine with distinct syllabus rules; do not switch tracks silently.
