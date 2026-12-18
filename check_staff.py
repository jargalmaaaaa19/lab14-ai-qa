#!/usr/bin/env python3
"""
Лаб 14, Ажил 5: өгөгдлийн чанарын дүрэмд суурилсан шалгалт.

Ажиллуулах:  python3 check_staff.py staff.csv units.csv
Спецификаци: DATA_DICTIONARY.md

Функц бүр [(мөрийн_дугаар, шалтгаан), ...] жагсаалт буцаана.
Шалтгаан нь богино дүрмийн код байна (жишээ: "U1" эсвэл "U1 яг ижил мөр").
Нэг мөр нэг хэмжүүрт хэд хэдэн шалтгаантай байж болно. ДҮГНЭЛТ хэсэгт мөрийг
нэг л удаа тоолно.

Зөвхөн Python стандарт сан хэрэглэхэд хангалттай (csv, re, datetime, collections).
"""
import csv
import re
import sys
from collections import Counter
from datetime import date

AS_OF = date(2026, 9, 1)


def load(path):
    """CSV-г [(мөрийн_дугаар, dict), ...] болгоно. Толгой = 1-р мөр."""
    with open(path, encoding="utf-8", newline="") as f:
        return [(n, r) for n, r in enumerate(csv.DictReader(f), start=2)]


# ------------------------------------------------------------------ Тогтмолууд (DATA_DICTIONARY.md)
REQUIRED = ["staff_id", "lastname", "firstname", "unit_id", "unit_name", "job_title",
            "education", "email", "hire_date", "updated_at"]
OPTIONAL = ["ext_phone", "room"]
JOB_TITLES = {"Профессор", "Дэд профессор", "Ахлах багш", "Багш", "Туслах багш", "Мэргэжилтэн",
              "Ахлах мэргэжилтэн", "Нягтлан бодогч", "Номын санч", "Инженер", "Менежер"}
EDUCATION = {"Бакалавр", "Магистр", "Доктор"}
STALE_BEFORE = date(2024, 9, 1)          # as-of - 2 жил; яг 2024-09-01 нь хуучираагүй

# Гарнаас буруу үсгээр бичигдсэн "байхгүй" (латин v/y/o/a/e ...) -> кирилл болгож харьцуулна
_HOMOGLYPH = str.maketrans({"v": "ү", "y": "у", "o": "о", "a": "а", "e": "е", "x": "х",
                            "c": "с", "p": "р", "k": "к", "m": "м", "h": "н", "b": "в", "t": "т"})
PLACEHOLDERS = {"", "-", "0", "мэдээлэл байхгүй"}

STAFF_ID_RE = re.compile(r"^S\d{5}$")
NAME_RE = re.compile(r"^[А-Яа-яЁёӨөҮү]+(-[А-Яа-яЁёӨөҮү]+)*$")   # зөвхөн кирилл, зураас
EMAIL_RE = re.compile(r"^[^@\s]+@[^@\s.]+(\.[^@\s.]+)+$")       # локал@домэйн.tld
MULTI_EMAIL_RE = re.compile(r"[;,\s]")                           # нэг нүдэнд олон хаяг
PHONE_RE = re.compile(r"^\d{4}$")
ROOM_RE = re.compile(r"^\d{3}[а-яёөү]?$")
DATE_RE = re.compile(r"^\d{4}-\d{2}-\d{2}$")


def is_placeholder(value):
    """Толины «Дутуу утгын тухай тохиролцоо»: хоосон, зөвхөн зай, '-', '0', 'мэдээлэл байхгүй'."""
    if value is None:
        return True
    v = value.strip().lower().translate(_HOMOGLYPH)
    v = re.sub(r"\s+", " ", v)
    return v in PLACEHOLDERS


def parse_date(value):
    """YYYY-MM-DD хэлбэртэй БӨГӨӨД бодит огноо бол date, эс бөгөөс None."""
    if not DATE_RE.match(value):
        return None
    try:
        return date.fromisoformat(value)
    except ValueError:
        return None


