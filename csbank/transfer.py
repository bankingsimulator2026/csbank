"""Transfer module. Owner: Task 6.

A transfer is atomic: either both accounts change, or neither does.
"""
from csbank.accounts import get_account
from csbank.errors import InsufficientFundsError, InvalidTransferError
from csbank.history import record_transaction
from csbank.validation import format_money, validate_amount


def transfer(store, from_number, to_number, amount, note=""):
    """Move funds between two different accounts. Returns (source_balance, destination_balance)."""
    source = get_account(store, from_number)
    target = get_account(store, to_number)
    if source is target:
        raise InvalidTransferError("Source and destination accounts must be different.")
    value = validate_amount(amount)
    if value > source["balance"]:
        raise InsufficientFundsError(
            f"Insufficient funds. Available balance is {format_money(source['balance'])}."
        )

    # Snapshot so we can roll back if anything fails half-way.
    saved = (source["balance"], len(source["transactions"]),
             target["balance"], len(target["transactions"]))
    try:
        source["balance"] -= value
        target["balance"] += value
        record_transaction(source, "TRANSFER_OUT", value, source["balance"],
                           note or f"Transfer to {target['account_number']}")
        record_transaction(target, "TRANSFER_IN", value, target["balance"],
                           note or f"Transfer from {source['account_number']}")
    except Exception:
        source["balance"], s_len, target["balance"], t_len = saved
        del source["transactions"][s_len:]
        del target["transactions"][t_len:]
        raise
    return source["balance"], target["balance"]
