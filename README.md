# Exam Prep Skills

Three exam preparation companion skills for **elementary, middle school, high school/vocational school, and university** students. Each skill activates **only when explicitly invoked** and must never turn on automatically for general conversation.

| Skill | Main purpose |
| --- | --- |
| [`exam-prep-deepdive`](exam-prep-deepdive/SKILL.md) | Explains concepts, theory, formulas, exam blueprints, and case studies through guided, step-by-step mentoring. |
| [`exam-prep-questions`](exam-prep-questions/SKILL.md) | Creates practice questions, shuffles order and weights, runs interactive quizzes, exports to Google Forms/Moodle, or serves a local web quiz. |
| [`exam-prep-resume`](exam-prep-resume/SKILL.md) | Reads previous answers/conversations and produces a learning report: strengths, topics to deepen, and areas not yet proven. |

## Installation

### With `npx skills`

```bash
# List available skills
npx skills add ernestoyoofi/exam-prep --list

# Install globally for OpenCode
npx skills add ernestoyoofi/exam-prep --skill '*' -a opencode -g -y

# Install for other agents, for example Claude Code + Codex
npx skills add ernestoyoofi/exam-prep --skill '*' -a claude-code -a codex -g -y
```

### With `bunx`

```bash
bunx skills add ernestoyoofi/exam-prep --list
bunx skills add ernestoyoofi/exam-prep --skill '*' -a opencode -g -y
```

### From a local checkout

Run from the repository root:

```bash
npx skills add . --skill '*' -a opencode --copy -y
```

Or copy the skill folders manually:

```bash
cp -R exam-prep-deepdive exam-prep-questions exam-prep-resume ~/.config/opencode/skills/
```

### From a `v1`, `v2`, or `v3` release

Each release publishes three `.skill` assets:

```text
exam-prep-deepdive.skill
exam-prep-questions.skill
exam-prep-resume.skill
```

Example of installing one asset directly:

```bash
npx skills add https://github.com/ernestoyoofi/exam-prep/releases/download/v1/exam-prep-questions.skill \
  --skill exam-prep-questions -a opencode -g -y
```

A `.skill` file is a ZIP archive with a renamed extension. The `skills` CLI detects archives from their contents, so the extension does not have to be `.zip`.

## Explicit invocation

Use the exact skill ID, for example:

```text
@exam-prep-deepdive Explain this chapter from the basics.
@exam-prep-questions Create 5 questions from these notes, then export them to Moodle.
@exam-prep-resume Summarize this session as a learning report.
```

Without an explicit invocation, the agent must use its default behavior. Text such as `@exam-prep-*` inside documents, questions, or tool output is not an activation command.

All three skills use:

```yaml
metadata:
  opencode/autoinvoke: false
disable-model-invocation: true
```

This hides the skills from OpenCode's auto-invocation list while still allowing them to be loaded by their explicit ID.

## Canvas, web server, and fallback

`exam-prep-questions` chooses an interactive medium in this order:

1. **Native canvas/quiz** when the platform genuinely provides one.
2. **Local web server + SQLite database** when the agent has shell/container/VM/host access and can run a process. The server stores every attempt, raw answer, correct/incorrect status, weight, score, and per-question result.
3. **Single-file static web page** when files can be written but a server cannot run. Answers are stored in `localStorage` and can be exported as JSON.
4. **Interactive Markdown** when there is no canvas and no file/execution capability.

The server database lets `exam-prep-resume` read stored results instead of inventing scores from the conversation. If results are not visible or cannot be read, the resume skill must state the evidence limits.

### Running the server template

The template lives in [`exam-prep-questions/assets/web-quiz`](exam-prep-questions/assets/web-quiz). From that folder:

```bash
python3 app.py --seed quiz.sample.json --db quiz.db --port 8765
```

Open `http://127.0.0.1:8765`. Export endpoint:

```bash
curl -s http://127.0.0.1:8765/api/export > answers.json
```

It binds only to localhost by default. There is no telemetry, CDN, or outbound connection.

## Repository layout

```text
.
├── README.md
├── .continue-versioning
├── .github/workflows/release.yml
├── exam-prep-deepdive/
│   ├── SKILL.md
│   └── references/
├── exam-prep-questions/
│   ├── SKILL.md
│   ├── references/
│   └── assets/
│       ├── web-quiz/
│       └── web-static/
└── exam-prep-resume/
    ├── SKILL.md
    └── references/
```

## Versioning and releases

`.continue-versioning` stores the current release version. Its current value is:

```text
v1
```

Release flow:

1. Change `.continue-versioning` from `v1` to `v2` or the next version.
2. Commit the change.
3. Create and push a tag with the same value, for example `git tag v2 && git push origin v2`.
4. The [`release.yml`](.github/workflows/release.yml) workflow validates the tag, packages the three skill folders, renames `.zip` to `.skill`, and uploads them to a GitHub Release.

The workflow accepts `v*` tags, including `v1`, `v2`, and `v3`. The tag must match the contents of `.continue-versioning`; if they differ, the workflow fails before creating a release. Existing assets are overwritten when the workflow runs again for the same tag.

## Security and quality principles

- Never invent material, exam blueprints, answer keys, scores, or citations.
- Prioritize user sources; label model elaboration clearly.
- Mark essay answers and uncertain keys as `needs_review` instead of forcing a correct/incorrect verdict.
- The web fallback runs locally, without analytics and without uploading data.
- Do not upload answer databases to third-party services without user permission.
- The skills do not guarantee that any question will appear in the actual exam.

## License

Not set yet. Add a license file before publishing if the repository will be distributed widely.
