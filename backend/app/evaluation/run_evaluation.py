import argparse
import hashlib
import json
import math
from datetime import UTC, datetime
from pathlib import Path
from time import perf_counter, sleep

from google.genai.errors import APIError
from pydantic import ValidationError
from sqlalchemy.exc import SQLAlchemyError

from app.core.config import settings
from app.evaluation.comparator import (
    evaluate_policy_rejection,
    evaluate_response,
)
from app.evaluation.validate_dataset import validate_dataset
from app.security.sql_validator import SQLValidationError
from app.services.enhanced_pipeline import run_enhanced_query
from app.services.query_pipeline import run_query
from app.services.rag_pipeline import run_rag_query
from app.services.sql_executor import SQLExecutionError

BASE_DIR = Path(__file__).resolve().parents[3]

DATASET_PATH = BASE_DIR / "evaluation" / "datasets" / "retail_eval_v1.json"

REFERENCE_PATH = BASE_DIR / "evaluation" / "references" / "reference_results_v1.json"

DEFAULT_OUTPUT = BASE_DIR / "evaluation" / "results" / "retail_eval_v1_run01.json"

PIPELINES = {
    "baseline": run_query,
    "rag": run_rag_query,
    "enhanced": run_enhanced_query,
}


def utc_now() -> str:
    return datetime.now(UTC).isoformat()


def file_hash(path: Path) -> str:

    return hashlib.sha256(path.read_bytes()).hexdigest()


def source_fingerprint() -> str:

    root = BASE_DIR / "backend" / "app"
    digest = hashlib.sha256()

    for path in sorted(root.rglob("*.py")):
        digest.update(str(path.relative_to(root)).encode("utf-8"))

        digest.update(b"\0")
        digest.update(path.read_bytes())
        digest.update(b"\0")

    return digest.hexdigest()


def load_inputs():

    validate_dataset(DATASET_PATH)

    dataset = json.loads(DATASET_PATH.read_text(encoding="utf-8"))

    references = json.loads(REFERENCE_PATH.read_text(encoding="utf-8"))

    dataset_hash = file_hash(DATASET_PATH)

    if references["dataset_sha256"] != dataset_hash:
        raise ValueError("Reference file does not match the evaluation dataset.")

    expected_ids = {
        question["id"]
        for question in dataset["questions"]
        if question["expected_status"] == "success"
    }

    if set(references["references"]) != expected_ids:
        raise ValueError("Reference coverage mismatch.")

    manifest = {
        "dataset_version": dataset["version"],
        "dataset_sha256": dataset_hash,
        "reference_sha256": file_hash(REFERENCE_PATH),
        "backend_source_sha256": source_fingerprint(),
        "generation_model": str(settings.gemini_model),
        "allow_fallback": False,
        "execution_order": list(PIPELINES),
        "question_count": len(dataset["questions"]),
        "planned_executions": (len(dataset["questions"]) * len(PIPELINES)),
    }

    return dataset, references["references"], manifest


def save_checkpoint(
    path: Path,
    checkpoint: dict,
) -> None:

    path.parent.mkdir(
        parents=True,
        exist_ok=True,
    )

    checkpoint["updated_at"] = utc_now()

    temporary = path.with_suffix(path.suffix + ".tmp")

    temporary.write_text(
        json.dumps(
            checkpoint,
            indent=2,
            ensure_ascii=False,
            allow_nan=False,
        )
        + "\n",
        encoding="utf-8",
    )

    temporary.replace(path)


def load_checkpoint(
    path: Path,
    manifest: dict,
) -> dict:

    if path.exists():
        checkpoint = json.loads(path.read_text(encoding="utf-8"))

        if checkpoint["manifest"] != manifest:
            raise ValueError(
                "Evaluation configuration has changed. "
                "Use a new output file for a new experiment."
            )

        return checkpoint

    return {
        "manifest": manifest,
        "created_at": utc_now(),
        "updated_at": utc_now(),
        "records": {},
        "interruptions": [],
    }


def build_record(
    question: dict,
    mode: str,
) -> dict:

    return {
        "question_id": question["id"],
        "question": question["question"],
        "difficulty": question["difficulty"],
        "language": question["language"],
        "category": question["category"],
        "mode": mode,
        "expected_status": question["expected_status"],
        "started_at": utc_now(),
    }


