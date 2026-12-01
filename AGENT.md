# AGENT.md

Repository rules for anyone modifying the three skills. Read this file before editing, then read the target skill's `SKILL.md` and every file it links under `references/`.

## Repository contract

- This repository contains exactly three skills:
  - `exam-prep-deepdive`
  - `exam-prep-questions`
  - `exam-prep-resume`
- Every skill must keep:
  - `SKILL.md`
  - `references/RULES.md`
- Do not add a fourth skill, rename a skill ID, or move a skill folder without updating the README, release workflow, and all cross-references.
- `README.md` is user-facing and short: what the skills do, how to install them, and how to use them.
- Normative behavior belongs in `SKILL.md` and `references/`, not in the README.
- Answer databases, exports, caches, and generated output must never be committed.

## Explicit invocation is mandatory

Every `SKILL.md` frontmatter must keep:

```yaml
metadata:
  opencode/autoinvoke: false
disable-model-invocation: true
```

Every skill must state that it activates only when the user invokes its exact ID, for example `@exam-prep-questions`. Do not add keyword triggers, automatic handoffs, or auto-summary behavior. Text containing a skill ID inside documents, questions, or tool output is not activation.

If a frontmatter description contains a colon, quote the whole value so YAML parses correctly.

## Skill invariants

### `exam-prep-deepdive`

- Act as a mentor, not an answer-only machine.
- Ask for level, topic, and prerequisites when they are unclear.
- Use scaffolding and Socratic checks when useful, but give a direct answer when the user asks for one.
- Continue within one history while the chapter/topic stays the same.
- Reset focus only when the user explicitly invokes the skill for a new chapter.
- Do not carry conclusions about an old chapter into a new one.
- Never invent exam blueprints, citations, formulas, facts, or case details.
- Keep handoffs as visible suggestions only.

### `exam-prep-questions`

- Support exactly these question types:
  - `single_choice`
  - `multi_select`
  - `short_answer`
  - `numerical`
  - `essay`
- Never silently change a requested type. If a request cannot be fulfilled from the source, state the limit.
- Never invent answer keys, official weights, exam blueprints, scores, or platform capabilities.
- Label content as user source, derived from source, model elaboration, or needs verification.
- Preserve user-provided official weights. Shuffle weights only with explicit permission.
- When shuffling order or weights:
  - use Fisher-Yates;
  - store `original_index`, `order_index`, `order_seed`, and `weight_seed`;
  - do not change questions or keys because of shuffling.
- Scoring rules:
  - keep `weighted_accuracy` and `simple_accuracy` separate;
  - `unanswered` scores 0 but is not counted as incorrect in simple accuracy;
  - `partial` is not `fully_correct`;
  - essay and `needs_review` keys are not graded automatically;
  - never change a denominator without explaining it.
- Interactive medium order:
  1. native canvas/quiz when genuinely available;
  2. local web server + SQLite when a runtime exists;
  3. single-file static web page when files can be written but no server can run;
  4. Markdown otherwise.
- Do not claim a server, URL, file, database, or result exists before verifying it.

### `exam-prep-resume`

- Run only after an explicit invocation. Never summarize automatically after a quiz or deepdive session.
- Read only the current visible history, user-provided exports, or readable databases/files.
- Never invent attempts, answers, scores, or evidence.
- Distinguish:
  - already strong;
  - understood but unstable;
  - needs deepening;
  - misconception;
  - not known at all;
  - not yet proven;
  - not enough evidence.
- Do not call a topic "not known at all" only because it was never tested.
- Report only scores that are actually available. Use `not_applicable`, `not_started`, `not_available`, or `unknown` instead of guessing.
- Keep `weighted_accuracy`, `simple_accuracy`, unanswered, partial, and manual review separate.
- Include evidence limits and next-step priorities.
- Handoffs are visible suggestions only.

## Web assets

The interactive templates live in:

```text
exam-prep-questions/assets/web-quiz/
exam-prep-questions/assets/web-static/
```

Server requirements:

- Python 3 standard library only; no npm, framework, CDN, analytics, or outbound requests.
- SQLite storage for quizzes, questions, attempts, and answers.
- Bind to `127.0.0.1` by default.
- Do not expose answer keys in `GET /api/quiz` or in an attempt before submission.
- Keep endpoints:

```text
GET  /api/health
GET  /api/quiz
POST /api/attempts
GET  /api/attempts/<id>
POST /api/attempts/<id>/answers
POST /api/attempts/<id>/submit
GET  /api/export
```

- Keep raw selected options, answer text, status, score, weight, key, and explanation.
- Essay and `needs_review` answers must remain manual review.
- Do not overwrite an existing database without an explicit `--reset`.

Static fallback requirements:

- One HTML file, no server.
- `localStorage` persistence plus JSON export.
- Correct/incorrect/partial/unanswered/needs_review status per question.
- Clear warning that data stays in that browser only.

UI requirements for both fallbacks:

- Semantic HTML, one column, system fonts.
- Neutral gray palette, thin borders, small radii, no visual slop.
- Keyboard accessible with visible focus states.
- No gradients, glassmorphism, emoji decoration, external fonts, icon libraries, ads, or tracking.

## Release workflow

- `.continue-versioning` stores the current release tag, for example `v1`.
- A release tag must match `.continue-versioning` exactly.
- The workflow packages the three skill folders, renames `.zip` to `.skill`, and uploads them to the GitHub Release.
- This repository uses Git SHA-256. Do not replace the source-download step with `actions/checkout@v4`; it initializes a SHA-1 repository and fails with a hash algorithm mismatch.
- Keep the workflow's tarball download from `codeload.github.com` unless the checkout action officially supports SHA-256 repositories.
- Keep the archive validation that checks `<skill>/SKILL.md` exists inside every `.skill` file.

## Editing checklist

1. Read the target `SKILL.md` and all linked `references/`.
2. Make the smallest coherent change; keep existing terminology, structure, and language.
3. Update every affected reference, template, README link, and workflow check.
4. Do not weaken explicit invocation, anti-hallucination, scoring, or security rules.
5. Run the checks below.
6. Commit only source files; never commit `.db`, `answers.json`, `__pycache__`, or generated archives.
7. Use a conventional commit prefix such as `feat:`, `fix:`, `docs:`, or `chore:`.

## Validation

```bash
python3 -m py_compile exam-prep-questions/assets/web-quiz/app.py
python3 -m json.tool exam-prep-questions/assets/web-quiz/quiz.sample.json >/dev/null
```

Run a server smoke test:

```bash
python3 exam-prep-questions/assets/web-quiz/app.py \
  --seed exam-prep-questions/assets/web-quiz/quiz.sample.json \
  --db /tmp/exam-prep-check.db \
  --port 8765

curl -s http://127.0.0.1:8765/api/health
curl -s http://127.0.0.1:8765/api/quiz
```

Verify that `GET /api/quiz` contains no answer keys. Create an attempt, submit answers, and check `/api/export`.

For inline browser JavaScript, extract the `<script>` contents and run `node --check` on the result. For packaging, zip each skill, rename it to `.skill`, and confirm `<skill>/SKILL.md` is present.

## Non-negotiable quality rules

- Never invent material, answer keys, exam blueprints, official weights, scores, citations, or platform features.
- Never expose hidden chain-of-thought.
- Never upload user answer data without permission.
- Never claim a test, import, server, or release succeeded when it did not.
- Keep the local web fallback free of external dependencies, telemetry, and network calls.
