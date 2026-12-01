#!/usr/bin/env python3
"""Local exam quiz server with SQLite storage. Standard library only."""

from __future__ import annotations

import argparse
import json
import math
import re
import sqlite3
import sys
import uuid
from datetime import datetime, timezone
from http.server import BaseHTTPRequestHandler, ThreadingHTTPServer
from pathlib import Path
from urllib.parse import urlparse

BASE_DIR = Path(__file__).resolve().parent
MAX_BODY_BYTES = 2 * 1024 * 1024
TYPES = {"single_choice", "multi_select", "short_answer", "numerical", "essay"}
ORIGINS = {"user_source", "derived_from_source", "model_generated", "mixed"}
ANSWER_STATUSES = {
    "known_from_source",
    "derived_from_source",
    "model_inferred",
    "needs_review",
}
SCORING_MODES = {"exact_combination", "partial_credit", "manual_review", "platform_defined"}


class ApiError(Exception):
    def __init__(self, status: int, message: str) -> None:
        super().__init__(message)
        self.status = status
        self.message = message


def utcnow() -> str:
    return datetime.now(timezone.utc).isoformat(timespec="seconds")


def canonical(value: object) -> str:
    return " ".join(str(value or "").strip().casefold().split())


def parse_number(value: object) -> float | None:
    text = str(value or "").strip().replace(" ", "")
    if not text:
        return None
    if "," in text and "." not in text:
        text = text.replace(",", ".")
    try:
        number = float(text)
    except ValueError:
        return None
    return number if math.isfinite(number) else None


def json_load(text: str | None, fallback):
    if not text:
        return fallback
    try:
        return json.loads(text)
    except (TypeError, ValueError):
        return fallback


def json_dump(value: object) -> str:
    return json.dumps(value, ensure_ascii=False, separators=(",", ":"))


def connect(db_path: Path) -> sqlite3.Connection:
    conn = sqlite3.connect(db_path, timeout=10)
    conn.row_factory = sqlite3.Row
    conn.execute("PRAGMA foreign_keys = ON")
    conn.execute("PRAGMA busy_timeout = 5000")
    return conn


def create_schema(conn: sqlite3.Connection) -> None:
    conn.executescript(
        """
        CREATE TABLE IF NOT EXISTS quizzes (
            quiz_id TEXT PRIMARY KEY,
            title TEXT NOT NULL,
            level TEXT NOT NULL,
            subject TEXT NOT NULL,
            source TEXT NOT NULL,
            scoring_mode TEXT NOT NULL,
            order_seed TEXT,
            weight_seed TEXT,
            metadata_json TEXT NOT NULL,
            created_at TEXT NOT NULL
        );

        CREATE TABLE IF NOT EXISTS questions (
            question_id TEXT PRIMARY KEY,
            quiz_id TEXT NOT NULL REFERENCES quizzes(quiz_id) ON DELETE CASCADE,
            original_index INTEGER NOT NULL,
            order_index INTEGER NOT NULL,
            question_type TEXT NOT NULL,
            prompt TEXT NOT NULL,
            options_json TEXT NOT NULL,
            correct_options_json TEXT NOT NULL,
            correct_answers_json TEXT NOT NULL,
            numeric_value REAL,
            unit TEXT,
            tolerance REAL,
            weight REAL NOT NULL,
            weight_label TEXT,
            difficulty TEXT,
            hot INTEGER NOT NULL DEFAULT 0,
            weight_origin TEXT,
            scoring_mode TEXT NOT NULL,
            answer_status TEXT NOT NULL,
            explanation TEXT,
            rubric_json TEXT NOT NULL,
            kisi_kisi_ref TEXT,
            source_ref TEXT,
            origin TEXT,
            metadata_json TEXT NOT NULL
        );

        CREATE TABLE IF NOT EXISTS attempts (
            attempt_id TEXT PRIMARY KEY,
            quiz_id TEXT NOT NULL REFERENCES quizzes(quiz_id),
            started_at TEXT NOT NULL,
            submitted_at TEXT,
            total_questions INTEGER NOT NULL,
            answered INTEGER NOT NULL DEFAULT 0,
            fully_correct INTEGER NOT NULL DEFAULT 0,
            partial INTEGER NOT NULL DEFAULT 0,
            incorrect INTEGER NOT NULL DEFAULT 0,
            unanswered INTEGER NOT NULL DEFAULT 0,
            needs_review INTEGER NOT NULL DEFAULT 0,
            total_score REAL,
            max_score REAL,
            weighted_accuracy REAL,
            simple_accuracy REAL,
            metadata_json TEXT NOT NULL
        );

        CREATE TABLE IF NOT EXISTS answers (
            attempt_id TEXT NOT NULL REFERENCES attempts(attempt_id) ON DELETE CASCADE,
            question_id TEXT NOT NULL REFERENCES questions(question_id),
            selected_options_json TEXT NOT NULL,
            answer_text TEXT NOT NULL,
            raw_answer_json TEXT NOT NULL,
            status TEXT NOT NULL,
            is_correct INTEGER,
            awarded_score REAL,
            weight REAL NOT NULL,
            correct_answer_json TEXT NOT NULL,
            explanation TEXT,
            answered_at TEXT NOT NULL,
            PRIMARY KEY (attempt_id, question_id)
        );

        CREATE INDEX IF NOT EXISTS idx_questions_quiz_order
            ON questions(quiz_id, order_index);
        CREATE INDEX IF NOT EXISTS idx_attempts_quiz
            ON attempts(quiz_id, started_at);
        CREATE INDEX IF NOT EXISTS idx_answers_attempt
            ON answers(attempt_id);
        """
    )


