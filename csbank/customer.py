"""Customer detail validation for account opening. Owner: Task 2.

Required: first name, last name, sex, address, phone, passport photo, NIN, account type.
Optional: email.
"""
import re
from pathlib import Path

from csbank.errors import InvalidAccountDataError

SEXES = ("Male", "Female")
ACCOUNT_TYPES = ("Savings", "Current", "Fixed Deposit")
PASSPORT_EXTENSIONS = (".jpg", ".jpeg", ".png")
MAX_PASSPORT_BYTES = 5 * 1024 * 1024  # 5 MB

_NAME_RE = re.compile(r"^[A-Za-z][A-Za-z .'\-]{1,29}$")
_NIN_RE = re.compile(r"^[A-Z0-9]{9}$")
_PHONE_RE = re.compile(r"^\+?\d{7,15}$")
_EMAIL_RE = re.compile(r"^[^@\s]+@[^@\s]+\.[A-Za-z]{2,}$")
_ACCOUNT_TYPE_ALIASES = {
    "savings": "Savings", "saving": "Savings",
    "current": "Current",
    "fixeddeposit": "Fixed Deposit", "fixdeposit": "Fixed Deposit", "fixed": "Fixed Deposit",
}


def _text(value, label):
    if not isinstance(value, str) or not value.strip():
        raise InvalidAccountDataError(f"{label} is required.")
    return " ".join(value.split())


def validate_person_name(value, label="Name"):
    """2-30 characters: letters, spaces, hyphens, apostrophes, dots."""
    cleaned = _text(value, label)
    if not _NAME_RE.match(cleaned):
        raise InvalidAccountDataError(
            f"{label} must be 2-30 characters: letters, spaces, hyphens, apostrophes or dots.")
    return cleaned


def validate_sex(value):
    key = _text(value, "Sex").lower()
    if key in ("m", "male"):
        return "Male"
    if key in ("f", "female"):
        return "Female"
    raise InvalidAccountDataError("Sex must be Male or Female.")


def validate_address(value):
    cleaned = _text(value, "Address")
    if not 5 <= len(cleaned) <= 120:
        raise InvalidAccountDataError("Address must be 5-120 characters.")
    return cleaned


def validate_phone(value):
    cleaned = _text(value, "Phone number")
    cleaned = re.sub(r"[\s\-()]", "", cleaned)
    if not _PHONE_RE.match(cleaned):
        raise InvalidAccountDataError("Phone number must have 7-15 digits (a leading + is allowed).")
    return cleaned


def validate_email(value):
    """Email is optional: blank returns ''."""
    if value is None or not str(value).strip():
        return ""
    cleaned = str(value).strip().lower()
    if len(cleaned) > 254 or not _EMAIL_RE.match(cleaned):
        raise InvalidAccountDataError("Email address is not valid (example: name@example.com).")
    return cleaned


def validate_nin(value):
    """National Identification Number: exactly 9 letters/digits. Returned in upper case."""
    cleaned = _text(value, "NIN").replace(" ", "")
    cleaned = cleaned.upper()
    if not _NIN_RE.match(cleaned):
        raise InvalidAccountDataError("NIN must be exactly 9 letters or digits (no symbols).")
    return cleaned


def validate_account_type(value):
    key = _text(value, "Account type").lower().replace(" ", "")
    if key not in _ACCOUNT_TYPE_ALIASES:
        raise InvalidAccountDataError("Account type must be Savings, Current or Fixed Deposit.")
    return _ACCOUNT_TYPE_ALIASES[key]


def validate_passport_image(path):
    """Check that `path` is a real, non-empty JPG/PNG file under 5 MB. Returns a Path."""
    if path is None or not str(path).strip():
        raise InvalidAccountDataError("Passport photo is required.")
    file = Path(str(path).strip().strip('"').strip("'"))
    try:
        if not file.is_file():
            raise InvalidAccountDataError(f"Passport photo file was not found: {file}")
        if file.suffix.lower() not in PASSPORT_EXTENSIONS:
            raise InvalidAccountDataError("Passport photo must be a JPG, JPEG or PNG image.")
        size = file.stat().st_size
        if size == 0 or size > MAX_PASSPORT_BYTES:
            raise InvalidAccountDataError("Passport photo must be larger than 0 and at most 5 MB.")
        with open(file, "rb") as handle:
            head = handle.read(8)
    except OSError as exc:
        raise InvalidAccountDataError(f"Passport photo could not be read: {exc}") from exc
    if not (head[:3] == b"\xff\xd8\xff" or head == b"\x89PNG\r\n\x1a\n"):
        raise InvalidAccountDataError("Passport photo is not a valid JPG or PNG image.")
    return file


def mask_nin(nin):
    """Show only the last 4 characters, e.g. '*****6789'."""
    return "*" * (len(nin) - 4) + nin[-4:]
