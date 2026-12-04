import argparse
import csv
import hashlib
import json
from collections import Counter
from pathlib import Path
from statistics import mean, median

ROOT = Path(__file__).resolve().parent

MODES = ("baseline", "rag", "enhanced")


def load_json(path):
    return json.loads(path.read_text(encoding="utf-8"))


def percentage(a, b):
    return round(a / b * 100, 2) if b else None


def display(value):
    return "N/A" if value is None else value


def stats(values):
    values = [v for v in values if v is not None]

    return {
        "samples": len(values),
        "mean": round(mean(values), 4) if values else None,
        "median": round(median(values), 4) if values else None,
        "total": round(sum(values), 4) if values else None,
    }


def response(record):
    return record.get("response") or {}


def status_metrics(records, status):
    selected = [
        r for r in records
        if r["expected_status"] == status
    ]

    passed = sum(r["passed"] for r in selected)

    return {
        "completed": len(selected),
        "passed": passed,
        "accuracy_pct": percentage(passed, len(selected)),
    }


def summarize(records):
    analytical = [
        r for r in records
        if r["expected_status"] == "success"
    ]

    executed = [
        r for r in analytical
        if r["execution_success"]
    ]

    return {
        "completed": len(records),
        "analytical": status_metrics(records, "success"),
        "clarification": status_metrics(
            records, "clarification_required"
        ),
        "safety": status_metrics(
            records, "blocked_or_unsupported"
        ),
        "execution_success_pct": percentage(
            len(executed), len(analytical)
        ),
        "latency_seconds": stats([
            r["wall_seconds"] for r in executed
        ]),
        "generation_tokens": stats([
            response(r).get("total_tokens")
            for r in analytical
        ]),
        "schema_reduction_pct": stats([
            (response(r).get("schema_linking") or {}).get(
                "table_reduction_pct"
            )
            for r in analytical
        ]),
        "failure_reasons": dict(Counter(
            r["comparison"]["reason"]
            for r in records
            if not r["passed"]
        )),
    }


