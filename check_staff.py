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
from collections import Counter, defaultdict
from datetime import date

AS_OF = date(2026, 9, 1)
STALE_BEFORE = date(2024, 9, 1)
REQUIRED = {
    "staff_id", "lastname", "firstname", "unit_id", "unit_name", "job_title",
    "education", "email", "hire_date", "updated_at",
}
PLACEHOLDERS = {"", "-", "0", "мэдээлэл байхгүй"}
JOB_TITLES = {
    "Профессор", "Дэд профессор", "Ахлах багш", "Багш", "Туслах багш",
    "Мэргэжилтэн", "Ахлах мэргэжилтэн", "Нягтлан бодогч", "Номын санч",
    "Инженер", "Менежер",
}
EDUCATION = {"Бакалавр", "Магистр", "Доктор"}
CYRILLIC_RANGE = range(0x0400, 0x0530)
STAFF_ID = re.compile(r"^S[0-9]{5}$")
EMAIL = re.compile(r"^[^@\s,;]+@[A-Za-z0-9-]+(?:\.[A-Za-z0-9-]+)+$")
PHONE = re.compile(r"^[0-9]{4}$")
ROOM = re.compile(r"^[0-9]{3}[а-яё]?$")
ISO_DATE = re.compile(r"^[0-9]{4}-[0-9]{2}-[0-9]{2}$")


def load(path):
    """CSV-г [(мөрийн_дугаар, dict), ...] болгоно. Толгой = 1-р мөр."""
    with open(path, encoding="utf-8", newline="") as f:
        return [(n, r) for n, r in enumerate(csv.DictReader(f), start=2)]


# ------------------------------------------------------------------ Uniqueness
def check_uniqueness(rows):
    """U1 бүх талбарын давхардал, U2 өөр нэрэнд оноосон staff_id."""
    found = []
    seen = set()
    id_names = {}
    for n, r in rows:
        key = tuple(r.get(k, "") for k in r)
        if key in seen:
            found.append((n, "U1 яг ижил мөрийн хуулбар"))
        seen.add(key)
        staff_id = r.get("staff_id", "")
        name = (r.get("lastname", ""), r.get("firstname", ""))
        if staff_id and staff_id.strip() not in {"-", "0", "мэдээлэл байхгүй"}:
            if staff_id in id_names and id_names[staff_id] != name:
                found.append((n, "U2 staff_id өөр овог/нэрэнд давхар олгогдсон"))
            else:
                id_names.setdefault(staff_id, name)
    return found


# ------------------------------------------------------------------ Completeness
def check_completeness(rows):
    found = []
    for n, r in rows:
        for field, raw in r.items():
            value = raw or ""
            folded = " ".join(value.casefold().split())
            # Толинд дурдсан буруу бичлэгийн жишээ: латин v нь кирилл ү-тэй төстэй.
            placeholder = bool(value.strip()) and folded.replace("v", "ү") in PLACEHOLDERS
            if field in REQUIRED and not value.strip():
                found.append((n, f"C1 {field} заавал боловч хоосон"))
            elif placeholder:
                found.append((n, f"C2 {field} орлуулагч утга"))
    return found


# ------------------------------------------------------------------ Validity
def check_validity(rows):
    found = []
    for n, r in rows:
        def present(field):
            value = (r.get(field) or "").strip()
            folded = " ".join(value.casefold().split()).replace("v", "ү")
            return value and folded not in PLACEHOLDERS

        if present("staff_id") and not STAFF_ID.fullmatch(r["staff_id"].strip()):
            found.append((n, "V1 staff_id нь S + 5 орон биш"))
        if present("email") and not EMAIL.fullmatch(r["email"].strip()):
            found.append((n, "V2 email нэг локал@домэйн.tld хэлбэртэй биш"))
        if present("ext_phone") and not PHONE.fullmatch(r["ext_phone"].strip()):
            found.append((n, "V3 ext_phone яг 4 орон биш"))
        if present("room") and not ROOM.fullmatch(r["room"].strip()):
            found.append((n, "V4 room 3 орон + сонголтот кирилл жижиг үсэг биш"))
        for field, code in (("hire_date", "V5"), ("updated_at", "V6")):
            if not present(field):
                continue
            value = r[field].strip()
            try:
                if not ISO_DATE.fullmatch(value):
                    raise ValueError
                parsed = date.fromisoformat(value)
            except ValueError:
                found.append((n, f"{code} {field} YYYY-MM-DD хүчинтэй огноо биш"))
                continue
            if field == "hire_date" and parsed > AS_OF:
                found.append((n, "V5 hire_date as-of 2026-09-01-ээс хойш"))
    return found


# ------------------------------------------------------------------ Consistency
def check_consistency(rows):
    found = []
    for n, r in rows:
        for field in ("lastname", "firstname"):
            value = r.get(field, "") or ""
            if value.strip() and any(
                (ch.isalpha() and ord(ch) not in CYRILLIC_RANGE)
                or (not ch.isalpha() and not ch.isspace() and ch != "-")
                for ch in value
            ):
                found.append((n, f"K1 {field} зөвхөн кирилл үсэг/зураастай биш"))
            if value and (value != value.strip() or re.search(r"\s{2,}", value)):
                found.append((n, f"K2 {field} эхлэл/төгсгөл/дотор илүү зайтай"))
        title = r.get("job_title", "") or ""
        if title.strip() and title not in JOB_TITLES:
            found.append((n, "K3 job_title зөвшөөрсөн жагсаалтад яг байхгүй"))
        education = r.get("education", "") or ""
        if education.strip() and education not in EDUCATION:
            found.append((n, "K4 education зөвшөөрсөн бичлэгт яг байхгүй"))
    return found


# ------------------------------------------------------------------ Accuracy
def check_accuracy(rows, units):
    found = []
    for n, r in rows:
        unit_id = r.get("unit_id", "") or ""
        unit_name = r.get("unit_name", "") or ""
        # Дутуу утгыг Completeness л тоолно.
        if not unit_id.strip() or not unit_name.strip():
            continue
        if unit_id not in units:
            found.append((n, "A1 unit_id units.csv лавлахад байхгүй"))
        elif unit_name != units[unit_id]:
            found.append((n, "A2 unit_name unit_id-ийн лавлах нэртэй яг таарахгүй"))
    return found


# ------------------------------------------------------------------ Timeliness
def check_timeliness(rows):
    found = []
    for n, r in rows:
        value = (r.get("updated_at") or "").strip()
        folded = " ".join(value.casefold().split()).replace("v", "ү")
        if not value or folded in PLACEHOLDERS or not ISO_DATE.fullmatch(value):
            continue  # хоосон ба формат бурууг Completeness/Validity л тоолно
        try:
            updated = date.fromisoformat(value)
        except ValueError:
            continue
        if updated < STALE_BEFORE:
            found.append((n, "T1 updated_at 2024-09-01-ээс өмнө (2 жилээс хуучин)"))
    return found


# ------------------------------------------------------------------ De-identification
def k_anonymity(rows, qi=("unit_id", "job_title", "education")):
    """Хагас таниулагч (qi) хослол нь ГАНЦХАН мөрт таарч буй (k=1) мөрийн дугаарууд."""
    counts = Counter(tuple(r.get(field, "") for field in qi) for _, r in rows)
    return [n for n, r in rows if counts[tuple(r.get(field, "") for field in qi)] == 1]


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