def normalize_question(raw: dict, index: int) -> dict:
    if not isinstance(raw, dict):
        raise ValueError(f"questions[{index}] must be an object")

    question_type = str(raw.get("question_type") or raw.get("type") or "").strip()
    if question_type not in TYPES:
        raise ValueError(f"questions[{index}] has unsupported question_type: {question_type!r}")

    question_id = str(raw.get("id") or "").strip()
    if not question_id:
        raise ValueError(f"questions[{index}] is missing id")

    prompt = str(raw.get("prompt") or "").strip()
    if not prompt:
        raise ValueError(f"questions[{index}] is missing prompt")

    options = raw.get("options") or []
    if not isinstance(options, list):
        raise ValueError(f"questions[{index}].options must be an array")
    options = [str(item) for item in options]

    correct_options = raw.get("correct_options") or []
    correct_answers = raw.get("correct_answers") or []
    if not isinstance(correct_options, list) or not isinstance(correct_answers, list):
        raise ValueError(f"questions[{index}] keys must be arrays")
    correct_options = [str(item) for item in correct_options]
    correct_answers = [str(item) for item in correct_answers]

    if question_type in {"single_choice", "multi_select"} and len(options) < 2:
        raise ValueError(f"questions[{index}] needs at least two options")
    if len(options) != len(set(options)):
        raise ValueError(f"questions[{index}] has duplicate options")
    if len(correct_options) != len(set(correct_options)):
        raise ValueError(f"questions[{index}] has duplicate keys")
    if question_type in {"single_choice", "multi_select"} and any(
        key not in options for key in correct_options
    ):
        raise ValueError(f"questions[{index}] has a key that is not an option")

    answer_status = str(raw.get("answer_status") or "").strip()
    if not answer_status:
        key_exists = bool(correct_options or correct_answers or raw.get("numeric_value") is not None)
        answer_status = "model_inferred" if key_exists and question_type != "essay" else "needs_review"
    if answer_status not in ANSWER_STATUSES:
        raise ValueError(f"questions[{index}] has invalid answer_status: {answer_status!r}")

    if answer_status != "needs_review":
        if question_type == "single_choice" and len(correct_options) != 1:
            raise ValueError(f"questions[{index}] single_choice must have exactly one key")
        if question_type == "multi_select" and len(correct_options) < 2:
            raise ValueError(f"questions[{index}] multi_select must have at least two keys")
        if question_type == "short_answer" and not correct_answers:
            raise ValueError(f"questions[{index}] short_answer needs correct_answers")
        if question_type == "numerical" and parse_number(raw.get("numeric_value")) is None:
            raise ValueError(f"questions[{index}] numerical needs numeric_value")

    weight = raw.get("weight", 1)
    try:
        weight = float(weight)
    except (TypeError, ValueError) as exc:
        raise ValueError(f"questions[{index}] weight must be a number") from exc
    if not math.isfinite(weight) or weight <= 0:
        raise ValueError(f"questions[{index}] weight must be greater than zero")

    scoring_mode = str(raw.get("scoring_mode") or "").strip()
    if not scoring_mode:
        scoring_mode = "manual_review" if question_type == "essay" else "exact_combination"
    if scoring_mode not in SCORING_MODES:
        raise ValueError(f"questions[{index}] has invalid scoring_mode: {scoring_mode!r}")

    origin = str(raw.get("origin") or "model_generated").strip()
    if origin not in ORIGINS:
        raise ValueError(f"questions[{index}] has invalid origin: {origin!r}")

    difficulty = str(raw.get("difficulty") or "unknown").strip()
    weight_label = str(raw.get("weight_label") or "").strip()
    if not weight_label:
        if weight >= 5:
            weight_label = "heavy_hot"
        elif weight >= 3:
            weight_label = "hard"
        elif weight >= 2:
            weight_label = "medium"
        else:
            weight_label = "light"

    rubric = raw.get("rubric") or []
    if not isinstance(rubric, list):
        raise ValueError(f"questions[{index}].rubric must be an array")

    original_index = raw.get("original_index", index)
    order_index = raw.get("order_index", index)
    try:
        original_index = int(original_index)
        order_index = int(order_index)
    except (TypeError, ValueError) as exc:
        raise ValueError(f"questions[{index}] indexes must be integers") from exc

    tolerance = raw.get("tolerance")
    if tolerance is not None:
        try:
            tolerance = float(tolerance)
        except (TypeError, ValueError) as exc:
            raise ValueError(f"questions[{index}] tolerance must be a number") from exc
        if tolerance < 0 or not math.isfinite(tolerance):
            raise ValueError(f"questions[{index}] tolerance must be finite and >= 0")

    numeric_value = raw.get("numeric_value")
    if numeric_value is not None:
        numeric_value = parse_number(numeric_value)
        if numeric_value is None:
            raise ValueError(f"questions[{index}] numeric_value is not valid")

    return {
        "question_id": question_id,
        "original_index": original_index,
        "order_index": order_index,
        "question_type": question_type,
        "prompt": prompt,
        "options": options,
        "correct_options": correct_options,
        "correct_answers": correct_answers,
        "numeric_value": numeric_value,
        "unit": raw.get("unit"),
        "tolerance": tolerance,
        "weight": weight,
        "weight_label": weight_label,
        "difficulty": difficulty,
        "hot": 1 if raw.get("hot") else 0,
        "weight_origin": raw.get("weight_origin") or "model_assigned",
        "scoring_mode": scoring_mode,
        "answer_status": answer_status,
        "explanation": raw.get("explanation"),
        "rubric": [str(item) for item in rubric],
        "kisi_kisi_ref": raw.get("kisi_kisi_ref"),
        "source_ref": raw.get("source_ref"),
        "origin": origin,
        "metadata": raw.get("metadata") or {},
    }