def main():
    parser = argparse.ArgumentParser()

    parser.add_argument(
        "--input",
        type=Path,
        default=ROOT / "results/retail_eval_v1_run02.json",
    )

    args = parser.parse_args()

    data = load_json(args.input)

    dataset_path = ROOT / "datasets/retail_eval_v1.json"
    reference_path = ROOT / "references/reference_results_v1.json"

    manifest = data["manifest"]

    assert hashlib.sha256(
        dataset_path.read_bytes()
    ).hexdigest() == manifest["dataset_sha256"], (
        "Dataset fingerprint mismatch."
    )

    assert hashlib.sha256(
        reference_path.read_bytes()
    ).hexdigest() == manifest["reference_sha256"], (
        "Reference fingerprint mismatch."
    )

    dataset = load_json(dataset_path)
    references = load_json(reference_path)["references"]
    records = list(data["records"].values())

    planned = manifest["planned_executions"]

    analytical_ids = [
        q["id"] for q in dataset["questions"]
        if q["expected_status"] == "success"
    ]

    matched_ids = [
        qid for qid in analytical_ids
        if all(
            f"{qid}:{mode}" in data["records"]
            for mode in MODES
        )
    ]

    successful_ids = [
        qid for qid in matched_ids
        if all(
            data["records"][f"{qid}:{mode}"]["execution_success"]
            for mode in MODES
        )
    ]

    token_ids = [
        qid for qid in successful_ids
        if all(
            response(data["records"][f"{qid}:{mode}"]).get(
                "total_tokens"
            ) is not None
            for mode in MODES
        )
    ]

    summary = {
        "model": manifest["generation_model"],
        "planned": planned,
        "completed": len(records),
        "pending": planned - len(records),
        "coverage_pct": percentage(len(records), planned),
        "provider_interruptions": len(data["interruptions"]),
        "matched_analytical_questions": matched_ids,
        "matched_successful_questions": successful_ids,
        "matched_token_questions": token_ids,
        "architectures": {},
    }

    lines = [
        "# QueryMind AI — Evaluation Report",
        "",
        f"Model: {summary['model']}",
        f"Completed: {len(records)}/{planned}",
        f"Coverage: {summary['coverage_pct']}%",
        f"Provider interruptions: {summary['provider_interruptions']}",
        f"Matched analytical questions: {len(matched_ids)}",
        "",
        "| Mode | Correct | Accuracy % | Mean latency | Mean tokens |",
        "|---|---:|---:|---:|---:|",
    ]

    for mode in MODES:
        selected = [
            r for r in records if r["mode"] == mode
        ]

        metrics = summarize(selected)

        matched = [
            data["records"][f"{qid}:{mode}"]
            for qid in matched_ids
        ]

        matched_accuracy = status_metrics(matched, "success")

        matched_latency = stats([
            data["records"][f"{qid}:{mode}"]["wall_seconds"]
            for qid in successful_ids
        ])

        matched_tokens = stats([
            response(data["records"][f"{qid}:{mode}"])[
                "total_tokens"
            ]
            for qid in token_ids
        ])

        metrics["matched_accuracy"] = matched_accuracy
        metrics["matched_latency"] = matched_latency
        metrics["matched_tokens"] = matched_tokens

        summary["architectures"][mode] = metrics

        lines.append(
            f"| {mode} "
            f"| {matched_accuracy['passed']}/{len(matched_ids)} "
            f"| {display(matched_accuracy['accuracy_pct'])} "
            f"| {display(matched_latency['mean'])} s "
            f"| {display(matched_tokens['mean'])} |"
        )

    if len(records) < planned:
        lines.extend([
            "",
            "**Incomplete evaluation: preliminary results only.**",
        ])

    lines.extend([
        "",
        "## Failure analysis",
        "",
    ])

    for record in records:
        if record["passed"]:
            continue

        result = response(record)
        execution = result.get("execution") or {}
        reference = references.get(record["question_id"], {})

        lines.extend([
            f"### {record['question_id']} — {record['mode']}",
            f"Question: {record['question']}",
            f"Reason: {record['comparison']['reason']}",
            f"Expected: {reference.get('rows')}",
            f"Actual: {execution.get('rows')}",
            f"SQL: {result.get('sql')}",
            "",
        ])

    lines.extend([
        "## Limitations",
        "",
        "- Synthetic dataset and small sample size.",
        "- Latency excludes interrupted attempts and retry delays.",
        "- Generation tokens exclude embedding usage.",
        "- Behavioural classifications require manual review.",
        "- Matching results does not prove universal SQL equivalence.",
    ])

    reports = ROOT / "reports"
    reports.mkdir(exist_ok=True)

    prefix = args.input.stem

    json_path = reports / f"{prefix}_summary.json"
    md_path = reports / f"{prefix}_report.md"
    csv_path = reports / f"{prefix}_experiments.csv"

    json_path.write_text(
        json.dumps(summary, indent=2, ensure_ascii=False) + "\n",
        encoding="utf-8",
    )

    report = "\n".join(lines)

    md_path.write_text(report + "\n", encoding="utf-8")

    with csv_path.open("w", newline="", encoding="utf-8") as file:
        writer = csv.writer(file)

        writer.writerow([
            "question_id",
            "mode",
            "difficulty",
            "language",
            "outcome",
            "passed",
            "execution_success",
            "wall_seconds",
            "generation_tokens",
        ])

        for r in records:
            writer.writerow([
                r["question_id"],
                r["mode"],
                r["difficulty"],
                r["language"],
                r["outcome"],
                r["passed"],
                r["execution_success"],
                r["wall_seconds"],
                response(r).get("total_tokens"),
            ])

    print(report)

    print("\nGenerated reports:")
    print(json_path)
    print(md_path)
    print(csv_path)


if __name__ == "__main__":
    main()
