#!/usr/bin/env python3
"""
Ажил 4: synthetic хэрэглэгчийн өгөгдлийн чанарын скрипт.

Хэрэглээ:  python3 check_data.py users.csv
Шалгалт:   мөрийн тоо, хоосон талбар, и-мэйлийн формат, и-мэйлийн давхардал,
           насны муж (0 < age < 120, бүхэл тоо).
Мөрийн дугаар: файлын мөр, толгой = 1, эхний өгөгдөл = 2 (Ажил 5-тай адил).
Асуудал олдвол exit code 1, цэвэр бол 0.
"""
import csv
import re
import sys
from collections import defaultdict

EXPECTED_COLUMNS = ["name", "email", "age", "country", "role"]
EXPECTED_ROWS = 20
# локал@домэйн.tld — локал, домэйнд зай/@ байхгүй, домэйнд дор хаяж нэг цэг
EMAIL_RE = re.compile(r"^[^@\s]+@[^@\s.]+(\.[^@\s.]+)+$")


def check(path):
    problems = []
    with open(path, encoding="utf-8", newline="") as f:
        reader = csv.DictReader(f)
        header = reader.fieldnames or []
        if header != EXPECTED_COLUMNS:
            problems.append(f"Мөр 1: толгой {header} — хүлээгдэж буй {EXPECTED_COLUMNS}")
        rows = list(enumerate(reader, start=2))

    # 1. Мөрийн тоо
    print(f"Мөрийн тоо: {len(rows)} (хүлээгдэж буй {EXPECTED_ROWS})")
    if len(rows) != EXPECTED_ROWS:
        problems.append(f"Мөрийн тоо {len(rows)} ≠ {EXPECTED_ROWS}")

    emails = defaultdict(list)
    for n, r in rows:
        # 2. Хоосон талбар (зөвхөн зайтайг ч хоосон гэж тооцно)
        for col in EXPECTED_COLUMNS:
            v = r.get(col)
            if v is None or v.strip() == "":
                problems.append(f"Мөр {n}: {col} хоосон")

        # 3. И-мэйлийн формат
        email = (r.get("email") or "").strip()
        if email:
            if not EMAIL_RE.match(email):
                problems.append(f"Мөр {n}: email={email!r} — формат буруу")
            emails[email.lower()].append(n)

        # 4. Насны муж
        age = (r.get("age") or "").strip()
        if age:
            try:
                a = int(age)
            except ValueError:
                problems.append(f"Мөр {n}: age={age!r} — бүхэл тоо биш")
            else:
                if not 0 < a < 120:
                    problems.append(f"Мөр {n}: age={a} — мужаас гадуур (0<age<120)")

    # 5. И-мэйлийн давхардал (том/жижиг үсэг ялгахгүй)
    for email, ns in emails.items():
        if len(ns) > 1:
            problems.append(f"Мөр {', '.join(map(str, ns))}: {email} давхардсан")

    for p in problems:
        print(p)
    print(f"\nНийт асуудал: {len(problems)}" if problems else "\nАсуудал олдсонгүй — цэвэр.")
    return problems


if __name__ == "__main__":
    if len(sys.argv) != 2:
        sys.exit("Хэрэглээ: python3 check_data.py users.csv")
    sys.exit(1 if check(sys.argv[1]) else 0)