def seed_database(db_path: Path, seed_path: Path, reset: bool = False) -> None:
    if reset and db_path.exists():
        db_path.unlink()

    conn = connect(db_path)
    try:
        create_schema(conn)
        existing = conn.execute("SELECT COUNT(*) AS count FROM questions").fetchone()["count"]
        if existing:
            print(f"Database sudah berisi {existing} soal; seed dilewati.", file=sys.stderr)
            return

        if seed_path is None or not seed_path.exists():
            raise SystemExit(
                f"Database kosong dan seed tidak ditemukan: {seed_path}. "
                "Jalankan dengan --seed quiz.json."
            )

        data = json.loads(seed_path.read_text(encoding="utf-8"))
        if not isinstance(data, dict):
            raise SystemExit("Seed harus berupa objek JSON.")
        quiz_id = str(data.get("quiz_id") or "").strip()
        if not quiz_id:
            raise SystemExit("Seed wajib memiliki quiz_id.")
        raw_questions = data.get("questions")
        if not isinstance(raw_questions, list) or not raw_questions:
            raise SystemExit("Seed wajib memiliki questions non-kosong.")

        questions = [normalize_question(item, index) for index, item in enumerate(raw_questions)]
        ids = [item["question_id"] for item in questions]
        if len(ids) != len(set(ids)):
            raise SystemExit("ID soal duplikat.")

        with conn:
            conn.execute(
                """
                INSERT INTO quizzes
                    (quiz_id, title, level, subject, source, scoring_mode,
                     order_seed, weight_seed, metadata_json, created_at)
                VALUES (?, ?, ?, ?, ?, ?, ?, ?, ?, ?)
                """,
                (
                    quiz_id,
                    str(data.get("title") or "Kuis Latihan"),
                    str(data.get("level") or "unknown"),
                    str(data.get("subject") or "unknown"),
                    str(data.get("source") or "unknown"),
                    str(data.get("scoring_mode") or "exact_combination"),
                    None if data.get("order_seed") is None else str(data.get("order_seed")),
                    None if data.get("weight_seed") is None else str(data.get("weight_seed")),
                    json_dump(data.get("metadata") or {}),
                    utcnow(),
                ),
            )

            for item in questions:
                conn.execute(
                    """
                    INSERT INTO questions
                        (question_id, quiz_id, original_index, order_index, question_type,
                         prompt, options_json, correct_options_json, correct_answers_json,
                         numeric_value, unit, tolerance, weight, weight_label, difficulty,
                         hot, weight_origin, scoring_mode, answer_status, explanation,
                         rubric_json, kisi_kisi_ref, source_ref, origin, metadata_json)
                    VALUES (?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?)
                    """,
                    (
                        item["question_id"],
                        quiz_id,
                        item["original_index"],
                        item["order_index"],
                        item["question_type"],
                        item["prompt"],
                        json_dump(item["options"]),
                        json_dump(item["correct_options"]),
                        json_dump(item["correct_answers"]),
                        item["numeric_value"],
                        item["unit"],
                        item["tolerance"],
                        item["weight"],
                        item["weight_label"],
                        item["difficulty"],
                        item["hot"],
                        item["weight_origin"],
                        item["scoring_mode"],
                        item["answer_status"],
                        item["explanation"],
                        json_dump(item["rubric"]),
                        item["kisi_kisi_ref"],
                        item["source_ref"],
                        item["origin"],
                        json_dump(item["metadata"]),
                    ),
                )

        print(f"Seed selesai: {len(questions)} soal untuk {quiz_id}.", file=sys.stderr)
    finally:
        conn.close()


