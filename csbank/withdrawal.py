"""Withdrawal module. Owner: Task 4."""
from csbank.accounts import get_account
from csbank.errors import InsufficientFundsError
from csbank.history import record_transaction
from csbank.validation import format_money, validate_amount


def withdraw(store, account_number, amount, note="Withdrawal"):
    """Remove an amount from an account. Rejects invalid amounts and insufficient funds."""
    account = get_account(store, account_number)
    value = validate_amount(amount)
    if value > account["balance"]:
        raise InsufficientFundsError(
            f"Insufficient funds. Available balance is {format_money(account['balance'])}."
        )
    account["balance"] -= value
    record_transaction(account, "WITHDRAWAL", value, account["balance"], note)
    return account["balance"]
