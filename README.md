# Exam Prep Skills

Three exam preparation skills for **elementary, middle school, high school/vocational school, and university** students. Each skill runs **only when explicitly invoked** with its exact ID.

## Skills

| Skill | What it does |
| --- | --- |
| `exam-prep-deepdive` | Explains concepts, theory, formulas, exam blueprints, and case studies step by step. Keeps mentoring through the same chapter until the chapter changes or another skill is invoked. |
| `exam-prep-questions` | Creates practice questions: single choice, multiple answers, short answer, numerical, and essay. Can shuffle order and weights, grade answers, and export to Markdown, Google Forms, Moodle, or a local web quiz. |
| `exam-prep-resume` | Reads previous answers or conversations and produces a learning report: what is strong, what to study, what to deepen, and what is not yet proven. |

## Installation

### `npx skills`

```bash
# See available skills
npx skills add ernestoyoofi/exam-prep --list

# Install all three skills for OpenCode
npx skills add ernestoyoofi/exam-prep --skill '*' -a opencode -g -y
```

### `bunx`

```bash
bunx skills add ernestoyoofi/exam-prep --list
bunx skills add ernestoyoofi/exam-prep --skill '*' -a opencode -g -y
```

### Local checkout

Run from the repository root:

```bash
npx skills add . --skill '*' -a opencode --copy -y
```

Or copy the folders manually:

```bash
cp -R exam-prep-deepdive exam-prep-questions exam-prep-resume ~/.config/opencode/skills/
```

### Release asset

Download and install one `.skill` file directly:

```bash
npx skills add https://github.com/ernestoyoofi/exam-prep/releases/download/v1/exam-prep-questions.skill \
  --skill exam-prep-questions -a opencode -g -y
```

A `.skill` file is a ZIP archive with a renamed extension.

## Usage

Invoke a skill by its exact ID. Without an explicit invocation, the agent uses its normal behavior.

```text
@exam-prep-deepdive Explain this chapter from the basics, then test my understanding.

@exam-prep-questions Create 10 practice questions from these notes. Shuffle the order and weights, then export them to Moodle.

@exam-prep-resume Read answers.json from the last quiz and create a learning report.
```

### How the skills behave

- **Deepdive** continues automatically within the same chapter and history. Calling it again for a new chapter resets the focus.
- **Questions** asks for the level, topic, source, question types, and count when they are unclear. It will not invent answer keys. For interactive practice, it uses a native canvas when available, otherwise a local SQLite-backed web quiz, then a single-file static web page, and finally Markdown.
- **Resume** only runs when explicitly invoked. It reports scores it can actually see and marks missing evidence instead of guessing.