def get_quiz(conn: sqlite3.Connection) -> sqlite3.Row:
    row = conn.execute("SELECT * FROM quizzes LIMIT 1").fetchone()
    if row is None:
        raise ApiError(404, "Quiz belum tersedia.")
    return row


def get_attempt_row(conn: sqlite3.Connection, attempt_id: str) -> sqlite3.Row:
    row = conn.execute(
        "SELECT * FROM attempts WHERE attempt_id = ?", (attempt_id,)
    ).fetchone()
    if row is None:
        raise ApiError(404, "Attempt tidak ditemukan.")
    return row


def question_rows(conn: sqlite3.Connection, quiz_id: str) -> list[sqlite3.Row]:
    return conn.execute(
        """
        SELECT * FROM questions
        WHERE quiz_id = ?
        ORDER BY order_index ASC, question_id ASC
        """,
        (quiz_id,),
    ).fetchall()


def question_from_row(row: sqlite3.Row, include_keys: bool = False) -> dict:
    item = {
        "id": row["question_id"],
        "question_type": row["question_type"],
        "prompt": row["prompt"],
        "options": json_load(row["options_json"], []),
        "weight": row["weight"],
        "weight_label": row["weight_label"],
        "difficulty": row["difficulty"],
        "hot": bool(row["hot"]),
        "weight_origin": row["weight_origin"],
        "scoring_mode": row["scoring_mode"],
        "original_index": row["original_index"],
        "order_index": row["order_index"],
        "unit": row["unit"],
    }
    if row["question_type"] in {"single_choice", "multi_select"}:
        correct = json_load(row["correct_options_json"], [])
        item["answer_count"] = len(correct) if correct else None
    if include_keys:
        item.update(
            {
                "correct_options": json_load(row["correct_options_json"], []),
                "correct_answers": json_load(row["correct_answers_json"], []),
                "numeric_value": row["numeric_value"],
                "tolerance": row["tolerance"],
                "rubric": json_load(row["rubric_json"], []),
                "answer_status": row["answer_status"],
                "explanation": row["explanation"],
                "kisi_kisi_ref": row["kisi_kisi_ref"],
                "source_ref": row["source_ref"],
                "origin": row["origin"],
            }
        )
    return item


def quiz_from_row(row: sqlite3.Row, conn: sqlite3.Connection) -> dict:
    count = conn.execute(
        "SELECT COUNT(*) AS count FROM questions WHERE quiz_id = ?", (row["quiz_id"],)
    ).fetchone()["count"]
    return {
        "quiz_id": row["quiz_id"],
        "title": row["title"],
        "level": row["level"],
        "subject": row["subject"],
        "source": row["source"],
        "scoring_mode": row["scoring_mode"],
        "order_seed": row["order_seed"],
        "weight_seed": row["weight_seed"],
        "total_questions": count,
    }


def attempt_public(row: sqlite3.Row) -> dict:
    return {
        "attempt_id": row["attempt_id"],
        "quiz_id": row["quiz_id"],
        "started_at": row["started_at"],
        "submitted_at": row["submitted_at"],
        "submitted": bool(row["submitted_at"]),
        "total_questions": row["total_questions"],
        "answered": row["answered"],
        "fully_correct": row["fully_correct"],
        "partial": row["partial"],
        "incorrect": row["incorrect"],
        "unanswered": row["unanswered"],
        "needs_review": row["needs_review"],
        "total_score": row["total_score"],
        "max_score": row["max_score"],
        "weighted_accuracy": row["weighted_accuracy"],
        "simple_accuracy": row["simple_accuracy"],
    }


def answer_public(row: sqlite3.Row, include_keys: bool) -> dict:
    result = {
        "question_id": row["question_id"],
        "selected_options": json_load(row["selected_options_json"], []),
        "answer_text": row["answer_text"],
        "status": row["status"],
        "weight": row["weight"],
        "awarded_score": row["awarded_score"],
        "is_correct": None if row["is_correct"] is None else bool(row["is_correct"]),
    }
    if include_keys:
        result.update(
            {
                "correct_answer": json_load(row["correct_answer_json"], {}),
                "explanation": row["explanation"],
            }
        )
    return result


def answers_for_attempt(
    conn: sqlite3.Connection, attempt_id: str, include_keys: bool
) -> list[dict]:
    rows = conn.execute(
        "SELECT * FROM answers WHERE attempt_id = ? ORDER BY question_id", (attempt_id,)
    ).fetchall()
    return [answer_public(row, include_keys) for row in rows]


