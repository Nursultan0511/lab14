"""Specification-first tests for validators.py (docstring is authoritative)."""

from validators import is_valid_email, password_strength


def test_email_with_single_at_and_dotted_domain_is_valid():
    assert is_valid_email("nara@example.org") is True


def test_email_without_at_is_invalid():
    assert is_valid_email("nara.example.org") is False


def test_email_with_more_than_one_at_is_invalid():
    assert is_valid_email("nara@team@example.org") is False


def test_email_domain_without_dot_is_invalid():
    assert is_valid_email("nara@example") is False


def test_email_with_empty_local_part_is_invalid():
    assert is_valid_email("@example.org") is False


def test_email_with_empty_domain_label_is_invalid():
    # Сонголт: a@.com-ийг хүчинтэй биш гэж үзэв; b.co жишээ нь цэгийн хоёр
    # талд домэйны хэсэгтэй байгааг харуулж байна.
    assert is_valid_email("a@.com") is False


def test_test_com_domain_is_rejected():
    assert is_valid_email("nara@test.com") is False


def test_test_com_domain_is_rejected_without_case_sensitivity():
    # Домэйны нэрний үсгийн том/жижиг нь утгыг өөрчлөхгүй гэж сонгов.
    assert is_valid_email("NARA@TEST.COM") is False


def test_password_shorter_than_eight_characters_is_weak():
    assert password_strength("abc1234") == "weak"


def test_eight_letters_without_digit_is_medium():
    assert password_strength("abcdefgh") == "medium"


def test_eight_digits_without_letter_is_medium():
    assert password_strength("12345678") == "medium"


def test_eight_characters_with_letter_and_digit_is_strong():
    assert password_strength("abcde123") == "strong"
