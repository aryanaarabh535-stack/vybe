from bot.utils.validators import (
    digits_only,
    is_valid_indian_number,
    normalize_indian_number,
)


def test_digits_only_strips_separators():
    assert digits_only("+91 98765-43210") == "919876543210"
    assert digits_only("abc9876543210xyz") == "9876543210"
    assert digits_only("") == ""
    assert digits_only(None) == ""


def test_valid_numbers():
    assert is_valid_indian_number("9876543210")
    assert is_valid_indian_number("6123456789")
    assert is_valid_indian_number("7123456789")
    assert is_valid_indian_number("8123456789")
    assert is_valid_indian_number("+91 98765 43210")
    assert is_valid_indian_number("91-9876543210")


def test_invalid_numbers():
    assert not is_valid_indian_number("1234567890")
    assert not is_valid_indian_number("98765")
    assert not is_valid_indian_number("")
    assert not is_valid_indian_number("0000000000")
    assert not is_valid_indian_number("5876543210")
    assert not is_valid_indian_number("98765432101")


def test_normalize():
    assert normalize_indian_number("9876543210") == "+919876543210"
    assert normalize_indian_number("+91 98765 43210") == "+919876543210"
    assert normalize_indian_number("919876543210") == "+919876543210"
    assert normalize_indian_number("98765-43210") == "+919876543210"
