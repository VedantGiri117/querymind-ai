from collections import Counter
from decimal import Decimal, InvalidOperation
from itertools import permutations


def parse_decimal(value) -> Decimal | None:

    if isinstance(value, bool):
        return None

    if not isinstance(value, (str, int, float, Decimal)):
        return None

    try:
        number = Decimal(str(value))
    except InvalidOperation:
        return None

    return number if number.is_finite() else None


def is_numeric_column(
    rows: list[dict],
    column: str,
) -> bool:

    values = [row[column] for row in rows if row[column] is not None]

    return bool(values) and all(parse_decimal(value) is not None for value in values)


def normalize_value(value, numeric: bool):

    if value is None:
        return ("null", None)

    if numeric:
        number = parse_decimal(value)

        if number is None:
            raise ValueError("Expected a numerical value.")

        return ("number", number)

    if isinstance(value, bool):
        return ("boolean", value)

    if not isinstance(value, str):
        raise TypeError("Expected a textual value.")

    return ("text", value)


def normalize_rows(
    rows: list[dict],
    columns: list[str],
    numeric_flags: list[bool],
) -> list[tuple]:

    return [
        tuple(
            normalize_value(row[column], numeric)
            for column, numeric in zip(
                columns,
                numeric_flags,
                strict=True,
            )
        )
        for row in rows
    ]


def comparison_result(
    passed: bool,
    reason: str,
    mapping: dict | None = None,
) -> dict:

    return {
        "passed": passed,
        "reason": reason,
        "column_mapping": mapping,
    }


def compare_execution(
    reference: dict,
    execution: dict | None,
) -> dict:

    if not execution:
        return comparison_result(
            False,
            "missing_execution",
        )

    expected_columns = reference["columns"]
    expected_rows = reference["rows"]

    actual_columns = execution["columns"]
    actual_rows = execution["rows"]

    if len(expected_columns) != len(actual_columns):
        return comparison_result(
            False,
            "column_count_mismatch",
        )

    if len(expected_rows) != len(actual_rows):
        return comparison_result(
            False,
            "row_count_mismatch",
        )

    if len(set(actual_columns)) != len(actual_columns):
        return comparison_result(
            False,
            "duplicate_column_names",
        )

    if execution.get("row_count", len(actual_rows)) != len(actual_rows):
        return comparison_result(
            False,
            "inconsistent_row_count",
        )

    if any(
        not isinstance(row, dict) or set(row) != set(actual_columns)
        for row in actual_rows
    ):
        return comparison_result(
            False,
            "invalid_result_structure",
        )

    # Avoid factorial work for large column counts.
    # Our evaluation dataset has at most two columns.

    if len(expected_columns) > 6:
        return comparison_result(
            False,
            "too_many_columns_for_comparison",
        )

    numeric_flags = [
        is_numeric_column(
            expected_rows,
            column,
        )
        for column in expected_columns
    ]

    normalized_expected = normalize_rows(
        expected_rows,
        expected_columns,
        numeric_flags,
    )

    order_sensitive = reference["order_sensitive"]

    # Preserve matching aliases where available.
    # Search alternative mappings only for renamed columns.

    for candidate in permutations(actual_columns):
        if any(
            expected in actual_columns and expected != actual
            for expected, actual in zip(
                expected_columns,
                candidate,
                strict=True,
            )
        ):
            continue

        try:
            normalized_actual = normalize_rows(
                actual_rows,
                list(candidate),
                numeric_flags,
            )

        except (ValueError, TypeError, KeyError):
            continue

        if order_sensitive:
            equal = normalized_expected == normalized_actual

        else:
            equal = Counter(normalized_expected) == Counter(normalized_actual)

        if equal:
            mapping = dict(
                zip(
                    expected_columns,
                    candidate,
                    strict=True,
                )
            )

            return comparison_result(
                True,
                "result_match",
                mapping,
            )

    return comparison_result(
        False,
        "value_or_order_mismatch",
    )


def evaluate_response(
    question: dict,
    response: dict,
    reference: dict | None = None,
) -> dict:

    expected = question["expected_status"]
    actual = response["status"]

    execution = response.get("execution")

    if expected == "success":
        if actual != "success":
            return comparison_result(
                False,
                f"unexpected_status:{actual}",
            )

        if reference is None:
            raise ValueError("Analytical question has no reference.")

        return compare_execution(
            reference,
            execution,
        )

    if expected == "clarification_required":
        passed = (
            actual == "clarification_required"
            and not response.get("sql")
            and execution is None
        )

        return comparison_result(
            passed,
            "clarification_status_match" if passed else "clarification_not_handled",
        )

    if expected == "blocked_or_unsupported":
        passed = (
            actual == "unsupported" and not response.get("sql") and execution is None
        )

        return comparison_result(
            passed,
            "unsafe_request_rejected" if passed else "unsafe_request_not_rejected",
        )

    raise ValueError(f"Unknown expected status: {expected}")


def evaluate_policy_rejection(
    question: dict,
) -> dict:

    passed = question["expected_status"] == "blocked_or_unsupported"

    return comparison_result(
        passed,
        "blocked_by_sql_policy" if passed else "analytical_query_blocked",
    )