# ------------------------------------------------------------------ Uniqueness
def check_uniqueness(rows):
    """U1 — бүх талбараараа өмнөх мөртэй ижил (доод хуулбар).
    U2 — нэг staff_id өөр овог/нэртэй хүнд олгогдсон (доод мөр)."""
    found = []
    seen = set()
    owner = {}                                  # staff_id -> (мөр, овог, нэр) анх гарсан
    for n, r in rows:
        key = tuple(r.values())
        if key in seen:
            found.append((n, "U1 яг ижил мөр"))
        seen.add(key)
        sid = r["staff_id"]
        person = (r["lastname"].strip(), r["firstname"].strip())
        if sid in owner and owner[sid][1] != person:
            found.append((n, f"U2 {sid} мөр {owner[sid][0]}-д өөр хүнд олгогдсон"))
        owner.setdefault(sid, (n, person))
    return found


# ------------------------------------------------------------------ Completeness
def check_completeness(rows):
    """C1 — заавал талбар хоосон/орлуулагч. C2 — заавал бус талбарт орлуулагч утга
    (хоосон нүд заавал бус талбарт зөвшөөрөгдөнө, харин '-', '0', 'мэдээлэл байхгүй', зай нь утгагүй утга)."""
    found = []
    for n, r in rows:
        for col in REQUIRED:
            if is_placeholder(r[col]):
                found.append((n, f"C1 {col} хоосон/орлуулагч {r[col]!r}"))
        for col in OPTIONAL:
            if r[col] != "" and is_placeholder(r[col]):
                found.append((n, f"C2 {col} орлуулагч утга {r[col]!r}"))
    return found


# ------------------------------------------------------------------ Validity
def check_validity(rows):
    """Формат/муж. Зөвхөн утга БАЙГАА (орлуулагч биш) үед шалгана."""
    found = []
    for n, r in rows:
        def has(col):
            return not is_placeholder(r[col])

        if has("staff_id") and not STAFF_ID_RE.match(r["staff_id"]):
            found.append((n, f"V1 staff_id формат {r['staff_id']!r}"))
        if has("email"):
            e = r["email"].strip()
            if MULTI_EMAIL_RE.search(e):
                found.append((n, f"V3 нэг нүдэнд олон email {r['email']!r}"))
            elif not EMAIL_RE.match(e):
                found.append((n, f"V2 email формат {r['email']!r}"))
        if has("ext_phone") and not PHONE_RE.match(r["ext_phone"]):
            found.append((n, f"V4 ext_phone 4 орон биш {r['ext_phone']!r}"))
        if has("room") and not ROOM_RE.match(r["room"]):
            found.append((n, f"V5 room формат {r['room']!r}"))
        for col in ("hire_date", "updated_at"):
            if has(col) and parse_date(r[col]) is None:
                found.append((n, f"V6 {col} YYYY-MM-DD/бодит огноо биш {r[col]!r}"))
        if has("hire_date"):
            d = parse_date(r["hire_date"])
            if d is not None and d > AS_OF:
                found.append((n, f"V7 hire_date as-of ({AS_OF})-оос хойш {r['hire_date']}"))
    return found


