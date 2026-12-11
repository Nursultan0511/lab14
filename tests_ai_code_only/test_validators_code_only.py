"""Control tests written from the implementation only, without its docstring."""

from validators import is_valid_email, password_strength


def test_email_without_at_is_rejected_by_current_code():
    assert is_valid_email("plain-address") is False


def test_email_with_any_at_is_accepted_by_current_code():
    assert is_valid_email("local@domain") is True


def test_email_with_multiple_at_is_accepted_by_current_code():
    assert is_valid_email("local@middle@domain") is True


def test_exact_test_com_suffix_is_rejected_by_current_code():
    assert is_valid_email("local@test.com") is False


def test_uppercase_test_com_is_accepted_by_current_code():
    assert is_valid_email("LOCAL@TEST.COM") is True


def test_short_password_is_weak_by_current_code():
    assert password_strength("abc1234") == "weak"


def test_long_letters_only_password_is_medium_by_current_code():
    assert password_strength("abcdefgh") == "medium"


def test_long_mixed_password_is_strong_by_current_code():
    assert password_strength("abcde123") == "strong"
