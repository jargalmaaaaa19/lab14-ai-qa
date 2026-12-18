"""
AI-аар бичүүлсэн тест (Claude Opus 5.5, 2026-12-18) — prompts/ajil2.md-г үз.
Prompt: "код спецификациас зөрвөл тестийг СПЕЦИФИКАЦИЙН дагуу бич".
Энэ файл AI-ийн гаралтаар, засахаас ӨМНӨ commit хийгдсэн.
"""
import pytest

from validators import is_valid_email, password_strength


# ---------------------------------------------------------------- is_valid_email
# Спец 1-4 бүгд биелсэн хүчинтэй хаягууд
@pytest.mark.parametrize("email", [
    "a@b.co",
    "user@example.com",
    "first.last@mail.example.mn",
    "x@sub.domain.org",
])
def test_email_valid_addresses(email):
    assert is_valid_email(email) is True


# Спец 1: '@' яг НЭГ байх
def test_email_no_at_sign():
    assert is_valid_email("userexample.com") is False


def test_email_two_at_signs():
    assert is_valid_email("a@b@example.com") is False


def test_email_double_at_adjacent():
    assert is_valid_email("a@@example.com") is False


# Спец 2: '@'-ийн дараа дор хаяж нэг '.'
def test_email_domain_without_dot():
    assert is_valid_email("user@localhost") is False


def test_email_dot_only_before_at():
    assert is_valid_email("first.last@example") is False


# Спец 3: '@'-ийн өмнөх хэсэг хоосон биш
def test_email_empty_local_part():
    assert is_valid_email("@example.com") is False


# Спец 4: test.com домэйн хүлээж авахгүй
def test_email_test_com_rejected():
    assert is_valid_email("user@test.com") is False


def test_email_test_com_uppercase_rejected():
    # Домэйн нэр том/жижиг үсэг ялгадаггүй (DNS) — TEST.COM нь test.com
    assert is_valid_email("A@TEST.COM") is False


def test_email_similar_domain_accepted():
    # mytest.com нь test.com биш
    assert is_valid_email("user@mytest.com") is True


# Хил хязгаарын тохиолдлууд
def test_email_empty_string():
    assert is_valid_email("") is False


def test_email_dot_right_after_at():
    # "a@.com" — СПЕЦИФИКАЦИ ТОДОРХОЙГҮЙ. AI анх False гэж бичсэн (домэйн нэр хоосон).
    # Шийдвэр (README, Ажил 2): спецификацийн 2-р заалтыг үгчлэн мөрдөнө —
    # '@'-ийн дараа '.' байгаа тул True. Нэмэлт дүрэм (домэйн хоосон биш) хэрэгтэй бол
    # бизнесийнхэнд тодруулах асуулт болгон тавьсан; тестийг устгаагүй.
    assert is_valid_email("a@.com") is True


# ------------------------------------------------------------- password_strength
@pytest.mark.parametrize("pw", ["", "a", "abc12", "abcd123"])
def test_password_weak_shorter_than_8(pw):
    assert password_strength(pw) == "weak"


def test_password_boundary_7_vs_8():
    assert password_strength("abc1234") == "weak"      # 7
    assert password_strength("abcd1234") == "strong"   # 8


def test_password_medium_letters_only():
    assert password_strength("abcdefgh") == "medium"


def test_password_medium_digits_only():
    assert password_strength("12345678") == "medium"


def test_password_medium_symbols_only():
    assert password_strength("!@#$%^&*") == "medium"


def test_password_strong_letter_and_digit():
    assert password_strength("password1") == "strong"


def test_password_strong_with_symbols():
    assert password_strength("p@ssw0rd!") == "strong"


def test_password_strong_cyrillic_letters():
    assert password_strength("нууцүг123") == "strong"


def test_password_long_weak_letters_is_medium_not_strong():
    assert password_strength("a" * 50) == "medium"
