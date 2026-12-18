"""
Туршилт (Ажил 2): AI-д ЗӨВХӨН кодыг (docstring/спецификацигүй) өгч бичүүлсэн тест.
AI: Claude Opus 5.5, 2026-12-18 — prompts/ajil2.md, "Prompt B".
pyproject.toml-ийн testpaths-д ороогүй тул `pytest` энгийн ажиллуулахад орохгүй;
тусад нь: pytest tests_ai_code_only/ -v
"""
import pytest

from validators import is_valid_email, password_strength


@pytest.mark.parametrize("email", ["a@b.co", "user@example.com", "a@b", "@x", "a@@b"])
def test_email_with_at_sign_is_valid(email):
    # Код: '@' агуулж, '@test.com'-оор төгсөөгүй бол True
    assert is_valid_email(email) is True


def test_email_without_at_sign_is_invalid():
    assert is_valid_email("userexample.com") is False


def test_email_empty_string_is_invalid():
    assert is_valid_email("") is False


def test_email_ending_with_test_com_is_invalid():
    assert is_valid_email("user@test.com") is False


def test_email_test_com_uppercase_is_valid():
    # endswith нь том/жижиг үсэг ялгадаг
    assert is_valid_email("user@TEST.COM") is True


def test_email_subdomain_of_test_com_is_valid():
    assert is_valid_email("user@mail.test.com") is True


@pytest.mark.parametrize("pw,expected", [
    ("", "weak"), ("abc1234", "weak"),
    ("abcdefgh", "medium"), ("12345678", "medium"),
    ("abcd1234", "strong"), ("нууцүг123", "strong"),
])
def test_password_strength(pw, expected):
    assert password_strength(pw) == expected