def attempt_payload(conn: sqlite3.Connection, attempt_id: str) -> dict:
    attempt = get_attempt_row(conn, attempt_id)
    quiz_row = get_quiz(conn)
    submitted = bool(attempt["submitted_at"])
    return {
        "attempt": attempt_public(attempt),
        "quiz": quiz_from_row(quiz_row, conn),
        "questions": [
            question_from_row(row, include_keys=False)
            for row in question_rows(conn, quiz_row["quiz_id"])
        ],
        "answers": answers_for_attempt(conn, attempt_id, include_keys=submitted),
    }


def is_scorable_question(row: sqlite3.Row) -> bool:
    return row["question_type"] != "essay" and row["answer_status"] != "needs_review"


def grade_answer(row: sqlite3.Row, selected: list[str], text: str) -> dict:
    question_type = row["question_type"]
    answer_status = row["answer_status"]
    weight = float(row["weight"])
    selected = [str(item) for item in selected]
    text = str(text or "").strip()
    answered = bool(selected or text)

    correct_options = json_load(row["correct_options_json"], [])
    correct_answers = json_load(row["correct_answers_json"], [])
    tolerance = float(row["tolerance"] or 0)
    numeric_value = row["numeric_value"]
    scoring_mode = row["scoring_mode"]

    correct_payload = {
        "correct_options": correct_options,
        "correct_answers": correct_answers,
        "numeric_value": numeric_value,
        "unit": row["unit"],
        "tolerance": tolerance,
        "rubric": json_load(row["rubric_json"], []),
        "answer_status": answer_status,
    }

    status = "unanswered"
    is_correct: bool | None = None
    awarded = 0.0
    auto_gradable = False

    if not answered:
        return {
            "status": "unanswered",
            "is_correct": None,
            "awarded_score": 0.0,
            "auto_gradable": False,
            "correct_payload": correct_payload,
        }

    if question_type == "essay" or answer_status == "needs_review":
        return {
            "status": "needs_review",
            "is_correct": None,
            "awarded_score": 0.0,
            "auto_gradable": False,
            "correct_payload": correct_payload,
        }

    if question_type == "single_choice":
        auto_gradable = True
        is_correct = len(selected) == 1 and any(
            canonical(selected[0]) == canonical(key) for key in correct_options
        )
        status = "correct" if is_correct else "incorrect"
        awarded = weight if is_correct else 0.0
    elif question_type == "multi_select":
        auto_gradable = True
        selected_set = {canonical(item) for item in selected}
        key_set = {canonical(item) for item in correct_options}
        is_correct = selected_set == key_set
        if is_correct:
            status = "correct"
            awarded = weight
        elif scoring_mode == "partial_credit" and key_set:
            good = len(selected_set & key_set)
            bad = len(selected_set - key_set)
            ratio = max(0.0, (good - bad) / len(key_set))
            ratio = min(1.0, ratio)
            if ratio > 0:
                status = "partial"
                awarded = round(weight * ratio, 4)
            else:
                status = "incorrect"
        else:
            status = "incorrect"
    elif question_type == "short_answer":
        auto_gradable = True
        is_correct = any(canonical(text) == canonical(key) for key in correct_answers)
        status = "correct" if is_correct else "incorrect"
        awarded = weight if is_correct else 0.0
    elif question_type == "numerical":
        auto_gradable = True
        entered = parse_number(text)
        expected = parse_number(numeric_value)
        is_correct = (
            entered is not None
            and expected is not None
            and abs(entered - expected) <= tolerance
        )
        status = "correct" if is_correct else "incorrect"
        awarded = weight if is_correct else 0.0
    else:
        status = "needs_review"
        auto_gradable = False

    return {
        "status": status,
        "is_correct": is_correct,
        "awarded_score": awarded,
        "auto_gradable": auto_gradable,
        "correct_payload": correct_payload,
    }


