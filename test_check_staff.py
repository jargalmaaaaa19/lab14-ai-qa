"""
Дүрэм бол КОД — тиймээс дүрмийг ч тестлэнэ (Лекц 8).
Хэмжүүр бүрд дор хаяж: нэг "зөрчил олох ёстой" тест, нэг "цэвэр мөрийг
зөрчил гэж тоолохгүй" тест бич (false positive-оос сэргийлнэ).

Ажиллуулах:  pytest -v
"""
from check_staff import (check_accuracy, check_completeness, check_consistency,
                         check_timeliness, check_uniqueness, check_validity,
                         k_anonymity, load, run)

UNITS = {"U01": "Компьютерийн ухааны тэнхим", "U02": "Программ хангамжийн тэнхим"}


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



def codes(found):
    return [(n, why.split()[0]) for n, why in found]


# ------------------------------------------------------------------ Uniqueness (U2)
def test_u2_same_id_other_person_flags_lower_row():
    rows = rows_of(row(), row(lastname="Дорж", firstname="Сүх", email="sukh.d@example.edu"))
    assert codes(check_uniqueness(rows)) == [(3, "U2")]


def test_u2_same_id_same_person_different_field_is_not_u2():
    # Нэг хүний хоёр бичлэг (өөр өрөө) — толинд «өөр хүнд олгогдсон» л зөрчил
    rows = rows_of(row(), row(room="305"))
    assert check_uniqueness(rows) == []


# ------------------------------------------------------------------ Completeness
def test_c1_required_empty_and_placeholders_found():
    rows = rows_of(row(email=""), row(lastname="   "), row(job_title="-"),
                   row(education="мэдээлэл байхгүй"))
    assert codes(check_completeness(rows)) == [(2, "C1"), (3, "C1"), (4, "C1"), (5, "C1")]


def test_c1_misspelled_baikhgui_with_latin_v_is_placeholder():
    rows = rows_of(row(room="мэдээлэл байхгvй"))          # латин 'v'
    assert codes(check_completeness(rows)) == [(2, "C2")]


def test_c2_optional_placeholders_found_but_empty_optional_is_ok():
    rows = rows_of(row(ext_phone="0"), row(room="-"), row(room=" "), row(ext_phone="", room=""))
    assert codes(check_completeness(rows)) == [(2, "C2"), (3, "C2"), (4, "C2")]


def test_completeness_clean_row_not_counted():
    assert check_completeness(rows_of(row(), row(ext_phone="0123", room="100"))) == []


# ------------------------------------------------------------------ Validity
def test_validity_email_errors_found():
    rows = rows_of(row(email="a.b@example"), row(email="a@@example.edu"),
                   row(email="ab.example.edu"), row(email="a@example.edu."),
                   row(email="a@example.edu; b@example.edu"), row(email="a@example.edu, b@example.edu"))
    assert codes(check_validity(rows)) == [(2, "V2"), (3, "V2"), (4, "V2"), (5, "V2"), (6, "V3"), (7, "V3")]


def test_validity_formats_found():
    rows = rows_of(row(staff_id="S1234"), row(ext_phone="12345"), row(room="30"),
                   row(room="304A"), row(hire_date="2019/03/15"), row(updated_at="2026-13-01"))
    assert codes(check_validity(rows)) == [(2, "V1"), (3, "V4"), (4, "V5"), (5, "V5"), (6, "V6"), (7, "V6")]


def test_v7_hire_date_boundary_as_of():
    rows = rows_of(row(hire_date="2026-09-01"), row(hire_date="2026-09-02"))
    assert codes(check_validity(rows)) == [(3, "V7")]   # as-of өдөр өөрөө хүчинтэй


def test_validity_clean_rows_and_placeholders_not_double_counted():
    rows = rows_of(row(), row(room="321а", ext_phone="0001"),
                   row(email=""), row(ext_phone="0"), row(room="мэдээлэл байхгүй"))
    assert check_validity(rows) == []   # хоосон/орлуулагч нь Completeness-д л


# ------------------------------------------------------------------ Consistency
def test_s1_latin_homoglyph_in_name_found():
    rows = rows_of(row(firstname="Эpдэнэ"), row(lastname="Tэмүүлэн"), row(firstname="Жaргал"))
    assert codes(check_consistency(rows)) == [(2, "S1"), (3, "S1"), (4, "S1")]


def test_s2_extra_spaces_in_name_found():
    rows = rows_of(row(lastname=" Сүх"), row(firstname="Бат "), row(lastname="Бат  Болд"))
    assert codes(check_consistency(rows)) == [(2, "S2"), (3, "S2"), (4, "S2")]


def test_s3_s4_controlled_lists():
    rows = rows_of(row(education="MSc"), row(education="магистр"), row(education="Магистр "),
                   row(job_title="Лектор"))
    assert codes(check_consistency(rows)) == [(2, "S3"), (3, "S3"), (4, "S3"), (5, "S4")]


def test_consistency_clean_rows_not_counted():
    rows = rows_of(row(), row(lastname="Бат-Эрдэнэ", firstname="Өлзий", education="Доктор",
                              job_title="Ахлах мэргэжилтэн"), row(firstname="Үүрцайх"))
    assert check_consistency(rows) == []


# ------------------------------------------------------------------ Accuracy
def test_accuracy_unknown_unit_and_name_mismatch_found():
    rows = rows_of(row(unit_id="U99"), row(unit_name="Программ хангамжийн тэнхим"),
                   row(unit_name="Компьютерийн ухааны тэнхим "))
    assert codes(check_accuracy(rows, UNITS)) == [(2, "A1"), (3, "A2"), (4, "A2")]


def test_accuracy_matching_reference_not_counted():
    rows = rows_of(row(), row(unit_id="U02", unit_name="Программ хангамжийн тэнхим"))
    assert check_accuracy(rows, UNITS) == []


# ------------------------------------------------------------------ Timeliness
def test_t1_stale_found_boundary_minus_one_day():
    rows = rows_of(row(updated_at="2024-08-31"), row(updated_at="2019-11-06"))
    assert codes(check_timeliness(rows)) == [(2, "T1"), (3, "T1")]


def test_t1_boundary_2024_09_01_is_not_stale():
    rows = rows_of(row(updated_at="2024-09-01"), row(updated_at="2026-09-01"), row())
    assert check_timeliness(rows) == []


def test_t1_invalid_date_not_double_counted_as_stale():
    assert check_timeliness(rows_of(row(updated_at="2019/01/01"))) == []   # V6 л


# ------------------------------------------------------------------ k-anonymity
def test_k_anonymity_unique_combo_rows():
    rows = rows_of(row(), row(staff_id="S10002"), row(staff_id="S10003", education="Доктор"))
    assert k_anonymity(rows) == [4]


def test_k_anonymity_all_shared_combos_empty():
    assert k_anonymity(rows_of(row(), row(staff_id="S10002"))) == []


# ------------------------------------------------------------------ Бодит файл (регресс)
def test_real_staff_summary_matches_readme(capsys):
    summary = run("staff.csv", "units.csv")
    assert summary == {"Uniqueness": 10, "Completeness": 18, "Validity": 14,
                       "Consistency": 19, "Accuracy": 5, "Timeliness": 8}
    assert len(k_anonymity(load("staff.csv"))) == 61
