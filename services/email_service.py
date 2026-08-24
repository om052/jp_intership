from __future__ import annotations

import csv
import io
import re
from typing import Iterable

EMAIL_REGEX = re.compile(r"^[A-Za-z0-9._%+-]+@[A-Za-z0-9.-]+\.[A-Za-z]{2,}$")


def normalize_email(email: str) -> str:
    return email.strip().lower()


def is_valid_email(email: str) -> bool:
    return bool(EMAIL_REGEX.match(email))


def parse_email_csv(file_bytes: bytes) -> tuple[list[str], int, int, int]:
    text_stream = io.StringIO(file_bytes.decode("utf-8-sig"))
    reader = csv.reader(text_stream)
    rows = list(reader)
    if not rows:
        return [], 0, 0, 0

    first_row = [col.strip().lower() for col in rows[0]]
    has_header = "email" in first_row
    email_index = first_row.index("email") if has_header else 0

    unique_emails: set[str] = set()
    duplicates_removed = 0
    invalid_count = 0

    start = 1 if has_header else 0
    data_rows = rows[start:]
    for row in data_rows:
        if len(row) <= email_index:
            continue
        candidate = normalize_email(row[email_index])
        if not candidate:
            continue
        if not is_valid_email(candidate):
            invalid_count += 1
            continue
        if candidate in unique_emails:
            duplicates_removed += 1
            continue
        unique_emails.add(candidate)

    total_rows = len(data_rows)
    return list(unique_emails), duplicates_removed, invalid_count, total_rows


def count_categories(categories: Iterable[str]) -> dict[str, int]:
    counts = {"business": 0, "individual": 0}
    for category in categories:
        key = category.lower()
        if key in counts:
            counts[key] += 1
    return counts