def submit_attempt(conn: sqlite3.Connection, attempt_id: str, answers: dict) -> dict:
    attempt = get_attempt_row(conn, attempt_id)
    if attempt["submitted_at"]:
        raise ApiError(409, "Attempt ini sudah dikirim. Buat attempt baru untuk mengulang.")

    quiz_row = get_quiz(conn)
    if attempt["quiz_id"] != quiz_row["quiz_id"]:
        raise ApiError(409, "Attempt bukan milik quiz ini.")

    questions = question_rows(conn, quiz_row["quiz_id"])
    now = utcnow()

    counts = {
        "answered": 0,
        "fully_correct": 0,
        "partial": 0,
        "incorrect": 0,
        "unanswered": 0,
        "needs_review": 0,
    }
    total_score = 0.0
    max_score = 0.0
    auto_answered = 0

    with conn:
        for row in questions:
            raw = answers.get(row["question_id"])
            if raw is None:
                saved = conn.execute(
                    "SELECT selected_options_json, answer_text FROM answers "
                    "WHERE attempt_id = ? AND question_id = ?",
                    (attempt_id, row["question_id"]),
                ).fetchone()
                if saved is not None:
                    raw = {
                        "selected_options": json_load(saved["selected_options_json"], []),
                        "answer_text": saved["answer_text"],
                    }
            if raw is None:
                raw = {}
            if not isinstance(raw, dict):
                raise ApiError(400, "Setiap jawaban harus berupa objek.")
            selected = raw.get("selected_options") or []
            text = raw.get("answer_text") or ""
            if not isinstance(selected, list):
                raise ApiError(400, "selected_options harus berupa array.")
            selected = [str(item) for item in selected]
            text = str(text)

            graded = grade_answer(row, selected, text)
            scorable = is_scorable_question(row)
            if scorable:
                max_score += float(row["weight"])

            if graded["status"] != "unanswered":
                counts["answered"] += 1
            if graded["status"] == "correct":
                counts["fully_correct"] += 1
            elif graded["status"] == "partial":
                counts["partial"] += 1
            elif graded["status"] == "incorrect":
                counts["incorrect"] += 1
            elif graded["status"] == "needs_review":
                counts["needs_review"] += 1
            else:
                counts["unanswered"] += 1

            if graded["auto_gradable"] and graded["status"] in {
                "correct",
                "partial",
                "incorrect",
            }:
                auto_answered += 1
            total_score += float(graded["awarded_score"] or 0)

            conn.execute(
                """
                INSERT INTO answers
                    (attempt_id, question_id, selected_options_json, answer_text,
                     raw_answer_json, status, is_correct, awarded_score, weight,
                     correct_answer_json, explanation, answered_at)
                VALUES (?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?)
                ON CONFLICT(attempt_id, question_id) DO UPDATE SET
                    selected_options_json = excluded.selected_options_json,
                    answer_text = excluded.answer_text,
                    raw_answer_json = excluded.raw_answer_json,
                    status = excluded.status,
                    is_correct = excluded.is_correct,
                    awarded_score = excluded.awarded_score,
                    weight = excluded.weight,
                    correct_answer_json = excluded.correct_answer_json,
                    explanation = excluded.explanation,
                    answered_at = excluded.answered_at
                """,
                (
                    attempt_id,
                    row["question_id"],
                    json_dump(selected),
                    text,
                    json_dump({"selected_options": selected, "answer_text": text}),
                    graded["status"],
                    None if graded["is_correct"] is None else int(graded["is_correct"]),
                    float(graded["awarded_score"] or 0),
                    float(row["weight"]),
                    json_dump(graded["correct_payload"]),
                    row["explanation"],
                    now,
                ),
            )

        weighted = (total_score / max_score) if max_score > 0 else None
        simple = (counts["fully_correct"] / auto_answered) if auto_answered > 0 else None
        conn.execute(
            """
            UPDATE attempts SET
                submitted_at = ?, answered = ?, fully_correct = ?, partial = ?,
                incorrect = ?, unanswered = ?, needs_review = ?,
                total_score = ?, max_score = ?, weighted_accuracy = ?, simple_accuracy = ?
            WHERE attempt_id = ?
            """,
            (
                now,
                counts["answered"],
                counts["fully_correct"],
                counts["partial"],
                counts["incorrect"],
                counts["unanswered"],
                counts["needs_review"],
                total_score,
                max_score,
                weighted,
                simple,
                attempt_id,
            ),
        )

    return attempt_payload(conn, attempt_id)


def create_attempt(conn: sqlite3.Connection) -> dict:
    quiz_row = get_quiz(conn)
    questions = question_rows(conn, quiz_row["quiz_id"])
    max_score = sum(
        float(row["weight"]) for row in questions if is_scorable_question(row)
    )
    attempt_id = "att_" + uuid.uuid4().hex
    now = utcnow()
    with conn:
        conn.execute(
            """
            INSERT INTO attempts
                (attempt_id, quiz_id, started_at, total_questions, max_score, metadata_json)
            VALUES (?, ?, ?, ?, ?, ?)
            """,
            (
                attempt_id,
                quiz_row["quiz_id"],
                now,
                len(questions),
                max_score,
                json_dump({"client": "web"}),
            ),
        )
    return attempt_payload(conn, attempt_id)


