"""Balance Inquiry module. Owner: Task 5."""
from csbank.accounts import get_account
from csbank.validation import format_money


def get_balance(store, account_number):
    """Return the current balance (Decimal)."""
    return get_account(store, account_number)["balance"]


def balance_statement(store, account_number):
    """Return a printable one-line balance summary."""
    account = get_account(store, account_number)
    return (
        f"{account['holder_name']} ({account['account_number']}) - "
        f"Balance: {format_money(account['balance'])}"
    )
