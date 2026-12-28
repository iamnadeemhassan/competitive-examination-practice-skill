# Competitive Examination Practice Skill

An open-source skill for competitive exam preparation, daily practice, revision and mock examinations.

[Skill instructions](skills/competitive-exam/SKILL.md) · [Quick start for ordinary chat](CHAT-START.md) · [Offline quiz runner](skills/competitive-exam/assets/quiz-runner.html) · [Validation](VALIDATION.md)

Researches the official exam syllabus and latest ten actual comparable administrations, then supports original daily practice, adaptive MCQs, session-end revision, timed mocks and separate progress reports. Up to three active exams. Choose language, set size, daily sessions, timing, and mock frequency.

```
Exam + language + routine → official evidence → practice sets
   → graded session → optional targeted revision → next session
   → full mock on schedule or request → separate score + revision
```

### Start using it

- **Skill-enabled AI host:** download the `skills/competitive-exam/` directory (including references and assets), then import/install it using that host’s supported mechanism. The canonical name is `competitive-exam`. Example: “Use Competitive Exam for SSC CHSL Tier I and my preferred daily schedule.”
- **Ordinary chat, including free accounts with no native skill installation:** copy the instructions in [CHAT-START.md](CHAT-START.md) into a new conversation. Paste official notices or evidence as needed. Use numbered answers, no scripts required.
- **Interactive fallback:** save [quiz-runner.html](skills/competitive-exam/assets/quiz-runner.html), open locally, and paste the coach’s question-only JSON. This local file needs no server, paid API, or network. Start an official-duration countdown where verified, navigate, select/change/skip, review and export one submission. Paste it to the coach for grading and progress. Closing/reloading may lose in-progress choices. Separate section timers and server-backed autograding are not implemented.

### Platform notes

| Host | Use | Important constraint |
|---|---|---|
| ChatGPT with native Skills | Import/upload if eligible | Feature depends on plan/workspace rollout |
| ChatGPT Free or other ordinary chat | Paste portable prompt; upload files when available | Tool/usage limits, no guaranteed timers, reminders or permanent state |
| Codex / cloud workspace | Install supported skill folder; optional Python scripts | Access and plan-dependent tools; state must remain private |
| Gemini Apps | Import supported skill folder/file or paste prompt | Account/region/feature limits |
| Gemini CLI / other Agent Skills clients | Install folder according to host docs | Script execution and browsing differ |
| Ordinary browser | Offline runner | Paste submission back; no autonomous AI or reminder |

The open [Agent Skills specification](https://agentskills.io/) uses a self-contained folder with `SKILL.md` and optional conditional resources. See [GitHub Copilot skill packaging](https://docs.github.com/en/copilot/how-tos/copilot-on-github/customize-copilot/customize-cloud-agent/add-skills), [ChatGPT Skills availability](https://help.openai.com/en/articles/20001066-skills-in-chatgpt), [ChatGPT Free limits](https://help.openai.com/en/articles/9275245-chatgpt-free-tier-faq), [Gemini Apps skills](https://support.google.com/gemini/answer/17094296), and [Gemini CLI](https://geminicli.com/docs/cli/skills/). These are documentation-based compatibility paths, not a claim of live testing every account.

### Quality and privacy

- Official, exact-cycle source research; do not fabricate paper archives, keys, topic percentages or predictions.
- Current syllabus governs; historical patterns inform practice when documented. Original question generation by default. No guaranteed marks or overlap.
- Compact per-set feedback, session-end revision CTA, progressive reference loading, no duplicate source dumps. Accuracy is not sacrificed to shorten questions.
- Record attempts automatically within authorized current-chat/private state. Export checkpoint when persistent state unavailable. No profile, learner records, paid practice material, or protected paper scans in this repo.
- Full teaching and course-specific curriculum skills are separate future work.

Optional Python 3.9+ standard-library self-tests:
```sh
python3 skills/competitive-exam/scripts/study_state.py self-test
python3 skills/competitive-exam/scripts/exam_evidence.py self-test
node tests/runner.test.cjs  # optional runner logic and simulated DOM test
```

## License

MIT license applies to original repository content. Linked examination materials remain subject to their own rights and terms.