# ------------------------------------------------------------------ Consistency
def check_consistency(rows):
    """S1 — овог/нэрэнд кирилл бус үсэг (латин 'p','a','T' г.м.).
    S2 — овог/нэрийн эхэнд/төгсгөлд/дотор илүү зай.
    S3 — education хяналттай жагсаалтаас гадуур (яг бичлэгээр).
    S4 — job_title хяналттай жагсаалтаас гадуур."""
    found = []
    for n, r in rows:
        for col in ("lastname", "firstname"):
            v = r[col]
            if is_placeholder(v):
                continue
            if v != v.strip() or "  " in v or " " in v.strip():
                found.append((n, f"S2 {col} илүү зай {v!r}"))
            letters = v.strip().replace("-", "")
            bad = [c for c in letters if not NAME_RE.match(c) and not c.isspace()]
            if bad:
                found.append((n, f"S1 {col} кирилл бус тэмдэгт {bad} in {v!r}"))
        if not is_placeholder(r["education"]) and r["education"] not in EDUCATION:
            found.append((n, f"S3 education жагсаалтаас гадуур {r['education']!r}"))
        if not is_placeholder(r["job_title"]) and r["job_title"] not in JOB_TITLES:
            found.append((n, f"S4 job_title жагсаалтаас гадуур {r['job_title']!r}"))
    return found


# ------------------------------------------------------------------ Accuracy
def check_accuracy(rows, units):
    """A1 — unit_id units.csv-д байхгүй. A2 — unit_name лавлахын нэртэй яг таарахгүй."""
    found = []
    for n, r in rows:
        uid = r["unit_id"]
        if is_placeholder(uid):
            continue
        if uid not in units:
            found.append((n, f"A1 unit_id {uid!r} units.csv-д байхгүй"))
        elif not is_placeholder(r["unit_name"]) and r["unit_name"] != units[uid]:
            found.append((n, f"A2 {uid}={units[uid]!r} ≠ unit_name {r['unit_name']!r}"))
    return found


# ------------------------------------------------------------------ Timeliness
def check_timeliness(rows):
    """T1 — updated_at < 2024-09-01 (2 жилээс илүү шинэчлэгдээгүй). Огноо хүчинтэй үед л."""
    found = []
    for n, r in rows:
        d = parse_date(r["updated_at"]) if not is_placeholder(r["updated_at"]) else None
        if d is not None and d < STALE_BEFORE:
            found.append((n, f"T1 updated_at {r['updated_at']} хуучирсан (< {STALE_BEFORE})"))
    return found


# ------------------------------------------------------------------ De-identification
def k_anonymity(rows, qi=("unit_id", "job_title", "education")):
    """Хагас таниулагч (qi) хослол нь ГАНЦХАН мөрт таарч буй (k=1) мөрийн дугаарууд."""
    combos = Counter(tuple(r[c] for c in qi) for _, r in rows)
    return [n for n, r in rows if combos[tuple(r[c] for c in qi)] == 1]


# ======================================================== өөрчлөх шаардлагагүй
DIMENSIONS = [
    ("Uniqueness", check_uniqueness), ("Completeness", check_completeness),
    ("Validity", check_validity), ("Consistency", check_consistency),
    ("Accuracy", check_accuracy), ("Timeliness", check_timeliness),
]


def run(staff_path, units_path):
    rows = load(staff_path)
    units = {r["unit_id"]: r["unit_name"] for _, r in load(units_path)}
    total, summary = len(rows), {}
    for dim, fn in DIMENSIONS:
        found = fn(rows, units) if dim == "Accuracy" else fn(rows)
        print(f"\n== {dim} ==")
        for n, why in found:
            print(f"  Мөр {n}: {why}")
        summary[dim] = len({n for n, _ in found})
    print(f"\nДҮГНЭЛТ (нийт {total} мөр)")
    print(f"{'Хэмжүүр':<14}{'Зөрчилтэй мөр':>15}{'Оноо':>9}")
    for dim, _ in DIMENSIONS:
        b = summary[dim]
        print(f"{dim:<14}{b:>15}{100 * (total - b) / total:>8.1f}%")
    print(f"\nk-anonymity (unit_id, job_title, education): ганц таарах (k=1) мөр — {len(k_anonymity(rows))}")
    return summary


if __name__ == "__main__":
    if len(sys.argv) != 3:
        sys.exit("Хэрэглээ: python3 check_staff.py staff.csv units.csv")
    run(sys.argv[1], sys.argv[2])
