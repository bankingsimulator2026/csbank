"""Deposit module. Owner: Task 3."""
from csbank.accounts import get_account
from csbank.history import record_transaction
from csbank.validation import validate_amount


def deposit(store, account_number, amount, note="Deposit"):
    """Add a validated positive amount to an account. Returns the new balance."""
    account = get_account(store, account_number)
    value = validate_amount(amount)
    account["balance"] += value
    record_transaction(account, "DEPOSIT", value, account["balance"], note)
    return account["balance"]
