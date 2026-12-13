#!/usr/bin/env python3
"""Validate the synthetic users CSV used in Lab 14, Task 4."""

import csv
import re
import sys
from collections import defaultdict
from pathlib import Path


EXPECTED_ROWS = 20
REQUIRED_COLUMNS = ("name", "email", "age", "country", "role")
EMAIL_RE = re.compile(r"^[A-Za-z0-9.!#$%&'*+/=?^_`{|}~-]+@[A-Za-z0-9](?:[A-Za-z0-9-]*[A-Za-z0-9])?(?:\.[A-Za-z0-9](?:[A-Za-z0-9-]*[A-Za-z0-9])?)+$")


def main() -> int:
    if len(sys.argv) != 2:
        print(f"Хэрэглээ: {Path(sys.argv[0]).name} <csv-файл>")
        return 2

    csv_path = Path(sys.argv[1])
    problems: list[str] = []
    try:
        with csv_path.open(newline="", encoding="utf-8-sig") as source:
            reader = csv.DictReader(source)
            headers = reader.fieldnames or []
            missing_columns = [column for column in REQUIRED_COLUMNS if column not in headers]
            if missing_columns:
                problems.append("Дутуу багана: " + ", ".join(missing_columns))
            rows = list(reader)
    except (OSError, csv.Error) as error:
        print(f"CSV уншиж чадсангүй: {error}")
        return 2

    print(f"Мөрийн тоо: {len(rows)} (хүлээгдэж буй: {EXPECTED_ROWS})")
    if len(rows) != EXPECTED_ROWS:
        problems.append(f"Мөрийн тоо {len(rows)} — 20 байх ёстой")

    email_rows: dict[str, list[int]] = defaultdict(list)
    for line_number, row in enumerate(rows, start=2):  # толгой мөр = 1
        for column in REQUIRED_COLUMNS:
            value = row.get(column)
            if value is None or not value.strip():
                problems.append(f"Мөр {line_number}: {column} хоосон")

        email = (row.get("email") or "").strip()
        if email:
            email_rows[email.casefold()].append(line_number)
            if not EMAIL_RE.fullmatch(email):
                problems.append(f"Мөр {line_number}: {email} — и-мэйлийн формат буруу")

        age_text = (row.get("age") or "").strip()
        if age_text:
            try:
                age = int(age_text)
                if not 0 < age < 120:
                    problems.append(f"Мөр {line_number}: age={age} — мужаас гадуур (0 < age < 120)")
            except ValueError:
                problems.append(f"Мөр {line_number}: age={age_text} — бүхэл тоо биш")

    for email, line_numbers in email_rows.items():
        if len(line_numbers) > 1:
            lines = ", ".join(str(number) for number in line_numbers)
            problems.append(f"Мөр {lines}: {email} давхардсан")

    if problems:
        print("Илэрсэн асуудал:")
        for problem in problems:
            print(f"- {problem}")
        return 1

    print("Алдаа олдсонгүй.")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
