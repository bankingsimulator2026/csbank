"""Account Creation module. Owner: Task 2.

The bank 'store' is a dict: {account_number: account_dict}.
Required details: first name, last name, sex, address, phone, passport photo, NIN, account type.
Optional: email.
"""
import shutil
from decimal import Decimal
from pathlib import Path

from csbank.customer import (mask_nin, validate_account_type, validate_address, validate_email,
                             validate_nin, validate_passport_image, validate_person_name,
                             validate_phone, validate_sex)
from csbank.errors import AccountNotFoundError, InvalidAccountDataError, StorageError
from csbank.history import now_stamp, record_transaction
from csbank.paths import PASSPORT_DIR
from csbank.validation import format_money, validate_amount

PREFIX = "CSB"
FIRST_NUMBER = 1000001


def new_store():
    """Return an empty bank store."""
    return {}


def generate_account_number(store):
    """Return the next unique account number, e.g. 'CSB1000001'."""
    highest = FIRST_NUMBER - 1
    for number in store:
        suffix = number[len(PREFIX):]
        if suffix.isdigit():
            highest = max(highest, int(suffix))
    return f"{PREFIX}{highest + 1}"


def create_account(store, first_name, last_name, sex, address, phone, passport_photo, nin,
                   account_type, email="", opening_balance="0", passport_dir=None):
    """Validate the customer details, copy the passport photo, create the account and return it.

    `passport_photo` is the path of the uploaded JPG/PNG image file.
    A person (NIN) cannot open two accounts of the same type.
    """
    first = validate_person_name(first_name, "First name")
    last = validate_person_name(last_name, "Last name")
    sex = validate_sex(sex)
    address = validate_address(address)
    phone = validate_phone(phone)
    email = validate_email(email)
    nin = validate_nin(nin)
    account_type = validate_account_type(account_type)
    photo = validate_passport_image(passport_photo)
    opening = validate_amount(opening_balance, allow_zero=True)

    for existing in store.values():
        if existing.get("nin") == nin and existing.get("account_type") == account_type:
            raise InvalidAccountDataError(
                f"This NIN already has a {account_type} account ({existing['account_number']}).")

    number = generate_account_number(store)
    folder = Path(passport_dir or PASSPORT_DIR)
    stored_name = number + photo.suffix.lower()
    try:
        folder.mkdir(parents=True, exist_ok=True)
        shutil.copyfile(photo, folder / stored_name)
    except OSError as exc:
        raise StorageError(f"Could not save the passport photo: {exc}") from exc

    account = {
        "account_number": number,
        "first_name": first,
        "last_name": last,
        "holder_name": f"{first} {last}",
        "sex": sex,
        "address": address,
        "email": email,
        "phone": phone,
        "nin": nin,
        "account_type": account_type,
        "passport_photo": f"{folder.name}/{stored_name}",
        "balance": Decimal(opening),
        "created": now_stamp(),
        "transactions": [],
    }
    record_transaction(account, "OPENING", opening, opening, "Account opened")
    store[number] = account
    return account


def account_summary(account):
    """Printable profile (the NIN is masked)."""
    return "\n".join([
        f"Account number : {account['account_number']}",
        f"Account type   : {account['account_type']}",
        f"Name           : {account['holder_name']} ({account['sex']})",
        f"Address        : {account['address']}",
        f"Phone          : {account['phone']}",
        f"Email          : {account['email'] or '(not provided)'}",
        f"NIN            : {mask_nin(account['nin'])}",
        f"Passport photo : {account['passport_photo']}",
        f"Balance        : {format_money(account['balance'])}",
    ])


def get_account(store, account_number):
    """Return the account for `account_number` (case-insensitive) or raise AccountNotFoundError."""
    key = str(account_number).strip().upper()
    if key not in store:
        raise AccountNotFoundError(f"Account {key or '(blank)'} was not found.")
    return store[key]


def list_accounts(store):
    """Return all accounts sorted by account number."""
    return [store[k] for k in sorted(store)]
