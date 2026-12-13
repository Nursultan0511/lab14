"""
Дүрэм бол КОД — тиймээс дүрмийг ч тестлэнэ (Лекц 8).
Хэмжүүр бүрд дор хаяж: нэг "зөрчил олох ёстой" тест, нэг "цэвэр мөрийг
зөрчил гэж тоолохгүй" тест бич (false positive-оос сэргийлнэ).

Ажиллуулах:  pytest -v
"""
from check_staff import (
    check_accuracy, check_completeness, check_consistency, check_timeliness,
    check_uniqueness, check_validity, k_anonymity,
)


def row(**kw):
    """Толины бүх дүрмийг хангасан ЦЭВЭР мөр. Шаардлагатай талбараа kw-ээр дар."""
    base = {
        "staff_id": "S10001", "lastname": "Бат", "firstname": "Болд",
        "unit_id": "U01", "unit_name": "Компьютерийн ухааны тэнхим",
        "job_title": "Багш", "education": "Магистр",
        "email": "bold.b@example.edu", "ext_phone": "1234", "room": "304",
        "hire_date": "2015-09-01", "updated_at": "2026-03-01",
    }
    base.update(kw)
    return base


def rows_of(*dicts):
    return [(n, d) for n, d in enumerate(dicts, start=2)]


def test_u1_exact_duplicate_is_found():
    rows = rows_of(row(), row())
    assert [n for n, _ in check_uniqueness(rows)] == [3]


def test_u1_clean_rows_have_no_duplicates():
    rows = rows_of(row(), row(staff_id="S10002", firstname="Сүх", email="sukh.b@example.edu"))
    assert check_uniqueness(rows) == []


def test_u2_reused_id_for_another_name_is_found():
    found = check_uniqueness(rows_of(row(), row(lastname="Сүх", staff_id="S10001")))
    assert any(n == 3 and why.startswith("U2") for n, why in found)


def test_u2_same_person_id_is_not_a_conflict():
    found = check_uniqueness(rows_of(row(), row(job_title="Ахлах багш")))
    assert not any(why.startswith("U2") for _, why in found)


def test_completeness_finds_required_blank_and_placeholder():
    found = check_completeness(rows_of(row(email=" "), row(room="мэдээлэл байхгvй")))
    assert any(n == 2 and why.startswith("C1") for n, why in found)
    assert any(n == 3 and why.startswith("C2") for n, why in found)


def test_completeness_allows_blank_optional_fields():
    assert check_completeness(rows_of(row(ext_phone="", room=""))) == []


def test_validity_finds_bad_email_and_date():
    found = check_validity(rows_of(row(email="a@example.edu; b@example.edu"), row(hire_date="2030-09-01")))
    assert any(n == 2 and why.startswith("V2") for n, why in found)
    assert any(n == 3 and why.startswith("V5") for n, why in found)


def test_validity_accepts_format_and_as_of_boundary_values():
    clean = row(staff_id="S99999", ext_phone="0000", room="321а", hire_date="2026-09-01")
    assert check_validity(rows_of(clean)) == []


def test_validity_finds_bad_id_phone_room_and_updated_date():
    found = check_validity(rows_of(row(staff_id="S1234", ext_phone="123", room="12а", updated_at="2026/01/01")))
    codes = {why.split()[0] for _, why in found}
    assert {"V1", "V3", "V4", "V6"} <= codes


def test_consistency_finds_latin_homoglyph_and_bad_category():
    found = check_consistency(rows_of(row(lastname="Эpдэнэ"), row(education="магистр")))
    assert any(n == 2 and why.startswith("K1") for n, why in found)
    assert any(n == 3 and why.startswith("K4") for n, why in found)


def test_consistency_finds_extra_spaces_and_unknown_job_title():
    found = check_consistency(rows_of(row(firstname=" Нямдорж  "), row(job_title="Захирал")))
    assert any(n == 2 and why.startswith("K2") for n, why in found)
    assert any(n == 3 and why.startswith("K3") for n, why in found)


def test_consistency_accepts_cyrillic_hyphen_and_exact_categories():
    clean = row(lastname="Бат-Сүх", firstname="Болд", education="Магистр", job_title="Багш")
    assert check_consistency(rows_of(clean)) == []


def test_accuracy_finds_unknown_unit_and_wrong_reference_name():
    units = {"U01": "Компьютерийн ухааны тэнхим"}
    found = check_accuracy(rows_of(row(unit_id="U99"), row(unit_name="Номын сан")), units)
    assert any(n == 2 and why.startswith("A1") for n, why in found)
    assert any(n == 3 and why.startswith("A2") for n, why in found)


def test_accuracy_accepts_exact_reference_pair():
    assert check_accuracy(rows_of(row()), {"U01": "Компьютерийн ухааны тэнхим"}) == []


def test_timeliness_finds_date_before_two_year_cutoff():
    found = check_timeliness(rows_of(row(updated_at="2024-08-31")))
    assert len(found) == 1 and found[0][1].startswith("T1")


def test_timeliness_accepts_exact_two_year_boundary():
    assert check_timeliness(rows_of(row(updated_at="2024-09-01"))) == []


def test_k_anonymity_returns_only_singleton_qi_rows():
    rows = rows_of(row(), row(staff_id="S10002", firstname="Сүх", email="sukh@example.edu"),
                   row(staff_id="S10003", unit_id="U02", email="other@example.edu"))
    assert k_anonymity(rows) == [4]
