"""Parse tab-separated PGSQL / Excel export dumps."""

from __future__ import annotations

import csv
import io


def _find_json_column_indices(columns: list[str]) -> list[int]:
    return [i for i, col in enumerate(columns) if "json" in col.lower()]


def _normalize_row_values(
    values: list[str],
    columns: list[str],
    json_column_indices: list[int],
) -> list[str]:
    target_len = len(columns)

    if len(values) < target_len:
        return values + [""] * (target_len - len(values))

    if len(values) == target_len:
        return values

    result = values[:target_len]
    if json_column_indices:
        json_index = json_column_indices[0]
        tail_count = target_len - json_index - 1
        json_parts = values[json_index : len(values) - tail_count]
        result[json_index] = "\t".join(json_parts)
        for i in range(tail_count):
            result[target_len - tail_count + i] = values[len(values) - tail_count + i]
        return result

    result[-1] = "\t".join(values[target_len - 1 :])
    return result


def _parse_tab_physical_lines(lines: list[str]) -> tuple[list[str], list[list[str]]]:
    if not lines:
        return [], []

    columns = [col.strip() for col in lines[0].split("\t")]
    col_count = len(columns)
    json_column_indices = _find_json_column_indices(columns)
    raw_rows: list[list[str]] = []
    buffer = ""

    for line in lines[1:]:
        if not line.strip() and not buffer:
            continue

        buffer = line if not buffer else f"{buffer}\n{line}"
        parts = buffer.split("\t")
        if len(parts) < col_count:
            continue

        raw_rows.append(
            _normalize_row_values([str(value) for value in parts], columns, json_column_indices)
        )
        buffer = ""

    if buffer.strip():
        parts = buffer.split("\t")
        raw_rows.append(
            _normalize_row_values([str(value) for value in parts], columns, json_column_indices)
        )

    return columns, raw_rows


def parse_pgsql_dump(text: str) -> tuple[list[str], list[dict[str, str]]]:
    content = text.lstrip("\ufeff")
    physical_lines = content.splitlines()
    non_empty = [line for line in physical_lines if line.strip()]
    if not non_empty:
        return [], []

    delimiter = "\t" if non_empty[0].count("\t") >= non_empty[0].count(",") else ","

    if delimiter == "\t":
        columns, raw_rows = _parse_tab_physical_lines(physical_lines)
    else:
        reader = csv.reader(io.StringIO("\n".join(physical_lines)), delimiter=delimiter)
        rows_iter = iter(reader)
        columns = [col.strip() for col in next(rows_iter)]
        json_column_indices = _find_json_column_indices(columns)
        raw_rows = [
            _normalize_row_values([str(value) for value in raw_values], columns, json_column_indices)
            for raw_values in rows_iter
            if any(str(value).strip() for value in raw_values)
        ]

    rows: list[dict[str, str]] = []
    for index, values in enumerate(raw_rows, start=1):
        if not any(str(value).strip() for value in values):
            continue
        row = {"_rowIndex": str(index)}
        for i, col in enumerate(columns):
            row[col] = values[i] if i < len(values) else ""
        rows.append(row)
    return columns, rows
