from bot.utils.validators import (
    is_valid_indian_number,
    normalize_indian_number,
)


def test_valid_numbers():
    assert is_valid_indian_number("9876543210")
    assert is_valid_indian_number("6123456789")
    assert is_valid_indian_number("+91 98765 43210")


def test_invalid_numbers():
    assert not is_valid_indian_number("1234567890")
    assert not is_valid_indian_number("98765")
    assert not is_valid_indian_number("")


def test_normalize():
    assert normalize_indian_number("9876543210") == "+919876543210"
    assert normalize_indian_number("+91 98765 43210") == "+919876543210"
    assert normalize_indian_number("919876543210") == "+919876543210"
