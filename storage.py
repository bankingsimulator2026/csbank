"""File Backup module (JSON persistence). Owner: Task 8."""
import json
import os
from datetime import datetime
from decimal import Decimal
from pathlib import Path

from csbank.errors import StorageError
from csbank.paths import DEFAULT_DATA_FILE

DEFAULT_PATH = DEFAULT_DATA_FILE


def _encode(store):
    accounts = []
    for number in sorted(store):
        acc = store[number]
        accounts.append({
            **acc,  # customer details (names, NIN, passport path, ...) are saved as they are
            "balance": str(acc["balance"]),
            "transactions": [
                {**t, "amount": str(t["amount"]), "balance_after": str(t["balance_after"])}
                for t in acc["transactions"]
            ],
        })
    return {"bank": "CSBank", "accounts": accounts}


def _decode(payload):
    store = {}
    for acc in payload["accounts"]:
        account = {
            **acc,
            "account_number": acc["account_number"],
            "holder_name": acc["holder_name"],
            "balance": Decimal(acc["balance"]),
            "created": acc["created"],
            "transactions": [
                {**t, "amount": Decimal(t["amount"]), "balance_after": Decimal(t["balance_after"])}
                for t in acc["transactions"]
            ],
        }
        store[account["account_number"]] = account
    return store


def save_accounts(store, path=None):
    """Write all accounts to a JSON file (safe write). Returns the path used."""
    path = Path(path or DEFAULT_PATH)
    tmp = path.with_name(path.name + ".tmp")
    try:
        path.parent.mkdir(parents=True, exist_ok=True)
        with open(tmp, "w", encoding="utf-8") as handle:
            json.dump(_encode(store), handle, indent=2)
        os.replace(tmp, path)
    except OSError as exc:
        raise StorageError(f"Could not save data to {path}: {exc}") from exc
    return path


def load_accounts(path=None):
    """Read accounts from JSON. A missing file gives an empty store."""
    path = Path(path or DEFAULT_PATH)
    if not path.exists():
        return {}
    try:
        with open(path, "r", encoding="utf-8") as handle:
            payload = json.load(handle)
        return _decode(payload)
    except OSError as exc:
        raise StorageError(f"Could not read {path}: {exc}") from exc
    except (json.JSONDecodeError, KeyError, TypeError, ArithmeticError, ValueError) as exc:
        raise StorageError(f"Data file {path} is corrupted or has an unexpected format.") from exc


def backup_accounts(store, data_path=None):
    """Save a timestamped copy in a 'backups' folder next to the data file."""
    data_path = Path(data_path or DEFAULT_PATH)
    stamp = datetime.now().strftime("%Y%m%d_%H%M%S")
    return save_accounts(store, data_path.parent / "backups" / f"accounts_{stamp}.json")
