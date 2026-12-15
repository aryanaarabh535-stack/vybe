import re

_DIGITS = re.compile(r"\D")


def digits_only(text: str) -> str:
    return _DIGITS.sub("", text or "")


def is_valid_indian_number(text: str) -> bool:
    digits = digits_only(text)
    return len(digits) == 10 and digits[0] in "6789"


def normalize_indian_number(text: str) -> str:
    digits = digits_only(text)
    if len(digits) == 10:
        return "+91" + digits
    if digits.startswith("91") and len(digits) == 12:
        return "+" + digits
    return "+91" + digits[-10:]