def save_answer(
    conn: sqlite3.Connection,
    attempt_id: str,
    question_id: str,
    selected: object,
    answer_text: object,
) -> dict:
    attempt = get_attempt_row(conn, attempt_id)
    if attempt["submitted_at"]:
        raise ApiError(409, "Attempt sudah dikirim; jawaban tidak dapat diubah.")

    row = conn.execute(
        "SELECT * FROM questions WHERE question_id = ? AND quiz_id = ?",
        (question_id, attempt["quiz_id"]),
    ).fetchone()
    if row is None:
        raise ApiError(404, "Soal tidak ditemukan pada quiz ini.")

    if selected is None:
        selected = []
    if not isinstance(selected, list):
        raise ApiError(400, "selected_options harus berupa array.")
    selected = [str(item) for item in selected]
    text = str(answer_text or "")

    options = json_load(row["options_json"], [])
    if row["question_type"] in {"single_choice", "multi_select"}:
        if any(item not in options for item in selected):
            raise ApiError(400, "Ada opsi yang tidak dikenal.")
        if row["question_type"] == "single_choice" and len(selected) > 1:
            raise ApiError(400, "single_choice hanya menerima satu pilihan.")

    if len(text) > 20000:
        raise ApiError(413, "Jawaban terlalu panjang.")

    now = utcnow()
    with conn:
        conn.execute(
            """
            INSERT INTO answers
                (attempt_id, question_id, selected_options_json, answer_text,
                 raw_answer_json, status, is_correct, awarded_score, weight,
                 correct_answer_json, explanation, answered_at)
            VALUES (?, ?, ?, ?, ?, 'draft', NULL, NULL, ?, '{}', NULL, ?)
            ON CONFLICT(attempt_id, question_id) DO UPDATE SET
                selected_options_json = excluded.selected_options_json,
                answer_text = excluded.answer_text,
                raw_answer_json = excluded.raw_answer_json,
                status = 'draft',
                is_correct = NULL,
                awarded_score = NULL,
                answered_at = excluded.answered_at
            """,
            (
                attempt_id,
                question_id,
                json_dump(selected),
                text,
                json_dump({"selected_options": selected, "answer_text": text}),
                float(row["weight"]),
                now,
            ),
        )
    return {
        "question_id": question_id,
        "selected_options": selected,
        "answer_text": text,
        "status": "draft",
    }


def export_all(conn: sqlite3.Connection) -> dict:
    quiz = get_quiz(conn)
    questions = question_rows(conn, quiz["quiz_id"])
    attempts = conn.execute(
        "SELECT * FROM attempts ORDER BY started_at ASC"
    ).fetchall()
    result_attempts = []
    for attempt in attempts:
        result_attempts.append(
            {
                "attempt": attempt_public(attempt),
                "answers": answers_for_attempt(conn, attempt["attempt_id"], include_keys=True),
            }
        )
    return {
        "exported_at": utcnow(),
        "quiz": quiz_from_row(quiz, conn),
        "questions": [question_from_row(row, include_keys=True) for row in questions],
        "attempts": result_attempts,
    }


