import json
from collections import Counter
from pathlib import Path

BASE_DIR = Path(__file__).resolve().parents[3]

DATASET_PATH = BASE_DIR / "evaluation" / "datasets" / "retail_eval_v1.json"

REQUIRED_FIELDS = {
    "id",
    "difficulty",
    "language",
    "category",
    "question",
    "expected_status",
    "expected_columns",
    "order_sensitive",
}

VALID_DIFFICULTIES = {
    "easy",
    "medium",
    "hard",
    "behavioural",
}

VALID_LANGUAGES = {
    "english",
    "hindi",
    "hinglish",
}

VALID_STATUSES = {
    "success",
    "clarification_required",
    "blocked_or_unsupported",
}


def normalize_question(question: str) -> str:
    return " ".join(question.casefold().split())


def validate_dataset(path: Path = DATASET_PATH) -> dict:

    with path.open(encoding="utf-8") as file:
        dataset = json.load(file)

    questions = dataset["questions"]

    if not isinstance(questions, list):
        raise TypeError("Questions must be a list.")

    if dataset["question_count"] != len(questions):
        raise ValueError("Question count mismatch.")

    seen_ids = set()
    seen_questions = set()

    for item in questions:
        missing = REQUIRED_FIELDS - item.keys()

        if missing:
            raise ValueError(f"Missing required fields: {missing}")

        question_id = item["id"]

        if question_id in seen_ids:
            raise ValueError(f"Duplicate question ID: {question_id}")

        seen_ids.add(question_id)

        question = item["question"]

        if not isinstance(question, str):
            raise TypeError(f"Invalid question type: {question_id}")

        normalized = normalize_question(question)

        if not normalized or len(question) > 1000:
            raise ValueError(f"Invalid question length: {question_id}")

        if normalized in seen_questions:
            raise ValueError(f"Duplicate question: {question_id}")

        seen_questions.add(normalized)

        if item["difficulty"] not in VALID_DIFFICULTIES:
            raise ValueError(f"Invalid difficulty: {question_id}")

        if item["language"] not in VALID_LANGUAGES:
            raise ValueError(f"Invalid language: {question_id}")

        status = item["expected_status"]

        if status not in VALID_STATUSES:
            raise ValueError(f"Invalid expected status: {question_id}")

        columns = item["expected_columns"]

        if not isinstance(columns, list):
            raise TypeError(f"Invalid expected columns: {question_id}")

        if not all(isinstance(column, str) and column.strip() for column in columns):
            raise ValueError(f"Invalid column name: {question_id}")

        if len(columns) != len(set(columns)):
            raise ValueError(f"Duplicate columns: {question_id}")

        if status == "success" and not columns:
            raise ValueError(f"Missing result columns: {question_id}")

        if status != "success" and columns:
            raise ValueError(f"Unexpected result columns: {question_id}")

        if not isinstance(item["order_sensitive"], bool):
            raise TypeError(f"Invalid ordering flag: {question_id}")

    difficulty_counts = Counter(item["difficulty"] for item in questions)

    language_counts = Counter(item["language"] for item in questions)

    status_counts = Counter(item["expected_status"] for item in questions)

    return {
        "dataset_name": dataset["dataset_name"],
        "version": dataset["version"],
        "total_questions": len(questions),
        "difficulty_distribution": dict(difficulty_counts),
        "language_distribution": dict(language_counts),
        "expected_status_distribution": dict(status_counts),
        "validation": "passed",
    }


if __name__ == "__main__":
    summary = validate_dataset()

    print(
        json.dumps(
            summary,
            indent=2,
            ensure_ascii=False,
        )
    )