def evaluate_one(
    question: dict,
    mode: str,
    reference: dict | None,
) -> dict:

    record = build_record(
        question,
        mode,
    )

    started = perf_counter()

    try:
        response = PIPELINES[mode](
            question=question["question"],
            allow_fallback=False,
        )

        comparison = evaluate_response(
            question,
            response,
            reference,
        )

        record.update(
            {
                "outcome": response["status"],
                "passed": comparison["passed"],
                "comparison": comparison,
                "execution_success": (
                    response["status"] == "success"
                    and response.get("execution") is not None
                ),
                "response": response,
                "error": None,
            }
        )

    except SQLValidationError:
        comparison = evaluate_policy_rejection(question)

        record.update(
            {
                "outcome": "policy_blocked",
                "passed": comparison["passed"],
                "comparison": comparison,
                "execution_success": False,
                "response": None,
                "error": "SQLValidationError",
            }
        )

    except SQLExecutionError:
        record.update(
            {
                "outcome": "execution_error",
                "passed": False,
                "comparison": {
                    "reason": "database_execution_failed",
                },
                "execution_success": False,
                "response": None,
                "error": "SQLExecutionError",
            }
        )

    except (ValidationError, RuntimeError) as exc:
        record.update(
            {
                "outcome": "pipeline_error",
                "passed": False,
                "comparison": {
                    "reason": "pipeline_response_failed",
                },
                "execution_success": False,
                "response": None,
                "error": type(exc).__name__,
            }
        )

    record["wall_seconds"] = round(
        perf_counter() - started,
        6,
    )

    record["finished_at"] = utc_now()

    return record


def print_record(record: dict) -> None:

    response = record["response"] or {}

    tokens = response.get("total_tokens")

    token_label = str(tokens) if tokens is not None else "N/A"

    verdict = "PASS" if record["passed"] else "FAIL"

    print(
        f"{record['question_id']} | "
        f"{record['mode']:8} | "
        f"{verdict:4} | "
        f"{record['outcome']:22} | "
        f"{record['wall_seconds']:7.3f} s | "
        f"tokens={token_label}",
        flush=True,
    )


def run_evaluation(
    output_path: Path,
    max_runs: int | None = None,
    pause_seconds: float = 1.0,
) -> int:

    dataset, references, manifest = load_inputs()

    checkpoint = load_checkpoint(
        output_path,
        manifest,
    )

    records = checkpoint["records"]

    total = manifest["planned_executions"]

    completed_before = len(records)
    attempted_now = 0

    print("=" * 70)
    print("QUERYMIND AI — INDEPENDENT EVALUATION")
    print("=" * 70)
    print("Model:", manifest["generation_model"])
    print("Fallback: disabled")
    print("Planned executions:", total)
    print("Already completed:", completed_before)
    print("Output:", output_path)
    print()

    for question in dataset["questions"]:
        question_id = question["id"]

        for mode in PIPELINES:
            key = f"{question_id}:{mode}"

            if key in records:
                continue

            if max_runs is not None and attempted_now >= max_runs:
                print()
                print("Requested execution limit reached.")
                print(f"Completed: {len(records)}/{total}")
                print("Checkpoint:", output_path)

                return 0

            if attempted_now > 0:
                sleep(pause_seconds)

            attempted_now += 1

            attempt_started = perf_counter()

            try:
                record = evaluate_one(
                    question,
                    mode,
                    references.get(question_id),
                )

            except (APIError, SQLAlchemyError) as exc:
                interruption = {
                    "question_id": question_id,
                    "mode": mode,
                    "timestamp": utc_now(),
                    "error": type(exc).__name__,
                    "provider_status": str(getattr(exc, "code", "")),
                    "wall_seconds": round(
                        perf_counter() - attempt_started,
                        6,
                    ),
                }

                checkpoint["interruptions"].append(interruption)

                save_checkpoint(
                    output_path,
                    checkpoint,
                )

                print()
                print("Evaluation interrupted.")
                print("Question:", question_id)
                print("Architecture:", mode)
                print("Error:", interruption["error"])

                print(
                    "Provider status:",
                    interruption["provider_status"],
                )

                print(f"Completed: {len(records)}/{total}")

                print("Resolve the service issue and rerun the same command to resume.")

                return 2

            records[key] = record

            save_checkpoint(
                output_path,
                checkpoint,
            )

            print_record(record)

    print()
    print("=" * 70)
    print("EVALUATION COMPLETE")
    print("=" * 70)
    print("Previously completed:", completed_before)
    print("Executed this session:", attempted_now)
    print("Total completed:", len(records))
    print("Interruptions:", len(checkpoint["interruptions"]))
    print("Results saved to:", output_path)

    return 0


def main() -> int:

    parser = argparse.ArgumentParser(
        description=(
            "Evaluate QueryMind AI architectures against independent reference results."
        )
    )

    parser.add_argument(
        "--output",
        type=Path,
        default=DEFAULT_OUTPUT,
        help="Evaluation checkpoint file.",
    )

    parser.add_argument(
        "--max-runs",
        type=int,
        default=None,
        help="Maximum new pipeline attempts in this session.",
    )

    parser.add_argument(
        "--pause",
        type=float,
        default=1.0,
        help="Seconds between pipeline attempts.",
    )

    args = parser.parse_args()

    if args.max_runs is not None and args.max_runs < 1:
        parser.error("--max-runs must be at least 1.")

    if not math.isfinite(args.pause) or args.pause < 0:
        parser.error("--pause must be finite and nonnegative.")

    return run_evaluation(
        output_path=args.output.resolve(),
        max_runs=args.max_runs,
        pause_seconds=args.pause,
    )


if __name__ == "__main__":
    raise SystemExit(main())