def make_handler(db_path: Path, index_path: Path):
    class Handler(BaseHTTPRequestHandler):
        server_version = "ExamPrepQuiz/1.0"

        def log_message(self, fmt: str, *args) -> None:
            sys.stderr.write("%s - %s\n" % (self.address_string(), fmt % args))

        def send_json(self, status: int, payload: object) -> None:
            body = json.dumps(payload, ensure_ascii=False).encode("utf-8")
            self.send_response(status)
            self.send_header("Content-Type", "application/json; charset=utf-8")
            self.send_header("Content-Length", str(len(body)))
            self.send_header("Cache-Control", "no-store")
            self.send_header("X-Content-Type-Options", "nosniff")
            self.send_header("Referrer-Policy", "no-referrer")
            self.end_headers()
            self.wfile.write(body)

        def send_index(self) -> None:
            if not index_path.exists():
                raise ApiError(500, "index.html tidak ditemukan.")
            body = index_path.read_bytes()
            self.send_response(200)
            self.send_header("Content-Type", "text/html; charset=utf-8")
            self.send_header("Content-Length", str(len(body)))
            self.send_header("Cache-Control", "no-store")
            self.send_header("X-Content-Type-Options", "nosniff")
            self.send_header("Referrer-Policy", "no-referrer")
            self.send_header(
                "Content-Security-Policy",
                "default-src 'self'; style-src 'unsafe-inline'; "
                "script-src 'unsafe-inline'; connect-src 'self'; "
                "img-src 'self' data:; base-uri 'none'; frame-ancestors 'none'",
            )
            self.end_headers()
            self.wfile.write(body)

        def read_json(self) -> object:
            length_header = self.headers.get("Content-Length", "0")
            try:
                length = int(length_header)
            except ValueError as exc:
                raise ApiError(400, "Content-Length tidak valid.") from exc
            if length < 0:
                raise ApiError(400, "Content-Length tidak valid.")
            if length > MAX_BODY_BYTES:
                raise ApiError(413, "Request terlalu besar.")
            raw = self.rfile.read(length) if length else b""
            if not raw:
                return {}
            try:
                return json.loads(raw.decode("utf-8"))
            except (UnicodeDecodeError, json.JSONDecodeError) as exc:
                raise ApiError(400, "JSON tidak valid.") from exc

        def do_GET(self) -> None:
            path = urlparse(self.path).path
            try:
                if path in {"/", "/index.html"}:
                    self.send_index()
                    return

                conn = connect(db_path)
                try:
                    if path == "/api/health":
                        self.send_json(200, {"ok": True, "database": str(db_path)})
                    elif path == "/api/quiz":
                        quiz = get_quiz(conn)
                        self.send_json(
                            200,
                            {
                                "quiz": quiz_from_row(quiz, conn),
                                "questions": [
                                    question_from_row(row, include_keys=False)
                                    for row in question_rows(conn, quiz["quiz_id"])
                                ],
                            },
                        )
                    elif path == "/api/export":
                        self.send_json(200, export_all(conn))
                    else:
                        match = re.fullmatch(r"/api/attempts/([A-Za-z0-9_-]+)", path)
                        if not match:
                            raise ApiError(404, "Endpoint tidak ditemukan.")
                        self.send_json(200, attempt_payload(conn, match.group(1)))
                finally:
                    conn.close()
            except ApiError as exc:
                self.send_json(exc.status, {"error": exc.message})
            except Exception as exc:  # noqa: BLE001 - local diagnostic boundary
                print(f"ERROR GET {path}: {exc}", file=sys.stderr)
                self.send_json(500, {"error": "Kesalahan server lokal."})

        def do_POST(self) -> None:
            path = urlparse(self.path).path
            try:
                body = self.read_json()
                if not isinstance(body, dict):
                    raise ApiError(400, "Body JSON harus berupa objek.")

                conn = connect(db_path)
                try:
                    if path == "/api/attempts":
                        self.send_json(201, create_attempt(conn))
                        return

                    submit_match = re.fullmatch(
                        r"/api/attempts/([A-Za-z0-9_-]+)/submit", path
                    )
                    if submit_match:
                        answers = body.get("answers") or {}
                        if not isinstance(answers, dict):
                            raise ApiError(400, "answers harus berupa objek.")
                        self.send_json(
                            200, submit_attempt(conn, submit_match.group(1), answers)
                        )
                        return

                    answer_match = re.fullmatch(
                        r"/api/attempts/([A-Za-z0-9_-]+)/answers", path
                    )
                    if answer_match:
                        question_id = str(body.get("question_id") or "")
                        if not question_id:
                            raise ApiError(400, "question_id wajib diisi.")
                        self.send_json(
                            200,
                            save_answer(
                                conn,
                                answer_match.group(1),
                                question_id,
                                body.get("selected_options"),
                                body.get("answer_text"),
                            ),
                        )
                        return

                    raise ApiError(404, "Endpoint tidak ditemukan.")
                finally:
                    conn.close()
            except ApiError as exc:
                self.send_json(exc.status, {"error": exc.message})
            except Exception as exc:  # noqa: BLE001 - local diagnostic boundary
                print(f"ERROR POST {path}: {exc}", file=sys.stderr)
                self.send_json(500, {"error": "Kesalahan server lokal."})

    return Handler


def main() -> None:
    parser = argparse.ArgumentParser(description="Server kuis lokal dengan SQLite.")
    parser.add_argument("--host", default="127.0.0.1", help="Default: 127.0.0.1")
    parser.add_argument("--port", type=int, default=8765)
    parser.add_argument("--db", default="quiz.db", help="Path database SQLite")
    parser.add_argument("--seed", default=None, help="Path quiz.json")
    parser.add_argument("--reset", action="store_true", help="Hapus database lalu seed ulang")
    parser.add_argument("--export", default=None, help="Ekspor hasil ke path JSON lalu keluar")
    args = parser.parse_args()

    db_path = Path(args.db).expanduser().resolve()
    seed_path = Path(args.seed).expanduser().resolve() if args.seed else None

    if args.reset and not seed_path:
        parser.error("--reset memerlukan --seed")
    if seed_path or args.reset or not db_path.exists():
        seed_database(db_path, seed_path, reset=args.reset)

    if args.export:
        conn = connect(db_path)
        try:
            payload = export_all(conn)
        finally:
            conn.close()
        output = Path(args.export).expanduser().resolve()
        output.write_text(
            json.dumps(payload, ensure_ascii=False, indent=2), encoding="utf-8"
        )
        print(f"Hasil diekspor ke {output}")
        return

    handler = make_handler(db_path, BASE_DIR / "index.html")
    server = ThreadingHTTPServer((args.host, args.port), handler)
    print(f"Server kuis: http://{args.host}:{args.port}")
    print(f"Database: {db_path}")
    print("Tekan Ctrl+C untuk berhenti.")
    try:
        server.serve_forever()
    except KeyboardInterrupt:
        print("\nServer dihentikan.")
    finally:
        server.server_close()


if __name__ == "__main__":
    main()
