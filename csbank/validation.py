"""Input validation and money formatting. Owner: Task 1 (Project Lead)."""
import re
from decimal import Decimal, InvalidOperation

from csbank.errors import InvalidAccountDataError, InvalidAmountError

CENTS = Decimal("0.01")
MAX_AMOUNT = Decimal("1000000000")
CURRENCY = "Le"
_NAME_RE = re.compile(r"^[A-Za-z][A-Za-z .'\-]{1,59}$")


def validate_amount(value, allow_zero=False):
    """Return `value` as a Decimal rounded to 2 places, or raise InvalidAmountError."""
    if value is None or isinstance(value, bool):
        raise InvalidAmountError("Amount must be a valid number.")
    text = str(value).strip().replace(",", "")
    try:
        amount = Decimal(text)
    except InvalidOperation:
        raise InvalidAmountError("Amount must be a valid number.") from None
    if not amount.is_finite():
        raise InvalidAmountError("Amount must be a valid number.")
    if amount < 0 or (amount == 0 and not allow_zero):
        raise InvalidAmountError("Amount must be greater than zero.")
    if amount > MAX_AMOUNT:
        raise InvalidAmountError(f"Amount cannot exceed {format_money(MAX_AMOUNT)}.")
    if amount != amount.quantize(CENTS):
        raise InvalidAmountError("Amount can have at most 2 decimal places.")
    return amount.quantize(CENTS)


def validate_name(name):
    """Return a tidy account-holder name, or raise InvalidAccountDataError."""
    if not isinstance(name, str):
        raise InvalidAccountDataError("Account holder name is required.")
    cleaned = " ".join(name.split())
    if not _NAME_RE.match(cleaned):
        raise InvalidAccountDataError(
            "Name must be 2-60 characters: letters, spaces, hyphens, apostrophes or dots."
        )
    return cleaned


def format_money(amount):
    """Format a Decimal as 'Le 1,234.50'."""
    return f"{CURRENCY} {Decimal(amount):,.2f}"
