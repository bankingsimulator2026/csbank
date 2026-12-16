"""Transaction History module. Owner: Task 7."""
from datetime import datetime

from csbank.validation import format_money


def now_stamp():
    """Current local date and time as 'YYYY-MM-DD HH:MM:SS'."""
    return datetime.now().strftime("%Y-%m-%d %H:%M:%S")


def record_transaction(account, kind, amount, balance_after, note=""):
    """Append a dated transaction to `account` and return it.

    kind: OPENING, DEPOSIT, WITHDRAWAL, TRANSFER_OUT or TRANSFER_IN.
    """
    entry = {
        "timestamp": now_stamp(),
        "type": kind,
        "amount": amount,
        "balance_after": balance_after,
        "note": note,
    }
    account["transactions"].append(entry)
    return entry


def get_history(store, account_number, limit=None):
    """Return the account's transactions, newest first (optionally only `limit`)."""
    from csbank.accounts import get_account  # local import avoids a circular import

    entries = list(reversed(get_account(store, account_number)["transactions"]))
    return entries[:limit] if limit else entries


def format_history(entries):
    """Return a printable table of transactions."""
    if not entries:
        return "No transactions found."
    lines = [f"{'Date/Time':<20} {'Type':<13} {'Amount':>18} {'Balance':>18}  Note", "-" * 84]
    for e in entries:
        lines.append(
            f"{e['timestamp']:<20} {e['type']:<13} {format_money(e['amount']):>18} "
            f"{format_money(e['balance_after']):>18}  {e['note']}"
        )
    return "\n".join(lines)
